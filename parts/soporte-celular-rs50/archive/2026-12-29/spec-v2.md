<!-- print3d: stage=spec status=approved updated=2026-12-29 -->

# Cuna para S23 Ultra sobre el arco RS50: brazo derecho con ventana USB-C y cable por atrás

## Summary

Cambio sobre la cuna ya aprobada (`archive/2026-12-29/`): Samsung Galaxy S23 Ultra **sin funda**, horizontal, inclinado **15° hacia atrás**, sobre el **arco original** de Printables 1959251, trabado con un perno de PLA.

Cambian tres cosas:

1. El **brazo derecho** (−x, lado USB-C) sube hasta la altura del izquierdo y sostiene también la parte alta del celular. Tiene una **ventana abierta hacia atrás** para la ficha.
2. El **cable** va por detrás de la cuna, de derecha a izquierda, en ganchos integrados. Un anclaje evita que un tirón llegue a la ficha. Sale por la izquierda, hacia la PC.
3. Se corrigen cuatro hallazgos menores de la revisión anterior (ver "Hallazgos que se incorporan").

Todo lo demás queda igual. Se entregan dos cuerpos, `cuna` y `perno`, en PLA y sin soportes.

### Ejes

Montado, igual que en la spec anterior:

- **x**: a lo ancho, 0 en el centro. La derecha del conductor es **−x**.
- **h**: altura sobre el piso de la canaleta del arco.
- **s**: del conductor hacia el fondo, 0 en la cara delantera del arco.

De impresión (los de `model.py`, antes de centrar en la cama): **y** hacia arriba por la pantalla, **z** perpendicular a la pantalla hacia atrás, con z = 0 en la cama. El celular apoya en y = 14,4 y ocupa z = 2,4 a 11,3. "Sobre el apoyo" significa y − 14,4.

## Function and loads

Sigue valiendo:

- **Peso:** celular 234 g. La carga que manda es el toque en la pantalla: 10 N en el borde superior, 1 N·m sobre la cola de milano. Hay vibración continua del force feedback.
- **Uso:** el celular entra y sale **desde arriba, con una mano**, en cada sesión.
- **Retención:** gravedad, 15°, labios delante, apoyos detrás y resorte de PLA integrado en +x. El respaldo queda abierto.
- **Traba:** el perno entra desde arriba por el apoyo y se saca haciendo palanca, sin el celular.

Requisitos nuevos:

1. **Brazo derecho alto.** Por encima de la ventana hay otro tramo con labio delantero y apoyo trasero, como los del brazo izquierdo. El tramo de abajo se mantiene, porque ahí empuja el resorte. Los dos tramos llevan entrada achaflanada: al bajar, el celular pasa por el de arriba y vuelve a entrar en el de abajo.
2. **Ventana USB-C.** La ficha se enchufa con el celular ya puesto y se desenchufa antes de sacarlo. El cuerpo de la ficha atraviesa la pared y llega hasta el celular.
   - Queda **abierta hacia atrás**. Los dos tramos del brazo se unen solo por una **franja delantera**, que es la continuación del labio.
   - Admite ficha recta y ficha a 90° con el cable **hacia atrás**.
   - No admite ficha a 90° con el cable hacia arriba o hacia abajo: su cuerpo choca con el brazo.
3. **Franja delantera.** Es el punto débil nuevo. Con 8 N hacia atrás en el tramo de arriba (la mitad de un toque de 10 N, con palanca), la tensión debe ser ≤ 20 MPa. Con 13 mm de ancho × 2,4 mm de espesor da unos 16 MPa y cede unos 0,9 mm. Con los 6,8 mm actuales (pared más labio) daría 30 MPa y 1,7 mm: **no alcanza**. Se ensancha hacia afuera (−x), por delante de la ficha.
4. **Recorrido del cable.** Ventana → bucle flojo → anclaje en el travesaño, del lado derecho → por encima de la lengua trasera → gancho de salida en el travesaño, del lado izquierdo → PC.
   - Sobre la lengua el cable solo apoya. No se le hace ranura, porque es la sección más cargada.
   - Los tramos entre ganchos quedan sostenidos por la lengua y por la gravedad.
