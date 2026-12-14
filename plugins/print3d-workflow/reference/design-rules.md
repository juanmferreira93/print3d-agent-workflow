# FDM design rules

What the part-analyst plans for, the cad-modeler builds to, and the
printability-reviewer checks against. Numbers assume a 0.4 mm nozzle and
0.2 mm layers; scale with `nozzle_mm` from the printer profile. The user's
calibrated `tolerances.yaml` overrides every default here.

## Orientation first

Decide the print orientation before modelling — it decides everything else.

- **Strength**: layers are the weak plane. A part loaded in bending or
  tension must have its layers *across* the load, not along it (a hook printed
  standing up snaps at the layer line; printed lying flat it does not).
- **Flat face down**: the largest flat face on the bed; no supports under it.
- **Accuracy**: XY is more accurate than Z; round holes come out round only
  when their axis is vertical.
- **Surface**: the top surface and the bed side look best; supports scar
  whatever they touch. Put cosmetic faces up or on the bed.
- **Bed size**: Ender-3 V3 is 220 × 220 × 250 mm; leave the profile's margin.
  Too big → split with alignment pins/dovetails, or reorient diagonally.

## Overhangs and bridges

- Up to **45°** from vertical prints without supports. Steeper needs
  supports, a chamfer, or a different orientation.
- Replace downward-facing fillets with **45° chamfers** (a fillet on a
  ceiling edge is an overhang that ends horizontal).
- **Bridges** (horizontal spans supported at both ends) work up to ~20–30 mm
  in PLA, less in PETG. Long bridges sag; add a rib or split the span.
- **Horizontal holes**: teardrop shape (45° roof) or a flat-topped "D", or
  accept supports inside them. Small ones (< 6 mm) usually bridge fine.
- **Sacrificial layer**: a counterbore printed upside down (hole on top of a
  larger pocket) needs a 0.2 mm membrane bridge, drilled out after.

## Walls and features

- Minimum wall: **2 lines (0.8 mm)**; structural walls ≥ 1.6–2.4 mm (4–6
  lines). Walls between 1 and 2 line widths print with gaps.
- Wall thickness in multiples of the line width (0.42–0.45 mm) avoids gap fill.
- Vertical pins: ≥ 3 mm diameter, or they wobble and bend.
- Text: ≥ 0.6 mm relief, ≥ 5 mm tall for legible engraving on top faces;
  vertical text ≥ 8 mm, bold fonts.
- Snap-fit cantilevers: flex *along* the layers, strain ≤ ~2 % for PLA,
  PETG tolerates more; add a root fillet.
- Living hinges: PETG or TPU only, never PLA.

## Fits and holes

Use `tolerances.yaml` — it is per printer and material.

- Mating parts: clearance per side from `clearance.{press_fit|snug|sliding|loose}`.
- Vertical holes print **smaller**: add `holes.vertical_hole_extra_d`.
- Screws: through hole = d + `screws.clearance_extra_d`; self-tapping into
  plastic = d × `screws.self_tap_factor`; prefer heat-set inserts for
  anything assembled more than a few times.
- Nut traps: hexagon across flats + clearance, oriented with a flat side up
  so the roof bridges.
- Never design two parts at exact nominal size to fit together.

## Bed adhesion and warping

- Chamfer the bottom edge 0.4–0.6 mm against **elephant's foot**.
- Small footprint or tall/thin: brim; mouse ears on sharp corners.
- PETG on smooth PEI: release agent (glue stick); it can rip the sheet.
- Large flat PLA parts rarely warp on a heated PEI bed; PETG slightly more.

## Material choice

| need | PLA | PETG |
|---|---|---|
| dimensional accuracy, fine detail, stiffness | ✔ | ~ |
| heat (car interior, near a motor, outdoors in sun) | ✗ softens ~55 °C | ✔ ~75 °C |
| impact, some flex, snap-fits | ~ brittle | ✔ |
| outdoor / UV / moisture | ✗ | ✔ |
| long bridges, sharp overhangs | ✔ | ~ sags, strings |

## Strength settings (for the print-engineer)

Strength comes from **walls**, not infill: 4–6 walls and 15–25 % gyroid beat
2 walls and 60 % infill. Holes and screw bosses want extra walls around them.
Layer height ≤ 0.2 mm for strength across layers; thicker layers bond worse.
