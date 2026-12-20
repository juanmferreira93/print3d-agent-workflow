# What every skill does first

Skills orchestrate: they resolve folders, register originals, spawn agents,
run the verifying scripts and report. They do not model, repair or review
inline. Keep your own context light: read the agents' documents, not their
transcripts.

`$S` below is `${CLAUDE_PLUGIN_ROOT}/scripts`. Run Python scripts as
`"$S/py" "$S/<script>.py" …` — never with a bare `python3`, which lacks the
libraries.

## 1. Environment

1. `bash "$S/workshop.sh"` → prints the workshop folder `<ws>` (creates it from
   templates the first time; lines on stderr say what it seeded — mention
   them once: the user should fill in `costs.yaml` and export slicer
   profiles, but nothing blocks on that except `/quote` and `/slice`).
   **Exit 4** means it cannot write `~/.print3d-workflow`: almost always
   Claude Code's Bash sandbox, which lets commands write only in the
   project and a temporary folder. Show the user its stderr verbatim — it
   gives the three ways out (add the folder to `sandbox.filesystem.allowWrite`
   in `~/.claude/settings.json`; run `setup.sh` once in a terminal, outside
   the sandbox; or set `PRINT3D_HOME` inside the project) — and stop until
   one is done. Do not retry it unsandboxed on your own.
2. `"$S/py" -c "import build123d, trimesh"` — exit 3 means there is no
   Python environment yet. Tell the user in one line that you are creating it
   in `<ws>/venv` (a few minutes, once), run `bash "$S/setup.sh"`, and
   continue. `setup.sh` finds a Python 3.10–3.13 by itself (python3,
   python3.13 … python3.10, then mise, uv or pyenv); when there is none it
   prints the install commands — pass them on. If setup fails (no network,
   no compatible Python, exit 4 as above), show its last lines
   and keep going with what needs no Python — the spec stage, a diagnosis
   from photos — but stop before any build, check, repair, render or slice,
   saying that `setup.sh` must succeed first.

## 2. Part folder

- Derive a slug from the request (part-folder.md: lowercase, dashes, ≤ 40
  chars, Spanish words fine: `soporte-monitor-izq`). An existing part named
  in `$ARGUMENTS` (`/slice soporte-monitor-izq`) is used as is.
- `bash "$S/part.sh" <slug>` → prints the absolute `<part>`. Pass that exact
  path to every agent. If it warns on stderr that it is creating the part in
  the current folder, tell the user where in one line (and that
  `PRINT3D_PARTS_DIR` or `parts_dir:` in `<ws>/config.yaml` chooses another).
- If `<part>` already has reviewed documents, follow part-folder.md
  **Re-running**: ask before replacing; archive first.
- Write `<part>/request.md` with the user's words verbatim (and the list of
  attached files). Never paraphrase it.

## 3. Originals

Every file the user gave (STL, 3MF, OBJ, STEP, photos, drawings) is
registered, never used in place:

```
bash "$S/register.sh" <file> <part>      # prints <part>/source/<name>, read-only
```

A file the user attached to the chat is wherever the session put it; a file
on their computer they named by path is read from there. If you cannot find a
file the user mentioned, ask for it — never model from a guess of it.

## 4. Agents

Spawn with the `description` `[<STAGE>] <Role> — <slug>`, e.g.
`[DESIGN] Spec — soporte-monitor-izq`. Every prompt includes `<part>` and
`<ws>` as absolute paths.

After an agent returns, verify its output with
`"$S/py" "$S/check_docs.py" <part> <stage>`. Every line it prints is
something required that is missing: re-spawn that agent once with the lines
verbatim. If lines remain, continue but say which.

## 5. Gates

Stages end at a human gate unless the skill says otherwise (`/print --auto`
is the exception). A blocking open question in `spec.md` always stops the
modelling until the user answers it or accepts the default — a wrong fit
dimension costs a reprint.

Never decide a gate by reading the document yourself — the text is in the
user's language; the markers are not (part-folder.md, "Markers"):

- `"$S/py" "$S/check_docs.py" <part> blocking` — prints each blocking
  question that has no `**Answer:**` yet. Exit 1: stop and ask them. Exit 0:
  none pending. Exit 2: the questions are not marked — re-spawn the analyst
  with the stderr lines.
- `"$S/py" "$S/check_docs.py" <part> verdict` — prints `approved` or
  `changes-requested`.

To record answers: under each question in `spec.md`, add
`**Answer:** <answer>` (or `**Answer:** (default) <default>`), then set the
header to `status=approved`. `blocking` must then exit 0.

## 6. Reporting

End with: what was produced (files as absolute paths, the views PNG first),
the check line per body, whether it needs supports — "no supports", or each
place in `supports_needed` (`out/check.json`: height and position), never
left implied — open warnings, and the next command. Show the views
PNG to the user if your interface can display images (Read it to look at it
yourself before describing it). Keep it short.

## Git

Read-only for every agent and for you unless the user asks: never commit,
push or tag on your own.
