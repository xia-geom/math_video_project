"""Regression checks at the offline speech boundary. No credentials or synthesis."""
from __future__ import annotations

import os
from types import SimpleNamespace

import pytest
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.azure import AzureService

from scripts.review_course_speech import offline_session, passage, validate_practice, validate_waits
from tools import tts
from tools.course_catalog import load_catalog
from tools.teaching_voiceover import REJECTED_AUDIO


def test_unrelated_labels_cannot_be_morphed_in_the_offline_run(tmp_path):
    from manim import (
        AnimationGroup,
        Dot,
        MathTex,
        ReplacementTransform,
        Scene,
        Text,
        Transform,
        TransformFromCopy,
        VGroup,
        tempconfig,
    )

    from scripts.teaching_revision.labels import check_label_changes
    from tools.teaching_transitions import ChangeLabel, ReplaceLabel

    with tempconfig({'media_dir': str(tmp_path), 'dry_run': True, 'verbosity': 'ERROR'}):
        first = MathTex('f(x)=2x')
        second = VGroup(Text('Image'), MathTex('0,2,4'))
        scene = Scene()
        original_play = Scene.play
        with offline_session([]):
            for change in (Transform, ReplacementTransform, TransformFromCopy):
                with pytest.raises(ValueError, match='shape morph'):
                    scene.play(AnimationGroup(change(first, second)))
            changes = [ChangeLabel(first, second), ReplaceLabel(first, second)]
            assert check_label_changes([AnimationGroup(*changes), Transform(first, first.copy().scale(.8)),
                                        Transform(Dot(), Dot().scale(2))]) == changes
        assert Scene.play is original_play


def test_offline_session_keeps_prepared_letters_separate_from_captions(monkeypatch):
    monkeypatch.setenv('AZURE_SUBSCRIPTION_KEY', 'test-only')
    monkeypatch.setenv('TEACHING_TIMING_PATH', 'unused')
    scene = SimpleNamespace(teaching_page_title='Un point',
                            mobjects=[SimpleNamespace(family_members_with_points=lambda: [1])])
    body = tts.ssml(f"Voici {tts.char('x')}. <bookmark mark='height'/>Voici {tts.char('y')}.")
    original = VoiceoverScene.voiceover
    rows = []
    with offline_session(rows):
        assert 'AZURE_SUBSCRIPTION_KEY' not in os.environ
        assert 'TEACHING_TIMING_PATH' not in os.environ
        with pytest.raises(RuntimeError, match='disabled'):
            AzureService()
        with VoiceoverScene.voiceover(scene, text=body, subcaption='Voici x. Voici y.'):
            VoiceoverScene.wait_until_bookmark(scene, 'height')
    assert os.environ['AZURE_SUBSCRIPTION_KEY'] == 'test-only'
    assert VoiceoverScene.voiceover is original
    row, = rows
    assert row['waits'] == ['height']
    assert row['caption'] == 'Voici x. Voici y.'
    assert row['prepared'] == 'Voici iks. Voici i grec.'
    assert 'duration' not in row and 'start' not in row


def test_waiting_for_speech_after_clearing_the_canvas_fails():
    scene = SimpleNamespace(mobjects=[SimpleNamespace(family_members_with_points=lambda: [])])
    with offline_session([]):
        with pytest.raises(ValueError, match='empty scene at speech boundary reveal'):
            with VoiceoverScene.voiceover(scene, text="Écoutons.<bookmark mark='reveal'/>Voici la figure."):
                VoiceoverScene.wait_until_bookmark(scene, 'reveal')
        with pytest.raises(ValueError, match='empty scene at speech boundary end'):
            with VoiceoverScene.voiceover(scene, text="La conclusion reste affichée."):
                scene.mobjects.clear()
        # A leading boundary consumes no speech. Draw the figure immediately after it.
        with VoiceoverScene.voiceover(scene, text="<bookmark mark='start'/>Voici le triangle."):
            VoiceoverScene.wait_until_bookmark(scene, 'start')
            scene.mobjects.append(SimpleNamespace(family_members_with_points=lambda: [1]))


