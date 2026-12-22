# Teaching-video standard

Applies to all 73 course videos in `curriculum/programme_principal_fr.yaml`: 37
main lessons and 36 common-error supplements, with unique global numbers 01–73.
`curriculum/extension_syllabus_fr.yaml` is only a production-scope selection. Promotional films retain their separate
editorial treatment.

## Readability before fitting everything on screen

Keep one question or comparison on screen. Reveal calculations one meaningful
step at a time. Clear the previous case instead of accumulating headings,
conclusions, side notes and tables. First shorten prose, split the explanation,
reposition objects or enlarge containers; do not shrink an entire page to hide
overcrowding. Body text should ordinarily be at least 28 points. Secondary axis
labels can be smaller, but must not collide with annotations.

Use mathematical notation in tables where it is clearer than sentences. Define
symbols once in a readable legend. In the root-product table, a check mark means
“defined in the reals”, not “the equality is true”. Retain zero cases, negative
cases and the hypotheses needed for the rule.

## Panels and pages

`tools/teaching_layout.py` provides `panel`, `assert_inside` and `TeachingScene`.
A panel has minimum dimensions and grows with its contents without changing
font size. An oversized panel or page raises an error asking for reorganization.
The two rebuilt error lessons use this contract. Other scene-local builders
still need inspection; they are not automatically certified by this helper.

Reserve distinct heading, body and lower-caption regions. Do not place a moving
input on the function-machine formula: hide that formula while the token passes,
then restore it. Clear old coordinate labels before a new annotation occupies
the same position. Preserve equal visual scales for geometry.

When an object is permanently retired with `FadeOut`, also detach it from the
group that owns it, for example `body.remove(old_caption)`. Removing it from the
visible scene alone can leave a stale child in the page group; fading that group
later can briefly bring the old object back. Check the early and middle frames
of the outgoing page fade after any individual label, arrow or highlight removal.

## Voice: MAI 2.1 with the existing teaching profile

`tools/tts.py` defaults to `MAI-Voice-2.1`, selecting
`fr-FR-Soleil:MAI-Voice-2.1` at the existing `-3%` teaching rate, `fr-FR`
locale and neutral style. An explicit `MANIM_VOICE=MAI-Voice-2` still selects
the earlier model; legacy voices and the prerecorded Sigma track remain.
This project keeps its Canada Central deployment policy for both MAI versions.
That is a project setting, not a claim that Microsoft restricts MAI 2.1 to one
region; see the [official model and region documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices).
The promotion rate of `+2%` remains separate from teaching.

Teaching lessons use `tools.teaching_voiceover.TeachingAzureService`, which
shares the existing Azure configuration. Do not add a second `global_speed`
transformation. Write complete spoken thoughts, short transitions and natural
questions. Explain symbols aloud rather than filling the screen with prose.

For MAI passages containing bookmarks, the adapter synthesizes balanced SSML
fragments, joins them at measured PCM sample boundaries and encodes one MP3
compatible with the installed voiceover tracker. Timing records are labelled
`AuthoredBookmarkAnchor`, not recognized word timestamps. Non-MAI voices retain
the upstream adapter's boundary events. Place bookmarks at complete thought
boundaries where possible. Listening across joins remains a release requirement:
passing a timing test cannot establish that narration sounds natural.

The rebuilt root-product and function-equality lessons use separate complete
spoken thoughts. Keep captions plain French and retain shared pronunciation
helpers. Missing Speech credentials must be reported as blocked, not as an
unannounced silent substitute for a requested narrated release.

### Spoken mathematics and audio pause review

Author the spoken form separately from the displayed formula when notation is
ambiguous aloud. Say an index and multiplication explicitly, for example
« a indice un, multiplié par x ». Explain the grouping of a numerator,
denominator or square root. Keep screen notation unchanged. Give opening,
chapter and closing narration the same shared SSML envelope as the lesson body;
do not wrap an already wrapped passage again. Prefer complete sentences over
ellipses in a spoken coefficient list. Correct spelling alone does not validate
the pronunciation of a word such as « quotient ».

### Single letters and repeated vowels

All teaching synthesis uses the shared French letter-name policy in
`tools/tts.py`. Use `tts.char()` or the existing letter constants for mathematical
letters, especially lowercase `a` and `y`: their ordinary French uses must not
be rewritten. Narration stored in YAML can use an explicit
`<say-as interpret-as="characters">y</say-as>` marker; the adapter applies the
same policy. Keep notation and caption text separate from spoken aliases.

