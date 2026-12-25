"""Check the authored mathematics and the actual speech requests without Azure."""
from __future__ import annotations

import importlib
import math
from contextlib import nullcontext
from pathlib import Path

import pytest

from tools import tts
from tools.course_catalog import load_catalog, resolve


def load_lesson(lesson_id, monkeypatch):
    pytest.importorskip("manim")
    pytest.importorskip("manim_voiceover")
    entry = resolve(lesson_id, load_catalog()[1])
    module = importlib.import_module(".".join(Path(entry["scene_file"]).with_suffix("").parts))
    scene = object.__new__(getattr(module, entry["scene_class"]))
    scene._voiceover_enabled = True
    monkeypatch.setattr(scene, "voiceover", lambda **kw: nullcontext(kw))
    return module, scene


def capture_steps(module, monkeypatch):
    formulas, speech = [], []

    def capture(scene, heading, rows, *, narration):
        for tex, text, hold in rows:
            assert hold > 0
            with narration(text) as request:
                tts.validate_pronunciation(request["text"])
                assert request["subcaption"] == tts.strip_ssml(request["text"])
                formulas.append(tex)
                speech.append(tts.prepare_math_speech(request["text"]))

    monkeypatch.setattr(module, "play_formula_steps", capture)
    return formulas, speech


def test_real_coefficients_signed_substitution_and_degree(monkeypatch):
    module, scene = load_lesson("variables_et_polynomes", monkeypatch)
    formulas, speech = capture_steps(module, monkeypatch)
    scene._monomials()
    scene._total_degree()
    assert r"a\in\mathbb{R}" in formulas[0] and r"k\in\{0,1,2,\ldots\}" in formulas[0]
    assert r"x^{-1}" in formulas[2] and r"x^{1/2}" in formulas[2]
    assert r"3x^2y-5xy^2+7" in formulas[3]
    assert r"\max(3,3,0)=3" in formulas[5]
    x, y = module.WORKBOOK_POINT
    assert (x, y) == (2, -1)
    assert formulas[-1].endswith(f"=-12-10+7={3*x*x*y - 5*x*y*y + 7}")
    assert "i grec" in " ".join(speech)
    assert "valeurs. Elle" in module.spoken_caption(module.SSML_1A)
    assert "polynôme nul" in module.spoken_caption(module.SSML_3E)


def test_slider_names_the_stops_and_matches_each_input_to_its_own_result(monkeypatch):
    module, _ = load_lesson("variables_et_polynomes", monkeypatch)
    from tools.teaching_voiceover import split_at_bookmarks

    assert module.SLIDER_STOPS == (-3, 3, -1, 2)
    parts = split_at_bookmarks(module.SSML_1A)
    assert [p["mark"] for p in parts] == ["stop_1", "stop_2", "stop_3", None]
    for number, part in zip(module.SLIDER_STOPS, parts, strict=True):
        assert module._fr(number) in module.spoken_caption(part["ssml"])
    example = split_at_bookmarks(module.SSML_2A)
    assert [p["mark"] for p in example] == ["value_0", "value_1", "value_2", None]
    for (x, y), part in zip(module.EVAL_POINTS, example[1:], strict=True):
        assert f"Si x vaut {module._fr(x)}, le résultat est {module._fr(y)}." in module.spoken_caption(part["ssml"])
        assert y == module.EXPR_A * x + module.EXPR_B


def test_negative_factor_scales_before_reflecting_the_manual_example(monkeypatch):
    module, scene = load_lesson("inequations_et_nombres_negatifs", monkeypatch)
    formulas, speech = capture_steps(module, monkeypatch)
    scene._negative_factor()
    assert formulas[0] == r"-4<1,\qquad -3=3\times(-1)"
    assert formulas[1].endswith("-12<3") and 3 * -4 < 3 * 1
    assert formulas[2].endswith("12>-3") and -3 * -4 > -3 * 1
    assert "conserve l’ordre" in speech[1] and "moins un" in speech[2]


