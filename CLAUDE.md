# print3d-agent-workflow

This repo is a Claude Code plugin marketplace for 3D printing. It contains
process (agents, skills, hooks) and the Python scripts that measure what the
agents produce. There is no build; the tests are the scripts' manual tests,
the eval suite in `plugins/print3d-workflow/evals/`, and running the plugin
in a real print project.

## Layout

- `.claude-plugin/marketplace.json` — marketplace manifest.
- `plugins/print3d-workflow/agents/*.md` — agent definitions (frontmatter:
  `name`, `description`, `tools`, `model`, `effort`; body = system prompt):
  `part-analyst` (spec), `cad-modeler` (model.py), `mesh-doctor` (repair),
  `print-engineer` (print setup, slicing, diagnosis), `printability-reviewer`,
  `listing-writer` (the Creality Cloud post). The README's **Agents** table
  lists each one's model and effort: update it when you change a frontmatter.
- `plugins/print3d-workflow/skills/<cmd>/SKILL.md` — slash commands:
  `/design`, `/fix`, `/improve`, `/slice`, `/quote`, `/diagnose`,
  `/calibrate`, `/publish`, `/print` (orchestrator), `/status`. They orchestrate; they do
  not model or review inline. Shared steps live in `reference/skill-common.md`.
- `plugins/print3d-workflow/hooks/` — `hooks.json` plus bash scripts reading
  the hook payload on stdin; exit `2` + stderr feeds a message back (and for
  `PreToolUse`, blocks the call).
  - `part-guard.sh` (PreToolUse): `parts/*/source/` is read-only; meshes,
    CAD and G-code are never written with the Write tool.
  - `validate-model.sh` (PostToolUse): builds a part on every write of its
    `model.py` and reports build failures and check ERRORs.
  - `render-on-stop.sh` (Stop): rebuilds and renders changed parts before a
    turn ends.
- `plugins/print3d-workflow/scripts/` — run through `scripts/py`, which picks
  the plugin's virtualenv (`~/.print3d-workflow/venv`, made by `setup.sh`):
  `build.py` (model.py → STL/3MF/STEP + checks + renders), `check.py`
  (watertight, bodies, bed fit, bed contact, overhang regions, wall thickness
  by ray casting, thin walls and islands layer by layer, spec `## Checks`), `render.py` (six-view PNG with overhangs
  in red; cross-sections with loop diameters), `repair.py`, `slice.py`
  (OrcaSlicer CLI with profile overrides), `gcode_stats.py`, `quote.py`,
  `photos.py` (studio renders for a listing: numpy z-buffer, soft shadow),
  `render_photo.py` (run by Blender, not the venv: the photorealistic
  cover), `postfx.py` (its camera finish), `blender-check.sh`,
  `publish.py` (Creality Cloud upload bundle + upload.json),
  `check_docs.py` (each stage's required sections), and the bash helpers
  `part.sh`, `register.sh`, `workshop.sh`, `status.sh`, `setup.sh`.
- `plugins/print3d-workflow/reference/` — docs agents and skills read via
  `${CLAUDE_PLUGIN_ROOT}/reference/...`.
- `plugins/print3d-workflow/templates/workshop/` — seeds the user's workshop
  folder (`~/.print3d-workflow/`, `PRINT3D_HOME`): printer, materials,
  tolerances, costs, slicer profiles. `workshop.sh` copies only missing
  files; the user's numbers are never overwritten.
- `plugins/print3d-workflow/templates/parts/` — model templates
  (`tolerance-gauge` for `/calibrate`).

## Conventions

- **A prompt asks; only a hook or a script verifies.** Anything a stage must
  always produce belongs in `scripts/check_docs.py`; anything a model must
  satisfy belongs in `scripts/check.py` or the spec's `## Checks` block.
  When you add or rename an output section in an agent, change
  `check_docs.py` in the same commit.
- Originals are sacred: only `scripts/register.sh` puts files in `source/`
  (and makes them read-only); `repair.py` and `build.py` refuse to write
  there; `part-guard.sh` blocks every tool path. Do not add an exception.
- Only `cad-modeler` writes `model.py`; it alone has `Edit`. Other agents get
  `Write` for their one document. Meshes are produced only by scripts.
- Nothing printer-, material- or price-specific in agent prompts: it goes in
  the workshop templates, which the user owns. Never ship a price or a tariff
  as a default; `quote.py` lists what is missing instead of guessing.
- Part folders live in the user's project (`parts/<slug>/`); everything in
  `out/` is regenerable. Never overwrite a reviewed document without
  archiving it (`reference/part-folder.md`).
- Words that decide a gate are fixed English markers inside their section
  (`[blocking]`, `verdict: approved`; `reference/part-folder.md`, "Markers"),
  whatever the document's language. Skills ask `check_docs.py <part>
  blocking|verdict`; they never decide a gate by reading the text.
- Never name a document an agent writes so that it starts with `analysis`,
  `report`, `summary` or `findings` (Claude Code blocks those writes from
  subagents).
- Hook scripts: silent and exit 0 when nothing applies; only paths under the
  project's `parts/` count, so they never touch unrelated projects. `bash -n`
  them after editing and re-run the manual test in their header.
- Scripts are deterministic and offline. New dependencies go in
  `scripts/requirements.txt` and must install with pip on macOS and Linux.
- When behaviour changes, bump `version` in both `plugin.json` and
  `marketplace.json` and add a line to `CHANGELOG.md`.

## Testing changes

Cheap, no tokens:

```bash
claude plugin validate plugins/print3d-workflow
bash plugins/print3d-workflow/tests/run.sh            # all scripts and hooks
bash plugins/print3d-workflow/scripts/setup.sh        # once
S=plugins/print3d-workflow/scripts
mkdir -p /tmp/p3d/parts/t && cp plugins/print3d-workflow/templates/parts/tolerance-gauge/model.py /tmp/p3d/parts/t/
$S/py $S/build.py /tmp/p3d/parts/t --render               # builds, checks, renders
```

and the manual test in `hooks/part-guard.sh`'s header.

Behavioural (see `plugins/print3d-workflow/evals/README.md`):

```bash
cd plugins/print3d-workflow && claude plugin eval . --scaffold --allow-tools Write Edit Bash --ablation none --runs 1 --tag triggering hooks gate
```

Manual, in a real print project:

```bash
claude --plugin-dir ./plugins/print3d-workflow
```

then `/design` a small part.
