"""Check what the lessons display and request for speech, without cloud access."""
from __future__ import annotations

import importlib
import math
from contextlib import nullcontext
from pathlib import Path

import pytest

from tools import tts
from tools.course_catalog import load_catalog, resolve


def capture(lesson_id, monkeypatch):
    """Exercise scene code with real geometry, replacing TeX glyphs and playback."""
    manim = pytest.importorskip("manim")
    pytest.importorskip("manim_voiceover")
    from tools import teaching_chapters

    entry = resolve(lesson_id, load_catalog()[1])
    module = importlib.import_module(".".join(Path(entry["scene_file"]).with_suffix("").parts))
    scene = object.__new__(getattr(module, entry["scene_class"]))
    formulas, reveals, speech = [], [], []

    def formula(tex, *args, **kwargs):
        formulas.append(tex)
        return manim.Dot(radius=0.07)

    def request(*, text, subcaption):
        tts.validate_pronunciation(text)
        assert subcaption == tts.strip_ssml(text)
        speech.append(subcaption)
        return nullcontext()

    def explain(text, *objects, **kwargs):
        tts.validate_pronunciation(text)
        speech.append(tts.strip_ssml(text))
        reveals.extend(objects)

    def play(*animations, **kwargs):
        for animation in animations:
            if isinstance(animation, manim.FadeIn):
                reveals.append(animation.mobject)
            elif isinstance(animation, manim.LaggedStart):
                reveals.extend(part.mobject for part in animation.animations)

    monkeypatch.setattr(module, "MathTex", formula)
    monkeypatch.setattr(teaching_chapters, "MathTex", formula)
    scene._voiceover_enabled = True
    scene.voiceover = request
    scene.formula = formula
    scene.play = play
    scene.wait = lambda *_: None
    scene.new_page = lambda *_: None
    scene.explain = explain
    return module, scene, formulas, reveals, speech


def test_tree_counts_complete_paths_before_and_after_restriction(monkeypatch):
    module, scene, formulas, _, speech = capture("principe_fondamental_du_denombrement", monkeypatch)
    scene.count_paths()
    leaves = [f"{letter}{n}" for letter in "ABC" for n in range(1, 5)]
    assert [s for s in formulas if s in leaves] == leaves
    assert formulas[-2:] == [r"4+4+4=3\times4=12", "4+4+3=11"]
    assert "lettre C" in speech[-2]
    for item in module.SCRIPT:
        with scene.narrated(item):
            pass


def test_grid_highlights_exactly_the_five_ordered_pairs(monkeypatch):
    module, scene, formulas, reveals, _ = capture("modeles_probabilistes", monkeypatch)
    scene.two_dice()
    _, grid, _, _, highlights, _, _ = reveals
    cells = [item for item in grid if isinstance(item, module.Square)]
    assert len(cells) == 36
    pairs = [(i, j) for i in range(1, 7) for j in range(1, 7) if i + j == 8]
    assert len(highlights) == len(pairs)
    for highlight, (i, j) in zip(highlights, pairs, strict=True):
        assert highlight.get_center() == pytest.approx(cells[(i - 1) * 6 + j - 1].get_center())
        assert f"({i},{j})" in formulas[-2]
    assert formulas[-1] == r"P(A)=\frac{5}{36}"


def test_signed_displacements_cancel_on_both_axes(monkeypatch):
    _, scene, formulas, _, speech = capture("vecteurs_deplacement_et_composantes", monkeypatch)
    scene.return_trip()
    assert formulas[0] == r"A(-2,3),\qquad B(4,-1)"
    assert formulas[1].endswith("=(6,-4)")
    assert formulas[2].endswith("=(-6,4)")
    assert formulas[3].endswith("=(0,0)")
    assert "point A" in speech[0] and "point B" in speech[0]


def test_principal_angle_uses_the_right_semicircle(monkeypatch):
    _, scene, formulas, reveals, _ = capture("fonctions_trigonometriques_inverses", monkeypatch)
    scene.principal_angle()
    circle, _, chord, _, principal, _ = reveals
    radius = circle[0].radius
    for point, angle in ((chord.get_start(), 5 * math.pi / 6), (chord.get_end(), math.pi / 6)):
        relative = (point - circle[0].get_center()) / radius
        assert relative[:2] == pytest.approx([math.cos(angle), 0.5])
    assert principal[0].start_angle == -math.pi / 2
    assert principal[0].angle == math.pi
    assert formulas[-1].endswith(r"=\frac{\pi}{6}")


def test_alternating_arcs_measure_half_the_circumference(monkeypatch):
    module, scene, formulas, reveals, speech = capture("aire_du_cercle", monkeypatch)
    scene.half_circumference(1.3, module.DOWN)
    rotations, apexes = module.row_target(1.3, 12, module.DOWN)
    # Dot (used for the stand-in formula labels) is itself an Arc subclass.
    upper = [obj for obj in reveals if type(obj) is module.Arc]
    assert len(upper) == 6
    for arc, index in zip(upper, range(1, 12, 2), strict=True):
        assert arc.arc_center == pytest.approx(apexes[index])
        assert arc.start_angle == pytest.approx(rotations[index])
        assert math.sin(arc.start_angle + arc.angle / 2) == pytest.approx(1)
    assert sum(arc.radius * arc.angle for arc in upper) == pytest.approx(1.3 * math.pi)
    assert formulas[-1].endswith(r"=\pi r")
    assert "plus courte" in speech[-1]
    for item in module.script:
        with scene.narrated(item):
            pass


def test_application_keeps_the_hypotenuse_and_both_angles(monkeypatch):
    module, scene, formulas, reveals, _ = capture("pythagore_par_les_aires", monkeypatch)
    scene.right_triangle()
    corner, top, tip = reveals[1][0].get_vertices()
    assert math.dist(corner, top) / math.dist(corner, tip) == pytest.approx(5 / 12)
    assert r"x=\sqrt{144}=12<13" in formulas
    alpha = math.degrees(math.asin(5 / 13))
    for actual, angle in zip(formulas[-2:], [alpha, 90 - alpha], strict=True):
        assert f"{angle:.2f}".replace(".", "{,}") in actual
    assert "angle plat" in module.script[4]


def test_inclusive_bounds_and_exponent_scope(monkeypatch):
    _, scene, formulas, _, _ = capture("notation_sigma", monkeypatch)
    scene.sum_of_squares()
    values = range(2, 6)
    assert formulas[0] == r"\sum_{i=2}^{5} i^2"
    assert "5-2+1=4" in formulas[1]
    assert formulas[2].endswith(f"={sum(i * i for i in values)}")
    assert formulas[3].endswith(f"={sum(values)**2}")
