<!-- print3d: stage=review status=changes-requested updated=2026-12-30 -->

# Revisión de la cuna v4: cantos cortos rectos

## Verdict

verdict: changes-requested

Con la pieza impresa exacta el celular ahora entra hasta los labios y hasta el asiento en las dos puntas, con cualquier canto de 0 a 0,4 mm, y la cola, el agujero y el perno no se movieron. Pero el margen en los tramos rígidos de los brazos es de 0,24 mm y se va con 0,1 mm de error de impresión o con el mismo warping que ya levantó la esquina derecha, que la v4 no evita: son dos hallazgos mayores, los dos baratos de arreglar.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → sin ERROR. `cuna` 185,20 × 95,85 × 47,88 mm, 78,736 cm³, estanca, 1 cuerpo; sale idéntica byte a byte a la del modelador (sha256 `9dceb56a…`). `perno` `b592eca6…`, el mismo de git HEAD y del impreso.
- Diferencia contra la v3 (STL de git HEAD, `b268ef30…`): resta booleana completa y por zonas (`d1.py`).
- Celular simulado propio (`phone.py`): 163,4 × 78,1 × 8,9, cantos largos 2,8 / 2,2, canto corto 0 / 0,2 / 0,4, esquina en planta 1,5 / 2 / 3. Intersección 3D con el STL, asentado (`b1.py`) y en 31 alturas del recorrido de entrada (`b3.py`).
- Tolerancia de impresión, de dos maneras (`t1b.py`, cortes y = cte por cada brazo): **todas las caras** de la cuna corridas d = ±0,1 y ±0,2 mm según su normal (labio y rampa), y la convención de la revisión v3-2 (solo la rampa corrida 0,2 en x, labio perfecto).
- Soporte real: `soporte-gttrack-soporte.stl` llevado a los ejes de la cuna con el marco de su propio `model.py` (`sup.py`, `mnt.py`, `mnt2.py`), con controles positivos (0,5 mm más adelante, 0,4 al costado, 0,3 abajo: todos chocan).
- Cortes `render.py --section` en y = 37,55, 18,55 y −19,45, x = 40, z = 0,1 y 7 (en el scratch, no en `out/`).
- Fuerzas: con las flexibilidades medidas en la revisión v3-2 (brazo izquierdo 0,094 mm/N en la zona y 0,117 en la nariz; tramo alto derecho 0,168). No se volvieron a medir: la sección del brazo cambió 0,05 mm (0,5 %).
- Parámetros: `build.py --set … --quick` en una copia en el scratch; `out/` no se tocó.
- Todo en `/tmp/claude-0/s/705898644172/scratchpad/rev-cuna4/`.

Evidencia del usuario (`cuna-v3-parcial.mp4`, cuatro fotogramas propios; `cuna-v3-warping.jpg`): a la derecha el celular queda apoyado por fuera de la ranura, que se ve vacía; la esquina inferior de la pieza está despegada de la cama alrededor de 1 mm (estimado en la foto, no medido).

Por qué falló la v3, medido en su STL con el mismo celular:

| Caso | v3 | v4 |
|---|---|---|
| Canto 0, asentado: interferencia en los tramos bajos (rígidos) | 0,45 mm³ a la derecha (h 2,2–27,4) y todo el brazo izquierdo (h 2,2–78,4) | 0,000 |
| Canto 0,2 | 0,24 mm³ a la derecha, todo el brazo izquierdo | 0,000 |
| Ranura en la punta del celular (x = 81,7), tramos bajos | 8,69 mm para un celular de 8,9 | 9,14 mm |
| Zonas de contacto, interferencia lateral por lado (canto 0,2) | 0,62 | 0,15 |

