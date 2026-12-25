"""The course subtitle path never calls speech synthesis in these tests."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from tools.course_captions import (
    add_course_subcaptions,
    caption_groups,
    course_captions,
    wrap_caption,
)


@pytest.mark.parametrize("text", [
    "Une formule peut refuser une entrée.",
    "Les coordonnées du point B sont deux, deux. Le vecteur AB a deux composantes.",
    "On divise par trois factorielle. Cette division est injustifiée. Elle fusionne six podiums réellement différents.",
    "Masse du colis : un kilogramme. Pourquoi ce cercle vide ? Et pourquoi ce point plein ?",
    "Trois fois " * 20 + "le même nombre.",
])
def test_balanced_plain_cues_preserve_every_word(text):
    cues = wrap_caption(text)
    assert " ".join(cues).replace("\n", " ") == text
    assert all(len(cue) <= 70 and len(cue.splitlines()) <= 2 for cue in cues)
    assert all(len(cue.split()) >= 2 for cue in cues)
    for cue in cues:
        for line in cue.splitlines():
            assert len(line) <= 38
            assert not line.startswith((":", "?", "!", ","))
    if "point B" in text:
        assert any("point B" in cue for cue in cues)


@pytest.mark.parametrize("bad", ["", "   ", "<voice>mot</voice>", "A --> B", "x" * 39])
def test_impossible_or_nonplain_subtitles_are_rejected(bad):
    with pytest.raises(ValueError):
        wrap_caption(bad)


def test_exact_anchor_groups_preserve_caption_case_and_pause():
    pytest.importorskip("manim_voiceover")
    text = ("<bookmark mark='start'/>Les coordonnées du point a."
            "<bookmark mark='pause'/><break time='300ms'/><bookmark mark='next'/>"
            "Puis le point b.<bookmark mark='end'/>")
    caption = "Les coordonnées du point A. Puis le point B."
    groups = caption_groups(text, caption)
    assert groups == [("start", []), ("pause", ["Les coordonnées du point A."]),
                      ("next", []), ("end", ["Puis le point B."]), (None, [])]
    calls = collect(text, caption, {"start": 0, "pause": 4, "next": 4.3, "end": 6.25}, 6.3)
    assert [(t, o) for t, o, _ in calls] == [(groups[1][1][0], 0), (groups[3][1][0], 4.3)]
    assert calls[0][2] < 4
    assert 6.1 < calls[1][2] < 6.25


def collect(text, caption, anchors, duration):
    calls = []
    data = {"input_text": text, "timing_basis": "measured_pcm_fragments",
            "bookmark_anchors": {name: {"seconds": t} for name, t in anchors.items()}}
    scene = SimpleNamespace(current_tracker=SimpleNamespace(data=data),
                            add_subcaption=lambda content, duration, offset:
                            calls.append((content, offset, offset + duration)))
    add_course_subcaptions(scene, caption, duration)
    return calls


def test_calculation_is_not_replaced_by_a_summary_or_the_wrong_sign():
    pytest.importorskip("manim_voiceover")
    text = "Ligne un. <bookmark mark='row'/>Deux fois quatre plus une fois deux donne dix."
    with pytest.raises(ValueError, match="differ"):
        caption_groups(text, "Ligne un. On obtient dix.")
    with pytest.raises(ValueError, match="differ"):
        caption_groups("x = −2", "x = 2")
    with pytest.raises(ValueError, match="differ"):
        caption_groups("y = 0,5", "x = 0,5")
    with pytest.raises(ValueError, match="differ"):
        caption_groups("y = 0,5", "y = 0 5")


def test_short_duration_is_not_rounded_down_to_an_empty_cue():
    data = SimpleNamespace(data={})
    subs = []
    scene = SimpleNamespace(current_tracker=data, add_subcaption=lambda _, duration, offset: subs.append(duration))
    add_course_subcaptions(scene, "Très court.", .05)
    assert subs == [pytest.approx(.045)]
    with pytest.raises(ValueError):
        add_course_subcaptions(scene, "Très court.", .0001)


@pytest.mark.parametrize("anchors", [{}, {"a": 0}, {"a": 9}, {"a": -1}, {"a": float("nan")}, {"b": 1}])
def test_missing_or_out_of_order_anchors_cannot_create_cues(anchors):
    pytest.importorskip("manim_voiceover")
    with pytest.raises(ValueError, match="bookmark"):
        collect("Début.<bookmark mark='a'/>Fin.", "Début. Fin.", anchors, 5)


def test_upstream_calls_the_course_wrapper_with_the_active_tracker(monkeypatch, tmp_path):
    """Exercise the real VoiceoverScene methods with unequal, synthetic clip lengths."""
    scene_cls = pytest.importorskip("manim_voiceover").VoiceoverScene
    import srt
    from manim import config, tempconfig

    from tools.course_delivery import validate_subtitles

    text = ("Début. <bookmark mark='partie'/>Nous changeons de règle sans changer le point. "
            "La formule admet une seule valeur pour cette entrée.")
    raw = text.replace("<bookmark mark='partie'/>", "")
    data = {"final_audio": "no-audio.mp3", "input_text": text,
            "timing_basis": "measured_pcm_fragments", "bookmark_anchors": {"partie": {"seconds": 3.25}}}
    service = SimpleNamespace(cache_dir=tmp_path, _wrap_generate_from_text=lambda *a, **kw: data)
    monkeypatch.setattr("manim_voiceover.tracker.get_duration", lambda path: 8)
    old = scene_cls.add_wrapped_subcaption
    with tempconfig({"dry_run": True, "media_dir": str(tmp_path)}), course_captions(scene_cls):
        scene = scene_cls()
        scene.set_speech_service(service)
        scene.add_sound = lambda _: None
        scene.renderer.time = 1.5
        scene.add_voiceover_text(text, subcaption=raw)
        artifact = tmp_path / "captions.srt"
        config.output_file = str(artifact)
        scene.renderer.file_writer.write_subcaption_file()
    assert scene_cls.add_wrapped_subcaption is old
    cues = list(srt.parse(artifact.read_text(encoding="utf-8")))
    assert validate_subtitles(artifact, 9.5) == len(cues) >= 3
    assert cues[0].content == "Début."
    assert cues[0].start.total_seconds() == 1.5
    assert cues[1].start.total_seconds() == 4.75
    assert " ".join(c.content for c in cues).replace("\n", " ") == raw
    assert all(1.5 <= c.start.total_seconds() < c.end.total_seconds() <= 9.5 for c in cues)
    for a, b in zip(cues, cues[1:]):
        assert a.end < b.start
