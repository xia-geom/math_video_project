"""Layout and measured narration contracts; no cloud/listening approval is inferred."""
from __future__ import annotations

import ast
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from manim import RIGHT, Text, tempconfig
from manim_voiceover.services.azure import AzureService
from manim_voiceover.tracker import VoiceoverTracker
from pydub import AudioSegment

from tools import tts
from tools.branding import INTRO_TIMING, play_uqam_intro
from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import TeachingScene, assert_inside, panel
from tools.teaching_voiceover import BOOKMARK, SAMPLE_RATE, TeachingAzureService, split_at_bookmarks

ROOT = Path(__file__).resolve().parents[1]

# MAT0339 format rollouts are authored scopes, not ranges of display numbers.
FIRST_BATCH_IDS = frozenset({
    'division_par_inconnue',
    'inequation_denominateur_signe',
    'pourcentages_successifs',
    'logarithme_somme',
    'probabilites_conditionnelles_inversees',
    'independance_incompatibilite',
    'trajet_deplacement_norme',
    'carre_matrice',
    'arrondi_optimum_entier',
    'amplitude_maximum',
    'dephasage_factorisation',
    'frequence_vitesse_angulaire',
    'temps_doublement_existence',
    'periode_longueur_onde',
})
REMAINING_BATCH_IDS = frozenset({
    'solutions_trigonometriques_completes',
    'cas_ambigu_sinus',
    'determinant_nul_compatibilite',
    'comite_ou_podium',
    'issues_equiprobables',
    'tirages_sans_remise',
    'vecteur_normal_directeur',
    'degres_radians_formules',
    'domaine_condensation_logarithmes',
    'reciproque_inverse_numerique',
    'projection_signee_longueur',
    'au_moins_un_complement',
    'esperance_gain_net',
    'region_non_bornee_optimum',
    'extrema_demi_periode',
    'refroidissement_ecart_equilibre',
})


def all_entries():
    return yaml.safe_load((ROOT / 'curriculum/programme_principal_fr.yaml').read_text())['entries']


def chapter_rollout_entries():
    # The approved rollout covered the original catalogue recorded in this
    # dated ledger. Neither display order nor historical aliases define scope.
    historical = json.loads(
        (ROOT / 'reports/course_review/2026-10-10/current/review.json').read_text()
    )
    original_ids = {lesson['lesson_id'] for lesson in historical['lessons']}
    return [entry for entry in all_entries() if entry['lesson_id'] in original_ids]


def first_batch_entries():
    return [entry for entry in all_entries() if entry['lesson_id'] in FIRST_BATCH_IDS]


def remaining_batch_entries():
    return [entry for entry in all_entries() if entry['lesson_id'] in REMAINING_BATCH_IDS]


@pytest.mark.parametrize('entry', all_entries(), ids=lambda e: f"{e['track']}_{e['order']:02d}")
def test_every_lesson_uses_one_shared_opening_and_teaching_adapter(entry):
    text = (ROOT / entry['scene_file']).read_text()
    tree = ast.parse(text)
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    openings = [getattr(node.func, 'id', '') for node in calls
                if getattr(node.func, 'id', '') in {'play_uqam_intro', 'play_lesson_opening'}]
    assert len(openings) == 1
    assert 'TeachingAzureService' in text or 'TeachingScene' in text
    assert 'LOGO_UQAM.png' not in text
    for call in calls:
        if getattr(call.func, 'id', '') == 'AzureService':
            assert not any(k.arg == 'global_speed' for k in call.keywords)


def test_chapter_rollout_scope_preserves_original_catalogue_identities():
    historical = json.loads(
        (ROOT / 'reports/course_review/2026-10-10/current/review.json').read_text()
    )
    original_ids = {lesson['lesson_id'] for lesson in historical['lessons']}
    assert len(original_ids) == 43
    assert {entry['lesson_id'] for entry in chapter_rollout_entries()} == original_ids


def test_chapter_rollout_scope_is_independent_of_order_and_aliases(monkeypatch):
    entries = all_entries()
    expected = {entry['lesson_id'] for entry in chapter_rollout_entries()}
    monkeypatch.setitem(globals(), 'all_entries', lambda: [
        {**entry, 'order': index + 101, 'legacy_id': None}
        for index, entry in enumerate(reversed(entries))
    ])
    assert {entry['lesson_id'] for entry in chapter_rollout_entries()} == expected


