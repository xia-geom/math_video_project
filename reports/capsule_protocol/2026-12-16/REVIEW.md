# Capsule 31 presentation protocol review

Date: 2026-12-16. Scope: `SineCurveUnitCircle`, catalogue number 31,
stable identity `du_cercle_unite_a_la_fonction_sinus`.

The [reusable protocol](../../../docs/CAPSULE_PROTOCOL.md) implements the written
presentation requirements in one complete pilot. Other lessons keep the default
shared profile. The underlying mathematics and MAI voice configuration are retained.

## Implemented behavior

- A centered, green title-only introduction; its narration contains only the title.
- A left-aligned green “Plan de la capsule” with all four sections, including practice.
- Green, left-aligned content headings and green section-title transition cards.
- The retained practice precedes the bulleted “À retenir” summary; summary speech
  begins “En résumé”. The final card contains the existing faculty signature.
- Two formula morphs observed to deform glyphs briefly are replaced by sequential
  0.4-second fades. Each replacement retains the original total duration.
- The shared protocol tests are included in the existing teaching validation runner.

## Checks actually performed

| Check | Result |
| --- | --- |
| Changed Python modules | `py_compile` passed. |
| Ruff, four changed Python files | Passed. |
| Whitespace/diff validation | `git diff --check` passed. |
| Shared chapter/opening/closing tests | 17 passed after correcting the rendered-glyph color assertions. |
| Other scoped teaching, catalogue and workflow tests | 233 passed in the combined run. |
| Complete silent pilot | Successfully encoded after the formula-fade correction. |
| Encoded-frame inspection | Opening, plan, content, practice, summary, logo and chapter transitions sampled. Diagram restoration checked around 43 and 76 seconds. |
| Corrected formula transitions | Final video inspected at five samples per second in 46.8–48.0 and 69.6–70.8 seconds; no overlapping glyph morph remains. |
| Azure synthesis, captions and listening | Not performed in this environment. |

The initial combined test run had four failures because Manim 0.19 reports the
SVG `Text` container's default color rather than its visible glyph colors.
The corrected tests check every visible glyph's fill color, including black body
text. All 17 helper tests then passed; no production color change was required.

The runtime used Python 3.13.18, Manim 0.19.0 and the repository's hashed
Python 3.13 Linux teaching/build locks. Native TeX, Cairo and Pango were available
in an isolated runtime. No dependency or lockfile changes were made.

## Preview identity

The delivered `capsule_31_protocol_silent_preview.mp4` is a **silent visual review**:
854 × 480, 15 frames per second, 116.533 seconds, one video stream and no audio.
Its duration does not establish the eventual spoken duration. Generated media
and speech caches are deliberately excluded from source Git.

SHA-256 of the encoded preview:

`cd7c0b08e41c07d489ebdd637d3b1f2bf24d143f5e9dcd1e224e3669ad85555a`

SHA-256 of the rendered scene source:

`15d76d849dd70dd4cacba7e4cd645f92e5803e1183952a88565cd070de9d6aa8`

SHA-256 of the shared chapter helper:

`c27a85151626af748473d40daa3ba7c625a0b66bad67baf9543de3bf499b9dd1`

## Remaining production limits

The referenced PowerPoint was unavailable. Centered transition cards and the
centered silent outro are documented pilot choices. The faculty signature is the
existing documented vector reconstruction, not a verified institutional master.

Actual narrated production remains a separate check. From reviewed `main`, use
the existing manual **Teaching layout and voice review** workflow with
`narrated_review=true` and `numbers=31`, then inspect the exported audio, captions,
synchronization and final-quality video. No speech credentials were available in
this local runtime; no substitute voice or invented listening result was used.

Repository-wide CI already had unrelated lint findings and promotional-photo
retrieval failures. Those checks were not disabled by this pilot.
