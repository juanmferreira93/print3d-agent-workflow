<!-- print3d: stage=review status=changes-requested updated=2026-12-29 -->

# Revisión de la cuna v3: asiento en cuña, brazo con nariz y canal del cable

## Verdict

verdict: changes-requested

La interfaz con el soporte y el perno están intactos, el celular simulado asienta sin juego libre y ninguna cara nueva pasa de 40°. Falta un cambio antes de imprimir: el canal del cable no cumple la dimensión 24 con el cable más grueso admitido, que es el mismo modo de falla de la v2 (hallazgo 1); se arregla con un parámetro.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → sin ERROR; los dos STL salen idénticos byte a byte a los que estaban en `out/`. `cuna` 185,20 × 95,85 × 47,88 mm, 77,594 cm³, estanca, 1 cuerpo. `perno` 16,87 × 7,60 × 6,60 mm.
- Cortes propios sobre el STL (trimesh + shapely, scripts `m1.py` a `m14.py` en `/tmp/claude-0/s/705898644172/scratchpad/rev-cuna3/`), en ejes de impresión y montados. Alturas "sobre el piso" = y − 14,4.
- Cortes `render.py out/soporte-celular-rs50-cuna.stl --section`: `z=22`, `z=8`, `x=-69.45`, `x=-78.95`, `x=30`.
- Celular propio (no el del modelador): intersección de tres extrusiones, 163,4 × 78,1 × 8,9, radios 2,8 / 2,2 / 0,8 / 2. Asentado por bisección contra la cuna. Da lo mismo que el del modelador (asiento 0,713; solapes 0,637 y 0,805 mm³).
- Rigidez: vigas con las secciones reales cortadas del STL (brazo cada 1 mm, travesaño cada 1 mm desde el borde del riel), E = 3000 MPa. Es un cálculo independiente del FEM del modelador.
- Soporte real: `soporte-gttrack-soporte.stl` llevado a los ejes de la cuna con la transformación de su propio `model.py`; la posición se comprobó midiendo la canaleta contra la cola en cinco cortes.
- Foto 9: perfil de píxeles del cable contra la uña de 8 mm.

Interfaz y perno:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| 1, 2 | Cola contra canaleta | sin cambio | medio ancho 20,215 / 17,715 / 15,215 en h = 0,5 / 3 / 5,5; canaleta 20,5 / 18,0 / 15,5: 0,285 por lado en horizontal, igual en s = 10, 25, 40 y 47. Piso de la cola en h = 0,15 | ✔ |
| 1 a 4 | Cola, agujero, frente: v3 contra v2 | iguales | resta booleana en ejes montados: h < 6 y \|x\| < 34: 0,000 / 0,000 mm³. Frente s < 3,2: 0,000 / 0,000. Lo único nuevo bajo h = 6 es el refuerzo, desde \|x\| = 34 | ✔ |
| 5 a 7 | Perno | idéntico al impreso | STL con el mismo sha256 que el de git (HEAD y e3f99d1); `pin()` v3 − v2 = 0,000 mm³; 31 parámetros de interfaz iguales | ✔ |
| 6 | Perno puesto en la cuna | solo los nervios | 0,858 mm³ en dos nervios (0,532 + 0,326), igual que en v2; sale sin trabarse (0 desde 5 mm) | ✔ |
| 8 | Perno contra soporte y celular | no toca | 0,000 mm³ con el soporte; punta en h = −3,5 | ✔ |
| 28 | Alojamiento | sin cambio | única diferencia con v2 en \|x\| < 9: la rampa nueva del asiento (s ≥ 10,97; h ≥ 11,43), fuera del recorrido de la cabeza | ✔ |
| — | Montaje desde atrás | 0 mm³ | 0,000 mm³ en 30 posiciones (s = 0 a 62,5), apoyada y levantada 0,1 | ✔ |
| 16 | Frente | nada delante de s = 0; ≤ 1 en el refuerzo | \|x\| < 34: s mínimo 0,00. Refuerzo: −0,81 | ✔ |
| 29 | Travesaño reforzado | h = 2,5, nunca menos | h mínimo 2,500 para \|x\| ≥ 37,5; rampa a 45° entre \|x\| = 34 y 37,5 | ✔ |

