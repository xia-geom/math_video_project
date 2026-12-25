"""Inspect the actual decimal glyphs, including after a live Manim update."""

from manim import tempconfig

from tools.teaching_numbers import FrenchDecimalNumber


def test_decimal_comma_survives_updates_without_grouping_or_negative_zero(tmp_path):
    with tempconfig({'media_dir': str(tmp_path), 'verbosity': 'ERROR'}):
        counter = FrenchDecimalNumber(0, num_decimal_places=2)
        for number, expected in (
            (1.234, '1,23'), (-1.25, '-1,25'), (1234.5, '1234,50'), (-.001, '0,00'),
        ):
            counter.set_value(number)
            assert ''.join(part.tex_string for part in counter) == expected
            assert counter.get_value() == number
