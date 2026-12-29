<!-- print3d: stage=review status=changes-requested updated=2026-12-29 -->

# Revisión: cuna RS50 con brazo derecho alto, ventana USB-C y cable por atrás

## Verdict

verdict: changes-requested

La interfaz con el arco no cambió y el brazo, la ventana, la franja y el resorte miden lo que pide la spec. El anclaje del cable no cumple la dimensión 22: un cable de Ø4,6 a 5,0 no llega a apoyar en la mordaza de abajo, y el cable del usuario no está medido.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → 2 cuerpos, sin ERROR. `cuna` 184,69 × 69,55 × 47,88 mm, 53,397 cm³; `perno` 16,87 × 7,60 × 6,60 mm, 0,412 cm³. Estancos, 1 cuerpo cada uno. `check.json` idéntico al que dejó el modelador.
- Interfaz: construí `archive/2026-12-29/model.py` aparte, llevé los dos STL a los ejes montados (inversa de `to_print`) y los corté en s = 4, 10, 20, 30, 40 y 47,5. Además intersequé cuna y perno con `source/rs50_base_clean.3mf` y `rs50_base_antiwarp.3mf` (trimesh + manifold; arco: X = x, Y = h + 21,75, Z = s, verificado en la canaleta: ±21,00 en el piso, ±15,00 en la boca).
- Cortes `render.py out/soporte-celular-rs50-cuna.stl --section`: z = 1.2, 6.85, 14, 22, 27; x = −68.75, 56.5, 75.5, 0. Sobre esos cortes y otros (z = 0,02 a 16,3; x = −93 a −79,2) medí el material a lo largo de rectas.
- Anclaje: 74 cortes en x entre −77,9 y −59,6. Con su unión (lo que ve un cable recto: dientes) y su intersección (paredes lisas) busqué dónde queda apoyado un círculo de cada diámetro.
- Paredes: rayo hacia adentro desde 40 000 y 120 000 puntos de la superficie, más `layers` de `check.json`. Voladizos: normales de cada cara.

Hallazgos de la revisión anterior:

| # | Qué se decidió | Medido | |
|---|---|---|---|
| 1 | Perno Ø5,3 | Ø5,300; cara plana a 1,900 del eje; agujeros Ø6,000 sin cambios. Quedan 0,35 por lado (los valores genéricos piden 0,40) | ✔ |
| 2 | Chaflán en los nervios y +0,15 del lado +s | nervios hasta x = 4,40 en h = 8,55, 4,55 en 8,70 y 4,70 desde 8,90; alojamiento s = 3,95 a 12,20 con cabeza 4,20 a 11,80 (0,25 / 0,40); techo en puente 20,2 mm² | ✔ |
| 3 | Hoja de 1,8 mm | x = 82,50 a 84,30 (1,80), z = 0 a 11,0; 2,586 libres detrás; ranura delantera 1,40. Con E = 3000 MPa: 2,56 N/mm, 2,8 N con 1,1 mm, 0,42 % en trabajo y 0,73 % a tope | ✔ |
| 4 | No se toca | siguen en `layers.thin`: z = 46,3 (dos líneas de 0,25) y z = 47,7 (0,70 × 41,4) | aceptado en la spec |
| 5 | No se toca | hoja sin chaflán de cama; separaciones 1,40 y 2,586 | aceptado en la spec |
| 6 | Sin muesca en las puntas | un solo tramo de material en z = 0,02, 1,2 y 2,3 en las puntas de las tres paredes (y = 27,5 a 28,79 y 55,5 a 56,9 sobre el apoyo) | ✔ |
| 7 | Parcial | `slot_in`, `leaf_root_r` y `pin_foot` están en `PARAMS` | ✔ (ver hallazgo 6) |

Interferencias, todo montado:

| Par | Volumen | Dónde |
|---|---|---|
| cuna ∩ arco `clean` | 0,479 mm³ | solo el plano h = 6,00, \|x\| < 29 (igual que antes) |
| cuna ∩ arco `antiwarp` | 3,945 mm³ | ídem |
| perno ∩ arco | 0,000 mm³ | — |
| perno ∩ cuna | 0,858 mm³ | x = 4,55 a 4,70, los dos nervios |
| cuna nueva − cuna archivada, zona \|x\| < 30, h < 14,5 | 0,000 mm³ | no se agregó material |
| cuna archivada − cuna nueva, misma zona | 3,699 mm³ | h = 8,5 a 11,8, s ≥ 12,05: holgura +s del alojamiento y chaflán de la lengua |