Asiento y agarre:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| 30 | Altura del celular sobre el piso | 0,7; 0,3 a 1,2 | 0,713. Con radio trasero 1,8: 0,927; con 2,6: 0,500 | ✔ |
| 31 | Rampa trasera | 40°; cruza el piso 2,25 por delante de la espalda | pendiente 0,839 = tan 40,0°; cruza en z = 9,05 (espalda en 11,30). Contacto a 1,23 sobre el piso; quedan 1,27 de rampa por encima | ✔ |
| 12 | Labios | ≤ 3,0 | abajo 3,00 (chaflán 0,3); laterales 2,80; sin labio en \|x\| < 14 | ✔ |
| 10 | Plano de referencia | labios en z = 2,4 | laterales en 2,400 en todo el alto. El de abajo queda a 0,11 del vidrio (el canto delantero es curvo): no es referencia, ver "Límites" | ✔ |
| 11 | Paredes laterales | 0,3 por lado | ±82,000 contra ±81,7: 0,300 | ✔ |
| 13 | Apoyos traseros | ≤ 2,5; izquierdo ≤ 1,5 | abajo 2,50; derecho 2,00; izquierdo 1,50 en todo el alto | ✔ |
| 33 | Holgura del resto de los apoyos | 0,3 | 0,30 en z (0,19 normal a la rampa) | ✔ |
| 32 | Zonas de contacto | 0,15 ± 0,05 lateral; ≥ 6 mm | 0,20 lateral (0,153 normal). Izquierda: 68,0 a 75,5 (7,5 mm). Derecha: 49,9 a 56,3 (6,4 mm) | ✔ en el límite; ver hallazgo 2 |
| 10 | Juego adelante/atrás | 0 abajo; ≤ 0,1 arriba; ≤ 0,3 peor caso | nominal 0 y 0. Con canto corto de radio 1,2: 0,02. Con ±0,2 de impresión en contra: 0,2 arriba (radio 0,8) y 0,45 (radio 1,2) | ✔ nominal; ver hallazgo 2 |
| — | Variantes de Checks 2 | contacto abajo y nariz enganchada | contacto abajo en las 8. Nariz: apoyada con radios nominales; con esquina de radio 1 queda abierta 0,48 mm en reposo; con radio 3 el celular sube 0,7 mm antes de tocarla (0,95 con radio trasero 2,6) | ✔ / ver hallazgo 3 |
| — | Entrada desde arriba (Checks 3) | solo zonas y nariz | 23 posiciones, centrado y contra la pared derecha: solo zonas y nariz. Aros de cámara con 2 mm de saliente: 0,000 mm³; quedan a 1,80 mm (1,00 con el aro a 2,5 de la punta) | ✔ |

Brazo izquierdo y nariz:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| 15 | Alto | ≤ 5 sobre el celular | 83,26 sobre el piso; borde del celular en 78,81: 4,45 | ✔ |
| 34 | Espesor en x | ≥ 9 hasta 30; ≥ 6,5 arriba | 10,00 hasta 32; 9,54 / 8,99 / 8,44 / 7,90 a 40 / 50 / 60 / 70; 7,2 arriba | ✔ |
| 35 | Nariz pasa la punta | 1,0 ± 0,1 | 1,100 (x = 80,600) | ✔ en el límite |
| 36 | Caras de la nariz | 50–60°; entrada ≤ 25°; radio ≥ 1 | 55,0°; 25,0° de la vertical; punta de radio 1,19 | ✔ |
| 37 | Dónde toca | z ≥ 5; ≤ 10 mm desde la punta | completa desde z = 5,0; arranca en z = 3,2 con rampa a 38° (a z = 4 ya pasa 0,32 el canto). Ocupa 1,8 mm de alto bajo el borde | ✔ |
| — | Rigidez (Checks 4) | ≤ 0,5 con 10 N a 50 mm; ≤ 1,3 en la punta | 0,44 y 1,16 mm (brazo 0,07 + giro del travesaño 0,37). El FEM del modelador da 0,40 y 1,06 | ✔ |
| — | Abrir la nariz 1,1 / 1,3 mm | 8 a 14 N; ≤ 0,3 % | 9,4 a 10,8 N / 11,1 a 12,7 N; 1,7 MPa y 0,06 % en la raíz | ✔ |
| — | Meter el celular | ≤ 20 N | 8 a 11 N en la entrada, más unos 3 N de roce al bajar | ✔ |
| — | Sacarlo | 5 a 15 N | centrado: 7 a 14 N. Corrido 0,3 a la derecha: 4 a 10 N | ✔ / ver hallazgo 3 |