def test_first_batch_scope_is_complete_and_independent_of_display_order(monkeypatch):
    entries = all_entries()
    selected = first_batch_entries()
    assert len(selected) == len(FIRST_BATCH_IDS) == 14
    assert {entry['lesson_id'] for entry in selected} == FIRST_BATCH_IDS
    assert FIRST_BATCH_IDS.isdisjoint(entry['lesson_id'] for entry in chapter_rollout_entries())
    monkeypatch.setitem(globals(), 'all_entries', lambda: [
        {**entry, 'order': index + 101, 'legacy_id': None}
        for index, entry in enumerate(reversed(entries))
    ])
    assert {entry['lesson_id'] for entry in first_batch_entries()} == FIRST_BATCH_IDS


def test_remaining_batch_completes_catalogue_independently_of_display_order(monkeypatch):
    entries = all_entries()
    original_ids = {entry['lesson_id'] for entry in chapter_rollout_entries()}
    selected = remaining_batch_entries()
    assert len(selected) == len(REMAINING_BATCH_IDS) == 16
    assert {entry['lesson_id'] for entry in selected} == REMAINING_BATCH_IDS
    assert REMAINING_BATCH_IDS.isdisjoint(original_ids | FIRST_BATCH_IDS)
    assert original_ids | FIRST_BATCH_IDS | REMAINING_BATCH_IDS == {
        entry['lesson_id'] for entry in entries
    }
    monkeypatch.setitem(globals(), 'all_entries', lambda: [
        {**entry, 'order': index + 101, 'legacy_id': None}
        for index, entry in enumerate(reversed(entries))
    ])
    assert {entry['lesson_id'] for entry in remaining_batch_entries()} == REMAINING_BATCH_IDS


@pytest.mark.parametrize('entry', chapter_rollout_entries() + first_batch_entries()
                         + remaining_batch_entries(),
                         ids=lambda e: e['lesson_id'])
def test_migrated_lessons_keep_shared_title_opening_and_closing(entry):
    tree = ast.parse((ROOT / entry['scene_file']).read_text())
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    openings = [getattr(node.func, 'id', '') for node in calls
                if getattr(node.func, 'id', '') in {'play_uqam_intro', 'play_lesson_opening'}]
    assert openings == ['play_lesson_opening']
    endings = [call for call in calls if getattr(call.func, 'id', '') == 'play_lesson_closing']
    assert len(endings) == 1


@pytest.mark.parametrize('entry', first_batch_entries() + remaining_batch_entries(),
                         ids=lambda e: e['lesson_id'])
def test_mat0339_authored_cards_fit_at_their_actual_sizes(entry, tmp_path, monkeypatch):
    """Construct the real shared cards, without rendering the lesson body."""
    def spoken_literal(node):
        """Resolve literal speech plus explicit letter helpers, without eval."""
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, ast.JoinedStr):
            return ''.join(spoken_literal(value) for value in node.values)
        if (isinstance(node, ast.FormattedValue) and node.conversion == -1
                and node.format_spec is None):
            return spoken_literal(node.value)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == 'tts'
                and node.func.attr == 'char' and len(node.args) == 1 and not node.keywords
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)):
            return tts.char(node.args[0].value)
        raise ValueError('Expected a spoken literal with optional tts.char letter helpers.')

    tree = ast.parse((ROOT / entry['scene_file']).read_text())
    names = {'LESSON_TITLE', 'LESSON_OBJECTIVE', 'CHAPTERS'}
    authored = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in names
    }
    closing = next(node for node in ast.walk(tree) if isinstance(node, ast.Call)
                   and getattr(node.func, 'id', '') == 'play_lesson_closing')
    recap, practice_tex, task = map(ast.literal_eval, closing.args[2:5])
    spoken = {kw.arg: spoken_literal(kw.value) for kw in closing.keywords
              if kw.arg in {'recap_spoken', 'practice_spoken'}}
    reveal = next(kw.value for kw in closing.keywords if kw.arg == 'solution')
    assert isinstance(reveal, ast.Call) and reveal.func.id == 'PracticeSolution'
    solution = PracticeSolution(**{kw.arg: spoken_literal(kw.value) for kw in reveal.keywords})
    chapters = authored['CHAPTERS']
    assert len(chapters) in {3, 4}
    boundaries = sorted(
        (node for node in ast.walk(tree) if isinstance(node, ast.Call)
         and getattr(node.func, 'id', '') == 'play_chapter_outline'),
        key=lambda node: node.lineno,
    )
    assert [ast.literal_eval(node.args[2]) for node in boundaries] == list(range(len(chapters)))

    scene = SimpleNamespace(mobjects=[], page=None, camera=SimpleNamespace(),
                            renderer=SimpleNamespace(time=0.0))

    def advance(duration):
        scene.renderer.time += duration

    scene.play = lambda *args, run_time: advance(run_time)
    scene.wait = advance
    scene.remove = lambda *args: None
    monkeypatch.delenv('TEACHING_CHAPTER_AUDIT_PATH', raising=False)
    with tempconfig({'media_dir': str(tmp_path)}):
        play_lesson_opening(scene, authored['LESSON_TITLE'], authored['LESSON_OBJECTIVE'])
        for active, boundary in enumerate(boundaries):
            play_chapter_outline(scene, chapters, active, ast.literal_eval(boundary.args[3]))
        play_lesson_closing(scene, authored['LESSON_TITLE'], recap, practice_tex, task,
                            **spoken)
        # Preserve legacy geometry coverage above. The real course now holds
        # both the prompt and the correction on screen at the same time.
        capsule = SimpleNamespace(mobjects=[], page=None, camera=SimpleNamespace(),
                                  renderer=scene.renderer, play=scene.play, wait=scene.wait,
                                  remove=scene.remove, capsule_protocol=True)
        play_lesson_opening(capsule, authored['LESSON_TITLE'], authored['LESSON_OBJECTIVE'])
        for active, boundary in enumerate(boundaries):
            play_chapter_outline(capsule, chapters, active, ast.literal_eval(boundary.args[3]))
        play_lesson_closing(capsule, authored['LESSON_TITLE'], recap, practice_tex, task,
                            solution=solution, **spoken)
        assert capsule.chapter_review_events[-3]['math'] == solution.formula


