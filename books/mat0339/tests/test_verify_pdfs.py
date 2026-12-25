"""Contrôles de petits extraits Poppler sans TeX ni PDF précompilé."""
from __future__ import annotations

import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/verify_pdfs.py'
SPEC = importlib.util.spec_from_file_location('verify_pdfs', SCRIPT)
pdf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pdf)


class PopplerParsing(unittest.TestCase):
    def test_physical_page_not_printed_number(self):
        output = ('Page  Destination                 Name\n'
                  '   1 [ XYZ   87 804 null ] "page.i"\n'
                  '  66 [ XYZ   65 656 null ] "section.A.1"\n'
                  '  66 [ XYZ   65 656 null ] "page.58"\n')
        with patch.object(pdf, 'poppler', return_value=output) as run:
            self.assertEqual(pdf.destinations(Path('book.pdf')),
                             {'page.i': 1, 'section.A.1': 66, 'page.58': 66})
            run.assert_called_once_with('pdfinfo', '-dests', 'book.pdf')

    def test_repeated_and_missing_destinations(self):
        for text in ('Page Destination Name\n', '  4 [ Fit ] "x"\n  5 [ Fit ] "x"\n'):
            with patch.object(pdf, 'poppler', return_value=text), self.assertRaises(ValueError):
                pdf.destinations(Path('book.pdf'))

    def test_preserve_empty_pages(self):
        with patch.object(pdf, 'poppler', return_value='A\f\fB\f\f') as run:
            self.assertEqual(pdf.pdf_pages(Path('book.pdf')), ['A', '', 'B', ''])
            run.assert_called_once_with('pdftotext', '-layout', 'book.pdf', '-')


class BookLayout(unittest.TestCase):
    def setUp(self):
        self.ids = ['A.1']
        self.pages = ['A.1 Titre . . . 1',
                      'A.1 Titre\nExercice A.1 – Titre\nA. Chercher.\n'
                      'Problèmes de synthèse du chapitre\nS1. Démontrer.']
        self.dest = {'page.1': 2, 'section.A.1': 2, 'exercise.A.1': 2,
                     'enonce.A.1': 2, 'enonce.A.S': 2}

    def test_question_and_answer_targets(self):
        answers = self.pages + ['Énoncé Exercice\n p   A.1 – Titre\nÉnoncé Synthèse. OK']
        dest = dict(self.dest, **{'reponse.A.1': 3, 'reponse.A.S': 3})
        pdf.check_layout('student', self.pages, self.dest, self.ids)
        pdf.check_layout('answers', answers, dest, self.ids)
        for key in ('enonce.A.1', 'reponse.A.1', 'reponse.A.S'):
            with self.subTest(key=key), self.assertRaises(ValueError):
                pdf.check_layout('answers', answers, {**dest, key: 1}, self.ids)
        del dest['reponse.A.S']
        with self.assertRaises(ValueError):
            pdf.check_layout('answers', answers, dest, self.ids)

    def test_toc_and_running_header_cannot_replace_heading(self):
        with self.assertRaises(ValueError):
            pdf.check_layout('manual', self.pages, {**self.dest, 'section.A.1': 1}, self.ids)
        with self.assertRaises(ValueError):
            pdf.check_layout('manual', [self.pages[0], 'A.1. Titre    2'], self.dest, self.ids)

    def test_last_question_must_stay_with_its_heading_in_both_kinds_of_block(self):
        index = {'old': dict(id='old', chapter='A', questions=3, synthesis=2, display='A.1')}
        dest = {**self.dest, 'Item.4': 1, 'Item.5': 2, 'Item.6': 2, 'Item.7': 2,
                'enonce.A.S': 3, 'Item.8': 3, 'Item.9': 3}
        pages = pdf.grouped_questions(index, dest)
        self.assertEqual(pages['A.1', 'C'], 2)
        self.assertEqual(pages['A.S', 'S2'], 3)
        for anchor in ('Item.7', 'Item.9'):
            with self.subTest(anchor=anchor), self.assertRaisesRegex(ValueError, 'isolée'):
                pdf.grouped_questions(index, {**dest, anchor: dest[anchor] + 1})

    def test_orphaned_exercise_and_synthesis(self):
        for label in ('A. Chercher.', 'S1. Démontrer.'):
            pages = [self.pages[0], self.pages[1].replace(label, ''), label]
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, 'orphelin'):
                pdf.check_layout('student', pages, self.dest, self.ids)

    def test_student_rejects_answer_text_even_without_anchors(self):
        for text in ('Réponses brèves', 'Énoncé Exercice A.1 – Titre'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                pdf.check_layout('student', self.pages + [text], self.dest, self.ids)
        with self.assertRaises(ValueError):
            pdf.check_layout('student', self.pages, {**self.dest, 'reponse.A.1': 2}, self.ids)


class ReportIntegrity(unittest.TestCase):
    def test_stale_sources_partial_report_and_modified_pdf(self):
        def digest(path):
            return hashlib.sha256(path.read_bytes()).hexdigest()

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'sample.pdf'
            out.write_bytes(b'abc')
            hashes = {'sources/book.tex': 'abc'}
            item = {'target': 'manual', 'file': out.name, 'sha256': digest(out), 'bytes': 3}
            report = {'edition': '2026-12-23', 'source_hashes': hashes, 'outputs': [item]}
            args = ('2026-12-23', hashes, {'manual': ('manual', 'entry', out.stem)}, out.parent, digest)
            self.assertEqual(pdf.check_report(report, *args), [item])
            for edits in ({'source_hashes': {}}, {'edition': '2026-01-01'},
                          {'outputs': []}, {'outputs': [item, item]}):
                with self.subTest(edits=edits), self.assertRaises(ValueError):
                    pdf.check_report({**report, **edits}, *args)
            out.write_bytes(b'xyz')
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                pdf.check_report(report, *args)


if __name__ == '__main__':
    unittest.main()
