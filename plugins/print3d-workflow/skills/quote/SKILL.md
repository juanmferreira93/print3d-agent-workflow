---
name: quote
description: Price a 3D print (presupuesto) from real slicer numbers — filament, energy by tariff band, machine wear, labour, margin, IVA — using the user's costs.yaml, and say when to start it to avoid peak-rate hours. Use when the user asks how much to charge for a print, or what a print costs.
argument-hint: <slug | path to .gcode/.gcode.3mf | "<h> horas <g> gramos"> [--qty N] [--material pla|petg] [--start HH:MM]
---

# /quote — sliced job → presupuesto

Deterministic: no agents. `$S` is `${CLAUDE_PLUGIN_ROOT}/scripts`. Do
skill-common.md §1 (environment) first.

## 1. Inputs

- A slug with `out/slice/*.gcode.3mf` or a `.gcode` under `out/` → use it.
  A slug without one → say it has not been sliced; offer `/slice <slug>`, or
  ask for the time and grams the slicer's window shows. Stop.
- A G-code / sliced 3MF path → use it (no part folder needed).
- Time and grams in words ("3h 20m, 85 g") → `--hours 3.33 --grams 85`.
- `--qty`: how many units. Ask whether the numbers are for **one unit or the
  whole plate** when the user gives quantity > 1 and it is not obvious.
- `--start`: when they plan to start it, if they said; `now` if "ahora".

## 2. Price

```
"$S/py" "$S/quote.py" (--gcode <file> | --hours H --grams G) \
   --material <m> --qty <n> [--start HH:MM] [--day weekday|weekend] \
   [--md <part>/quote.md] --json <part or /tmp>/quote.json
```

## 3. Report

Show the table it printed (it is already in the user's language and
currency), the **Cuándo imprimir** lines, and the price per unit.

If **Falta en costs.yaml** lists anything, the price is incomplete: say so
plainly, list what is missing, and give the path `<ws>/costs.yaml` to fill
in. Never fill a missing price yourself, never estimate a tariff, and never
present an incomplete total as the price.
