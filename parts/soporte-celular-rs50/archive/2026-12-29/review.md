<!-- print3d: stage=review status=approved updated=2026-12-29 -->

# Revisión: cuna para S23 Ultra sobre el arco RS50

## Verdict

verdict: approved

El modelo construye, encastra sin interferencia en `source/rs50_base_clean.3mf` (y en `antiwarp`) y cumple las 18 dimensiones críticas de la spec. Los 7 hallazgos son menores; el único que puede obligar a reimprimir algo es el ajuste del perno, y lo que se reimprime es el perno (0,4 cm³), no la cuna.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → 2 cuerpos, sin ERROR. `cuna` 177,29 × 69,55 × 47,88 mm, 48,65 cm³; `perno` 16,87 × 7,60 × 6,60 mm, 0,43 cm³. Los dos estancos, 1 cuerpo cada uno.
- Encastre: llevé `out/*.stl` a los ejes del arco (inversa de `to_print`, piso de la canaleta en Y = 21,75) y los intersequé con las mallas de `source/` (trimesh + manifold). Cortes en s = 4 … 47,5 y en h = −5 … 13,2 sobre las tres mallas.
- Hueco del celular: cortes `render.py --section` en z = 1.2, 5.4, 6, 10.6, 13; x = 0, 1.5, 6, 60, 83.3, −84, 88; y = −20, 10; y medición del material sobre rectas en esos cortes.
- Voladizos: normales de cada cara de las dos mallas, agrupadas por ángulo.
- Paredes: rayo desde 60 000 puntos de la superficie hacia adentro, más `layers` de `out/check.json`.

Interferencias, con todo montado:

| Par | Volumen | Dónde |
|---|---|---|
| cuna ∩ arco `clean` | 0,48 mm³ | solo el plano h = 6,00 (hombros apoyados en los rieles, caras coplanares) |
| cuna ∩ arco `antiwarp` | 3,9 mm³ | ídem, solo h = 6,00 |
| perno ∩ arco | 0,00 mm³ | — |
| perno ∩ cuna | 0,92 mm³ | x = 4,55 a 4,70, los dos nervios (la interferencia buscada) |

Arco, medido en `source/rs50_base_clean.3mf`: canaleta ±21,00 en el piso y ±15,00 en la boca, 6,00 de alto; tope s = 0 a 3,00; fin en s = 48,017; agujero en gota Ø5,999, x = 0,000, s = 5,000 a 12,243, pasante; espesor bajo la canaleta 4,40; nada del arco por encima de h = 6,00.

| # | Dimensión | Spec | Valor buscado | Medido | |
|---|---|---|---|---|---|
| 1 | Cola: ancho abajo / hombro | 41,13 / 29,43 ±0,1 | ídem (copia del ajuste original) | 41,130 / 29,430 (vértices ±20,565 y ±14,715) | ✔ |
| 1 | Holgura contra la canaleta | `sliding`, 0,20 por lado como el original | 0,20 perpendicular a la cara | 0,285 horizontal = 0,20 perpendicular; 0,15 contra el piso | ✔ (0,05 menos que el `sliding` genérico de 0,25; lo fija la spec) |
| 2 | Cola: alto | 5,85 ±0,1 | h = 0,15 a 6,00 | 0,150 a 6,000 | ✔ |
| 3 | Cola: tramo | s = 3,2 a 48,0 | ídem | 3,20 (en h = 6; 3,258 en h = 5,9 por la rampa) a 48,000 | ✔ |
| 4 | Agujero del perno en la cuna | Ø6,0 ±0,1; x = 0; s = 8,0 | ídem | Ø6,000; x = 0,000; s = 5,000 a 12,243, gota hacia +s | ✔ |
| 5 | Perno: Ø del vástago | 5,5 ±0,1 | ídem | 5,499; cara plana a 1,900 del eje (quedan 267°) | ✔ |
| 4+5 | Ajuste perno–agujeros según `tolerances.yaml` | `sliding` | Ø5,5 + 2 × 0,25 + 0,3 (agujero horizontal) = Ø6,3 | Ø6,000 en la cuna y Ø5,999 en el arco | ✘ → hallazgo 1 |
| 6 | Retención de la cabeza | interferencia 0,1–0,2 | 0,15 en los nervios | 0,150 (alojamiento hasta x = 4,550; nervios hasta 4,700); 0,25 por lado en s; 0,00 del lado plano | ✔ (ver hallazgo 2) |
| 7 | Perno dentro del arco | 3,5; nunca > 3,9 | punta en h = −3,5 | −3,500; quedan 0,90 hasta la cara interna | ✔ |
| 8 | Cabeza bajo el apoyo | hundida 0,2–0,8 | 0,4 | 0,40 (tope de la cabeza a 14,00 del eje; apoyo a 14,40) | ✔ |
| 9 | Inclinación | 15° ±0,5 hacia +s | 15,0° | 15,0° (base de la cola: 10,723 / 40,009 = tan 15,0°); el borde superior va hacia +s | ✔ |
| 10 | Juego en espesor | 0,4–0,8 sobre 8,9 | 0,4 / 0,6 / 0,8 | labios hasta z = 2,40; apoyo derecho arranca en z = 11,70, inferior en 11,90, izquierdo en 11,30 (+0,8 con el celular contra la derecha) | ✔ |
| 11 | Largo del hueco | 163,4 + 0,4 rígido; resorte invade 1–2 y cede 0,4 más | paredes en ±82,1; contacto en 80,2 | −82,100 y +82,100; resalte en 80,200 (invade 1,50); hoja 1,60 × 11,0; 2,586 libres detrás | ✔ |
| 12 | Labios sobre la pantalla | ≤ 3,0 | 2,8 / 2,5 | laterales hasta ±79,30 (2,8 desde la pared); inferior 2,50 | ✔ |
| 13 | Apoyos traseros | ≤ 3,0 | 2,8 | 2,80, cara a 45°, remate recto de 1,7 a 2,3 | ✔ |
| 14 | Pared USB-C (−x) | ≤ 28 | 26 | 26,00 sobre el apoyo; 4,00 de espesor | ✔ |
| 15 | Pared opuesta (+x) | 55–60 | 57 | 57,00; 4,50 de espesor; quedan 21,1 de celular libres | ✔ |
| 16 | Frente | nada delante de s = 0 | — | s mínimo = 0,129 | ✔ |
| 17 | Material entre apoyo y hombro | ≥ 4 | — | 5,2 en el punto más fino (5,42 en y, z = 11,9) | ✔ |
| 18 | Ancho total | ≤ 193,6 | — | 177,29 | ✔ |

