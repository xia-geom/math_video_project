"""Teaching Azure adapter with measured, explicitly authored bookmark anchors.

MAI's concept clips are concatenated at PCM sample boundaries. These anchors
are not ASR/word timestamps and are never estimated from word counts. Non-MAI
voices retain the upstream Azure adapter's native boundary events.
"""
from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from manim_voiceover.services.azure import AzureService
from pydub import AudioSegment

from tools import tts

BOOKMARK = re.compile(r"<bookmark\s+mark=['\"](?P<mark>\w+)['\"]\s*/>")
TAG = re.compile(r'<[^>]+>')
BREAK = re.compile(r"<break\s+time=['\"](?P<value>\d+(?:\.\d+)?)(?P<unit>ms|s)['\"]\s*/>")
ATOMIC_PRONUNCIATION_TAGS = frozenset({'phoneme', 'say-as', 'sub'})
SAMPLE_RATE = 48000
TICKS = 10_000_000

# Exact bytes confirmed during listening. Retakes of the same text remain eligible.
# Include both the constituent clip and the assembled recording for anchored speech.
REJECTED_AUDIO = {
    'b5a66edb21dfa398d4ecfec2298cc0e83aa0278a383c6cdf8425f766537db3d9': 'operations_sur_les_vecteurs',
    '6b5cb6bdfa154c8d29b173e43a3482432fb9660c1659dde444d85d66031f2ee6': 'operations_sur_les_vecteurs',
    '7633c77defa396b76b259c497e0b6b8d4272863357d3f83c78bb17d964d6b3e6': 'vecteurs_dans_r2_et_r3',
    'e71b5edc4858d7a1d537b1e9c4d4ef479bdc8af67b2e22f9b526a3cf9207a949': 'vecteurs_dans_r2_et_r3',
    '1c3f43785d13cdef9c9f06f0f6068041d13bf7ee615723d0f7205e0329af521b': 'equations_droite_plan',
    'd75d7bcb644f8152212d8f2e74d865d8c82a8daf640aca9673f44cee22f2f92e': 'elimination_variables',
    'b89c6c7dc03b8da043fc18e96f32b10665ffcb4f648842a4817f7732d9ae0ff0': 'regle_cramer',
    '26c3bb07c12ff3179c5a9967013dfaf903ebdd21c996e8b0c43b2c046148e307': 'programmation_lineaire',
    '917e698712504aff0e0102f9348a4eaea29e10302b12b71ace9f01131a329856': 'du_cercle_unite_a_la_fonction_sinus',
}


def check_cached_audio(record, directory):
    """Refuse a known bad take without turning it into a billable cache miss."""
    root = Path(directory).resolve()
    names = {record.get('original_audio'), record.get('final_audio')}
    names.update(clip.get('audio') for clip in record.get('clips', []))
    for name in names:
        if not name:  # An authored pause has no audio file.
            continue
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            raise ValueError('Cached teaching audio must stay inside its cache directory.')
        if not path.is_file():
            # Historical assembled recordings may not retain every constituent.
            continue
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest in REJECTED_AUDIO:
            raise RuntimeError(
                f'Rejected cached audio for {REJECTED_AUDIO[digest]} ({digest[:12]}). '
                'Use a reviewed retake in a separate cache. No automatic retry.'
            )


def split_at_bookmarks(text):
    """Preserve SSML wrappers and the original adapter's character coordinates."""
    ET.fromstring('<root xmlns:mstts="https://www.w3.org/2001/mstts">' + text + '</root>')
    stack, result, marks = [], [], set()
    cursor = distance = 0
    for match in [*BOOKMARK.finditer(text), None]:
        stop = match.start() if match else len(text)
        raw = text[cursor:stop]
        prefix = ''.join(opening for _, opening in stack)
        for token in TAG.findall(raw):
            if token.startswith('</'):
                name = token[2:-1].strip()
                if not stack or stack[-1][0] != name:
                    raise ValueError('Unbalanced SSML wrapper at a bookmark.')
                stack.pop()
            elif not token.endswith('/>') and not token.startswith(('<!', '<?')):
                name = re.match(r'<([\w:-]+)', token).group(1)
                stack.append((name, token))
        # Reopening an alias or phoneme on both sides can pronounce one token
        # twice. Only structural wrappers may span a synthesized boundary.
        if match:
            atomic = next((name for name, _ in stack
                           if name.rsplit(':', 1)[-1] in ATOMIC_PRONUNCIATION_TAGS), None)
            if atomic:
                raise ValueError(
                    f"Narration bookmark '{match.group('mark')}' splits an atomic "
                    f'pronunciation element ({atomic}).'
                )
        fragment = prefix + raw + ''.join(f'</{name}>' for name, _ in reversed(stack))
        distance += len(raw)
        mark = match.group('mark') if match else None
        if mark in marks:
            raise ValueError(f'Duplicate narration bookmark: {mark}')
        if mark:
            marks.add(mark)
        result.append({'ssml': fragment, 'raw': raw, 'distance': distance, 'mark': mark})
        cursor = match.end() if match else len(text)
    if stack:
        raise ValueError('Unclosed SSML wrappers.')
    return result


