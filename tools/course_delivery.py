"""Offline checks on the numbered, plain-text SRT files produced by Manim."""
from __future__ import annotations

import re
from pathlib import Path

from tools.course_timing import seconds

_TIME = r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})"
_TIMING = re.compile(rf"{_TIME} --> {_TIME}")
_SPEECH_TAG = re.compile(
    r"</?(?:speak|lang|prosody|voice|sub|say-as|phoneme|bookmark|break|mstts:\w+)\b",
    re.IGNORECASE,
)


def _millis(fields: tuple[str, ...]) -> int:
    hours, minutes, seconds_, millis = map(int, fields)
    return ((hours * 60 + minutes) * 60 + seconds_) * 1000 + millis


def validate_subtitles(path: Path, duration: float, streams: list[dict] | None = None) -> int:
    """Read every cue, including malformed blocks that tolerant players skip."""
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError("Empty SRT")
    blocks = re.split(r"\n[ \t]*\n+", text)
    previous_end = 0
    # Allow frame rounding at the end of the encoded stream, including 15 fps.
    ends = [seconds(duration)]
    if streams is not None:
        for kind in ("video", "audio"):
            tracks = [stream for stream in streams if stream.get("codec_type") == kind]
            if len(tracks) != 1:
                raise ValueError(f"Expected one {kind} stream for the narrated SRT")
            track = tracks[0]
            if track.get("duration") is not None:
                start = seconds(track.get("start_time", 0), allow_zero=True)
                ends.append(start + seconds(track["duration"]))
    limit = round(1000 * min(ends)) + 100
    for index, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0] != str(index):
            raise ValueError(f"Missing text or incorrect number in SRT cue {index}")
        timing = _TIMING.fullmatch(lines[1])
        if not timing:
            raise ValueError(f"Malformed timestamp in SRT cue {index}")
        start = _millis(timing.groups()[:4])
        end = _millis(timing.groups()[4:])
        if start < previous_end or end <= start or end > limit:
            raise ValueError(f"Overlapping, reversed or out-of-bounds SRT cue {index}")
        caption = "\n".join(lines[2:])
        if not caption.strip() or "-->" in caption or _SPEECH_TAG.search(caption):
            raise ValueError(f"Invalid plain text in SRT cue {index}")
        previous_end = end
    return len(blocks)
