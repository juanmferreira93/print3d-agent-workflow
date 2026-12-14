# Perfiles del slicer

`/slice` usa estos archivos con la línea de comandos de OrcaSlicer:

- `machine.json` — impresora (Ender-3 V3, boquilla 0.4)
- `process.json` — proceso base (p.ej. 0.20 mm calidad)
- `filament-pla.json`, `filament-petg.json` — uno por material

Exportalos desde OrcaSlicer (o Creality Print, que está basado en Orca) con tus
presets ya ajustados. El CLI necesita perfiles **completos**: si un JSON tiene
`"inherits": ...` y el slice falla con un error de preset, exportá el preset
"aplanado" (en Orca: `--export-settings` sobre un 3MF tuyo ya configurado, ver
`reference/slicer.md`). `/slice` nunca modifica estos archivos: los cambios
por pieza van en `parts/<pieza>/print-setup.json` y se aplican encima.
