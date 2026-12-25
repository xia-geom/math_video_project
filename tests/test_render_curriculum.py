from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import tools.tts as tts
from tools.course_delivery import validate_subtitles

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "render_curriculum.py"
MANIFEST = ROOT / "curriculum" / "programme_principal_fr.yaml"
SPEC = importlib.util.spec_from_file_location("render_curriculum", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
render_curriculum = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = render_curriculum
SPEC.loader.exec_module(render_curriculum)


def test_manifest_has_complete_tracks() -> None:
    _, entries = render_curriculum.read_manifest(MANIFEST)

    programme = [entry for entry in entries if entry.track == "programme"]
    errors = [entry for entry in entries if entry.track == "errors"]

    assert [entry.order for entry in programme] == list(range(1, 38))
    assert [entry.order for entry in errors] == list(range(38, 74))
    assert [entry.module for entry in programme[-3:]] == [
        "08 - Géométrie",
        "08 - Géométrie",
        "09 - Notations",
    ]


def test_curriculum_delivery_names_are_unique() -> None:
    _, entries = render_curriculum.read_manifest(MANIFEST)

    keys = [(entry.track, entry.delivery_name) for entry in entries]
    assert len(keys) == len(set(keys))


def test_preview_and_production_media_paths_are_distinct() -> None:
    _, entries = render_curriculum.read_manifest(MANIFEST)
    entry = entries[0]

    assert entry.rendered_video("qh") == entry.source_video
    assert entry.rendered_video("ql") == (
        ROOT
        / "dist"
        / "_previews"
        / "ql"
        / entry.artifact_slug
        / f"{entry.artifact_slug}__ql.mp4"
    )
    assert entry.rendered_subtitle("ql") == entry.rendered_video("ql").with_suffix(
        ".srt"
    )


def test_historical_nine_lesson_group_keeps_its_identities() -> None:
    _, entries = render_curriculum.read_manifest(MANIFEST)
    selected = render_curriculum.select_entries(
        entries,
        track="programme",
        orders={e.order for e in entries if e.legacy_id in {f"P{i:02d}" for i in range(15, 24)}},
    )

    assert len(selected) == 9
    assert selected[0].scene_class == "PrincipeFondamentalDenombrementFR"
    assert selected[-1].scene_class == "DeterminantEtMatriceInverseFR"


def test_new_scene_narration_is_well_formed_ssml() -> None:
    _, entries = render_curriculum.read_manifest(MANIFEST)
    new_entries = render_curriculum.select_entries(
        entries,
        track="programme",
        orders={e.order for e in entries if e.legacy_id in {f"P{i:02d}" for i in range(15, 24)}},
    )

    checked_scenes = 0
    for entry in new_entries:
        source = ROOT / entry.scene_file
        spec = importlib.util.spec_from_file_location(f"scene_{entry.order}", source)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)

        container = getattr(module, "SCRIPT_SEGMENTS", getattr(module, "SCRIPT", None))
        if container is None:
            continue
        checked_scenes += 1
        segments = container.values() if isinstance(container, dict) else container
        for segment in segments:
            if isinstance(segment, dict):
                caption = segment.get("caption", "")
                assert "<" not in caption and ">" not in caption
                spoken = segment.get("ssml", "")
            else:
                spoken = segment
            document = spoken if spoken.lstrip().startswith("<lang") else tts.ssml(spoken)
            root = ET.fromstring(document)
            bookmarks = [
                node.attrib["mark"]
                for node in root.iter("bookmark")
                if "mark" in node.attrib
            ]
            assert len(bookmarks) == len(set(bookmarks))
    assert checked_scenes == 7


def test_mp4_drive_mirror_omits_non_video_files(tmp_path: Path) -> None:
    package = tmp_path / "package"
    module = package / "01 - Module"
    module.mkdir(parents=True)
    (module / "lesson.mp4").write_bytes(b"video")
    (module / "lesson.srt").write_text("subtitle", encoding="utf-8")
    (package / "INDEX.md").write_text("index", encoding="utf-8")

    destination = tmp_path / "drive" / "1 - Programme principal"
    destination.mkdir(parents=True)
    (destination / "Icon").write_text("icon", encoding="utf-8")
    (destination / ".DS_Store").write_bytes(b"metadata")

    render_curriculum.mirror_mp4_collection(package, destination)

    files = [
        path.relative_to(destination)
        for path in destination.rglob("*")
        if path.is_file()
    ]
    assert files == [Path("01 - Module/lesson.mp4")]