def test_reading_copy_keeps_words_separate_across_pauses():
    text = tts.ssml("Une phrase.<break time='140ms'/>Une autre.")
    row = passage(text, None)
    assert row['prepared'] == 'Une phrase. Une autre.'
    assert row['fragments'][0]['ssml'] == text


@pytest.mark.parametrize('between', ['', '   ', "<break time='0s'/>", "<break time='0.01ms'/>"])
def test_internal_bookmarks_need_speech_or_a_real_pause(between):
    text = tts.ssml(f"Début. <bookmark mark='a'/>{between}<bookmark mark='b'/> Fin.")
    with pytest.raises(ValueError, match='Coincident narration bookmarks: a and b'):
        passage(text, None)


def test_leading_and_final_cues_and_explicit_silence_are_allowed():
    text = tts.ssml("<bookmark mark='first'/>Une phrase. <bookmark mark='a'/>"
                    "<break time='120ms'/> <bookmark mark='b'/>Suite. <bookmark mark='last'/>")
    row = passage(text, None)
    assert row['prepared'] == 'Une phrase. Suite.'
    assert [p['text'] for p in row['fragments']] == ['', 'Une phrase.', '', 'Suite.', '']


def test_reflection_begins_when_the_prompt_ends_and_precedes_the_solution():
    prompt = dict(kind='closing_practice', spoken='Calculez.', speech_end=13, reflection_end=21)
    answer = dict(kind='practice_solution', spoken='Voici le calcul.', start=21,
                  visible_from=21.4, speech_end=26.4)
    recap = dict(kind='recap', spoken='En résumé, vérifiez le signe.')
    logo = dict(kind='closing', spoken='')
    validate_practice([prompt, answer, recap, logo])
    with pytest.raises(ValueError, match='separate solution'):
        validate_practice([prompt, recap, logo])
    with pytest.raises(ValueError, match='distinct narration'):
        validate_practice([prompt, dict(answer, spoken='Calculez.'), recap, logo])
    with pytest.raises(ValueError, match='silent closing'):
        validate_practice([prompt, answer, recap, dict(logo, spoken='Fin.')])
    with pytest.raises(ValueError, match='reflection'):
        validate_practice([dict(prompt, speech_end=14), answer, recap, logo])
    with pytest.raises(ValueError, match='reflection'):
        validate_practice([prompt, dict(answer, start=20), recap, logo])
    with pytest.raises(ValueError, match='five seconds'):
        validate_practice([prompt, dict(answer, speech_end=26), recap, logo])


@pytest.mark.parametrize('waits', [[], ['b', 'a'], ['a', 'a'], ['a', 'b', 'b']])
def test_cues_must_be_used_exactly_once_in_order(waits):
    row = passage(tts.ssml("Début. <bookmark mark='a'/>Suite. <bookmark mark='b'/>Fin."), None)
    row.update(number=1, waits=waits)
    with pytest.raises(ValueError, match='expected'):
        validate_waits(row)


def test_archived_exclusions_are_exact_digests_of_catalogued_lessons():
    import re

    identities = {entry['lesson_id'] for entry in load_catalog()[1]}
    assert set(REJECTED_AUDIO.values()) <= identities
    assert all(re.fullmatch(r'[0-9a-f]{64}', digest) for digest in REJECTED_AUDIO)
    # Listen again before lifting an exclusion. A different take is unaffected.
    for prefix, identity in [('5e95238c0cb7', 'variables_et_polynomes'),
                             ('6b5cb6bdfa15', 'operations_sur_les_vecteurs'),
                             ('a4dc5c5320a6', 'elimination_variables'),
                             ('b89c6c7dc03b', 'regle_cramer'),
                             ('8b6ba0cee833', 'arrondi_optimum_entier'),
                             ('602f720507ba', 'domaine_condensation_logarithmes'),
                             ('0fe964eea92e', 'vecteur_normal_directeur'),
                             ('44dbcb1fda17', 'determinant_et_matrice_inverse'),
                             ('5853f0fd174b', 'extrema_demi_periode'),
                             ('3aff9ee0e624', 'regle_cramer'),
                             ('6309df2ba118', 'refroidissement_ecart_equilibre')]:
        assert [name for digest, name in REJECTED_AUDIO.items()
                if digest.startswith(prefix)] == [identity]
