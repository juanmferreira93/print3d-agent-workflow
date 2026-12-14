---
name: improve
description: Change an existing part — one this workflow designed (by slug) or someone else's STL/3MF/STEP — to make it stronger, fit something else, fix a printability problem, add holes/chamfers/text, split it for the bed or re-dimension it; spec of the change, model, checks, review. Use when the user wants to modify or remix a model.
argument-hint: <slug | path to .stl/.3mf/.step> <what to change> [--auto]
---

# /improve — existing part + change → reviewed model

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md` and
`${CLAUDE_PLUGIN_ROOT}/reference/part-folder.md` and follow them. `$S` is
`${CLAUDE_PLUGIN_ROOT}/scripts`.

## 1. Capture

From `$ARGUMENTS`: the part (an existing slug under `parts/`, or a file) and
the change. Missing either → ask and stop.

- **Existing slug with model.py** → the change is an edit of that model.
  Archive `spec.md`, `review.md` (and `print-setup.*` if present) to
  `<part>/archive/<YYYY-MM-DD>/` before anything rewrites them; keep
  `model.py` in place (the modeller edits it; copy it to the archive too).
- **A file** → new part folder (slug from the file name, or the existing
  `/fix` folder if the user fixed it before), register the file. For an STL
  the model edits the mesh with booleans; for a STEP it imports the CAD
  (model-contract.md, "Editing an existing mesh").
- **Parametric change only** ("make it 10 mm longer") on a slug whose
  `model.py` has that parameter → no agents: run
  `"$S/py" "$S/build.py" <part> --set <name>=<value> --render`, show the
  result, and ask whether to make it the new default (then edit `PARAMS`
  yourself with Edit and rebuild). Done.

Append the change to `<part>/request.md` under `## Change <YYYY-MM-DD>`.

## 2. Spec of the change

Spawn `part-analyst`, description `[IMPROVE] Spec — <slug>`:
"Write the spec for this change to the part in `<part>`: the latest
`## Change` in request.md, applied to the existing model/original in the
folder (look at it: renders, check.py). The archived spec, if any, is
`<path>`: keep what still holds. Workshop: `<ws>`."

Then `check_docs.py <part> spec`, and the blocking-question gate exactly as
`/design` step 2: `check_docs.py <part> blocking`, never your own reading of
the spec (`--auto` takes the defaults).

## 3. Model, review, loops, report

Exactly `/design` steps 3–5, with stage label `[IMPROVE]` and the modeller
prompt "Change the model in `<part>` to meet its approved spec.md (start from
the existing model.py, or from the original in source/)." In the report, add
a before → after line (size, volume, what changed).