def test_card_narration_uses_the_shared_ssml_profile_and_plain_caption():
    calls = []
    context = object()

    def voiceover(**kwargs):
        calls.append(kwargs)
        return context

    spoken = 'Vérifiez ' + tts.char('x') + ' avant de diviser.'
    scene = SimpleNamespace(voiceover=voiceover)
    assert TeachingScene.chapter_narration(scene, spoken) is context
    assert calls == [{'text': tts.ssml(spoken), 'subcaption': tts.strip_ssml(spoken)}]
    assert '<' not in calls[0]['subcaption']


def test_default_is_mai_21_with_existing_teaching_profile(monkeypatch):
    monkeypatch.delenv('MANIM_VOICE', raising=False)
    assert tts.resolve_voice() == tts.MAI_VOICE_2_1
    assert tts.VOICE_CONFIGS[tts.MAI_VOICE_2_1] == '-3%'
    assert tts.VOICE_STYLES[tts.MAI_VOICE_2_1] is None


def test_panel_grows_without_shrinking_text():
    content = Text('Une formule lisible dans son cadre', font_size=32)
    original = (content.width, content.height, content.font_size)
    frame = panel(content, width=2, height=0.5)
    assert (content.width, content.height, content.font_size) == pytest.approx(original)
    assert_inside(content, frame[0], 0.28)
    content.shift(RIGHT * 0.5)
    with pytest.raises(ValueError, match='outside'):
        assert_inside(content, frame[0], 0.28)


def test_crowded_panel_requires_reorganization():
    with pytest.raises(ValueError, match='split'):
        panel(Text('Une très longue phrase ' * 8, font_size=36))


def test_logo_is_single_clean_opening():
    events = []
    scene = SimpleNamespace(mobjects=[], camera=SimpleNamespace(background_color=None),
                            play=lambda *a, **kw: events.append(kw['run_time']),
                            wait=lambda t: events.append(t))
    play_uqam_intro(scene)
    assert sum(events) == pytest.approx(1.5)
    assert sum(INTRO_TIMING.values()) == pytest.approx(1.5)
    with pytest.raises(RuntimeError, match='Duplicate'):
        play_uqam_intro(scene)


def test_balanced_ssml_fragments_keep_tags_and_coordinates():
    text = tts.ssml("Regardons. <bookmark mark='a'/> Puis " + tts.char('x') + ". <bookmark mark='b'/> Voilà.")
    parts = split_at_bookmarks(text)
    assert len(parts) == 3
    for part in parts:
        ET.fromstring('<root>' + part['ssml'] + '</root>')
    assert parts[-1]['distance'] == len(BOOKMARK.sub('', text))
    assert tts.char('x') in parts[1]['ssml']
    with pytest.raises(ValueError, match='Duplicate'):
        split_at_bookmarks("A<bookmark mark='a'/>B<bookmark mark='a'/>")


