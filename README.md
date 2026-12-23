# Math Video Project

Collection of Manim Community scenes for a French math-education video series, with optional Azure TTS narration. The project favors rigorous explanations, minimalist whiteboard visuals, progressive animation, and concise French captions.

## Start here

Use this README for installation and commands, [ARCHITECTURE.md](ARCHITECTURE.md)
for the folder map, and [AGENTS.md](AGENTS.md) for coding-agent instructions.
For the [MAT0339 manual, workbook and assessments](books/mat0339/README.md),
see the [December edition and offline practice guide](books/mat0339/docs/revision-2026-12-23.md).
For promotional videos, start at [miscellaneous/README.md](miscellaneous/README.md).

## Project Status

The unified course contains **73 globally numbered teaching videos**: 37 main
lessons and 36 common-error supplements numbered 38–73. The 10 syllabus
additions are integrated into their chapters but remain productions under review.
The thirty MAT0339 error capsules 44–73 are integrated from PRs #27 and #30.
Their shared format and French pronunciation updates are integrated from PR #37.
The [parent audit follow-up](reports/error_capsules/2026-11-01/AUDIT.md) and
[batch audit](reports/error_capsules/2026-11-01-batch-66-73/AUDIT.md) retain the
historical review evidence. Source integration does not establish narrated
audiovisual acceptance.
See the [earlier audit and batch 58–65](reports/error_capsules/2026-10-31/AUDIT.md)
and the [original topic plan and book references](reports/error_capsules/2026-10-30/PLAN.md).
There are 74 scene sources including the separate, unnumbered course-identity
animation. Promotional films are outside the course sequence.

[Complete course order](curriculum/NUMBERING.md) ·
[Historical numbering lookup](curriculum/LEGACY_NUMBERING.md) ·
[Production and audit status](reports/AUDIT_INDEX.md).

`curriculum/programme_principal_fr.yaml` is the sole authority for global numbers,
source paths, packaging and Drive routing. Public scene classes are unchanged.
Generated catalogue indexes replace hand-maintained copies of the course list.

Capsule 31, **Du cercle unité au sinus**, is the
[revised presentation protocol pilot](docs/CAPSULE_PROTOCOL.md): a green
title-only opening, a fully narrated plan, section-title transitions, a bulleted
recap and a faculty-logo ending. All 73 lessons now use this structure.
The [course review procedure](docs/COURSE_REVIEW.md) keeps silent review files,
narrated masters, subtitles and approval records separate.

## Development entry points

Start with [architecture and ownership](ARCHITECTURE.md) and the
[agent production guide](AGENTS.md). The
[development roadmap](docs/DEVELOPMENT_ROADMAP.md) orders the next improvements,
records their acceptance criteria, and gives a short set of checks that need no
render or cloud account. Use the [course review procedure](docs/COURSE_REVIEW.md)
for audiovisual evidence and the [audit index](reports/AUDIT_INDEX.md) for dated
results. Public contributions follow [SECURITY.md](SECURITY.md) and the existing
[license boundaries](THIRD_PARTY_NOTICES.md).

## Setup

### Prerequisites

Install these system-level tools before the Python steps:

