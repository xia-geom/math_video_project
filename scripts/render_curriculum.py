#!/usr/bin/env python3
"""Render, validate, package, and mirror the French mathematics collections."""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.course_catalog import load_catalog  # noqa: E402
from tools.course_delivery import validate_subtitles  # noqa: E402
from tools.course_review import input_hashes, renderer_runtime_versions, sha256, signature  # noqa: E402
from tools.course_timing import assess_duration, load_duration_policy, seconds  # noqa: E402
from tools.narration_provenance import audio_runtime, requested_context  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = PROJECT_ROOT / "curriculum" / "programme_principal_fr.yaml"
QUALITY_SPECS = {
    "ql": (854, 480, Fraction(15, 1)),
    "qm": (1280, 720, Fraction(30, 1)),
    "qh": (1920, 1080, Fraction(60, 1)),
}
ARCHIVE_SCRIPT = PROJECT_ROOT / "scripts" / "archive_renders.py"


@dataclass(frozen=True)
class Entry:
    order: int
    track: str
    module: str
    title: str
    delivery_slug: str
    scene_file: str
    scene_class: str
    coverage: str
    lesson_id: str
    legacy_id: str | None
    requires_narration: bool

    @property
    def artifact_slug(self) -> str:
        return self.delivery_name

    @property
    def source_video(self) -> Path:
        return PROJECT_ROOT / "dist" / self.artifact_slug / f"{self.artifact_slug}.mp4"

    @property
    def source_subtitle(self) -> Path:
        return PROJECT_ROOT / "dist" / self.artifact_slug / f"{self.artifact_slug}.srt"

    def rendered_video(self, quality: str) -> Path:
        if quality == "qh":
            return self.source_video
        return (
            PROJECT_ROOT
            / "dist"
            / "_previews"
            / quality
            / self.artifact_slug
            / f"{self.artifact_slug}__{quality}.mp4"
        )

    def rendered_subtitle(self, quality: str) -> Path:
        if quality == "qh":
            return self.source_subtitle
        return self.rendered_video(quality).with_suffix(".srt")

    @property
    def delivery_name(self) -> str:
        return f"{self.order:02d}_{self.delivery_slug}"

    @property
    def is_production_lesson(self) -> bool:
        return self.requires_narration

    @property
    def package_relative_dir(self) -> Path:
        return Path(self.module) if self.track == "programme" else Path()


def read_manifest(path: Path) -> tuple[dict[str, Any], list[Entry]]:
    raw, rows = load_catalog(path, root=PROJECT_ROOT)
    fields = set(Entry.__dataclass_fields__)
    return raw, [Entry(**{key: row[key] for key in fields}) for row in rows]


def select_entries(
    entries: list[Entry],
    *,
    track: str,
    orders: set[int] | None,
) -> list[Entry]:
    selected = [
        entry
        for entry in entries
        if track == "all"
        or (track == "programme" and entry.track == "programme")
        or (track == "errors" and entry.track == "errors")
    ]
    if orders is not None:
        unknown = orders - {entry.order for entry in selected}
        if unknown:
            raise ValueError(f"Unknown global course numbers for this track: {sorted(unknown)}")
        selected = [entry for entry in selected if entry.order in orders]
    return selected


