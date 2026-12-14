# Publishing on Creality Cloud

What the upload form asks for, how `publish.md` maps onto it, and how the
browser step fills it. Read by the `listing-writer` agent and by `/publish`.

**The site changes.** What follows was gathered in December 2026 from
Creality's help center and forum pages, not from the live form; items marked
*(unverified)* could not be confirmed. In the browser, **what the screen
shows wins**: map fields by meaning, and ask the user about any field this
page does not cover. Never guess a legal choice (license, originality).

## The form

Web: the **+** button in the top bar → **Upload Models** (app: **+** at the
bottom). Fields marked `*` are required.

| field | from | notes |
|---|---|---|
| Model files | `files/` | STL, 3MF, STEP/STP, OBJ accepted; a Creality Print 3MF earns points. Size and count limits *(unverified)* |
| Web cover | `upload.json` `web_cover` | **4:3** (1600×1200): the Blender cover. Accepted on an upload in December 2026 |
| App cover | `upload.json` `app_cover` | **3:4** (1200×1600): the Blender cover for the app |
| Images | `images/` in order | up to **9**; the **first is the cover** (the web cover when there is one); studio renders are 1:1, 1600×1600 |
| Name | `title.txt` | length limit *(unverified)*; keep it under ~80 characters. **English** by default: the audience is worldwide |
| Description | `description.txt` | rich text or plain *(unverified)*: paste it as is |
| How to print | `how-to-print.txt` | present in the batch-upload tool; on the web form *(unverified)* — if there is no such field, append it to the description under a heading |
| Category | `upload.json` `category` | one choice from the site's list; pick the closest one shown |
| Tags | `tags.txt` | at least 3 recommended; maximum *(unverified)* |
| License | `upload.json` `license` | Creative Commons variants (CC BY, BY-SA, BY-NC, BY-NC-SA, BY-ND…, CC0) and a "Standard License"; the exact list *(unverified)* |
| Model source / copyright declaration | `upload.json` `source` | original, derivative (remix) or reprint; an original/derivative statement must be accepted; a remix credits the original |
| Free or paid | ask the user | paid models: at most 3,000 credits (US$30); only original or derivative models can be paid |
| Public or private | ask the user (default public) | private uses their cloud storage |

**Print profile.** Not part of the upload form: once the model exists, its
page has **Add Print setting File** (website only), which takes the sliced
project (`print-profile/<slug>.gcode.3mf`, from Creality Print 5.1+ or
OrcaSlicer) and asks for a screenshot of the print setup. Plain G-code goes to
a separate personal area ("Upload Slices"), not to the public model.

**Review.** Every model is moderated after submitting. Spotlight
(featured) models need at least 3 images, **2 of them real photos** of the
printed part, a detailed description, proper tags and the right category.
Rejected: AI-generated models without real print photos, NSFW, politically
sensitive content, models without proof of originality when claimed
original.

## The cover: a render, said to be one

With Blender installed, `/publish` renders a photorealistic cover
(`scripts/render_photo.py`, Cycles) in both cover formats and gives it a
camera finish (`scripts/postfx.py`): PLA with layer lines, the part against
a painted wall (a wall-mounted part) or on a wooden shelf (anything else),
window light grazing the wall, f/3.2 depth of field. Without Blender, the
studio render from `photos.py` is the cover.

It is still a render. The listing captions it as one and never presents it
as a photo of the printed part, and it keeps asking for real photos (see
**Review**: Spotlight needs 2).

### Blender

- Use the official build (`sudo snap install blender --classic`, the
  blender.org download, or Homebrew on macOS). The apt package of
  Debian/Ubuntu (5.0.1 in late 2026) ships no CUDA/OptiX kernels and renders
  on CPU only. `scripts/blender-check.sh` (also run by `setup.sh`) says
  which one is on the PATH.
- GPU order: OptiX, CUDA, HIP, Metal, oneAPI; else CPU, where samples are
  capped at 256. About a minute per 1024-sample cover on an RTX 4060.
