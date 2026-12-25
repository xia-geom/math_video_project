"""Check displayed MAT0339 worked examples and transfer exercises independently of speech."""
import ast
import math
from pathlib import Path

import pytest
import yaml

from tools.course_catalog import load_catalog

ROOT = Path(__file__).resolve().parents[1]


def scene_tree(lesson_id):
    entry = next(entry for entry in load_catalog()[1] if entry['lesson_id'] == lesson_id)
    return ast.parse((ROOT / entry['scene_file']).read_text(encoding='utf-8'))


def displayed(lesson_id):
    tree = scene_tree(lesson_id)
    return '\n'.join(node.value for node in ast.walk(tree)
                     if isinstance(node, ast.Constant) and isinstance(node.value, str))


def test_angle_illustrations_retire_or_appear_with_the_correct_hypothesis():
    lesson = 'lois_sinus_cosinus'
    examples = yaml.safe_load((ROOT / 'curriculum/worked_examples' / f'{lesson}.yaml').read_text())['examples']
    guided = next(node for node in ast.walk(scene_tree(lesson)) if isinstance(node, ast.Call)
                  and getattr(node.func, 'attr', None) == 'guided_examples')
    drawings = next(arg.value for arg in guided.keywords if arg.arg == 'diagrams')
    diagrams = {ast.literal_eval(key): node for key, node in zip(drawings.keys, drawings.values)}
    acute, ambiguous = diagrams[1], diagrams[2]
    assert acute.args[0].func.attr == 'cosine_distance_diagram'
    assert ambiguous.args[0].func.attr == 'ambiguous_triangles'
    last = next(ast.literal_eval(k.value) for k in acute.keywords if k.arg == 'last_step')
    first = next(ast.literal_eval(k.value) for k in ambiguous.keywords if k.arg == 'first_step')
    assert r'\cos C' in examples[0]['steps'][last - 1]['math']
    assert r'C=90^\circ' in examples[0]['steps'][last]['math']
    assert all(symbol in examples[1]['steps'][first - 1]['math'] for symbol in ('B_1', 'B_2'))


@pytest.mark.parametrize('lesson,method,legs', [
    ('vecteurs_dans_r2_et_r3', '_show_intro', ('route_h', 'route_v')),
    ('trajet_deplacement_norme', '_right_angle_trip', ('first', 'second')),
])
def test_right_angle_path_does_not_stack_arrowheads_at_the_destination(lesson, method, legs):
    route = next(node for node in ast.walk(scene_tree(lesson))
                 if isinstance(node, ast.FunctionDef) and node.name == method)
    objects = {ast.unparse(n.targets[0]): n.value for n in route.body if isinstance(n, ast.Assign)}
    for leg in legs:
        assert objects[leg].func.id == 'Line'
    if 'turn' in objects:
        assert objects['turn'].func.id == 'RightAngle'
        assert objects['direct'].func.id == 'Line'
    else:
        assert objects['diagonal'].func.attr == 'add_tip'
        assert 'diagram.remove(dot)' in ast.unparse(route)


def test_both_eliminations_give_the_workbook_solution():
    lesson = displayed('elimination_variables')
    first, second = (3, 2, 13), (5, -2, 11)
    add = tuple(a + b for a, b in zip(first, second))
    subtract = tuple(5 * a - 3 * b for a, b in zip(first, second))
    assert add == (8, 0, 24) and subtract == (0, 16, 32)
    assert '8x=24' in lesson and '16y=65-33=32' in lesson
    x, y = add[2] // add[0], subtract[2] // subtract[1]
    assert f'(x,y)=({x},{y})' in lesson
    assert all(a * x + b * y == c for a, b, c in (first, second))


def test_cramer_keeps_other_column_and_order_of_rhs():
    lesson = displayed('regle_cramer')
    assert r'2x-y=1\\3x+4y=18' in lesson
    d = 2 * 4 - (-1) * 3
    for variable, matrix, numerator in (
        ('y', r'2&1\\3&18', 2 * 18 - 3),
        ('x', r'1&-1\\18&4', 4 - (-1) * 18),
    ):
        assert rf'D_{variable}=\begin{{vmatrix}}{matrix}\end{{vmatrix}}' in lesson
        assert rf'{variable}=\frac{{{numerator}}}{{{d}}}={numerator // d}' in lesson