Dimensiones críticas:

| # | Dimensión | Spec | Valor buscado | Medido | |
|---|---|---|---|---|---|
| 1 | Cola: ancho abajo / hombro | 41,13 / 29,43 ±0,1 | ídem | ±20,515 en h = 0,2 y ±14,765 en h = 5,95 (= 41,13 / 29,43 en los extremos), idéntico al archivado en los seis cortes; 0,285 horizontal contra la canaleta | ✔ |
| 2 | Cola: alto | 5,85 ±0,1 | h = 0,15 a 6,00 | 0,150 a 6,000 | ✔ |
| 3 | Cola: tramo | s = 3,2 a 48,0 | ídem | hasta 48,000; frente idéntico al archivado | ✔ |
| 4 | Agujero del perno | Ø6,0; x = 0; s = 8,0 | ídem | x = ±3,000; s = 5,000 a 12,243 (gota hacia +s) | ✔ |
| 5 | Perno, vástago | 5,3 ±0,1 | 5,3 | 5,300 | ✔ |
| 6 | Interferencia de la cabeza | 0,1–0,2 | 0,15 | 0,150 | ✔ |
| 7 | Perno dentro del arco | 3,5; nunca > 3,9 | −3,5 | punta en h = −3,500 | ✔ |
| 8 | Cabeza bajo el apoyo | 0,2–0,8 | 0,4 | 0,40 | ✔ |
| 9 | Inclinación | 15° ±0,5 | 15,0° | 15,0° (con ese giro la base de la cola queda plana en h = 0,150) | ✔ |
| 10 | Juego en espesor | 0,4–0,8 | 0,4 derecha / 0,6 abajo | apoyos derechos, los dos tramos, desde z = 11,70; inferior desde 11,90; celular hasta 11,30 | ✔ |
| 11 | Largo del hueco | 163,4 + 0,8; resorte invade 1–2 | paredes ±82,1; contacto 80,2 | −82,100 / +82,100; resalte en 80,200 | ✔ |
| 12 | Labios | ≤ 3,0 | 2,8 / 2,5 | laterales hasta ±79,30 (2,80), también en la franja y el tramo alto; inferior 2,50 | ✔ |
| 13 | Apoyos traseros | ≤ 3,0 | 2,8 | 2,80 | ✔ |
| 14 | Brazo derecho, alto | 57–60; ≥ 18 libres | 57 | tramo bajo −1 a 28,80 y tramo alto 49,20 a 57,00; pared x = −86,10 a −82,10; quedan 21,1 | ✔ |
| 15 | Brazo izquierdo | 55–60 | 57 | 57,00 | ✔ |
| 16 | Frente | nada delante de s = 0 | — | s mínimo 0,129; eje de la ficha en s ≈ 18,9 | ✔ |
| 17 | Material entre apoyo y hombro | ≥ 4 | — | sin cambios respecto del archivado (ver tabla de interferencias) | ✔ |
| 18 | Ancho total | ≤ 193,6 | — | 184,69 | ✔ |
| 19 | Ventana, alto | 29 a 49 ±0,5 | 28,8 a 49,2 | vacío entre 28,80 y 49,20 en z = 2,45 a 16,3 | ✔ |
| 20 | Ventana, en z | abierta desde z = 2,4 | ídem | en x = −86 a −79,5 e y = 28,9 a 49,1 solo hay material en z = 0 a 2,40; ficha de 8 mm: z = 2,85 a 10,85 | ✔ |
| 21 | Franja | ≥ 13 × 2,4 (+0,1 / −0) | 14 × 2,4 | x = −93,30 a −79,30, z = 0 a 2,400, de 18,8 a 53 sobre el apoyo; 13,04 de ancho en la cama por los chaflanes; W = 13,06 mm³ → 14,4 MPa con 8 N en el medio del apoyo alto (17,3 MPa en la punta); cede 0,74 mm (0,96 con E = 2300) | ✔ |
| 22 | Cable que acepta el anclaje | Ø3,0 a 5,0 | ídem | Ø3,0 a 4,5; Ø5,0 no asienta | ✘ → hallazgo 1 |
| 23 | Zona del cable | z ≥ 16,4; h ≥ 6,0; s ≤ 48 | — | z = 16,4 a 28,4; h mínimo 6,000; s máximo 32,82. El arco queda en h ≤ −6,8 bajo la uña y más abajo en el resto | ✔ |
| 24 | Anclaje | x entre −80 y −50 | −79,5 a −58,0 | −79,50 a −58,00 | ✔ |
| 25 | Gancho de salida | x entre +50 y +80 | uña 52,5–60,5; poste 71,5–79,5 | ídem | ✔ |
| 26 | Radios de las guías | ≥ 10; ≥ 20 junto a la ficha | — | extremos redondeados R1,5; entre uña y poste, Ø5 sube 1,67 mm en 11 mm (R ≈ 18); del eje de la ficha al del anclaje hay 39,9 mm: una U simple da R ≈ 20, sin margen | ✔ |
| 27 | Raíces y alto | ≥ 3,0 × ≥ 8; ≤ 12 | — | mordaza de abajo 3,60 × 21,5 (2,13 en la punta); mordaza de arriba 3,47; uña 3,39 × 8,0; poste 4,76 × 8,0; alto 12,00 | ✔ |
| 28 | Holgura +s del alojamiento | 0,40 ±0,05 | 0,40 | 0,400 | ✔ |

