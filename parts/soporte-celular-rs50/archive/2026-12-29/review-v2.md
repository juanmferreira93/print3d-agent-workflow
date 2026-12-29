<!-- print3d: stage=review status=approved updated=2026-12-29 -->

# Revisión delta: anclaje, labio del poste y rincones de la ventana

## Verdict

verdict: approved

El anclaje ahora asienta cables de Ø2,8 a 5,2 en las dos mordazas, la mordaza de abajo aguanta aunque es más fina, y fuera del anclaje, el poste y los dos rincones de la ventana la pieza es idéntica a la revisada. Quedan cuatro hallazgos menores; ninguno obliga a reimprimir.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → 2 cuerpos, sin ERROR. `cuna` 184,69 × 69,55 × 47,88 mm, 53,327 cm³ (antes 53,397); `perno` 16,87 × 7,60 × 6,60 mm, 0,412 cm³. Estancos, 1 cuerpo cada uno.
- Qué cambió: resta booleana (trimesh + manifold) entre la malla nueva y la malla anterior a los arreglos. La malla anterior es la copia que dejó el modelador; la validé contra la revisión 1: 53,397 cm³, misma caja, y mis mediciones sobre ella repiten su tabla del anclaje (piso en s = 22,47; 2,67 / 1,91 de ancho; final de la mordaza en d = 7,33; Ø3,0 en 2,87 / 2,57; Ø4,5 en 6,63 / 6,19; Ø5,0 sin apoyo abajo).
- Anclaje: 122 cortes en x entre −77,85 y −59,70, en ejes montados (s, h). Su unión es lo que ve un cable recto (dientes); su intersección, las paredes lisas. Para cada diámetro busqué el centro más profundo donde el círculo no toca material y los puntos de contacto. d = profundidad desde el piso de la ranura.
- Cortes `render.py out/soporte-celular-rs50-cuna.stl --section`: x = −68.75, x = −84, x = 75.5. Además, cortes propios en x = −86 a −82,2 (ventana) y x = 56,5 y 75,5 (uña y poste, montados), y rayos en y por capa en x = −66,2.
- Voladizos: normales de cada cara, por zona.

Qué se movió (nueva − anterior y anterior − nueva):

| Zona | Agregado | Quitado | Dónde |
|---|---|---|---|
| Anclaje | 25,59 mm³ | 127,47 mm³ | x = −79,50 a −58,00; z = 17,8 a 28,4 |
| Poste | 30,48 mm³ | 0 | x = 71,50 a 79,50; z = 16,4 a 28,4 |
| Rincón de arriba de la ventana | 0,572 mm³ | 0 | x = −86,10 a −82,10; 48,4 a 49,2 sobre el apoyo; z = 2,40 a 3,20 |
| Rincón de abajo de la ventana | 0,416 mm³ | 0 | x = −86,10 a −83,60; 27,3 a 29,6 sobre el apoyo; z = 2,40 a 3,20 |
| Resto de la cuna | 0,000 mm³ | 0,000 mm³ | — |
| Perno | — | — | STL idéntico byte a byte |

Total: +57,06 − 127,47 = −70,4 mm³, igual a la diferencia de volumen. Las dimensiones 1 a 18, 21 y 28 no se volvieron a medir: su geometría no cambió.

Hallazgos de la revisión 1:

| # | Qué se hizo | Medido | |
|---|---|---|---|
| 1 | `clamp_half_deg` 11,5 → 13,3; `clamp_floor_w` 2,05 → 1,9; `clamp_axis_h` 10,8 → 10,5 | ver tabla del anclaje: Ø2,8 a 5,2 apoyan en las dos mordazas | ✔ |
| 2 | Signo en la posición de los dientes | sobresalen 0,31 (antes 0,37); entre dientes quedan 1,91 en d = 0,05 (1,88 en el piso) y 2,52 entre paredes lisas | ✔ |
| 3 | `post_lip` 2,4 → 3,6 | apoyo en h = 10,60 (s = 18,21 a 25,46: 7,25 de fondo); labio hasta h = 13,11: sube 2,51 (antes 1,66). Centro de Ø5 en 13,10 y de Ø3 en 12,10 | ✔ |
| 4 | `window_root_r` = 0,8 | arriba: radio completo en los 4,0 mm de pared. Abajo: radio en 2,5 de los 4,0 mm | ✔ arriba, parcial abajo → hallazgo 1 |
| 5 | No se toca | `--set phone_t=10.5` sigue dando ERROR | → hallazgo 3 |
| 6 | No se toca | siguen los números sueltos | → hallazgo 4 |

Anclaje, geometría medida:

| Qué | Antes | Ahora |
|---|---|---|
| Piso de la ranura | s = 22,474; h = 9,47 a 12,12 | s = 21,824; h = 9,25 a 11,75 |
| Eje / medio ángulo | h = 10,80 / 11,50° | h = 10,50 / 13,30° |
| Mordaza de abajo: fin de la pared recta / fin con el redondeo | d = 6,90 / 7,33 | d = 7,44 / 7,83 |
| Mordaza de abajo: espesor en h (raíz, d = 4, d = 6, punta recta) | 3,47 / 2,66 / 2,25 / 2,06 | 3,25 / 2,30 / 1,83 / 1,50 |
| Mordaza de abajo: espesor en la capa | 3,60 / 2,13 (revisión 1) | z = 20,3: 3,35; z = 26,0: 1,99; z = 27,8: 1,56; z = 28,2: 1,36 |
| Mordaza de arriba: cuello en la capa | 3,47 (revisión 1) | z = 19,6: 3,40 |