Dimensiones del cambio v4:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| 39 | Canto corto de diseño | 0,2; funciona de 0 a 0,4 | asentado, caras nominales: solo interfieren las dos zonas de contacto con canto 0, 0,2 y 0,4 (0,57 / 0,44 / 0,10 mm³) | ✔ |
| 40 | Llega a los labios y baja al asiento sin trabarse | — | recorrido completo, centrado, canto 0 y 0,2, esquina 1,5 / 2 / 3: solo nariz y zonas. Tramos bajos: 0,000 mm³ | ✔ nominal; ✘ con tolerancia, hallazgo 1 |
| 40 | Hueco en cuña en la punta del apoyo | ≤ 2,1 | 2,03 en los tramos sueltos (rampa en z = 13,33 en x = 80,2); 1,48 en las zonas. En las entradas de arriba 2,3 a 3,4, como en v3 (2,97) | ✔ |
| 40 | Holgura en el espesor, tramos sueltos | — | rampa en z = 11,543 en x = 81,7: 0,243 mm libres con canto 0; 0,370 con 0,2; 0,497 con 0,4 | hallazgo 1 |
| 41 | Aprieto lateral por lado | 0,15 con canto 0,2 | 0,150 (rampa en 10,994). Con canto 0: 0,256; con 0,4: 0,043. Zona izquierda h 68,0–75,5; derecha 49,9–56,0 | ✔ |
| 41 | Canto 0 y paredes 0,2 más cerradas: entra a mano | ≤ 20 N | solo la rampa corrida en x: libra por 0,005 mm. Todas las caras +0,2: 0,225 mm de interferencia lateral por lado en los tramos rígidos, h 2,4–27,5 | ✘ hallazgo 1 |
| 42 | El celular pasa bajo la nariz | canto 0 a 0,4 | punta en x = 80,600, h = 79,39; pasa 1,100 mm la punta del celular. Esquina 2: 0,000 de juego. Esquina 1,5: 0,24 mm de precarga lateral. Esquina 3: sube 0,69 mm antes de enganchar | ✔ hallazgo 4 |
| 37 | Dónde toca la nariz | z ≥ 3,5 | desde z = 3,60 (esquina 1,5) | ✔ |
| 43 | Hueco lateral | 0,3 a 0,4 | paredes en ±82,050: 0,350 por lado. Apoyado en los labios, el celular se corre ±0,31 (canto 0,2) antes de tocar la rampa | ✔ |
| 10 | Juego adelante/atrás arriba | ≤ 0,1 nominal; ≤ 0,3 peor caso | nominal 0. Canto 0,4 y caras 0,2 abiertas: 0,46 (0,19 con la convención v3-2) | hallazgo 3 |
| 30 | Altura del asiento | 0,7; 0,3 a 1,2 | 0,714; 0,927 y 0,500 con radio trasero 1,8 y 2,6. Idéntico a v3 | ✔ |

Sujeción (celular centrado; + = juego en z hasta la rampa, − = interferencia lateral que el brazo tiene que ceder):

| Corte | caras −0,2 | −0,1 | nominal | +0,1 | +0,2 |
|---|---|---|---|---|---|
| Zonas, canto 0 / 0,2 / 0,4 | +0,21 / +0,33 / +0,46 | −0,04 / +0,08 / +0,20 | −0,26 / −0,15 / −0,04 | −0,47 / −0,36 / −0,26 | −0,69 / −0,58 / −0,47 |
| Tramos sueltos (rígidos), canto 0 / 0,2 / 0,4 | +0,75 / +0,88 / +1,01 | +0,50 / +0,63 / +0,75 | +0,24 / +0,37 / +0,50 | −0,01 / +0,11 / +0,24 | −0,23 / −0,12 / −0,01 |

- Fuerza de las zonas: 1,1 N laterales por lado en nominal (0,3 con canto 0,4; 2,0 con canto 0). La v3, con el canto real de 0,2, daba 4,7 N por cálculo.
- Nariz: para sacar el celular el brazo tiene que abrir 0,79 mm en nominal; 0,35 con las caras 0,2 abiertas y el celular contra la pared derecha (v3: 0,40). Retiene por forma en todos los casos.
- Meterlo: ≈ 8 N estimados en nominal (la nariz roza el canto corto todo el recorrido, como en v3).

Lo que no tenía que cambiar:

| Zona | Medido | |
|---|---|---|
| Resta v4 − v3 | agregado 2,117 mm³ (nariz, x 80,60–82,36, h 79,3–83,3); quitado 202,86 mm³ en tres cuerpos: cara interior y apoyo del brazo izquierdo (100,7), tramo bajo derecho (73,9), tramo alto derecho (28,3) | ✔ solo lo declarado |
| \|x\| < 78 (cola, tope, agujero, alojamiento, lengua, asiento, canales); z > 16,41; bajo el piso; caras exteriores \|x\| > 83,3 | 0,0000 / 0,0000 mm³ en las cuatro | ✔ intacto |
| Montaje en el soporte real | 0,000 mm³ en 33 posiciones desde atrás, apoyada y levantada 0,1. Cola a 0,150 del piso; medio ancho 20,216 / 17,716 / 15,216 | ✔ |
| Perno | ∩ cuna 0,858 mm³ (los dos nervios), libre desde 5 mm; ∩ soporte 0,0000; punta en h = −3,50; Ø5,30 en agujeros de radio 2,999 | ✔ no se reimprime |
| Travesaño (29) | h mínimo 2,500 para \|x\| ≥ 34 | ✔ |
| Ventana (19), franja (21) | material hasta 29,50 y desde 49,90; franja 14,0 × 2,40 | ✔ |
| Brazos (14, 15, 34, 38) | derecho 58,5 y 11,15 de espesor; izquierdo 83,3 (4,49 sobre el celular), 9,95 hasta h 30, 8,42 a 60, 7,77 a 72 | ✔ |
| Labios (12) | z = 2,400; 2,50 sobre la pantalla | ✔ |