Otros controles:

- **Lados:** ventana y anclaje en −x (derecha del conductor), uña y poste en +x. Los dientes del anclaje bajan hacia el piso en dirección +x: un tirón desde la PC hunde el cable.
- **Capas y cargas:** la franja flexa a lo largo de las capas. Empujando el tramo alto hacia atrás, la cara en tracción es la de la cama. Entre capas: columna del tramo alto 1,3 MPa con 8 N (sección 4,0 × 7,8); uña 3,3 a 6,9 MPa con 10 N; mordaza de abajo 3,4 MPa con 30 N de pulgar sobre un cable de Ø5.
- **Voladizos:** más de 45,5°: 20,2 mm², el techo del alojamiento (declarado, tope 30). A 45° exactos: 1682 mm² (apoyos traseros, rampas del anclaje y de la uña, cola, chaflanes), todos nacen de material. `supports_needed` vacío; −Z es el lado con menos voladizo.
- **Paredes:** fuera de la cola, 17 de 78 391 puntos bajo 1,2 mm, todos en redondeos y puntas del anclaje, la uña y el poste. El aviso `thin-wall` (1,13 mm) sale de los filos a 45° de la cola; el modelo archivado da 0,89 con el mismo método.
- **`layers`:** 5 tramos finos, los mismos de la revisión anterior (z = 46,3 ×2, 47,7, 5,3–5,5 y 10,5). Ninguno en las piezas nuevas. Islas: ninguna.
- **Cama:** contacto 2652 mm²; 184,69 mm en 214 útiles.
- **Paramétrico:** construyen sin ERROR `right_h=60`, `window_y1=52`, `strip_w=16`, `cable_d_max=4.0`, `clamp_half_deg=13.5`, `clamp_floor_w=2.4`, `post_lip=3.4`, `hook_h=10`, `tilt=10`. `phone_t=10.5` da ERROR (hallazgo 5). Reconstruido con los valores por defecto al terminar.

## Findings