Otros controles:

- **Lados:** pared baja en −x (derecha del conductor), pared alta y resorte en +x, labios en z = 0 a 2,4 (cara que mira al conductor), cola hacia +z. Coincide con la tabla de ejes de la spec y con `phone_cradle.3mf` (su piso para el celular queda del lado del tope, s = 0 a 12,4).
- **Voladizos:** caras a más de 45,5°: 20,5 mm² en la cuna y 0 en el perno. Es el techo del alojamiento de la cabeza (75°, z = 10,17 a 10,99, puente de 6,45 mm entre dos paredes), declarado en la spec y bajo su tope de 30 mm². El título del render dice 745 mm² porque cuenta las caras a 45° exactos: apoyos traseros 755 mm², rampa de la cola 232 mm², chaflanes. Techo de la gota a 43°. `supports_needed` vacío; `orientations`: −Z es el lado con menos voladizo (20,5 contra 1366 o más).
- **Capas y cargas:** tensión entre capas solo en la lengua trasera: 1,2 MPa en s = 40 y 1,35 MPa en s = 46 con 1 N·m (módulo resistente 819 y 739 mm³ medidos en el corte). Brazos, travesaño, labios y hoja flexan a lo largo de las capas. Perno acostado, capas a lo largo del eje.
- **Paredes:** ninguna pared sostenida bajo 1,2 mm en la cuna. Los puntos bajo 1,2 del rayo son los filos a 45° de la cola y el filo del hallazgo 4. Nervios del perno: 0,80 mm (2 líneas), previstos en la spec #6.
- **Cama:** contacto 2169 mm² (cuna) y 71,7 mm² (perno); entra con 18 mm de margen por lado en 214 mm. Islas: ninguna. La cola arranca del hombro en z = 3,09.
- **Paramétrico:** construyen `phone_l=158`, `phone_t=10.5`, `tilt=10`, `tilt=20`, `leaf_t=1.8`, `leaf_t=2.0`, `left_h=60`, `hole_d=6.3`, `pin_d=5.3`. `rest_y=16` construye pero pasa el tope de voladizo (31 mm²). Reconstruido con los valores por defecto al terminar.

## Findings