def test_linear_program_changes_the_optimizer_but_preserves_the_bound():
    lesson = displayed('programmation_lineaire')
    assert r'x+y\le6,\quad 2x+y\le8' in lesson
    assert r'P=(x+y)+(2x+y)\le6+8=14' in lesson
    assert 'P(2,4)=14' in lesson
    assert 2 * 4 + 1 > 8  # The old optimum is now inadmissible.
    for x, y in [(0, 0), (4, 0), (2, 4), (0, 6)]:
        assert x + y <= 6 and 2 * x + y <= 8
        assert (3 * x + 2 * y == 14) == ((x, y) == (2, 4))


def test_quadrant_elevation_and_included_angle():
    circle = displayed('du_cercle_unite_a_la_fonction_sinus')
    theta = math.atan2(4, -3)
    assert (math.cos(theta), math.sin(theta)) == pytest.approx((-3 / 5, 4 / 5))
    assert r'\cos\theta=-\frac35,\qquad\sin\theta=\frac45' in circle
    building = displayed('trigonometrie_triangle')
    height = f'{40 * math.tan(math.radians(52)):.2f}'.replace('.', '{,}')
    assert rf'h=40\tan52^\circ\approx{height}\,\mathrm{{m}}' in building
    triangle = displayed('lois_sinus_cosinus')
    square = 7**2 + 9**2 - 2 * 7 * 9 * math.cos(math.pi / 3)
    assert square == pytest.approx(67)
    assert r'c=\sqrt{67}' in triangle
    assert 9 - 7 < math.sqrt(square) < 9 + 7


def test_transfer_exercises_change_the_data_and_agree_across_methods():
    plane = displayed('equations_droite_plan')
    assert r'x+2y-z+1=0,\qquad R=(1,1,3)' in plane
    assert r'1+2\times1-3+1=1\ne0,\qquad R\notin\Pi' in plane
    for z, residual in ((4, 0), (3, 1)):
        assert 1 + 2 * 1 - z + 1 == residual

    elimination = displayed('elimination_variables')
    cramer = displayed('regle_cramer')
    d, dy = 2 * (-1) - 1, 2 * 4 - 5 * 1
    x, y = (5 + 4) // 3, dy // d
    assert 2 * x + y == 5 and x - y == 4
    assert rf'3x=9\ \Rightarrow\ x={x},\qquad y=3-4={y}' in elimination
    assert r'D_y=\begin{vmatrix}2&5\\1&4\end{vmatrix}=8-5=3' in cramer
    assert rf'y=\frac{{{dy}}}{{{d}}}={y}' in cramer


def test_triangle_and_inverse_function_transfer_exercises():
    triangle = displayed('trigonometrie_triangle')
    angle = math.atan2(12, 5)
    assert (math.sin(angle), math.cos(angle), math.tan(angle)) == pytest.approx(
        (12 / 13, 5 / 13, 12 / 5)
    )
    assert r'\sin\alpha=\frac{12}{13},\qquad\cos\alpha=\frac5{13},\qquad\tan\alpha=\frac{12}{5}' in triangle

    cosine = displayed('lois_sinus_cosinus')
    assert 3**2 + 5**2 - 2 * 3 * 5 * math.cos(math.radians(120)) == pytest.approx(7**2)
    assert r'c^2=9+25-30\left(-\tfrac12\right)=49,\qquad c=7' in cosine

    inverse = displayed('fonctions_trigonometriques_inverses')
    assert math.asin(-0.5) == pytest.approx(-math.pi / 6)
    with pytest.raises(ValueError):
        math.acos(-2)
    assert r'\arcsin(-1/2)=-\frac{\pi}{6},\qquad -2\notin[-1,1]' in inverse
