"""Check authored course text and diagnostic answers offline, without synthesis."""
import ast
import math
from decimal import Decimal
from fractions import Fraction
from itertools import permutations, product

import pytest

from tools import tts
from tools.course_catalog import ROOT, load_catalog
from tools.lesson_practice import load_practice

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
    solution, = (kw.value for kw in closing.keywords if kw.arg == 'solution')
    assert solution.func.id == 'PracticeSolution'
    values = {kw.arg: kw.value for kw in solution.keywords}
    assert ast.literal_eval(values['formula']).strip()
    assert ast.literal_eval(values['insight']).strip()
    assert 'spoken' in values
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
    _, calls = lesson_calls(entry)
    closing, = (c for c in calls if c.func.id == 'play_lesson_closing')
    solution, = (k.value for k in closing.keywords if k.arg == 'solution')
    formula, = (k.value for k in solution.keywords if k.arg == 'formula')
    return ast.literal_eval(formula)


def prompt(lesson_id):
    entry = next(e for e in LESSONS if e['lesson_id'] == lesson_id)
    constants, calls = lesson_calls(entry)
    closing, = (c for c in calls if c.func.id == 'play_lesson_closing')
    formula, task = closing.args[3:5]
    return tuple(ast.literal_eval(constants[node.id] if isinstance(node, ast.Name) else node)
                 for node in (formula, task))


def test_closing_exercise_does_not_copy_an_earlier_practice_premise():
    for lesson_id, earlier in load_practice().items():
        final, _ = prompt(lesson_id)
        assert ''.join(final.split()) != ''.join(earlier['premise'].split()), lesson_id

    arithmetic = 'operations_nombres_reels'
    assert prompt(arithmetic)[0] == r'(-3)^2-\frac56\div\frac5{12}'
    value = (-3)**2 - Fraction(5, 6) / Fraction(5, 12)
    assert answer(arithmetic).endswith(f'=9-2={value}')


def test_new_numerator_changes_the_height_of_the_hole():
    lesson_id = 'fonctions_rationnelles'
    assert prompt(lesson_id)[0] == r'S(x)=\frac{(x+2)(x-1)}{x^2-x-6}'
    for x in (-4, -3, -2, -1, 0, 3, 4):
        denominator = x*x - x - 6
        if x in (-2, 3):
            assert denominator == 0
        else:
            assert Fraction((x+2)*(x-1), denominator) == Fraction(x-1, x-3)
    limit = Fraction(-2-1, -2-3)
    assert answer(lesson_id).endswith(rf'=\frac{limit.numerator}{limit.denominator}')


def test_signs_and_boundary_values():
    def polynomial(y):
        return 3*2**2*y - 5*2*y**2 + 7

    assert polynomial(-1) == -15
    substitution = answer('variables_et_polynomes')
    assert substitution.startswith('Q(2,1)=') and substitution.endswith(f'={polynomial(1)}')
    assert r'x\ge -2' in answer('inequations_et_nombres_negatifs')
    for x in (-3, -2, -1):
        assert (-3*x + 2 <= 8) == (x >= -2)
    assert math.sqrt((-5)**2) == 5
    assert r'|-5|=5' in answer('racine_carree_et_valeur_absolue')
    assert [u for u in range(-6, 7) if u*u == 25] == [-5, 5]
    assert r'u\in\{-5,5\}' in answer('racine_carree_et_valeur_absolue')


def test_domains_of_division_and_choice_of_inverse_branch():
    for shift, lesson_id in [(2, 'domaine_et_image_d_une_fonction'), (1, 'operations_sur_les_fonctions')]:
        assert rf']-{shift},+\infty[' in answer(lesson_id)
        for x in (-shift-1, -shift, -shift+1, 2):
            assert (x + shift >= 0 and math.sqrt(x + shift) != 0) == (x > -shift)
    inverse = answer('fonction_reciproque')
    assert r'f^{-1}(9)=-3' in inverse and r'-\sqrt{t}' in inverse and r't\ge0' in inverse
    for x in (-5, -3, -1, 0):
        assert -math.sqrt(x**2) == x


def test_graph_transformations_and_order_of_composition():
    xs = range(-4, 7)
    assert max((4-(x-1)**2, x) for x in xs) == (4, 1)
    assert 'g(1)=4' in answer('lire_les_proprietes_d_un_graphe')
    assert [x for x in xs if abs(x-2)+1 == 3] == [0, 4]
    assert r'x=0\ \text{ ou }\ x=4' in answer('fonction_definie_par_morceaux')

    def f(x):
        return 2*x - 3

    def g(x):
        return x*x + 1

    composition = answer('composition_de_fonctions')
    assert f'f(g(2))=f({g(2)})={f(g(2))}' in composition
    assert f'g(f(2))=g({f(2)})={g(f(2))}' in composition
    assert [x for x in xs if 2*(x+1)**2 == 0] == [-1]
    assert 'x=-1' in answer('racines_et_hauteur_zero')
    for x in xs:
        assert 2*x*x - 8*x + 5 == 2*(x-2)**2 - 3
    assert 'k=5-8=-3' in answer('completer_le_carre')