def test_quadratic_candidate_fits_all_five_points(monkeypatch):
    module, scene = load_lesson("modeles_affines_et_quadratiques", monkeypatch)
    formulas, _ = capture_steps(module, monkeypatch)
    scene._workbook_model()
    values = [2, 7, 14, 23, 34]
    assert "&".join(map(str, values)) in formulas[0]
    assert [v - x*x for x, v in enumerate(values)] == [2, 6, 10, 14, 18]
    assert r"2,\ 6,\ 10,\ 14,\ 18" in formulas[2]
    assert r"f(x)=x^2+4x+2" in formulas[-1]
    assert [x*x + 4*x + 2 for x in range(5)] == values


def test_quadratic_coefficient_and_affine_limit_match_workbook_4_2_a(monkeypatch):
    module, scene = load_lesson("modeles_affines_et_quadratiques", monkeypatch)
    calls = []
    monkeypatch.setattr(module, "play_lesson_closing", lambda *a, **kw: calls.append((a, kw)))
    scene._close_lesson()
    (args, kwargs), = calls
    assert r"ax^2-8x+5" in args[3] and r"a\in\mathbb{R}" in args[3]
    answer = kwargs["solution"]
    assert r"a\ne0" in answer.formula and r"\deg f=2" in answer.formula
    assert r"a=0" in answer.formula and "f(x)=-8x+5" in answer.formula
    for spoken in (kwargs["practice_spoken"], answer.spoken):
        tts.validate_pronunciation(spoken)
    for a in (-2, 0, 3):
        values = [a*x**2 - 8*x + 5 for x in (0, 1, 2)]
        assert values[2] - 2*values[1] + values[0] == 2*a


def test_real_power_extension_precedes_the_inverse(monkeypatch):
    module, scene = load_lesson("exponentielles_et_logarithmes", monkeypatch)
    formulas, speech = capture_steps(module, monkeypatch)
    scene._real_exponents()
    assert r"u=\sqrt{2}=2^{1/2}" in formulas[1]
    assert r"b^{p/q}=\sqrt[q]{b^p}" in formulas[3]
    assert r"8^{-2/3}=\frac14" in formulas[4]
    assert 2**1.4142 < 2**math.sqrt(2) < 2**1.4143
    assert r"2^{1{,}4142}<2^{\sqrt2}<2^{1{,}4143}" in formulas[5]
    assert "On admet" in speech[5]
    assert "b>0" in formulas[-1] and r"b\ne1" in formulas[-1]


def test_logarithm_practice_matches_workbook_6_2_b(monkeypatch):
    module, scene = load_lesson("exponentielles_et_logarithmes", monkeypatch)
    calls = []
    monkeypatch.setattr(module, "play_lesson_closing", lambda *a, **kw: calls.append((a, kw)))
    scene._finish_lesson()
    (args, kwargs), = calls
    assert args[3] == "5^x=17"
    assert "entiers consécutifs" in args[4] and "millième" in kwargs["practice_spoken"]
    answer = kwargs["solution"]
    assert r"5^1<17<5^2" in answer.formula and r"1<x<2" in answer.formula
    assert r"\frac{\ln 17}{\ln 5}" in answer.formula
    assert f"{math.log(17, 5):.3f}".replace(".", "{,}") in answer.formula
    tts.validate_pronunciation(answer.spoken)


@pytest.mark.parametrize("lesson_id", [
    "modeles_affines_et_quadratiques", "permutation_arrangement_combinaison",
])
def test_full_captions_preserve_written_variables(monkeypatch, lesson_id):
    module, scene = load_lesson(lesson_id, monkeypatch)
    for item in module.SCRIPT_SEGMENTS:
        with scene.narrated(item) as request:
            tts.validate_pronunciation(request["text"])
            assert request["subcaption"] == tts.strip_ssml(item["ssml"])
            assert "<" not in request["subcaption"]


def test_counting_quotients_are_exact(monkeypatch):
    module, _ = load_lesson("permutation_arrangement_combinaison", monkeypatch)
    assert "liste vide" in module.SCRIPT_SEGMENTS[1]["ssml"]
    assert "sans arrondi" in module.SCRIPT_SEGMENTS[2]["ssml"]
    assert math.perm(5, 3) == math.comb(5, 3) * math.factorial(3) == 60
    words, _ = load_lesson("repetitions_en_denombrement", monkeypatch)
    assert "sans arrondi" in words.SCRIPT["banana_formula"]
    assert math.factorial(6) == 180 * math.factorial(2)**2
