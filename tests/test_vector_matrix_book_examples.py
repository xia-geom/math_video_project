"""MAT0339 examples and the actual caption path, without any speech service."""
from __future__ import annotations

import importlib
from contextlib import nullcontext
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools import tts
from tools.course_catalog import load_catalog, resolve


def lesson(lesson_id):
    pytest.importorskip('manim')
    pytest.importorskip('manim_voiceover')
    entry = resolve(lesson_id, load_catalog()[1])
    module = importlib.import_module('.'.join(Path(entry['scene_file']).with_suffix('').parts))
    return module, getattr(module, entry['scene_class'])


def test_dimension_names_are_spoken_but_caption_keeps_superscripts():
    module, scene_type = lesson('vecteurs_dans_r2_et_r3')
    fake = SimpleNamespace(_voiceover_enabled=True, voiceover=lambda **kw: nullcontext(kw))
    fake.narrated = lambda text: scene_type.narrated(fake, text)
    with scene_type._chapter_narration(fake, module.LESSON_TITLE + '.') as request:
        assert request['subcaption'] == 'Vecteurs dans R² et R³.'
        assert 'Vecteurs dans erre deux et erre trois.' in tts.prepare_math_speech(request['text'])


@pytest.mark.parametrize('lesson_id', [
    'operations_sur_les_vecteurs', 'operations_sur_les_matrices', 'determinant_et_matrice_inverse',
])
def test_bookmarked_examples_have_full_plain_captions(lesson_id):
    module, scene_type = lesson(lesson_id)
    fake = SimpleNamespace(_voiceover_enabled=True, voiceover=lambda **kw: nullcontext(kw))
    for item in module.SCRIPT:
        tts.validate_pronunciation(item['ssml'])
        with scene_type.narrated(fake, item) as request:
            assert request['text'] == item['ssml']
            assert request['subcaption'] == tts.strip_ssml(item['ssml'])
            assert '<' not in request['subcaption']


def test_line_plane_examples_use_the_same_line_and_distinct_planes():
    module, _ = lesson('equations_droite_plan')
    source = Path(module.__file__).read_text(encoding='utf-8')
    assert source.index(r'u_1v_1+u_2v_2+u_3v_3') < source.index(r'\vec n\cdot\overrightarrow{AM}')
    assert module.plane_value(3, 0, 4) == 0
    assert module.plane_value(3, 0, 3) == 1
    # MAT0339 §10.5. Along the line the coordinate sum is 3 + 2t.
    for total, letter in ((4, 'P'), (6, 'R')):
        t = Fraction(total - 3, 2)
        point = (1 + 2 * t, t, 2 - t)
        assert sum(point) == total
        coordinates = ','.join(str(v) if v.denominator == 1 else rf'\tfrac{v.numerator}{v.denominator}'
                               for v in point)
        assert rf'3+2t={total}\quad\Longrightarrow\quad t=\tfrac{t.numerator}2' in source
        assert f'{letter}=({coordinates})' in source


@pytest.mark.parametrize(('lesson_id', 'method', 'expected'), [
    ('lire_et_appliquer_une_matrice', '_read_entry', r'a_{23}=6'),
    ('operations_sur_les_matrices', '_repeat_shear', r'A^3=\begin{pmatrix}1&3\\0&1\end{pmatrix}'),
    ('determinant_et_matrice_inverse', '_solve_with_inverse', r'A\binom21=\binom{2\cdot2+1}{2-1}=\binom51'),
])
def test_matrix_example_constructs_reveals_and_checks_answer(lesson_id, method, expected, monkeypatch):
    """Build the real TeX and exercise every bookmark with a local recorder."""
    _, scene_type = lesson(lesson_id)
    scene = scene_type()
    requests, marks, formulas = [], [], []

    def record(**kw):
        requests.append(kw)
        return nullcontext(None)

    def observe(*animations, **kwargs):
        for animation in animations:
            formulas.extend(getattr(item, 'tex_string', '') for item in animation.mobject.get_family())

    scene._voiceover_enabled = True
    monkeypatch.setattr(scene, 'voiceover', record)
    monkeypatch.setattr(scene, 'wait_until_bookmark', marks.append)
    monkeypatch.setattr(scene, 'play', observe)
    monkeypatch.setattr(scene, 'wait', lambda *args, **kwargs: None)
    if hasattr(scene, 'sync'):
        monkeypatch.setattr(scene, 'sync', lambda mark, _: marks.append(mark))
    getattr(scene, method)()
    request, = requests
    tts.validate_pronunciation(request['text'])
    assert request['subcaption'] == tts.strip_ssml(request['text'])
    assert marks and request['text'].count('<bookmark') == len(marks)
    assert all(f"<bookmark mark='{mark}'/>" in request['text'] for mark in marks)
    assert any(expected in formula for formula in formulas)