def test_odd_and_even_multiplicity_on_the_same_graph():
    def p(x):
        return (x-1)**3 * (x+2)**2

    assert prompt('multiplicite_des_racines')[0] == 'p(x)=(x-1)^3(x+2)^2'
    feedback = answer('multiplicite_des_racines')
    for root, multiplicity in [(-2, 2), (1, 3)]:
        assert p(root) == 0
        assert (p(root-.1) * p(root+.1) < 0) == (multiplicity % 2 == 1)
        assert rf'x={root}\ \text{{(multiplicité {multiplicity})}}' in feedback


def test_restricted_choices_and_group_sizes():
    choices, _ = prompt('principe_fondamental_du_denombrement')
    assert 'A,B : 0,1,2,3' in choices and 'C : 0,1' in choices
    pairs = [(a, b) for a, b in product('ABC', range(4)) if a != 'C' or b < 2]
    assert answer('principe_fondamental_du_denombrement').endswith(f'={len(pairs)}')
    assert math.perm(13, 5) == math.factorial(5) * math.comb(13, 5) == 154440
    assert r'\frac{154\,440}{120}=1\,287' in answer('permutation_arrangement_combinaison')
    word, _ = prompt('repetitions_en_denombrement')
    assert word == r'\text{ANANAS}'
    words = set(permutations('ANANAS'))
    assert len(words)*math.factorial(3)*math.factorial(2) == math.factorial(6)
    assert answer('repetitions_en_denombrement').endswith(f'={len(words)}')


def test_displacements_and_midpoint_recovery():
    assert answer('vecteurs_deplacement_et_composantes').endswith(f'=({-2+6},{3-4})')
    vector = answer('operations_sur_les_vecteurs')
    assert rf'\vec u-\vec v=(2+5,-3-4)=({2-(-5)},{-3-4})' in vector
    assert rf'-2\vec v=({-2*(-5)},{-2*4})' in vector
    a = (-2, -1)
    m = (1, Fraction(-1, 2))
    b = tuple(2*mean - start for start, mean in zip(a, m))
    assert b == (4, 0)
    assert r'M=\left(1,-\tfrac12\right)' in prompt('vecteurs_dans_r2_et_r3')[0]
    midpoint = answer('vecteurs_dans_r2_et_r3')
    assert r'x_B=2\cdot1-(-2)=4' in midpoint and r'y_B=2\left(-\tfrac12\right)-(-1)=0' in midpoint


def test_columns_product_order_and_inverse_check():
    def multiply(left, right):
        return [[sum(x*y for x, y in zip(row, col)) for col in zip(*right)] for row in left]

    assert multiply([[2, -1], [1, 3]], [[0], [1]]) == [[-1], [3]]
    assert answer('lire_et_appliquer_une_matrice').endswith(r'=\begin{pmatrix}-1\\3\end{pmatrix}')
    a, b = [[1, 2], [0, 1]], [[2, 0], [3, -1]]
    products = answer('operations_sur_les_matrices')
    assert multiply(a, b)[0][0] == 8 and r'1\cdot2+2\cdot3=8' in products
    assert multiply(b, a)[0][0] == 2 and r'2\cdot1+0\cdot0=2' in products
    m, inverse = [[2, 1], [5, 3]], [[3, -1], [-5, 2]]
    assert multiply(m, inverse) == multiply(inverse, m) == [[1, 0], [0, 1]]
    assert r'A^{-1}=\begin{pmatrix}3&-1\\-5&2\end{pmatrix}' in answer('determinant_et_matrice_inverse')


def test_quarter_turn_heights_area_side_and_inclusive_sum():
    angles = [math.pi/2, 5*math.pi/2]
    assert angles[1] - angles[0] == pytest.approx(math.tau)
    assert [math.sin(t) for t in angles] == pytest.approx([1, 1])
    graph = answer('du_cercle_unite_a_la_fonction_sinus')
    assert r'\tfrac{\pi}{2},1' in graph and r'\tfrac{5\pi}{2},1' in graph
    assert r'3\pi\cdot3=9\pi\ \mathrm{cm}^2' in answer('aire_du_cercle')
    assert math.isqrt(17**2 - 15**2) == 8
    assert r'17^2-15^2=289-225=64' in answer('pythagore_par_les_aires')
    assert answer('pythagore_par_les_aires').endswith('x=8')
    series, _ = prompt('notation_sigma')
    assert series == r'\sum_{i=0}^{3}i^2'
    assert answer('notation_sigma').endswith(f'={sum(i*i for i in range(4))}')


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
    with_replacement = list(product(range(5), repeat=2))
    without_replacement = list(permutations(range(5), 2))
    for draws in (without_replacement, with_replacement):
        ratio = Fraction(sum(a < 3 and b < 3 for a, b in draws), len(draws))
        assert rf'\frac{ratio.numerator}{{{ratio.denominator}}}' in answer('tirages_sans_remise')
    strings = list(product([0, 1], repeat=8))
    count = sum(sum(s) >= 2 for s in strings)
    assert f'={count}' in answer('au_moins_un_complement')