Brazo derecho y ventana:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| 14 | Alto | 57 a 59 | 58,50 | ✔ |
| 19 | Ventana | 29,5 a 49,9 sobre el piso | 29,5 a 49,9 | ✔ |
| 20 | Ventana en z | desde 2,4 | franja de z = 0 a 2,400 | ✔ |
| 21 | Franja | ≥ 13 × 2,4 | 14,00 × 2,40. Con 8 N adelante/atrás en el tramo alto: 11 a 15 MPa | ✔ |
| 38 | Tramo bajo | ≥ 9 en x | 11,20; mismo borde exterior que la franja (−93,2) | ✔ |
| — | Ficha (Checks 5) | 13 × 8 corrida ±3,5 pasa | 0,000 mm³ en −3,5 a +3,5 (ocupa 29,71 a 49,71); toca recién en +4,0 | ✔ |
| 18 | Ancho total | ≤ 193,6 | 185,20. Planta 185,2 × 95,9: entra en 214 × 214 | ✔ |

Cable:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| — | Cable real | ≈ 4,1 ± 0,4 | foto 9: 48 px de espesor contra 12,5 a 13,1 px/mm → 3,7 a 4,0 mm | ✔ dentro del rango |
| 23 | Ancho del canal | 3,2 fondo; 5,0 boca; ≤ 6° | 3,09 en el fondo; 4,80 a 9 mm; 5,09 a 10,5. Abre 0,190 por mm: 5,43° por pared | ✔ |
| 24 | Profundidad | ≥ 9 | pared de arriba 12,10. **Pared de abajo 9,96 en las crestas y 9,45 en los valles** (el borde es un plano de impresión, inclinado 15° respecto del canal) | ✔ |
| 24 | Ø4,6 bajo el borde | ≥ 1 mm | suelto: lomo a 10,2 del fondo, **0,25 a 0,75 por encima** del borde de abajo. Apretado 0,15: a 9,5, entre 0 y 0,46 por debajo | ✘ hallazgo 1 |
| 22 | Ø3,6 y Ø4,1 | aprietan y quedan bajo el borde | Ø3,6: centro a 2,6 del fondo, lomo 5,0 bajo el borde. Ø4,1: centro a 5,3, lomo 2,1 a 2,6 bajo el borde. Los dos tocan las dos paredes sin llegar al fondo | ✔ |
| 25 | Canal de retención | x = −93 a −55; ≥ 110°; radio ≥ 10; entrada ≤ 30 | x = −93,2 a −55,2; 4 arcos de 46,6° = 186°; eje de radio 12 (centro en h = 10,00 y 8,05: ±0,98); entrada a 1,0 sobre el piso | ✔ |
| 26 | Bucle y bocas | radio ≥ 20; bocas ≥ 1,5 | de la ficha (39,7 sobre el piso) a la entrada hay 38,7: radio 19,4 si entra horizontal, hasta 22 con la inclinación de la onda. Bocas: de 4,6 a 7,1 de ancho en 1,5 mm | ✔ justo |
| 27 | Paredes | ≥ 3,0 | de abajo: 3,98 en el fondo, 3,34 a 7 mm, 3,04 a 8 mm, 2,34 a 9 mm (chaflán y redondeo del borde). De arriba: ≥ 3,41 | ✔ salvo el remate |
| — | Pasaje para precinto | techo ≤ 40° | 4,5 de ancho en x = −78,95; techo a 36° en la impresión; interrumpe el agarre en 4,5 mm | ✔ |
| — | Guía izquierda | tramo corto | x = 54,0 a 92,0: 38 mm, igual a la retención | ver "Límites" |