Dónde queda un cable recto (el centro siempre en h = 10,500; el contacto es simétrico, a la misma d en las dos mordazas):

| Ø | Sobre los dientes: centro / contacto | Hueco al piso (apriete para llegar) | Contacto de abajo antes del redondeo / antes del final | Sobre las paredes lisas: centro / contacto |
|---|---|---|---|---|
| 2,8 | 2,10 / 1,78 | 0,70 (0,33) | 5,66 / 6,05 | 1,40 (toca el piso) |
| 3,0 | 2,54 / 2,19 | 1,04 (0,49) | 5,25 / 5,64 | 1,50 (toca el piso) |
| 4,0 | 4,71 / 4,25 | 2,71 | 3,19 / 3,58 | 3,41 / 2,95 |
| 4,5 | 5,80 / 5,28 | 3,55 | 2,16 / 2,55 | 4,49 / 3,98 |
| 5,0 | 6,88 / 6,31 | 4,38 | 1,13 / 1,52 | 5,58 / 5,00 |
| 5,2 | 7,32 / 6,72 | 4,72 | 0,72 / 1,11 | 6,01 / 5,42 |

Ø2,8 y Ø5,2 son Ø3,0 y Ø5,0 con los ±0,2 de la impresora. Con la ranura 0,4 más angosta (equivale a Ø5,4) el contacto queda en d ≈ 7,13, todavía sobre la pared recta.

Dimensiones críticas tocadas por los arreglos:

| # | Dimensión | Spec | Valor buscado | Medido | |
|---|---|---|---|---|---|
| 19 | Ventana, alto | 29 a 49 ±0,5 | 28,8 a 49,2 | desde z = 3,2: 28,80 a 49,20; en z = 2,85 (cara de la ficha): 28,88 a 49,12 | ✔ |
| 20 | Ventana, en z | abierta desde z = 2,4 | ídem, salvo los radios | piso en z = 2,400 entre 29,6 y 48,4; radios hasta z = 3,20 en los 0,8 mm de cada extremo. Paso de la ficha (13 × 8 corrida ±3,5: 29 a 49, z = 2,85 a 10,85) ∩ cuna = 0,000 mm³; el radio llega a z = 2,68 a 0,2 del extremo, 0,17 bajo la ficha | ✔ |
| 22 | Cable que acepta el anclaje | Ø3,0 a 5,0 | Ø2,8 a 5,2 | Ø2,8 a 5,2 apoyan en las dos mordazas (tabla) | ✔ |
| 23 | Zona del cable | z ≥ 16,4; h ≥ 6,0; s ≤ 48 | — | anclaje: z ≤ 28,400; h = 6,000 a 18,10; s ≤ 32,34. Poste: z ≤ 28,400; h ≥ 6,000; s ≤ 31,11 | ✔ |
| 24 | Anclaje | x entre −80 y −50 | −79,5 a −58,0 | −79,50 a −58,00 | ✔ |
| 25 | Gancho de salida | x entre +50 y +80 | uña 52,5–60,5; poste 71,5–79,5 | poste 71,50 a 79,50; uña sin cambios (corte x = 56,5 idéntico vértice a vértice; punta en h = 11,43) | ✔ |
| 26 | Radios de las guías | ≥ 10; ≥ 20 junto a la ficha | — | eje de la ficha al eje del cable en el anclaje: 40,1 (Ø3) a 40,9 (Ø5), antes 39,9: U de R ≈ 20. Del anclaje a la lengua: Ø5 sube de 10,5 a 14,5 en unos 24 mm (R ≈ 37); Ø3 de 10,5 a 13,84 en 20 mm (R ≈ 30). Uña–poste sin cambios (apoyo en h = 10,60) | ✔ |
| 27 | Raíces y alto | ≥ 3,0 × ≥ 8; ≤ 12 | — | mordaza de abajo 3,25 en h (3,35 en la capa) × 21,5; mordaza de arriba 3,40 × 21,5; poste sin cambios en la raíz; alto 12,00 | ✔ |

Resistencia de la mordaza de abajo (pared de 8 mm de alto en z; la flexión abre capas en la raíz, del lado de la ranura):

| Caso | Fuerza sobre la mordaza | Tensión entre capas en la raíz | Con la geometría anterior, mismo cálculo |
|---|---|---|---|
| Pulgar 30 N sobre Ø5,0, roce 0,3 | 28,7 N a 6,5 mm | 4,9 MPa | 5,1 MPa |
| Ídem, Ø5,2 | 28,7 N a 6,9 mm | 5,3 MPa | — |
| Ídem, sin roce (cota superior) | 65,2 N a 6,5 mm | 11,2 MPa | 12,5 MPa |
| 10 N directos en la punta (criterio de la dimensión 27: ≤ 10 MPa) | 10 N a 7,65 mm | 2,0 MPa | — |

