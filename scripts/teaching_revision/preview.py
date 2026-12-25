"""Locate the material for each passage in a silent preview, without estimating speech."""
from __future__ import annotations

import inspect
import math
import re
from contextlib import ExitStack, contextmanager
from unittest.mock import patch

from tools.tts import strip_ssml


def _window(text, start, end, kind='explanation'):
    spaced = re.sub(r'<(?:break|bookmark)\b[^>]*>', ' ', text)
    words = ' '.join(strip_ssml(spaced).split())
    if not words or not (0 <= start <= end and math.isfinite(end)):
        raise ValueError('Invalid silent preview passage.')
    return dict(text=words, start=start, end=end, kind=kind)


def _observe_wait(target, name, clock, markers):
    """Time the start of the action *after* the real silent fallback wait."""
    wait = getattr(target, name)
    signature = inspect.signature(wait)

    def timed(*args, **kwargs):
        mark = next(iter(signature.bind(*args, **kwargs).arguments.values()))
        result = wait(*args, **kwargs)
        markers.append(dict(mark=mark, time=float(clock.time)))
        return result

    return patch.object(target, name, timed)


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
        markers = []
        with original(*args, **kwargs) as tracker, ExitStack() as hooks:
            if '<bookmark' in text:
                # A legacy scene either wraps the wait, calls the scene
                # directly, or calls the silent tracker's own wait method.
                # Observe only the outermost scene method to avoid duplicates.
                for method in ('_sync_bookmark', '_algebra_cue', 'sync', 'wait_until_bookmark'):
                    if callable(getattr(scene, method, None)):
                        hooks.enter_context(_observe_wait(scene, method, scene.renderer, markers))
                        break
                if tracker is not scene and callable(getattr(tracker, 'wait_until_bookmark', None)):
                    hooks.enter_context(_observe_wait(tracker, 'wait_until_bookmark',
                                                      scene.renderer, markers))
            yield tracker
        window = _window(text, start, float(scene.renderer.time))
        if markers:
            last = start
            for marker in markers:
                if not last <= marker['time'] <= window['end']:
                    raise ValueError('Invalid silent preview bookmark time.')
                last = marker['time']
            window['markers'] = markers
        windows.append(window)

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
                if 'markers' in row:
                    cue['markers'] = row['markers']
                rows.remove(row)
                break
        rows.append(cue)
    return sorted(rows, key=lambda row: row['start'])
