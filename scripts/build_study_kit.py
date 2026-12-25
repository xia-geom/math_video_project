#!/usr/bin/env python3
"""Build a local MAT0339 reading kit or a separate, explicitly silent review kit.

No directory scans for deliverables. Only the current manual, student workbook,
generated guide and, on explicit request, hash-bound previews are eligible.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'books/mat0339'
sys.path.insert(0, str(ROOT))

from books.mat0339.scripts import build, video_map  # noqa: E402
from scripts.hd_review import hd_cues, hd_movie  # noqa: E402
from tools.course_catalog import load_catalog  # noqa: E402
from tools.course_review import input_hashes, sha256  # noqa: E402


def guide_pdf() -> Path:
    """Use the same UTC date and no-shell-escape policy as the books."""
    subprocess.run([sys.executable, str(BOOK / 'scripts/video_map.py')], check=True)
    name = f'MAT0339_guide_{build.EDITION}'
    work = BOOK / 'build/guide'
    work.mkdir(exist_ok=True, parents=True)
    with (work / 'build-output.txt').open('w') as log:
        subprocess.run([
            'latexmk', '-pdf', '-interaction=nonstopmode', '-halt-on-error', '-file-line-error',
            '-pdflatex=pdflatex -no-shell-escape %O %S', f'-outdir={work}', f'-jobname={name}',
            'catalogue-videos.tex'
        ], env=dict(os.environ, SOURCE_DATE_EPOCH=build.SOURCE_DATE_EPOCH,
                    FORCE_SOURCE_DATE='1', TZ='UTC'), check=True, cwd=BOOK / 'curriculum',
                       stdout=log, stderr=subprocess.STDOUT)
    log = (work / f'{name}.log').read_text(errors='replace')
    if re.search(r'Overfull \\[hv]box|undefined references|Missing character:|duplicate ignored', log):
        raise ValueError(f'Corriger la mise en page du guide dans {work}.')
    (BOOK / 'dist').mkdir(exist_ok=True)
    return Path(shutil.copyfile(work / f'{name}.pdf', BOOK / 'dist' / f'{name}.pdf'))


def heading(tex: str) -> str:
    """The section index carries a short title for line-broken headings."""
    match = re.fullmatch(r'\\section(?:\[([^]]+)\])?\{(.+)\}', tex)
    if not match:
        raise ValueError(tex)
    title = (match[1] or match[2]).replace(r'\texorpdfstring{$\R^3$}{R3}', 'ℝ³')
    if re.search(r'[\\{}$]', title):
        raise ValueError(f'Titre à transcrire en texte simple : {tex}')
    return title


def chapter_key(number):
    return 'appendix.A' if number == 'A' else f'chapter.{number}'


def reference_links(ref, index, pages, *, exercises=False):
    links = []
    for section_id in ref['sections']:
        number = index[section_id].get('display', section_id)
        prefix = 'enonce.' if exercises else 'section.'
        links.append([number, pages[prefix + number]])
    for chapter in ref['chapters']:
        links.append([f'Ch. {chapter}', pages[chapter_key(chapter)]])
    return links


def item_pages(index, student):
    """Map individual questions, including C parts flowing onto the next page.

    The workbook has a single list in the front matter. Discard front-matter
    destinations by page instead of assuming a fixed item count.
    """
    blocks = []
    rows = list(index.values())
    for i, row in enumerate(rows):
        blocks.append((row.get('display', row['id']), row['questions']))
        if i + 1 == len(rows) or row['chapter'] != rows[i + 1]['chapter']:
            blocks.append((f"{row['chapter']}.S", row['synthesis']))
    start = student['enonce.' + blocks[0][0]]
    items = sorted((int(key[5:]), page) for key, page in student.items()
                   if key.startswith('Item.') and page >= start)
    if len(items) != sum(count for _, count in blocks):
        raise ValueError("Nombre de questions du PDF incohérent.")
    result = {}
    pos = 0
    for num, count in blocks:
        if items[pos][1] != student['enonce.' + num]:
            raise ValueError(f"Début de l'exercice {num} décalé.")
        for j in range(count):
            label = f'S{j + 1}' if num.endswith('.S') else chr(65 + j)
            result[num, label] = items[pos][1]
            pos += 1
    return result


def activities(mapping, entries, indexes, manual, student):
    """Resolve each book independently. E.g. a manual section need not be
    the section containing the practice problem in the student workbook."""
    video_map.validate_references(mapping, entries, indexes)
    questions = item_pages(indexes['workbook'], student)
    result = []
    for entry in sorted(entries, key=lambda item: item['order']):
        identity = entry['lesson_id']
        ref = mapping['catalogue_references'][identity]
        action = ref['practice']
        practice = video_map.practice_label(ref, indexes['workbook'], identity)
        page = None
        if 'section' in action:
            number = indexes['workbook'][action['section']].get('display', action['section'])
            page = questions[number, action['item']]
        elif 'chapter' in action:
            page = questions[f"{action['chapter']}.S", action['item']]
        result.append(dict(
            id=identity, number=f"{entry['order']:02d}", title=entry['title'], track=entry['track'],
            manual=reference_links(ref['manual'], indexes['manual'], manual),
            student=reference_links(ref['workbook'], indexes['workbook'], student, exercises=True),
            question=practice, page=page, hint=action['hint']
        ))
    return result


def validate_preview(folder, entry):
    status = json.loads((folder / 'STATUS.json').read_text())
    video = folder / f"{entry['lesson_id']}_silent.mp4"
    if (status['lesson_id'] != entry['lesson_id'] or status['number'] != entry['order']
            or status['title'] != entry['title'] or status['render'] != 'passed'
            or status['mode'] != 'silent_preview' or status['quality'] != 'ql'
            or status['azure_disabled'] is not True or status['release_ready'] is not False
            or (ROOT / status['video_path']).resolve() != video.resolve() or video.is_symlink()
            or status['video_sha256'] != sha256(video)
            or status['input_sha256'] != input_hashes(entry)):
        raise ValueError(f'Aperçu périmé ou non conforme : {folder}')
    return video, status


def decode(video, duration):
    """Decode through EOF. Use luma for a conservative, low-cost blank-screen flag."""
    import av
    import numpy as np

    blank = longest = frames = 0
    with av.open(str(video)) as media:
        if len(media.streams) != 1 or len(media.streams.video) != 1:
            raise ValueError(f'Une seule piste vidéo muette requise : {video}')
        stream = media.streams.video[0]
        if (stream.width, stream.height, stream.average_rate) != (854, 480, 15):
            raise ValueError(f'Format inattendu : {video}')
        for frame in media.decode(stream):
            if (frame.is_corrupt or frame.format.name != 'yuv420p' or frame.time is None
                    or abs(frame.time - frames / 15) > .01):
                raise ValueError(f'Image ou horodatage invalide : {video}, image {frames}')
            plane = frame.planes[0]
            luma = np.frombuffer(plane, dtype=np.uint8).reshape(-1, plane.line_size)
            blank = blank + 1 if luma[:480:3, :854:3].min() > 195 else 0
            longest = max(blank, longest)
            frames += 1
        if (not frames or not math.isfinite(duration) or abs(frames / 15 - duration) > .07
                or stream.frames != frames):
            raise ValueError(f'Durée incohérente : {video}')
    if longest >= 30:
        raise ValueError(f'Écran clair à vérifier pendant {longest} images : {video}')
    return frames, longest


def preview_data(roots, entry, target, hd_roots=()):
    number = f"{entry['order']:02d}"
    folder = next((p / number for p in roots if (p / number / 'STATUS.json').is_file()), None)
    if not folder:
        raise ValueError(f'Aperçu manquant : {number}')
    video, status = validate_preview(folder, entry)
    cards = json.loads((folder / 'cards.json').read_text())
    if (not cards or cards[0]['kind'] != 'opening' or cards[-1]['kind'] != 'closing'
            or sum(c['kind'] == 'chapter' for c in cards) != status['chapter_count']):
        raise ValueError(f'Séquence incomplète : {number}')
    source, receipt = hd_movie(hd_roots, entry, status) if hd_roots else (video, status)
    output = target / 'videos' / f'{number}-muet.mp4'
    output.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, output)
    if sha256(output) != receipt['video_sha256']:
        raise ValueError('Copie de la vidéo non conforme.')
    if hd_roots:
        frames, longest, times = hd_cues(video, status['duration'], output, receipt['duration'], cards)
        fps = 60
    else:
        frames, longest = decode(output, status['duration'])
        times = [round(c['visible_from'], 2) for c in cards]
        fps = 15
    labels = {'opening': 'Titre', 'closing_practice': 'À vous de jouer',
              'practice_solution': 'Vérification', 'recap': 'À retenir', 'closing': 'Fin'}
    cues = []
    for event, time in zip(cards, times, strict=True):
        if not 0 <= time < frames / fps or (cues and time <= cues[-1][0]):
            raise ValueError(f'Repère hors séquence : {number}')
        if event['kind'] == 'chapter':
            text = event['titles'][event['active']]
            if event['active'] == 0:
                text = 'Plan et début · ' + text
        else:
            text = labels[event['kind']]
        cues.append([time, text])
    print(f'{number} · {frames} images', flush=True)
    return dict(src=output.relative_to(target).as_posix(), frames=frames,
                longest_light_run=longest, cues=cues)


def write_kit(target, preview_roots, hd_roots=()):
    from books.mat0339.scripts.verify_pdfs import destinations

    if hd_roots and not preview_roots:
        raise ValueError('La comparaison HD exige les aperçus de référence.')
    subprocess.run([sys.executable, str(BOOK / 'scripts/verify_pdfs.py')], check=True)
    files = {name: BOOK / 'dist' / f'{build.TARGETS[name][2]}.pdf'
             for name in ('manual', 'student')}
    files['guide'] = guide_pdf()
    for pdf in files.values():
        shutil.copyfile(pdf, target / pdf.name)
    shutil.copyfile(BOOK / 'NOTICE.md', target / 'NOTICE.md')
    manual = destinations(files['manual'])
    student = destinations(files['student'])
    mapping = json.loads((BOOK / 'curriculum/video-map.json').read_text())
    if mapping['edition'] != build.EDITION or mapping['catalogue_review']['book_edition'] != build.EDITION:
        raise ValueError('Éditions du livre et du répertoire désynchronisées.')
    entries = load_catalog()[1]
    indexes = video_map.section_indexes()
    sections = []
    for identity, item in indexes['manual'].items():
        num = item.get('display', identity)
        sections.append(dict(number=num, title=heading(item['heading_source']),
                             manual=manual[f'section.{num}'], student=student[f'enonce.{num}']))
    lessons = activities(mapping, entries, indexes, manual, student)
    if preview_roots:
        by_id = {e['lesson_id']: e for e in entries}
        for lesson in lessons:
            lesson['preview'] = preview_data(preview_roots, by_id[lesson['id']], target, hd_roots)
    workshops = subprocess.check_output(['pdftotext', '-layout', str(files['guide']), '-'],
                                        text=True).split('\f')
    workshop_page, = [i for i, text in enumerate(workshops, 1) if 'Trois ateliers sur papier' in text]
    data = dict(edition=build.EDITION, files={name: path.name for name, path in files.items()},
                workshops=workshop_page,
                review=bool(preview_roots), sections=sections, lessons=lessons)
    if hd_roots:
        data['hd'] = True
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False).replace('<', r'\u003c')
    template = (BOOK / 'curriculum/parcours.html').read_text()
    (target / 'index.html').write_text(template.replace('/*DATA*/', payload), encoding='utf-8')
    paths = sorted(p for p in target.rglob('*') if p.is_file())
    (target / 'SHA256SUMS').write_text(''.join(
        f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(target).as_posix()}\n'
        for p in paths
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--preview-root', action='append', type=Path, default=[],
                        help='Silent review only. First root containing each number wins.')
    parser.add_argument('--hd-root', action='append', type=Path, default=[],
                        help='Use matching silent 1080p60 course_audit outputs. Requires --preview-root.')
    args = parser.parse_args()
    if args.hd_root and not args.preview_root:
        parser.error('--hd-root requires --preview-root.')
    out = args.output.resolve()
    if out.exists():
        parser.error('Choisir un nouveau dossier.')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / 'cours'
        stage.mkdir()
        write_kit(stage, args.preview_root, args.hd_root)
        stage.rename(out)
    print(out / 'index.html')


if __name__ == '__main__':
    main()