| Tool | Purpose | Install |
|------|---------|---------|
| Python 3.13 | Reviewed teaching runtime; lightweight checks also support 3.11 | [python.org](https://www.python.org/downloads/) or `brew install python@3.13` |
| LaTeX (TeX Live / MiKTeX) | Rendering math formulas | `brew install --cask mactex` (macOS) / `apt install texlive-full` (Linux) |
| FFmpeg | Video encoding | `brew install ffmpeg` / `apt install ffmpeg` |
| Cairo & Pango | Vector graphics | `brew install cairo pango` / `apt install libcairo2-dev libpango1.0-dev` |

### Install

```bash
# 1. Clone and enter the repo
git clone <repo-url>
cd math_video_project

# 2. Create and activate a virtual environment
python3.13 -m venv .venv
source .venv/bin/activate      # macOS / Linux
# .venv\Scripts\activate       # Windows

# 3. Install the shared teaching profile, including pytest and Ruff
python -m pip install -r requirements/teaching.txt
python -m pip install --no-deps --no-build-isolation -e .
python -m pip check
```

The profile preserves the established Manim and voiceover versions and shares
check-tool versions with CI and pre-commit. It constrains selected dependencies;
it is not a complete transitive lock or a native-tool bundle. See
[development environments and validation](docs/DEVELOPMENT.md) for lightweight
checks, dependency updates and separate project runtimes. The package's broader
Python minimum remains in `pyproject.toml`; this reviewed rendering profile uses
Python 3.13.

### Environment variables (voiceover only)

Scenes with Azure TTS narration need two credentials.  
Copy the example file and fill in your values:

```bash
cp .env.example .env
# then edit .env with your Azure Speech key and region
```

| Variable | Description |
|----------|-------------|
| `SPEECH_KEY` | Azure Cognitive Services Speech key |
| `SPEECH_REGION` | Azure region (e.g. `eastus`, `canadacentral`) |

Scenes without voiceover work fine without a `.env` file.

### Render a scene

```bash
# Low-quality preview copied to dist/36_pythagore_par_les_aires_fr/
./scripts/render.sh \
  scenes/geometrie_fr/36_pythagore_par_les_aires_fr/36_pythagore_par_les_aires_fr_scene.py \
  PythagoreAireFR ql

# High-quality export (1080p60)
./scripts/render.sh \
  scenes/geometrie_fr/36_pythagore_par_les_aires_fr/36_pythagore_par_les_aires_fr_scene.py \
  PythagoreAireFR qh
```

The quality argument is `ql` (480p15), `qm` (720p30), or `qh` (1080p60).
Production `qh` renders are written to `dist/<topic_slug>/`; `ql` and `qm`
previews are kept separately under `dist/_previews/<quality>/<topic_slug>/` so
they cannot replace a production video. The helper also writes SRT and
uncompressed WAV outputs when available. Manim still renders the class supplied
on the command line; only the deliverable names come from the scene's parent
folder.

### Keep render history

Successful `qh` renders are automatically registered in the local archive at
`dist/_render_archive/`. Each readable version name includes its timestamp, Git
commit, resolution, and frame rate. The JSON-lines index records the original
path, checksum, size, duration, audio presence, render quality, and repository
state. Identical MP4 content is stored only once, even when it also appears in a
curriculum package.

```bash
# Capture all current MP4 files before a merge or other major change.
python scripts/archive_renders.py snapshot --label pre-merge

# Inspect all versions, or versions of one output.
python scripts/archive_renders.py list
python scripts/archive_renders.py list --path dist/01_variables_et_polynomes_fr/01_variables_et_polynomes_fr.mp4

# Restore a version without altering the archive.
python scripts/archive_renders.py restore <version-id> --output /tmp/restored.mp4
```

The archive is ignored by Git and is not copied to Google Drive. Curriculum
package rebuilds and UQAM release builds register their MP4 outputs through the
same archive. Re-registering an unchanged path and checksum is a no-op.

### Render the curriculum

```bash
# Silent 480p previews selected by GLOBAL course number
./.venv/bin/python scripts/render_curriculum.py \
  --track programme --quality ql --render --disable-voiceover \
  --order 15 --order 16 --order 17 \
  --order 18 --order 19 --order 20 --order 21 --order 22 --order 23

# Resumable narrated 1080p render; every course video must pass the same checks
./.venv/bin/python scripts/render_curriculum.py \
  --track programme --quality qh --render --resume

# Validate and build the 37-video programme plus globally numbered supplements
./.venv/bin/python scripts/render_curriculum.py \
  --track all --quality qh --validate --package --drive
```

Local packages are written to `dist/programme_principal_fr/` and
`dist/erreurs_frequentes_fr/`. Drive receives only MP4 files, under
`Math Video Project/1 - Programme principal/` and `2 - Erreurs fréquentes/`.
Unclassified scene renders remain local.

### Audit a rendered video

```bash
./.venv/bin/python scripts/audit_video.py \
  --scene scenes/<category>/<topic>/<topic>_scene.py \
  --class <SceneClass> \
  --video dist/<topic_slug>/<topic_slug>.mp4 \
  --out reports/video_audits/<SceneClass>_audit.md

# Render low-quality silent previews and audit all course scenes.
./.venv/bin/python scripts/audit_all_scenes.py

# Re-audit existing videos without rendering.
./.venv/bin/python scripts/audit_all_scenes.py --no-render
```

The latest batch summary is stored in [`reports/video_audits/INDEX.md`](reports/video_audits/INDEX.md).

## Scene Organization

Sources use `scenes/<category>/<global-number>_<topic>/<global-number>_<topic>_scene.py`.
See [the generated course inventory](curriculum/NUMBERING.md) for every source.
Global numbers are unique across categories and tracks; the identity bumper
is not a numbered course video. Semantic IDs and public classes remain stable.

## Common Mathematical Errors

The `scenes/erreurs_frequentes_fr/` category contains lessons intentionally organized around a tempting but invalid mathematical step. It is not a catch-all folder for every scene that mentions a mistake. Each lesson exposes the misconception, gives a counterexample or failed argument, and finishes with a reliable replacement method.

The 36 supplements use global numbers 38–73. Videos 44–73 have no historical
alias; their stable IDs and sources are listed in [the course inventory](curriculum/NUMBERING.md).

## Main Curriculum — Pedagogical Order

See [the generated course order](curriculum/NUMBERING.md) and
[the machine-readable playlist](curriculum/playlist.csv). Update the catalogue,
then run `python tools/course_catalog.py --write-indexes`; do not duplicate it here.

## Experiments

Early-stage work is kept outside production scenes:

- `experiments/sketches/`: Fourier series, sorting, hyperbolic cone-to-cusp, linear transformations, and the Lorenz system.
- `experiments/wip/`: hairy-ball theorem, Legendre transform, and law of cosines.
- `archive/`: superseded scenes and retired utilities kept for historical reference.

## Teaching production standard

See [docs/TEACHING_STANDARD.md](docs/TEACHING_STANDARD.md) for legible panels, sequential explanations, the MAI teaching profile, measured bookmark timing, and the single UQAM opening.

## Voiceover (Azure)

Teaching scenes use **`MAI-Voice-2.1`** at the existing **`-3%`** rate, through `tools/teaching_voiceover.py`, as their standard voice. Voice configuration is centralised in `tools/tts.py`; individual scenes should not hardcode voice names or duplicate shared SSML helpers. Explicit `MAI-Voice-2` selection retains the earlier model. The Sigma scene can also use its prerecorded local narration asset.

```bash
export SPEECH_KEY=...
export SPEECH_REGION=...
# Pythagore scene
./scripts/render.sh scenes/geometrie_fr/36_pythagore_par_les_aires_fr/36_pythagore_par_les_aires_fr_scene.py PythagoreAireFR qh
```

To switch voice at render time:

```bash
MANIM_VOICE=fr-CA-JeanNeural manim -pql scenes/.../my_scene.py MyScene
```

To explicitly select the shared MAI teaching profile, use the friendly
`MAI-Voice-2.1` selector. The project maps it to the published French voice
`fr-FR-Soleil:MAI-Voice-2.1` and keeps its existing deployment policy in
`canadacentral` for both supported MAI versions:

```bash
SPEECH_REGION=canadacentral MANIM_VOICE=MAI-Voice-2.1 \
  ./scripts/render.sh scenes/.../my_scene.py MyScene ql
```

MAI-Voice-2.1 uses Microsoft's Azure Speech SDK and SSML, just like the existing
neural voices. Its neutral profile uses a moderately paced `-3%` rate and the
existing punctuation/SSML pauses so the scene's measured narration timing and
video synchronization continue to drive the render. Neutral remains the chosen
teaching style. Canada Central is this project's deployment policy, not a
service-wide restriction on MAI 2.1. The model is currently in public preview
and has no service-level agreement. See Microsoft's
[MAI-Voice documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
and [Azure Speech region matrix](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/regions).

Available voices:

| Selector / voice ID | Rate | Character |
|---------------------|------|-----------|
| `fr-CA-SylvieNeural` | `-14%` | Legacy profile; explicit override |
| `fr-CA-JeanNeural` | `-14%` | Male, natural delivery |
| `fr-CA-AntoineNeural` | `-14%` | Male, expressive |
| `fr-CA-ThierryNeural` | `-14%` | Male, clear diction |
| `MAI-Voice-2.1` (`fr-FR-Soleil:MAI-Voice-2.1`) | `-3%` | Default French teaching voice |
| `MAI-Voice-2` (`fr-FR-Soleil:MAI-Voice-2`) | `-3%` | Earlier model; explicit override |

## TTS / SSML utilities (`tools/tts.py`)

All pronunciation logic lives in a single module. Import what you need:

```python
from tools.tts import VOICE_ID, VOICE_RATE, ssml, char, chars, strip_ssml
from tools.tts import ET, PLUS, A, B, C, P, Q, T, X, Y
```

| Export | Purpose |
|--------|---------|
| `VOICE_CONFIGS` | Dict mapping voice IDs to prosody rates |
| `VOICE_ID` / `VOICE_RATE` | Resolved from `$MANIM_VOICE`; supports the `MAI-Voice-2.1` and `MAI-Voice-2` aliases |
| `azure_service_kwargs()` | Bridges environment-only Azure settings and preserves the 48 kHz output profile |
| `ssml(text, rate)` | Wraps text in the selected voice locale and prosody rate |
| `char(c)` | Explicit French alias for one Latin math letter; preserves the written letter in captions |
| `chars(*letters)` | Space-joined `char()` tokens for multi-letter products |
| `prepare_math_speech(text)` | Teaching MAI adapter: expands aliases and safe isolated letters to spoken names |
| `validate_pronunciation(text)` | Rejects adjacent repeated vowel sounds involving math letters before synthesis |
| `strip_ssml(text)` | Strips XML tags and decodes entities, preserving authored notation — use for `subcaption=` |
| `ET` | French liaison break: `<break time='150ms'/> et <break time='100ms'/>` |
| `PLUS` | Forces /plys/ IPA — prevents Azure dropping the final *s* |
| `A B C P Q T X Y` | Pre-built `char()` tokens for common math variables |

Mark mathematical lowercase `a` and `y` explicitly: they are also ordinary
French words. For example, `tts.char('y')` keeps `y` in captions and supplies
« i grec » to MAI; `tts.char('x')` supplies « iks ». Rephrase vowel collisions
such as « Le point A a pour coordonnées… » as « Les coordonnées du point A
sont… ». See the [teaching pronunciation policy](docs/TEACHING_STANDARD.md#single-letters-and-repeated-vowels).
