<!-- print3d: stage=spec status=approved updated=2026-12-28 -->

# Cuna para S23 Ultra sobre el arco RS50 (Printables 1959251)

## Summary

Cuna propia para un Samsung Galaxy S23 Ultra **sin funda**, horizontal, con la pantalla inclinada **15° hacia atrás**, para usarlo como dashboard de SimHub. Se desliza en la cola de milano del **arco original** del modelo de Printables, que se imprime tal cual, y se traba con un **perno de PLA** desmontable.

Se entregan dos cuerpos: `cuna` y `perno`. Los dos en PLA y sin soportes. Reemplazan a la cuna original, las mordazas y el taco de TPU.

### Ejes

Todo se mide sobre el arco ya montado:

- **x**: a lo ancho, 0 en el centro. Es la X del arco.
- **h**: altura sobre el piso de la canaleta. h = Y del arco − 21,75.
- **s**: del conductor hacia el fondo, 0 en la cara delantera. Es la Z del arco.

| | Montado | Arco (`rs50_base_*.3mf`) | Cuna original (`phone_cradle.3mf`) |
|---|---|---|---|
| Hacia el conductor | −s | −Z (el lado del tope) | +Y |
| Arriba | +h | +Y | +Z |
| Derecha del conductor | −x | −X | −X |

**Qué cara mira al conductor:** la del tope, Z = 0 del arco. Coinciden tres datos: el tope está en Z 0–3; la descripción dice "slide from the rear … until it hits the front end-stop"; y en la foto del PDF (pág. 1) la pantalla mira al aro, con la cuna sobre el borde delantero del arco.

**15° hacia atrás:** el borde superior del celular se aleja del conductor, hacia +s (+Z del arco, −Y de la cuna original). La pantalla queda mirando al conductor y un poco hacia arriba. Al revés, miraría al piso.

## Function and loads

- **Peso:** celular 234 g (2,3 N), más la cuna, estimada en 60–90 g.
- **Centro de masa del celular:** aproximadamente s = 19, h = 49 mm. La inclinación lo corre unos 10 mm hacia atrás respecto de una pantalla vertical en el mismo lugar. Cae dentro del tramo encastrado (s = 3,2 a 48), así que en reposo no vuelca hacia el conductor.
- **Toque en la pantalla:** es la carga que manda. 10 N en el borde superior dan unos 0,85 N·m sobre la cola de milano, hacia atrás. Diseñar para **1 N·m** (criterio de esta spec).
- **Vibración del force feedback:** continua. No debe aflojar el perno ni sacar el celular.
- **Uso:** el celular entra y sale desde arriba, con una mano, en cada sesión. La cuna se saca del arco pocas veces.

Requisitos de función:

1. **Apoyo sobre los rieles:** los hombros de la cuna apoyan en los rieles a ambos lados y se extienden hacia atrás al menos hasta s = 25, para que el peso caiga dentro del apoyo.
2. **Retención del celular sin TPU:** lo sostienen la gravedad y los 15°, que lo asientan contra los apoyos traseros, más labios delante y detrás. Un **elemento elástico integrado en PLA** empuja un lado corto con 2–4 N y elimina el juego lateral. Flexa en el plano de las capas, con deformación ≤ 1 % en su posición de trabajo. Si pierde fuerza, el celular igual queda retenido.
3. **Apoyos laterales:** el lado derecho (USB-C) es bajo. El izquierdo es alto, para que tocar arriba no haga cabecear el celular. Quedan libres al menos 18 mm de celular por encima, para agarrarlo.
4. **Traba:** el perno entra desde arriba por el apoyo del celular, cruza la cuna y entra en el agujero del arco. Impide que la cuna salga hacia atrás.
   - **No se sale:** con el celular puesto, la cabeza queda debajo de él y no puede subir lo suficiente para destrabar. Sin celular, la retiene una interferencia leve con la cuna.
   - **Se saca:** sin el celular, haciendo palanca con la uña o un destornillador plano en una muesca de la cabeza. No se puede empujar desde abajo, porque ahí está la carcasa de la base.
5. **Respaldo abierto:** solo se tocan los bordes del celular, para que ventile y no apoye en las cámaras.

**Capas:** no deben quedar perpendiculares a la flexión de los brazos ni a la del travesaño inferior. Ver Printer constraints.

## Interfaces and measurements