1. **minor — El perno de PLA Ø5,5 va en dos agujeros Ø6,0 que se imprimen horizontales, sin el extra de `tolerances.yaml`.**
   Evidencia: corte en h = 7 de la cuna → gota de 6,000 de ancho; corte en h = −2 del arco → 5,999; vástago 5,499. `tolerances.yaml`: `sliding` 0,25 por lado y `horizontal_hole_extra_d` 0,3 → para Ø5,5 haría falta Ø6,3. Queda 0,10 por lado según esos números genéricos. El modelo respeta la spec (#4 y #5); la spec copió el Ø5,5 de un perno de TPU, que cede, y el nuestro es rígido. El agujero del arco no se puede tocar.
   Arreglo: no hace falta cambiar la cuna. La prueba de 15 mm de la spec ya incluye el frente de la cola, el agujero y el alojamiento: sirve para probar también la cola en el arco y el perno. Si el perno no entra a mano, reimprimir solo el perno con `build.py <part> --set pin_d=5.3` (probado: construye y la cuna no cambia). Si se prefiere dejarlo resuelto antes, bajar `pin_d` a 5,2–5,3 y corregir la spec #5.

2. **minor — La cabeza del perno entra sin margen de un lado y con el techo en puente del otro.**
   Evidencia: corte en h = 8,6 → alojamiento x = −1,900 a 4,550, cabeza x = −1,900 a 4,700: 0,00 de holgura del lado plano más 0,15 de interferencia, sobre una precisión de impresora de ±0,2. El techo del alojamiento (s = 12,05) es el puente de 20,5 mm² a 75°: si cuelga 0,2–0,3 mm se come la holgura de 0,25 en s. Los nervios no tienen chaflán de entrada y el alojamiento tampoco.
   Arreglo: chaflán de entrada de 0,3–0,4 mm en el extremo inferior de los nervios y 0,15 más de holgura del lado +s del alojamiento. Si ya está impresa y queda duro o flojo, reimprimir solo el perno: `--set rib_h=0.3 --set head_interference=0.05` (más flojo) o `--set rib_h=0.5 --set head_interference=0.25` (más firme); las dos combinaciones dejan el alojamiento en 4,55 (probado).

3. **minor — La fuerza del resorte queda en el piso del rango pedido (2–4 N).**
   Evidencia: hoja medida 1,60 × 11,0 mm, 26,6 mm de la raíz al contacto → 1,80 N/mm con E = 3000 MPa. Con el celular contra la pared derecha la flecha es 1,1 mm (borde en 81,3; resalte en 80,2) → 2,0 N; con E = 2300 MPa, 1,5 N. Deformación 0,37 % en trabajo y 0,64 % a tope: cumple el ≤ 1 %.
   Arreglo: `leaf_t=1.8` da unos 2,8 N con 0,72 % a tope (construye). Opcional: sin resorte el celular igual queda retenido.

4. **minor — Capas finas de `check.json` que la spec no explica: el remate trasero de la cola.**
   Evidencia: `layers.thin` → z = 46,3, x = ±18,7, línea de 0,25 × 8,3 mm (dos veces) y z = 47,7, 0,70 × 41,4 mm. Son la cresta del extremo trasero: la cara s = 48 queda a 15° de la horizontal, así que la torre termina en cuña y esa cara sale escalonada (0,75 mm por capa). No carga ni encastra. Las otras dos sí están explicadas en la spec: z = 5,3–5,5 (0,22 mm, filo donde la rampa abre el agujero; el corte x = 1.5 lo muestra) y z = 10,3 (primera pasada del techo del alojamiento).
   Arreglo: aceptar. Si se quiere prolijo, rematar el extremo con un corte horizontal de impresión dentro de la tolerancia de −0,3 de la spec #3.

5. **minor — Falta el chaflán contra la cama en la zona del resorte.**
   Evidencia: el contorno en z = 0,02 y en z = 1,2 es idéntico en la hoja y en su ranura (x = 81,1 a 86,7), mientras el resto del perímetro entra 0,5. La spec pide 0,4–0,6 en el borde de cama. Las separaciones medidas (1,40 delante de la hoja, 2,59 detrás, 2,6 sobre la punta) alcanzan para que la pata de elefante no la suelde, y el celular empieza en z = 2,4.
   Arreglo: chaflán de 0,4 en los bordes de cama de la hoja y la ranura, o aceptar.

6. **minor — Muesca en V de 0,5 mm en la punta de las dos paredes, en los primeros 2,4 mm.**
   Evidencia: cortes z = 0,02 y z = 1,2 en x ≈ 83,1–83,6, y ≈ 35,2–35,7 (pared izquierda) y en x ≈ −83,5, y ≈ 4,2 (derecha). En `_grip` el labio solapa 1 mm dentro de la pared y el chaflán de entrada mide `entry` = 1,5: queda un triángulo sin cubrir. Solo estética, en la cara que mira al conductor.
   Arreglo: solapar el labio `entry` o más (`w + e` en lugar de `w + 1`).

7. **minor — Números sueltos en `model.py`, fuera de `PARAMS`.**
   Evidencia: `over = 0.5`, `slot_in = 1.4`, `z_end = 60.0`, `rest + 9`, `seat + 15`, radio `0.65` en la raíz de la hoja, `1.5 * rise`, `+ 1 … + 0.8` en `tip_y`, `y1 - 4` y `0.75` en la entrada del labio, `- 1.0` en `c_r`, `x_pocket - 0.1`, chaflán `0.4` y `Pos(-4, 0, 0)` en el perno. Además `rest_y=16` pasa el tope de voladizo sin aviso en el modelo.
   Arreglo: pasarlos a `PARAMS` con su motivo, al menos `slot_in`, el radio de la raíz y el chaflán del perno.
