# Changelog

## 0.1.0 — 2026-12-14

- First version of `print3d-workflow`, modelled on `dev-workflow`.
- Agents: `part-analyst`, `cad-modeler`, `mesh-doctor`, `print-engineer`,
  `printability-reviewer`.
- Skills: `/design`, `/fix`, `/improve`, `/slice`, `/quote`, `/diagnose`,
  `/calibrate`, `/print`, `/status`.
- Hooks: `part-guard` (originals read-only, no hand-written meshes),
  `validate-model` (build + checks on every `model.py` write),
  `render-on-stop` (re-render changed parts).
- Scripts: build, check (watertight, bed fit and contact, overhang regions,
  wall thickness, spec Checks), render (six views, sections with loop
  diameters), repair, slice (OrcaSlicer CLI + overrides), gcode_stats, quote
  (tariff bands, best start time), check_docs.
- Workshop templates: Ender-3 V3, PLA, PETG, tolerances, costs (no prices
  shipped); tolerance-gauge model for `/calibrate`.
- Evals: triggering, part-guard, design gate, fix.