def probe_video(path: Path) -> dict[str, Any]:
    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(path),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def validate_media(
    entry: Entry,
    *,
    quality: str | None,
    require_subtitle: bool,
    require_audio: bool = True,
    video_path: Path | None = None,
    subtitle_path: Path | None = None,
) -> list[str]:
    errors: list[str] = []
    video_path = video_path or entry.source_video
    subtitle_path = subtitle_path or entry.source_subtitle
    if not video_path.is_file():
        return [f"missing MP4: {video_path}"]

    try:
        metadata = probe_video(video_path)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        return [f"ffprobe failed for {video_path}: {exc}"]

    video_streams = [
        stream for stream in metadata.get("streams", []) if stream.get("codec_type") == "video"
    ]
    audio_streams = [
        stream for stream in metadata.get("streams", []) if stream.get("codec_type") == "audio"
    ]
    if not video_streams:
        errors.append("no video stream")
    elif len(video_streams) != 1:
        errors.append("expected one video stream")
    if require_audio and not audio_streams:
        errors.append("no audio stream")
    elif require_audio and len(audio_streams) != 1:
        errors.append("expected one narration stream")
    elif not require_audio and audio_streams:
        errors.append("silent preview has an audio stream")
    if require_subtitle and not subtitle_path.is_file():
        errors.append(f"missing SRT: {subtitle_path}")

    try:
        duration = seconds(metadata.get("format", {}).get("duration"))
        if require_audio and audio_streams:
            timing = assess_duration(duration, mode="azure_review", has_audio=True,
                                     policy=load_duration_policy())
            if timing["status"] == "outside_range":
                errors.append("narrated duration is outside the documented course range")
    except (TypeError, ValueError):
        errors.append("duration is invalid")
    else:
        if require_subtitle and subtitle_path.is_file():
            try:
                validate_subtitles(subtitle_path, duration, metadata.get("streams", []))
            except (ValueError, OSError) as exc:
                errors.append(f"invalid SRT {subtitle_path}: {exc}")

    if quality and video_streams:
        expected_width, expected_height, expected_rate = QUALITY_SPECS[quality]
        stream = video_streams[0]
        dimensions = (int(stream.get("width", 0)), int(stream.get("height", 0)))
        if dimensions != (expected_width, expected_height):
            errors.append(
                f"dimensions are {dimensions[0]}x{dimensions[1]}, "
                f"expected {expected_width}x{expected_height}"
            )
        try:
            rate = Fraction(stream.get("r_frame_rate", "0/1"))
        except (ValueError, ZeroDivisionError):
            rate = Fraction(0, 1)
        if rate != expected_rate:
            errors.append(f"frame rate is {rate}, expected {expected_rate}")

    return errors


def render_signature(entry: Entry, quality: str, narrated: bool) -> str:
    """Bind the delivery to actual lesson dependencies, not just the Git revision."""
    sources = input_hashes({"scene_file": entry.scene_file}, root=PROJECT_ROOT)
    if entry.scene_file not in sources:
        raise FileNotFoundError(entry.scene_file)
    return signature({
        "lesson_id": entry.lesson_id,
        "scene_class": entry.scene_class,
        "quality": quality,
        "inputs": sources,
        "renderer": renderer_runtime_versions(),
        "narration": [requested_context(), audio_runtime(),
                      sha256(PROJECT_ROOT / "tools/course_captions.py"),
                      sha256(PROJECT_ROOT / "scripts/render.sh")] if narrated else None,
    })


def render_receipt(video: Path, input_signature: str, narrated: bool) -> dict[str, Any]:
    return {
        "version": 1,
        "input_signature": input_signature,
        "video_sha256": sha256(video),
        "subtitle_sha256": sha256(video.with_suffix(".srt")) if narrated else None,
    }


def checked_delivery(entry: Entry, quality: str, *, silent: bool = False) -> dict[str, Any]:
    """Check an existing output before reuse. Never stamp a legacy file here."""
    narrated = entry.is_production_lesson and not silent
    video = entry.rendered_video(quality)
    errors = validate_media(
        entry, quality=quality, require_audio=narrated, require_subtitle=narrated,
        video_path=video, subtitle_path=entry.rendered_subtitle(quality),
    )
    if errors:
        raise ValueError("; ".join(errors))
    path = video.with_suffix(".render.json")
    try:
        recorded = json.loads(path.read_text(encoding="utf-8"))
        current = render_receipt(video, render_signature(entry, quality, narrated), narrated)
    except (OSError, ValueError) as exc:
        raise ValueError(f"missing or invalid render receipt or inputs: {exc}") from exc
    if recorded != current:
        raise ValueError(f"stale render inputs or modified MP4/SRT: {path}")
    return current


def validate_delivery(entry: Entry, quality: str, *, silent: bool = False) -> list[str]:
    try:
        checked_delivery(entry, quality, silent=silent)
    except ValueError as exc:
        return [str(exc)]
    return []


def checked_review(entry: Entry, roots: list[Path]) -> tuple[Path, str, str]:
    """Locate exactly one full-size course_audit result and verify the original evidence."""
    from scripts.course_review import inspect_artifact

    candidates = [root / "videos" / entry.delivery_name / "STATUS.json" for root in roots]
    matches = [path for path in candidates if path.is_file()]
    if len(matches) != 1:
        raise ValueError(f"{entry.delivery_name}: expected exactly one review, found {len(matches)}")
    path = matches[0]
    status = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "global_number": entry.order, "lesson_id": entry.lesson_id,
        "scene": entry.scene_class, "quality": "qh", "mode": "azure_review", "render": "passed",
    }
    if any(status.get(key) != value for key, value in required.items()):
        raise ValueError(f"{path}: expected a matching narrated qh review")
    source = {"scene_file": entry.scene_file}
    artifact = inspect_artifact(path, status, source, input_hashes(source, root=PROJECT_ROOT))
    if (not artifact or artifact["provenance"] != "current"
            or artifact.get("stream_check") != "passed"
            or not artifact.get("subtitle_sha256")
            or artifact.get("narration_evidence", {}).get("status") != "verified"):
        raise ValueError(f"{path}: invalid or outdated video, caption or narration evidence")
    return PROJECT_ROOT / artifact["path"], artifact["video_sha256"], artifact["subtitle_sha256"]


