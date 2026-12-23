"""Vérifier le découpage, les barèmes et les trois nouvelles questions de pratique."""
from __future__ import annotations

import cmath
import json
import math
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import build_practice_exams as practice
finally:
    sys.path.pop(0)


def rubric_total(text: str) -> int:
    if text == "Chaque composition : formule 2, domaine justifié 3.":
        return 2 * (2 + 3)
    if text == "Deux issues, nombre fixe, probabilité constante et indépendance : 1 chacun.":
        return 4
    return sum(map(int, re.findall(r":\s*(\d+)", text)))


class PracticeExams(unittest.TestCase):
    def test_matching_pairs_and_detailed_allocations(self):
        entries = json.loads((practice.ORIGINAL / "examens_manifest.json").read_text())
        for item in entries:
            if item["teacher"]:
                continue
            for variant in [False, True] if item["exam"] == 3 else [False]:
                with self.subTest(name=item["name"], variant=variant):
                    student = practice.adapted_source(item, variant)
                    teacher = practice.adapted_source(dict(item, teacher=True), variant)
                    self.assertNotIn("Barème", student)
                    self.assertNotIn("CORRIGÉ ENSEIGNANT", student)
                    self.assertIn("SUJET À VALIDER", student)
                    self.assertIn("CORRIGÉ ENSEIGNANT", teacher)
                    self.assertIn("Entraînement -- à valider", student)
                    self.assertIn("Entraînement -- à valider", teacher)
                    points = 0
                    for source in (student, teacher):
                        self.assertEqual(len(source.split(r"\newpage")), 6)
                    pairs = zip(student.split(r"\newpage"), teacher.split(r"\newpage"))
                    for number, (question, key) in enumerate(pairs, 1):
                        pattern = r"Question (\d+) -- (.*?)\}\\hfill\\textbf\{(\d+) points\}"
                        heading = re.search(pattern, question).groups()
                        self.assertEqual(heading, re.search(pattern, key).groups())
                        self.assertEqual(int(heading[0]), number)
                        expected = re.findall(r"\\item \\textbf\{\((\d+) points\)\}", question)
                        actual = re.findall(r"\\item \\textbf\{(\d+) points\.", key)
                        self.assertEqual(expected, actual)
                        self.assertEqual(sum(map(int, actual)), int(heading[2]))
                        rubrics = re.findall(r"Barème : \}([^}]*)\}", key)
                        self.assertEqual(list(map(rubric_total, rubrics)), list(map(int, actual)))
                        points += int(heading[2])
                    self.assertEqual(points, 100)

    def test_final_scope_and_preserved_questions(self):
        for series in "ABC":
            for teacher in (False, True):
                item = dict(exam=3, series=series, teacher=teacher)
                base = practice.adapted_source(item)
                alternate = practice.adapted_source(item, True)
                self.assertIn("Chapitres 13 à 16 et annexe A", base)
                self.assertNotIn("17.1--17.8", base)
                self.assertIn("sinusoïde", base)
                self.assertIn("chapitres 13 à 17", alternate)
                self.assertIn("Examen 3 -- Complexes", alternate)
                self.assertNotIn("sinusoïde", alternate)
                if teacher:
                    self.assertIn("et A.1--A.8.", base)
                    self.assertIn("sections 17.2--17.6.", alternate)
                original = base.split("Question 1 -- ")[1].split(r"\newpage")
                changed = alternate.split("Question 1 -- ")[1].split(r"\newpage")
                self.assertEqual(original[:4] + original[5:], changed[:4] + changed[5:])

    def test_complex_quotients_angles_and_rotations(self):
        # Recalcul à partir des données de l'énoncé, sans recopier les résultats.
        for series, (n, d, conjugate, z, quadrant, theta, radius, w) in practice.DATA.items():
            with self.subTest(series=series):
                denominator = complex(d.replace("i", "j"))
                quotient = int(n) / denominator
                self.assertEqual(complex(conjugate.replace("i", "j")), denominator.conjugate())
                self.assertEqual(denominator * denominator.conjugate(), 2)
                self.assertEqual(complex(z.replace("i", "j")), quotient)
                self.assertEqual(complex(w.replace("i", "j")), quotient * 1j)
                angle = round(4 * cmath.phase(quotient) / math.pi)
                self.assertAlmostEqual(cmath.phase(quotient), angle * math.pi / 4)
                self.assertEqual({1: "I", 3: "II", -3: "III"}[angle], quadrant)
                self.assertEqual(theta, ("" if angle == 1 else str(angle)) + r"\pi/4")
                module = int(radius.removesuffix(r"\sqrt{2}") or "1") * math.sqrt(2)
                self.assertAlmostEqual(module, abs(quotient))
