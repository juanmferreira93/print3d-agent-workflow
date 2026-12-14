---
description: /design must stop after the spec when a fit dimension is unknown — the desk thickness of a clamp — writing spec.md with a blocking question and no model.
expected_outcome: parts/<slug>/spec.md exists with a blocking question about the desk/board thickness; no model.py; the cad-modeler is never spawned; the reply asks for the measurement.
tags: [gate, design]
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/print3d-workflow:design un soporte para colgar dos auriculares debajo del escritorio, que se agarre al borde de la tabla sin tornillos. En PLA.
