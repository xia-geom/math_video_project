"""Inspect math and text transitions using real authored animations."""


def check_label_changes(animations):
    """Catch distorted text between two otherwise readable speech checkpoints."""
    from manim import (
        AnimationGroup,
        MathTex,
        ReplacementTransform,
        Text,
        Transform,
        TransformFromCopy,
        TransformMatchingTex,
    )

    from tools.teaching_transitions import ChangeLabel

    def labels(obj):
        return tuple(part.text if isinstance(part, Text) else part.tex_string
                     for part in obj.get_family() if isinstance(part, (Text, MathTex)))

    changes = []
    for motion in animations:
        # The matching algorithm groups equal tokens and fades unmatched ones.
        # Inspect authored shape morphs, not the internals of specialized effects.
        if isinstance(motion, TransformMatchingTex):
            continue
        if isinstance(motion, AnimationGroup):
            changes.extend(check_label_changes(motion.animations))
        elif isinstance(motion, ChangeLabel):
            changes.append(motion)
        elif type(motion) in (Transform, ReplacementTransform, TransformFromCopy):
            source, target = labels(motion.mobject), labels(motion.target_mobject)
            if source != target:
                raise ValueError(f'Changing text through a shape morph: {source} → {target}. '
                                 'Use separate fades, ChangeLabel or ReplaceLabel.')
    return changes