5. **Anclaje (alivio de tensión).** Sostiene el cable por fricción o cuña. Criterio de diseño: un tirón de **10 N** a lo largo del cable, desde el lado de la PC, no lo hace correr. No alcanza con un gancho que solo evite que se salga. Entre el anclaje y la ficha queda un bucle flojo.
6. **Ganchos.** El cable se pone y se saca a mano, sin herramientas, desde atrás.
   - Lo que flexa es **el cable, no el plástico**. Los ganchos crecen en z, así que un clip elástico flexaría separando capas.
   - Formas que imprimen y admiten un rango de diámetros: postes rígidos alternados con uña a 45°, y una ranura en V para el anclaje. El modelador decide.
   - El gancho de salida retiene también cuando el cable tira hacia atrás o hacia abajo.
7. **Lo que el cable no puede estorbar:** entrada y salida del celular, perno, deslizamiento de la cuna en la cola desde atrás, y el borde superior del celular con encendido y volumen.

**Capas:** quedan paralelas a la pantalla. No deben cargarse en z. Brazos, franja, travesaño y resorte flexan a lo largo de las capas. Los ganchos son la única carga nueva entre capas: van cortos y de raíz gruesa (dimensión 27).

### Hallazgos que se incorporan

| Hallazgo de la revisión | Decisión |
|---|---|
| 1. Perno Ø5,5 justo en agujeros Ø6,0 horizontales | **Sí:** perno Ø5,3 (dimensión 5). Los agujeros no cambian |
| 2. Cabeza del perno sin entrada ni margen para el techo en puente | **Sí:** chaflán de 0,3–0,4 mm en el extremo inferior de los nervios y 0,15 mm más de holgura en el lado +s del alojamiento (dimensión 28) |
| 3. Resorte en el piso del rango de fuerza | **Sí:** hoja de 1,8 mm. Da unos 2,8 N, con 0,42 % de deformación en trabajo y 0,73 % a tope |
| 4. Cresta fina en el remate trasero de la cola | **No:** no carga ni encastra, y no se toca la interfaz |
| 5. Falta chaflán de cama en el resorte | **No:** las separaciones medidas (≥ 1,4 mm) alcanzan, y el chaflán afinaría la hoja en sus primeras capas |
| 6. Muesca en V de 0,5 mm en la punta de las paredes | **Sí:** en todas las puntas, incluidas las nuevas |
| 7. Números sueltos en `model.py` | **Parcial:** todo número nuevo va a `PARAMS`. De los viejos, al menos `slot_in`, el radio de la raíz de la hoja y el chaflán del perno |

## Interfaces and measurements

La interfaz con el arco no cambia. La tabla completa medida sobre las mallas está en `archive/2026-12-29/spec.md`.

| Objeto | Dimensión | Valor | De dónde sale |
|---|---|---|---|
| Arco, canaleta | boca / piso / profundidad | 30,0 / 42,0 / 6,0 mm, lados a 45° | malla |
| Arco, tope y final de la canaleta | s | 0 a 3,0 / 48,0 | malla |
| Arco, agujero del perno | gota Ø6,0, centro | x = 0, s = 8,0 | malla |
| Arco, parte más alta | h | 6,0 (rieles); nada por encima | malla |
| S23 Ultra sin funda | largo × ancho × espesor | 163,4 × 78,1 × 8,9 mm, sin cámaras | ficha de Samsung |
| Puerto USB-C | centro sobre el apoyo | 39 mm (mitad de 78,1) | **supuesto** centrado; sin medir |
| Puerto USB-C | centro en el espesor | z = 6,85 (mitad de 8,9 más el labio) | **supuesto** centrado; sin medir |
| Ficha USB-C, cuerpo plástico | ancho × espesor | máximo de la norma 12,35 × 6,5 mm; hay más grandes. La ventana admite hasta 13 × 8 | norma USB-C; **la del usuario no está medida** |
| Ficha recta | cuánto sobresale del celular | 25–35 mm, más la curva del cable | estimado |
| Cable | diámetro | 3,0 a 5,0 mm | rango por defecto; **sin medir** |
| Cuna actual, cara trasera del travesaño | franja disponible en z = 16,4 | y = 10,2 a 17,2: 7 mm de alto | medido en `out/` |
| Cuna actual, lengua trasera | cara superior | h ≈ 12,8 junto al celular y 10,5 atrás: baja hacia el fondo, así que el cable tiende a alejarse del celular | medido en `out/` |
| Botones de encendido y volumen | posición | borde superior, sin nada encima | orientación ya elegida |