def render_entries(
    entries: list[Entry],
    *,
    quality: str,
    resume: bool,
    disable_voiceover: bool,
) -> None:
    if disable_voiceover and quality == "qh":
        raise ValueError("Use ql or qm for silent previews to protect the narrated masters.")
    if not disable_voiceover and os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
        raise ValueError("MANIM_DISABLE_VOICEOVER is set. Use --disable-voiceover for previews.")
    failures: list[str] = []
    for position, entry in enumerate(entries, start=1):
        if resume:
            errors = validate_delivery(entry, quality, silent=disable_voiceover)
            if not errors:
                print(f"[{position}/{len(entries)}] Reusing {entry.delivery_name}")
                continue

        print(f"[{position}/{len(entries)}] Rendering {entry.delivery_name}")
        narrated = entry.is_production_lesson and not disable_voiceover
        before = render_signature(entry, quality, narrated)
        video = entry.rendered_video(quality)
        previous = video.stat() if video.exists() else None
        env = os.environ.copy()
        env["RENDER_SKIP_DRIVE_COPY"] = "1"
        env["RENDER_PYTHON"] = sys.executable
        env["RENDER_COURSE_CAPTIONS"] = "1" if narrated else "0"
        if disable_voiceover:
            env["MANIM_DISABLE_VOICEOVER"] = "1"
        command = [
            str(PROJECT_ROOT / "scripts" / "render.sh"),
            entry.scene_file,
            entry.scene_class,
            quality,
        ]
        result = subprocess.run(command, cwd=PROJECT_ROOT, env=env)
        if result.returncode:
            failures.append(f"{entry.delivery_name}: render exited {result.returncode}")
            continue

        errors = validate_media(
            entry,
            quality=quality,
            require_subtitle=narrated,
            require_audio=narrated,
            video_path=video,
            subtitle_path=entry.rendered_subtitle(quality),
        )
        # render.sh installs a fresh MP4 by atomic replacement. A successful
        # subprocess writing a different path cannot bless an older master.
        if previous and video.exists() and os.path.samestat(previous, video.stat()):
            errors.append("no fresh MP4 at the selected delivery path")
        if before != render_signature(entry, quality, narrated):
            errors.append("lesson inputs changed during rendering")
        if errors:
            failures.append(f"{entry.delivery_name}: {'; '.join(errors)}")
            continue
        receipt = render_receipt(video, before, narrated)
        video.with_suffix(".render.json").write_text(
            json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
        )

    if failures:
        joined = "\n  - ".join(failures)
        raise RuntimeError(f"Curriculum render failures:\n  - {joined}")


def write_playlist_csv(root: Path, entries: list[Entry]) -> None:
    with (root / "playlist.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "track",
                "order",
                "module",
                "title",
                "scene_class",
                "video",
                "subtitles",
                "coverage",
            ]
        )
        for entry in entries:
            relative_dir = entry.package_relative_dir
            video = relative_dir / f"{entry.delivery_name}.mp4"
            subtitle = relative_dir / f"{entry.delivery_name}.srt"
            writer.writerow(
                [
                    entry.track,
                    entry.order,
                    entry.module,
                    entry.title,
                    entry.scene_class,
                    video.as_posix(),
                    subtitle.as_posix() if (root / subtitle).is_file() else "",
                    entry.coverage,
                ]
            )


