"""Offline catalog/navigation gates. These tests do not require TeX, Manim or media."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import build_study_kit as kit


def test_active_titles_are_readable_without_tex():
    index = kit.video_map.section_indexes()['manual']
    headings = {key: kit.heading(row['heading_source']) for key, row in index.items()}
    assert len(headings) == 134
    assert headings['10.4'] == 'Plan dans ℝ³'
    assert headings['7.6'] == 'Comptage par complément et inclusion-exclusion'
    with pytest.raises(ValueError):
        kit.heading(r'\section{Matrice $\alpha$}')


def test_section_and_chapter_links_do_not_conflate_complex_and_circular():
    index = kit.video_map.section_indexes()['manual']
    ref = {'sections': ['complexes.1', '17.1'], 'chapters': [12]}
    pages = {'section.17.1': 80, 'section.A.1': 91, 'chapter.12': 57}
    assert kit.reference_links(ref, index, pages) == [['17.1', 80], ['A.1', 91], ['Ch. 12', 57]]
    with pytest.raises(KeyError):
        kit.reference_links(ref, index, pages, exercises=True)


def test_question_links_follow_continued_pages_and_exclude_front_matter():
    index = {'id': {'id': 'id', 'chapter': 'A', 'questions': 3, 'synthesis': 2, 'display': 'A.1'}}
    pages = {'Item.1': 2, 'enonce.A.1': 9, 'enonce.A.S': 11,
             'Item.2': 9, 'Item.3': 9, 'Item.4': 10, 'Item.5': 11, 'Item.6': 12}
    mapping = kit.item_pages(index, pages)
    assert mapping['A.1', 'C'] == 10
    assert mapping['A.S', 'S2'] == 12
    with pytest.raises(ValueError, match='décalé'):
        kit.item_pages(index, {**pages, 'Item.5': 10})
    with pytest.raises(ValueError, match='incohérent'):
        kit.item_pages(index, {**pages, 'Item.7': 12})


def test_navigation_covers_the_live_course_and_both_independent_activities():
    mapping = json.loads((kit.BOOK / 'curriculum/video-map.json').read_text())
    entries = kit.load_catalog()[1]
    indexes = kit.video_map.section_indexes()
    pages = {f'chapter.{i}': i for i in range(1, 18)}
    item_number = 0
    for row in indexes['workbook'].values():
        code = row.get('display', row['id'])
        pages['section.' + code] = pages['enonce.' + code] = 20
        pages[f"enonce.{row['chapter']}.S"] = 20
        item_number += row['questions']
        if row['section'] == 1:
            item_number += row['synthesis']
    pages.update({f'Item.{i + 1}': 20 for i in range(item_number)})
    lessons = kit.activities(mapping, entries, indexes, pages, pages)
    assert [r['id'] for r in lessons] == [e['lesson_id'] for e in sorted(entries, key=lambda e: e['order'])]
    assert {r['id'] for r in lessons if r['page'] is None} == {'aire_du_cercle', 'notation_sigma'}
    assert all('preview' not in r for r in lessons)
    assert next(r for r in lessons if r['id'] == 'extrema_demi_periode')['question'] == 'A.7 A'


@pytest.mark.parametrize('change', [
    {'mode': 'azure_review'}, {'input_sha256': {'changed': 'yes'}}, {'azure_disabled': False},
    {'video_sha256': 'old'}, {'number': 3}, {'lesson_id': 'other'}, {'release_ready': True},
])
def test_only_matching_silent_previews_enter_the_review_kit(tmp_path, monkeypatch, change):
    video = tmp_path / 'lesson_silent.mp4'
    video.write_bytes(b'movie')
    entry = {'lesson_id': 'lesson', 'order': 1, 'title': 'Titre'}
    status = dict(lesson_id='lesson', number=1, title='Titre', quality='ql', render='passed',
                  mode='silent_preview', azure_disabled=True, release_ready=False,
                  input_sha256={'source': 'value'}, video_sha256=kit.sha256(video),
                  video_path=str(video))
    monkeypatch.setattr(kit, 'input_hashes', lambda _: {'source': 'value'})
    receipt = tmp_path / 'STATUS.json'
    receipt.write_text(json.dumps(status))
    assert kit.validate_preview(tmp_path, entry) == (video, status)
    receipt.write_text(json.dumps({**status, **change}))
    with pytest.raises(ValueError):
        kit.validate_preview(tmp_path, entry)


def test_build_does_not_overwrite_an_existing_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(kit, 'sys', SimpleNamespace(argv=['build', '--output', str(tmp_path)]))
    path = Path(tmp_path) / 'index.html'
    path.write_text('previous edition')
    with pytest.raises(SystemExit):
        kit.main()
    assert path.read_text() == 'previous edition'