A la altura del puerto, el plano del celular está unos 15–19 mm detrás de s = 0. El aro completo queda delante de ese plano, y ni la ficha ni el cable deben cruzarlo.

## Critical dimensions

Se conserva la numeración anterior, porque `model.py` la cita. Cambian la 5 y la 14; las 19 a 28 son nuevas.

| # | Dimensión | Valor | Tolerancia | Fuente | Encaje |
|---|---|---|---|---|---|
| 1 | Cola macho: ancho abajo / en el hombro | 41,13 / 29,43 mm, 45° | ±0,1 | cuna original | `sliding` (ajuste original) |
| 2 | Cola macho: alto | 5,85 mm | ±0,1 | cuna original | `sliding` |
| 3 | Cola macho: tramo | s = 3,2 a 48,0 | +0 / −0,3 atrás | cuna original | libre |
| 4 | Agujero del perno en la cuna | Ø6,0; x = 0, s = 8,0 | ±0,1 | cuna original y arco | ver 5 y 6 |
| 5 | **Perno: Ø del vástago (antes 5,5)** | **5,3 mm** | ±0,1 | revisión, hallazgo 1 | `sliding` |
| 6 | Perno: interferencia de la cabeza | 0,1–0,2 mm, solo en los nervios | ±0,05 | criterio | `press_fit` leve |
| 7 | Perno: cuánto entra en el arco | 3,5 mm bajo el piso; **nunca más de 3,9** | +0,4 / −0,5 | malla | libre |
| 8 | Perno: cabeza bajo el apoyo | hundida 0,2–0,8 mm | — | criterio | libre |
| 9 | Inclinación de la pantalla | 15° hacia +s | ±0,5° | usuario | — |
| 10 | Hueco, espesor: juego real | 0,4–0,8 mm sobre 8,9, también en el tramo nuevo | — | Samsung + `tolerances.yaml` | `loose` |
| 11 | Hueco, largo | 163,4 + 0,4 del lado rígido; el resorte invade 1–2 mm y cede hasta 0,4 más allá del borde | ±0,2 | Samsung + `tolerances.yaml` | `loose` + resorte |
| 12 | Labios sobre la pantalla | ≤ 3,0 mm, también en la franja y el tramo nuevo | — | criterio | libre |
| 13 | Apoyos traseros sobre el respaldo | ≤ 3,0 mm | — | criterio | libre |
| 14 | **Brazo derecho (−x), alto total (antes ≤ 28)** | 57–60 mm sobre el apoyo; quedan ≥ 18 mm de celular libres arriba | — | pedido | libre |
| 15 | Brazo izquierdo (+x), alto | 55–60 mm sobre el apoyo | — | criterio | libre |
| 16 | Frente de la cuna, la ficha y el cable | nada delante de s = 0 | +0 | aro completo | libre |
| 17 | Material entre el apoyo y el hombro | ≥ 4 mm | — | cuna original | libre |
| 18 | Ancho total de la cuna, sin ficha ni cable | ≤ 193,6 mm | — | cuna original | libre |
| 19 | Ventana USB-C, a lo alto | de 29 a 49 mm sobre el apoyo: 20 mm, centrada en 39 | ±0,5 | puerto supuesto + ficha de 13 mm, ±3,5 de margen | libre |
| 20 | Ventana USB-C, en z | desde la cara trasera de la franja (z = 2,4) hacia atrás, **sin nada que la cierre** | ±0,1 | ficha de 8 mm de espesor | libre |
| 21 | Franja delantera junto a la ventana | ≥ 13 mm de ancho en x (labio incluido) × 2,4 mm de espesor, en todo el alto de la ventana | +0,1 / −0 en el espesor | cálculo de flexión | libre |
| 22 | Diámetro de cable que aceptan anclaje y ganchos | 3,0 a 5,0 mm | — | por defecto | sin flexar plástico |
| 23 | Zona del cable y de los ganchos | z ≥ 16,4 (≥ 5 mm detrás del celular) y h ≥ 6,0, sin pasar de s = 48 | — | entrada del celular, arco y soporte futuro | libre |
| 24 | Anclaje | entre x = −80 y −50 | — | criterio | cuña o fricción, 10 N |
| 25 | Gancho de salida | entre x = +50 y +80 | — | PC a la izquierda | libre |
| 26 | Radio de curva que imponen las guías | ≥ 10 mm; ≥ 20 mm en los primeros 30 mm desde la ficha. Sin aristas vivas contra el cable | — | criterio para cable de 5 mm | libre |
| 27 | Ganchos y anclaje: raíz / alto | ≥ 3,0 mm de espesor × ≥ 8 mm de largo / ≤ 12 mm sobre la cara trasera | — | ≤ 10 MPa entre capas con 10 N | libre |
| 28 | Alojamiento de la cabeza: holgura en el lado +s | 0,40 mm (antes 0,25) | ±0,05 | revisión, hallazgo 2 | `loose` |

