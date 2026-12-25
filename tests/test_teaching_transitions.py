"""Check the ink in between states, including when the next formula is longer."""

import numpy as np
import pytest
from manim import BLACK, LEFT, RIGHT, MathTex, Rectangle, Scene, Text, VGroup, linear, tempconfig

from tools.teaching_transitions import ChangeLabel, ReplaceLabel


@pytest.mark.parametrize('transition', [ChangeLabel, ReplaceLabel])
def test_changing_formula_has_no_intermediate_glyph_shapes(tmp_path, transition):
    with tempconfig({'media_dir': str(tmp_path), 'verbosity': 'ERROR'}):
        source = MathTex('f(x)=2x', color=BLACK).shift(LEFT)
        target = VGroup(
            Text('Image', color=BLACK),
            MathTex(r'\operatorname{Im}(f)=\{0,2,4\}', color=BLACK),
        ).arrange().shift(RIGHT)
        scene = Scene()
        group = VGroup(source, Rectangle(fill_opacity=.1))
        scene.add(group)
        animation = transition(source, target, rate_func=linear)
        animation.begin()
        for frame in [*range(61), 17, 49, 30, 0]:
            fraction = frame / 60
            animation.interpolate(fraction)
            ink = 0
            for obj, before, after in animation.get_all_families_zipped():
                reference = before if fraction < .5 else after
                np.testing.assert_allclose(obj.points, reference.points, atol=1e-8)
                for channel in ('fill_rgbas', 'stroke_rgbas', 'background_stroke_rgbas'):
                    actual = getattr(obj, channel)[:, 3]
                    expected = getattr(reference, channel)[:, 3] * abs(2 * fraction - 1)
                    np.testing.assert_allclose(actual, expected, atol=1e-8)
                ink += obj.get_fill_opacity()
            assert (ink > 0) == (frame != 30)
        animation.finish()
        animation.clean_up_from_scene(scene)
        assert group[0] is (target if transition is ReplaceLabel else source)
        assert len(group) == 2
        assert len(scene.mobjects) == 1
        assert group[1].get_fill_opacity() == pytest.approx(.1)


def test_label_change_preserves_partially_transparent_fill_and_stroke():
    source = Rectangle(stroke_opacity=.7, fill_opacity=.15)
    target = Rectangle(stroke_opacity=.9, fill_opacity=.3)
    animation = ChangeLabel(source, target, rate_func=linear)
    animation.begin()
    for t, fill, stroke in ((.25, .075, .35), (.5, 0, 0), (.75, .15, .45), (1, .3, .9)):
        animation.interpolate(t)
        assert source.get_fill_opacity() == pytest.approx(fill)
        assert source.get_stroke_opacity() == pytest.approx(stroke)
    animation.finish()