`char()` preserves the written letter inside a `sub` alias. At the MAI synthesis
boundary, the adapter expands aliases and legacy character directives to
ordinary French spoken names, including « iks » and « i grec ». It also catches
unambiguous isolated letters in plain narration; it leaves lowercase `a`/`y`,
French elisions, hyphenated words and existing phoneme directives alone.
Explicit custom aliases are authoritative. The current voice, rate and locale
remain unchanged. This policy is scoped to the teaching adapter.

Rephrase adjacent identical vowel sounds involving a letter. For example, use
« Les coordonnées du point A sont… » instead of « Le point A a pour coordonnées… »,
and « l'inverse de A » instead of « A inverse ». The shared validator rejects
standalone repeated vowels such as a marked `A` followed by `a` or `à`, even
across bookmarks. Authored punctuation or a meaningful break can separate
intentional repetitions; mathematical expressions such as « a fois a » remain.
Do not delete repeated words or sounds automatically.

Keep each `sub`, `say-as` or `phoneme` element intact. A bookmark inside one
would split its pronunciation directive between separate synthesis requests;
the adapter rejects that structure. Bookmarks keep their authored character
coordinates while synthesis uses the resolved spoken text. Changed synthesis
inputs invalidate only the corresponding cache entries; old recordings are
retained, and unchanged inputs can reuse their caches.