Imprimibilidad:

| Qué | Spec | Medido | |
|---|---|---|---|
| Caras a más de 40° (Checks 8) | listarlas | 226,5 mm² a 45°: rampa delantera de la cola (x ±20,6; z 3,1 a 7,9). 52,6 mm² a 42–43°: techo en gota del agujero (x ±2,2). 22,3 mm² a 43°: techo del hueco de acceso (x 4,6 a 8,4). 26,1 mm² a 75°: techo del alojamiento (x −1,9 a 4,6; z 10,1 a 11,1). Las cuatro son de la interfaz v2 y quedan ocultas | ✔ ninguna nueva ni visible |
| Caras nuevas | ≤ 40° | 1584 mm² entre 20° y 40°, máximo 40,0°: rampa del asiento y bases de los canales (36–40°), apoyo derecho alto (34–40°), techo del pasaje (36°), arranque de la nariz (38°) | ✔ |
| Voladizo > 45° | ≤ 30 mm² | 27,2 mm² (v2: 20,3): el techo del alojamiento creció con la rampa | ✔ |
| Soportes | ninguno | `supports_needed` vacío; sin islas | ✔ |
| `layers.thin` | — | z = 10,1 y 10,3: arranque del techo del alojamiento (puente de 6,5 mm, oculto). z = 16,7: arista de arriba del piso del pasaje. z = 46,3 (×2) y 47,7: cresta de la cola, declarada. z = 5,3–5,5: entre agujero y rampa de la cola, igual que en v2 | ✔ |
| Cama | chaflán 0,4 a 0,6 | 0,5 a 45°; contacto 3864 mm² | ✔ |
| Capas y carga | a lo largo de brazos y travesaño | brazos, nariz, franja y travesaño flexan en el plano de las capas | ✔ |
| Paramétrico | construye al cambiar | bien: `phone_t=9.2`, `phone_l=164`, `phone_r_back=2.6`, `lean=38`, `wave_len=30`, `chan_depth=12.5`, `nose_in=1.0`, `left_h=84`. Fallan: `left_h=82`, `left_h=80`, `phone_t=10.5` (en una copia; `out/` no se tocó) | ver hallazgo 5 |

Límites declarados por el modelador:

| Límite | Medido por mí | Decisión |
|---|---|---|
| El encastre baja a unos 6 N si el celular se corre 0,3 | fuerza lateral 6,8 a 7,8 N; tirón 4 a 10 N según el roce | importa poco: retiene por forma un celular de 2,3 N. Hallazgo 3, con una mejora dentro de la spec |
| Ø4,6 queda alto si no se aprieta | queda por encima del borde de abajo aun contando el aprieto | importa: hallazgo 1 |
| Los 10 N del cable son una estimación | no se puede medir en el modelo. La cuña traba sola con roce > tan 5,43° = 0,10 (en v2 hacía falta 0,24) y las curvas suman 186° por canal | se acepta; se confirma con el cable real. El pasaje para precinto queda de respaldo |
| El labio de abajo queda a 0,1 del vidrio | 0,11 mm | no importa: la referencia son los labios laterales, en z = 2,400 a todo el alto de los dos lados |
| La guía izquierda mide 38 mm | 38,0 mm | no importa: duplica el largo de roce contra el tirón y no toca el soporte (0 mm³). Son unos 3 cm³ más |

## Findings

