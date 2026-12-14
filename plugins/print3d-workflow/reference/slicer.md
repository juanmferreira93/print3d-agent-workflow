# Slicer

`scripts/slice.py` drives **OrcaSlicer's command line**. Creality Print 5+
is built on OrcaSlicer and uses the same JSON preset format, so presets
exported from either work; the CLI binary is OrcaSlicer's.

## Profiles

The workshop holds the user's base presets, never modified by the plugin:

```
~/.print3d-workflow/profiles/
  machine.json          printer (Ender-3 V3, 0.4 nozzle)
  process.json          base process (e.g. 0.20 mm standard)
  filament-pla.json     one per material
  filament-petg.json
```

The CLI needs **complete** presets. A user preset saved from the GUI often
holds only the changed keys plus `"inherits": "<system preset>"`; if slicing
fails with a preset/inherits error, produce a flat preset by loading the
user's own sliced project and exporting its effective settings:

```
orca-slicer --export-settings settings.json my-configured-project.3mf
```

then split it into machine/process/filament files, or ask the user to export
each preset from the GUI. Do not invent a base profile from memory.

## Per-part overrides

`parts/<slug>/print-setup.json`, written by the print-engineer:

```json
{
  "process": {
    "layer_height": 0.16,
    "wall_loops": 4,
    "top_shell_layers": 5,
    "bottom_shell_layers": 4,
    "sparse_infill_density": "20%",
    "sparse_infill_pattern": "gyroid",
    "enable_support": 1,
    "support_type": "tree(auto)",
    "support_threshold_angle": 45,
    "brim_type": "outer_only",
    "brim_width": 5,
    "seam_position": "back",
    "outer_wall_speed": 120
  },
  "filament": {
    "nozzle_temperature": 215,
    "hot_plate_temp": 60
  }
}
```

Key names are OrcaSlicer's (`layer_height`, `wall_loops`, …), the ones in
its preset JSON. Before writing a key, grep the user's base preset for it:
a key the base profile does not have is probably misspelt or from another
version — say so instead of guessing. `slice.py` keeps each value's type as
the base has it (Orca stores most as strings, per-extruder filament values as
lists).

## Command

```
orca-slicer --slice 0 --arrange 1 \
  --load-settings "machine.json;process.json" \
  --load-filaments filament.json \
  --outputdir out/slice --export-3mf out/slice/<slug>.gcode.3mf  model.stl
```

Machine before process in `--load-settings`. `--slice 0` slices all plates.
The CLI changes between releases; when a flag is rejected, set
`PRINT3D_SLICE_CMD` (see `slice.py`) rather than editing the script per
machine, and record what worked in the README.

## Without the CLI

Slicing in the GUI is fine. Export the G-code (or the sliced 3MF), then
`/quote <file>` reads time and grams from it; or pass the numbers the GUI
shows (`--hours`, `--grams`).
