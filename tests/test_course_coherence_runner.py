"""Check the silent review clock and the documented render limit."""
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from scripts import render_course_coherence as runner


@pytest.mark.parametrize('name', ['narrated', 'narration', 'voiceover'])
def test_preview_preserves_legacy_tracker_and_records_actual_scene_time(name):
    tracker = object()
    clock = SimpleNamespace(time=2)
    scene = SimpleNamespace(_setup_voiceover=True, renderer=clock)

    @contextmanager
    def context(text, ssml=None):
        yield tracker
        clock.time += 2

    setattr(scene, name, context)
    with runner.observe_preview(scene) as seen:
        with getattr(scene, name)({'ssml': '<lang>Une matrice.</lang>'}) as item:
            assert item is tracker
            clock.time += 3
        with getattr(scene, name)(text='A', ssml='<lang>La matrice A.</lang>'):
            pass
    assert getattr(scene, name) is context
    assert [(s['text'], s['start'], s['end']) for s in seen] == [
        ('Une matrice.', 2, 7), ('La matrice A.', 7, 9)]


def test_preview_accepts_the_inverse_function_body_and_separates_speech_boundaries():
    scene = SimpleNamespace(_setup_voiceover=True, renderer=SimpleNamespace(time=2))

    @contextmanager
    def narrated(item):
        yield item['body']

    scene.narrated = narrated
    body = "Retirons un.<break time='120ms'/>Puis<bookmark mark='divide'/>divisons par deux."
    with runner.observe_preview(scene) as seen:
        with scene.narrated({'body': body}) as prompt:
            assert prompt == body
            scene.renderer.time += 2
    assert seen == [dict(kind='explanation', start=2, end=4,
                         text='Retirons un. Puis divisons par deux.')]


def test_preview_merges_formula_steps_and_repeated_card_text_without_counting_the_card_twice():
    clock = SimpleNamespace(time=1.4)
    scene = SimpleNamespace(renderer=clock,
                            teaching_timeline=[dict(start=12, end=15, text='À vous.')])

    @contextmanager
    def context(text):
        yield

    scene._card_narration = context
    with runner.observe_preview(scene) as seen:
        with scene._card_narration('À vous.'):
            pass
        clock.time = 10
        with scene._card_narration('Appliquons la formule.'):
            clock.time = 11
    cards = [dict(kind='closing_practice', start=1, visible_from=1.4, speech_end=1.4,
                  reflection_end=9.4, end=9.8, spoken='À vous.'),
             dict(kind='closing', spoken='')]
    index = runner.preview_passages(scene, cards, seen)
    assert [(p['start'], p['end'], p['kind']) for p in index] == [
        (1.4, 9.4, 'closing_practice'), (10, 11, 'explanation'), (12, 15, 'explanation')]
    assert len(seen) == 2


def test_preview_does_not_mask_a_failed_scene_or_leave_a_hook_on_it():
    scene = SimpleNamespace(renderer=SimpleNamespace(time=3))

    @contextmanager
    def original(text):
        yield

    scene._card_narration = original
    with pytest.raises(RuntimeError, match='bad lesson'):
        with runner.observe_preview(scene) as seen:
            with scene._card_narration('Exemple.'):
                raise RuntimeError('bad lesson')
    assert seen == []
    assert scene._card_narration is original


@pytest.mark.parametrize('start,end', [(1, 0), (2, float('inf')), (float('nan'), 3)])
def test_preview_rejects_invalid_explanation_windows(start, end):
    scene = SimpleNamespace(teaching_timeline=[dict(start=start, end=end, text='Calcul.')])
    with runner.observe_preview(scene) as seen, pytest.raises(ValueError):
        runner.preview_passages(scene, [], seen)


@pytest.mark.parametrize(('arguments', 'workers'), [([], 2), (['--jobs', '1'], 1),
                                                  (['--jobs', '2'], 2)])
def test_render_pool_uses_allowed_concurrency(tmp_path, monkeypatch, arguments, workers):
    output = tmp_path / 'review_artifacts' / 'attempt'
    entries = [{'order': number, 'lesson_id': f'lesson_{number}'} for number in range(1, 4)]
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    monkeypatch.setattr(runner, 'load_catalog', lambda: ({}, entries))
    monkeypatch.setattr(runner.sys, 'argv', ['render_course_coherence.py', '--output',
                                          str(output), *arguments])
    executor = MagicMock()
    executor.return_value.__enter__.return_value.map.side_effect = (
        lambda function, selected: map(function, selected)
    )
    monkeypatch.setattr(runner, 'ThreadPoolExecutor', executor)
    launch = Mock(return_value=Mock(returncode=0))
    monkeypatch.setattr(runner.subprocess, 'run', launch)

    assert runner.main() == 0

    executor.assert_called_once_with(max_workers=workers)
    assert launch.call_count == len(entries)
    assert [call.args[0][-1] for call in launch.call_args_list] == [
        entry['lesson_id'] for entry in entries
    ]
    assert all(call.kwargs['cwd'] == tmp_path for call in launch.call_args_list)
    assert sorted(path.name for path in output.iterdir()) == ['01', '02', '03']


@pytest.mark.parametrize('jobs', ['0', '3', '4'])
def test_invalid_concurrency_is_rejected_before_rendering(tmp_path, monkeypatch, capsys, jobs):
    output = tmp_path / 'review_artifacts' / 'attempt'
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    monkeypatch.setattr(runner.sys, 'argv', ['render_course_coherence.py', '--output',
                                          str(output), '--jobs', jobs])
    catalogue = Mock()
    executor = Mock()
    launch = Mock()
    monkeypatch.setattr(runner, 'load_catalog', catalogue)
    monkeypatch.setattr(runner, 'ThreadPoolExecutor', executor)
    monkeypatch.setattr(runner.subprocess, 'run', launch)

    with pytest.raises(SystemExit) as error:
        runner.main()

    assert error.value.code == 2
    assert 'invalid choice' in capsys.readouterr().err
    catalogue.assert_not_called()
    executor.assert_not_called()
    launch.assert_not_called()
    assert not output.exists()