## Material and environment

**PLA para la cuna y el perno**, lo único que tiene el usuario. Sirve: uso interior, sin sol directo, y el resorte trabaja con ≤ 1 % de deformación. El respaldo sigue abierto para que el celular ventile mientras carga.

El PLA cede con carga sostenida y es frágil en flexión repetida. Por eso ningún gancho depende de un clip que flexe, y el anclaje se prueba con el cable real.

**Sigue vigente el riesgo del arco en PLA:** va cerca del calor del motor y sus clips flexan. Se recomienda PETG para el arco. Si va en PLA, usarlo primero sin celular, revisarlo tras una hora de juego y luego cada semana.

## Printer constraints

- **Cama:** entra (214 × 214 mm útiles). El ancho pasa de 177 a unos 184 mm. El alto sigue en 47,9 mm, fijado por la cola.
- **Orientación de la cuna: no cambia.** La pantalla va contra la cama y la cola hacia arriba. Los brazos, la ventana y la franja son paredes verticales, y las capas quedan a lo largo de la flexión.
- **Perno:** acostado sobre su cara plana.
- **Soportes: ninguno**, en ninguna de las dos piezas.
- **Por qué la ventana no lleva puente trasero.** Se evaluó cerrar el brazo por detrás de la ventana con un puente de 20–28 mm:
  - Imprime en PLA, pero deja al menos 80 mm² de techo plano, contra el tope de 30 mm².
  - Bloquea la ficha a 90° hacia atrás, que es la que mejor acomoda este cable.
  - La ventana abierta no agrega ningún voladizo. El costo es una unión más flexible, y por eso la franja se ensancha (dimensión 21).
- **Apoyo trasero del tramo nuevo:** cara interna a 45°, como los existentes.
- **Ganchos y anclaje:** crecen desde la cara trasera del travesaño (z = 16,4), que en la cama mira hacia arriba, y abren hacia +z. Las uñas van a ≤ 45°.
  - La franja disponible tiene solo 7 mm. Si hace falta más, se ensancha hacia +y con una rampa a 45° por encima de z = 16,4.
  - Hacia abajo no se puede ensanchar: limita h = 6.
- **Voladizos ya aceptados:** agujero del perno en gota, techo del alojamiento de la cabeza (20,5 mm²) y rampa delantera de la cola a 45°. La holgura nueva del alojamiento no debe pasar el tope de 30 mm².
- **Paredes:** ≥ 2,4 mm en travesaño, brazos, franja y raíz de labios; ≥ 3,0 mm en la raíz de los ganchos; ≥ 1,2 mm en el resto. Se aceptan los nervios del perno (0,8 mm) y los filos cortos que explica la revisión anterior.
- **Curvas:** solo las que guían el cable, y en planta (paredes verticales). Borde de cama con chaflán de 0,4–0,6 mm, salvo en el resorte.
- **Prueba barata:** cortar una primera impresión a los 15 mm de alto. Ya incluye labios, franja, ventana y casi todos los apoyos traseros. Verificar el calce del celular, que la ficha entre hasta el fondo y que el perno pase. Los ganchos quedan más arriba y no entran en esa prueba.

## Open questions

1. ¿Qué parte se diseña? Define todo el modelo. Por defecto: solo la cuna. [blocking]
   **Answer:** Solo la cuna, sobre el arco original sin modificar.
2. ¿Celular con funda o sin funda? Define el hueco. Por defecto: sin funda. [blocking]
   **Answer:** Sin funda, 163,4 × 78,1 × 8,9 mm.
3. ¿Qué inclinación de pantalla? Define el hueco y la orientación de impresión. Por defecto: 15° fija. [blocking]
   **Answer:** Fija, 15° hacia atrás.
