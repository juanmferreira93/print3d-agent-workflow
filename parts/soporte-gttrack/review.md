<!-- print3d: stage=review status=approved updated=2026-12-29 -->

# Revisión 2 (delta): `prueba`, `encastre` y `soporte`

## Verdict

verdict: approved

`prueba` es byte a byte la misma que está en git HEAD: la impresión en curso sigue valiendo. Los hallazgos 1 y 4 de la revisión anterior están corregidos sin quitar material en ningún lado, y `encastre` tiene exactamente la misma canaleta y la misma inclinación de impresión que `soporte`: se puede imprimir ya. Quedan siete hallazgos menores; `soporte` sigue esperando los números A y B de `prueba` y el resultado de `encastre`.

## Checked

Cómo se midió (scripts propios en `/tmp/claude-0/s/705898644172/scratchpad/rev3/`, trimesh + shapely + manifold):

- Reconstrucción: `scripts/py scripts/build.py parts/soporte-gttrack --render` → sin ERROR, 17 s. Los tres STL salen con el mismo sha256 que los que había. `supports_needed` vacío e `islands` vacío en los tres cuerpos; ningún aviso `orientation`.
- Ejes de la canaleta (c, s, h) sacados **de cada malla**, no del modelo: h es la normal del grupo de caras más grande inclinado 37,3°; s y c salen del giro de 20° de la spec; el origen, del piso, de la cara del tope y de los dos flancos. El paso a ejes del caño lo armé solo con la spec (R, vertical real, 150 / 165 / 0).
- La cuna y el perno son las mallas reales de `soporte-celular-rs50/out/`, llevadas a (c, s, h) con la transformación de impresión de ese modelo y validadas sobre la propia malla: cola en h = 0,15 a 6,00, 41,13 / 29,43 de ancho, hasta s = 48,00; perno con eje en c = 0, s = 8, punta en h = −3,50.

Hallazgos anteriores

| # | Qué era | Medido ahora | |
|---|---|---|---|
| 1 | la boca trasera se abría desde s = 41,5 | boca de 30,04 (h = 5,98) hasta s = 44,9; 31,0 en s = 45,5; 32,0 en 46; 34,0 en 47; 35,8 en 47,9. Rieles planos de \|c\| = 15,0 a 29,2 hasta s = 45. Material agregado: 41,25 mm³ por flanco, en s = 41,5 a 48 | ✔ corregido |
| 2 | chaflán del tope sin anotar | la spec lo acepta ("Ajustes aceptados"); tope de s = 0,00 a 3,00, cara de freno entera de h = 0 a 6, canto de 1 × 1 | ✔ |
| 3 | el encaje no se probaba | existe `encastre` | ✔ |
| 4 | entalla en V de 48°, 11,5 mm | barrido de todas las aristas cóncavas: en HEAD hay una de 48° y 11,5 mm en (132, −24, 82); en la malla nueva no hay ninguna. Tres cortes perpendiculares a la entalla vieja: queda un quiebre obtuso de 139°. Relleno: 114,7 mm³ | ✔ corregido |
| 5 | `inclinacion` 15 y 20 dan ERROR | sigue igual, y ahora también en `encastre` | ✘ (hallazgo 5) |
| 6 | tramos finos sin explicar | siguen dos en `soporte`; `encastre` suma tres | ✘ (hallazgo 4) |
| 7 | modelo y textos | `m8_seat_d` y el comentario de `phone_h` corregidos; el resto sigue | ✘ (hallazgo 6) |
| 8 | notas para el setup | se actualizan en el hallazgo 7 | — |

`prueba`

| # | Spec | Buscado | Medido | |
|---|---|---|---|---|
| — | idéntica a la de git HEAD | diferencia 0 | STL: sha256 `e3e675bf…` en HEAD, antes y después de reconstruir. 3MF: mismos vértices y caras (cambia solo el encabezado). 46,80 × 27,00 × 58,00; 34,803 cm³ | ✔ |
| 1 | 35,8 ±0,1 | 35 + 2 × 0,4 | 35,80 (x = ±17,90); 36,63 en la cama por el chaflán | ✔ |
| 2 | 12,0 ±0,2 | 12,0 | 12,00 (y = 17,5 a 29,5) | ✔ |
| 3 | Ø11 en gota, a 30,0 | Ø11 | 11,00 de ancho; centros en z = 15,00 y 45,00; punta 7,78 sobre el centro | ✔ |
| 5 | 20 × 2,0 | igual | 20,00 × 2,00 | ✔ |
| 6, 7 | 13–15 abajo; ≤ 13 y ≤ 8 arriba | 15 / 13 / 8 | 15,00 / 13,00 / 8,00 | ✔ |
| 8, 9 | abrazo 15; costado 5–6 | 15 / 5,5 | 15,00 / 5,50; nada más allá de x = −23,4 | ✔ |

