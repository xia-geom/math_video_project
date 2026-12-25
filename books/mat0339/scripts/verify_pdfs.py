#!/usr/bin/env python3
"""Vérifier hors ligne les PDF produits par « make all » avec Poppler."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTION = r'(?:A|\d+)\.\d+'
HEADING = re.compile(rf'^[ \t]*({SECTION})[ \t]+\S', re.M)
QUESTION = re.compile(
    rf'^[ \t]*(?:Réponse[ \t]+)?(?:Exercice[ \t]+({SECTION})\b|Problèmes de synthèse du chapitre)',
    re.M,
)
# Poppler peut intercaler le glyphe de racine de la ligne suivante dans
# l'étiquette du corrigé 15.5 (un « p » isolé dans la sortie -layout).
ANSWER = re.compile(
    rf'^[ \t]*Énoncé\s+(?:Exercice\s+(?:p\s+)?({SECTION})\b|Synthèse\.)', re.M
)


def poppler(*args: str) -> str:
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, encoding='utf-8').stdout


def destinations(path: Path) -> dict[str, int]:
    """Renvoyer les numéros de page physiques (à partir de 1), y compris les liminaires."""
    output = poppler('pdfinfo', '-dests', str(path))
    result = {}
    for page, name in re.findall(r'^[ \t]*(\d+)\s+\[[^\n]*\]\s+"([^"]+)"[ \t]*$', output, re.M):
        if name in result:
            raise ValueError(f'{path}: destination répétée {name}')
        result[name] = int(page)
    if not result:
        raise ValueError(f'{path}: aucune destination lisible')
    return result


def pdf_pages(path: Path) -> list[str]:
    # Ne pas supprimer les éventuelles pages blanches finales.
    return poppler('pdftotext', '-layout', str(path), '-').removesuffix('\f').split('\f')


def check_layout(target: str, pages: list[str], dest: dict[str, int], ids: list[str]) -> None:
    """Comparer les pages imprimées et les ancres sans utiliser la pagination romaine."""
    def require(condition, message):
        if not condition:
            raise ValueError(f'{target}: {message}')

    def require_names(prefix, expected):
        actual = {name[len(prefix):] for name in dest if name.startswith(prefix)}
        diff = sorted(actual.symmetric_difference(expected))
        require(not diff, f'destinations {prefix} manquantes ou inattendues {diff}')

    def require_page(name, n):
        require(dest.get(name) == n,
                f'{name} en page physique {n}, destination en page {dest.get(name)}')

    first = dest.get('page.1', 0)
    require(1 <= first <= len(pages), 'début du corps page.1 introuvable')
    body = list(enumerate(pages[first-1:], first))
    require_names('section.', ids)
    seen = []
    for n, text in body:
        for found in HEADING.finditer(text):
            code = found[1]
            require_page('section.' + code, n)
            seen.append(code)
    require(seen == ids, f'titres absents, répétés ou hors ordre ({len(seen)}/{len(ids)}), '
            f'manquants {sorted(set(ids)-set(seen))}')
    if target == 'manual':
        return

    # Les numéros affichés distinguent le chapitre 17 de l'ancienne série 17.x,
    # devenue A.x. Chaque chapitre et l'annexe ont aussi une synthèse.
    expected = []
    for i, code in enumerate(ids):
        expected.append(code)
        chapter = code.split('.')[0]
        if i+1 == len(ids) or ids[i+1].split('.')[0] != chapter:
            expected.append(chapter + '.S')
    require_names('exercise.', ids)
    require_names('enonce.', expected)
    require_names('reponse.', expected if target == 'answers' else [])
    if target == 'student':
        for n, text in enumerate(pages, 1):
            require(not re.search(r'^\s*(?:Réponses brèves|Énoncé\s+(?:Exercice|Synthèse)'
                                  r'|Réponse\s+(?:Exercice|Problèmes))', text, re.M),
                    f'contenu du corrigé en page {n}')

    def check_blocks(pattern, prefix):
        index = 0
        for n, text in body:
            blocks = list(pattern.finditer(text))
            for i, block in enumerate(blocks):
                require(index < len(expected), f'{prefix} supplémentaire en page {n}')
                code = expected[index]
                require((block[1] or 'S') == (code if not code.endswith('.S') else 'S'),
                        f'{prefix}{code} attendu en page {n}')
                require_page(prefix + code, n)
                if pattern is QUESTION:
                    if block[1]:
                        require_page('exercise.' + code, n)
                        require_page('section.' + code, n)
                    end = blocks[i+1].start() if i+1 < len(blocks) else len(text)
                    first_item = 'A' if block[1] else 'S1'
                    require(re.search(rf'^[ \t]*{first_item}\.\s+\S', text[block.end():end], re.M),
                            f'titre orphelin {code} en page {n}')
                index += 1
        require(index == len(expected), f'{prefix} {index} blocs sur {len(expected)}')

    check_blocks(QUESTION, 'enonce.')
    if target == 'answers':
        check_blocks(ANSWER, 'reponse.')


def item_pages(index, dest):
    """Associer chaque question à sa page physique à partir des ancres du PDF.

    Écarter la liste du préambule par sa position, sans supposer sa longueur.
    """
    blocks = []
    rows = list(index.values())
    for i, row in enumerate(rows):
        blocks.append((row.get('display', row['id']), row['questions']))
        if i + 1 == len(rows) or row['chapter'] != rows[i + 1]['chapter']:
            blocks.append((f"{row['chapter']}.S", row['synthesis']))
    start = dest['enonce.' + blocks[0][0]]
    items = sorted((int(key[5:]), page) for key, page in dest.items()
                   if key.startswith('Item.') and page >= start)
    if len(items) != sum(count for _, count in blocks):
        raise ValueError("Nombre de questions du PDF incohérent.")
    result = {}
    pos = 0
    for num, count in blocks:
        if items[pos][1] != dest['enonce.' + num]:
            raise ValueError(f"Début de l'exercice {num} décalé.")
        for j in range(count):
            label = f'S{j + 1}' if num.endswith('.S') else chr(65 + j)
            result[num, label] = items[pos][1]
            pos += 1
    return result


def grouped_questions(index, dest):
    """Chaque énoncé reste avec ses questions, son titre et son lien."""
    questions = item_pages(index, dest)
    for (code, label), page in questions.items():
        start = dest['enonce.' + code]
        if page != start:
            raise ValueError(f'Question {code} {label} isolée en page {page}, énoncé en page {start}.')
    return questions


def check_report(report, edition, hashes, targets, dist, digest):
    """Refuser une compilation partielle, périmée ou dont les sorties ont changé."""
    if report['edition'] != edition or report['source_hashes'] != hashes:
        raise ValueError('Édition ou SHA-256 des sources périmés. Relancer make all.')
    outputs = report['outputs']
    if sorted(item['target'] for item in outputs) != sorted(targets):
        raise ValueError('Rapport incomplet ou dupliqué. Relancer make all.')
    for item in outputs:
        name = targets[item['target']][2] + '.pdf'
        path = dist / name
        if (item['file'] != name or path.stat().st_size != item['bytes']
                or digest(path) != item['sha256']):
            raise ValueError(f'{name}: nom, taille ou SHA-256 incorrect')
    return outputs


def main() -> None:
    # La fonction destinations reste importable depuis un autre outil du dépôt.
    from build import EDITION, TARGETS, digest, source_hashes
    from video_map import section_indexes

    report = json.loads((ROOT / 'build/build-report.json').read_text(encoding='utf-8'))
    outputs = check_report(report, EDITION, source_hashes(), TARGETS, ROOT / 'dist', digest)
    indexes = section_indexes()
    workbooks = {}
    for item in outputs:
        target = item['target']
        rows = indexes[TARGETS[target][0]].values()
        ids = [row.get('display', row['id']) for row in rows]
        if len(set(ids)) != 134 or len({x.split('.')[0] for x in ids}) != 18:
            raise ValueError(f'{target}: 134 sections et 18 synthèses attendues')
        path = ROOT / 'dist' / item['file']
        pages = pdf_pages(path)
        if len(pages) != item['pages']:
            raise ValueError(f'{path}: nombre de pages différent du rapport')
        dest = destinations(path)
        check_layout(target, pages, dest, ids)
        if target in ('student', 'answers'):
            workbooks[target] = grouped_questions(indexes['workbook'], dest)
        print(f'{path.name} — {len(pages)} pages, {len(ids)} sections, SHA-256 concordants')
    if workbooks['student'] != workbooks['answers']:
        moved = [key for key, page in workbooks['student'].items() if workbooks['answers'][key] != page]
        raise ValueError(f'Pagination différente dans les deux cahiers pour {moved}')
    print('152 énoncés par cahier et 152 réponses dans le corrigé uniquement.')
    print(f"{len(workbooks['student'])} questions groupées aux mêmes pages dans les deux cahiers.")


if __name__ == '__main__':
    try:
        main()
    except (OSError, subprocess.CalledProcessError, KeyError, TypeError, ValueError) as exc:
        sys.exit(f'Contrôle PDF échoué. {exc}')
