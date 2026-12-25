"""Locate the material for each passage in a silent preview, without estimating speech."""
from __future__ import annotations

import inspect
import math
import re
from contextlib import contextmanager
from unittest.mock import patch

from tools.tts import strip_ssml


def _window(text, start, end, kind='explanation'):
    spaced = re.sub(r'<(?:break|bookmark)\b[^>]*>', ' ', text)
    words = ' '.join(strip_ssml(spaced).split())
    if not words or not (0 <= start <= end and math.isfinite(end)):
        raise ValueError('Invalid silent preview passage.')
    return dict(text=words, start=start, end=end, kind=kind)


@contextmanager
def observe_preview(scene):
    """Observe the existing silent context on just this scene, preserving its tracker.

    TeachingScene already records explain(). Older scenes implement their own
    context managers. A few formula sequences also use the card callback outside
    a card. Never turn on voiceover to obtain a preview clock.
    """
    windows = []
    if hasattr(scene, '_setup_voiceover'):
        name = next(name for name in ('narrated', 'narration', 'voiceover') if hasattr(scene, name))
    elif hasattr(scene, '_card_narration'):
        name = '_card_narration'
    else:
        yield windows
        return

    original = getattr(scene, name)
    signature = inspect.signature(original)

    @contextmanager
    def observed(*args, **kwargs):
        values = signature.bind(*args, **kwargs).arguments
        item = values.get('ssml') or next(iter(values.values()))
        text = item
        if isinstance(item, dict):
            # Some lessons apply the shared SSML envelope inside narrated().
            text = item['ssml'] if 'ssml' in item else item['body']
        start = float(scene.renderer.time)
        with original(*args, **kwargs) as tracker:
            yield tracker
        windows.append(_window(text, start, float(scene.renderer.time)))

    with patch.object(scene, name, observed):
        yield windows


def preview_passages(scene, cards, windows):
    """Use the card log for the complete card, including its reflection pause."""
    rows = list(windows)
    if not hasattr(scene, '_setup_voiceover'):
        rows.extend(_window(row['text'], row['start'], row['end'])
                    for row in scene.teaching_timeline)
    for card in cards:
        if not card['spoken']:
            continue
        # A lesson callback may have reported the same structural passage.
        # Match within this card only, even when the words recur later.
        cue = _window(card['spoken'], card['visible_from'],
                      card.get('reflection_end', card['speech_end']),
                      card.get('presentation', card['kind']))
        for row in rows:
            if card['start'] <= row['start'] < card['end'] and row['text'] == cue['text']:
                rows.remove(row)
                break
        rows.append(cue)
    return sorted(rows, key=lambda row: row['start'])