Medido por código sobre las mallas de `source/`. Las dos variantes del arco (`clean` y `antiwarp`) tienen la misma interfaz.

| Objeto | Dimensión | Valor | De dónde sale |
|---|---|---|---|
| Arco, canaleta | ancho en la boca (h = 6) / en el piso (h = 0) | 30,0 / 42,0 mm, lados a 45° | malla |
| Arco, canaleta | profundidad | 6,0 mm | malla |
| Arco, tope delantero | posición y altura | s = 0 a 3,0; todo el ancho; alto hasta h = 6,0, igual que los rieles | malla |
| Arco, final de la canaleta | extremo trasero, abierto | s = 48,0 | malla |
| Arco, rieles | cara superior plana | \|x\| = 15 a 29, h = 6,0; más afuera el arco baja | malla |
| Arco, agujero del perno | gota Ø6,0, eje vertical, punta hacia atrás | centro x = 0, s = 8,0; ocupa s = 5,0 a 12,2 | malla |
| Arco, espesor bajo la canaleta | del piso a la cara interna | 4,4 mm | malla |
| Arco, texto en el piso | relieve o grabado | **grabado** 0,35 mm, s ≈ 27,5–32,6; no estorba | malla |
| Cola macho original | ancho abajo / arriba, alto | 41,13 / 29,43 mm, 5,85 mm, lados a 45° | malla |
| Cola macho original | largo | 44,8 mm (s = 3,2 a 48,0), no 48 | malla |
| Ajuste original | holgura | 0,15 mm entre base y piso; **0,20 mm por lado**, perpendicular a la cara a 45°, con los hombros apoyados | calculado de las dos mallas |
| Agujero en la cuna original | Ø y posición | Ø6,0; centro a 4,8 mm del frente de la cola | malla |
| Perno TPU original | Ø, largo | Ø5,5 × 13,2 mm; termina 0,5 mm antes de la cara interna del arco | `rs50_tpu_customizer.scad` |
| Cuna original | ancho total; frente | 193,6 mm; al ras del arco, s = 0 | malla |
| S23 Ultra sin funda | largo × ancho × espesor | 163,4 × 78,1 × 8,9 mm, sin contar cámaras | ficha de Samsung |
| USB-C | posición | centrado en el lado corto (a unos 39 mm del apoyo) | supuesto; el lado queda abierto hacia arriba |
| Cámaras | saliente y distancia a los bordes | sin medir | se evita: ver dimensión 13 |

El juego entre la cuna y la base RS50 no se midió. No hace falta si la cuna queda por encima de h = 6 fuera de la canaleta y no pasa de s = 0 hacia el conductor, como la original.

## Critical dimensions

| # | Dimensión | Valor | Tolerancia | Fuente | Encaje |
|---|---|---|---|---|---|
| 1 | Cola macho: ancho abajo / en el hombro | 41,13 / 29,43 mm, 45° | ±0,1 | cuna original | `sliding` (el ajuste ya probado) |
| 2 | Cola macho: alto, de la base al hombro | 5,85 mm | ±0,1 | cuna original | `sliding` |
| 3 | Cola macho: tramo que ocupa | s = 3,2 a 48,0 | +0 / −0,3 atrás | cuna original | libre |
| 4 | Agujero del perno en la cuna | Ø6,0; centro x = 0, s = 8,0 (4,8 mm detrás del frente de la cola) | ±0,1 | cuna original y arco | ver 5 y 6 |
| 5 | Perno: Ø del tramo que entra en el arco | 5,5 mm | ±0,1 | perno original | `sliding` (0,25 por lado) |
| 6 | Perno: retención dentro de la cuna | interferencia local 0,1–0,2 mm en diámetro (p. ej. nervios), sin apretar en todo el largo | ±0,05 | criterio; PLA no cede como TPU | `press_fit` leve |
| 7 | Perno: cuánto entra en el arco | 3,5 mm bajo el piso de la canaleta; **nunca más de 3,9** (la carcasa está debajo) | +0,4 / −0,5 | malla | libre |
| 8 | Perno: cabeza respecto del apoyo del celular | hundida 0,2–0,8 mm, sin sobresalir | — | criterio | libre |
| 9 | Inclinación del plano de la pantalla | 15° respecto de la vertical, hacia +s | ±0,5° | usuario | — |
| 10 | Hueco, espesor: juego real delante-detrás | 0,4–0,8 mm sobre 8,9 mm, contado donde el celular toca el apoyo trasero | — | Samsung + `tolerances.yaml` | `loose` |
| 11 | Hueco, largo | 163,4 mm + 0,4 del lado rígido; del otro lado, el elemento elástico invade 1–2 mm en reposo y puede ceder hasta 0,4 mm más allá del borde | ±0,2 | Samsung + `tolerances.yaml` | `loose` + resorte |
| 12 | Labios delanteros sobre la pantalla | ≤ 3,0 mm desde el borde del celular | — | criterio: no tapar el dashboard | libre |
| 13 | Apoyos traseros sobre el respaldo | ≤ 3,0 mm hacia adentro desde el borde | — | criterio: no tocar cámaras | libre |
| 14 | Pared del lado USB-C (−x) | ≤ 28 mm sobre el apoyo; nada por encima | — | USB-C a unos 39 mm | libre |
| 15 | Pared del lado opuesto (+x) | 55–60 mm sobre el apoyo | — | criterio: estabilidad | libre |
| 16 | Frente de la cuna | nada delante de s = 0 | +0 | cuna original | libre |
| 17 | Material entre el apoyo del celular y el hombro | ≥ 4 mm en el punto más bajo | — | cuna original (4,2 mm) | libre |
| 18 | Ancho total | ≤ 193,6 mm | — | cuna original | libre |

