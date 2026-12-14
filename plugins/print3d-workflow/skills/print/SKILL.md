---
name: print
description: Run the whole 3D-print workflow from one request — design a new part, fix a broken mesh or improve an existing one, review it, set up and slice the print, price it, and prepare the Creality Cloud post (photos, listing, upload bundle). Pauses only for blocking questions and once before slicing; with --auto it never pauses. Use when the user wants a part carried from idea or file to ready-to-print.
argument-hint: <description | file | slug + change> [--auto] [--material pla|petg] [--qty N] [--no-quote] [--no-publish]
---

# /print — request → reviewed model → print setup → presupuesto → post

You chain the stage skills; **follow their files exactly** — this skill only
decides which ones run and when to pause. Read now:

- `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/design/SKILL.md`, `fix/SKILL.md`,
  `improve/SKILL.md`, `slice/SKILL.md`, `quote/SKILL.md`, `publish/SKILL.md`

## Flags

- `--auto` — never pause: blocking questions (those `check_docs.py <part>
  blocking` prints) take the analyst's defaults (recorded as
  `(default, --auto)`), no confirmation before slicing. Listed
  in the final report. It does not lift the review: a model the reviewer
  still rejects after the loops is not sliced.
- `--material`, `--qty` — passed to the stages.
- `--no-quote` — no presupuesto.
- `--no-publish` — no Creality Cloud post at the end.

## Route

- A mesh file and words like "arreglar", "fix", "tiene errores", or nothing
  but the file → **fix** stage.
- A file or an existing slug plus a change → **improve** stage.
- A description → **design** stage.
- Unclear (a file with no word about what to do) → ask in one question:
  repair it as is, or change it (and how)?

Tell the user in one line the route and the mode.

## Stages

1. Run the chosen stage's skill steps up to (not including) its report.
   For **fix**, then also run the `printability-reviewer` once
   (`[PRINT] Review — <slug>`) on the fixed mesh: a repaired Thingiverse
   part can still be unprintable as designed.
2. If `check_docs.py <part> verdict` prints `changes-requested` after the
   loops: stop, report
   the findings, suggest `/improve`. Do not slice a rejected part.
3. Unless `--auto`: show the views PNG, the measured critical dimensions and
   the verdict, and ask "Set up the print now?" (yes / stop here).
4. `/slice` steps 1–2.
5. Unless `--no-quote`: if it sliced, `/quote` with its G-code and `--qty`.
   If it did not slice, skip and say `/quote` needs the slicer's numbers.
6. Unless `--no-publish`: `/publish` steps 1–5 (photos of the final model,
   listing, decisions, bundle). With `--auto`, a `[blocking]` decision
   (license, origin) is not assumed: leave it pending and list it. Never
   the `--upload` step: putting it online needs the user's browser and
   their yes.

## Report

One block: route and mode; assumed answers (`--auto`); the part folder; the
model files (`.stl`, `.step`); verdict and measured dimensions; print setup in
three lines (orientation, supports, key settings); time and grams; the price
per unit (or what is missing from costs.yaml); when to start it; the cover
photo, the post's title and the bundle folder, with what is pending before
publishing and "`/publish <slug> --upload` with a browser to put it
online". Nothing is sent to the printer and nothing is published.
