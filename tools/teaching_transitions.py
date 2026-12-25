"""Readable changes of notation for the course's Manim scenes."""

from manim import Transform


class ChangeLabel(Transform):
    """Fade out one inscription, then fade in the next in the same object.

    A normal Transform interpolates the outlines of unrelated glyphs. Keep
    Manim's family alignment for groups and matrix cells, but draw only the
    geometry of one endpoint at a time. Manim has already applied rate_func.
    """

    def interpolate_submobject(self, submobject, starting_submobject, target_copy, alpha):
        # Interpolate from a fresh endpoint on every frame so the opacity
        # is independent of frame rate, seeking and previous calls to fade.
        endpoint = 0.0 if alpha < 0.5 else 1.0
        super().interpolate_submobject(submobject, starting_submobject, target_copy, endpoint)
        submobject.fade(1.0 - abs(2.0 * alpha - 1.0), family=False)
        return self


class ReplaceLabel(ChangeLabel):
    """As in ReplacementTransform, leave the actual target in the scene."""

    def __init__(self, source, target, **kwargs):
        super().__init__(source, target, replace_mobject_with_target_in_scene=True, **kwargs)