## Material and environment

**PLA para la cuna y el perno**, lo único que tiene el usuario. Es aceptable acá: la cuna no toca la base, la carga es baja y lo que flexa trabaja con ≤ 1 % de deformación. El celular calienta al cargar con la pantalla encendida, por eso el respaldo va abierto. Uso interior, sin sol directo.

**Riesgo: el arco en PLA.** No cambia nuestra pieza, pero es el punto débil del conjunto:

- Va pegado a la zona de ventilación del motor y sus clips flexan. El PLA ablanda cerca de los 55 °C, es frágil al flexar y cede con el tiempo bajo carga. El autor lo desaconseja.
- Si un clip se afloja o se parte, el celular cae sobre el aro.
- **Recomendación:** imprimir el arco en PETG, que la Ender-3 V3 acepta. Alcanza con un rollo chico o encargar solo esa pieza.
- Si igual se imprime en PLA: probar antes el `RS50_Fit_Stencil` del autor (está en Printables, no en `source/`), usarlo primero sin celular, y revisar los clips después de una hora de juego y luego cada semana. Ante deformación, marcas blancas o juego, no usarlo más.

## Printer constraints

- **Cama:** entra entera (214 × 214 mm útiles). Ocupa menos de 194 mm de ancho, unos 80 mm de fondo y unos 50 mm de alto.
- **Orientación de la cuna: el plano frontal (el de la pantalla) contra la cama, la cola de milano hacia arriba.** El modelo sale girado 15° respecto de la posición montada: el eje de impresión es la perpendicular a la pantalla, hacia atrás.
  - **Sin soportes:** la cola sube a 15° de la vertical y sus flancos quedan a unos 10°. Paredes, travesaño y elemento elástico son paredes verticales.
  - **Resistencia:** las capas quedan paralelas a la pantalla. El peso y el toque flexan brazos, travesaño y elemento elástico a lo largo de las capas.
  - **Única carga entre capas:** la flexión de la lengüeta trasera de la cola. Con 1 N·m son unos 5 MPa en la sección de 5,85 mm sola. Hay que engrosar por encima de los rieles, con una transición gradual y sin escalón brusco.
- **Orientaciones descartadas:** como la original (cola en la cama), los hombros y el travesaño vuelan y piden soportes. De pie sobre un lado corto, la cola empieza en el aire y el travesaño flexa separando capas.
- **Voladizos que hay que resolver a 45° en esta posición:**
  - **Apoyos traseros del celular:** su cara interna va a 45°, no plana. Un respaldo plano detrás del celular sería un techo de 163 mm: no va.
  - **Extremo delantero de la cola:** queda como techo casi horizontal. Necesita una rampa a 45° de la impresión, que retira la base de la cola unos 3,4 mm más atrás que el hombro. El contacto con el tope queda en la parte alta. La rampa abre el frente del agujero del perno en su parte baja; se acepta, porque el perno apoya arriba.
  - **Agujero del perno y alojamiento de la cabeza:** quedan casi horizontales. Gota con la punta hacia atrás (+s) y techos de hasta 10 mm.
