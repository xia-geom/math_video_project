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
    # 2026-12-25: listened to archived gaps, pronunciation and extra-speech reports.
    # Only the verified takes are excluded, never a sentence, voice or model.
    '2409391ad3161ce47e4ff2ceccefdfdb19234499a570a5c0fffbb44c60490525': 'arrondi_optimum_entier',
    'aaa5d668064f557623701837a5e429f716d1b578ac6601814620cb6ac0f3d8d3': 'arrondi_optimum_entier',
    '959f924782542ef04a7782d0eff80fc38d567d96aaa2fa4833a040a2813e2a7e': 'arrondi_optimum_entier',
    'd244ceac26e021c730ab9e11a60e4132bb4994d2eaf46705c0eb803b9578fd84': 'carre_matrice',
    'b07f0377eaa6f76eefaaddcaaea9f4c394ce3fc0c4047c160da107a1ddc2a6a1': 'carre_matrice',
    '5387912be3b6e6c139977301ccd89ae0808e377cf99e5e8ae46d225312bdb12c': 'determinant_et_matrice_inverse',
    'f6579f2b1a13e68d66e5c5179d94bab5186b9043a05acf96fa7f804ca199d4ea': 'determinant_et_matrice_inverse',
    '2b5327ca1d1d0665656a3709719eb63d2642974888b631e6f2f96234de8f612f': 'determinant_et_matrice_inverse',
    '359019b3345651b7677d660e678b808856f95643f5699663c751b43930618c28': 'egalite_de_fonctions',
    '7439507f1dcb0dc4d8bdf16a2fddccd064faa5d81c36e03a3fb9d31047d658cc': 'elimination_variables',
    '1c2069c8325f51fa3522f0ed32965485425b8667eb7c6ab5c33e87d6f704cfcd': 'elimination_variables',
    'a4dc5c5320a68b4017755dbb292c72ed2d76f35d951874b9d2b2b5add56ba02d': 'elimination_variables',
    '7d318446b28ccf7bddb9f8cce7ecd3de6116a8d358c06cdc772c330f31d5afde': 'elimination_variables',
    '296cf009a934288b9f13d0e6b6cdfa6741858a66d29ab99ecfb16c67632e4c0c': 'equations_droite_plan',
    '246e47602df8649c0498b9acc21cae07647c936169c4bb951a03b0002b8b7a10': 'equations_droite_plan',
    '5dd935222f4fec0244e9602e9a0036d3b669af03e58501c15cca2bb32438784b': 'equations_droite_plan',
    '5e0697094609124a24e84abc74df6056cf8aa8fbd20de11ebf07db1752a877c9': 'equations_droite_plan',
    '7245f4acc7686954bb8793afb5234623a2fa301b8208417187329984b201df23': 'equations_droite_plan',
    'c038e8835fb9b385503051582f1b6133c6f5d2b9e1c1694200c1a8113316e9bd': 'equations_droite_plan',
    '3e796340f37a75939663ff0c6ef704a7a5b62ce791d5d644657abd9ebb7e7d32': 'equations_droite_plan',
    'c9589fe25621cccbc11390b8e941196c142a3de8a5ef504dad338cc502423c1a': 'fonction_reciproque',
    '2a91490f357f7cf9fc9ae281af4bdeab9bda75d7935856470e7826d96f696caf': 'fonctions_rationnelles',
    'f97cd3c6139c56fd7d51f79179c83a597881c12998c33b535da5146d755abbe4': 'fonctions_rationnelles',
    'd73ec27bccb2566516a069eab1e6c96d57289557714c7b5872ab850ca72b16ff': 'fonctions_trigonometriques_inverses',
    'b497e50349036d0b312bf9f35d0013b3994776d08dde387bb59b96e06400d947': 'inequation_denominateur_signe',
    'fe68ff59e33eb19f28af7db3a3a0e422f1974fa2fdc3e641cad9ff690f9df755': 'inequation_denominateur_signe',
    '97368c9a08915a703a3692b4aaf8727ec0b67cb998c8058cabd14d42d6336b9f': 'inequation_denominateur_signe',
    '51e1e6e7e4dff5d19fabb8dd87e232a2daed119c04fcee84de892aaad27887ef': 'lire_les_proprietes_d_un_graphe',
    '76bafd47295d9984780e0e49e270094b54ac5e2f95103fb1cbc884b024504724': 'lire_les_proprietes_d_un_graphe',
    'f519b25a3277fdfd5e42d05cecc1e82f5359fc85d97ac094834a90cefd010e8e': 'lois_sinus_cosinus',
    '98bd51385740b21c1627ea5650fc360eecc095fe3b05fbb9395d29408234464e': 'modeles_probabilistes',
    'e5e7e3547162aadcea540f65513002ae4e137a0bbae29c62b046e13f7452f2f3': 'modeles_probabilistes',
    '5b04d46e79abba8b5a300d7a8f9848ef67d32c2b2128e8c6bdd857f88be904fc': 'multiplicite_des_racines',
    '378746d28855ec6b59a471bc719ac119e4d70e20b8f01085cd2eab3bd9ebace1': 'multiplicite_des_racines',
    '6b76bd24f37b8ec367356e11725298b5f6796b3f496b8ca8830161f3fca80a4c': 'notation_sigma',
    '55dab21cbf0365c19fb09f8e4fac8f48050fc032da3e94ea2c5ff48f62a13ceb': 'notation_sigma',
    '16696016bc50213ce89ed1b317e9c85309661076c4df30fe58ca7221bd82e501': 'operations_nombres_reels',
    'b36b23813d1991fd163c844c5c04e9932bc30419b49cfe0dfc8e51b26c0d3c5a': 'operations_nombres_reels',
    '155c2355d974851ab0417a5b3322b37a9a6cfee23e2ffa8a4d2c0f45b9139e23': 'operations_sur_les_fonctions',
    '6c6516ee0e149af8c6ff04db7afe3ef8545d7af8d2090aa93fb82b909133a37c': 'operations_sur_les_fonctions',
    '5080f43a3b1a2a5a30c810d746667972fcc8c6066efc4bcc180e6615b5d3cdca': 'operations_sur_les_matrices',
    '2daa76f10fe146b8565b9cf278829fbb8973567a6534707b4b77415e8f684f90': 'operations_sur_les_matrices',
    'd723e71f590b69df0bb70511831eed532a2d863e7eda98689ea85b3cea71d47f': 'operations_sur_les_matrices',
    'd5c05dbf4d7dbebe470d729ee28be8098762f165c7844dfae80edc8ef40156a4': 'operations_sur_les_matrices',
    '6bc81c4c054091b8449da0e55b0688bfb021c2626b0672b70cd599d5f5303e79': 'operations_sur_les_matrices',
    '64fec0f6975808e48eecfe41a0ede6373f160fc962e480d4a3280322f5cc328c': 'pourcentages_successifs',
    '16c9c06795928630868a7428228437be7601c075a3bece3fde081b05b0f6f0cc': 'pourcentages_successifs',
    '6f687d194468fc390dd25a2b0b8832c9e590e094adc627c128b3b17c4fbe7bf5': 'programmation_lineaire',
    '4b6ed0122c9d74c6ba68787b68649ce379ea8c1cca609c6041fef2a6e5f1da44': 'programmation_lineaire',
    'c60df9dd15c381e1b0cb8979f395e7c87e303b108f4ea52ce18a0f4b051c90c5': 'racine_carree_et_valeur_absolue',
    '0079a7d5f3d16bb999ce46bb15a90cb4cc52a818c87d3a83ae50d673d16c73fa': 'reciproque_inverse_numerique',
    '413d67a34714bb3f35d462f133c08762e643788b38343d710c898486b7c8195b': 'region_non_bornee_optimum',
    'ff69da6e89b3d942d073363e2bfb85a734e4dcb78d848c2d49c334edb1164f93': 'region_non_bornee_optimum',
    '113f1252ee667a8e200d1dde04c7711325ccbc67f0d3ba0fcdb81c27023d2340': 'region_non_bornee_optimum',
    '46ebeb2c4173b5736ac921f4a27c7bcf748ccfc1d8752f76607dd15d3315dcaf': 'regle_cramer',
    '83b925dd8f14dd9270fca772fe53bdde8bdd0ab7cef7e651f0f6ec13b9cfa609': 'regle_cramer',
    'c70a7be11973467f9621afc668ddc630ed4ada804c039f6adf88630870d8d2f3': 'regle_cramer',
    'f724f8f542356b6a93dc17db33a4f59d693340f15265edca9bd70f8c6b9a65f4': 'regle_cramer',
    'f157f9ff21737c1957a617943a2851469fa59a629ec7b6b83597c79e94f5ee27': 'regle_cramer',
    '9dc64335199bbfff4cecf044936ee2d0b58a58ff3f333574be748dec82d238e4': 'solutions_parasites',
    '397342ef8b3bc30396c9027d4c3a09a3808cb6e515c32bbf6940ab06b8c1e409': 'solutions_parasites',
    'b5248fa1cf9ca22ee4c1dac4be654cdf146f1c96cede63500bbcc248ef26cb1c': 'solutions_parasites',
    'd115a7821891e11ebd9f9242e33320fb0b140243452a1963d0b2626f08e5160c': 'temps_doublement_existence',
    'cf7e4b365cce9573877cd0d41e8a56e3670526e5112560cf331518a81eebc824': 'temps_doublement_existence',
    '5e95238c0cb7e5b32a31e414dac32666b1bf80176b4a1c7d0d2f439e584a2a7d': 'variables_et_polynomes',
    '5bae9d33f4f0c0d25526c164aca12dfc17518c7738371f450eb3b11725b198c3': 'vecteur_normal_directeur',
    '0fe964eea92ef1e48d8dfddc201528dde1a1c0cc663eb28fe623fbc0ee48e67d': 'vecteur_normal_directeur',
    'c73a19b646cfd62af53c53f3d7b96af5092344588e351c41831e9c5bf2c6a40a': 'vecteurs_dans_r2_et_r3',
    '260332481d23b22c6626f7281ead011e8836b5ed9b53d0047d3d9f10afc6e6a6': 'vecteurs_dans_r2_et_r3',
    'e1f16f263dad075b7b7c5fbfcd11b1cfb8e7c38af63d16ea8bf2899e26973e36': 'vecteurs_dans_r2_et_r3',
    '5bd2dde84906df2b554287eb8b7bd882813d5195d88b8edcb7cf704ce6e95817': 'vecteurs_dans_r2_et_r3',
    '34770600781abcc3b122eb0de7074c1ef4de4e97a7a8b18817ae594ac47c57e3': 'vecteurs_dans_r2_et_r3',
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
