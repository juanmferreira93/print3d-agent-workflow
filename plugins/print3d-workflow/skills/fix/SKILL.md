---
name: fix
description: Repair an existing STL/3MF/OBJ (downloaded, scanned or exported) so it slices cleanly — holes, flipped normals, non-manifold edges, overlapping shells, debris, wrong units, off the bed — into a new file, keeping the original untouched. Use when a model has errors, looks broken in the slicer or came at the wrong scale.
argument-hint: <path to .stl/.3mf/.obj> [what is wrong]
---

# /fix — broken mesh → printable mesh

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md` and follow it. `$S` is
`${CLAUDE_PLUGIN_ROOT}/scripts`.

## 1. Capture

`$ARGUMENTS` must name a mesh file (or one is attached). None → ask for it
and stop. Slug: the file name, slugified (`soporte_v2 (1).stl` →
`soporte-v2`). Do skill-common steps 1–3; register the file (`register.sh`).
Never pass the user's own path to an agent — only `<part>/source/<name>`.

## 2. Repair

Spawn `mesh-doctor`, description `[FIX] Repair — <slug>`:
"Repair `<part>/source/<name>` for the part in `<part>`. Workshop: `<ws>`.
The user says: <their words, or 'nothing specific'>."

Then `check_docs.py <part> repair`; re-spawn once on lines.

## 3. Report

Follow skill-common §6: what was wrong, what was done, before → after
(watertight, bodies, size), the fixed file
`<part>/out/<slug>-fixed.stl`, the render, and anything in **Not fixed**.
The original is untouched (say where it is). Next step: "`/slice <slug>`",
or "`/improve <slug> …`" when Not fixed lists a design problem.

No review stage: a repair does not change the design. If the doctor had to
use `--voxel` or `--scale`, say so prominently — the user must confirm it.