Azure documents [pronunciation aliases and character spelling](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-pronunciation)
and [text-only pronunciation elements](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-structure).
Its [MAI documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
does not establish a specific cure for generated vowel stutters. Source checks
prevent the demonstrated wording and markup problems; actual sound quality
still requires listening to regenerated passages with the selected voice.

### Reusing recorded speech

Use the two configured Soleil profiles for MAI. An unconfigured variant such
as Flash raises an error before the adapter can apply a legacy voice profile.
The default remains MAI-Voice-2.1.

The teaching adapter checks cached audio against `REJECTED_AUDIO`. It examines
the assembled passage and any available component files. A match stops the
render and identifies the lesson and digest prefix. Preserve the original
recording. For an authorized retake, use a separate cache and listen to the
revised clip in the scene. Only add a digest after confirming a defect in that
exact recording. Re-encoded audio has a different digest and needs its own
review.

### Listening, pauses and sustained tones

In the teaching environment with NumPy, run the offline audio review tool against the
selected MP4s and their archived narration provenance:

```bash
python scripts/audit_narration_quality.py \
  --videos-root /path/to/current/narrated-videos \
  --video-glob '*__narrated_review.mp4' \
  --provenance-root /path/to/archived/review-artifacts \
  --output review_artifacts/narration_quality/new_review \
  --fail-on-review
```

The tool verifies video and utterance hashes, then screens each distinct final
narration clip once. It writes `report.json` and `review.csv` in a new directory.
Silence lasting at least two seconds by default triggers review, including at
clip boundaries. An authored SSML break may explain a gap. Listen to confirm
that they coincide. Reading and reflection holds outside the speech recording
remain intentional scene timing.

The independent `sustained_tone` flag identifies possible chimes or beeps.
It requires four consecutive 80 ms windows with the same dominant frequency
bin at or above 187.5 Hz, RMS above −47.5 dBFS and over 96.5% of spectral power
in that bin and its two neighbors. Use `peak_hz` and the approximate video times
to compare the original passage and final mix. The screen can miss short
noises, inserted syllables and incorrect letters. A clean automated result
does not certify pronunciation or listening. Neither screen edits audio.

Keep the original recordings. Record listening decisions against the exact audio
hashes, starting with the longest unexplained gaps and reported word errors.
When synthesis is authorized, first test a small group of corrected phrases with
the existing voice. Inspect the audio before rendering complete lessons. A Manim
cache switch does not disable the speech cache: isolate selected synthesis
attempts, including constituent clips of bookmarked narration, so a bad cached
recording is not silently reused. Do not clear the entire cache or regenerate
every accepted passage. After replacing audio, rebuild timing, bookmark anchors
and captions from the actual replacement, then inspect the encoded passage.
Speech synthesis, listening and release approval remain separate steps.

## Duration and pacing

Narration remains the pacing reference; see the
[root narration guidance](../AGENTS.md#narration-captions-and-the-opening). Course videos
need consistent teaching depth and reading time, not identical elapsed lengths.
The inspected course guides and syllabus do **not** specify a numeric minimum or
maximum. `curriculum/duration_policy.yaml` records that missing numeric target
explicitly; a promotion's 20 seconds, 60–90 seconds or 4:43 must not be borrowed.
A future numeric range must cite the owner's agreed source before it is enforced.

In `TeachingScene.explain`, `hold` is the minimum time for fully revealed content
in both silent and narrated modes. Narrated execution waits for the real speech
context to finish. `pause_after` is a separate, intentional reflection interval
after that context. The ten syllabus self-checks retain their originally authored
six-second thinking interval after the spoken question, before its answer.
Do not replace these rules with a global speed factor, clipped speech, duplicated
explanations or blank padding added merely to reach a target duration.

Silent previews keep their accelerated structural timing. Their runtime cannot
certify a narrated lesson's length. The review runner records the encoded length,
audio mode, source/service hashes and, for shared teaching scenes, the actual
explanation clock in `teaching_timing.json`. Duration, speech/visual synchronization,
full-motion readability and listening are distinct review results. A numeric
range check, even when configured, cannot establish the other results.

## Shared course opening, chapters and closing

### Presentation protocol pilot

The [capsule protocol](CAPSULE_PROTOCOL.md) implements the revised written
presentation instructions in **Du cercle unité au sinus** (capsule 31). It opts
into `capsule_protocol=True` on the shared opening, chapter and closing calls.
Its title-only opening is centered and green `#008100`; the initial plan is
left-aligned and read completely; later transitions show the upcoming section
title; body headings are green and left-aligned. The existing practice precedes
a bulleted recap beginning « En résumé » in speech, then a centered faculty
signature remains as the silent final card.

The pilot now also covers lessons 01, 04, 48 and 59, which opt in at the scene
level. It supersedes the default title/objective and black-heading rules below
for these five lessons. Keep ordinary mathematical ink black and introduce the
purpose in the agenda or the first teaching scene. The PowerPoint comparison
and official closing-mark confirmation remain pending.

### Shared format and migration scope

All 73 catalogue lessons use `tools.teaching_chapters.play_lesson_opening` instead
of the historical centered bumper. The default profile uses one title/objective
card, with the code-drawn Faculty
of Science signature in the lower left. Its raster-derived geometry is an
approximate reconstruction, not an approved institutional master; provenance
lives beside the vector source in `assets/branding/`. The same duplicate-opening
guard applies. Preserve public scene classes and stable catalogue identities.

Each lesson authors three or four major chapter boundaries explicitly. The shared
`play_chapter_outline` helper shows the same ordered list at each boundary,
with only the chapter being entered in bold, without an « Étape N sur 4 »
footer. The first outline remains fully
visible for at least four seconds, subsequent outlines at least three seconds;
the short spoken cue must finish before the card fades. Clear outgoing objects
and their updaters first. When a conceptual chapter deliberately continues an
existing diagram, use `preserve_content=True`: updater execution is frozen
while the diagram is hidden, then the exact objects and prior suspension states
are restored after the card. Do not insert an outline on every page or export
player chapter metadata. Internal timing records are review evidence only.

In the default profile, teaching text and diagrams use the same black
ink, including recap lines, corrections and panel borders. Use bold, labels,
boxes and line styles for emphasis. The Faculty signature retains its reference
colors. Teaching text has at least 4.5:1 contrast on white and the authored
neutral panels, with primary ink above 7:1.

Each lesson ends with the shared `play_lesson_closing` sequence: « À retenir »
(three concise takeaways), « À vous » (one previously corrected example to
retry independently), then « Fin de la capsule » with the lesson title and
the same lower-left faculty signature as the opening. Recap and practice
cards remain fully visible for at least eight seconds each, and until their
spoken cue finishes. The final card holds for at least three seconds and
remains visible in the last frame. Keep the layout, transitions and headings
identical; author the mathematical content for each lesson. Replace an existing
recap instead of appending a second one. Preserve the black teaching ink and
omit chapter counters. The owner authorized the catalogue-wide silent rollout
before any Azure narration. Promotional films remain separate projects.

Lessons remain independently revisable after class; the same mathematics and
voice profiles are preserved. Three independent simulated student perspectives
review the actual encoded material and the book catalogue, citing timestamps
and section references. Their reports are critiques, not real learner data,
full-listening certificates, or institutional approval. The silent rollout does
not authorize Azure synthesis, Drive delivery or publication.

### Historical bumper and non-course identity scenes

`tools.branding.play_uqam_intro` retains the historical centered asset and its
duplicate-opening guard for historical and non-course uses. Every catalogue
teaching source has migrated to the shared title, chapter and closing format.
The original rollout uses the stable lesson identities in the
`reports/course_review/2026-10-10/current/review.json` ledger, checked against the
current catalogue; display order and historical aliases do not define that scope.
Tests require exactly one shared opening and the narration
adapter for every lesson, and the shared title opening and closing for all 73.
The 30 MAT0339 additions are checked by stable lesson identities separately from
the historical ledger. Their migration is documented in the
[first-batch report](../reports/course_format/2026-11-17/BATCH_01.md) and the
[remaining-lessons report](../reports/course_format/2026-11-17/BATCH_02.md).
Source adaptation does not certify older MP4s or authorize new narration. These
format checks do not establish review or release status.
Do not combine the bumper with the course title/objective opening.
The standalone identity animation
and promotional projects retain their own entry points and audit histories.

## Verification layers

Syntax/lint, unit tests, construction-state inspection, encoded video review and
listening are different checks. `review.py` samples stable play/wait endpoints,
not every in-between frame. Candidate bounding-box intersections require visual
interpretation; safe-margin warnings are not physical frame clipping.

The construction review covers every catalogue entry, independent of its number.
It also renders the two rebuilt error lessons. Record exact source commits,
source hashes and whether the output is silent or actually narrated.

Before release, review edited sequences at their intended display size and
listen through every narrated transition. An automated pass does not authorize
institutional publication. Generated media belong in ignored output directories
or private review artifacts, not source Git.

## Lessons retained from the visual audit

These rules apply during authoring, not only when a defect is found afterwards.
The [consolidated visual-audit index](../reports/video_audits/phase2_visual_2026-09/MASTER_STATUS.md)
links to the original findings and post-fix evidence. Historical reports remain
historical; the rules here are the reusable guidance.

| Observed defect | Prevention for the next video | Regression check |
|---|---|---|
| P01/P26: outgoing annotations crossed incoming definitions or calculations. | Fade out the complete outgoing group before revealing a different case. Clear braces, arrows and updaters as well as the main formula. | Inspect both the stable endpoint and the intervening transition. |
| P03/P04/P21/P24/P27: unrelated text or formula morphs produced scrambled glyphs. | Use separate fade-out and fade-in actions for unrelated content. A mathematical transform is appropriate only when the correspondence is intentional and legible. Do not ban meaningful geometric motion. | Inspect a few frames during the replacement, not just before and after it. |
| P22/P23/E01/E04: title/question collisions and clipped long text. | Reserve heading/body/caption bands. Shorten or split prose and grow panels before considering any size reduction. Fit content at its authored size; do not shrink a whole lesson page. | Check the longest title, conclusion and formula at final display size. |
| P03/E03: stale braces, captions and conclusions crowded a new case. | Make each case own its labels; remove them with that case. Do not leave a hidden updater able to recreate an old label. | Inspect every case boundary and the final reminder. |
| MAT0339 50/52/55/57/60/61: retired children reappeared while their parent page faded. | After an individual permanent `FadeOut`, remove the retired child from its owning group as well. | Inspect early and middle outgoing-fade frames in a fresh encoded preview; stable construction states alone miss this defect. |
| P03/E01/E03/E04: a silent audit reached interactive Azure setup. | Select explicit silent preview mode before constructing the speech service. For narrated mode, validate credentials and use the shared adapter. Never silently fall back or monkeypatch a method to call itself. | Exercise explicit silent mode and credential validation separately; mock services in unit tests, then test real speech when available. |
| A successful render was mistaken for complete verification. | Keep source checks, encoded-frame review, full-motion review, narration/listening and release approval separate. | Record what actually ran, the source commit/hash and the audio mode. Never promote `PASS*` to production approval. |

### Minimum handoff for a new syllabus lesson

Give it one objective, prerequisites, an authored example with its hypotheses,
a visual explanation and a short self-check. Register its stable ID, global number, canonical scene path
and public class in the unified catalogue before rendering. Keep optional
syllabus items optional and do not advertise an authored candidate as complete
syllabus coverage.

Run focused mathematics/manifest tests and a fresh low-quality preview. Inspect
the mathematical example, the longest text and changed transitions. If the
render exposes another defect, fix and rerender the affected lesson before
closing that finding. Save the measured result in a dated report, not in this
standard. Audio and final-resolution review remain explicit release gates.

## Global numbering

Use the catalogue number in source paths and all delivery names. Dependencies and
audit targeting use stable lesson identities, not position ranges. Keep the old
P/E/S codes only as historical aliases with the explicit migration lookup.
Production audio and quality checks apply to all course entries, never only the
first numbered subset. Numbering is independent of release readiness.
