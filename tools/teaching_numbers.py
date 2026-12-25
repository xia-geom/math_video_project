"""Live numerical readouts for the French lessons."""
from manim import DecimalNumber


class FrenchDecimalNumber(DecimalNumber):
    """Keep Manim's rounding, sign and digit updates, using a French decimal comma."""

    def _get_num_string(self, number):
        # Manim 0.19 formats US thousands before splitting the text into glyphs.
        # Remove those separators first so a number still has just one comma.
        return super()._get_num_string(number).replace(',', '').replace('.', ',')
