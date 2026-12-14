# Part folder

Every part lives in its own folder under the project's `parts/` (override with
`PRINT3D_PARTS_DIR`). Skills resolve it with `scripts/part.sh <slug>` and pass
the **absolute** path to agents; agents never guess it.

```
parts/<slug>/
  request.md        the user's request, verbatim (skills write it)
  source/           originals: STL/3MF/STEP/photos the user gave. READ-ONLY —
                    copied in by scripts/register.sh, chmod a-w, guarded by
                    hooks/part-guard.sh. Never edited, moved or overwritten.
  spec.md           part-analyst: what the part must do and measure
  model.py          cad-modeler: the parametric model (model-contract.md)
  repair-log.md     mesh-doctor: what was wrong with a mesh and what was done
  review.md         printability-reviewer: verdict and findings
  print-setup.md    print-engineer: orientation, supports, process, filament
  print-setup.json  print-engineer: slicer overrides ({"process": {}, "filament": {}})
  quote.md          /quote
  diagnosis/        /diagnose: <YYYY-MM-DD>-<n>.md per failed print
  archive/<date>/   earlier versions of reviewed documents (never deleted)
  out/              everything generated — safe to delete and rebuild:
    <slug>[-<body>].stl / .3mf / .step
    <slug>-fixed.stl   (a repaired mesh)
    check.json         check results per body
    renders/           *-views.png, *-section-*.png
    slice/             merged profiles, <slug>.gcode.3mf, stats.json
```

## Slug

Lowercase ascii, digits and dashes, from the request: `soporte-monitor-izq`,
`tapa-caja-router`. `part.sh` refuses anything else. If the folder exists,
the user is iterating on that part: reuse it (see Re-running).

## Header

Every document an agent writes starts with exactly one line:

```
<!-- print3d: stage=<spec|review|setup|repair|diagnosis> status=<draft|approved|changes-requested|done> updated=YYYY-MM-DD -->
```

`scripts/check_docs.py` requires it. `status=approved` on `spec.md` means the
user answered or accepted every blocking question.

## Language

Documents are written in the language of the user's request (usually
Spanish). Section headings stay exactly as the agent prompts give them —
`check_docs.py` looks for them.

## Re-running

Never overwrite a document a human reviewed (`spec.md` with
`status=approved` or any `**Answer:**`, `review.md`, a `print-setup.json` the
user edited) without asking: move it to `archive/<YYYY-MM-DD>/` first.
`out/` is always regenerable and is overwritten freely.

## Names

Never name a document an agent writes so that it *starts with* `analysis`,
`report`, `summary` or `findings`: Claude Code blocks a subagent's `Write` to
those names. That is why the mesh-doctor writes `repair-log.md`.
