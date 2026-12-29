<!-- print3d: stage=review status=approved updated=2026-12-29 -->

# Revisión: soporte fijo para el caño del GT Track (`prueba` y `soporte`)

## Verdict

verdict: approved

**`prueba` se puede imprimir ya**: es idéntica a la versión archivada, cumple las dimensiones 1 a 9 y no depende de la inclinación. `soporte` cumple la spec con los valores por defecto y no tiene nada que impida imprimirlo o usarlo; quedan ocho hallazgos menores, y su impresión sigue esperando la foto de costado que confirme los 37,3° y los números A y B de la prueba.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py parts/soporte-gttrack --render` → sin ERROR; los dos STL salen idénticos byte a byte a los que había (sha256). `prueba` 46,80 × 27,00 × 58,00 mm, 34,803 cm³; `soporte` 185,71 × 184,86 × 130,43 mm, 311,916 cm³. Estancos, 1 cuerpo cada uno, `supports_needed` vacío.
- Cortes con `render.py --section` (z = 0.1, 15, 30, 45, 56; y = 18.5, 28; x = 0 en `prueba`) y cortes propios con trimesh + shapely, en tres sistemas: ejes del caño, ejes de la canaleta (r = derecha de la cuna, s, h) y ejes de la pared del brazo (u a lo largo, d en el espesor).
- Los ejes de montaje los calculé aparte, desde la spec (R, vertical real, giro). Coinciden con `model.frame()` y con `asm.py` (diferencia máxima 0,0). La posición de la cuna en `asm.py` la validé contra su malla: la cola queda en h = 0,15 a 6,00, con 41,13 / 29,43 de ancho, termina en s = 48,00 y su agujero coincide con el de la canaleta. La placa y las cabezas las armé yo, no usé las de `asm.py`.
- Interferencias: booleanas (manifold) entre `soporte`, la cuna, el perno, el caño y la placa.
- Capas: las 652 capas de 0,2 mm de `soporte` y las 290 de `prueba`, buscando tramos finos, islas y avances de más de 51° entre capas. `check.py` corta cada 0,326 mm en esta pieza.
- Voladizos: ángulo de cada cara, por área.

`prueba`

| # | Spec | Buscado | Medido | |
|---|---|---|---|---|
| — | idéntica a la archivada, 34,8 cm³ | diferencia 0 | resta booleana en los dos sentidos: 0 mm³; vértices iguales; 34,803 cm³ | ✔ |
| 1 | 35,8 ±0,1 | 35 + 2 × 0,4 | 35,80 (x = ±17,90); 36,70 en la cama por el chaflán | ✔ |
| 2 | 12,0 ±0,2 | 12,0 | 12,00 (y = 17,5 a 29,5) | ✔ |
| 3 | Ø11 en gota, a 30,0 | Ø11; M8 + 0,4 + 0,3 = 8,7 mínimo | 11,00 de ancho, punta 7,78 sobre el centro; centros en x = 0, z = 15,00 y 45,00 | ✔ |
| 4 | asiento ≥ Ø25 | Ø25 plano | cara plana desde z = 2,0 (13,0 bajo el tornillo inferior) hasta 58,0 (13,0 sobre el superior); a z = 55 la lengüeta mide ±11 y el círculo ±7,5; la flecha queda a 15,5 del centro más cercano | ✔ |
| 5 | 20 × 2,0, todo el largo | 20 × 2,0 | 20,00 × 2,00, de z = 0 a 58 | ✔ |
| 6 | 13 a 15 | 15 | 15,00 | ✔ |
| 7 | ≤ 13; costados ≤ 8 | 13 y 8 | 13,00 y 8,00 | ✔ |
| 8 | 15 en `prueba` | 15 | 15,00 (y = 2,5 a 17,5) | ✔ |
| 9 | 5 a 6, sin salientes | 5,5 | 5,50; nada más allá de x = −23,4 | ✔ |

Capas: ningún tramo fino, ninguna isla. Voladizo 0 mm².

`soporte`

| # | Spec | Buscado | Medido | |
|---|---|---|---|---|
| 1–7, 9 | iguales a `prueba` | mismos parámetros | mismos valores; apoyo contra el caño 829,5 mm² y canal 952,0 mm² en los dos cuerpos | ✔ |
| 8 | 25 a 32 | 30 | 30,00 (y = −12,5 a 17,5) | ✔ |
| 19 | 30,0 / 42,0 / 6,0 a 45°, ±0,1 | igual | 30,02 / 41,98 / 6,00; medio ancho 15, 16, 18, 21 en h = 6, 5, 3, 0. **Solo de s = 3,0 a 41,5**: después la boca mide 31,0 (s = 42), 37,0 (45), 41,0 (47) y 42,8 (47,9) | ✘ atrás (hallazgo 1) |
| 20 | tope s = 0 a 3,0 hasta h = 6,0; abierta en s = 48 | igual | cara del tope en s = 3,00, entera de h = 0 a 6; arriba el tope va de s = 0,99 a 3,00 y el frente llega a h = 5,0; abierta en 48,00; la cuna llega al tope con 0,20 de recorrido | ✘ canto (hallazgo 2) |
| 21 | gota Ø6,0, punta a +s, x = 0, s = 8,0 | igual | Ø6,00, centro en r = 0,00, s = 8,00; punta en s = 12,24 | ✔ |
| 22 | ≥ 4,5 | 5,0 | 5,00; el perno baja 3,5 y recién toca a 1,5 más | ✔ |
| 23 | planos en h = 6,0 hasta \|x\| ≥ 29; nada más alto | 29,2 | \|r\| = 15,0 a 29,2 de s = 1,0 a 41,5; h máximo de toda la pieza 6,000 | ✔ con los dos cortes |
| 25 | ≥ 6; ≥ 3 bajo el perno | 6,5 y 3,5 | ≥ 12,6 bajo el piso (rayos cada 0,7 mm); ≥ 17,1 bajo el agujero | ✔ |
| 27 | sobre z = 53, x ≥ 37,5 | 37,5 | x mínimo 45,7 en z = 53,05 y 71,8 en z = 62; intersección con placa + cabezas de 15 mm: 0 mm³ | ✔ |
| 28 | ≥ 18 | 20 | 20,00 entre caras; chaflanes de 2 solo en los cantos | ✔ |
| 29 | toda la altura, unida al frente | 53 | pared de 53,0 de alto de u = 0 a 37; cuello en z = 30: 38,5 mm (x = 23,5), 31,1 (x = 30), 21,9 (x = 40) | ✔ |
| 30 | ≥ 8,5 | 10,2 | 10,21 de s = 3 a 46; 8,6 a 9,0 en s = 47 y 6,2 a 7,4 en s = 47,9, donde el flanco ya no agarra | ✔ |
| 31 | horizontal ±0,2° | 0° | normal del piso a 0,01° de la vertical real | ✔ |
| 32 | altura, alcance, fondo ±0,5 | 150 / 165 / 0 | origen de la canaleta igual al cálculo propio; centro del hueco de la cuna en s = 19,0, h = 50,24 (apoyo en y = −21,3, labio de 2,4) → 150,0 / 165,0 (+0,2) / 0,0 | ✔ |
| 33 | h ≤ 1 fuera de la canaleta | ≤ 1 | h máximo −0,50 | ✔ |

Montaje, con las mallas reales de la cuna y el perno:

- `soporte` ∩ cuna = 0 mm³ y `soporte` ∩ perno = 0 mm³. Cuna hacia atrás de 0,5 a 90 mm: 0 en todo el recorrido. Perno hacia arriba: 0.
- Juegos: 0,285 hacia arriba antes de que agarre la cola, ±0,285 de costado (0,20 normal a cada flanco), 0,35 radial en el perno.
- `soporte` ∩ caño de 35 = 0 mm³. Nada pasa de y = 29,5: las cabezas y arandelas de los M8 quedan libres.

Cargas, con valores por defecto:

- Volví a correr el cálculo por elementos del modelador (`fe.py`, macizo, E = 3000) después de revisar sus ejes y apoyos: **0,43 mm** con 10 N (tope 1,0); con 30 N, 3,0 MPa a lo largo de las capas (tope 20) y 1,33 MPa entre capas (tope 5), en (128, −24, 82) de los ejes del caño.
- A mano: columna bajo la canaleta 0,15 MPa cada 10 N (20 × 70 mm); rieles cerca de 3 MPa con 30 N; arandela 5,4 MPa a 1900 N (351 mm²); contra el caño 4,6 MPa a 3800 N. Todo bajo 8 MPa.
- Con 250 N por tornillo: desliza con 125 N (carga ≤ 11 N); vuelco 13,5 N·m contra 1,9; giro sobre el eje de los tornillos 2,5 N·m contra 1,6, y si patina los costados lo frenan a los 0,4 mm.
- Capas perpendiculares al caño: el brazo trabaja a lo largo de las capas. El borde inferior que sube a 44,5° lleva menos de 0,5 MPa con 30 N.

Impresión de `soporte`:

- Voladizos: 0 mm² a más de 45,5°. El máximo es el flanco derecho de la canaleta, 352 mm² a 45,15°. Hay 4809 mm² a 44,5° (canto inferior del brazo y ensanche bajo la canaleta), todos apoyados desde abajo: ninguna isla ni avance mayor de 51° en las 652 capas.
- Cama: 185,7 × 184,9 en 214 × 214, 14 mm libres por lado; 130,4 de alto. Apoyo 2523 mm²; el centro de masa cae dentro del apoyo, a 9 mm de su borde.
- Canto trasero del brazo en la cama, donde el chaflán de 0,5 se junta con el de 2 (u = 103 a 105): una sola faceta de transición de 0,74 mm² a 29,7°. Capas de z = 0,01 a 3,0 sin puntas ni tramos finos. Correcto.
- Chaflán de cama de 0,46 × 0,50 en las caras que tocan el caño.

Volumen: los 312 cm³ son de modelo, no de plástico. Con 5 perímetros y 20 % de relleno son unos 150 cm³ (cerca de 190 g): 493 cm² de superficie mandan más que el volumen. El tamaño lo fijan imprimir sin soportes y la flecha, no la resistencia. Ventanas en la pared ahorrarían unos 5 cm³ reales y abrirían una sección que hoy resiste torsión; bajar a 18 mm ahorra otro tanto y quita un 27 % de rigidez. No conviene achicar.

Parámetros (copia en una carpeta aparte, `build.py --set`): los cuatro casos de la spec generan sin ERROR (226, 297, 330 y 350 cm³) y 45° / 200 / 200 se detiene con el aviso de la cama. `arm_t=18` genera. Ver hallazgo 5.

## Findings

1. **minor** — La boca de entrada trasera corta 6,5 mm de canaleta, no 0,5. `ch_lead=0.5` es solo lo que la V pasa del piso; en planta la V arranca en s = 26,5 y abre los flancos desde s = 41,5. Evidencia: boca de 30,02 hasta s = 41,5 y 37,0 / 41,0 / 42,8 en s = 45 / 47 / 47,9; con la cuna 1 mm arriba, el solape cola–riel por corte baja de 6,94 mm² (s ≤ 41) a 2,44 (s = 45) y a 0 desde s = 47; el apoyo de la cuna sobre los rieles en s = 41,5 a 48 queda en 72 mm² contra 114 sin el corte. No falla: el toque levanta el frente, que está entero, y atrás la cuna apoya con menos de 5 MPa en un golpe de 30 N. Arreglo: acortar la V para que la boca se abra recién desde s ≥ 45, o que la spec anote en las dimensiones 19, 20 y 23 que valen hasta s = 41,5.

2. **minor** — El chaflán de 1 × 1 mm del canto delantero del tope cambia la dimensión 20. Evidencia: arriba el tope va de s = 0,99 a 3,00 y su frente llega a h = 5,0; la cuna pierde 29 mm² de apoyo de 1235. La cara que frena la cola (s = 3,00) está entera. Se acepta como está; falta anotarlo en la spec.

3. **minor** — El encaje más justo de la pieza no se prueba antes de la impresión larga. La cola tiene 0,20 mm de juego normal por flanco, la canaleta se imprime inclinada 37,3° y uno de sus flancos queda a 45,15°, con `tolerances.yaml` sin calibrar. `prueba` no lo cubre (pregunta abierta 6). Si queda duro se lima; si el flanco cuelga más de 0,3 mm hay que trabajarlo dentro de la ranura. Arreglo: un tercer cuerpo chico con el bloque de la canaleta y unos 15 mm de pared, en la misma inclinación, para probar la cuna y el perno.

4. **minor** — Entalla en V de 48°, de 11,5 mm de largo, donde el chaflán del canto superior del brazo pasa por debajo del ensanche delantero de la canaleta: de (126, −24, 80) a (137, −25, 84) en ejes del caño. Corre casi paralela a las capas, del lado que el toque estira, y es donde el cálculo da el máximo entre capas (1,33 MPa con 30 N; con la arista viva puede duplicarse o triplicarse, todavía bajo 5). Arreglo: no achaflanar el canto del brazo en el tramo que cubre el bloque, o rellenar esa cuña.

5. **minor** — El rango de `inclinacion` no genera bien en todo su recorrido. Evidencia: con `inclinacion=15`, `ERROR thin-layer-wall` (0,13 mm de ancho, z = 134,0 a 137,1); con 20, lo mismo (0,02 mm, 13,5 mm de largo, z = 132,1 a 138,3). Con 5, 10, 25, 30, 33, 35, 40, 42 y 45 no hay ERROR, y entre 5° y 35° el flanco pasa de 45,5° (352 mm², dentro del tope de 420). Solo importa si la foto desmiente los 37,3°. Arreglo: corregir esa aleta del bloque o acotar el rango en la spec. `--quick` no hace el control por capas: probar el rango sin esa opción.

6. **minor** — Los tres tramos finos de `check.json`, que la spec no explica:
   - z = 112,9 a 113,6, 0,23 mm: borde del agujero del perno, en la punta de la gota, donde sale al piso inclinado. No apoya el perno; puede quedar con rebaba.
   - z = 118,47, 0,01 mm × 100 mm: no existe en la malla. Los cortes en z = 118,2, 118,47 y 118,8 dan un solo contorno limpio (613, 585 y 553 mm²); es un artefacto del corte.
   - z = 130,2, 0,60 mm: punta de la esquina más alta del bloque, donde se juntan tres chaflanes. Las últimas capas miden 5,2, 2,7 y 0,7 mm². Sale como un grano; se lima si sobresale del plano de los rieles. Arreglo opcional: truncar esa esquina 1 mm.

7. **minor** — Modelo: `m8_seat_d` está en `PARAMS` y no se usa. Números sin nombre que definen forma: `0.5` (la pared se corta 0,5 bajo el piso; de ahí sale la dimensión 33), `e + 0.2` en la quilla, `2`, `8`, `10`, `5` en la cartela y `1.5` en el umbral del redondeo. El comentario de `phone_h` dice que la spec da ≈ 49 y la spec dice ≈ 50,2. La spec habla de un flanco a unos 48° y 380 mm²; con los valores por defecto mide 45,15° y 352 mm².

8. **minor** — Para el setup de `soporte`, no para el modelo:
   - Borde (brim) de 5 a 8 mm, al menos en la punta del apoyo del brazo y en las esquinas de la C: el apoyo es una tira de 107 × 17,5 mm con 95 mm de pieza en voladizo más allá de su punta.
   - La flecha de 0,43 mm es con la pieza maciza. Con 5 perímetros y poco relleno se acerca al tope de 1,0: usar ≥ 5 perímetros y ≥ 20–25 % de relleno en el brazo, y la zona de los M8 maciza.
   - Ventilación al máximo y perímetros exteriores lentos en el canto inferior del brazo: 127 mm de largo a 44,5°.
