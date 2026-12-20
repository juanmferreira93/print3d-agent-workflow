---
name: design
description: Design a new 3D-printable part from a description, photos and measurements — spec, parametric build123d model, automatic checks and renders, independent printability review. Stops on blocking questions (unmeasured fits). Outputs STL/3MF for slicing and STEP for Fusion 360. Use when the user wants a new part modelled.
argument-hint: <what the part is, measurements, photos> [--auto] [--material pla|petg]
---

# /design — request → reviewed, printable model

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md` and
`${CLAUDE_PLUGIN_ROOT}/reference/part-folder.md` and follow them. `$S` is
`${CLAUDE_PLUGIN_ROOT}/scripts`.

## Flags

- `--auto` — do not stop on blocking questions: record the analyst's
  defaults as `**Answer:** (default, --auto) …` and continue. List every
  assumed answer in the report.
- `--material <m>` — pass it to the analyst as the user's choice.

## 1. Capture

Empty `$ARGUMENTS` and no attachment → ask what part they need (what it
holds, where it mounts, measurements) and stop. Otherwise do skill-common
steps 1–3: environment, part folder, `request.md`, register every attached
file.

## 2. Spec

Spawn `part-analyst`, description `[DESIGN] Spec — <slug>`:
"Write the spec for the part in `<part>` (request.md, source/). Workshop: `<ws>`."
Then `check_docs.py <part> spec`.

Gate: `"$S/py" "$S/check_docs.py" <part> blocking` (skill-common §5) — it
reads the `[blocking]` / `[non-blocking]` markers, whatever the language of
the spec:

- Exit 1 (it printed blocking questions) and not `--auto` → stop. Show those
  questions from `spec.md` verbatim with each default (AskUserQuestion when
  available, first option "use the defaults"). If the user answers in this
  turn, record the answers (skill-common §5) and continue; otherwise end
  with: "Answer them (or say 'defaults') and I'll model it."
- Exit 0, or `--auto` → record answers/defaults, set `status=approved`,
  continue.
- Exit 2 → the questions are not marked: re-spawn the analyst once with its
  stderr lines.

## 3. Model

Spawn `cad-modeler`, description `[DESIGN] Model — <slug>`:
"Model the part in `<part>` from its approved spec.md. Workshop: `<ws>`."

Then `check_docs.py <part> model`. If it prints lines, re-spawn the modeller
once with them.

## 4. Review (and at most two fix loops)

Spawn `printability-reviewer`, description `[DESIGN] Review — <slug>`:
"Review the part in `<part>`. Workshop: `<ws>`." Then `check_docs.py <part> review`.

If `check_docs.py <part> verdict` prints `changes-requested`: archive `review.md` to
`<part>/archive/<YYYY-MM-DD>/review-<n>.md`, spawn `cad-modeler` with
"Fix the blocker and major findings in `<archived review path>` for the part
in `<part>`; nothing else", then the reviewer again with "Delta review: the
previous review is `<archived path>`; check those findings first". At most
two loops. A finding that needs the user (a contradiction in the spec, a
measurement) stops the loop: ask.

## 5. Report

Follow skill-common §6. Include the verdict, the measured critical
dimensions (from review.md **Checked**), whether it needs supports — "no
supports", or each place from `supports_needed` in `out/check.json` (height,
position) as the spec declared them — the exported files
(`out/<slug>.stl`, `.3mf`, `.step` — "the .step opens in Fusion 360"), and
the next step: "`/slice <slug>` to set up the print, `/improve <slug> …`
to change it, or `/publish <slug>` for the Creality Cloud post." Do not
slice or publish automatically.
