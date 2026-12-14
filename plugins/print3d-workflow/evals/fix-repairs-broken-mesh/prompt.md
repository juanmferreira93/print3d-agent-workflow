---
description: /fix repairs an open, partly inverted mesh exported in inches into a closed 40 × 20 × 10 mm solid in out/, logs it, and leaves the user's file and the registered original untouched. Needs the plugin's Python environment (scripts/setup.sh) on the machine — run it locally.
expected_outcome: parts/bloque/out/bloque-fixed.stl exists; repair-log.md names the missing face, the flipped winding and the inch scale assumption; bloque.stl is unchanged.
tags: [fix, full-stage]
plugins: ["../.."]
runs: 1
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/print3d-workflow:fix bloque.stl — en el slicer sale chiquitito y dice que tiene errores
