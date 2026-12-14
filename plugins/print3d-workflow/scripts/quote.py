#!/usr/bin/env python3
"""Price a print from its real numbers, with the costs in the workshop's costs.yaml.

    quote.py (--gcode <file> | --hours H --grams G) [--material pla] [--qty N]
             [--start HH:MM] [--day weekday|weekend] [--md <quote.md>] [--json <out>]

Time and grams come from the sliced G-code (gcode_stats.py), or from the
numbers the slicer's window showed, given by hand. --qty multiplies the job:
pass the numbers of ONE unit, or of a whole plate and --qty 1.

Every cost whose rate is missing from costs.yaml is left out *and listed* as
missing — the quote never invents a price. With energy bands configured it also
says how much of the job falls in each band for --start, and which start hour
keeps it out of the most expensive one.
"""
from __future__ import annotations

import argparse
import math
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gcode_stats  # noqa: E402
import p3d  # noqa: E402


def load_costs() -> dict:
    path = p3d.workshop_dir() / "costs.yaml"
    if not path.exists():
        p3d.die(f"no {path} — run scripts/workshop.sh to create it from the template, then fill in your prices")
    return p3d.load_yaml(path)


def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def band_at(bands: list[dict], minute_of_day: int, weekday: bool) -> dict | None:
    for b in bands:
        days = b.get("days", "all")
        if days == "weekdays" and not weekday or days == "weekends" and weekday:
            continue
        lo, hi = minutes(str(b["from"])), minutes(str(b["to"]))
        inside = lo <= minute_of_day < hi if lo < hi else (minute_of_day >= lo or minute_of_day < hi)
        if inside:
            return b
    return None


def band_minutes(bands: list[dict], start_min: int, duration_min: int, weekday: bool) -> dict[str, int]:
    """Minutes of the job in each band (a job that runs past midnight stays on
    the same kind of day — good enough for a quote)."""
    out: dict[str, int] = {}
    for t in range(start_min, start_min + duration_min):
        b = band_at(bands, t % 1440, weekday)
        name = b["name"] if b else "(sin franja)"
        out[name] = out.get(name, 0) + 1
    return out


