# Part folder

Every part lives in its own folder under the parts folder. Skills resolve it
with `scripts/part.sh <slug>` and pass the **absolute** path to agents;
agents never guess it. The parts folder is the first that is set of:
`PRINT3D_PARTS_DIR`; `parts_dir:` in the workshop's `config.yaml` (one folder
for every project); `$CLAUDE_PROJECT_DIR/parts` (hooks have it, Bash tool
commands do not); the current folder's `parts/`, with a warning on stderr
saying where the part is being created. Hooks and scripts follow the same
order, so the guard always protects the folder the parts are in.

```
parts/<slug>/
  request.md        the user's request, verbatim (skills write it)
  source/           originals: STL/3MF/STEP/photos the user gave. READ-ONLY —
                    copied in by scripts/register.sh; the files and the
                    folder itself are chmod a-w (only register.sh unlocks
                    it, for the copy); guarded by hooks/part-guard.sh.
                    Never edited, moved, overwritten or added to — renders
                    of an original go to out/renders/.
  spec.md           part-analyst: what the part must do and measure
  model.py          cad-modeler: the parametric model (model-contract.md)
  repair-log.md     mesh-doctor: what was wrong with a mesh and what was done
  review.md         printability-reviewer: verdict and findings
  print-setup.md    print-engineer: orientation, supports, process, filament
  print-setup.json  print-engineer: slicer overrides ({"process": {}, "filament": {}})
  quote.md          /quote
  publish.md        listing-writer: the Creality Cloud post (/publish)
  photos/           the user's real photos of the printed part (for the post)
  render/props.py   optional scene dressing for the Blender cover (add_props(ctx))
  diagnosis/        /diagnose: <YYYY-MM-DD>-<n>.md per failed print
  archive/<date>/   earlier versions of reviewed documents (never deleted)
  out/              everything generated — safe to delete and rebuild:
    <slug>[-<body>].stl / .3mf / .step
    <slug>-fixed.stl   (a repaired mesh)
    check.json         check results per body
    renders/           *-views.png, *-section-*.png
    slice/             merged profiles, <slug>.gcode.3mf, stats.json
    publish/photos/    studio renders for the post (photos.py)
    publish/cover/     Blender covers: web-cover / app-cover .png (16-bit) → .jpg (postfx.py)
    publish/creality-cloud/  the upload bundle (publish.py)
```

## Slug

Lowercase ascii, digits and dashes, from the request: `soporte-monitor-izq`,
`tapa-caja-router`. `part.sh` refuses anything else. If the folder exists,
the user is iterating on that part: reuse it (see Re-running).

## Header

Every document an agent writes starts with exactly one line:

```
<!-- print3d: stage=<spec|review|setup|repair|diagnosis|publish> status=<draft|approved|changes-requested|done|published> updated=YYYY-MM-DD -->
```

`scripts/check_docs.py` requires it. `status=approved` on `spec.md` means the
user answered or accepted every blocking question.

## Language

Documents are written in the language of the user's request (usually
Spanish). Section headings stay exactly as the agent prompts give them —
`check_docs.py` looks for them.

## Markers

A few words decide what a skill does next, so they are fixed tokens in
English whatever the language of the text around them. `check_docs.py`
looks for each one **only inside its own section**:

| section | marker | meaning |
|---|---|---|
| `spec.md` `## Open questions` | `[blocking]` at the end of a question | a wrong default means a reprint: modelling stops until it is answered |
| | `[non-blocking]` at the end of a question | the default is fine to go on with |
| | `none` (alone, when there are no questions) | |
| `review.md` `## Verdict` | first line `verdict: approved` | |
| | first line `verdict: changes-requested` | any blocker or major finding |
| `print-setup.md` `## Supports and adhesion` | first line `supports: none` or `supports: yes` | with yes, the lines after it say where; `check_docs.py` refuses `none` when `out/check.json` lists `supports_needed` |
| `publish.md` `## Before publishing` | `[blocking]` / `[non-blocking]` / `none` | as Open questions: a blocking item (license, origin) stops the upload |

```markdown
## Open questions

1. Espesor de la tabla del escritorio: define la apertura de la mordaza.
   Por defecto 18 mm. [blocking]
   **Answer:** 25 mm (medido con calibre)
2. Color del filamento: no cambia el modelo. Por defecto negro. [non-blocking]

## Verdict

verdict: changes-requested

El agujero del tornillo mide Ø4.6 y la spec pide un M5 pasante.
```

Skills never read these by eye: `check_docs.py <part> blocking` prints the
blocking questions still without `**Answer:**` (exit 1 if any, 0 if none;
`blocking:publish` does the same for `publish.md`),
and `check_docs.py <part> verdict` prints `approved` or `changes-requested`.
Older documents that say *blocking / bloqueante / no bloqueante*, *approved /
aprobado*, *changes requested / se piden cambios / cambios solicitados* are
still read, but agents write the markers.

## Re-running

Never overwrite a document a human reviewed (`spec.md` with
`status=approved` or any `**Answer:**`, `review.md`, a `print-setup.json` the
user edited) without asking: move it to `archive/<YYYY-MM-DD>/` first.
`out/` is always regenerable and is overwritten freely.

## Deleting a part

Only the user deletes a part folder. Because `source/` has no write
permission, `rm -rf parts/<slug>` fails on it; the user runs
`chmod -R u+w parts/<slug>/source` first. Never do this on your own.

## Names

Never name a document an agent writes so that it *starts with* `analysis`,
`report`, `summary` or `findings`: Claude Code blocks a subagent's `Write` to
those names. That is why the mesh-doctor writes `repair-log.md`.
