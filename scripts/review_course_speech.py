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
from tools import tts  # noqa: E402
from tools.course_catalog import load_catalog  # noqa: E402
from tools.course_review import input_hashes, signature  # noqa: E402


def passage(text, caption):
    """Apply the same whole-thought checks and per-fragment preparation as MAI."""
    from tools.teaching_voiceover import split_at_bookmarks

    if not isinstance(text, str) or not text.strip():
        raise ValueError('Missing speech text.')
    tts.validate_pronunciation(text)
    fragments = []
    for part in split_at_bookmarks(text):
        prepared = tts.prepare_math_speech(part['ssml'])
        fragments.append({'ssml': prepared, 'text': tts.strip_ssml(prepared).strip(),
                          'mark_after': part['mark']})
    spoken = ' '.join(f['text'] for f in fragments if f['text'])
    if not spoken:
        raise ValueError('Empty prepared passage.')
    return {'ssml': text, 'sha256': hashlib.sha256(text.encode()).hexdigest(),
            'caption': caption, 'prepared': spoken, 'fragments': fragments, 'waits': []}


def validate_waits(row):
    expected = [part['mark_after'] for part in row['fragments'] if part['mark_after']]
    if expected != row['waits']:
        raise ValueError(f"Passage {row['number']}: expected {expected}, waited for {row['waits']}.")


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
    active = []

    def offline_setup(scene):
        setup(scene)
        if not scene.silent:
            raise RuntimeError('The silent setup guard did not take effect.')
        scene.silent = False

    def bookmark(scene, mark):
        if not active:
            raise ValueError(f'Wait outside an active passage: {mark}')
        active[-1]['waits'].append(mark)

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