4. ¿Qué filamentos hay? Define la traba y la retención. Por defecto: PLA. [blocking]
   **Answer:** Solo PLA.
5. ¿Se invierte el celular para que el USB-C quede a la izquierda? Define qué brazo lleva la ventana. Por defecto: no; el encendido quedaría abajo, cerca del centro, sobre el perno y la cola. [blocking]
   **Answer:** No se invierte. USB-C a la derecha, botones arriba, cable por atrás de derecha a izquierda (request.md, Change 2026-12-29).
6. ¿Qué ficha tiene el cable, recta o a 90°, y cuánto mide el cuerpo plástico (ancho × espesor)? Define la ventana. Por defecto: hasta 13 × 8 mm, recta o a 90° con salida hacia atrás. En la de 90°, el cuerpo no puede sobresalir más de 4,2 mm hacia la pantalla desde el centro del conector. Conviene la de 90° hacia atrás: la recta sobresale 25–35 mm a la derecha del celular, más la curva. Si la ficha es más grande, medirla con calibre antes de imprimir. [non-blocking]
   **Answer:** Ficha recta (el usuario no tiene cable en ángulo). Cuerpo de hasta 13 × 8 mm (default). La recta es el caso principal; la de 90° es opcional.
7. ¿Qué diámetro tiene el cable? Define anclaje y ganchos. Por defecto: de 3,0 a 5,0 mm. Un cable mallado grueso o plano puede no entrar; en ese caso, medirlo con calibre. [non-blocking]
   **Answer:** Cable estándar: 3,0 a 5,0 mm.
8. ¿El puerto USB-C está a 39 mm del borde largo? Ubica la ventana. Por defecto: centrado; la ventana tolera ±3,5 mm con una ficha de 13 mm. Se confirma con calibre en un minuto. [non-blocking]
   **Answer:** (default) centrado, a 39 mm.
9. El tramo alto del brazo derecho puede tapar parte de los orificios del lado corto (micrófono, parlante o bandeja SIM); no se midió dónde caen. Por defecto: se acepta, porque como dashboard no se usan. [non-blocking]
   **Answer:** (default) se acepta.
10. ¿Hay vidrio templado o lámina en la pantalla o el respaldo? Suma espesor y consume el juego. Por defecto: no; se admiten hasta unos 0,4 mm. [non-blocking]
    **Answer:** (default) sin vidrio ni lámina.
11. Las holguras de `tolerances.yaml` son genéricas (`calibrated: false`). `/calibrate` haría más confiables la cola, el perno y el hueco. Por defecto: valores genéricos y la prueba de 15 mm. [non-blocking]
    **Answer:** (default) valores genéricos y prueba de 15 mm.

## Checks

`bodies: 1` vale para cada archivo exportado: `cuna` y `perno` se verifican por separado. No se declara `bbox`, porque la spec solo fija máximos (dimensión 18). El revisor verifica con secciones la interfaz, la ventana, la franja y los ganchos, y comprueba que las dimensiones 1 a 4 sigan iguales a las del modelo archivado.

```yaml
bodies: 1
tolerance: 0.1
min_wall_mm: 1.2
supports: false
max_overhang_mm2: 30   # solo el techo del alojamiento de la cabeza y el agujero del perno
```

## Out of scope

- **Cordón de seguridad y apoyos de fieltro:** descartados por el usuario. No se proponen de nuevo ni se les deja lugar.
- **Soporte propio en dos mitades atornilladas, con unos 45 mm de elevación.** Es el próximo paso y espera las medidas de la base que tiene que tomar el usuario. Condiciona este cambio solo en dos puntos:
  - La cola de milano y el perno **no cambian** (dimensiones 1 a 4 y 7).
  - El cable queda por encima de h = 6 y no pasa de s = 48, para que la cuna sirva sin cambios sobre ese soporte.
- Modificar el arco original (licencia CC BY-NC-ND) o usar sus piezas de TPU.
- El cable, su largo y su recorrido desde la cuna hasta la PC. Tiene que ser de datos si SimHub se conecta por USB.
- Fichas a 90° con salida hacia arriba o hacia abajo, cables planos, carga inalámbrica y MagSafe.
- Sacar el S Pen con el celular puesto: puede quedar tapado por el tramo bajo del brazo derecho.
- Otros celulares, uso con funda, inclinación ajustable, uso vertical y configurar SimHub.