Imprimibilidad:

| Qué | Medido | |
|---|---|---|
| Soportes, islas, orientación | `supports_needed` vacío; sin islas; sin aviso `orientation` | ✔ |
| Voladizo > 45° | 27,2 mm² (límite 30), techo del alojamiento, igual que v3 | ✔ |
| Caras de los apoyos y la nariz | 352 mm² hacia abajo, máximo 40,07° | ✔ |
| `layers.thin` | las mismas siete de v3, ninguna en la zona cambiada | ✔ |
| Punta de los apoyos | 3,1 mm de espesor en los tramos; 1,13 a 1,6 en los últimos 0,3 mm de cada extremo (0,4 menos que en v3), dentro del chaflán | ✔ |
| Cama | huella en U de 3865 mm² y 669 mm de perímetro, franjas de 14 a 15 mm; 185,2 × 95,9 en 214 útiles (201 × 112 con borde de 8) | hallazgo 2 |
| Parámetros | construyen `phone_r_short` 0 y 0,4, `back_gap=0.65`, `grip=0.3`, `side_gap=0.4`, `back_left=1.25`, `phone_l=165` | ✔ |

Hallazgos de la revisión v3-2:

| # | Qué pedía | Ahora | |
|---|---|---|---|
| 1 | Nariz toca desde z = 3,73 y la 37 pedía 5 | la spec dice z ≥ 3,5; medido 3,60 | ✔ cerrado |
| 3, 4 | Carga y precarga de la nariz | `nose_grip` = 0 por la dimensión 42 | hallazgo 4 |
| 2, 5, 6, 7 | Tirón con todo apretado; margen del cable Ø4,6; números sueltos; apretón en el borde inferior | sin cambio (canales y asiento: 0,0000 mm³) | siguen menores, hallazgo 5 |

## Findings

1. **major — En los tramos rígidos de los brazos el celular entra con 0,24 mm de margen; 0,1 mm de error de impresión lo deja en cero y 0,2 lo traba donde ya se trabó.**
   Evidencia: `t1b.py`, fila "tramos sueltos". La ranura entre labio y rampa mide 9,143 mm en la punta del celular (8,9): 0,243 libres con canto recto, que son 0,156 en perpendicular a la rampa. Es apenas la holgura `snug` del taller (0,15) y menos que la `sliding` (0,25), con el taller sin calibrar y sobre una cara en voladizo de 40°, que es la que suele salir gorda. Con todas las caras 0,1 hacia adentro: −0,01 (toca). Con 0,2: 0,225 mm de interferencia lateral por lado con canto 0 y 0,119 con canto 0,2 (`b2.py`: 1,39 mm³ en el tramo bajo derecho, h 2,4–27,5, y todo el brazo izquierdo). Ahí los brazos tienen 10 a 11 mm de espesor y no ceden: el celular queda 0,27 mm separado de los labios o no termina de bajar. El comentario de `back_gap` ("con canto recto y pared 0.2 más cerrada todavía no roza") solo vale si se corre la rampa en x y el labio sale perfecto, y aun así sobran 0,005 mm.
   Además el mismo margen tiene que absorber cualquier resto de warping: una esquina levantada sube el labio y no la rampa, que se imprime después (hallazgo 2).
   Estos tramos no sujetan nada: sujetan las zonas, el asiento y la nariz. Abrirlos no agrega juego.
   Arreglo: `back_gap` de 0,37 a 0,65. Para no pasar los 2,1 mm de la dimensión 40, `back_left` y `back_right` de 1,5 a 1,25 (o subir ese límite a 2,4 y dejarlos). Medido en una variante del scratch con esos valores: tramos rígidos +0,012 con canto 0 y todas las caras +0,2; +0,52 en nominal; cuña 2,00; caras ≤ 40,07°; construye. Corregir el comentario de `back_gap`.

