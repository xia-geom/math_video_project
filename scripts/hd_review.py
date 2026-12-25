"""Locate reading holds in a high-resolution silent render of the same lesson.

The 15 and 60 fps renders round animation boundaries independently. Sample
the encoded images to locate the cards. Never transplant preview timestamps
to a narrated movie.
"""
from __future__ import annotations

import json
import math

from tools.course_review import sha256, signature

SAMPLES_PER_SECOND = 10
MATCH_THRESHOLD = .98
SEARCH_RADIUS = 2.5


def hd_movie(roots, entry, reference):
    """Accept only a named silent output bound to the same inputs as the reference."""
    name = f"{entry['order']:02d}_{entry['delivery_slug']}"
    folder = next((root / 'videos' / name for root in roots
                   if (root / 'videos' / name / 'STATUS.json').is_file()), None)
    if folder is None:
        raise ValueError(f'Rendu HD manquant : {name}')
    status = json.loads((folder / 'STATUS.json').read_text(encoding='utf-8'))
    video = folder / f'{name}_silent_preview.mp4'
    inputs = reference['input_sha256']
    if (folder.is_symlink() or video.is_symlink() or not video.is_file()
            or status['lesson_id'] != entry['lesson_id'] or status['global_number'] != entry['order']
            or status['scene'] != entry['scene_class'] or status['render'] != 'passed'
            or status['mode'] != 'silent_preview' or status['quality'] != 'qh'
            or status['has_audio'] is not False or status['release_ready'] is not False
            or status['input_sha256'] != inputs or status['input_signature'] != signature(inputs)
            or status['source_sha256'] != inputs[entry['scene_file']]
            or status['runtime_versions'] != reference['runtime_versions']
            or status['video_sha256'] != sha256(video)):
        raise ValueError(f'Rendu HD périmé ou non conforme : {name}')
    return video, status


def _ink(frame, scaler):
    # Most of the picture is white. Measure the ink, downsampling with area
    # averaging so that thin strokes count at both resolutions.
    small = scaler.reformat(frame, width=160, height=90, format='gray', interpolation='AREA')
    return 255 - small.to_ndarray().reshape(-1)


def _reference_frames(video, cards):
    import av
    from av.video.reformatter import VideoReformatter

    indices = [round((c['visible_from'] + .7) * 15) for c in cards]
    if not indices or sorted(set(indices)) != indices:
        raise ValueError('Repères de référence absents ou désordonnés.')
    selected = set(indices)
    scaler = VideoReformatter()
    with av.open(str(video)) as media:
        stream = media.streams.video[0]
        if len(media.streams) != 1 or (stream.width, stream.height, stream.average_rate) != (854, 480, 15):
            raise ValueError('Format de référence inattendu.')
        frames = [_ink(frame, scaler) for j, frame in enumerate(media.decode(stream)) if j in selected]
    if len(frames) != len(cards):
        raise ValueError('Carte de référence hors durée.')
    return frames


def _screen_hd(video, duration):
    import av
    import numpy as np
    from av.video.reformatter import VideoReformatter

    frames = blank = longest = 0
    samples = []
    with av.open(str(video)) as media:
        if len(media.streams) != 1 or len(media.streams.video) != 1:
            raise ValueError(f'Une seule piste vidéo muette requise : {video}')
        stream = media.streams.video[0]
        if (stream.width, stream.height, stream.average_rate, stream.codec_context.name) != (1920, 1080, 60, 'h264'):
            raise ValueError(f'Format HD inattendu : {video}')
        scaler = VideoReformatter()
        for frame in media.decode(stream):
            if (frame.is_corrupt or frame.format.name != 'yuv420p' or frame.time is None
                    or abs(frame.time - frames / 60) > .001):
                raise ValueError(f'Image ou horodatage invalide : {video}, image {frames}')
            buf = frame.planes[0]
            y = np.frombuffer(buf, dtype=np.uint8).reshape(-1, buf.line_size)[:1080, :1920]
            if min(y[:3].min(), y[-3:].min(), y[:, :3].min(), y[:, -3:].min()) < 160:
                raise ValueError(f'Bord du rendu HD à examiner : {video}, image {frames}')
            blank = blank + 1 if y[::2, ::2].min() > 188 else 0
            longest = max(blank, longest)
            if frames % (60 // SAMPLES_PER_SECOND) == 0:
                samples.append(_ink(frame, scaler))
            frames += 1
        if not frames or frames != stream.frames or not math.isfinite(duration) or abs(frames / 60 - duration) > .03:
            raise ValueError(f'Durée HD incohérente : {video}')
    if longest >= 120:
        raise ValueError(f'Écran clair à vérifier pendant {longest} images : {video}')
    return frames, longest, np.asarray(samples)


def locate_card(reference, samples, expected, hold):
    """Find a single contiguous match spanning the reading or reflection hold."""
    import numpy as np

    start = max(0, round((expected - SEARCH_RADIUS) * SAMPLES_PER_SECOND))
    stop = round((expected + hold + SEARCH_RADIUS) * SAMPLES_PER_SECOND)
    ink = reference.astype(np.float32)
    window = samples[start:stop].astype(np.float32)
    if not len(window) or not ink.any() or hold < .7:
        raise ValueError('Carte hors durée ou sans contenu.')
    denominator = (ink * ink).sum() + (window * window).sum(axis=1)
    scores = 2 * (ink * window).sum(axis=1) / denominator
    peak = int(np.argmax(scores))
    threshold = scores[peak] - .012
    left = right = peak
    while left and scores[left - 1] >= threshold:
        left -= 1
    while right + 1 < len(scores) and scores[right + 1] >= threshold:
        right += 1
    length = (right - left + 1) / SAMPLES_PER_SECOND
    if scores[peak] < MATCH_THRESHOLD or length < hold - .30:
        raise ValueError(f'Carte absente ou écourtée à proximité de {expected:.1f} s.')
    # Enter just inside the matching region, away from the incoming fade.
    return round((start + left) / SAMPLES_PER_SECOND + .15, 2)


def hd_cues(reference_video, reference_duration, video, duration, cards):
    if not all(math.isfinite(d) and d > 0 for d in (reference_duration, duration)):
        raise ValueError('Durée de référence ou durée HD invalide.')
    references = _reference_frames(reference_video, cards)
    frames, longest, samples = _screen_hd(video, duration)
    times = []
    for frame, event in zip(references, cards, strict=True):
        expected = event['visible_from'] * duration / reference_duration
        hold = event.get('reflection_end', event['speech_end']) - event['visible_from']
        t = locate_card(frame, samples, expected, hold)
        if times and t <= times[-1]:
            raise ValueError('Repères HD hors séquence.')
        times.append(t)
    return frames, longest, times
