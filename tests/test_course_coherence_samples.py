"""Keep reviewer evidence immutable when encoded sampling is repeated."""
import json

import pytest

from scripts import inspect_course_coherence as inspection


def test_change_sampling_keeps_interior_frames_and_accepts_archived_states():
    states = [{'time': .5}, {'time': 1.8, 'label_change_start': 1, 'label_changes': 2}]
    assert inspection.transition_samples(states) == {
        1.2: 'label change 25%', 1.4: 'label change 50%', 1.6: 'label change 75%',
    }
    with pytest.raises(ValueError, match='interval'):
        inspection.transition_samples([{'time': 1, 'label_change_start': 1}])


def test_overlap_review_keeps_the_worst_frame_even_for_reordered_labels():
    title = {'text': 'Titre', 'box': [-5, 4, 1.9, 2.4]}
    expression = {'text': 'x > 2', 'box': [-2, 2, 1.5, 2.1]}
    later = dict(expression, box=[-2, 2, 1.8, 2.3])
    states = [
        {'time': 1, 'labels': [title, expression]},
        {'time': 2, 'labels': [later, title]},
        {'time': 3, 'labels': [title, expression]},
    ]
    candidate, = inspection.label_overlaps(states)
    assert candidate['labels'] == ['Titre', 'x > 2']
    assert candidate['fraction'] == pytest.approx(.8)
    assert candidate['time'] == 1.91


def test_touching_edges_and_zero_area_labels_are_not_reported():
    labels = [
        {'text': 'A', 'box': [-1, 1, 0, 1]},
        {'text': 'B', 'box': [-1, 1, 1, 2]},
        {'text': 'C', 'box': [.9999, 2, 0, 1]},
        {'text': 'D', 'box': [0, 0, 0, 1]},
    ]
    assert inspection.label_overlaps([{'time': 0, 'labels': labels}]) == []


def test_extraction_cannot_overwrite_a_reviewed_sample_set(tmp_path, monkeypatch):
    movie = tmp_path / 'lesson.mp4'
    movie.write_bytes(b'fixture bytes; no decoding should be attempted')
    folder = tmp_path / '15'
    folder.mkdir()
    status = {'render': 'passed', 'video_path': str(movie),
              'video_sha256': inspection.sha256(movie), 'input_sha256': {}, 'duration': 10}
    (folder / 'STATUS.json').write_text(json.dumps(status))
    (folder / 'cards.json').write_text('[]')
    (folder / 'checkpoints.json').write_text('[]')
    reviewed = folder / 'sample_sets' / 'review_v1'
    reviewed.mkdir(parents=True)
    evidence = reviewed / 'sample-review.json'
    evidence.write_text('{"visual_inspection":"reviewed","finding":"keep this evidence"}')
    before = evidence.read_bytes()
    monkeypatch.setattr(inspection, 'input_hashes', lambda entry: {})

    with pytest.raises(ValueError, match='Preserve existing samples'):
        inspection.inspect(folder, {'lesson_id': 'stable-lesson', 'order': 15}, 'review_v1')

    assert evidence.read_bytes() == before
    assert sorted(p.name for p in reviewed.iterdir()) == ['sample-review.json']
