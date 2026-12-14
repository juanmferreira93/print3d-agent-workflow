---
name: calibrate
description: Calibrate fit tolerances for the user's printer and material — prints a tolerance gauge (round holes and square slots at increasing clearances with a peg and a key), then records which clearances gave press, snug, sliding and loose fits into the workshop tolerances.yaml that every model uses. Use when fits come out too tight/loose, or before designing parts that must fit together.
argument-hint: [pla|petg] | record <results>
---

# /calibrate — tolerance gauge → tolerances.yaml

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md` §1 (environment).
`$S` is `${CLAUDE_PLUGIN_ROOT}/scripts`. No agents.

## Generate (default)

1. Material: `$ARGUMENTS` or the workshop default. `<part>` =
   `bash "$S/part.sh" tolerance-gauge-<material>`.
2. If `<part>/model.py` does not exist, copy
   `${CLAUDE_PLUGIN_ROOT}/templates/parts/tolerance-gauge/model.py` into it
   (`cp`, it is a template, not an original).
3. `"$S/py" "$S/build.py" <part> --render` and look at the views.
4. Tell the user: print `out/tolerance-gauge-<material>-plate.stl` and
   `-peg.stl` together, flat, in `<material>`, with their normal profile (no
   special settings — the point is to measure normal prints). Then try the
   round peg in each round hole and the square key in each slot, and tell
   you, for each kind of fit, the **smallest number engraved** that gives it:
   - press fit: goes in with force and stays;
   - snug: goes in by hand, no play;
   - sliding: slides/turns freely;
   - loose: visible play.
   Numbers are hundredths of a mm per side (15 = 0.15 mm).
   End with: "`/calibrate record …` with what you found."

## Record

`$ARGUMENTS` starts with `record` (or the user answers the questions above):

1. Parse the four fits for round holes and, if given, for slots. If only some
   are given, record those and keep the rest.
2. Read `<ws>/tolerances.yaml`, copy it to
   `<ws>/tolerances.<YYYY-MM-DD>.bak.yaml`, then Edit it:
   `clearance.*` from the slot results (vertical walls) when given, else from
   the holes; `holes.vertical_hole_extra_d` = 2 × (hole clearance −
   slot clearance) for the snug fit, when both were measured and the
   difference is positive (round holes shrink more than straight walls);
   `calibrated: true`, `calibrated_on: <today>`, `material: <m>`.
3. Show the before → after values. Mention that existing models pick the new
   values up only when rebuilt (`/improve <slug>` or `build.py`), and only if
   they took their clearances from tolerances.yaml.