def test_render_output_routing_skips_unclassified_scenes() -> None:
    helper = ROOT / "scripts" / "render_outputs.sh"
    command = 'source "$1"; resolve_google_drive_video_theme_dir "$2"'

    known = subprocess.run(
        [
            "bash",
            "-c",
            command,
            "bash",
            str(helper),
            next(e.scene_file for e in render_curriculum.read_manifest(MANIFEST)[1] if e.legacy_id == "P18"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert known.stdout.strip().endswith("1 - Programme principal/05 - Vecteurs")

    unknown = subprocess.run(
        ["bash", "-c", command, "bash", str(helper), "experiments/example_scene.py"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert unknown.returncode != 0
    assert unknown.stdout == ""


def test_archive_mp4_tree_registers_each_video(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(render_curriculum, "PROJECT_ROOT", tmp_path)
    package = tmp_path / "dist" / "package"
    (package / "module").mkdir(parents=True)
    first = package / "first.mp4"
    second = package / "module" / "second.mp4"
    first.write_bytes(b"first")
    second.write_bytes(b"second")
    calls: list[list[str]] = []

    def fake_run(command, **_kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(render_curriculum.subprocess, "run", fake_run)
    render_curriculum.archive_mp4_tree(package)

    assert [Path(command[3]) for command in calls] == [first, second]
    assert all(command[2] == "register" for command in calls)


CAPTION = "1\n00:00:00,000 --> 00:00:02,000\nQuand x < 0,\ny est positif.\n"


@pytest.mark.parametrize("invalid", [
    "", "malformed", CAPTION.replace("00:00:02", "00:00:00"),
    CAPTION.replace("00:00:02", "00:00:50"), CAPTION.replace("x", "<lang>"),
    CAPTION + "\n2\n00:00:01,100 --> 00:00:03,000\nChevauchement",
    CAPTION + "2\n00:00:03,100 --> 00:00:04,000\nBloc collé",
    CAPTION + "\n2\n00:00:03,100 --> 00:00:04,000\n",
])
def test_rejects_incomplete_or_invalid_srt(tmp_path, invalid):
    path = tmp_path / "lesson.srt"
    path.write_text(invalid, encoding="utf-8")
    with pytest.raises(ValueError):
        validate_subtitles(path, 10.0)


def test_subtitle_must_fit_both_speech_and_picture_tracks(tmp_path):
    path = tmp_path / "lesson.srt"
    path.write_text(CAPTION, encoding="utf-8")
    streams = [{"codec_type": "video", "duration": "10"},
               {"codec_type": "audio", "duration": "1"}]
    with pytest.raises(ValueError, match="out-of-bounds"):
        validate_subtitles(path, 10.0, streams)
    # A silent closing card after the final sentence remains legitimate.
    streams[1]["duration"] = "2.1"
    assert validate_subtitles(path, 10.0, streams) == 1


@pytest.fixture
def master(tmp_path, monkeypatch):
    module = render_curriculum
    entry = module.read_manifest(MANIFEST)[1][30]
    monkeypatch.setattr(module, "PROJECT_ROOT", tmp_path)
    monkeypatch.delenv("MANIM_DISABLE_VOICEOVER", raising=False)
    monkeypatch.delenv("PACE_FACTOR", raising=False)
    monkeypatch.delenv("MANIM_VOICE", raising=False)
    source = tmp_path / entry.scene_file
    source.parent.mkdir(parents=True)
    source.write_text("import shared\n")
    (tmp_path / "shared.py").write_text("version = 1\n")
    for name in ("tools/course_captions.py", "scripts/render.sh"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("test renderer")
    entry.source_video.parent.mkdir(parents=True)
    entry.source_video.write_bytes(b"older")
    entry.source_subtitle.write_text(CAPTION, encoding="utf-8")
    monkeypatch.setattr(module, "probe_video", lambda path: {
        "streams": [{"codec_type": "video", "width": 1920, "height": 1080, "r_frame_rate": "60/1"},
                    {"codec_type": "audio"}],
        "format": {"duration": "10.0"},
    })
    return entry


def test_resume_uses_fresh_masters_bound_to_lesson_voice_and_captions(master, monkeypatch):
    module = render_curriculum
    calls = []

    def render(command, *, cwd, env):
        assert env["RENDER_SKIP_DRIVE_COPY"] == "1"
        assert env["RENDER_PYTHON"] == sys.executable
        assert env["RENDER_COURSE_CAPTIONS"] == "1"
        calls.append(command)
        staged = master.source_video.with_suffix(".new")
        staged.write_bytes(b"current")
        staged.replace(master.source_video)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(module.subprocess, "run", render)
    assert "receipt" in module.validate_delivery(master, "qh")[0]
    for _ in range(2):
        module.render_entries([master], quality="qh", resume=True, disable_voiceover=False)
    assert len(calls) == 1
    assert not module.validate_delivery(master, "qh")
    for name, value in [("MANIM_VOICE", "mai-voice-2"), ("PACE_FACTOR", "2")]:
        monkeypatch.setenv(name, value)
        assert "stale" in module.validate_delivery(master, "qh")[0]
        monkeypatch.delenv(name)
    for path in (master.source_video, master.source_subtitle, module.PROJECT_ROOT / "shared.py",
                 module.PROJECT_ROOT / "tools/course_captions.py", module.PROJECT_ROOT / "scripts/render.sh"):
        previous = path.read_bytes()
        path.write_bytes(previous + b"\n")
        assert "stale" in module.validate_delivery(master, "qh")[0]
        path.write_bytes(previous)
    assert not module.validate_delivery(master, "qh")


@pytest.mark.parametrize("change_source", [False, True])
def test_no_receipt_for_an_old_master_or_changed_inputs(master, monkeypatch, change_source):
    module = render_curriculum

    def render(command, *, cwd, env):
        if change_source:
            (cwd / "shared.py").write_text("version = 2\n")
            staged = master.source_video.with_suffix(".new")
            staged.write_bytes(b"current")
            staged.replace(master.source_video)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(module.subprocess, "run", render)
    with pytest.raises(RuntimeError, match="inputs changed" if change_source else "no fresh MP4"):
        module.render_entries([master], quality="qh", resume=False, disable_voiceover=False)
    assert not master.source_video.with_suffix(".render.json").exists()


@pytest.mark.parametrize("args", [
    ["--render", "--disable-voiceover"],
    ["--quality", "ql", "--package"],
    ["--review-root", "example", "--render", "--validate"],
    ["--review-root", "example", "--drive", "--package"],
])
def test_rejects_mixed_preview_or_review_release_flags(args):
    with pytest.raises(ValueError, match="preview|Preview|review-root"):
        render_curriculum.main(args)


def test_package_exact_review_media_and_reject_ambiguous_or_changed_inputs(master, tmp_path, monkeypatch):
    from scripts import course_review

    module = render_curriculum
    root = tmp_path / "audit"
    source = root / "videos" / master.delivery_name
    source.mkdir(parents=True)
    status = {"lesson_id": master.lesson_id, "scene": master.scene_class,
              "global_number": master.order, "mode": "azure_review", "quality": "qh", "render": "passed"}
    (source / "STATUS.json").write_text(json.dumps(status))
    video = source / "review.mp4"
    caption = video.with_suffix(".srt")
    video.write_bytes(b"reviewed")
    caption.write_text(CAPTION)
    artifact = {"provenance": "current", "stream_check": "passed",
                "subtitle_sha256": module.sha256(caption), "video_sha256": module.sha256(video),
                "path": video.relative_to(tmp_path), "narration_evidence": {"status": "verified"}}
    monkeypatch.setattr(course_review, "inspect_artifact", lambda *args: artifact)
    manifest = {"entries": [{"lesson_id": master.lesson_id, "track": master.track}],
                "title": "Programme", "expected_counts": {master.track: 1}}
    (tmp_path / "curriculum").mkdir()
    (tmp_path / "curriculum/couverture_programme.md").write_text("Programme")
    package = tmp_path / "package"
    module.package_entries(manifest, [master], package_root=package, review_roots=[root])
    output = package / master.module / f"{master.delivery_name}.mp4"
    assert output.read_bytes() == b"reviewed"
    assert output.with_suffix(".srt").read_text() == CAPTION
    assert master.source_video.read_bytes() == b"older"
    with pytest.raises(ValueError, match="exactly one"):
        module.checked_review(master, [root, root])
    caption.write_text("changed after inspection")
    with pytest.raises(ValueError, match="Staged media differs"):
        module.package_entries(manifest, [master], package_root=package, review_roots=[root])
    assert output.with_suffix(".srt").read_text() == CAPTION
    artifact["provenance"] = "stale"
    with pytest.raises(ValueError, match="outdated"):
        module.checked_review(master, [root])


def test_error_index_uses_actual_catalogue_count(tmp_path):
    manifest, entries = render_curriculum.read_manifest(MANIFEST)
    errors = [entry for entry in entries if entry.track == "errors"]
    render_curriculum.write_collection_index(tmp_path, manifest["errors_title"], errors)
    assert f"{len(errors)} capsules" in (tmp_path / "INDEX.md").read_text(encoding="utf-8")
