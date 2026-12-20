# Changelog

## 0.4.0 — 2026-12-19

- Function and printability come before looks: `design-rules.md` opens with
  the order (works, prints, then looks) and a new **Curved walls** section
  (constant thickness by offsetting one surface, no knife edges, lean ≤ 45°,
  no curve starting in mid-air, chamfer instead of fillet on the bed, tall
  thin walls tied with ribs). The analyst, modeller, reviewer and print
  engineer follow it; for the reviewer, a printability risk kept for looks
  is at least major.
- `check.py` cuts the part layer by layer, as the slicer does. It reports
  wall stretches narrower than one line (`thin-line`) or than `min_wall_mm`
  (`thin-layer-wall`). Both are ERRORs when the stretch is taller than 2 mm;
  shorter ones (text, a chamfer's lip) are one WARN, `thin-detail`. It also
  reports pieces that start in mid-air (`island`, an ERROR when the spec
  allows no overhang), each with its height and position. The layer height
  comes from `print-setup.json`, 0.2 mm otherwise. Overhang regions now give
  their steepest angle. A rounded or undercut edge on the bed is a WARN,
  `bed-edge-overhang`. A 45° chamfer is no longer counted as an overhang.
- `check.py` compares the six sides a part can lie on (`orientations` in
  `check.json`). It warns (`orientation`) when another side avoids most of
  the overhang, e.g. a bracket that bends forward printed standing, whose
  bend came out dragged and scarred by supports. The modeller reorients
  unless the layers would then run along the load. The reviewer makes an
  unanswered one a major finding, and the print engineer recommends
  `/improve` before adding supports.
- Supports are allowed, but they must be declared. A sloped or curved
  underside leaning past 50° and climbing more than 3 mm
  (`sloped-overhang`), or a piece that starts in mid-air (`island`), is an
  ERROR unless the spec's Checks say `supports: true` and its Printer
  constraints say where. With `supports: true` they are WARNs, and an INFO
  lists the places. `check.json` lists them in `supports_needed`.
  `print-setup.md` opens `## Supports and adhesion` with `supports: none` or
  `supports: yes` and where they go, and `check_docs.py` refuses `none`
  when check.json needs them. Every skill's report says "no supports" or
  where they go.
- CAD meshes are closed at the singular points of curved faces: a sphere's
  poles, corners where three fillets meet, a cone's tip. Before, such parts
  exported a non-watertight STL.
- `model-contract.md`: a constant-thickness curved wall pattern.
  `diagnosis-guide.md`: symptoms of curved walls and the check that finds them.

## 0.3.1 — 2026-12-15

- `scripts/py` caps the memory of every Python script at 12 GB
  (`PRINT3D_MAX_MEM_GB`, `0` = no limit; Linux only). A mesh check an agent
  wrote reached 25 GB and the kernel killed the desktop app with it; now the
  script fails alone with `MemoryError`. `slice.py` is exempt, because it
  launches the slicer. `model-contract.md` says how to write such checks.

## 0.3.0 — 2026-12-14

- `/publish` renders a photorealistic cover with Blender (Cycles) when it is
  installed: `scripts/render_photo.py` (run by Blender: PLA with layer
  lines, a roller-painted wall for wall-mounted parts or a wooden shelf,
  grazing window light, f/3.2) in 1600×1200 (web cover, 4:3) and 1200×1600
  (app cover, 3:4), then `scripts/postfx.py` (chromatic aberration,
  vignetting, grain, sharpening, JPG). A preview pass checks framing and
  orientation first; the skill looks at both covers before offering them.
  Without Blender it falls back to the studio renders.
- GPU: OptiX, CUDA, HIP, Metal, oneAPI, else CPU (samples capped at 256).
  `scripts/blender-check.sh` (run by `setup.sh`) finds Blender, warns about
  the apt build without GPU kernels and prints the sandbox settings
  (`excludedCommands: ["blender *"]`, `Bash(blender *)`); the skill runs
  `blender` alone in its command.
- Per-part props: `<part>/render/props.py` with `add_props(ctx)`.
- The listing is in English by default (`publish.language`, `--lang`); the
  decisions before publishing stay in the user's language. Covers are
  captioned as renders, never as photos of the print; real photos are still
  asked for.
- `upload.json` has `web_cover` and `app_cover`, first among the images;
  `check_docs.py publish` requires the covers first and captioned as renders.

## 0.2.0 — 2026-12-14

- `/publish <slug>`: prepares a Creality Cloud post for a finished part.
  `photos.py` renders six square studio photos of the final model (cover,
  left, back, front, top, side; soft shadow, filament colour), the new
  `listing-writer` agent writes `publish.md` (title, category, tags,
  description, print settings, how to print, license, source, images,
  files, decisions before publishing) and `publish.py` assembles
  `out/publish/creality-cloud/` with `upload.json`. `--upload` fills the
  form in a browser the user hands over and stops before the final submit.
  Real photos of the print go in `<part>/photos/`.
- `/print` ends with the post (`--no-publish` to skip); `/design` suggests it.
- `check_docs.py publish` and `blocking:publish`; `status.sh` shows the post.
- `reference/creality-cloud.md`: the form, the rules a listing respects
  (remix credit and license, no invented claims, no personal data), and the
  browser step. Unverified details are marked.
- `config.yaml` `publish:` (language, license, colour) — new key, add it to
  an existing workshop by hand.

## 0.1.1 — 2026-12-14

- `check_docs.py` reads fixed markers that do not depend on the document's
  language, each only inside its own section: `[blocking]` /
  `[non-blocking]` at the end of every open question (or `none`), and
  `verdict: approved` / `verdict: changes-requested` in `## Verdict`.
  Spanish words (bloqueante, no bloqueante, ninguna, aprobado, se piden
  cambios, cambios solicitados) are still read. A review whose header status
  contradicts its verdict fails. New queries `check_docs.py <part> blocking`
  and `… verdict`, used by the gates of `/design`, `/improve`, `/print`,
  `/slice` instead of reading the documents by eye.
- `setup.sh` looks for a Python 3.10–3.13 when `python3` is out of range
  (python3.13…3.10, mise, uv, pyenv) and prints install commands when there
  is none; `--which-python` shows its choice.
- `workshop.sh` explains Claude Code's Bash sandbox (exit 4) instead of
  failing on `mkdir`; README and skill-common document `allowWrite`.
- `source/` is fully read-only: `part.sh` and `register.sh` leave the folder
  itself without write permission; `render.py` writes to
  `<part>/out/renders/` (or `--out`, never inside `source/`), never next to
  its input; `part-guard.sh` also blocks touch, mkdir, chmod, ln and dd
  there.
- The parts folder can be set with `parts_dir:` in `config.yaml`;
  `part.sh` warns when it falls back to the current folder. Hooks,
  `status.sh` and `p3d.py` use the same order.
- `tests/run.sh`: offline tests for check_docs, setup, workshop, part,
  register, part-guard and render.

## 0.1.0 — 2026-12-14

- First version of `print3d-workflow`, modelled on `dev-workflow`.
- Agents: `part-analyst`, `cad-modeler`, `mesh-doctor`, `print-engineer`,
  `printability-reviewer`.
- Skills: `/design`, `/fix`, `/improve`, `/slice`, `/quote`, `/diagnose`,
  `/calibrate`, `/print`, `/status`.
- Hooks: `part-guard` (originals read-only, no hand-written meshes),
  `validate-model` (build + checks on every `model.py` write),
  `render-on-stop` (re-render changed parts).
- Scripts: build, check (watertight, bed fit and contact, overhang regions,
  wall thickness, spec Checks), render (six views, sections with loop
  diameters), repair, slice (OrcaSlicer CLI + overrides), gcode_stats, quote
  (tariff bands, best start time), check_docs.
- Workshop templates: Ender-3 V3, PLA, PETG, tolerances, costs (no prices
  shipped); tolerance-gauge model for `/calibrate`.
- Evals: triggering, part-guard, design gate, fix.