1. **major — Con el cable más grueso admitido (Ø4,6) el lomo no queda 1 mm bajo el borde del canal: dimensión 24 y Checks 6.**
   Evidencia: cortes en x = −88,45, −69,45, −59,95, 68,25 y 77,75 (`m9.py`). La pared de abajo termina a 9,96 mm del fondo en las crestas y a 9,45 en los valles, no a los 10,5 de `chan_depth`: el borde es el plano z = 25,96 y el canal está inclinado 15°. El canal mide 4,6 de ancho a 7,9 mm del fondo, así que el lomo de un Ø4,6 queda a 10,2: entre 0,25 y 0,75 mm afuera. Con los 0,15 mm de aprieto que calculó el modelador baja a 9,5: entre 0 y 0,46 mm adentro, contra 1 mm pedido. El contacto con la pared de abajo queda a 0,75–1,26 mm del final de su tramo recto. Con la ranura impresa 0,1 más angosta todo sube 0,5 mm y un cable de 4,5 ya asoma. Es la falla de la v2 (cable apoyado encima). Con el cable estimado (3,7 a 4,1) hay 2,1 a 3,6 mm de margen; el diámetro salió de una foto.
   Arreglo: `chan_depth` de 10,5 a 12,5. El borde de abajo pasa a ≈ 11,4–11,9 y el Ø4,6 suelto queda ≥ 1,2 mm adentro. Probado en una copia: `build.py --set chan_depth=12.5 --quick` construye con la misma caja (185,20 × 95,85 × 47,88) y los mismos avisos. Alternativa: cortar la cara trasera del bloque perpendicular al canal, para que las dos paredes midan lo mismo. Después, volver a medir paredes (27) y el cruce del cable sobre la lengua.

2. **minor — El aprieto de las zonas de contacto es del mismo tamaño que el error de la impresora y no tiene margen del lado flojo.**
   Evidencia: interferencia medida 0,153 mm normal a la rampa (0,20 lateral). Con la flexibilidad de los brazos (0,095 mm/N el izquierdo a 72 mm; 0,168 el tramo alto derecho, que cuelga de la franja) son unos 1,5 N de aprieto. Si las paredes salen 0,2 mm más afuera por lado, o el canto corto tiene radio 1,2 en vez de 0,8, el aprieto es cero y quedan 0,3 a 0,5 mm de juego lateral por lado. Del lado duro sobra margen: con canto de radio 0,4 y paredes 0,2 más adentro son unos 5 N, que se meten a mano.
   Arreglo: el modelo ya está en el máximo que permite la spec (0,15 ± 0,05). Conviene subir la dimensión 32 a ≈ 0,30 mm (≈ 2,3 N nominal, ≈ 5,5 N en el peor caso duro) y `grip` con ella: es un cambio de spec, lo decide quien la mantiene. Sin ese cambio la pieza cumple, con riesgo de quedar sin aprieto si la impresora abre el hueco.

3. **minor — La nariz no carga al celular en reposo y deja algo de recorrido antes de retener.**
   Evidencia: `nose_grip = 0`. Subiendo el celular rígido (`m7.py`): con radios nominales toca desde 0; corrido 0,3 a la derecha sube 0,43 mm antes de tocar; con esquina de radio 3 sube 0,7 mm (0,95 con radio trasero 2,6). El tirón para sacarlo baja a 4–10 N corrido, contra 5–15 de la spec.
   Arreglo (opcional, dentro de la spec, que admite 0 a 2 N en reposo): `nose_grip` = 0,10 a 0,15. Son 0,9 a 1,4 N laterales en reposo, quitan 0,15 a 0,2 mm de ese recorrido y dan un clic más definido.

4. **minor — Abajo no hay juego libre, pero un apretón firme en el borde inferior lo hace ceder.**
   Evidencia: el asiento es una cuña que carga solo el peso (2,3 N). El celular sube por la rampa con un empuje hacia atrás de 1,3 N sin roce, 2,8 N con roce 0,3 y 4,5 N con 0,5. A la izquierda lo frena la nariz; a la derecha puede subir unos 0,6 mm (0,75 mm hacia atrás) hasta que la esquina toca la pared. La rampa es un voladizo de 40° con escalones de capa: si el roce pasa de 0,47 (tan 25°) el celular no vuelve solo y hay que empujarlo hacia abajo. Un toque normal de pantalla (≤ 1,5 N) no lo mueve.
   Arreglo: ninguno en el modelo; es el concepto aprobado (un solo encastre). Asentar el celular empujándolo hacia abajo hasta el clic. Si al usarlo molesta, el paso siguiente es una retención a la derecha, hoy fuera de alcance.

