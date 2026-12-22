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

### Catalogue format

The 73 lessons use the [capsule protocol](CAPSULE_PROTOCOL.md) introduced in
**Du cercle unité au sinus**. Set `capsule_protocol = True` on the lesson class
or select it explicitly at every shared card call. The legacy layout remains
available outside the catalogue. Preserve public scene names and lesson IDs.

Use `tools.teaching_chapters.play_lesson_opening` once, before any other content.
Center the green title and speak only that title. Keep the objective in the
lesson data. Introduce it naturally through the agenda or first question.

Author three to five chapter boundaries. At the first boundary,
`play_chapter_outline` displays the ordered plan under « Plan de la capsule ».
Speak every part in order, beginning « Dans cette capsule, nous allons… ».
Later transitions display only the incoming title. Hold the plan for at least
four seconds and each transition for at least three. Wait for the spoken cue
to finish before the card fades. When a diagram continues across a boundary,
use `preserve_content=True` to hide it while suspending its updaters and to
restore its original state. Keep these boundaries conceptual. A change of
page alone does not warrant a chapter. Internal timing records are for review.

Use left-aligned green (`#008100`) page headings. Mathematical text, diagram
labels, corrections and panel borders remain black. Use bold, line styles and
labels for emphasis. Teaching text needs at least 4.5:1 contrast on white and
neutral panels, with primary ink above 7:1.

### Practice and closing

Use `play_lesson_closing` once. « À vous » asks students to retry a previously
worked example or solve a related problem. For a new problem, provide a
`PracticeSolution` with the calculation, one short explanation and a spoken
justification. The full eight seconds of thinking time start when the spoken
question ends. The solution appears beneath the question for at least five
seconds and until its explanation ends. For an independent retry, keep the
prompt visible for at least eight seconds and through the instruction.

Give three bulleted takeaways under « À retenir ». Begin the recap with
« En résumé, … » and hold for at least eight seconds and through the narration.
Leave the centered faculty signature alone and silent for at least three
seconds through the final frame. This is a code-drawn reconstruction. Its
provenance is in `assets/branding/`. Official approval and comparison with the
institutional slides remain pending.

The catalogue-wide rollout covers sources and silent checks. Narration,
listening and release remain separate decisions. Promotional films keep their
own presentation profiles.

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