2. **major — El warping de las esquinas inferiores exteriores se va a repetir: la v4 tiene ahí la misma geometría y ni el modelo ni la spec lo evitan.**
   Evidencia: `cuna-v3-warping.jpg` (esquina despegada ≈ 1 mm a los 15 mm de alto) y `d1.py` (0,0000 mm³ de diferencia fuera de \|x\| 79,7–83,3). `w2.py`: la pieza apoya en una U de franjas de 14 a 15 mm y 185 mm de largo; las dos esquinas de abajo tienen radio ≈ 2,9 mm en planta y encima de cada una hay un bloque de 27,8 mm de alto (9,5 cm³ sobre 478 mm² de cama en los 25 mm de la esquina; 19,2 y 24,8 cm³ en cada extremo). Es la forma que más tira: larga, angosta y con la masa en las puntas, en una impresora abierta. Los labios de los tramos bajos están a 13–17 mm de esas esquinas: lo que se levanta la esquina entra casi entero en una ranura con 0,24 a 0,37 mm de margen.
   La revisión v3-2 recomendó "sin borde" y ventilador al 100 % desde la capa 3. Con esta pieza eso fue un error y se retira.
   Arreglo, en `spec.md` (Printer constraints y Recomendaciones para el slicer) y en `print-setup.md`, como condición de impresión y no como sugerencia:
   - borde exterior de 8 a 10 mm pegado a la pieza, o como mínimo orejas de 20 a 25 mm en las dos esquinas inferiores exteriores y en la punta de cada brazo;
   - cama a 60–65 °C, limpia; primera capa lenta (≤ 30 mm/s);
   - ventilador apagado en las capas 1 a 3 y subiendo hasta 100 % recién hacia la capa 6 a 8 (el primer voladizo, la rampa de la cola, empieza en z ≈ 3; los de 40° del asiento y los apoyos, en z ≈ 9);
   - sin corrientes de aire: la impresora es abierta;
   - relleno ≤ 25 %; no más paredes que las 5 pedidas;
   - pieza centrada en la cama;
   - antes de despegarla, mirar las cuatro puntas: si alguna se levantó más de 0,2 mm, el celular no va a entrar de ese lado.
   En el modelo no hace falta cambiar la forma. Opcional, si se acepta el cambio de aspecto: `bottom_r` de 2 a 6.

3. **minor — El aprieto de 0,15 mm se pierde con 0,07 a 0,1 mm de error hacia el lado flojo; la queja original era el juego.**
   Evidencia: `t1b.py`, fila "zonas". Nominal 1,1 N por lado. Con todas las caras 0,1 abiertas: sin aprieto con canto 0,2 (0,08 mm de juego) y 0,20 con canto 0,4. Con 0,2: 0,21 a 0,46 mm de juego arriba (la dimensión 10 admite 0,3 en el peor caso; con la convención de la v3-2 da 0,19). Sin aprieto las rampas tampoco centran: el celular se corre hasta 0,35–0,55 mm por lado.
   Juicio: no se cae ni golpea. Abajo queda en la cuña por su peso, la inclinación de 15° lo recuesta contra las rampas y la nariz lo retiene por forma. Pero al moverlo con la mano se nota.
   Lo que frenó a la v3 fueron los tramos rígidos, no las zonas: están en la parte flexible y apretar más ahí solo cuesta fuerza.
   Arreglo (en la misma vuelta que el 1): `grip` a 0,30 y la dimensión 41 a ese valor. Medido en la variante: el aprieto se mantiene con las caras 0,1 abiertas (0,09 a 0,19 por lado con canto ≤ 0,2); peor caso flojo 0,28 mm (≤ 0,3); peor caso apretado 0,84 mm por lado, unos 6,4 N laterales, que entra a mano.

4. **minor — La nariz ya no tiene precarga: con esquina de radio 3 el celular sube 0,69 mm antes de que enganche.**
   Evidencia: `n1.py`. Esquina 2: 0,000. Esquina 1,5: 0,24 mm de interferencia lateral (≈ 2 N, el brazo cede). Esquina 3: 0,69 mm libres (v3: 0,54). Es lo que pide la dimensión 42 (`nose_grip` = 0).
   Arreglo: ninguno ahora. Si se nota, medir el radio real de la esquina y ajustar `nose_grip`.

5. **minor — Siguen abiertos, sin cambio, los hallazgos 2, 5, 6 y 7 de la revisión v3-2.**
   Tirón de hasta 17–19 N para sacarlo si todo cae del lado apretado; margen de 1,0 mm bajo el borde del canal con cable Ø4,6; números de construcción fuera de `PARAMS` (`wall + 2`, `wall + 3`, `chan_depth + 4`, `ext = 3.0`, `over = 0.5`, `z_end = 60.0`, `seat + 15`); el asiento en cuña cede ante un apretón firme en el borde inferior.
   Arreglo: los de la v3-2; ninguno frena la impresión.
