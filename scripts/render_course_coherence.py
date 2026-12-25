#!/usr/bin/env python3
"""Render isolated, explicitly silent course reviews; never synthesize or publish.

Each process renders one stable catalogue identity. Opening/chapter/closing
cards and candidate body states are sampled from the actual encoded movie.
Samples and structural checks do not certify full playback or listening.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from weakref import WeakKeyDictionary

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.render_syllabus_expansion import inspect_streams  # noqa: E402
from scripts.teaching_revision.labels import check_label_changes  # noqa: E402
from scripts.teaching_revision.preview import observe_preview, preview_passages  # noqa: E402
from tools.course_catalog import load_catalog  # noqa: E402
from tools.course_review import input_hashes, renderer_runtime_versions, sha256  # noqa: E402


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def validate_cards(cards, scene, checkpoints):
    """Check the actual last visible state and the authored sequence."""
    if not cards or cards[0]['kind'] != 'opening':
        raise ValueError('Missing opening.')
    chapters = [card for card in cards if card['kind'] == 'chapter']
    kinds = [card['kind'] for card in cards]
    protocol = cards[0].get('capsule_protocol', False)
    ending = ['recap', 'closing_practice', 'closing']
    if protocol:
        ending = ['closing_practice', 'recap', 'closing']
        if 'practice_solution' in kinds:
            ending.insert(1, 'practice_solution')
    if (not 3 <= len(chapters) <= 5
            or len(chapters) != len(chapters[0]['titles'])
            or [card['active'] for card in chapters] != list(range(len(chapters)))
            or kinds != ['opening'] + ['chapter'] * len(chapters) + ending):
        raise ValueError('Opening, authored chapters or common ending is incomplete.')
    if protocol:
        from manim import SVGMobject

        # The signature is a vector graphic. Text-only checkpoints cannot see it.
        # A final Manim Wait can leave a point-free placeholder in mobjects.
        roots = [obj for obj in scene.mobjects if obj.family_members_with_points()]
        if (cards[-1].get('logo') != 'faculty_code_reconstruction'
                or len(roots) != 1 or len(roots[0]) != 1
                or not isinstance(roots[0][0], SVGMobject)
                or abs(roots[0].width - 6.0) > 0.01
                or any(abs(coord) > 0.01 for coord in roots[0].get_center())
                or roots[0][0].get_fill_opacity() <= 0):
            raise ValueError('The final centered faculty signature is missing.')
    elif not checkpoints or not any(''.join(label['text'].split()) == 'Findelacapsule'
                                    for label in checkpoints[-1]['labels']):
        raise ValueError('Final card is not the last recorded visible state.')


def render_one(entry, output, quality='ql'):
    destination = output / f"{entry['order']:02d}"
    destination.mkdir(parents=True, exist_ok=True)
    os.environ['MANIM_DISABLE_VOICEOVER'] = '1'
    for name, filename in [('TEACHING_CHAPTER_AUDIT_PATH', 'cards.json'),
                           ('TEACHING_TIMING_PATH', 'narration.json'),
                           ('TEACHING_LAYOUT_AUDIT_PATH', 'layout.json')]:
        os.environ[name] = str(destination / filename)
    # A scene accidentally ignoring silent mode must fail before Azure starts.
    from manim_voiceover.services.azure import AzureService

    def forbidden_azure(*args, **kwargs):
        raise RuntimeError('Azure is disabled for this silent course review.')

    AzureService.__init__ = forbidden_azure
    from manim import ManimColor, MathTex, Scene, Tex, Text, tempconfig

    before = input_hashes(entry)
    status = {'lesson_id': entry['lesson_id'], 'number': entry['order'],
              'title': entry['title'], 'mode': 'silent_preview', 'quality': quality,
              'render': 'running', 'azure_disabled': True, 'input_sha256': before,
              'source_sha256': before[entry['scene_file']],
              'runtime_versions': renderer_runtime_versions(),
              'full_motion': 'not_checked', 'listening': 'not_performed',
              'institutional_approval': 'pending', 'release_ready': False}
    write_json(destination / 'STATUS.json', status)
    checkpoints = []
    displayed = WeakKeyDictionary()
    original_play, original_wait = Scene.play, Scene.wait
    depth = 0

    def capture(scene, start, changes):
        labels, seen = [], set()
        # Transform mutates the mesh but leaves the old MathTex.tex_string
        # attached to the original object. Track the visible inscription.
        for change in changes:
            target = change.target_mobject
            if isinstance(target, (Text, Tex, MathTex)):
                displayed[change.mobject] = getattr(target, 'text', getattr(target, 'tex_string', '?'))

        def visit(obj):
            if id(obj) in seen:
                return
            seen.add(id(obj))
            if isinstance(obj, (Text, Tex, MathTex)):
                leaves = obj.family_members_with_points()
                if obj.width < .001 or obj.height < .001 or not any(
                        max(float(m.get_fill_opacity().max()),
                            float(m.get_stroke_opacity().max())) > .05 for m in leaves):
                    return
                box = [float(obj.get_left()[0]), float(obj.get_right()[0]),
                       float(obj.get_bottom()[1]), float(obj.get_top()[1])]
                # BackgroundRectangle.get_color recurses in Manim 0.19. Read
                # rendered RGBA data directly, including only visible paint.
                colors = {ManimColor(rgba[:3]).to_hex() for m in leaves
                          for rgba in [*m.fill_rgbas, *m.stroke_rgbas] if rgba[3] > .05}
                labels.append({'text': displayed.get(obj, getattr(obj, 'text', getattr(obj, 'tex_string', '?'))),
                               'box': box, 'colors': sorted(colors),
                               'outside_frame': box[0] < -7.12 or box[1] > 7.12
                               or box[2] < -4.01 or box[3] > 4.01})
            else:
                for child in obj.submobjects:
                    visit(child)

        for obj in scene.mobjects:
            visit(obj)
        if labels:
            state = {'time': float(scene.renderer.time), 'labels': labels}
            if changes:
                state.update(label_change_start=start, label_changes=len(changes))
            checkpoints.append(state)

    def wrapped(original):
        def call(scene, *args, **kwargs):
            nonlocal depth
            start = float(scene.renderer.time)
            changes = check_label_changes(args) if original is original_play and not depth else []
            depth += 1
            try:
                result = original(scene, *args, **kwargs)
            finally:
                depth -= 1
            if depth == 0:
                capture(scene, start, changes)
            return result
        return call

    Scene.play, Scene.wait = wrapped(original_play), wrapped(original_wait)
    try:
        source = ROOT / entry['scene_file']
        sys.path.insert(0, str(source.parent))
        # Frame rounding changes the timeline. Measure each export in its
        # own renderer instead of scaling the 15 fps clock for a 60 fps file.
        width, height, fps = (1920, 1080, 60) if quality == 'qh' else (854, 480, 15)
        with tempconfig({'pixel_width': width, 'pixel_height': height, 'frame_rate': fps,
                         'verbosity': 'WARNING', 'progress_bar': 'none',
                         'disable_caching': True, 'media_dir': str(destination / 'media'),
                         'output_file': entry['lesson_id'] + '_silent'}):
            spec = importlib.util.spec_from_file_location('coherence_target', source)
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            scene = getattr(module, entry['scene_class'])()
            with observe_preview(scene) as windows:
                scene.render()
            generated = Path(scene.renderer.file_writer.movie_file_path)
        movie = destination / (entry['lesson_id'] + '_silent.mp4')
        shutil.copy2(generated, movie)
        probe = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(movie)]))
        write_json(destination / 'ffprobe.json', probe)
        duration, _ = inspect_streams(probe, 'silent', quality)
        if input_hashes(entry) != before:
            raise ValueError('Source changed during rendering; retain this attempt but rebuild.')
        cards = json.loads((destination / 'cards.json').read_text())
        kinds = [card['kind'] for card in cards]
        validate_cards(cards, scene, checkpoints)
        passages = preview_passages(scene, cards, windows)
        index = destination / 'passages.json'
        write_json(index, {'mode': 'silent_preview', 'speech_timing_verified': False,
                           'lesson_id': entry['lesson_id'], 'passages': passages})
        status.update(render='passed', video_path=str(movie.relative_to(ROOT)),
                      preview_passages_sha256=sha256(index),
                      video_sha256=sha256(movie), duration=duration,
                      chapter_count=kinds.count('chapter'),
                      clipped_state_candidates=sum(any(x['outside_frame'] for x in p['labels'])
                                                   for p in checkpoints),
                      colored_text_candidates=sum(any(c not in {'#000000', '#FFFFFF', '#008100'}
                                                     for x in p['labels'] for c in x['colors'])
                                                  for p in checkpoints))
    except Exception:
        status.update(render='failed', error=traceback.format_exc())
    finally:
        Scene.play, Scene.wait = original_play, original_wait
        write_json(destination / 'checkpoints.json', checkpoints)
        write_json(destination / 'STATUS.json', status)
    return 0 if status['render'] == 'passed' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--order', type=int, action='append')
    parser.add_argument('--quality', choices=('ql', 'qh'), default='ql',
                        help='Record the clock at 480p15 (ql) or 1080p60 (qh).')
    parser.add_argument('--jobs', type=int, default=2, choices=(1, 2),
                        help='Concurrent render processes (default: 2; maximum: 2).')
    parser.add_argument('--worker', help=argparse.SUPPRESS)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / 'review_artifacts'):
        parser.error('Review outputs must be under this repository’s review_artifacts directory.')
    entries = load_catalog()[1]
    if args.worker:
        return render_one(next(e for e in entries if e['lesson_id'] == args.worker),
                          output, args.quality)
    selected = [e for e in entries if not args.order or e['order'] in args.order]
    if args.order and set(args.order) != {e['order'] for e in selected}:
        parser.error('Unknown catalogue number.')

    def run(entry):
        destination = output / f"{entry['order']:02d}"
        destination.mkdir(parents=True, exist_ok=True)
        if (destination / 'STATUS.json').exists():
            raise ValueError(f'Use a new output directory to preserve the previous attempt: {destination}')
        with (destination / 'render.log').open('w') as log:
            result = subprocess.run([sys.executable, __file__, '--output', str(output),
                                     '--quality', args.quality,
                                     '--worker', entry['lesson_id']], cwd=ROOT,
                                    stdout=log, stderr=subprocess.STDOUT, timeout=1800)
        print(f"{entry['order']:02d} {entry['lesson_id']}: {'passed' if result.returncode == 0 else 'failed'}", flush=True)
        return result.returncode

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run, selected))
    return int(any(results))


if __name__ == '__main__':
    raise SystemExit(main())
