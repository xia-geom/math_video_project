"""Regression checks for MAT0339 examples in the functions lessons, offline."""

from contextlib import nullcontext
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import pytest

from tools import tts
from tools.course_catalog import load_catalog, resolve


def lesson(lesson_id):
    pytest.importorskip("manim")
    pytest.importorskip("manim_voiceover")
    entry = resolve(lesson_id, load_catalog()[1])
    module = import_module(".".join(Path(entry["scene_file"]).with_suffix("").parts))
    return module, getattr(module, entry["scene_class"])


def formula_rows(lesson_id, monkeypatch):
    """Exercise the actual narration adapter, without using TeX or Azure."""
    module, scene_class = lesson(lesson_id)
    scene = object.__new__(scene_class)
    scene._voiceover_enabled = True
    monkeypatch.setattr(scene, "voiceover", lambda **kw: nullcontext(kw))
    formulas, speech = [], []

    def capture(scene, heading, rows, *, narration):
        for formula, spoken, hold in rows:
            assert hold > 0
            with narration(spoken) as request:
                tts.validate_pronunciation(request["text"])
                assert request["subcaption"] == tts.strip_ssml(request["text"])
                formulas.append(formula)
                speech.append(tts.prepare_math_speech(request["text"]))

    monkeypatch.setattr(module, "play_formula_steps", capture)
    scene._workbook_example()
    return formulas, speech


def test_composition_order_at_same_input(monkeypatch):
    formulas, _ = formula_rows("composition_de_fonctions", monkeypatch)
    assert formulas[1].endswith("=2x^2-1")
    assert formulas[2].endswith("=(2x-3)^2+1")
    assert r"0\xrightarrow{g}1\xrightarrow{f}-1" in formulas[3]
    assert r"0\xrightarrow{f}-3\xrightarrow{g}10" in formulas[3]


def test_square_inverse_uses_both_domain_restrictions(monkeypatch):
    formulas, speech = formula_rows("fonction_reciproque", monkeypatch)
    assert r"\sqrt{(-2)^2}=\sqrt{4}=2\ne-2" == formulas[0]
    assert r"\sqrt{x^2}=|x|" == formulas[1]
    assert formulas[2].startswith(r"x\ge 0") and "f^{-1}(f(x))" in formulas[2]
    assert formulas[3].startswith(r"y\ge 0") and "f(f^{-1}(y))" in formulas[3]
    assert speech[3].count("i grec") == 2


def test_parabola_minimum_and_graphical_bound():
    module, _ = lesson("racines_et_hauteur_zero")
    for x in (Fraction(n, 2) for n in range(-8, 7)):
        assert module.workbook_height(x) == 2 * (x + 1) ** 2 + 3
        assert (module.workbook_height(x) == 3) == (x == -1)


def test_multiplicity_table_uses_consistent_decimals_and_signs():
    module, _ = lesson("multiplicite_des_racines")
    header, *rows = module.WORKBOOK_ROWS
    inputs = [Fraction(x.removeprefix("x=").replace("{,}", ".")) for x in header[1:-1]]
    assert inputs == [Fraction(9, 10), 1, Fraction(11, 10)]
    assert len(rows) == 3
    for power, row in enumerate(rows, 1):
        values = [Fraction(s.replace("{,}", ".")) for s in row[1:-1]]
        assert values == [(x - 1) ** power for x in inputs]
        assert ("traverse" in row[-1]) == (power % 2 == 1)


def test_square_completion_preserves_the_leading_coefficient(monkeypatch):
    formulas, _ = formula_rows("completer_le_carre", monkeypatch)
    assert "2x^2-8x+5=2(x^2-4x)+5" in formulas[0]
    assert "2(x-2)^2-8+5=2(x-2)^2-3" in formulas[2]
    assert formulas[3] == "2(x^2-4x+4)-3=2x^2-8x+5"
    assert "S(2,-3)" in formulas[4] and formulas[4].endswith(r"f(x)\ge f(2)=-3")


@pytest.mark.parametrize("lesson_id", [
    "fonction_reciproque", "racines_et_hauteur_zero", "multiplicite_des_racines",
])
def test_full_captions_cover_spoken_steps_without_markup(lesson_id, monkeypatch):
    module, scene_class = lesson(lesson_id)
    scene = object.__new__(scene_class)
    scene._voiceover_enabled = True
    monkeypatch.setattr(scene, "voiceover", lambda **kw: nullcontext(kw))
    for item in module.SCRIPT:
        with scene.narrated(item) as request:
            tts.validate_pronunciation(request["text"])
            assert request["subcaption"] == tts.strip_ssml(request["text"])
            assert "<" not in request["subcaption"]


def test_rational_graph_respects_both_exclusions():
    module, _ = lesson("fonctions_rationnelles")
    for excluded in (-2, 3):
        with pytest.raises(ValueError):
            module.workbook_value(excluded)
    assert module.workbook_value(2) == 0
    for sign in (-1, 1):
        offset = Fraction(sign, 1000)
        x = -2 + offset
        value = module.workbook_value(x)
        assert value == (x*x - 4) / (x*x - x - 6)
        assert abs(value - Fraction(4, 5)) < abs(offset)
        assert module.workbook_value(3 + offset) == 1 + 1 / offset