`encastre` contra `soporte`

| Qué | Buscado | Medido | |
|---|---|---|---|
| misma sección | diferencia 0 | booleana en ejes de la canaleta, zona de ranura y rieles (h = 0 a 6,5): `soporte − encastre` = 0,00 mm³ y `encastre − soporte` = 0,00 mm³. Zona del agujero del perno: 0,00 / 0,00 | ✔ |
| misma inclinación de impresión | h, s y c con la misma componente vertical | h = 0,79547 (37,30° de la vertical), s = −0,56944, c = 0,20726 en los dos cuerpos. Flancos a 24,6° y 45,2° en los dos, 375,5 mm² cada uno | ✔ |
| mismo giro sobre la cama | igual | 69,0° en `encastre`, 61,5° en `soporte` | ✘ 7,5° (hallazgo 2) |
| bajo el piso | — | igual hasta s ≈ 42; atrás `encastre` tiene menos porque lo corta la cama: 3,9 mm bajo el piso en la esquina más baja (c = −21, s = 48), contra ≥ 13,5 en `soporte`. No carga | ✔ |

Canaleta, medida en los dos cuerpos (cortes en s = 3,5 a 47,9, c = 0 y h = −0,5 a −4,9; mismos valores salvo donde se indica)

| # | Spec | Buscado | Medido | |
|---|---|---|---|---|
| 19 | 30,0 / 42,0 / 6,0 a 45°, ±0,1 | igual | 30,04 en h = 5,98; 36,00 en h = 3; 41,96 en h = 0,02; 6,00 de alto. Constante de s = 3,5 a 44,9 | ✔ |
| 20 | tope s = 0 a 3,0; abierta en s = 48 | igual | 0,00 a 3,00; abierta en 48,00; guía a 45° desde s = 45,0 | ✔ |
| 21 | gota Ø6,0, x = 0, s = 8,0 | igual | 6,000 de ancho, c = ±3,00; s = 5,00 a 12,24 | ✔ |
| 22 | ≥ 4,5 bajo el piso | 5,0 | 5,00 | ✔ |
| 23 | planos en h = 6,0 hasta \|x\| ≥ 29 | 29,2 | \|c\| = 15,0 a 29,2; h máximo de toda la malla 6,00 | ✔ |
| 25 | ≥ 6; ≥ 3 bajo el perno | 6,5 / 3,5 | `soporte`: ≥ 13,5 y 18,0. `encastre`: 18,0 bajo el perno; bajo el piso, ver arriba | ✔ |
| 30 | raíz ≥ 8,5 | 10,2 | 10,22 hasta s = 46; 9,0 / 8,6 en s = 47 y 7,8 / 6,6 en s = 47,9 (chaflán de la esquina, igual que en la revisión 1) | ✔ |

Montaje con las mallas reales, en los dos cuerpos (resultados idénticos)

| Qué | Medido | |
|---|---|---|
| cuna puesta | intersección 0,0 mm³ (en `soporte`, contra la pieza entera: brazo y C incluidos) | ✔ |
| cuna hacia atrás 0,1 a 90 mm, 16 posiciones | 0,0 mm³ en todas | ✔ |
| cuna hacia adelante | libre con 0,19; toca el tope con 0,25 (recorrido 0,20) | ✔ |
| juego de la cola | 0,285 a cada lado y hacia arriba (0,20 normal al flanco); 0,15 sobre el piso; apoya sobre los rieles | ✔ |
| perno puesto y hacia arriba 0,5 a 12 mm | 0,0 mm³; 0,349 radial; toca fondo recién 1,5 más abajo | ✔ |

`soporte`: que no se haya debilitado nada

| Qué | Medido | |
|---|---|---|
| HEAD − nuevo | 0,0 mm³: no se quitó material en ningún lado | ✔ |
| nuevo − HEAD | 197,2 mm³ en tres piezas: 114,7 (relleno de la entalla) y 2 × 41,25 (flancos, s = 41,5 a 48) | ✔ |
| C en su lugar (ejes armados desde la spec) | límites x = −23,400, y = 29,500, z = 0,000: dimensiones 31 y 32 se mantienen | ✔ |
| 1 a 7, 9 | mismos valores que `prueba`; abrazo 30,00 | ✔ |
| 27 | sobre z = 53,05 no hay nada entre x = 24 y 37,5; solo la lengüeta central (\|x\| ≤ 13) y el brazo | ✔ |
| 28, 29 | pared de 20,00; cuello en z = 30: 38,5 / 31,1 / 21,9 en x = 23,5 / 30 / 40 | ✔ |
| voladizos | máximo 45,2° (el flanco, 375,5 mm²; tope de la spec 420); 4741 mm² a 44,5° | ✔ |
| volumen y cama | 312,113 cm³; 185,71 × 184,86 × 130,43; 14 mm libres por lado | ✔ |

