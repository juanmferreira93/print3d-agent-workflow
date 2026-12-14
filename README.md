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
| `/print <anything>` | runs the whole chain, pausing for blocking questions and before slicing (`--auto`: no pauses) |
| `/status` | where each part is |

## How it works

- **CAD as code.** The modeller writes `parts/<slug>/model.py` in
  [build123d](https://github.com/gumyr/build123d): every dimension is a named
  parameter with its source. You get STL/3MF to print and **STEP to open in
  Fusion 360**. Existing STLs are edited with mesh booleans (manifold3d).
- **Checked by code, not by eye.** `check.py` verifies that the mesh is
  closed, that it fits the bed and sits on it, and the spec's dimensions. It
  also finds overhang regions and estimates wall thickness by ray casting.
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

Needs Python 3.10–3.13 (build123d). Everything installs into
`~/.print3d-workflow/venv`; nothing touches your system Python.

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
claude --plugin-dir ./plugins/print3d-workflow
```

## Status

0.1.0 — first version. Tested with real geometry: build, check, render,
repair, gauge, quote, and the hooks' manual tests. **Not yet tested against
a real OrcaSlicer binary**: the CLI flags follow OrcaSlicer's docs, but they
change between releases. If yours differs, `PRINT3D_SLICE_CMD` overrides the
command (see `scripts/slice.py`). Nothing is ever sent to the printer.
