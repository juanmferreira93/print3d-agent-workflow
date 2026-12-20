#!/usr/bin/env python3
"""check_docs.py reads fixed, language-independent markers, each only inside
its own section. Run: scripts/py tests/test_check_docs.py (or tests/run.sh)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "scripts" / "check_docs.py"

CHECKS_YAML = "```yaml\nbodies: 1\n```\n"


def spec(open_questions: str, *, extra: str = "", lang: str = "es") -> str:
    head = "<!-- print3d: stage=spec status=draft updated=2026-12-14 -->\n# Spec\n\n"
    body = "Texto.\n" if lang == "es" else "Text.\n"
    out = head
    for name in ["Summary", "Function and loads", "Interfaces and measurements", "Critical dimensions",
                 "Material and environment", "Printer constraints"]:
        out += f"## {name}\n\n{body}{extra if name == 'Summary' else ''}\n"
    out += f"## Open questions\n\n{open_questions}\n\n## Checks\n\n{CHECKS_YAML}\n## Out of scope\n\n{body}"
    return out


def review(verdict_block: str, status: str = "approved") -> str:
    return (f"<!-- print3d: stage=review status={status} updated=2026-12-14 -->\n# Review\n\n"
            f"## Verdict\n\n{verdict_block}\n\n## Checked\n\n1. Ø10 ✔\n\n## Findings\n\nnone\n")


SPEC_ES = spec(
    "1. Espesor del escritorio: sin él no se puede dimensionar la mordaza. Por defecto 18 mm. [blocking]\n"
    "2. Color del filamento: no cambia el modelo. Por defecto negro. [non-blocking]\n"
    "3. Las tolerancias no están calibradas; `/calibrate` las haría fiables. [non-blocking]")
SPEC_EN = spec(
    "1. Desk thickness: the clamp jaw depends on it. Default 18 mm. [blocking]\n"
    "2. Filament colour: does not change the model. Default black. [non-blocking]", lang="en")
SPEC_ES_WORDS = spec(  # older documents, no brackets: Spanish words still read
    "1. Espesor del escritorio. Por defecto 18 mm. **Bloqueante.**\n"
    "2. Color. Por defecto negro. No bloqueante.")
SPEC_NONE_ES = spec("Ninguna.")
SPEC_NONE_EN = spec("none")
SPEC_NO_MARKERS = spec(
    "1. Espesor del escritorio. Por defecto 18 mm.\n"
    "2. Color. Por defecto negro.")
SPEC_NONE_OUTSIDE = spec(  # "none" elsewhere must not stand in for the markers
    "1. Espesor del escritorio. Por defecto 18 mm.\n2. Color. Por defecto negro.",
    extra="Interfaces: none besides the desk. Non-blocking notes go below.\n")
SPEC_ANSWERED = spec(
    "1. Espesor del escritorio. Por defecto 18 mm. [blocking]\n"
    "   **Answer:** 25 mm, medido con calibre.\n"
    "2. Color. [non-blocking]")

REVIEW_ES = review("verdict: approved\n\nAprobado: todas las cotas críticas medidas dentro de tolerancia.")
REVIEW_EN = review("verdict: changes-requested\n\nThe hole is 0.4 mm small.", status="changes-requested")
REVIEW_ES_WORDS = review("**Se piden cambios.** El agujero queda chico.", status="changes-requested")
REVIEW_ES_APROBADO = review("**Aprobado.** Todo medido.")
REVIEW_NO_VERDICT = review("Todo bien en general.")
REVIEW_OUTSIDE = (review("Todo bien en general.").replace("## Findings\n\nnone", "## Findings\n\nverdict: approved"))
REVIEW_MISMATCH = review("verdict: changes-requested\n\nFalta un chaflán.", status="approved")


PUBLISH = """<!-- print3d: stage=publish status=draft updated=2026-12-14 -->
# pieza — Creality Cloud

## Title

Galga de tolerancias para PLA y PETG

## Category

Tools

## Tags

calibración, tolerancias, galga, PLA