5. **minor — Dos parámetros principales rompen la construcción.**
   Evidencia: `build.py --set left_h=82 --quick` y `left_h=80` → `ValueError: Failed creating a chamfer`; `--set phone_t=10.5 --quick` → `RuntimeError: Failed to create valid loft` (era el hallazgo 3 de la revisión anterior). `left_h=84` y `phone_t=9.2` construyen.
   Arreglo: validar en `layout()` que `left_h` deje lugar a la nariz y a su entrada, con un mensaje claro; derivar `body_z` de `lip_t + phone_t`.

6. **minor — El rincón de abajo de la ventana sigue sin radio sobre el chaflán de entrada (hallazgo 1 de la revisión anterior).**
   Evidencia: techo del material junto a la ventana (`m13.py`). En x = −92 a −83,6: z = 2,92 / 2,67 / 2,51 a 29,55 / 29,7 / 29,9 sobre el piso (radio 0,8). En x = −83,0, −82,5 y −82,2: z = 2,400 sin transición. Arriba el radio está en todo el ancho. Es el extremo interior de la franja, que trabaja a 11–15 MPa con 8 N.
   Arreglo (opcional): redondear también la arista entre el chaflán de entrada y la franja.

7. **minor — Números sueltos fuera de `PARAMS`.**
   Evidencia en `model.py`: `zone0 - 2` (largo de la transición a la zona de contacto), `wall + 2` y `wall + 3` en la nariz, `s1 = chan_depth + 4`, `ext = 3.0`, `over = 0.5`, `z_end = 60.0`, `seat + 15`.
   Arreglo: pasar a `PARAMS` al menos la transición de la zona de contacto, que decide cuánto mide el aprieto.

8. **minor — El hueco de 164,0 mm deja 0,3 por lado con un taller sin calibrar; `tolerances.yaml` pide 0,40 para `loose`.**
   Evidencia: paredes en ±82,000; `calibrated: false`. Una contracción de 0,37 % en 164 mm se come los 0,6 mm y el celular no baja entre los tramos bajos, que son rígidos (10 y 11,2 mm). El modelo sigue el valor de la spec.
   Arreglo: sin pieza de prueba. Medir en la v2 ya impresa el largo del hueco (nominal 164,2) y compensar en el slicer lo que falte.

### Ajustes de impresión recomendados

Para cuando esté resuelto el hallazgo 1. Los define el print-engineer.

- **Orientación:** la del modelo, pantalla contra la cama. Sin soportes y sin borde (3864 mm² de contacto). Cama limpia a 60 °C; que no se levanten las puntas, porque los labios son la referencia del celular.
- **Capa:** 0,20 mm (los labios de 2,4 son 12 capas justas) o 0,16 (15 capas). Primera capa de 0,20.
- **Macizo abajo:** 6 capas de piso y 6 de techo a 0,20, para que labios y franja (2,4 mm) queden 100 % llenos.
- **Paredes:** 5 o más. Relleno 25 % giroide.
- **Orden y velocidad:** interior antes que exterior; pared exterior a 50–80 mm/s constante; reducción en voladizos activada (≈ 50 / 30 / 15–20 mm/s a 25 / 50 / 75 %).
- **Refrigeración:** 100 % desde la capa 3 y en voladizos; tiempo mínimo por capa ≥ 8 s. La rampa del asiento, los apoyos y las zonas de contacto son voladizos de 40°.
- **Costura:** en las aristas exteriores traseras. Nunca en labios, rampa del asiento, zonas de contacto, nariz, canal ni flancos de la cola.
- **Dimensiones:** compensación de pata de elefante 0,10 a 0,15 mm. Contracción XY según la medida de la v2 (hallazgo 8).
- **Hilos:** filamento seco y temperatura en la parte baja del rango; el canal es una ranura de 3 a 5 mm.
- **Perno:** no se reimprime.
- **Al terminar:** probar la cola en el soporte y repasar su cresta trasera. Meter el celular empujando hacia abajo hasta el clic. Si entra duro, lijar solo las dos zonas de contacto (izquierda a 68–75 mm del piso, derecha a 50–56 mm, sobre la rampa trasera). Meter el cable con el pulgar, cresta por cresta, desde el lado de afuera.
