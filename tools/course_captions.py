"""Plain French captions for narrated course renders and offline script review.

Only measured concept boundaries can reset the subtitle clock inside a
passage. Within one concept, divide its real duration by text length.
"""
from __future__ import annotations

import math
import re
from unittest.mock import patch

MAX_CUE = 70
MAX_LINE = 38
# Preserve signs, decimals and operators when comparing the displayed text
# with the author's words, before the pronunciation aliases are expanded.
_TERM = re.compile(r"\d+(?:[.,]\d+)+|\w+|[+−×÷≠=<>≤≥%°/²³-]")
_WEAK_ENDS = {
    "à", "au", "aux", "avec", "ce", "ces", "cet", "cette", "dans", "de", "des",
    "du", "en", "et", "la", "le", "les", "leur", "moins", "ne", "ou", "par",
    "plus", "pour", "que", "qui", "sa", "sans", "si", "son", "sur", "un", "une",
}
_NAMED = {"angle", "axe", "colonne", "côté", "droite", "fonction", "lettre",
          "matrice", "point", "triangle", "variable", "vecteur"}


def _boundary(word: str) -> int:
    if word.endswith((".", "?", "!", "…")):
        return 0
    if word.endswith((",", ":", ";")):
        return 4
    return 50 if word.casefold() in _WEAK_ENDS else 14


def _lines(words: list[str], width: int) -> tuple[str, int] | None:
    text = " ".join(words)
    if len(text) <= width:
        return text, 0
    options = []
    for cut in range(1, len(words)):
        left, right = " ".join(words[:cut]), " ".join(words[cut:])
        if max(len(left), len(right)) <= width:
            cost = abs(len(left) - len(right)) + _boundary(words[cut - 1]) // 2
            options.append((cost, left + "\n" + right))
    if not options:
        return None
    cost, lines = min(options)
    return lines, cost


def wrap_caption(text: str, limit: int = MAX_CUE) -> list[str]:
    """Prefer complete clauses and balanced lines, keeping punctuation attached."""
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("Invalid caption limit.")
    if not text.strip() or "-->" in text or re.search(r"</?[a-zA-Z]", text):
        raise ValueError("Expected nonempty, plain caption text.")
    words = []
    for token in text.split():
        name = (words and words[-1].casefold() in _NAMED
                and re.fullmatch(r"[A-Za-z]{1,3}[.,]?", token)
                and (token[0].isupper() or len(token.rstrip(".,")) == 1))
        if words and (token[0] in ":;,.!?…»%" or name and len(words[-1]) + len(token) < min(limit, MAX_LINE)):
            words[-1] += " " + token
        else:
            words.append(token)
    # Minimize reading breaks, weak line endings and isolated final words
    # together. A greedy left-to-right split can strand the last word.
    best = {len(words): (0, [])}
    for start in range(len(words) - 1, -1, -1):
        for stop in range(start + 1, len(words) + 1):
            piece = words[start:stop]
            size = len(" ".join(piece))
            if size > min(limit, MAX_CUE):
                break
            layout = _lines(piece, min(limit, MAX_LINE))
            if layout is None or stop not in best:
                continue
            lines, cost = layout
            cost += 52 + max(0, min(26, limit // 2) - size) * 3
            if stop != len(words):
                cost += 2 * _boundary(piece[-1])
            if len(piece) == 1 and len(words) > 1:
                cost += 250
            future, rest = best[stop]
            if start not in best or cost + future < best[start][0]:
                best[start] = cost + future, [lines, *rest]
    if 0 not in best:
        raise ValueError("A caption token cannot fit on a line. Rephrase the caption.")
    return best[0][1]


def caption_groups(text: str, caption: str | None, limit: int = MAX_CUE) -> list[tuple[str | None, list[str]]]:
    """Preserve the author's caption, including capitals, across SSML bookmarks."""
    from tools import tts
    from tools.teaching_voiceover import BREAK, split_at_bookmarks

    parts = split_at_bookmarks(text)
    phrases = [tts.strip_ssml(BREAK.sub(" ", p["ssml"])) for p in parts]
    if caption is None:
        caption = " ".join(phrases)
    caption = " ".join(caption.split())
    tokens = list(_TERM.finditer(caption))
    expected = [_TERM.findall(p.casefold()) for p in phrases]
    if not tokens or [m[0].casefold() for m in tokens] != [w for group in expected for w in group]:
        raise ValueError("Caption words or numbers differ from the authored narration.")
    groups = []
    cursor = start = 0
    for part, terms in zip(parts, expected):
        cues = []
        if terms:
            cursor += len(terms)
            end = tokens[cursor].start() if cursor < len(tokens) else len(caption)
            cues = wrap_caption(caption[start:end], limit)
            start = end
        groups.append((part["mark"], cues))
    if " ".join(s for _, cues in groups for s in cues).replace("\n", " ") != caption:
        raise ValueError("A bookmark splits a caption word.")
    return groups


def add_course_subcaptions(scene, subcaption, duration, subcaption_buff=0.1, max_subcaption_len=MAX_CUE):
    """Replacement for VoiceoverScene.add_wrapped_subcaption inside the course CLI."""
    if not math.isfinite(duration) or duration <= 0 or not math.isfinite(subcaption_buff) or subcaption_buff < 0:
        raise ValueError("Invalid subtitle duration or interval.")
    data = scene.current_tracker.data
    anchors = data.get("bookmark_anchors", {})
    if anchors or data.get("timing_basis") == "measured_pcm_fragments":
        groups = caption_groups(data["input_text"], subcaption, max_subcaption_len)
        if set(anchors) != {mark for mark, _ in groups if mark is not None}:
            raise ValueError("Missing or unexpected subtitle bookmark.")
    else:
        # Ordinary, unbookmarked passages and the legacy Azure service.
        groups = [(None, wrap_caption(subcaption, max_subcaption_len))]
    start = 0.0
    for mark, cues in groups:
        end = duration if mark is None else anchors[mark]["seconds"]
        if not start <= end <= duration or (cues and start == end):
            raise ValueError("Invalid subtitle bookmark timing.")
        size = sum(map(len, cues))
        offset, used = start, 0
        for cue in cues:
            used += len(cue)
            stop = start + (end - start) * used / size
            span = stop - offset
            gap = min(subcaption_buff, span / 10)
            if span - gap < 0.001:
                raise ValueError("Subtitle interval is shorter than one millisecond.")
            scene.add_subcaption(cue, duration=span - gap, offset=offset)
            offset = stop
        start = end


def course_captions(voiceover_scene):
    """Install only while running a teaching render, never in sibling projects."""
    return patch.object(voiceover_scene, "add_wrapped_subcaption", add_course_subcaptions)


if __name__ == "__main__":
    from manim.__main__ import main
    from manim_voiceover import VoiceoverScene

    with course_captions(VoiceoverScene):
        main()
