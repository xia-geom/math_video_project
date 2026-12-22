"""Exercise the authored workbook reveals and their French speech without Azure or TeX."""
import importlib
import json
from contextlib import nullcontext
from pathlib import Path

import pytest

from tools import tts
from tools.course_catalog import load_catalog, resolve


@pytest.fixture(scope="module")
def references():
    book_map = Path(__file__).resolve().parents[1] / "books/mat0339/curriculum/video-map.json"
    return load_catalog()[1], json.loads(book_map.read_text())["catalogue_references"]


@pytest.fixture
def capture(monkeypatch, references):
    manim = pytest.importorskip("manim")
    pytest.importorskip("manim_voiceover")
    from tools import teaching_chapters

    def exercise(lesson_id):
        entries, mapping = references
        entry = resolve(lesson_id, entries)
        module = importlib.import_module(".".join(Path(entry["scene_file"]).with_suffix("").parts))
        scene = object.__new__(getattr(module, entry["scene_class"]))
        scene._voiceover_enabled, scene.silent = True, False
        formulas, speech, headings, holds = [], [], [], []

        def voiceover(*, text, subcaption):
            tts.validate_pronunciation(text)
            assert subcaption == tts.strip_ssml(text)
            speech.append(tts.strip_ssml(tts.prepare_math_speech(text)))
            return nullcontext()

        def formula(tex, **kwargs):
            formulas.append(tex)
            return manim.Dot(radius=0.02)

        def heading(title):
            headings.append(title)
            return manim.Dot(radius=0.02).shift(2.75 * manim.UP)

        # Keep the scene's real narration and animation sequence. Only the
        # lettering is replaced, so this test has no TeX or font dependencies.
        target = teaching_chapters if hasattr(module, "play_formula_steps") else module
        monkeypatch.setattr(target, "MathTex", formula)
        monkeypatch.setattr(target, "capsule_heading", heading)
        monkeypatch.setattr(scene, "voiceover", voiceover)
        monkeypatch.setattr(scene, "play", lambda *args, **kwargs: None)
        monkeypatch.setattr(scene, "wait", holds.append)
        scene._workbook_example()
        target = mapping[lesson_id]["practice"]
        citation = headings[0].split(" · ")[0]
        assert citation.startswith(f"Cahier {target['section']} ")
        assert target["item"] in citation.split()
        assert "?" in speech[0] and holds[0] >= 8
        assert len(speech) == len(holds) >= 4
        return module, formulas, speech

    return exercise


def test_division_reverses_order_and_tests_both_sides(capture):
    _, tex, speech = capture("inequations_et_nombres_negatifs")
    assert tex[0] == "-3(2x-1)>5x+7" and "-11x>4" in tex[1]
    assert r"x<-\frac4{11}" in tex[2]
    assert "9>2" in tex[3] and r"3\not>7" in tex[3]
    assert "iks" in speech[2] and "exclut" in speech[3]


def test_square_factor_extraction_uses_a_nonnegative_root(capture):
    _, tex, _ = capture("racine_carree_et_valeur_absolue")
    assert tex[0] == r"\sqrt{180}-2\sqrt{20}+\sqrt{45}"
    assert tex[2].endswith(r"(6-4+3)\sqrt5=5\sqrt5")
    assert tex[3].endswith(r"|-6|\sqrt5=6\sqrt5")


def test_negative_power_distinguishes_the_sign_outside_the_base(capture):
    _, tex, speech = capture("operations_nombres_reels")
    assert r"\boxed{(-2)}^4=16" in tex[1] and r"-\boxed{2}^4" in tex[1]
    assert r"\frac{1}{(-2)^2}=\frac14" in tex[2] and r"-\frac1{2^2}=-\frac14" in tex[2]
    assert "non nulles" in speech[2]


def test_radical_domain_keeps_the_endpoint_but_removes_the_hole(capture):
    _, tex, speech = capture("domaine_et_image_d_une_fonction")
    assert r"\frac{\sqrt{x+2}}{x-1}" in tex[0]
    assert tex[-1].endswith(r"[-2,1[\,\cup\,]1,+\infty[")
    assert "inclus" in speech[1] and "cercle vide" in speech[2]


def test_readings_belong_to_the_graph_actually_drawn(capture):
    module, tex, speech = capture("lire_les_proprietes_d_un_graphe")
    for narration in module.SCRIPT.values():
        tts.validate_pronunciation(narration)
    assert "i grec" in tts.prepare_math_speech(module.SCRIPT["S2_even"])
    assert "strictement positif" in module.SCRIPT["S2_periodic"]
    assert "plus petite période" in module.SCRIPT["S2_periodic"]
    assert "un seul point" in module.SCRIPT["S3_not_periodic"]
    points = module.WORKBOOK_POINTS
    assert points[0][0] == -3 and min(points, key=lambda p: p[1]) == (4, -3)
    peaks = [p for a, p, b in zip(points, points[1:], points[2:]) if a[1] < p[1] > b[1]]
    assert peaks == [(-1, 2), (2, 3)] and "aussi global" in speech[2]
    roots = [x - y * (u - x) / (v - y) for (x, y), (u, v) in zip(points, points[1:]) if y*v < 0]
    assert roots == [-2, 3] and "f(-2)=f(3)=0" in tex
    assert points[2] == (1, 1) and r"f(0)=\frac{2+1}{2}=\frac32" in tex


def test_absolute_value_connects_the_two_rules_and_table(capture):
    _, tex, speech = capture("fonction_definie_par_morceaux")
    assert r"x<2:\quad -(x-2)+1=3-x" in tex
    assert r"x\ge2:\quad (x-2)+1=x-1" in tex
    row = "f(x)&" + "&".join(str(abs(x-2)+1) for x in range(5))
    assert any(row in formula for formula in tex)
    assert "(2,1)" in tex[-1] and "deuxième règle" in speech[-1]


def test_quotient_keeps_the_original_domain_after_simplification(capture):
    _, tex, speech = capture("operations_sur_les_fonctions")
    assert r"D=[-1,2[\,\cup\,]2,+\infty[" in tex[1]
    assert r"g(x)\ne0" in tex[2]
    assert r"(x-2)\sqrt{x+1}" in tex[3] and tex[3].endswith(r"x\in D")
    assert "gé n’y est pas définie" in speech[3]