## Description

Una galga para medir el juego real de tu impresora.

## Print settings

- Material: PLA
- Altura de capa: 0.2 mm

## Instructions

1. Imprimí la placa y las dos piezas sueltas.

## License

CC BY 4.0

## Source

Original.

## Images

1. `out/publish/photos/01-cover.png` — portada
2. `out/publish/photos/02-top.png` — vista superior

## Files

- `out/pieza.stl` — para imprimir
- `out/pieza.step` — para editar en Fusion 360

## Before publishing

1. Sumar dos fotos reales de la pieza impresa en `photos/`. [non-blocking]
2. Confirmar la licencia CC BY 4.0. [blocking]
"""
PUBLISH_FILES = ["out/publish/photos/01-cover.png", "out/publish/photos/02-top.png", "out/pieza.stl", "out/pieza.step"]


def run(text: str, filename: str, stage: str, files=()) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        part = Path(tmp) / "pieza"
        part.mkdir()
        for rel in files:
            (part / rel).parent.mkdir(parents=True, exist_ok=True)
            (part / rel).write_bytes(b"x")
        (part / filename).write_text(text, encoding="utf-8")
        r = subprocess.run([sys.executable, str(CHECK), str(part), stage], capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr


class Spec(unittest.TestCase):
    def ok(self, text):
        code, out, _ = run(text, "spec.md", "spec")
        self.assertEqual((code, out), (0, ""))

    def fails(self, text, needle):
        code, out, _ = run(text, "spec.md", "spec")
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def test_spanish_passes(self): self.ok(SPEC_ES)
    def test_english_passes(self): self.ok(SPEC_EN)
    def test_spanish_words_pass(self): self.ok(SPEC_ES_WORDS)
    def test_none_spanish_passes(self): self.ok(SPEC_NONE_ES)
    def test_none_english_passes(self): self.ok(SPEC_NONE_EN)
    def test_no_markers_fails(self): self.fails(SPEC_NO_MARKERS, "Open questions` item 1")
    def test_none_outside_section_fails(self): self.fails(SPEC_NONE_OUTSIDE, "neither `[blocking]` nor `[non-blocking]`")

    def test_empty_section_fails(self):
        self.fails(spec(""), "does not say `none`")


class Blocking(unittest.TestCase):
    def test_lists_unanswered_blocking(self):
        code, out, _ = run(SPEC_ES, "spec.md", "blocking")
        self.assertEqual(code, 1)
        self.assertEqual(out.strip().splitlines(), [SPEC_ES.split("## Open questions\n\n")[1].splitlines()[0]])

    def test_spanish_words_detected(self):
        code, out, _ = run(SPEC_ES_WORDS, "spec.md", "blocking")
        self.assertEqual(code, 1)
        self.assertIn("Espesor", out)

    def test_answered_does_not_stop(self):
        self.assertEqual(run(SPEC_ANSWERED, "spec.md", "blocking")[0], 0)

    def test_none_does_not_stop(self):
        self.assertEqual(run(SPEC_NONE_ES, "spec.md", "blocking")[:2], (0, ""))

    def test_unmarked_is_an_error_not_a_pass(self):
        self.assertEqual(run(SPEC_NONE_OUTSIDE, "spec.md", "blocking")[0], 2)


def setup_doc(supports_block: str) -> str:
    out = "<!-- print3d: stage=setup status=draft updated=2026-12-20 -->\n# Setup\n\n"
    for name in ["Orientation", "Supports and adhesion", "Process", "Filament", "Risks"]:
        out += f"## {name}\n\n{supports_block if name == 'Supports and adhesion' else 'Texto.'}\n\n"
    return out


NEEDS = '{"bodies": {"pieza": {"supports_needed": [{"kind": "sloped-overhang", "z_min": 49.3, "z_max": 62.9, "center": [29.3, 0.0]}]}}}'


class Setup(unittest.TestCase):
    def run_setup(self, text, check_json=None):
        with tempfile.TemporaryDirectory() as tmp:
            part = Path(tmp) / "pieza"
            (part / "out").mkdir(parents=True)
            (part / "print-setup.md").write_text(text, encoding="utf-8")
            if check_json:
                (part / "out" / "check.json").write_text(check_json, encoding="utf-8")
            r = subprocess.run([sys.executable, str(CHECK), str(part), "setup"], capture_output=True, text=True)
            return r.returncode, r.stdout

    def test_none_passes(self):
        self.assertEqual(self.run_setup(setup_doc("supports: none\n\nSin soportes: todo apoya.")), (0, ""))

    def test_marker_missing_fails(self):
        code, out = self.run_setup(setup_doc("Sin soportes."))
        self.assertEqual(code, 1)
        self.assertIn("supports: none", out)

    def test_none_but_needed_fails(self):
        code, out = self.run_setup(setup_doc("supports: none"), NEEDS)
        self.assertEqual(code, 1)
        self.assertIn("z=49.3–62.9", out)

    def test_yes_where_needed_passes(self):
        doc = setup_doc("supports: yes\n\n- Árbol bajo la curva frontal, z=49–63 mm: deja marcas.")
        self.assertEqual(self.run_setup(doc, NEEDS), (0, ""))


class Review(unittest.TestCase):
    def verdict(self, text):
        code, out, _ = run(text, "review.md", "verdict")
        return code, out.strip()

    def test_spanish_passes(self):
        self.assertEqual(run(REVIEW_ES, "review.md", "review")[:2], (0, ""))
        self.assertEqual(self.verdict(REVIEW_ES), (0, "approved"))

    def test_english_passes(self):
        self.assertEqual(run(REVIEW_EN, "review.md", "review")[:2], (0, ""))
        self.assertEqual(self.verdict(REVIEW_EN), (0, "changes-requested"))

    def test_spanish_words(self):
        self.assertEqual(self.verdict(REVIEW_ES_WORDS), (0, "changes-requested"))
        self.assertEqual(self.verdict(REVIEW_ES_APROBADO), (0, "approved"))

    def test_no_verdict_fails(self):
        code, out, _ = run(REVIEW_NO_VERDICT, "review.md", "review")
        self.assertEqual(code, 1)
        self.assertIn("verdict: approved", out)
        self.assertEqual(self.verdict(REVIEW_NO_VERDICT)[0], 2)

    def test_verdict_outside_section_fails(self):
        self.assertEqual(run(REVIEW_OUTSIDE, "review.md", "review")[0], 1)

    def test_header_must_match(self):
        code, out, _ = run(REVIEW_MISMATCH, "review.md", "review")
        self.assertEqual(code, 1)
        self.assertIn("status=approved", out)


class Publish(unittest.TestCase):
    def test_complete_passes(self):
        self.assertEqual(run(PUBLISH, "publish.md", "publish", PUBLISH_FILES)[:2], (0, ""))

    def test_missing_image_fails(self):
        code, out, _ = run(PUBLISH, "publish.md", "publish", PUBLISH_FILES[1:])
        self.assertEqual(code, 1)
        self.assertIn("01-cover.png", out)

    def test_too_few_tags_fails(self):
        text = PUBLISH.replace("calibración, tolerancias, galga, PLA", "galga")
        self.assertIn("Tags", run(text, "publish.md", "publish", PUBLISH_FILES)[1])

    def test_unmarked_checklist_fails(self):
        text = PUBLISH.replace(" [blocking]", "")
        self.assertIn("Before publishing` item 2", run(text, "publish.md", "publish", PUBLISH_FILES)[1])

    def test_blocking_lists_pending(self):
        code, out, _ = run(PUBLISH, "publish.md", "blocking:publish", PUBLISH_FILES)
        self.assertEqual(code, 1)
        self.assertIn("licencia", out)
        answered = PUBLISH.replace("[blocking]\n", "[blocking]\n   **Answer:** sí\n")
        self.assertEqual(run(answered, "publish.md", "blocking:publish", PUBLISH_FILES)[0], 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