@pytest.mark.parametrize('voice', [tts.MAI_VOICE_2, tts.MAI_VOICE_2_1])
def test_mai_bookmarks_use_actual_pcm_samples(tmp_path, monkeypatch, voice):
    service = object.__new__(TeachingAzureService)
    service.voice, service.style, service.prosody = voice, None, None
    service.output_format, service.cache_dir = tts.AZURE_OUTPUT_FORMAT, tmp_path
    service.global_speed = 1.0
    service._whisper_model = None
    service.audio_callback = lambda *args, **kwargs: None
    service.get_cached_result = lambda *args: None
    service.get_audio_basename = lambda data: 'measured_test'
    durations = iter([700, 1300, 500])
    generated = []

    def fake_synthesis(self, text, cache_dir=None, **kwargs):
        name = f'fixture_{len(generated)}.wav'
        generated.append(text)
        AudioSegment.silent(duration=next(durations), frame_rate=SAMPLE_RATE).export(tmp_path / name, format='wav')
        return {'original_audio': name}

    monkeypatch.setattr(AzureService, 'generate_from_text', fake_synthesis)
    text = tts.ssml(
        "Une phrase. <bookmark mark='a'/><break time='120ms'/>"
        "<bookmark mark='pause'/> Une autre. <bookmark mark='b'/> Fin."
    )
    # Exercise the real upstream wrapper: final_audio and cache metadata.
    data = service._wrap_generate_from_text(text)
    assert data['input_data']['voice'] == voice
    assert data['bookmark_anchors']['a']['sample'] == 33600
    assert data['bookmark_anchors']['pause']['sample'] == 39360
    assert data['bookmark_anchors']['b']['sample'] == 101760
    assert len(generated) == 3
    assert any(clip.get('authored_silence') for clip in data['clips'])
    tracker = VoiceoverTracker(SimpleNamespace(renderer=SimpleNamespace(time=0)), data, tmp_path)
    assert tracker.bookmark_times['a'] == pytest.approx(0.7)
    assert tracker.bookmark_times['pause'] == pytest.approx(0.82)
    assert tracker.bookmark_times['b'] == pytest.approx(2.12)
    # MP3 metadata may include codec-padding frames; decoded PCM is exact.
    assert 2.62 <= tracker.duration < 2.68
    decoded = AudioSegment.from_file(tmp_path / data['final_audio'])
    assert int(decoded.frame_count()) == 125760
    assert all(b['boundary_type'] == 'AuthoredBookmarkAnchor' for b in data['word_boundaries'])


def test_narrated_setup_does_not_silently_accept_missing_credentials(monkeypatch):
    from tools.teaching_layout import TeachingScene
    monkeypatch.setattr('dotenv.load_dotenv', lambda *args, **kwargs: False)
    for key in ('MANIM_DISABLE_VOICEOVER', 'SPEECH_KEY', 'SPEECH_REGION',
                'AZURE_SUBSCRIPTION_KEY', 'AZURE_SERVICE_REGION'):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(RuntimeError, match='SPEECH_KEY'):
        TeachingScene().setup_narration()


def test_period_arrow_stays_below_time_labels(tmp_path, monkeypatch):
    import importlib.util
    import sys

    from tools.course_catalog import load_catalog, resolve

    manim = pytest.importorskip('manim')
    entry = resolve('extrema_demi_periode', load_catalog()[1])
    spec = importlib.util.spec_from_file_location(
        'period_clearance_regression', ROOT / entry['scene_file'],
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    with manim.tempconfig({'media_dir': str(tmp_path / 'media')}):
        scene = getattr(module, entry['scene_class'])()
        scene.page = None
        # Exercise the authored page layout; the moving probe is irrelevant
        # to the stationary labels and interval arrows checked here.
        monkeypatch.setattr(scene, 'play', lambda *args, **kwargs: None)
        monkeypatch.setattr(scene, 'explain', lambda *args, **kwargs: None)
        scene._follow_cycle()

    family = scene.page.get_family()
    arrows = [obj for obj in family if isinstance(obj, manim.DoubleArrow)]
    assert len(arrows) == 2
    period_arrow = max(arrows, key=lambda obj: obj.width)
    labels = [obj for obj in family if isinstance(obj, manim.MathTex)
              and obj.tex_string in {'3', '9{,}2', '15{,}4'}]
    assert len(labels) == 3
    for label in labels:
        clearance = label.get_bottom()[1] - period_arrow.get_top()[1]
        assert clearance >= 0.14, (label.tex_string, clearance)

    # Moving the arrow down must preserve the instants that bound one cycle.
    labels_by_text = {label.tex_string: label for label in labels}
    assert period_arrow.get_start()[0] == pytest.approx(
        labels_by_text['3'].get_center()[0], abs=0.01,
    )
    assert period_arrow.get_end()[0] == pytest.approx(
        labels_by_text['15{,}4'].get_center()[0], abs=0.01,
    )
