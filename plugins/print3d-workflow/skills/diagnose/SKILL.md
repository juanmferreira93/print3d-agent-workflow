---
name: diagnose
description: Diagnose a failed or ugly 3D print from photos — stringing, warping, layer shifts, under-extrusion, sagging overhangs, poor fits — with ranked causes and one-at-a-time slicer or model changes. Use when the user shows a print that came out wrong and asks why.
argument-hint: <photos> [slug] [what happened]
---

# /diagnose — photo of a print → causes and changes

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md` and follow it. `$S` is
`${CLAUDE_PLUGIN_ROOT}/scripts`.

## 1. Capture

No photo → ask for one or two (the failure up close, and the whole part with
something for scale) and stop. A photo is the evidence; do not diagnose from
a description alone unless the user insists, and then say it is a guess.

- With a slug: `<part>` = `bash "$S/part.sh" <slug>`; register the photos
  into it; the output is `<part>/diagnosis/<YYYY-MM-DD>-<n>.md`.
- Without: output `<ws>/diagnoses/<YYYY-MM-DD>-<n>.md` (create the folder);
  the photos are referenced where they are.

Ask nothing else up front: material, settings and what happened are useful
but the print-engineer works with what is there and says what it would need.

## 2. Diagnose

Spawn `print-engineer`, description `[DIAGNOSE] <slug or 'print'>`:
"Mode: diagnose. Photos: <paths>. User says: <their words>. Part folder:
`<part>` (or 'none'). Write `<output path>`. Workshop: `<ws>`."

Then `check_docs.py <part or any dir> diagnosis:<output path>`; re-spawn
once on lines.

## 3. Report

The most likely cause and the first change to try (setting and value), the
next ones in order, and how to tell whether it worked. If the document
proposes changes to `<part>/print-setup.json`, ask: "Apply these to the
part's print setup?" — on yes, edit the JSON (Edit) and say `/slice <slug>`
re-slices it. Model changes → `/improve <slug> …`.
