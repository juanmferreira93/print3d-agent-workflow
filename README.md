# print3d-agent-workflow

A Claude Code plugin for 3D printing. Specialised agents take a part from a
request (or from someone else's STL) to a reviewed, parametric model, a print
setup on your own slicer profiles, and a price. Scripts check every model.
Hooks keep your originals safe.

It is a sister of
[development-agent-workflow](https://github.com/juanmferreira93/development-agent-workflow):
same shape (agents + skills + hooks + evals), different trade.

```
request ─► part-analyst ─► spec.md ──(blocking questions? stop)──►
           cad-modeler  ─► model.py ─► build.py: STL · 3MF · STEP · checks · renders
           printability-reviewer ─► review.md  (≤ 2 fix loops)
           print-engineer ─► print-setup.json ─► OrcaSlicer CLI ─► G-code
           quote.py ─► presupuesto (filament, energy by tariff band, machine, labour)
           photos.py + listing-writer ─► Creality Cloud post (photos, text, upload bundle)
```

## Commands

| command | what it does |
|---|---|
| `/design <description, measurements, photos>` | new part: spec → model → checks/renders → review |
| `/fix <file.stl>` | repairs a broken mesh (holes, normals, shells, inches) into `out/…-fixed.stl` |
| `/improve <slug or file> <change>` | remix: reinforce, re-dimension, add holes/chamfers/text, split for the bed |
| `/slice <slug>` | orientation, supports, overrides on your profiles; slices with the OrcaSlicer CLI |
| `/quote <slug or gcode or "3h 85g">` | price from real slicer numbers, and when to start it to avoid peak hours |
| `/diagnose <photos>` | why a print failed, ranked causes, one change at a time |
| `/calibrate [pla\|petg]` | prints a tolerance gauge; `/calibrate record …` stores your real fits |
| `/publish <slug>` | a photorealistic Blender cover (web 4:3 and app 3:4, when Blender is installed), studio renders of the final model, the Creality Cloud listing in English (title, tags, description, print settings, how to print, license, source) and an upload bundle; `--upload` fills the form in your browser and stops for your OK before submitting |
| `/print <anything>` | runs the whole chain, pausing for blocking questions and before slicing (`--auto`: no pauses), and prepares the post at the end (`--no-publish` to skip) |
| `/status` | where each part is |

## Agents

The skills orchestrate; the work is done by these subagents, each with the
model and effort set in its frontmatter (`plugins/print3d-workflow/agents/`).

| agent | model | effort | does | used by |
|---|---|---|---|---|
| `part-analyst` | opus | high | turns the request into `spec.md`: loads, fits, critical dimensions, open questions, machine-checked `## Checks` | `/design`, `/improve`, `/print` |
| `cad-modeler` | opus | high | writes and iterates `model.py` (build123d, or mesh booleans) until the checks pass; the only agent that edits the model | `/design`, `/improve`, `/print` |
| `mesh-doctor` | sonnet | high | repairs a broken STL/3MF into `out/<slug>-fixed.stl`, with `repair-log.md` | `/fix`, `/print` |
| `print-engineer` | sonnet | high | orientation, supports and setting overrides on your profiles, slicing; diagnoses failed prints from photos | `/slice`, `/diagnose`, `/print` |
| `printability-reviewer` | fable | high | independent review before filament is spent: measures every critical dimension by cross-section, writes `review.md` | `/design`, `/improve`, `/print` |
| `listing-writer` | sonnet | medium | writes `publish.md`, the Creality Cloud post | `/publish`, `/print` |

Opus where a wrong judgement costs a reprint (the spec, the geometry), a
different model for the review so it does not share the modeller's blind
spots, Sonnet for the procedural stages.

## How it works

- **CAD as code.** The modeller writes `parts/<slug>/model.py` in
  [build123d](https://github.com/gumyr/build123d): every dimension is a named
  parameter with its source. You get STL/3MF to print and **STEP to open in
  Fusion 360**. Existing STLs are edited with mesh booleans (manifold3d).
- **Checked by code, not by eye.** `check.py` verifies that the mesh is
  closed, that it fits the bed and sits on it, and the spec's dimensions. It
  also finds overhang regions, estimates wall thickness by ray casting and
  cuts the part layer by layer, as the slicer does. That catches walls
  thinner than two lines (a curved wall that tapers) and pieces that start
  in mid-air. Function and printability come before looks.
  `render.py` draws six views with overhangs in red, plus cross-sections
  that measure every hole. The agents *look* at those PNGs.
- **Hooks.** `validate-model` builds the part on every edit of `model.py`.
  `render-on-stop` re-renders changed parts before a turn ends. `part-guard`
  makes `source/` (your originals) read-only and refuses hand-written meshes.
- **Your workshop, your numbers.** `~/.print3d-workflow/` holds the printer
  profile (Ender-3 V3 template), materials, **calibrated tolerances**,
  costs and tariff bands, and your exported slicer presets. The plugin never
  overwrites it and never invents a price.

A part folder:

```
parts/soporte-monitor/
  request.md  spec.md  model.py  review.md  print-setup.md/.json  quote.md
  source/   originals, read-only
  out/      soporte-monitor.stl/.3mf/.step, check.json, renders/, slice/
```

## Install

```bash
# in Claude Code
/plugin marketplace add juanmferreira93/print3d-agent-workflow
/plugin install print3d-workflow@juanma-print3d
```

Python environment (once; the first command also does it for you):

```bash
bash ~/.claude/plugins/…/print3d-workflow/scripts/setup.sh         # or --full for pymeshlab
```

Needs Python 3.10–3.13 (build123d). `setup.sh` looks for one: `python3`,
then `python3.13` … `python3.10` on the PATH, then a Python installed with
mise, uv or pyenv; `PRINT3D_PYTHON=/path/to/python3.12` forces one. If your
system only has 3.14, install a compatible one (`mise install python@3.12`,
`uv python install 3.12`, `pyenv install 3.12`, `brew install python@3.12`)
and run it again. Everything installs into `~/.print3d-workflow/venv`;
nothing touches your system Python.

**Claude Code's Bash sandbox.** The sandbox lets commands write only in the
project and a temporary folder, so creating `~/.print3d-workflow` fails
with `Read-only file system`. `workshop.sh` says so and stops. Either allow
the folder once in `~/.claude/settings.json` (on Linux, create it first):

```json
{ "sandbox": { "filesystem": { "allowWrite": ["~/.print3d-workflow"] } } }
```

or run `setup.sh` once in a terminal, outside Claude Code (after that the
plugin only reads the folder), or keep the workshop in the project with
`{ "env": { "PRINT3D_HOME": "<project>/.print3d" } }` in the settings.

**Blender (optional), for `/publish`'s photorealistic cover.** Install the
official build (`sudo snap install blender --classic`, blender.org, or
`brew install --cask blender`), not the Debian/Ubuntu apt package, which has
no CUDA/OptiX kernels and renders on CPU only. `setup.sh` reports which one
you have. Claude Code's sandbox hides the GPU from Blender, so let it out in
`~/.claude/settings.json` (`permissions` at the top level):

```json
{
  "sandbox": { "excludedCommands": ["blender *"] },
  "permissions": { "allow": ["Bash(blender *)"] }
}
```

Without Blender, the cover is the studio render.

**Where parts go.** `parts/` in the project. Claude Code does not tell Bash
commands the project folder, so a session started elsewhere would create the
part in the current folder — `part.sh` warns when it does. Set
`PRINT3D_PARTS_DIR`, or `parts_dir:` in `~/.print3d-workflow/config.yaml`
to keep every part in one place.

**Memory limit (Linux).** Every Python script the plugin runs may use at most
12 GB, so a heavy mesh check fails on its own instead of taking down the
desktop. Change it with `{ "env": { "PRINT3D_MAX_MEM_GB": "8" } }` in the
settings; `0` removes it. It does not apply to OrcaSlicer or Blender.

Then, in `~/.print3d-workflow/`:

1. `costs.yaml`: filament price per kg, printer watts (measure them with a
   plug meter), your tariff bands and rates, machine and labour rates. Until
   then `/quote` shows what is missing instead of a price.
2. `profiles/`: export your OrcaSlicer / Creality Print presets
   (`machine.json`, `process.json`, `filament-pla.json`, …). See
   `profiles/README.md`. Without them, or without the OrcaSlicer CLI,
   `/slice` still gives you the settings to apply in the GUI.
3. `/calibrate` once per material, so that fits come out right.

## Development

See [CLAUDE.md](CLAUDE.md) for the layout and the conventions, and
`plugins/print3d-workflow/evals/README.md` for the eval suite.

```bash
claude plugin validate plugins/print3d-workflow
bash plugins/print3d-workflow/tests/run.sh        # scripts and hooks, no tokens
claude --plugin-dir ./plugins/print3d-workflow
```

## Status

0.4.0 — function and printability before looks; `check.py` finds thin
and mid-air stretches layer by layer (curved walls), says when another side
on the bed avoids the overhangs, refuses supports the spec does not
declare, and curved CAD parts export watertight. 0.3.1: Python scripts run with a memory limit. 0.3.0: `/publish` adds a
photorealistic Blender cover (web 4:3, app 3:4) and writes the listing in
English. 0.2.0 added `/publish` (Creality Cloud):
the upload form's details come from Creality's help pages, not from the live
site; the browser step follows what the screen shows. 0.1.1: the fixes from
the first real use. Tested with real geometry: build, check, render,
repair, gauge, quote, and the hooks' manual tests. **Not yet tested against
a real OrcaSlicer binary**: the CLI flags follow OrcaSlicer's docs, but they
change between releases. If yours differs, `PRINT3D_SLICE_CMD` overrides the
command (see `scripts/slice.py`). Nothing is ever sent to the printer.
