"""Calculs indépendants associés aux corrections de décembre, sans réseau ni TeX."""
import itertools
import math
import unittest
from fractions import Fraction as F
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[1] / "sources"
ANSWERS = (SOURCES / "workbook/backmatter.tex").read_text()


def manual(n):
    return (SOURCES / f"manual/chapters/ch{n:02}.tex").read_text()


class MathematicsDecember(unittest.TestCase):
    def test_calculator_entry_does_not_redefine_sine(self):
        exercise = (SOURCES / "workbook/chapters/ch14.tex").read_text()
        self.assertNotIn(r"\sin(\pi/6)\approx0{,}0091", exercise)
        self.assertIn("deux façons de corriger", exercise)
        self.assertIn(r"\sin((\pi/6)^\circ)\approx0{,}0091", ANSWERS)
        self.assertAlmostEqual(math.sin(math.radians(math.pi/6)), .0091, places=4)
        self.assertIn(r"\sin(\pi/6)=\sin(30^\circ)=1/2", ANSWERS)
        self.assertAlmostEqual(math.sin(math.radians(30)), math.sin(math.pi/6))
        self.assertAlmostEqual(math.sin(math.pi/6), .5)

    def test_piecewise_graph_and_interpolation(self):
        points = [(-3, -2), (-1, 2), (1, 1), (2, 3), (4, -3)]
        zeros = []
        for (a, u), (b, v) in zip(points, points[1:]):
            slope = F(v - u, b - a)
            if u * v < 0:
                zeros.append(a - u / slope)
            if a < 0 < b:
                self.assertEqual(u - a * slope, F(3, 2))
        self.assertEqual(zeros, [-2, 3])
        self.assertEqual(max(points, key=lambda p: p[1]), (2, 3))
        self.assertIn("Les zéros sont $-2$ et $3$, et $f(0)=3/2$", ANSWERS)
        for x in (-2, 0, 2, 1):
            self.assertEqual(3 - F(x*x, 2) == 3 - abs(x), x != 1)
        self.assertIn(r"$3-\frac12x^2$ et $3-|x|$", ANSWERS)

    def test_log_domains_and_radical_grouping(self):
        for z in (-3, 3):
            self.assertAlmostEqual(math.log(z*z), 2*math.log(abs(z)))
        self.assertIn(r"\log_b(z^2)=2\log_b|z|", manual(6))
        self.assertIn(r"-2\log_b|z|", ANSWERS)
        for sign in (-1, 1):
            x = (-1 + sign*math.sqrt(57))/2
            self.assertAlmostEqual((x - 1)*(x + 2), 12)
            if sign == -1:
                self.assertLess(x, -2)
            else:
                self.assertAlmostEqual(math.log(x-1) + math.log(x+2), math.log(12))
        self.assertIn(r"(-1+\sqrt{57})/2", ANSWERS)
        self.assertNotRegex(ANSWERS, r"\\sqrt\s*\d{2}")

    def test_compound_threshold(self):
        def gap(t):
            return 1000*(1.05**t - 1 - .05*t)

        self.assertEqual(round(gap(20) + 2000, 2), 2653.30)
        self.assertEqual(next(n for n in range(21) if gap(n) > 200), 13)
        self.assertLess(gap(12.105), 200)
        self.assertGreater(gap(12.115), 200)
        self.assertIn(r"C_c(20)\approx2\,653{,}30", ANSWERS)
        self.assertIn(r"t\approx12{,}11", ANSWERS)
        self.assertIn(r"E(n+1)-E(n)=50((1{,}05)^n-1)", ANSWERS)
        for n in range(20):
            self.assertAlmostEqual(gap(n+1) - gap(n), 50*(1.05**n - 1))

    def test_exponential_models_in_synthesis(self):
        t = 7*math.log(2500)/math.log(3)
        self.assertIn(f"{t:.2f}".replace(".", "{,}"), ANSWERS)
        self.assertAlmostEqual(400*3**(t/7), 10**6)
        self.assertIn(r"Ab^{x_2}=y_1b^{x_2-x_1}=y_2", ANSWERS)
        for x1, y1, x2, y2 in ((-2, 3, 2, 48), (3, 2, -1, 8), (0, 4, 2, 4)):
            b = (y2/y1)**(1/(x2-x1))
            a = y1/b**x1
            for x, y in ((x1, y1), (x2, y2)):
                self.assertAlmostEqual(a*b**x, y)
                self.assertAlmostEqual(math.log(a) + x*math.log(b), math.log(y))

    def test_dice_and_stopping_time(self):
        outcomes = list(itertools.product(range(1, 7), repeat=2))
        a = {(x, y) for x, y in outcomes if x % 2 == 0}
        b = {(x, y) for x, y in outcomes if (x+y) % 2 == 0}
        self.assertEqual(len(a & b), 9)
        self.assertEqual(len(a & b)*36, len(a)*len(b))
        self.assertIn(r"P(A\cap B)=9/36=P(A)P(B)", ANSWERS)
        trials = list(itertools.product(range(1, 7), repeat=3))
        throws = sum(t.index(6) + 1 if 6 in t else 3 for t in trials)
        self.assertEqual(F(throws, len(trials)), F(91, 36))
        self.assertIn("91/36", ANSWERS)

    def test_matrix_paths(self):
        def a(x, y):
            return x+y, y

        def b(x, y):
            return x, 2*y

        self.assertEqual(b(*a(1, 2)), (3, 4))
        self.assertEqual(a(*b(1, 2)), (5, 4))
        self.assertIn(r"(3,2) \xrightarrow{B} (3,4)=(BA)p", manual(11))
        self.assertIn(r"(1,4) \xrightarrow{A} (5,4)=(AB)p", manual(11))
        point = (1, 2)
        for n in range(1, 10):
            point = a(*point)
            self.assertEqual(point, (1 + 2*n, 2))
        self.assertIn("$(x+ny,y)$", ANSWERS)

    def test_integer_profit_table(self):
        y_max = [max(y for y in range(5) if 2*x+y <= 8 and x+2*y <= 8)
                 for x in range(5)]
        profits = [30*x + 40*y for x, y in enumerate(y_max)]
        self.assertEqual(profits, [160, 150, 180, 170, 120])
        for row in (y_max, profits):
            self.assertIn("&" + "&".join(map(str, row)), manual(13))

    def test_ssa_vertices_and_triangle_area(self):
        # Intersection du rayon d'angle 30° avec le cercle de centre (5,0).
        for sign, expected in [(-1, 123.56), (1, 56.44)]:
            length = 5*math.cos(math.pi/6) + sign*math.sqrt(9 - 2.5**2)
            angle = math.degrees(math.acos((length**2 + 9 - 25)/(6*length)))
            self.assertEqual(round(angle, 2), expected)
            vertex = 1 if sign < 0 else 2
            line = next(s for s in manual(15).splitlines() if f"AC_{vertex}B}}&=" in s)
            self.assertIn(str(expected).replace(".", "{,}"), line)
        sides = (5, 7, 10)
        for a, b, c in [(5, 7, 10), (7, 10, 5), (10, 5, 7)]:
            angle = math.acos((b*b + c*c - a*a)/(2*b*c))
            self.assertAlmostEqual(b*c*math.sin(angle)/2, 2*math.sqrt(66))
            printed = f"{math.degrees(angle):.2f}".replace(".", "{,}")
            self.assertIn(printed + r"^\circ", ANSWERS)
        self.assertEqual(math.prod(11-x for x in sides)*11, 4*66)

    def test_one_period(self):
        def f(x):
            return 2*math.cos(3*(x-math.pi/6))+1

        for k, y in enumerate((3, 1, -1, 1, 3), 1):
            self.assertAlmostEqual(f(k*math.pi/6), y)
        for n, y in [(7, 0), (11, 0), (5, 2), (13, 2)]:
            self.assertAlmostEqual(f(n*math.pi/18), y)
            self.assertIn(str(n) + r"\pi/18", ANSWERS)


if __name__ == "__main__":
    unittest.main()
