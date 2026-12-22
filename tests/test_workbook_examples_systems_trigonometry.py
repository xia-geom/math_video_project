"""Check what the six MAT0339 examples actually display, independently of speech."""
import ast
import math
from pathlib import Path

import pytest

from tools.course_catalog import load_catalog

ROOT = Path(__file__).resolve().parents[1]


def displayed(lesson_id):
    entry = next(entry for entry in load_catalog()[1] if entry['lesson_id'] == lesson_id)
    tree = ast.parse((ROOT / entry['scene_file']).read_text(encoding='utf-8'))
    return '\n'.join(node.value for node in ast.walk(tree)
                     if isinstance(node, ast.Constant) and isinstance(node.value, str))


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
