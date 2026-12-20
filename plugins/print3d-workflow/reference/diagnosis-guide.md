# Diagnosing a failed print

For the print-engineer in `/diagnose`. Look at the photo first, name what you
*see* (symptom), then rank causes by how well they explain *all* of it. One
change at a time: the user prints again and tells you.

Settings below are OrcaSlicer key names (`slicer.md`).

| Symptom (what you see) | Most likely causes, in order | Change to try first |
|---|---|---|
| First layer not sticking, corners lifting | Z offset too high; dirty PEI (finger grease); bed too cold; too fast | Clean PEI with IPA/dish soap; re-run auto Z-offset; `initial_layer_speed` down; brim |
| Elephant's foot (flared bottom) | First layer squished; bed too hot | Raise Z offset slightly; `elefant_foot_compensation` 0.1–0.2; chamfer the model's bottom edge |
| Stringing / hairs between parts | Temperature high; wet filament (PETG!); retraction short | Temperature −5 °C; dry the filament; `retraction_length` +0.2 mm |
| Blobs and zits on the surface | Seam; pressure advance off; wet filament | `seam_position` back/aligned; calibrate pressure advance; dry |
| Layer shift (whole part steps sideways) | Nozzle hit a curled overhang; loose belt; too fast/acceleration | Fix the curling first (cooling); check belts; lower accelerations |
| Gaps in walls, weak/under-extruded | Partial clog; flow too high for temp; tangled spool | Temperature +5 °C or slower; flow calibration; check spool path |
| Over-extrusion, rough top | Flow ratio high | Flow calibration; `filament_flow_ratio` −2 % |
| Droopy overhangs, curled edges | Not enough cooling; overhang > 45° | Fan up (PLA 100 %); slower overhangs; supports; chamfer in model |
| Bridges sagging | Bridge too long; cooling | `bridge_speed` down, fan 100 %; add support or a rib in the model |
| Warping (PETG, big flat parts) | Bed adhesion; drafts | Brim; glue stick; avoid drafts; bed temp per filament profile |
| Layers splitting / cracking | Too cold; too much cooling (PETG) | Temperature +5–10 °C; fan down for PETG |
| Pillowing / holes on top surface | Too few top layers; low infill under it | `top_shell_layers` +2; more infill |
| Ringing / ghosting near corners | Input shaping off or stale; too fast | Re-run input shaping (G-sensor); lower outer wall speed/accel |
| Zits/scars where supports touched | Support Z distance too small | `support_top_z_distance` 0.2; tree supports; reorient |
| Spaghetti / print detached mid-way | Adhesion lost; part tipped (tall-thin) | Brim; reorient; add a helper base in the model |
| Curved wall with gaps, see-through or crumbly on one side | Wall narrower than 2 lines there (curves drawn from two non-concentric arcs, a taper); single-bead walls | Model: `/improve` to a constant thickness ≥ `min_wall_mm` (check.py `thin-layer-wall`); meanwhile the variable-width wall generator if the preset has it |
| Rough band on a curved face: dragged strands, blobs, a diagonal hatch, small nubs | The curve overhangs in that orientation: strands droop and the nozzle drags them, or it rested on supports (the interface pattern and leftover nubs) | Model: `/improve` to lay the curve on the bed (check.py `orientation` names the side); otherwise limit its lean to 45°. Meanwhile: tree supports with `support_top_z_distance` 0.2 and interface layers, fan 100 %, slower overhangs |
| Curve droops, ragged or curled underneath | It leans past 45° near its end; or it starts in mid-air (`island`) | Model: 45° chamfer below the curve, a ramp under the island, or turn the part over; meanwhile supports, fan 100 %, slower overhangs |
| Rounded bottom edge curled up, first layers lifted at the edge | Fillet on the bed edge (`bed-edge-overhang`) | Model: 45° chamfer instead; meanwhile a brim |
| Tall curved wall wavy or cracked higher up | Thin free-standing wall wobbling under the nozzle | Model: thicker wall, ribs or a rim; meanwhile slower outer walls |
| Holes too small, parts don't fit | Normal FDM shrink in holes; no calibrated tolerances | `/calibrate`; add `vertical_hole_extra_d`; X-Y hole compensation |

Model problems are not slicer problems: if the photo shows a thin wall that
broke, an overhang the model could avoid, or a fit that was designed at
nominal, say so and send it back to `/improve` rather than tuning the slicer.
When there is a part folder, run `check.py` on its STL with `--part`: its
`thin-layer-wall`, `island` and `bed-edge-overhang` lines give the height
and position to compare with the photo.

Never claim a cause the photo cannot show (e.g. "your belt is loose") as
certain; say what to check to confirm it.
