#!/usr/bin/env python3
"""Générer la carte source et le répertoire LaTeX, sans compiler les livres."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


def section_indexes(root: Path = ROOT) -> dict:
    """Validate stable section targets against the current book sources."""
    indexes = {}
    for area in ('manual', 'workbook'):
        rows = json.loads((root / f'docs/{area}_section_index.json').read_text())
        indexes[area] = {row['id']: row for row in rows}
        if len(indexes[area]) != len(rows):
            raise ValueError(f'Identifiant de section répété : {area}')
        if len({row['label'] for row in rows}) != len(rows):
            raise ValueError(f'Étiquette de section répétée : {area}')
        for row in rows:
            chapter, section = row['chapter'], row['section']
            if not ((type(chapter) is int and 1 <= chapter <= 17) or chapter == 'A'):
                raise ValueError(f'Chapitre ou annexe inconnu : {row["id"]}')
            if type(section) is not int or section < 1:
                raise ValueError(f'Numéro de section invalide : {row["id"]}')
            if row.get('display', row['id']) != f'{chapter}.{section}':
                raise ValueError(f'Affichage de section incohérent : {row["id"]}')
            source = (root / row['path']).read_text()
            target = re.escape(row['heading_source']) + r'\s*' + re.escape(f"\\label{{{row['label']}}}")
            match = re.search(target, source)
            if not match:
                raise ValueError(f"Section ou titre absent des sources : {row['label']}")
            if area == 'workbook':
                # The workbook numbers each block independently (A, B, C and S1, S2, S3).
                section_source = source[match.end():].split(r'\section', 1)[0]
                row['questions'] = item_count(section_source, 'exerciseblock')
                row['synthesis'] = item_count(source, 'synthesisbox')
    return indexes


def item_count(source: str, environment: str) -> int:
    block = re.search(r'\\begin\{' + environment + r'\}(.*?)\\end\{' + environment + r'\}',
                      source, re.DOTALL)
    return len(re.findall(r'^\s*\\item\b', block[1], re.MULTILINE)) if block else 0


def practice_label(ref: dict, index: dict, lesson_id: str) -> str:
    """Resolve the printed question from the active workbook, including the appendix."""
    practice = ref.get('practice', {})
    if not practice.get('hint', '').strip():
        raise ValueError(f'Consigne de pratique absente : {lesson_id}')
    section, chapter = practice.get('section'), practice.get('chapter')
    item = practice.get('item', '')
    if set(practice) == {'hint'}:
        return 'En autonomie'
    if set(practice) == {'section', 'item', 'hint'} and section in ref['workbook']['sections']:
        row = index[section]
        if re.fullmatch('[A-Z]', item) and ord(item) - ord('A') < row['questions']:
            return f"{row.get('display', section)} {item}"
    if set(practice) == {'chapter', 'item', 'hint'} and chapter in ref['workbook']['chapters']:
        row = next((r for r in index.values() if r['chapter'] == chapter), None)
        if row and re.fullmatch('S[1-9][0-9]*', item) and int(item[1:]) <= row['synthesis']:
            return f'Ch. {chapter}, {item}'
    raise ValueError(f'Question du cahier absente ou hors des renvois : {lesson_id}')


def validate_references(mapping: dict, entries: list[dict], indexes: dict) -> None:
    refs = mapping['catalogue_references']
    if set(refs) != {entry['lesson_id'] for entry in entries}:
        raise ValueError('Les renvois doivent couvrir exactement les identités du catalogue.')
    for entry in entries:
        lesson_id = entry['lesson_id']
        reference = refs[lesson_id]
        if not reference.get('note', '').strip():
            raise ValueError(f'Préciser la portée du renvoi : {lesson_id}')
        for area in ('manual', 'workbook'):
            target = reference[area]
            sections, chapters = target['sections'], target['chapters']
            if len(sections) != len(set(sections)) or len(chapters) != len(set(chapters)):
                raise ValueError(f'Renvoi répété : {lesson_id}/{area}')
            if any(section not in indexes[area] for section in sections):
                raise ValueError(f'Section inconnue : {lesson_id}/{area}')
            if any(type(chapter) is not int or chapter not in range(1, 18) for chapter in chapters):
                raise ValueError(f'Chapitre inconnu : {lesson_id}/{area}')
            if set(chapters) & {indexes[area][section]['chapter'] for section in sections}:
                raise ValueError(f'Précision ambiguë chapitre/section : {lesson_id}/{area}')
            for section in sections:
                display = indexes[area][section].get('display', section)
                if display != section and any(
                    re.search(r'(?<![\w.])' + re.escape(section) + r'(?!\d)', text)
                    for text in entry.get('book_references', ())
                ):
                    raise ValueError(f'Numéro historique dans le catalogue : {lesson_id}, utiliser {display}')
        practice_label(reference, indexes['workbook'], lesson_id)


def tex_escape(text: str) -> str:
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%',
                    '$': r'\$', '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}',
                    '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
                    '²': r'\textsuperscript{2}', '³': r'\textsuperscript{3}',
                    '—': '-', '–': '-', '‑': '-'}
    return ''.join(replacements.get(char, char) for char in text)


def reference_text(reference: dict, index: dict | None = None) -> str:
    labels = []
    if reference['sections']:
        prefix = r'\S\S\ ' if len(reference['sections']) > 1 else r'\S\ '
        sections = [index[section].get('display', section) if index is not None else section
                    for section in reference['sections']]
        labels.append(prefix + ', '.join(sections))
    if reference['chapters']:
        labels.append('Ch. ' + ', '.join(str(ch) for ch in reference['chapters']))
    return '; '.join(labels) if labels else 'Complément transversal'


def render_catalogue(mapping: dict, entries: list[dict], indexes: dict) -> str:
    """One standalone student document; course metadata stays in the catalogue."""
    validate_references(mapping, entries, indexes)
    rows = sorted(entries, key=lambda entry: entry['order'])
    edition = tex_escape(mapping['catalogue_review']['book_edition'])
    result = [r'''% Fichier généré : ne pas modifier à la main.
\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[french]{babel}
\usepackage[margin=19mm]{geometry}
\usepackage{lmodern}
\usepackage{microtype}
\usepackage[table]{xcolor}
\usepackage{array,longtable,booktabs}
\usepackage{amsmath}
\usepackage[hidelinks,pdflang={fr-CA},pdfdisplaydoctitle=true]{hyperref}
\hypersetup{pdftitle={MAT0339 - De la capsule au cahier},pdfauthor={Xia Xiao}}
\definecolor{ink}{HTML}{165339}
\definecolor{soft}{HTML}{E9F3EC}
\renewcommand{\familydefault}{\sfdefault}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setlength{\tabcolsep}{6pt}
\renewcommand{\arraystretch}{1.18}
\pagestyle{plain}
\begin{document}
{\color{ink}\Huge\bfseries De la capsule au cahier}\par
''', f'\nManuel et cahier MAT0339 : édition du {edition}.\\par\n',
        r'''Choisissez une capsule. Retrouvez la question en vert dans le cahier et
essayez de la résoudre avant de lire la piste proposée. Vérifiez ensuite votre
raisonnement dans le manuel et votre résultat dans le cahier avec réponses.

\textbf{2.1 A} désigne la question A de l’exercice 2.1. \textbf{S} indique un
problème de synthèse. Les repères \textbf{A.1} à \textbf{A.8} renvoient à
l’annexe sur le mouvement circulaire. Le chapitre 17 traite des nombres complexes.

Les deux dernières colonnes indiquent séparément les sections (\S) ou le chapitre
(Ch.) à consulter. Les activités « En autonomie » se font sans exercice dédié.
Le répertoire indique des pistes de travail, sans garantir la disponibilité des vidéos.
''']
    for track, title in [('programme', 'Notions du cours'), ('errors', 'Erreurs fréquentes')]:
        track_rows = [row for row in rows if row['track'] == track]
        if not track_rows:
            continue
        if track == 'errors':
            result.append(r'\clearpage')
        result.extend([f'\n\\section*{{{title}}}\n', r'''
\small
\raggedright
\begin{longtable}{@{}p{0.055\textwidth}p{0.525\textwidth}p{0.17\textwidth}p{0.17\textwidth}@{}}
\rowcolor{soft}\textbf{No} & \textbf{Capsule et piste de travail} & \textbf{Manuel} & \textbf{Cahier} \\
\midrule
\endfirsthead
\rowcolor{soft}\textbf{No} & \textbf{Capsule et piste de travail} & \textbf{Manuel} & \textbf{Cahier} \\
\midrule
\endhead
\midrule
\multicolumn{4}{r}{\footnotesize Suite à la page suivante}\\
\endfoot
\bottomrule
\endlastfoot
'''])
        for entry in track_rows:
            ref = mapping['catalogue_references'][entry['lesson_id']]
            title_tex = tex_escape(entry['title'])
            question = tex_escape(practice_label(ref, indexes['workbook'], entry['lesson_id']))
            hint = tex_escape(ref['practice']['hint'])
            result.append(
                f"{entry['order']:02d} & \\textbf{{{title_tex}}}\\newline "
                f"\\textcolor{{ink}}{{\\textbf{{{question}}}}}~--- {hint} & "
                f"{reference_text(ref['manual'], indexes['manual'])} & "
                f"{reference_text(ref['workbook'], indexes['workbook'])} \\\\\n\\addlinespace[7pt]\n")
        result.append('\\end{longtable}\n\\normalsize\n')
    # The print guide stays standalone, including the exercises without a video
    # or a dedicated workbook item. Reordering the course cannot renumber them.
    result.append((ROOT / 'curriculum/ateliers.tex').read_text(encoding='utf-8'))
    result.append('\\end{document}\n')
    return '\n'.join(result)


def render(mapping: dict, entries: list[dict]) -> str:
    by_id = {entry['lesson_id']: entry for entry in entries}
    lines = ['# Correspondance du manuel avec les capsules', '',
             'Fichier généré par `python3 books/mat0339/scripts/video_map.py --write`.',
             'Les associations par chapitre sont dans `video-map.json`; les numéros, titres et chemins proviennent du catalogue unifié.', '',
             'Cette carte indique la présence de sources. Elle ne certifie ni une couverture complète du chapitre, ni un rendu ou une publication.', '',
             '| Chapitre | Sources associées | Limites |', '|---|---|---|']
    chapters = mapping['chapters']
    if [c['chapter'] for c in chapters] != list(range(1, 18)):
        raise ValueError('Les 17 chapitres doivent être présents dans leur ordre.')
    appendices = mapping.get('appendices', [])
    if appendices and [item['appendix'] for item in appendices] != ['A']:
        raise ValueError('Seule l’annexe A est définie dans cette édition.')
    for chapter in chapters + appendices:
        ids = chapter['lesson_ids']
        if len(ids) != len(set(ids)):
            raise ValueError('Identifiant vidéo répété dans un chapitre.')
        lessons = sorted((by_id[i] for i in ids), key=lambda e: e['order'])
        links = '<br>'.join(f"[{e['order']:02d} - {e['title']}](../../../{e['scene_file']})" for e in lessons)
        number = str(chapter['chapter']) if 'chapter' in chapter else f"Annexe {chapter['appendix']}"
        lines.append(f"| {number} - {chapter['title']} | {links or 'Aucune source associée'} | {chapter['note']} |")
    return '\n'.join(lines) + '\n'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    sys.path.insert(0, str(REPO))
    from tools.course_catalog import load_catalog
    _, entries = load_catalog()
    mapping = json.loads((ROOT / 'curriculum/video-map.json').read_text())
    for ch in mapping['chapters'] + mapping.get('appendices', []):
        for field in ['manual_file', 'workbook_file']:
            if not (ROOT / 'curriculum' / ch[field]).is_file():
                raise ValueError(f'Renvoi introuvable : {ch[field]}')
    outputs = {
        'video-map.md': render(mapping, entries),
        'catalogue-videos.tex': render_catalogue(mapping, entries, section_indexes()),
    }
    for name, content in outputs.items():
        output = ROOT / 'curriculum' / name
        if args.write:
            output.write_text(content, encoding='utf-8')
        elif not output.is_file() or output.read_text(encoding='utf-8') != content:
            raise SystemExit(f'{name} périmé : exécuter video_map.py --write.')
    print(f'Carte des 17 chapitres, {len(mapping.get("appendices", []))} annexe(s) et répertoire des {len(entries)} vidéos vérifiés.')


if __name__ == '__main__':
    main()