class TeachingAzureService(AzureService):
    """Shared teaching profile, with no extra post-synthesis slowdown."""

    def __init__(self, voice=tts.VOICE_ID, **kwargs):
        options = tts.azure_service_kwargs(voice)
        options.update(kwargs)
        if options.get('global_speed', 1.0) != 1.0:
            raise ValueError('Use the shared SSML rate, not a second audio speed multiplier.')
        super().__init__(**options)

    def get_cached_result(self, input_data, cache_dir):
        # Both the upstream single-clip service and our bookmarked path call this hook.
        result = super().get_cached_result(input_data, cache_dir)
        if result is not None:
            check_cached_audio(result, cache_dir)
        return result

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        if not tts.is_mai_voice(self.voice):
            return super().generate_from_text(text, cache_dir=cache_dir, path=path, **kwargs)
        # Validate the complete authored thought, including collisions across
        # bookmarks, before an old cache entry can bypass pronunciation checks.
        tts.validate_pronunciation(text)
        if not BOOKMARK.search(text):
            prepared = tts.prepare_math_speech(text)
            result = dict(super().generate_from_text(
                prepared, cache_dir=cache_dir, path=path, **kwargs
            ))
            # Upstream keys and SSML describe the actual synthesis request.
            # Keep authored metadata without mutating a returned cache object;
            # this path has no bookmarks whose character offsets need mapping.
            result['input_text'] = text
            if prepared != text:
                result['pronunciation_policy'] = tts.PRONUNCIATION_POLICY_VERSION
                result['prepared_input_text'] = prepared
            else:
                result.pop('pronunciation_policy', None)
                result.pop('prepared_input_text', None)
            return result
        parts = split_at_bookmarks(text)
        prepared_parts = [tts.prepare_math_speech(part['ssml']) for part in parts]
        directory = Path(cache_dir or self.cache_dir)
        data = {'input_text': text, 'service': 'teaching_azure_pcm_anchors_v2',
                'voice': self.voice, 'style': self.style, 'prosody': self.prosody,
                'output_format': self.output_format, 'kwargs': kwargs}
        if any(prepared != part['ssml'] for part, prepared in zip(parts, prepared_parts)):
            # Invalidate only affected narration. Unchanged thoughts retain
            # their existing key; constituent Azure keys use prepared SSML too.
            data['pronunciation_policy'] = tts.PRONUNCIATION_POLICY_VERSION
            data['prepared_fragments'] = prepared_parts
        cached = self.get_cached_result(data, directory)
        if cached is not None:
            return cached
        audio = AudioSegment.silent(duration=0, frame_rate=SAMPLE_RATE).set_channels(1)
        samples, coordinates, anchors, clips = 0, {0: 0}, {}, []
        for part, prepared in zip(parts, prepared_parts):
            spoken = tts.strip_ssml(prepared).strip()
            if not spoken and '<break' in part['raw']:
                milliseconds = sum(
                    float(match.group('value')) * (1000 if match.group('unit') == 's' else 1)
                    for match in BREAK.finditer(part['raw'])
                )
                if milliseconds:
                    clip = AudioSegment.silent(
                        duration=milliseconds, frame_rate=SAMPLE_RATE
                    ).set_channels(1).set_sample_width(2)
                    frames = int(clip.frame_count())
                    clips.append({'audio': None, 'start_sample': samples,
                                  'samples': frames, 'authored_silence': True})
                    audio += clip
                    samples += frames
            elif spoken:
                clip_data = super().generate_from_text(prepared, cache_dir=directory, **kwargs)
                clip = AudioSegment.from_file(directory / clip_data['original_audio'])
                clip = clip.set_frame_rate(SAMPLE_RATE).set_channels(1).set_sample_width(2)
                frames = int(clip.frame_count())
                clips.append({'audio': clip_data['original_audio'], 'start_sample': samples,
                              'samples': frames})
                audio += clip
                samples += frames
            ticks = round(samples * TICKS / SAMPLE_RATE)
            coordinates[part['distance']] = ticks
            if part['mark']:
                anchors[part['mark']] = {'sample': samples, 'seconds': samples / SAMPLE_RATE}
        if samples == 0:
            raise ValueError('Narration contains no audio.')
        # manim-voiceover 0.3.7 measures duration with mutagen.MP3.
        # Join in PCM first, then encode one gapless MP3 for its tracker.
        filename = path or self.get_audio_basename(data) + '.mp3'
        audio.export(directory / filename, format='mp3', bitrate='192k')
        boundaries = [{'audio_offset': ticks, 'text_offset': distance, 'word_length': 0,
                       'text': '', 'boundary_type': 'AuthoredBookmarkAnchor'}
                      for distance, ticks in sorted(coordinates.items())]
        return {'input_text': text, 'input_data': data, 'original_audio': filename,
                'word_boundaries': boundaries, 'bookmark_anchors': anchors,
                'timing_basis': 'measured_pcm_fragments', 'sample_rate': SAMPLE_RATE,
                'clips': clips}
