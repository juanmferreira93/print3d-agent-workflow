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
| Images | `images/` in order | up to **9**; the **first is the cover**; **1:1** recommended (our renders are 1600×1600) |
| Name | `title.txt` | length limit *(unverified)*; keep it under ~80 characters |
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
3. **+** → **Upload Models**. Attach `files/`, then the images in order (the
   cover first). If the browser tool cannot attach local files, ask the user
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
