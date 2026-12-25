#!/usr/bin/env python3
"""Exercise the course's speech branches offline, without synthesizing or timing audio."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from contextlib import ExitStack, contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.teaching_revision.labels import check_label_changes  # noqa: E402
from tools import tts  # noqa: E402
from tools.course_captions import caption_groups  # noqa: E402
from tools.course_catalog import load_catalog  # noqa: E402
from tools.course_review import input_hashes, signature  # noqa: E402


def passage(text, caption):
    """Apply the same whole-thought checks and per-fragment preparation as MAI."""
    from tools.teaching_voiceover import BREAK, SAMPLE_RATE, split_at_bookmarks

    if not isinstance(text, str) or not text.strip():
        raise ValueError('Missing speech text.')
    tts.validate_pronunciation(text)
    fragments = []
    for part in split_at_bookmarks(text):
        prepared = tts.prepare_math_speech(part['ssml'])
        # Separate words on either side of an SSML pause in the reading copy.
        # Preserve exactly the SSML the service would receive.
        readable = ' '.join(tts.strip_ssml(BREAK.sub(' ', prepared)).split())
        if not readable and fragments and part['mark']:
            # The adapter skips an empty fragment. Two consecutive marks
            # would therefore point at the very same sample.
            milliseconds = sum(float(m['value']) * (1000 if m['unit'] == 's' else 1)
                               for m in BREAK.finditer(part['raw']))
            if milliseconds * SAMPLE_RATE < 1000:
                previous = fragments[-1]['mark_after']
                raise ValueError(f"Coincident narration bookmarks: {previous} and {part['mark']}.")
        fragments.append({'ssml': prepared, 'text': readable, 'mark_after': part['mark']})
    spoken = ' '.join(f['text'] for f in fragments if f['text'])
    if not spoken:
        raise ValueError('Empty prepared passage.')
    for fragment, (_, cues) in zip(fragments, caption_groups(text, caption), strict=True):
        fragment['caption_cues'] = cues
    return {'ssml': text, 'sha256': hashlib.sha256(text.encode()).hexdigest(),
            'caption': caption, 'prepared': spoken, 'fragments': fragments, 'waits': []}


def validate_waits(row):
    expected = [part['mark_after'] for part in row['fragments'] if part['mark_after']]
    if expected != row['waits']:
        raise ValueError(f"Passage {row['number']}: expected {expected}, waited for {row['waits']}.")


def validate_practice(events):
    """Check the authored closing sequence, independent of the unknown audio duration."""
    if [c['kind'] for c in events[-4:]] != [
            'closing_practice', 'practice_solution', 'recap', 'closing']:
        raise ValueError('Missing question, separate solution, recap or closing card.')
    question, answer, recap, logo = events[-4:]
    if (not all(card['spoken'].strip() for card in (question, answer, recap))
            or answer['spoken'].strip() == question['spoken'].strip() or logo['spoken']):
        raise ValueError('The question and solution need distinct narration and a silent closing.')
    if ('reflection_end' not in question
            or question['reflection_end'] - question['speech_end'] < 8 - 1e-6
            or answer['start'] < question['reflection_end'] - 1e-6):
        raise ValueError('The solution must follow at least eight seconds of reflection.')
    if answer['speech_end'] - answer['visible_from'] < 5 - 1e-6:
        raise ValueError('The solution must stay visible for at least five seconds.')


def require_visual(scene, row, fragment):
    """A real tracker may hold this state until the last spoken word.

    Skip cues at the very start, trailing wrappers and authored silence. This
    checks the presence of geometry only. Inspect its actual paint in the film.
    """
    if fragment['text'] and not any(obj.family_members_with_points() for obj in scene.mobjects):
        boundary = fragment['mark_after'] or 'end'
        raise ValueError(f"Passage {row['number']}: empty scene at speech boundary {boundary}.")


def forbidden(*args, **kwargs):
    raise RuntimeError('Speech services and audio output are disabled during offline review.')


@contextmanager
def offline_session(rows):
    """Keep real teaching helpers, replacing only the speech boundary and setup."""
    from manim import Scene
    from manim_voiceover import VoiceoverScene
    from manim_voiceover.services.azure import AzureService

    from tools import teaching_chapters
    from tools.teaching_layout import TeachingScene
    from tools.teaching_voiceover import TeachingAzureService

    setup = TeachingScene.setup_narration
    present = teaching_chapters._present
    play = Scene.play
    active = []

    def checked_play(scene, *animations, **kwargs):
        check_label_changes(animations)
        return play(scene, *animations, **kwargs)

    def offline_setup(scene):
        setup(scene)
        if not scene.silent:
            raise RuntimeError('The silent setup guard did not take effect.')
        scene.silent = False

    def bookmark(scene, mark):
        if not active:
            raise ValueError(f'Wait outside an active passage: {mark}')
        row = active[-1]
        index = len(row['waits'])
        if index >= len(row['fragments']) or row['fragments'][index]['mark_after'] != mark:
            raise ValueError(f"Passage {row['number']}: unexpected bookmark {mark}.")
        require_visual(scene, row, row['fragments'][index])
        row['waits'].append(mark)

    @contextmanager
    def record(scene, text=None, subcaption=None, **kwargs):
        if active or kwargs.get('ssml') is not None:
            raise ValueError('Unexpected nested speech or unsupported voiceover API.')
        row = passage(text, subcaption)
        row.update(number=len(rows) + 1, kind='explanation',
                   page=getattr(scene, 'teaching_page_title', None))
        rows.append(row)
        active.append(row)
        try:
            # Only a control-flow placeholder. Never persist duration or a derived timeline.
            yield SimpleNamespace(duration=1.0, wait_until_bookmark=lambda mark: bookmark(scene, mark))
        finally:
            active.pop()
        validate_waits(row)
        require_visual(scene, row, row['fragments'][-1])

    def record_card(scene, card, spoken, narration, hold, record, **kwargs):
        start = len(rows)
        result = present(scene, card, spoken, narration, hold, record, **kwargs)
        if len(rows) - start != int(bool(spoken)):
            raise ValueError(f"Unexpected speech count on {record['kind']}.")
        if spoken:
            if tts.strip_ssml(rows[start]['ssml']).split() != tts.strip_ssml(spoken).split():
                raise ValueError(f"Speech does not match the {record['kind']} card.")
            rows[start].update(kind=record.get('presentation', record['kind']), page=None,
                               card_text=spoken)
        return result

    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {'MANIM_DISABLE_VOICEOVER': '1'}))
        for name in list(os.environ):
            if name.startswith(('SPEECH_', 'AZURE_', 'TEACHING_')):
                os.environ.pop(name)
        stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        for owner, attr, fn in (
            (AzureService, '__init__', forbidden),
            (AzureService, 'generate_from_text', forbidden),
            (TeachingAzureService, 'generate_from_text', forbidden),
            (VoiceoverScene, 'set_speech_service', forbidden),
            (VoiceoverScene, 'add_voiceover_text', forbidden),
            (Scene, 'add_sound', forbidden),
            (Scene, 'play', checked_play),
            (VoiceoverScene, 'voiceover', record),
            (VoiceoverScene, 'wait_until_bookmark', bookmark),
            (TeachingScene, 'setup_narration', offline_setup),
            (teaching_chapters, '_present', record_card),
        ):
            stack.enter_context(patch.object(owner, attr, fn))
        yield


def collect(entry, media):
    from manim import tempconfig

    before = input_hashes(entry)
    rows = []
    with offline_session(rows), tempconfig({
        'dry_run': True, 'disable_caching': True, 'progress_bar': 'none',
        'media_dir': str(media), 'verbosity': 'ERROR', 'frame_rate': 15,
        'pixel_width': 854, 'pixel_height': 480,
    }):
        spec = importlib.util.spec_from_file_location(
            f"_review_{entry['lesson_id']}", ROOT / entry['scene_file'])
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
            cls = getattr(module, entry['scene_class'])
            if hasattr(cls, '_setup_voiceover'):
                # Keep lesson-specific initialization, including the timeline in capsule 43.
                setup = cls._setup_voiceover

                def legacy_setup(scene):
                    setup(scene)
                    if scene._voiceover_enabled:
                        raise RuntimeError('The legacy silent setup guard did not take effect.')
                    scene._voiceover_enabled = True

                cls._setup_voiceover = legacy_setup
            scene = cls(skip_animations=True)
            scene.render()
            validate_practice(scene.chapter_review_events)
            cards = [event['spoken'] for event in scene.chapter_review_events if event['spoken']]
        finally:
            sys.modules.pop(spec.name, None)
    if not rows or not cards or cards != [r['card_text'] for r in rows if 'card_text' in r]:
        raise ValueError('Missing or reordered card narration.')
    if before != input_hashes(entry):
        raise ValueError('Inputs changed while collecting speech.')
    return {'lesson_id': entry['lesson_id'], 'order': entry['order'],
            'input_signature': signature(before), 'voice': tts.VOICE_ID, 'rate': tts.VOICE_RATE,
            'locale': tts.VOICE_LOCALE, 'pronunciation_policy': tts.PRONUNCIATION_POLICY_VERSION,
            'audio_generated': False, 'timing_verified': False, 'passages': rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New directory for offline scripts')
    parser.add_argument('--order', type=int, action='append', help='Repeat for a subset, default all')
    args = parser.parse_args(argv)
    entries = load_catalog()[1]
    if args.order:
        if set(args.order) - {entry['order'] for entry in entries}:
            parser.error('Unknown lesson number.')
        entries = [entry for entry in entries if entry['order'] in args.order]
    if not tts.is_mai_voice(tts.VOICE_ID):
        parser.error('The offline pronunciation check requires a teaching MAI profile.')
    args.output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as media:
        for entry in entries:
            number = entry['order']
            print(f"{number:02d} {entry['lesson_id']}", flush=True)
            result = collect(entry, Path(media))
            (args.output / f'{number:02d}.json').write_text(
                json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