Las cargas no las volví a calcular: la geometría solo ganó material y la entalla, que era el punto máximo entre capas, ya no existe. Valen los valores de la revisión 1 (0,43 mm con 10 N; 3,0 y 1,33 MPa con 30 N).

Impresión de `encastre`

- 65,99 × 66,40 × 45,05 mm; apoyo 1814 mm² en una sola cara; centro de masa dentro del apoyo, a 4,9 mm de su borde. 226 capas de 0,2 mm: una sola pieza en todas, ninguna isla, ningún avance de más de 51°.
- La boca trasera es lo más bajo: el piso de la ranura empieza a 3,1 mm de la cama. En `soporte` la misma canaleta queda 85,4 mm más arriba.
- Voladizos: el flanco a 45,2° (igual que en `soporte`) y 2126 mm² a 44,5° en la base, que nacen de la cama.

Parámetros (copias en carpetas aparte, `build.py --set`, sin `--quick`)

- Los cuatro casos de la spec generan sin ERROR y 45° / 200 / 200 se detiene con el aviso de la cama. `giro=0`, `giro=22` con `caida_lateral=3`, `inclinacion=30` y `test_base=3` generan.
- `altura=180` con `alcance=150`: cambia la base de `encastre` (67,2 cm³), no su ranura ni su inclinación.
- `ch_mouth=30.4` con `ch_floor=42.4`: genera, la ranura se abre 0,2 por lado y la cuna sigue sin interferencia. Es el ajuste a usar si la prueba sale dura.
- `inclinacion` 15 y 20: ERROR (hallazgo 5).

## Findings

1. **minor** — `encastre` mide 65,8 cm³ contra los 40 orientativos. No conviene tocar el modelo. Evidencia: rieles y tope (h ≥ 0) son 8,0 cm³; el resto es la cuña que sostiene el piso a 37,3° sin soportes. El mismo cuerpo mide 32,4 cm³ con `inclinacion` 0, 41,7 con 20, 54,9 con 30 y 72 con 45: los 40 solo se alcanzan con poca inclinación. Acortar la canaleta deja sin probar la guía de entrada o el perno; angostar los rieles cambia lo que se prueba; ahuecar la cuña agrega voladizos y perímetros. Lo que se imprime es bastante menos que el modelo: estimado, sin laminar, 25 a 30 cm³ (31 a 37 g) con 10–15 % de relleno. Arreglo: ninguno en `model.py`; bajar el relleno en el laminador, y que la spec cambie el orientativo o lo quite.

2. **minor** — `encastre` y `soporte` no salen con el mismo giro sobre la cama: 69,0° y 61,5°. `bed_pose` busca el giro que menos cama ocupa para cada cuerpo por separado, aunque su descripción dice "los de `soporte`". La inclinación respecto de las capas es idéntica; cambian 7,5° la dirección de los flancos respecto de los ejes de la máquina y del ventilador. Efecto esperable sobre el encaje: despreciable. Arreglo: usar en `encastre` el ángulo de `soporte`, o girarlo −7,5° sobre Z en el laminador. Opcional.

3. **minor** — Lo que `encastre` predice y lo que no. Predice la forma de la ranura, el escalonado de las capas sobre piso, rieles y flancos, el flanco a 45,2° y el agujero del perno inclinado: todo eso es igual en los dos cuerpos. No predice:
   - la vibración: en `soporte` la canaleta se imprime a 85–130 mm de altura, en la punta de un brazo inclinado, sobre una cama que se mueve. Si los flancos salen más ásperos, el encaje queda algo más duro que en la prueba;
   - el calor de la cama: en `encastre` la boca trasera queda a 3–8 mm de la cama y puede salir apenas más cerrada que en `soporte`. Juega a favor: si entra en la prueba, entra en la pieza.
   Vale solo si los dos se imprimen con el mismo filamento, altura de capa, ancho de línea y velocidad, temperatura y ventilación de la pared exterior. Y vale para la `inclinacion`, el `giro` y la `caida_lateral` con que se generó: si el número A de `prueba` cambia la inclinación más de 2–3°, hay que reimprimirlo. Un cambio de `altura` o `alcance` no lo invalida.