def write_collection_index(root: Path, title: str, entries: list[Entry]) -> None:
    lines = [f"# {title}", ""]
    if entries[0].track == "programme":
        lines.extend(
            [
                f"Les {len(entries)} vidéos suivent la numérotation globale du cours.",
                "",
            ]
        )
        active_module = None
        for entry in entries:
            if entry.module != active_module:
                active_module = entry.module
                lines.extend([f"## {active_module}", ""])
            lines.append(f"{entry.order:02d}. **{entry.title}** — {entry.coverage}")
        lines.append("")
    else:
        lines.extend(
            [
                f"{len(entries)} capsules indépendantes consacrées aux erreurs mathématiques fréquentes.",
                "",
            ]
        )
        for entry in entries:
            lines.append(f"{entry.order:02d}. **{entry.title}** — {entry.coverage}")
        lines.append("")
    (root / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_checksums(root: Path, expected: dict[Path, str]) -> None:
    files = sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and path.name != "SHA256SUMS.txt"
    )
    lines = []
    for path in files:
        digest = sha256(path)
        if path in expected and digest != expected[path]:
            raise ValueError(f"Staged media differs from verified input: {path}")
        lines.append(f"{digest}  {path.relative_to(root).as_posix()}")
    if expected.keys() - set(files):
        raise ValueError("Missing staged media")
    (root / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def archive_mp4_tree(root: Path) -> None:
    """Register every MP4 below root before or after an atomic package replacement."""
    if not root.is_dir():
        return
    try:
        root.resolve().relative_to((PROJECT_ROOT / "dist").resolve())
    except ValueError:
        return
    for video in sorted(root.rglob("*.mp4")):
        subprocess.run(
            [sys.executable, str(ARCHIVE_SCRIPT), "register", str(video)],
            cwd=PROJECT_ROOT,
            check=True,
        )


def package_entries(
    manifest: dict[str, Any],
    entries: list[Entry],
    *,
    package_root: Path,
    review_roots: list[Path] | None = None,
) -> None:
    tracks = {entry.track for entry in entries}
    if len(tracks) != 1:
        raise ValueError("Each local package must contain exactly one track")
    track = next(iter(tracks))
    canonical_ids = {e["lesson_id"] for e in manifest["entries"] if e["track"] == track}
    if {e.lesson_id for e in entries} != canonical_ids:
        raise ValueError("Package selection does not match the canonical track")
    expected_count = manifest["expected_counts"][track]
    if len(entries) != expected_count:
        raise ValueError(
            f"A packaged {track} collection must contain exactly {expected_count} entries"
        )

    failures: list[str] = []
    sources = {}
    for entry in entries:
        try:
            if review_roots:
                sources[entry.lesson_id] = checked_review(entry, review_roots)
            else:
                receipt = checked_delivery(entry, "qh")
                sources[entry.lesson_id] = (
                    entry.source_video, receipt["video_sha256"], receipt["subtitle_sha256"]
                )
        except (OSError, ValueError) as exc:
            failures.append(f"{entry.delivery_name}: {exc}")
    if failures:
        joined = "\n  - ".join(failures)
        raise RuntimeError(f"Cannot package invalid media:\n  - {joined}")

    package_root.parent.mkdir(parents=True, exist_ok=True)
    archive_mp4_tree(package_root)
    with tempfile.TemporaryDirectory(
        prefix=f".{package_root.name}-",
        dir=package_root.parent,
    ) as temporary:
        staging = Path(temporary) / package_root.name
        staging.mkdir()
        expected = {}
        for entry in entries:
            destination = staging / entry.package_relative_dir
            destination.mkdir(parents=True, exist_ok=True)
            video, video_digest, subtitle_digest = sources[entry.lesson_id]
            target = destination / f"{entry.delivery_name}.mp4"
            shutil.copy2(video, target)
            expected[target] = video_digest
            if subtitle_digest:
                shutil.copy2(video.with_suffix(".srt"), target.with_suffix(".srt"))
                expected[target.with_suffix(".srt")] = subtitle_digest

        if track == "programme":
            coverage = PROJECT_ROOT / "curriculum" / "couverture_programme.md"
            shutil.copy2(coverage, staging / coverage.name)
        write_playlist_csv(staging, entries)
        collection_title = (
            manifest["title"] if track == "programme" else manifest["errors_title"]
        )
        write_collection_index(staging, collection_title, entries)
        write_checksums(staging, expected)

        previous = package_root.with_name(f".{package_root.name}.previous")
        if previous.exists():
            shutil.rmtree(previous)
        if package_root.exists():
            package_root.rename(previous)
        staging.rename(package_root)
        if previous.exists():
            shutil.rmtree(previous)

    archive_mp4_tree(package_root)
    print(f"Package: {package_root}")


def mirror_mp4_collection(package_root: Path, drive_root: Path) -> None:
    if not package_root.is_dir():
        raise FileNotFoundError(f"Package does not exist: {package_root}")
    drive_root.parent.mkdir(parents=True, exist_ok=True)
    videos = sorted(package_root.rglob("*.mp4"))
    if not videos:
        raise ValueError(f"Package has no MP4 files: {package_root}")

    with tempfile.TemporaryDirectory(
        prefix=f".{drive_root.name}-",
        dir=drive_root.parent,
    ) as temporary:
        staging = Path(temporary) / drive_root.name
        staging.mkdir()
        for video in videos:
            relative = video.relative_to(package_root)
            destination = staging / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(video, destination)

        previous = drive_root.with_name(f".{drive_root.name}.previous")
        if previous.exists():
            shutil.rmtree(previous)
        if drive_root.exists():
            drive_root.rename(previous)
        staging.rename(drive_root)
        if previous.exists():
            shutil.rmtree(previous)

    # Google Drive/Finder can restore legacy custom-icon metadata while a
    # replaced folder is synchronizing. Keep managed collections MP4-only.
    for path in drive_root.rglob("*"):
        if path.is_file() and path.suffix.lower() != ".mp4":
            path.unlink()
    print(f"Drive MP4 mirror: {drive_root} ({len(videos)} videos)")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument(
        "--track",
        choices=("programme", "errors", "all"),
        default="programme",
    )
    parser.add_argument("--order", type=int, action="append", dest="orders")
    parser.add_argument("--quality", choices=tuple(QUALITY_SPECS), default="qh")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--disable-voiceover", action="store_true")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--package", action="store_true")
    parser.add_argument("--drive", action="store_true")
    parser.add_argument(
        "--review-root", type=Path, action="append",
        help="Local course_audit output containing videos/. Repeat for disjoint qh review batches.",
    )
    parser.add_argument("--package-root", type=Path)
    parser.add_argument("--errors-package-root", type=Path)
    parser.add_argument("--drive-root", type=Path)
    parser.add_argument("--list", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    manifest_path = args.manifest.resolve()
    manifest, all_entries = read_manifest(manifest_path)
    entries = select_entries(
        all_entries,
        track=args.track,
        orders=set(args.orders) if args.orders else None,
    )
    if not entries:
        raise ValueError("No curriculum entries matched the selection")
    if (args.package or args.drive) and (args.quality != "qh" or args.disable_voiceover):
        raise ValueError("Packages require narrated qh masters. Preview options cannot be used.")
    if args.review_root and (
        args.render or args.drive or args.disable_voiceover or args.quality != "qh"
        or not (args.validate or args.package)
    ):
        raise ValueError("--review-root only permits local narrated qh validation and packaging.")

    if args.list:
        for entry in entries:
            print(
                f"{entry.track:10} {entry.order:02d} "
                f"{entry.scene_class:40} {entry.scene_file}"
            )

    if args.render:
        render_entries(
            entries,
            quality=args.quality,
            resume=args.resume,
            disable_voiceover=args.disable_voiceover,
        )

    if args.validate and not args.package:
        failures = []
        for entry in entries:
            if args.review_root:
                checked_review(entry, args.review_root)
                continue
            errors = validate_delivery(entry, args.quality, silent=args.disable_voiceover)
            if errors:
                failures.append(f"{entry.delivery_name}: {'; '.join(errors)}")
        if failures:
            raise RuntimeError("Validation failures:\n  - " + "\n  - ".join(failures))
        print(f"Validated {len(entries)} curriculum entries")

    default_root = PROJECT_ROOT
    if args.review_root:
        default_root = PROJECT_ROOT / "review_artifacts" / "checked_packages"
    package_roots = {
        "programme": (
            args.package_root or (default_root / manifest["package_root"])
        ).resolve(),
        "errors": (
            args.errors_package_root
            or (default_root / manifest["errors_package_root"])
        ).resolve(),
    }
    if args.package or args.drive:
        for track in ("programme", "errors"):
            track_entries = [entry for entry in entries if entry.track == track]
            if track_entries:
                package_entries(
                    manifest,
                    track_entries,
                    package_root=package_roots[track],
                    review_roots=args.review_root,
                )
    if args.drive:
        drive_base = (
            args.drive_root or Path(manifest["drive_root"])
        ).expanduser().resolve()
        destinations = {
            "programme": drive_base / "1 - Programme principal",
            "errors": drive_base / "2 - Erreurs fréquentes",
        }
        for track in ("programme", "errors"):
            if any(entry.track == track for entry in entries):
                mirror_mp4_collection(package_roots[track], destinations[track])

    if not any(
        (args.list, args.render, args.validate, args.package, args.drive)
    ):
        print("Manifest is valid. Use --list, --render, --validate, --package, or --drive.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