Sección de la raíz: 21,5 × 3,25² / 6 = 37,7 mm³. La raíz es 0,22 mm más fina, pero el cable apoya 0,7 mm más adentro y el ángulo más abierto baja la fuerza de cuña: la tensión no sube. Flecha en el contacto con 28,7 N: 0,02 mm.

Otros controles:

- **Dientes:** en la pared de abajo, de x = −77,85 a −75,15 el diente pasa de d = 3,5–5,8 a d = 0,2–1,2: baja hacia el piso en dirección +x (PC). 4 por cara, alternados.
- **Traba por cuña:** tan 13,3° = 0,236 (antes 0,203). El cable se queda solo si su roce con el PLA supera 0,24. No se puede medir en el modelo: probar con el cable real, como ya pide la spec.
- **Poste y retención:** para pasar el labio, Ø5 tiene que subir su centro a 15,6 en el poste mientras la uña, a 11–19 mm, lo retiene en h ≤ 11,42. Para ponerlo alcanza con levantar el lado libre (el de la PC).
- **Voladizos:** más de 45°: 0,00 mm² en el anclaje, el poste y los rincones (pendiente máxima 45,0° / 45,0° / 0°). Total 20,25 mm², el techo del alojamiento (declarado, tope 30). `supports_needed` vacío.
- **`layers` y `check.json`:** los mismos 5 tramos finos que antes (z = 46,3 ×2, 47,7, 5,3–5,5 y 10,5), ninguno en lo que cambió. Islas: ninguna. Contacto con la cama 2652,1 mm², igual.
- **Paramétrico:** construyen sin ERROR `window_root_r=0.5`, `clamp_half_deg=12` y `post_lip=3.0`. `phone_t=10.5` da ERROR (hallazgo 3). Reconstruido con los valores por defecto al terminar: STL idéntico.

## Findings

1. **minor — El rincón de abajo de la ventana sigue vivo en 1,5 de los 4,0 mm de pared, sobre el chaflán de entrada del tramo de abajo (x = −83,6 a −82,1; z = 2,4).**
   Evidencia: techo del material por corte. En x = −84,0: z = 2,68 / 2,51 / 2,40 a 29,0 / 29,2 / 29,4 sobre el apoyo (radio 0,8). En x = −83,0, −82,5 y −82,2: z = 16,40 a 28,0 y 2,40 a 28,5, sin transición. En el rincón de arriba el radio está en los seis cortes (2,43 / 2,51 / 2,68 a 48,6 / 48,8 / 49,0). En `low_end(g)` el punto `(-wall, y_w0 - e)` no crece y `(-wall - e - g, y_w0 + g)` cae sobre la misma recta a 45°: esa cara no se desplaza. Es el extremo con más momento de la franja: con 5 N hacia el conductor en el tramo alto, unos 9 MPa nominales en la cara trasera de la franja (5 N × 24 mm / 13,06 mm³), a lo largo de las capas.
   Arreglo (opcional): desplazar también esa cara, perpendicular al chaflán, y recortar el resultado en x = −wall para que no entre en el hueco del celular. Así como está no impide imprimir ni usar.

2. **minor — Esquinas vivas en el piso de la ranura del anclaje, en la raíz de las dos mordazas.**
   Evidencia: el perfil liso tiene vértices en (d = 0,00; h = 9,25) y (0,00; 11,75), sin radio. Ahí la mordaza de abajo trabaja en tracción entre capas (4,9 MPa nominales con 30 N de pulgar) y ahora mide 3,25 en vez de 3,47.
   Arreglo: radio de 0,4 a 0,5 mm en las dos esquinas, como parámetro nuevo. Ningún cable llega ahí (Ø2,8 queda a 0,70 del piso y apoya en d = 1,78), mira hacia arriba en la cama y no agrega voladizo.

3. **minor — `phone_t=10.5` no construye limpio (hallazgo 5 de la revisión 1, sin tocar por decisión).**
   Evidencia: `build.py <part> --set phone_t=10.5 --quick` → `ERROR overhang: 47 mm² steeper than 45° in 3 region(s), 27 mm² of it flat ceilings`.
   Arreglo: derivar `body_z` de `lip_t + phone_t` o apoyar las bases del anclaje y la uña en la rampa real. No afecta la pieza con los valores por defecto.

4. **minor — Números fuera de `PARAMS` (hallazgo 6 de la revisión 1, sin tocar por decisión).**
   Evidencia en `model.py`: siguen `s_f + 20`, `20 * tan(half)`, `s_f + 4`, `4 * tan(half)`, `x1 - x0 - 6`, `Cylinder(r, 30)`, `groove(0.2, …)`, `in_wall = e + 0.5`, `over = 0.5`, `z_end = 60.0`. Nuevos: `range(0, 91, 15)` en el arco de los rincones y el `- 1.0` de `c_r`.
   Arreglo: pasar a `PARAMS` al menos la posición y la cantidad de dientes.
