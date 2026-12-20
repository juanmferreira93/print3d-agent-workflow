#!/usr/bin/env python3
"""Verify that a stage produced what it must. One line per problem, exit 1;
silent and exit 0 when clean. Skills run it after an agent returns and
re-spawn the agent once with these lines.

    check_docs.py <part-dir> <stage>
    stages: spec | model | review | setup | repair | publish | diagnosis:<file>

Two queries the skills' gates use, so that a skill and this checker read a
document the same way:

    check_docs.py <part-dir> blocking   the spec's blocking questions that have
                                        no `**Answer:**` yet, one per line;
                                        exit 1 if any, 0 if none, 2 if the
                                        spec is missing or unmarked
    check_docs.py <part-dir> blocking:publish
                                        the same for publish.md's
                                        `## Before publishing`
    check_docs.py <part-dir> verdict    prints `approved` or `changes-requested`
                                        (exit 0), or why it cannot (exit 2)

Documents are written in the user's language; what this script reads is
fixed and language-independent (reference/part-folder.md, "Markers"):
`[blocking]` / `[non-blocking]` at the end of each open question (or `none`),
`verdict: approved` / `verdict: changes-requested` in `## Verdict`, and
`supports: none` / `supports: yes` in print-setup.md's `## Supports and
adhesion` (checked against out/check.json's `supports_needed`). Each
marker is looked for only inside its own section. Older documents that say
blocking / non-blocking / bloqueante / no bloqueante, approved / aprobado,
changes requested / se piden cambios / cambios solicitados are still read.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402

HEADER = re.compile(r"^<!-- print3d: stage=(\S+) status=(\S+) updated=\d{4}-\d{2}-\d{2} -->", re.M)
SECTIONS = {
    "spec": ["Summary", "Function and loads", "Interfaces and measurements", "Critical dimensions",
             "Material and environment", "Printer constraints", "Open questions", "Checks", "Out of scope"],
    "review": ["Verdict", "Checked", "Findings"],
    "setup": ["Orientation", "Supports and adhesion", "Process", "Filament", "Risks"],
    "repair": ["Problems found", "Repairs", "Result", "Not fixed"],
    "diagnosis": ["Symptoms", "Likely causes", "Changes to try"],
    "publish": ["Title", "Category", "Tags", "Description", "Print settings", "Instructions", "License",
                "Source", "Images", "Files", "Before publishing"],
}
FILES = {"spec": "spec.md", "review": "review.md", "setup": "print-setup.md", "repair": "repair-log.md",
         "publish": "publish.md"}
# Where each document keeps its questions for the user (same markers).
QUESTIONS = {"spec": "Open questions", "publish": "Before publishing"}


def sections(text: str) -> set[str]:
    return {m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}


def section(text: str, name: str) -> str | None:
    """The body of `## <name>` up to the next `## ` heading, or None."""
    m = re.search(rf"^##\s+{re.escape(name)}\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1) if m else None


# --- open questions -------------------------------------------------------------

MARK_BLOCKING = re.compile(r"\[\s*blocking\s*\]", re.I)
MARK_NON_BLOCKING = re.compile(r"\[\s*non-blocking\s*\]", re.I)
# Fallbacks for documents written before the bracket markers.
WORD_NON_BLOCKING = re.compile(r"\b(non[- ]?blocking|no[- ]bloqueante)\b", re.I)
WORD_BLOCKING = re.compile(r"\b(blocking|bloqueante)\b", re.I)
NONE_RE = re.compile(r"^\W*(none|ninguna|ninguno|no hay)\b", re.I)
ITEM_RE = re.compile(r"^(?:\*\*)?(?:\d+[.)]|[-*+](?!\*))\s*(?:\*\*)?\s+")
ANSWER_RE = re.compile(r"\*\*\s*(answer|respuesta)\s*:?\s*\*\*", re.I)


def open_questions(text: str, name: str = "Open questions") -> list[dict] | None:
    """The questions of `## Open questions` (or another section): [{n, text,
    kind, answered}], where kind is "blocking", "non-blocking" or None
    (unmarked). [] when the section says `none`; None when it is missing."""
    body = section(text, name)
    if body is None:
        return None
    items: list[list[str]] = []
    for line in body.splitlines():
        if ITEM_RE.match(line):  # a top-level item starts a question
            items.append([line])
        elif items:
            items[-1].append(line)
    questions = []
    for n, lines in enumerate(items, 1):
        full = "\n".join(lines).strip()
        if NONE_RE.match(ITEM_RE.sub("", full)):
            continue  # "- none" written as a list item
        ask = ANSWER_RE.split(full, 1)[0]  # the answer is not the question
        if MARK_NON_BLOCKING.search(ask):
            kind = "non-blocking"
        elif MARK_BLOCKING.search(ask):
            kind = "blocking"
        elif WORD_NON_BLOCKING.search(ask):
            kind = "non-blocking"
        elif WORD_BLOCKING.search(ask):
            kind = "blocking"
        else:
            kind = None
        both = MARK_BLOCKING.search(ask) and MARK_NON_BLOCKING.search(ask)
        questions.append({"n": n, "text": full, "kind": "both" if both else kind,
                          "answered": bool(ANSWER_RE.search(full))})
    return questions


def open_questions_problems(text: str, doc: str = "spec") -> list[str]:
    name, fname = QUESTIONS[doc], FILES[doc]
    questions = open_questions(text, name)
    if questions is None:
        return []  # check_md already reports the missing section
    if not questions:
        body = section(text, name) or ""
        lines = [ln for ln in body.splitlines() if ln.strip()]
        if lines and NONE_RE.match(lines[0]):
            return []
        return [f"{fname}: `## {name}` has no numbered items and does not say `none`"]
    problems = []
    for q in questions:
        first = q["text"].splitlines()[0][:70]
        if q["kind"] is None:
            problems.append(f"{fname}: `## {name}` item {q['n']} (\"{first}\") ends with neither `[blocking]` nor `[non-blocking]`")
        elif q["kind"] == "both":
            problems.append(f"{fname}: `## {name}` item {q['n']} (\"{first}\") is marked both `[blocking]` and `[non-blocking]`")
    return problems


# --- publish.md -----------------------------------------------------------------

PATH_RE = re.compile(r"`?((?:out|photos)/[^\s`]+\.[A-Za-z0-9]+)`?")
MAX_IMAGES = 9  # Creality Cloud: up to 9 images, the first is the cover
# Blender covers (render_photo.py + postfx.py): web 4:3 and app 3:4, listed first.
COVERS = {"web_cover": "out/publish/cover/web-cover.jpg", "app_cover": "out/publish/cover/app-cover.jpg"}


def listed_lines(text: str, name: str) -> list[tuple[str, str]]:
    """(path, whole line) for each list item of a section that names a file."""
    return [(m.group(1), line) for line in (section(text, name) or "").splitlines()
            if ITEM_RE.match(line) and (m := PATH_RE.search(line))]


def listed_paths(text: str, name: str) -> list[str]:
    return [path for path, _ in listed_lines(text, name)]


def covers_problems(part: Path, text: str) -> list[str]:
    """Blender covers that exist go first, in order, and say they are renders."""
    lines = listed_lines(text, "Images")
    want = [rel for rel in COVERS.values() if (part / rel).exists()]
    problems = []
    if want and [path for path, _ in lines[:len(want)]] != want:
        problems.append("publish.md: `## Images` must start with " + ", then ".join(f"`{w}`" for w in want))
    for path, line in lines:
        if path in COVERS.values() and not re.search(r"\brender", line.split(path, 1)[1], re.I):
            problems.append(f"publish.md: the caption of `{path}` must say it is a render, not a photo of the print")
    return problems


def tags(text: str) -> list[str]:
    body = (section(text, "Tags") or "").strip()
    items = re.split(r"[,\n]", body)
    return [ITEM_RE.sub("", t).strip().strip("#`").strip() for t in items if ITEM_RE.sub("", t).strip()]


def publish_problems(part: Path, text: str) -> list[str]:
    problems = []
    title = [ln.strip() for ln in (section(text, "Title") or "").splitlines() if ln.strip()]
    if len(title) != 1:
        problems.append("publish.md: `## Title` must be exactly one line")
    elif len(title[0]) > 100:
        problems.append(f"publish.md: the title has {len(title[0])} characters; keep it under 100")
    n = len(tags(text))
    if not 3 <= n <= 20:
        problems.append(f"publish.md: `## Tags` has {n} tags; give 3–20, comma-separated")
    if not (section(text, "Description") or "").strip():
        problems.append("publish.md: `## Description` is empty")
    images = listed_paths(text, "Images")
    if not images:
        problems.append("publish.md: `## Images` lists no image (`out/publish/photos/01-cover.png` first)")
    if len(images) > MAX_IMAGES:
        problems.append(f"publish.md: {len(images)} images; Creality Cloud takes {MAX_IMAGES} at most")
    files = listed_paths(text, "Files")
    if not any(f.lower().endswith((".stl", ".3mf", ".step", ".stp", ".obj")) for f in files):
        problems.append("publish.md: `## Files` lists no model file (out/<slug>.stl, .3mf, .step)")
    for rel in images + files:
        if not (part / rel).exists():
            problems.append(f"publish.md: lists `{rel}`, which does not exist")
    return problems + covers_problems(part, text) + open_questions_problems(text, "publish")


# --- verdict --------------------------------------------------------------------

VERDICT_LINE = re.compile(r"^\W*verdict\W*:\W*(approved|changes[- ]requested)\b", re.I | re.M)
WORD_CHANGES = re.compile(r"changes[- ]requested|se piden cambios|cambios (solicitados|pedidos|requeridos)"
                          r"|not approved|no aprobad[oa]|rechazad[oa]", re.I)
WORD_APPROVED = re.compile(r"\bapproved\b|\baprobad[oa]\b", re.I)


SUPPORTS_RE = re.compile(r"^\W*supports:\s*(none|yes)\b", re.I | re.M)


def supports_problems(part: Path, text: str) -> list[str]:
    """`## Supports and adhesion` says `supports: none` or `supports: yes`, and
    does not say none where check.json lists surfaces that need them."""
    m = SUPPORTS_RE.search(section(text, "Supports and adhesion") or "")
    if not m:
        return ["print-setup.md: `## Supports and adhesion` has no line `supports: none` or `supports: yes`"]
    report = part / "out" / "check.json"
    needed = []
    if report.exists():
        try:
            for body in json.loads(report.read_text(encoding="utf-8")).get("bodies", {}).values():
                needed += body.get("supports_needed", [])
        except (ValueError, AttributeError):
            pass
    if needed and m.group(1).lower() == "none":
        where = "; ".join(f"z={n['z_min']}–{n['z_max']} near x={n['center'][0]}, y={n['center'][1]}" for n in needed[:3])
        return [f"print-setup.md says `supports: none`, but out/check.json lists {len(needed)} place(s) that need "
                f"them ({where}): say `supports: yes` and where they go"]
    return []


def verdict(text: str) -> str | None:
    """`approved`, `changes-requested`, or None, from `## Verdict` only."""
    body = section(text, "Verdict")
    if body is None:
        return None
    m = VERDICT_LINE.search(body)
    if m:
        return "approved" if m.group(1).lower() == "approved" else "changes-requested"
    if WORD_CHANGES.search(body):  # the cautious reading wins: never slice on a doubt
        return "changes-requested"
    if WORD_APPROVED.search(body):
        return "approved"
    return None


def check_md(path: Path, stage: str) -> list[str]:
    if not path.exists():
        return [f"{path.name}: missing"]
    text = path.read_text(encoding="utf-8")
    problems = []
    if not HEADER.search(text):
        problems.append(f"{path.name}: no header line `<!-- print3d: stage={stage} status=… updated=YYYY-MM-DD -->`")
    have = sections(text)
    problems += [f"{path.name}: missing section `## {s}`" for s in SECTIONS[stage] if s not in have]
    return problems


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    part, stage = Path(sys.argv[1]).resolve(), sys.argv[2]
    problems: list[str] = []

    if stage in ("blocking", "blocking:spec", "blocking:publish"):
        doc = stage.partition(":")[2] or "spec"
        path = part / FILES[doc]
        if not path.exists():
            print(f"{path}: missing", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        questions = open_questions(text, QUESTIONS[doc])
        bad = (open_questions_problems(text, doc) if questions is not None
               else [f"{path.name}: no `## {QUESTIONS[doc]}`"])
        if bad:
            print("\n".join(bad), file=sys.stderr)
            return 2
        pending = [q for q in questions if q["kind"] == "blocking" and not q["answered"]]
        for q in pending:
            print(q["text"].splitlines()[0])
        return 1 if pending else 0
    if stage == "verdict":
        review = part / "review.md"
        v = verdict(review.read_text(encoding="utf-8")) if review.exists() else None
        if v is None:
            print(f"{review}: missing, or `## Verdict` has no `verdict: approved|changes-requested` line", file=sys.stderr)
            return 2
        print(v)
        return 0

    if stage == "spec":
        problems = check_md(part / "spec.md", "spec")
        if not problems:
            text = (part / "spec.md").read_text(encoding="utf-8")
            if not p3d.CHECKS_RE.search(text):
                problems.append("spec.md: `## Checks` has no ```yaml block")
            else:
                try:
                    checks = p3d.spec_checks(part)
                except Exception as exc:  # noqa: BLE001
                    problems.append(f"spec.md: the Checks yaml does not parse: {exc}")
                else:
                    if not isinstance(checks, dict) or "bodies" not in checks:
                        problems.append("spec.md: the Checks yaml must state `bodies:` (how many separate solids)")
            problems += open_questions_problems(text)
    elif stage == "model":
        model = part / "model.py"
        if not model.exists():
            problems.append("model.py: missing")
        else:
            src = model.read_text(encoding="utf-8")
            if not re.search(r"^PARAMS\s*=", src, re.M):
                problems.append("model.py: no module-level PARAMS dict")
            if not re.search(r"^def build\(", src, re.M):
                problems.append("model.py: no build(p) function")
            report = part / "out" / "check.json"
            if not report.exists() or report.stat().st_mtime < model.stat().st_mtime:
                problems.append("out/check.json is missing or older than model.py: run scripts/build.py on the final model")
            else:
                data = json.loads(report.read_text(encoding="utf-8"))
                for name, body in data.get("bodies", {}).items():
                    for f in body.get("findings", []):
                        if f["level"] == "ERROR":
                            problems.append(f"{name}: unresolved ERROR {f['code']}: {f['msg']}")
            if not list((part / "out" / "renders").glob("*-views.png")):
                problems.append("out/renders/: no views rendered (scripts/build.py --render)")
    elif stage == "publish":
        problems = check_md(part / "publish.md", "publish")
        if not problems:
            problems = publish_problems(part, (part / "publish.md").read_text(encoding="utf-8"))
    elif stage in ("review", "setup", "repair"):
        problems = check_md(part / FILES[stage], stage)
        if stage == "review" and not problems:
            text = (part / "review.md").read_text(encoding="utf-8")
            v = verdict(text)
            if v is None:
                problems.append("review.md: `## Verdict` has no line `verdict: approved` or `verdict: changes-requested`")
            else:
                m = HEADER.search(text)
                if m and m.group(2) in ("approved", "changes-requested") and m.group(2) != v:
                    problems.append(f"review.md: the header says status={m.group(2)} but `## Verdict` says {v}")
        if stage == "setup" and not problems:
            problems += supports_problems(part, (part / "print-setup.md").read_text(encoding="utf-8"))
            js = part / "print-setup.json"
            if js.exists():
                try:
                    data = json.loads(js.read_text(encoding="utf-8"))
                    extra = set(data) - {"process", "filament"}
                    if extra:
                        problems.append(f"print-setup.json: unknown top-level keys {sorted(extra)} (only process, filament)")
                except json.JSONDecodeError as exc:
                    problems.append(f"print-setup.json: invalid JSON: {exc}")
        if stage == "repair" and not problems and not list((part / "out").glob("*-fixed.stl")):
            problems.append("out/: no *-fixed.stl was written")
    elif stage.startswith("diagnosis:"):
        problems = check_md(Path(stage.split(":", 1)[1]), "diagnosis")
    else:
        print(f"unknown stage {stage}", file=sys.stderr)
        return 2

    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