def test_compounded_cost_and_integer_optimum():
    price = Decimal('80') * Decimal('1.25') * Decimal('.75')
    assert 100*(80-price)/80 == Decimal('6.25')
    assert answer('pourcentages_successifs').endswith(rf'100\times0{{,}}75={price:.0f}')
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


def test_degree_setting_and_radian_argument_are_distinguished_in_writing():
    formula, task = prompt('degres_radians_formules')
    assert r'(\pi/4)^\circ' in formula and 'radians' in task
    rounded = f'{math.cos(math.radians(math.pi/4)):.4f}'.replace('.', '{,}')
    assert rounded in formula
    assert math.cos(math.pi/4) == pytest.approx(math.sqrt(2)/2)
    assert r'\cos(45^\circ)=\frac{\sqrt2}{2}' in answer('degres_radians_formules')


def test_signed_component_reverses_but_the_projection_is_unchanged():
    formula, task = prompt('projection_signee_longueur')
    assert r'\vec w=-\vec v' in formula and 'sens' in task
    for sign in (1, -1):
        x, y = sign, 2 * sign
        component = Fraction(3*x + 4*y, x*x + y*y)
        assert component == Fraction(11*sign, 5)
        assert (x*component, y*component) == (Fraction(11, 5), Fraction(22, 5))
    assert r'\frac{-11}{5}(-1,-2)' in answer('projection_signee_longueur')


def test_changed_conditions_in_diagnostic_questions():
    xs = range(-6, 7)
    assert [x for x in xs if x*x == 9] == [-3, 3]
    assert [x for x in xs if x*x == 9 and x <= 0] == [-3]
    assert r'x\le0\quad\Longleftrightarrow\quad x=-3' in answer('implication_et_equivalence')

    assert [x for x in xs if x*(x-1) == 5*(x-1)] == [1, 5]
    assert r'x\in\{1,5\}' in answer('division_par_inconnue')
    assert math.log(2+2) == pytest.approx(2*math.log(2))
    assert math.log(2+3) != pytest.approx(math.log(2)+math.log(3))
    assert r'\ln(2+2)=\ln 4=\ln(2\times2)' in answer('logarithme_somme')

    for x in xs:
        y = 3*x-4
        assert -6*x + 2*y == -8
    system = answer('determinant_nul_compatibilite')
    assert r'k=-8:\ S=d_1' in system and r'k\ne-8:\ S=\varnothing' in system


def test_composition_in_the_diagnostic_uses_a_new_input():
    def f(x):
        return 2*x-3

    def g(x):
        return x*x+1

    both = answer('ordre_de_composition')
    assert f'f(g(-1))=f({g(-1)})={f(g(-1))}' in both
    assert f'g(f(-1))=g({f(-1)})={g(f(-1))}' in both


def test_disjoint_draws_and_a_fixed_medallist():
    a, b = {1, 2, 3}, {4, 5, 6, 7}
    assert not a & b
    assert Fraction(len(a), 10) * Fraction(len(b), 10) == Fraction(3, 25)
    assert r'0\ne\frac3{10}\times\frac4{10}=\frac3{25}' in answer('independance_incompatibilite')

    podiums = [(0, silver, bronze) for silver, bronze in permutations(range(1, 8), 2)]
    committees = {frozenset(p) for p in podiums}
    assert (len(podiums), len(committees)) == (42, 21)
    assert r'\binom72=\frac{42}{2!}=21' in answer('comite_ou_podium')


def test_wave_velocity_agrees_with_the_phase_and_units():
    _, task = prompt('periode_longueur_onde')
    assert 'mètres' in task and 'secondes' in task
    assert 'x=x_0-10t' in answer('periode_longueur_onde')
    for t in (0, .1, 1.3):
        crest = 1.25 - 10*t
        assert 2*math.pi/5*crest + 4*math.pi*t == pytest.approx(math.pi/2)
    assert 18/60 * math.tau == pytest.approx(3*math.pi/5)
    angular = answer('frequence_vitesse_angulaire')
    assert r'\frac{3\pi}{5}' in angular and r'\frac{6\pi}{5}' in angular
    assert 2*18/60 * math.tau == pytest.approx(6*math.pi/5)


def test_ambiguous_angle_and_shifted_sinusoid():
    _, task = prompt('extrema_demi_periode')
    assert 'sinusoïde' in task.lower() and 'consécutifs' in task
    first = math.degrees(math.asin(10 * math.sin(math.radians(40)) / 7))
    for angle in [first, 180 - first]:
        assert 40 + angle < 180
        assert f'{angle:.1f}'.replace('.', '{,}') in answer('cas_ambigu_sinus')
    assert r'h(8)=9+6\cos\left(\tfrac{3\pi}{2}\right)=9' in answer('extrema_demi_periode')
    for time, height in [(2, 15), (6, 3), (8, 9), (10, 15), (14, 3), (18, 15)]:
        assert 9 + 6 * math.cos(math.pi / 4 * (time - 2)) == pytest.approx(height)