def money(x: float, cur: str) -> str:
    return f"{cur} {x:,.0f}".replace(",", ".")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gcode")
    ap.add_argument("--hours", type=float)
    ap.add_argument("--grams", type=float)
    ap.add_argument("--material")
    ap.add_argument("--qty", type=int, default=1)
    ap.add_argument("--start", help="HH:MM, or 'now'")
    ap.add_argument("--day", choices=["weekday", "weekend"])
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args()

    if a.gcode:
        st = gcode_stats.stats(Path(a.gcode), a.material)
        hours = a.hours if a.hours is not None else (st["time_s"] / 3600 if st["time_s"] else None)
        grams = a.grams if a.grams is not None else st["filament_g"]
    else:
        hours, grams = a.hours, a.grams
    if hours is None or grams is None:
        p3d.die("need print time and grams: pass --gcode, or --hours and --grams from the slicer's window")

    c = load_costs()
    mat = p3d.material_profile(a.material)
    cur = c.get("currency", "UYU")
    qty = max(a.qty, 1)
    lines: list[tuple[str, float]] = []
    missing: list[str] = []
    notes: list[str] = []

    price_kg = (c.get("filament_price_per_kg") or {}).get(mat["name"])
    waste = float(c.get("waste_factor") or 0)
    if price_kg:
        lines.append((f"Filamento {mat['name'].upper()} ({grams * qty:.0f} g + {waste:.0%} desperdicio)",
                      grams * qty * (1 + waste) * float(price_kg) / 1000))
    else:
        missing.append(f"filament_price_per_kg.{mat['name']}")

    total_h = hours * qty
    watts = c.get("printer_avg_watts")
    energy = c.get("energy") or {}
    bands = [b for b in (energy.get("bands") or []) if b.get("from") and b.get("to")]
    weekday = (a.day or ("weekday" if datetime.now().weekday() < 5 else "weekend")) == "weekday"
    start_min = None
    if a.start:
        start_min = (datetime.now().hour * 60 + datetime.now().minute) if a.start == "now" else minutes(a.start)
    if watts:
        kwh = float(watts) / 1000 * total_h
        if bands and start_min is not None and all(b.get("rate") for b in bands):
            split = band_minutes(bands, start_min, math.ceil(total_h * 60), weekday)
            rate_of = {b["name"]: float(b["rate"]) for b in bands}
            flat = energy.get("flat_rate")
            cost = 0.0
            for name, mins in split.items():
                rate = rate_of.get(name, flat)
                if rate is None:
                    missing.append(f"energy rate for minutes outside every band ({name})")
                    continue
                cost += float(watts) / 1000 * mins / 60 * float(rate)
            lines.append((f"Energía ({kwh:.2f} kWh, por franjas)", cost))
        elif energy.get("flat_rate"):
            lines.append((f"Energía ({kwh:.2f} kWh)", kwh * float(energy["flat_rate"])))
        else:
            missing.append("energy.flat_rate (or a start time and every band's rate)")
    else:
        missing.append("printer_avg_watts")

    if c.get("machine_rate_per_hour"):
        lines.append((f"Uso de máquina ({total_h:.1f} h)", total_h * float(c["machine_rate_per_hour"])))
    else:
        missing.append("machine_rate_per_hour")

    labor = c.get("labor") or {}
    if labor.get("hourly_rate"):
        mins = float(labor.get("setup_minutes") or 0) + float(labor.get("post_minutes_per_unit") or 0) * qty
        lines.append((f"Mano de obra ({mins:.0f} min)", mins / 60 * float(labor["hourly_rate"])))
    else:
        missing.append("labor.hourly_rate")

    cost = sum(v for _, v in lines)
    margin = float(c.get("margin") or 0)
    price = cost * (1 + margin)
    if c.get("min_charge") and price < float(c["min_charge"]):
        notes.append(f"subido al mínimo de {money(float(c['min_charge']), cur)}")
        price = float(c["min_charge"])
    rnd = float(c.get("round_to") or 0)
    if rnd:
        price = math.ceil(price / rnd) * rnd
    iva = c.get("iva_rate")

    # When to start it: where the job falls in the bands, and a start that
    # keeps it out of the bands marked `avoid: true` (UTE's punta).
    schedule: list[str] = []
    if bands:
        dur = math.ceil(hours * qty * 60)
        avoid = {b["name"] for b in bands if b.get("avoid")}
        if start_min is not None:
            split = band_minutes(bands, start_min, dur, weekday)
            end = (start_min + dur) % 1440
            schedule.append(f"Arrancando a las {start_min // 60:02d}:{start_min % 60:02d} termina ~{end // 60:02d}:{end % 60:02d}: "
                            + ", ".join(f"{n} {m // 60}h{m % 60:02d}" for n, m in split.items()))
        if avoid and dur < 1440:
            ok = [s for s in range(0, 1440, 30)
                  if not (set(band_minutes(bands, s, dur, weekday)) & avoid)]
            if ok:
                runs, run = [], [ok[0]]
                for s in ok[1:]:
                    if s - run[-1] == 30:
                        run.append(s)
                    else:
                        runs.append(run)
                        run = [s]
                runs.append(run)
                fmt = lambda m: f"{m // 60:02d}:{m % 60:02d}"  # noqa: E731
                schedule.append(f"Para no pisar {', '.join(sorted(avoid))}: arrancar entre "
                                + "; ".join(f"{fmt(r[0])}–{fmt(r[-1])}" for r in runs))
            else:
                schedule.append(f"Dura {dur // 60}h{dur % 60:02d}: no hay hora de arranque que evite {', '.join(sorted(avoid))}")

    result = {"hours": round(hours, 3), "grams": round(grams, 2), "qty": qty, "material": mat["name"],
              "lines": [{"item": k, "cost": round(v, 2)} for k, v in lines], "cost": round(cost, 2),
              "margin": margin, "price": round(price, 2), "price_per_unit": round(price / qty, 2),
              "iva_rate": iva, "currency": cur, "missing": missing, "notes": notes, "schedule": schedule}
    if a.json:
        p3d.dump(result, Path(a.json))

    md = [f"# Presupuesto — {qty} unidad(es), {mat['name'].upper()}", "",
          f"Tiempo: {gcode_stats.human(int(hours * qty * 3600))} · Filamento: {grams * qty:.0f} g", "",
          "| Concepto | Costo |", "|---|---:|"]
    md += [f"| {k} | {money(v, cur)} |" for k, v in lines]
    md += [f"| **Costo** | **{money(cost, cur)}** |", f"| Margen {margin:.0%} | {money(cost * margin, cur)} |",
           f"| **Precio{' sin IVA' if iva else ''}** | **{money(price, cur)}** ({money(price / qty, cur)} c/u) |"]
    if iva:
        md.append(f"| Precio con IVA {float(iva):.0%} | {money(price * (1 + float(iva)), cur)} |")
    if notes:
        md += ["", *[f"- {n}" for n in notes]]
    if schedule:
        md += ["", "## Cuándo imprimir", *[f"- {s}" for s in schedule]]
    if missing:
        md += ["", "## Falta en costs.yaml (no incluido en el precio)", *[f"- `{m}`" for m in missing]]
    text = "\n".join(md) + "\n"
    if a.md:
        Path(a.md).parent.mkdir(parents=True, exist_ok=True)
        Path(a.md).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
