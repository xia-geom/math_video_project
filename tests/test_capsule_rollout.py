"""Check authored course text and diagnostic answers offline, without synthesis."""
import ast
import math
from decimal import Decimal
from fractions import Fraction
from itertools import product

import pytest

from tools import tts
from tools.course_catalog import ROOT, load_catalog

LESSONS = load_catalog()[1]


def lesson_calls(entry):
    tree = ast.parse((ROOT / entry['scene_file']).read_text(encoding='utf-8'))
    scene = next(c for c in tree.body if isinstance(c, ast.ClassDef)
                 and c.name == entry['scene_class'])
    constants = {node.targets[0].id: node.value for node in [*tree.body, *scene.body]
                 if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
    cards = [c for c in ast.walk(scene) if isinstance(c, ast.Call)
             and getattr(c.func, 'id', '') in
             ('play_lesson_opening', 'play_chapter_outline', 'play_lesson_closing')]
    return constants, cards


@pytest.mark.parametrize('entry', LESSONS, ids=lambda e: e['lesson_id'])
def test_authored_plan_and_profile_are_used_for_the_entire_lesson(entry):
    constants, cards = lesson_calls(entry)
    for card in cards:
        override = next((k.value for k in card.keywords if k.arg == 'capsule_protocol'),
                        constants.get('capsule_protocol'))
        assert override is not None and ast.literal_eval(override) is True
    chapters = ast.literal_eval(constants['CHAPTERS'])
    cues = [c for c in cards if c.func.id == 'play_chapter_outline']
    if len(cues) == 1:
        assert ast.unparse(cues[0].args[3]) == 'CHAPTER_CUES[active]'
        spoken = ast.literal_eval(constants['CHAPTER_CUES'])
    else:
        spoken = [ast.literal_eval(c.args[3]) for c in
                  sorted(cues, key=lambda c: ast.literal_eval(c.args[2]))]
    assert len(spoken) == len(chapters)
    assert spoken[0].startswith('Dans cette capsule, nous allons ')
    for text in spoken:
        tts.validate_pronunciation(text)
    closing, = (c for c in cards if c.func.id == 'play_lesson_closing')
    recap, = (kw.value for kw in closing.keywords if kw.arg == 'recap_spoken')
    opening = recap.values[0] if isinstance(recap, ast.JoinedStr) else recap
    first = ast.literal_eval(opening)
    assert first.startswith('En résumé, ')
    assert first.removeprefix('En résumé, ')[0].islower()


def practice(entry):
    _, cards = lesson_calls(entry)
    closing = next(c for c in cards if c.func.id == 'play_lesson_closing')
    keywords = {k.arg: k.value for k in closing.keywords}
    reveal = keywords['solution']
    assert reveal.func.id == 'PracticeSolution'
    feedback = {k.arg: ast.literal_eval(k.value) for k in reveal.keywords}
    return (ast.literal_eval(closing.args[3]), ast.literal_eval(keywords['practice_spoken']),
            feedback)


@pytest.mark.parametrize('entry', [e for e in LESSONS if e['track'] == 'errors'],
                         ids=lambda e: e['lesson_id'])
def test_diagnostic_solution_has_a_separate_explanation(entry):
    question, prompt, answer = practice(entry)
    assert question != answer['formula'] and answer['insight'].strip()
    assert prompt != answer['spoken']
    for text in (prompt, answer['spoken']):
        tts.validate_pronunciation(text)
        assert tts.strip_ssml(text).strip()


def answer(lesson_id):
    entry = next(e for e in LESSONS if e['lesson_id'] == lesson_id)
    return practice(entry)[2]['formula']


def test_conditional_denominators_and_counting():
    conditional = answer('probabilites_conditionnelles_inversees')
    for denominator in [18, 6 + 3]:
        fraction = Fraction(6, denominator)
        assert rf'\frac{{6}}{{{denominator}}}=\frac{fraction.numerator}{fraction.denominator}' in conditional
    pairs = list(product(range(1, 7), repeat=2))
    favorable = [(x, y) for x, y in pairs if x + y > 10]
    for x, y in favorable:
        assert f'({x},{y})' in answer('issues_equiprobables')
    assert Fraction(len(favorable), len(pairs)) == Fraction(1, 12)
    assert r'=\frac1{12}' in answer('issues_equiprobables')
    strings = list(product([0, 1], repeat=8))
    count = sum(sum(s) >= 2 for s in strings)
    assert f'={count}' in answer('au_moins_un_complement')


def test_compounded_cost_and_integer_optimum():
    price = Decimal('84') * Decimal('1.15') * Decimal('.85')
    assert str(price.quantize(Decimal('.01'))).replace('.', '{,}') in answer('pourcentages_successifs')
    candidates = [(2*x+y, x, y) for x, y in product(range(6), range(1, 6)) if x+y <= 5.5]
    value, x, y = max(candidates)
    assert f'Q({x},{y})={value}' in answer('arrondi_optimum_entier')


def test_feasible_point_is_distinct_from_the_maximizer():
    entry = next(e for e in LESSONS if e['lesson_id'] == 'programmation_lineaire')
    constraints, prompt, feedback = practice(entry)
    _, cards = lesson_calls(entry)
    closing, = (c for c in cards if c.func.id == 'play_lesson_closing')
    assert '(3,2)' in ast.literal_eval(closing.args[4]) and 'trois et deux' in prompt
    assert r'x+y\le5' in constraints and 'z=3x+2y' in constraints
    feasible = [(3*x + 2*y, x, y) for x, y in product(range(5), range(4)) if x+y <= 5]
    assert (13, 3, 2) in feasible
    assert max(feasible) == (14, 4, 1)
    assert 'z(3,2)=13<14=z(4,1)' in feedback['formula']
    assert 'treize' in feedback['spoken'] and 'quatorze' in feedback['spoken']


def test_ambiguous_angle_and_shifted_sinusoid():
    first = math.degrees(math.asin(10 * math.sin(math.radians(40)) / 7))
    for angle in [first, 180 - first]:
        assert 40 + angle < 180
        assert f'{angle:.1f}'.replace('.', '{,}') in answer('cas_ambigu_sinus')
    assert r'h(8)=9+6\cos\left(\tfrac{3\pi}{2}\right)=9' in answer('extrema_demi_periode')
    for time, height in [(2, 15), (6, 3), (8, 9), (10, 15), (14, 3), (18, 15)]:
        assert 9 + 6 * math.cos(math.pi / 4 * (time - 2)) == pytest.approx(height)
