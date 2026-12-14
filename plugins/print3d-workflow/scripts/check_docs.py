#!/usr/bin/env python3
"""Verify that a stage produced what it must. One line per problem, exit 1;
silent and exit 0 when clean. Skills run it after an agent returns and
re-spawn the agent once with these lines.

    check_docs.py <part-dir> <stage>
    stages: spec | model | review | setup | repair | diagnosis:<file>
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
}
FILES = {"spec": "spec.md", "review": "review.md", "setup": "print-setup.md", "repair": "repair-log.md"}


def sections(text: str) -> set[str]:
    return {m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}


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
            if not re.search(r"\b(blocking|non-blocking|none)\b", text, re.I):
                problems.append("spec.md: `## Open questions` marks no question blocking/non-blocking (write `none` if there are none)")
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
    elif stage in ("review", "setup", "repair"):
        problems = check_md(part / FILES[stage], stage)
        if stage == "review" and not problems:
            text = (part / "review.md").read_text(encoding="utf-8")
            verdict = text.split("## Verdict", 1)[1].split("\n##", 1)[0].lower()
            if not re.search(r"approved|changes requested", verdict):
                problems.append("review.md: `## Verdict` must say `approved` or `changes requested`")
        if stage == "setup" and not problems:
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