1. **major — Un cable de Ø4,6 a 5,0 no asienta en el anclaje: la mordaza de abajo se termina antes del punto de contacto (spec #22 y requisito 5).**
   Evidencia: profundidad d medida desde el piso de la ranura (s = 22,47). La pared de abajo termina en d = 7,34, redondeo incluido; la de arriba sigue hasta 8,9. Dónde queda un cable recto:

   | Ø | Sobre los dientes: centro / contacto abajo | Sobre las paredes lisas: centro / contacto abajo |
   |---|---|---|
   | 3,0 | 2,87 / 2,57 | 1,50 (toca el piso) |
   | 4,0 | 5,38 / 4,98 | 3,52 / 3,12 |
   | 4,5 | 6,63 / 6,17 (1,17 antes del final) | 4,77 / 4,32 |
   | 5,0 | 7,88 / **sin contacto** | 6,03 / 5,52 |

   Con Ø5,0 el cable toca los dientes de arriba y el borde redondeado de abajo, con el centro 0,5 mm más afuera que el final de la pared. Para acuñarse tendría que hundir los dientes 0,37 mm por lado en la funda, unos 80 N de pulgar. Un tirón con algo de componente hacia atrás lo saca. Con ±0,2 de precisión de impresión, el rango seguro baja a Ø4,3.
   Arreglo, cualquiera de los dos:
   - Cambiar el anclaje para que Ø5,0 asiente y volver a medir. Criterio: con Ø3,0, 4,0 y 5,0 el contacto de abajo queda al menos 1 mm antes del final de la pared, y Ø3,0 no toca el piso con menos de 0,3 mm de apriete. Opción que conserva el agarre de Ø3: cortar los dientes en d ≤ 4,5; así Ø5,0 asienta en las paredes lisas (contacto en 5,52, a 1,82 del final). Probé `--set clamp_half_deg=13.5 --set clamp_floor_w=2.4`: Ø5,0 contacta 1,36 antes del final, pero Ø3,0 queda a 0,37 del piso (0,18 de apriete): no alcanza solo con eso.
   - O que el usuario mida el cable con calibre y el analista baje la dimensión 22 a Ø3,0–4,3 si entra.

2. **minor — Los dientes del anclaje sobresalen 0,37 mm y no los 0,30 de `clamp_rib`; entre dientes quedan 1,91 mm en el piso y no los 2,05 de `clamp_floor_w`.**
   Evidencia: ancho libre en d = 0,05: 2,67 entre paredes lisas y 1,91 entre dientes. En `_cable_clamp`, `s_c = s_f + 4 + depth * sin(half)` corre el eje del diente a lo largo de la pared en vez de hacia adentro: queda a `depth·cos(2·half)` = 0,83 y no a 0,90.
   Arreglo: `s_c = s_f + 4 - depth * sin(half)`. Solo, no resuelve el hallazgo 1: con dientes de 0,30 el contacto de Ø5,0 cae en d ≈ 7,0.

3. **minor — El labio del poste queda por debajo del centro de un cable grueso y, montado, su cara está a 30° de la horizontal.**
   Evidencia: corte x = 75.5 en ejes montados: apoyo en h = 10,60 (s = 18,2 a 26,7), labio hasta h = 12,26: sube 1,66 mm. Centro de Ø5 en 13,10 (0,84 sobre el labio); centro de Ø3 en 12,10. Con un tirón hacia atrás el cable sube el labio, queda detrás del poste y entonces puede bajar los 2,5 mm que necesita para pasar por debajo de la uña (punta en h = 11,44). La spec pide que el gancho retenga con el cable tirando hacia atrás (requisito 6).
   Arreglo: `post_lip` de 2,4 a 3,6 (2,55 mm montado, el radio de Ø5); `post_lip=3.4` construye. El apoyo queda con unos 7 mm de fondo.

4. **minor — Rincones vivos en los dos extremos de la ventana, donde la franja se une a cada tramo (z = 2,4; y = 28,8 y 49,2 sobre el apoyo).**
   Evidencia: cortes x = −86 y x = −84: la pared pasa de z = 0–16,4 a z = 0–2,4 en un escalón recto. Con el empuje hacia atrás ese rincón trabaja en compresión; con una carga hacia el conductor sobre el labio del tramo alto (sacar el celular inclinándolo) queda en tracción con entalla.
   Arreglo: chaflán o radio de 1 mm en los dos rincones. Mira hacia arriba en la cama, no agrega voladizo y entra en el margen de ±3,5 de la ficha.

5. **minor — `phone_t=10.5` ya no construye limpio: aparecen techos planos bajo el anclaje y la uña.**
   Evidencia: `build.py <part> --set phone_t=10.5 --quick` → `ERROR overhang: 47 mm²`, con 19,4 mm² en (x = −68,8; z = 15,4) y 7,2 mm² en (x = 56,5; z = 15,4). El modelo archivado da 21 mm² con el mismo valor. Las bases de las piezas del cable arrancan en `body_z − 1` y `body_z` es fijo.
   Arreglo: derivar `body_z` de `lip_t + phone_t` o apoyar las bases en la rampa real. No afecta la pieza con los valores por defecto.

6. **minor — Números nuevos fuera de `PARAMS` (la spec pide que todo número nuevo vaya ahí).**
   Evidencia en `model.py`: `s_f + 20` y `20 * tan(half)` (largo de la boca), `s_f + 4` y `4 * tan(half)` (posición de los dientes), `x1 - x0 - 6` (cantidad de dientes), `Cylinder(r, 30)`, `groove(0.2, …)`, `zb - 3` y `0.02` en `_tongue_relief`, `in_wall = e + 0.5`, los `- 1` del polígono de la franja, y los ángulos del arco `(0, 22.5, 45, 67.5, 90)`. Siguen los viejos: `over = 0.5`, `z_end = 60.0`, `rest + 9`, `seat + 15`, `y1 - 4`, `0.75`, `Pos(-4, 0, 0)`.
   Arreglo: pasar a `PARAMS` al menos la posición y la cantidad de dientes y el solape `in_wall`.
