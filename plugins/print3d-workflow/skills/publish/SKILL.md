---
name: publish
description: Prepare a finished part for Creality Cloud — a photorealistic Blender cover (web 4:3 and app 3:4) when Blender is installed, studio-style renders of the final model, the listing in English (title, category, tags, description, print settings, how to print, license, source) and an upload bundle with every file in order — and, later, fill in the upload form in a browser the user hands over, stopping for their OK before submitting. Use when the user wants to publish, share or post a part on Creality Cloud (or a similar model site).
argument-hint: <slug> [--lang en|es] [--color "#RRGGBB"] [--setting wall|table] [--no-blender] [--upload]
---

# /publish — finished part → Creality Cloud post

Read `${CLAUDE_PLUGIN_ROOT}/reference/skill-common.md`,
`${CLAUDE_PLUGIN_ROOT}/reference/part-folder.md` and
`${CLAUDE_PLUGIN_ROOT}/reference/creality-cloud.md` and follow them. `$S` is
`${CLAUDE_PLUGIN_ROOT}/scripts`.

Preparing never publishes anything. Only `--upload`, with a browser the user
gave you and their explicit yes before the final button, does.

## Flags

- `--lang <en|es>` — language of the listing. Default: `publish.language`
  in `<ws>/config.yaml`, else **English** (Creality Cloud's audience is
  worldwide). The `## Before publishing` decisions and your report stay in
  the user's language.
- `--color <#RRGGBB>` — filament colour for the photos. Default:
  `publish.color` in config.yaml, else the filament colour the user named in
  the request or spec, else the script's default.
- `--setting <wall|table>` — the cover's scene; default from the spec (2b).
- `--no-blender` — skip the Blender cover.
- `--upload` — skip to step 6 with the bundle already made.

## 1. Part

Skill-common §1 (environment). `<part>` = `bash "$S/part.sh" <slug>`; it
needs meshes in `out/` (a built model or a `-fixed.stl`) — none → say to run
`/design`, `/fix` or `/improve` first and stop. If the user attached photos
of the printed part, copy them into `<part>/photos/` (create it; it is the
user's folder, not `source/`).

- `"$S/py" "$S/check_docs.py" <part> verdict` is not `approved` → say so
  and ask whether to prepare the listing anyway (it will carry a blocking
  item).
- Not sliced (no `out/slice/*.gcode.3mf`) → say that print time, grams and
  the print profile will be missing and that `/slice <slug>` adds them; go
  on unless the user wants to slice first.

## 2. Photos

```
"$S/py" "$S/photos.py" <part> [--color <hex>]
```

It prints six square renders in `out/publish/photos/` (cover, left, back,
front, top, side). Read the cover yourself: the part must be whole,
centred, the right way up. If it is not (a part modelled lying on its side
for printing, an odd colour), say what is wrong; `--views` picks other
angles and `--color` another colour.

## 2b. Photorealistic cover (Blender)

Skip with `--no-blender`. Otherwise `bash "$S/blender-check.sh"`. Exit 1 → tell the user in one line that the
cover will be the studio render, and how to get the Blender one (its stderr
says), and go to step 3. Exit 0 → pass on its GPU line once (CPU only means
many minutes per image) and render:

- **Setting**: `--setting` if given; else `wall` when the spec says the part
  is mounted on a wall (screwed, hung, stuck to it), otherwise `table`.
- **Orientation**: the STL is in print orientation. `--up` / `--back` name
  the model axes that point up and toward the wall/back in the photo
  (defaults: table `+Z`/`+Y`; wall `+Y`/`-Z`, i.e. the face printed on the
  bed goes against the wall). Take them from the spec's print orientation.
- **Colour** as in step 2; **layer** from `print-setup.json`
  (`process.layer_height`), else 0.2.
- **Props**: `--props <part>/render/props.py` when that file exists
  (`reference/creality-cloud.md`, "Props"); without it the part stands alone.
- **STL**: `<part>/out/<slug>.stl`; for several bodies, the comma-joined list.

Blender runs as a **bare `blender` command, alone**: no pipe, no `&&`, no
`cd`, no redirection — Claude Code's sandbox only lets a command reach the
GPU when it starts with `blender` (blender-check.sh prints the settings).
Each render can take minutes: give it a 10-minute timeout, or run it in the
background and wait for it. One command each, in this order:

1. Preview, to check framing and orientation cheaply:
   `blender -b -P ${CLAUDE_PLUGIN_ROOT}/scripts/render_photo.py -- <stl> <part>/out/publish/cover/preview.png 800 600 64 --setting <s> --color <hex> --layer <h> [--up …] [--back …] [--props …]`
   Read `preview.png`: the whole part in frame, the right way up, the
   right face against the wall or the shelf, the right colour. If not,
   change `--up`/`--back`/`--setting` and preview again (at most three).
2. `blender -b -P … -- <stl> <part>/out/publish/cover/web-cover.png 1600 1200 1024 <same options>`
3. `blender -b -P … -- <stl> <part>/out/publish/cover/app-cover.png 1200 1600 1024 <same options>`
4. `"$S/py" "$S/postfx.py" <part>/out/publish/cover/web-cover.png <part>/out/publish/cover/web-cover.jpg`
   and the same for `app-cover`.

Read both JPGs before offering them. Whole part, upright, colour right — else
re-render that one (once). The script prints the device it used; if it fell
back to CPU while the user has a GPU, the sandbox settings are missing: say
so. A failed render does not stop `/publish`: say why and continue with the
studio cover.

## 3. Listing

Spawn `listing-writer`, description `[PUBLISH] Listing — <slug>`:
"Write the Creality Cloud listing for the part in `<part>`, in <listing
language>; the user's language is <user language> (for Before publishing).
Blender covers: <web-cover.jpg and app-cover.jpg paths, or 'none'>. Studio
renders: <the paths photos.py printed>. Workshop: `<ws>`."

Then `check_docs.py <part> publish`; re-spawn once with its lines.

## 4. Decisions

`"$S/py" "$S/check_docs.py" <part> blocking:publish` — exit 1 prints the
decisions that must be settled before publishing (license, origin of a
remix, a review that is not approved). Ask them (AskUserQuestion when
available) and record each as `**Answer:** …` under its item in
`publish.md`, as skill-common §5 does for the spec. Never choose a license
or call a remix original on the user's behalf.

## 5. Bundle

```
"$S/py" "$S/publish.py" <part>
```

It prints `out/publish/creality-cloud/` (images in order, files, print
profile, the texts, `upload.json`); its stderr lines say what is still
missing — pass them on.

## 6. Report

Follow skill-common §6: the cover first (show it: the web cover when there
is one, else the studio cover), the title, category
and tags, the description's first lines, the bundle folder, what is still
to do (real photos of the print, slicing, pending decisions). End with:
"When you want it online: give me a browser (Claude in Chrome), sign in to
Creality Cloud yourself, and say `/publish <slug> --upload`. I fill in the
form and stop before the final button for your OK."

## `--upload`: the browser step

Needs a bundle (step 5) and a browser tool; without one, say so and give the
bundle folder for a manual upload, field by field from `upload.json`.
Follow **The browser step** in `creality-cloud.md` exactly: the user signs
in; stop if `blocking_before_publishing` is not empty; fill everything from
`upload.json`; **stop before the final submit** and submit only on the
user's explicit yes in that turn; then add the print profile and record the
URL in `publish.md`.