- **Perno:** acostado, con una cara plana en la cama y las capas a lo largo del eje, para que no se parta al hacer palanca. La cara plana no puede reducir el contacto dentro del arco a menos de media circunferencia.
- **Soportes:** ninguno, en ninguna de las dos piezas.
- **Paredes:** ≥ 2,4 mm en travesaño, brazos y raíz de labios; ≥ 1,2 mm en el elemento elástico y en el resto. Alrededor del elemento elástico, separación ≥ 0,5 mm para que no se suelde.
- **Curvas y estética:** el pedido no trae ninguna. Bordes que tocan el celular, sin filo; borde en contacto con la cama, chaflán de 0,4–0,6 mm.
- **Prueba barata:** al imprimir la cuna, los primeros 15 mm ya incluyen labios, hueco y apoyos traseros. Conviene cortar ahí una primera prueba y verificar el calce del celular antes de imprimirla completa.
- **Montaje:** la cuna entra desde atrás y necesita unos 50 mm libres. Es más fácil encastrarla en el arco antes de enganchar el arco en la base.

## Open questions

1. ¿Qué parte se diseña? Define todo el modelo. Por defecto: solo la cuna, sobre el arco original sin modificar. [blocking]
   **Answer:** Solo la cuna; el arco original se imprime tal cual.
2. ¿Celular con funda o sin funda? Define el hueco. Por defecto: sin funda. [blocking]
   **Answer:** Sin funda, 163,4 × 78,1 × 8,9 mm.
3. ¿Qué inclinación de pantalla? Define la orientación del hueco y la de impresión. Por defecto: fija, 15° hacia atrás. [blocking]
   **Answer:** Fija, 15° hacia atrás.
4. ¿Qué filamentos hay? Define la traba y la retención, que en el original son de TPU. Por defecto: PLA. [blocking]
   **Answer:** Solo PLA.
5. ¿De qué lado sale el cable USB-C? Cambia cuál es la pared baja. Por defecto: a la derecha mirando la pantalla, con los botones de volumen y encendido hacia arriba. A la izquierda no conviene: el celular quedaría apoyado sobre los botones y habría que rebajar el apoyo en esa zona, además de espejar la cuna. Conviene decidirlo antes de modelar. [non-blocking]
   **Answer:** (default) cable a la derecha, botones hacia arriba.
6. ¿El celular tiene vidrio templado o lámina en la pantalla o en el respaldo? Suma espesor y puede consumir el juego del hueco. Por defecto: no tiene; el juego admite hasta unos 0,4 mm. Si tiene más, medir el espesor total con calibre, lejos de las cámaras. [non-blocking]
   **Answer:** (default) sin vidrio ni lámina.
7. ¿Podés conseguir PETG para el arco? No cambia la cuna, pero el arco en PLA es el riesgo principal (ver Material and environment). Por defecto: se sigue con PLA, con la prueba y las revisiones indicadas. [non-blocking]
   **Answer:** (default) se sigue con PLA, con la prueba y las revisiones indicadas.
8. Las holguras de `tolerances.yaml` son genéricas (`calibrated: false`). La cola copia el ajuste original, pero ese ajuste se probó en PETG/ASA y con otra impresora. `/calibrate` haría más confiables la cola, el perno y el hueco. Por defecto: valores genéricos y la prueba de 15 mm. [non-blocking]
   **Answer:** (default) valores genéricos y prueba de 15 mm.

## Checks

`bodies: 1` vale para cada archivo exportado: `cuna` y `perno` se verifican por separado. No se declara `bbox`, porque la spec solo fija máximos (dimensión 18). El revisor verifica la interfaz con secciones.

```yaml
bodies: 1
tolerance: 0.1
min_wall_mm: 1.2
supports: false
max_overhang_mm2: 30   # solo techos chicos: agujero del perno y alojamiento de la cabeza
```

## Out of scope

- Modificar o rediseñar el arco. Su licencia es CC BY-NC-ND: se imprime como está.
- Las piezas de TPU y la cuna originales (CC BY-NC-SA). Si algún día se publica esta cuna, hay que revisar antes la licencia, porque copia la interfaz.
- Otros celulares, uso con funda, inclinación ajustable o uso vertical.
- Sujeción del cable, carga inalámbrica y MagSafe.
- Sacar el S Pen con el celular puesto: puede quedar tapado por la pared baja.
- Configurar SimHub.