4. **minor** — Tramos finos de `check.json` que la spec no explica:
   - `encastre` z = 27,7 a 28,3 y `soporte` z = 112,9 a 113,6 (0,25 mm): borde donde la punta de la gota del perno sale al piso inclinado, en (c, s, h) = (−0,5; 11,8; 0). El perno no apoya ahí. Puede dejar rebaba dentro de la ranura.
   - `encastre` z = 44,9 (0,45 mm) y `soporte` z = 130,2 (0,60 mm): punta de la esquina más alta del bloque, en (29,1; 0,7; 5,6). Las últimas tres capas miden 2,96, 0,92 y 0,24 mm². Sale como un grano, 0,4 mm por debajo del plano de los rieles.
   - `encastre` z = 32,9 (0,01 mm × 104 mm): no existe en la malla. Los cortes en z = 32,7, 32,9 y 33,1 dan un solo contorno limpio (625, 605 y 584 mm²).
   Arreglo: antes de probar la cuna, quitar con un cúter la rebaba de la gota y el grano de la esquina; si no, la prueba puede dar "duro" sin que lo sea la ranura. Opcional en el modelo: truncar esa esquina 1 mm.

5. **minor** — Sigue el hallazgo 5 anterior, y ahora alcanza a `encastre`. Evidencia: `--set inclinacion=15` → `ERROR thin-layer-wall` en `encastre` (0,05 mm, z = 18,3 a 23,3) y en `soporte` (0,09 mm, z = 134,3 a 137,1); con 20, lo mismo (0,06 y 0,01 mm). Con 0, 30, 37,3 y 45 no hay ERROR. Las fotos confirman 36 a 38°, así que no frena nada. Arreglo: corregir esa aleta del bloque o acotar el rango de `inclinacion` en la spec.

6. **minor** — Modelo y textos:
   - La spec sigue diciendo que el flanco llega a "unos 48° (380 mm²)"; mide 45,2° y 375,5 mm².
   - Siguen sin nombre los números que definen forma: `0.5` (corte de la pared bajo el piso), `e + 0.2` en la quilla, `2`, `8`, `10`, `5` en la cartela, `1.5` en el umbral del redondeo y `o = 1.0` en la ranura.
   - `bed_pose` dice "soporte no entra en la cama" también cuando el cuerpo es `encastre`.
   - Escalón cóncavo de 68° y 5,6 mm en la esquina trasera del bloque, bajo el riel, en (28,7; 47,2; −0,5). Ya estaba en HEAD; es una zona sin carga. Solo aspecto.

7. **minor** — Ajustes de impresión recomendados, para el setup. No hay perfiles de laminador en el taller; los pesos son estimados, sin laminar.

   | | `prueba` (en curso) | `encastre` | `soporte` |
   |---|---|---|---|
   | Cuándo | ya | ya | después de cargar A y B y de que `encastre` pase |
   | Orientación | como sale | como sale: **no** acostarla ni usar auto-orientar; opcional, girar −7,5° sobre Z | como sale, ya girada en diagonal |
   | Capa | 0,2 mm | 0,2 mm, **la misma que `soporte`** | 0,2 mm |
   | Perímetros | lo que tenga; con menos de 4, no pasar de "dos dedos" al apretar | 5, como `soporte` (con 3 ahorra unos 6 g y predice casi igual) | ≥ 5 |
   | Relleno | lo que tenga | 10–15 % | 20–25 %; macizo en el frente de la C (zona de los M8) y, si se puede, en los rieles |
   | Pared exterior | — | misma velocidad, temperatura y ventilación que `soporte` | lenta en los cantos a 44,5° y en la canaleta; bajar la aceleración en los últimos 50 mm de altura |
   | Ventilación | 100 % | 100 % | 100 % |
   | Soportes | no | no | no |
   | Borde (brim) | no | no (1814 mm² de apoyo) | 5 a 8 mm: el apoyo es una tira de 107 × 17,5 mm con 95 mm en voladizo; quedan 6 a 9 mm de cama por lado |
   | Plástico estimado | 34,8 cm³ de modelo | 25–30 cm³, 31–37 g | unos 150 cm³, 190 g |

   Cómo leer `encastre`: dejar enfriar, quitar rebaba y grano (hallazgo 4) y probar con la pieza en la mano, sin lijar los flancos. La cuna debe entrar desde la boca trasera, la que quedó contra la cama, y llegar al tope con la mano; el perno debe entrar desde arriba. Si entra forzada o no entra: subir `ch_mouth` y `ch_floor` lo mismo los dos (0,2 por vez) y reimprimir solo `encastre`. Si queda con juego que se nota, bajarlos igual. No imprimir `soporte` con un valor que no se haya probado.