- **Claude Code's sandbox hides `/dev/nvidia*`**, so a sandboxed Blender
  falls back to CPU. In `~/.claude/settings.json`:

  ```json
  {
    "sandbox": { "excludedCommands": ["blender *"] },
    "permissions": { "allow": ["Bash(blender *)"] }
  }
  ```

  (`permissions` at the top level, not inside `sandbox`.) The exclusion
  matches the command's first word, so `blender` must run alone: with a pipe
  or `&&` it stays in the sandbox.

### Props

A part can bring its own scene dressing: `<part>/render/props.py` with a
function `add_props(ctx)`, called once the scene is built (the bag
dispenser's bag rolls, a hanging bag and a hook with a strap, for example).
`ctx` has `bpy`, `scene`, `part` (the object), `bounds` (min, max world
`Vector`s, metres), `setting` (`wall` or `table`), `wall` and `table` (objects
or `None`), `mm` (0.001), and two material factories: `pla("#RRGGBB")` (the
same printed-PLA material as the part) and `matte((r, g, b), roughness)`.
Units are metres; the wall is the plane y = 0 and the part's back touches
it; on a table the shelf is z = 0.

```python
def add_props(ctx):
    bpy, lo, hi = ctx.bpy, *ctx.bounds
    bpy.ops.mesh.primitive_cylinder_add(radius=12 * ctx.mm, depth=30 * ctx.mm,
                                        location=(hi.x + 25 * ctx.mm, lo.y + 15 * ctx.mm, lo.z + 15 * ctx.mm))
    bpy.context.active_object.data.materials.append(ctx.matte((0.1, 0.1, 0.1), 0.6))
```

## What the listing must respect

- **Source.** A part made from someone else's file (`/fix`, `/improve` on a
  downloaded STL) is a remix: credit the author and link the original, and
  respect its license — `ND` (no derivatives) forbids publishing the remix,
  `NC` forbids selling it, `SA` makes the remix carry the same license. An
  unknown origin is a blocking question, never "original".
- **No invented claims.** Dimensions from `out/check.json`, fits and
  measurements from `review.md`, print time and grams from
  `out/slice/stats.json`. Nothing about strength or compatibility that the
  spec and review do not support.
- **No personal data** from `request.md` (names, addresses, the user's
  customers) and no prices from `quote.md`.
- **Brands** only as factual compatibility ("for a 25.4 mm tube", "fits the
  Ender-3 V3 bed"), never in a way that suggests the brand made it.

## The browser step (`/publish <slug> --upload`)

Only when the user has given you a browser (Claude in Chrome or the built-in
browser — read that tool's skill first) and asked to publish.

1. The user signs in to Creality Cloud themselves. Never type, read aloud or
   store their password, and never solve a captcha for them.
2. Read `out/publish/creality-cloud/upload.json`. If
   `blocking_before_publishing` is not empty, stop: those are decisions for
   the user.
3. **+** → **Upload Models**. Attach `files/`; put `web_cover` in the Web
   cover slot and `app_cover` in the App cover slot when the form has them
   (else the web cover first among the images); then the other images in
   order. If the browser tool cannot attach local files, ask the user
   to drag in the `files/` and `images/` folders of the bundle and go on with
   the rest.
4. Fill name, description, how to print, category, tags, license, source /
   declaration, free or paid, public or private — from `upload.json`, and
   ask the user for anything it does not settle.
5. **Stop before the final submit button.** Show the user a short summary of
   what is filled in (and a screenshot if you can), and submit only on their
   explicit yes in that turn.
6. After submitting, on the model's page, **Add Print setting File** with
   `print-profile/…gcode.3mf` if the bundle has one.
7. Record the result in `publish.md`: a line `**Published:** <model URL>
   (<YYYY-MM-DD>, in review)` under `## Before publishing`, and the header's
   status `published`.
