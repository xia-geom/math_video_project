"""Regression checks at the offline speech boundary. No credentials or synthesis."""
from __future__ import annotations

import os
from types import SimpleNamespace

import pytest
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.azure import AzureService

from scripts.review_course_speech import offline_session, passage, validate_waits
from tools import tts
from tools.course_catalog import load_catalog
from tools.teaching_voiceover import REJECTED_AUDIO


def test_offline_session_keeps_prepared_letters_separate_from_captions(monkeypatch):
    monkeypatch.setenv('AZURE_SUBSCRIPTION_KEY', 'test-only')
    monkeypatch.setenv('TEACHING_TIMING_PATH', 'unused')
    scene = SimpleNamespace(teaching_page_title='Un point')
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
                             ('b89c6c7dc03b', 'regle_cramer')]:
        assert [name for digest, name in REJECTED_AUDIO.items()
                if digest.startswith(prefix)] == [identity]
