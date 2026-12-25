"""Checks for the optional HD review kit. No network or course media."""
from __future__ import annotations

import json
import sys

import pytest

from scripts import build_study_kit as kit
from scripts import hd_review as hd


def test_hd_requires_a_reference_before_writing(tmp_path, monkeypatch):
    dest = tmp_path / 'missing_reference'
    monkeypatch.setattr(sys, 'argv', ['build', '--output', str(dest), '--hd-root', str(tmp_path)])
    with pytest.raises(SystemExit):
        kit.main()
    assert not dest.exists()


@pytest.mark.parametrize('change', [
    {'global_number': 2}, {'lesson_id': 'other'}, {'scene': 'Other'},
    {'mode': 'azure_review'}, {'quality': 'ql'}, {'render': 'failed'},
    {'has_audio': True}, {'release_ready': True}, {'input_signature': 'stale'},
    {'input_sha256': {'a.py': 'stale'}}, {'source_sha256': 'wrong'},
    {'runtime_versions': {'manim': 'other'}}, {'video_sha256': 'wrong'},
])
def test_hd_rejects_wrong_or_stale_receipt_even_with_a_fallback(tmp_path, change):
    entry = dict(order=1, lesson_id='sample', delivery_slug='test', scene_class='Demo', scene_file='a.py')
    common = dict(input_sha256={'a.py': 'hash'}, runtime_versions={'manim': 'sample'})
    for root in ('current', 'fallback'):
        folder = tmp_path / root / 'videos/01_test'
        folder.mkdir(parents=True)
        video = folder / '01_test_silent_preview.mp4'
        video.write_bytes(b'video')
        status = dict(global_number=1, lesson_id='sample', scene='Demo', mode='silent_preview',
                      quality='qh', has_audio=False, release_ready=False, render='passed',
                      **common, input_signature=hd.signature(common['input_sha256']),
                      source_sha256='hash', video_sha256=hd.sha256(video))
        if root == 'current':
            status.update(change)
        (folder / 'STATUS.json').write_text(json.dumps(status))
    assert hd.hd_movie([tmp_path / 'fallback'], entry, common) == (video, status)
    with pytest.raises(ValueError, match='non conforme'):
        hd.hd_movie([tmp_path / 'current', tmp_path / 'fallback'], entry, common)
    with pytest.raises(ValueError, match='manquant'):
        hd.hd_movie([tmp_path / 'missing'], entry, common)


def test_match_uses_actual_hold_and_ignores_the_white_background():
    np = pytest.importorskip('numpy')
    ref = np.array([0, 180, 0, 100], dtype=np.uint8)
    samples = np.zeros((130, 4), dtype=np.uint8)
    samples[45:86] = ref
    assert hd.locate_card(ref, samples, 5, 4) == 4.65
    with pytest.raises(ValueError, match='absente'):
        hd.locate_card(ref[::-1], samples, 5, 4)
    with pytest.raises(ValueError, match='contenu'):
        hd.locate_card(ref * 0, samples, 5, 4)
    samples[65] = 0
    with pytest.raises(ValueError, match='écourtée'):
        hd.locate_card(ref, samples, 5, 4)


def test_a_missing_reflection_interval_cannot_be_counted_as_a_complete_card(monkeypatch):
    np = pytest.importorskip('numpy')
    card = dict(visible_from=1, speech_end=5, reflection_end=13)
    ref = np.array([100, 255, 20], dtype=np.uint8)
    samples = np.zeros((160, 3), dtype=np.uint8)
    samples[10:50] = ref
    monkeypatch.setattr(hd, '_reference_frames', lambda *_: [ref])
    monkeypatch.setattr(hd, '_screen_hd', lambda *_: (960, 0, samples))
    with pytest.raises(ValueError, match='écourtée'):
        hd.hd_cues('low', 16.1, 'hd', 16, [card])
    samples[50:130] = ref
    assert hd.hd_cues('low', 16.1, 'hd', 16, [card]) == (960, 0, [1.15])


def test_builder_uses_the_hd_movie_and_its_own_timeline(tmp_path, monkeypatch):
    src = tmp_path / 'low/01'
    src.mkdir(parents=True)
    (src / 'STATUS.json').write_text('{}')
    cards = [dict(kind='opening', visible_from=.4),
             dict(kind='chapter', visible_from=5.6, active=0, titles=['Début']),
             dict(kind='closing', visible_from=26)]
    (src / 'cards.json').write_text(json.dumps(cards))
    video = tmp_path / 'hd.mp4'
    video.write_bytes(b'high')
    monkeypatch.setattr(kit, 'validate_preview', lambda *_: ('low', dict(duration=30, chapter_count=1)))
    monkeypatch.setattr(kit, 'hd_movie', lambda *_: (video, dict(duration=29, video_sha256=hd.sha256(video))))
    monkeypatch.setattr(kit, 'hd_cues', lambda *_: (1740, 12, [.45, 5.55, 25.05]))
    result = kit.preview_data([tmp_path / 'low'], {'order': 1}, tmp_path, [tmp_path])
    assert (tmp_path / result['src']).read_bytes() == b'high'
    assert [t for t, label in result['cues']] == [.45, 5.55, 25.05]
    assert result['frames'] == 1740 and result['longest_light_run'] == 12
    monkeypatch.setattr(kit, 'hd_cues', lambda *_: (1740, 12, [.45, 5.55, 30.1]))
    with pytest.raises(ValueError, match='hors séquence'):
        kit.preview_data([tmp_path / 'low'], {'order': 1}, tmp_path, [tmp_path])
