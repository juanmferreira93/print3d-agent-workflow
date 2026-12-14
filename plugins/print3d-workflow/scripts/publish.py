#!/usr/bin/env python3
"""Assemble a Creality Cloud upload from a part's publish.md: one folder with
everything the upload form asks for, in the order it asks for it.

    publish.py <part-dir>

Needs publish.md to pass `check_docs.py <part> publish`. Writes, replacing
any earlier bundle (out/ is regenerable):

    out/publish/creality-cloud/
      images/NN-<name>.<ext>   the Blender covers first (web 4:3, app 3:4) when
                               there are any, else the studio cover; then the
                               user's real photos (<part>/photos/); then the
                               other renders; 9 at most
      files/                   the model files to attach (STL, 3MF, STEP)
      print-profile/           the sliced project (.gcode.3mf), when there is one:
                               it goes in "Add Print setting File", not in the form
      title.txt  tags.txt  description.txt  how-to-print.txt
      upload.json              every field, for the browser step
                               (reference/creality-cloud.md)

Prints the bundle folder. Never uploads anything.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docs  # noqa: E402
import p3d  # noqa: E402

PHOTO_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def body(text: str, name: str) -> str:
    return (check_docs.section(text, name) or "").strip()


def first_line(text: str, name: str) -> str:
    return next((ln.strip() for ln in body(text, name).splitlines() if ln.strip()), "")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    part = Path(sys.argv[1]).resolve()
    doc = part / "publish.md"
    problems = check_docs.check_md(doc, "publish")
    text = doc.read_text(encoding="utf-8") if doc.exists() else ""
    if not problems:
        problems = check_docs.publish_problems(part, text)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        p3d.die("publish.md is not complete: fix it first (check_docs.py <part> publish)")

    bundle = part / "out" / "publish" / "creality-cloud"
    if bundle.exists():
        shutil.rmtree(bundle)
    for sub in ("images", "files"):
        (bundle / sub).mkdir(parents=True)

    listed = [part / rel for rel in check_docs.listed_paths(text, "Images")]
    roles = {part / rel: role for role, rel in check_docs.COVERS.items()}
    covers = [f for f in listed if f in roles]
    renders = [f for f in listed if f not in roles]
    real = sorted(f for f in (part / "photos").glob("*") if f.suffix.lower() in PHOTO_SUFFIXES) \
        if (part / "photos").is_dir() else []
    real = [f for f in real if f not in listed]
    head = covers or renders[:1]
    ordered = head + real + [f for f in listed if f not in head and f not in real]
    dropped = ordered[check_docs.MAX_IMAGES:]
    images, cover_files = [], {}
    for i, src in enumerate(ordered[:check_docs.MAX_IMAGES], 1):
        name = re.sub(r"^\d+-", "", src.stem)
        dst = bundle / "images" / f"{i:02d}-{name}{src.suffix.lower()}"
        shutil.copy2(src, dst)
        role = roles.get(src) or ("cover" if i == 1 else "real_photo" if src in real else "render")
        images.append({"file": str(dst), "role": role, "cover": i == 1, "real_photo": src in real})
        if src in roles:
            cover_files[roles[src]] = str(dst)

    files, profile = [], None
    for rel in check_docs.listed_paths(text, "Files"):
        src = part / rel
        if src.name.endswith(".gcode.3mf"):
            (bundle / "print-profile").mkdir(exist_ok=True)
            profile = bundle / "print-profile" / src.name
            shutil.copy2(src, profile)
            continue
        dst = bundle / "files" / src.name
        shutil.copy2(src, dst)
        files.append(str(dst))

    title = first_line(text, "Title")
    tag_list = check_docs.tags(text)
    description = body(text, "Description")
    how_to = body(text, "Instructions")
    (bundle / "title.txt").write_text(title + "\n", encoding="utf-8")
    (bundle / "tags.txt").write_text("\n".join(tag_list) + "\n", encoding="utf-8")
    (bundle / "description.txt").write_text(description + "\n", encoding="utf-8")
    (bundle / "how-to-print.txt").write_text(how_to + "\n", encoding="utf-8")

    pending = [q["text"].splitlines()[0] for q in check_docs.open_questions(text, "Before publishing") or []
               if q["kind"] == "blocking" and not q["answered"]]
    upload = {
        "site": "https://www.crealitycloud.com",
        "part": str(part),
        "title": title,
        "category": first_line(text, "Category"),
        "tags": tag_list,
        "description": description,
        "how_to_print": how_to,
        "print_settings": body(text, "Print settings"),
        "license": first_line(text, "License"),
        "source": body(text, "Source"),
        "web_cover": cover_files.get("web_cover"),   # Creality's Web cover slot, 4:3
        "app_cover": cover_files.get("app_cover"),   # Creality's App cover slot, 3:4
        "images": images,
        "files": files,
        "print_profile": str(profile) if profile else None,
        "blocking_before_publishing": pending,
        "instructions": "reference/creality-cloud.md — fill the form, stop before the final submit and ask the user",
    }
    p3d.dump(upload, bundle / "upload.json")

    for f in dropped:
        print(f"[print3d] left out {f.name}: Creality Cloud takes {check_docs.MAX_IMAGES} images at most", file=sys.stderr)
    if not real:
        print("[print3d] no real photos in photos/: Creality's Spotlight asks for at least 2 photos of the printed part",
              file=sys.stderr)
    for q in pending:
        print(f"[print3d] still to decide before publishing: {q}", file=sys.stderr)
    print(bundle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
