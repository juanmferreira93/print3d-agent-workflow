---
name: slice
description: Set up how a part prints on the user's printer — orientation, supports, adhesion, process and filament overrides on their own OrcaSlicer/Creality Print profiles — and slice it with the OrcaSlicer CLI when available, reporting print time and grams. Use when a model is ready to print or the user asks for print settings.
argument-hint: <slug | path to .stl/.3mf> [--material pla|petg] [--quality draft|standard|fine]
---

# /slice — model → print setup (+ G-code)

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md` and follow it. `$S` is
`${CLAUDE_PLUGIN_ROOT}/scripts`.

## 1. Part

- A slug → `<part>` = `bash "$S/part.sh" <slug>`. It needs meshes in
  `out/` (a built model or a `-fixed.stl`); none → say to run `/design`,
  `/fix` or `/improve` first and stop.
- A file → new part folder from its name, register it, then build the
  mesh into `out/` without changing it:
  `"$S/py" "$S/repair.py" <part>/source/<name> <part>/out/<slug>.stl` (it
  only cleans what is harmless) and render it.
- If `check_docs.py <part> verdict` prints `changes-requested`, warn that the model has open
  findings and ask whether to set up the print anyway.

Material: `--material`, else the spec's, else the workshop default.

## 2. Setup and slice

Spawn `print-engineer`, description `[SLICE] Setup — <slug>`:
"Mode: setup. Set up the print of the part in `<part>` with material `<m>`,
quality `<q or 'as the spec needs'>`, and slice it. Workshop: `<ws>`."

Then `check_docs.py <part> setup`; re-spawn once on lines.

## 3. Report

From `print-setup.md` and `out/slice/stats.json`: orientation; supports,
always stated, never implied: "no supports", or "supports at …" with each
place from `## Supports and adhesion` and what it will mark; the settings
changed and why (one line each), risks, and — when it sliced —
print time, grams and the file `out/slice/<slug>.gcode.3mf` ("open it in
Creality Print/Orca to check, then send it to the printer").

When the slicer did not run (exit 3), say why in one line (no CLI, or which
profiles are missing in `<ws>/profiles/`), and give the settings to apply in
the GUI by hand. Then: "When you slice it, `/quote <slug> <gcode>` prices it."

Next step when sliced: "`/quote <slug>`".
