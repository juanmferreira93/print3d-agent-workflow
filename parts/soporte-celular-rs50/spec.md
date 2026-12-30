<!-- print3d: stage=spec status=approved updated=2026-12-29 -->

# Cuna v3 para S23 Ultra: firme, con encastre a la izquierda y cable retenido

## Summary

Cuna de PLA para un Samsung Galaxy S23 Ultra **sin funda**, horizontal, inclinado **15° hacia atrás**. Se monta en la cola de milano del soporte ya entregado (`../soporte-gttrack`) y se traba con el **mismo perno ya impreso**. La v2 quedó floja. La v3 cambia cuatro cosas:

1. **Asiento de abajo en cuña:** el peso del celular lo empuja contra los labios delanteros, sin juego.
2. **Brazo izquierdo macizo hasta arriba**, sin resorte ni ranura, con una **nariz** que encastra sobre la esquina superior del celular.
3. **Cable en un canal en S** con paredes gruesas, en lugar del anclaje y los ganchos.
4. **Caras en ángulo más limpias**, por geometría y no con soportes.

No cambian la cola, el tope, el agujero del perno, el perno, los 15°, la ventana USB-C respecto del celular ni la orientación de impresión.

### Ejes

- Montado: **x** a lo ancho (la derecha del conductor es −x), **h** altura sobre el piso de la canaleta, **s** hacia el fondo.
- De impresión, los de `model.py` antes de centrar: **y** hacia arriba por la pantalla, **z** desde la pantalla hacia atrás, con z = 0 en la cama.
- **Piso del asiento:** y = 14,4, igual que en v2. "Sobre el piso" significa y − 14,4.
- El celular ya no toca ese piso: queda unos **0,7 mm más arriba**. "Sobre el celular" se mide desde su borde inferior.

## Function and loads

### Por qué la v2 quedó floja

| Causa | Cuánto | Evidencia |
|---|---|---|
| **Abajo:** el apoyo trasero es una rampa a 45° que se aleja del celular al subir, y el canto es redondeado | juego real ≈ 1,9 mm, contra 0,6 nominal | cálculo con radio 2,2; fotos 5 y 6 |
| **Brazos:** misma geometría en los lados cortos | ≈ 0,9 mm a la izquierda y 1,3 a la derecha, contra 0,4 a 0,8 nominal | cálculo con radio 0,8 |
| **Brazo izquierdo:** pared de 4,5 mm en los primeros 34 mm | con 10 N a 50 mm de alto cede ≈ 1,6 mm: 1,1 del brazo y **0,5 del travesaño** | cálculo; foto 1 |

- La hoja del resorte **no** era lo que abría la pared: nace del travesaño y solo toca el brazo a tope. El problema es que su ranura dejaba la pared fina.
- El labio delantero contribuye poco. El juego viene sobre todo de atrás.
- Engrosar solo el brazo no alcanza: el travesaño también se tuerce y hay que reforzarlo.

### Cómo se sostiene ahora

1. **Adelante:** todos los labios (abajo y los dos brazos) en el mismo plano, z = 2,4. Es la referencia del celular.
2. **Abajo:** la rampa trasera se adelanta. El canto trasero apoya en ella antes de llegar al piso, y el peso lo lleva hacia adelante hasta los labios. Una segunda rampa delantera no hace falta: los labios coplanares imprimen exactos y dan el mismo efecto.
3. **Arriba:** una zona de contacto maciza por brazo, en el apoyo trasero, aprieta levemente el canto corto. Su cara inclinada empuja a la vez hacia el centro y hacia adelante. El resto del apoyo queda con holgura chica y hace de tope.
4. **Encastre izquierdo:** al bajar, el celular separa apenas todo el brazo macizo. Al llegar abajo la nariz vuelve sobre la esquina y lo mantiene contra la cuña. No hay lengüeta ni pieza que flexe aparte.

**Tolerancia a ±0,2 mm.** Un error de impresión solo cambia cuánto sube el celular (0,3 a 1,2 mm sobre el piso) o cuánto aprieta la zona de contacto. El diseño se inclina a favor del aprieto: si queda duro se lijan dos zonas chicas, mientras que el juego no se corrige sin reimprimir.

### Encastre: valores de cálculo

E = 3000 MPa, a lo largo de las capas. Son estimaciones; el modelador las recalcula con sus secciones.

| Caso | v2 | v3 |
|---|---|---|
| 10 N hacia afuera, a 50 mm de alto | ≈ 1,6 mm | ≈ 0,3 mm; **máximo 0,5** |
| 10 N hacia afuera, en la punta (79 mm) | no llega | ≈ 0,9 mm; máximo 1,3 |
| Fuerza lateral para pasar la nariz (1,0 ± 0,3 mm) | — | ≈ 11 N (8 a 14) |
| Tensión y deformación al pasar | — | ≈ 5 MPa y 0,15 % |
| Tirón hacia arriba para sacarlo | — | ≈ 7 a 12 N; aceptable 5 a 15 |
| Empuje para meterlo, con el roce | — | ≈ 14 N; máximo 20 |

- Un brazo de 6 mm con el travesaño actual cedería 3,0 mm en la punta con 10 N. Por eso va de ≥ 9 mm en la raíz a ≥ 6,5 arriba, **con travesaño reforzado**.
- **Fluencia del PLA:** en reposo la nariz queda casi descargada (0 a 2 N nominal, 5 N en el peor caso, unos 2 MPa). Retiene por forma: si la precarga se relaja, el encastre sigue.
- **Sacar el celular:** tirar de él hacia arriba desde el lado izquierdo, o abrir la punta del brazo con el pulgar. Sin herramientas.

### Por qué la nariz va de un solo lado

El usuario la quería en los dos si se podía. A la derecha no es robusta:

- La ventana USB-C deja solo la franja de 14 × 2,4 mm como unión. Con un brazo de 79 mm, 10 N adelante o atrás en la punta dan **37 MPa y 6,7 mm**, contra un límite de 20 MPa. Con el alto actual da 19 MPa. La franja no puede engrosarse: detrás pasa la ficha.
- Dos narices obligan a vencer unos 20 N o a abrir dos brazos separados 164 mm mientras se levanta el celular.
- El brazo derecho taparía la tapa que asoma sobre él (S Pen o bandeja SIM).

**Con una alcanza:** con la esquina izquierda trabada, para levantar el lado derecho el celular tendría que girar, y su canto choca con la pared derecha tras unos 0,8 mm.

### Cargas

- Celular 234 g. Toque de 10 N en el borde superior: 1 N·m sobre la cola. Vibración continua.
- Franja derecha: ≤ 20 MPa con 8 N en el tramo de arriba.
- **Tirón del cable: 10 N desde la PC sin que se mueva la ficha.**
- **Capas:** paralelas a la pantalla. Brazos, nariz y travesaño flexan a lo largo de ellas. No cargar en z piezas finas.

### Cable

En las fotos 8 y 9 el cable queda apoyado encima del anclaje y de los ganchos: la V era demasiado abierta y poco profunda, y el cable rígido se sale solo. Requisitos nuevos:

1. **Canal de retención a la derecha**, en S vista desde atrás, abierto hacia atrás. Aprovecha la cara trasera del tramo bajo del brazo derecho, ahora más ancho, y sigue por el travesaño. Se entra por el lado de afuera.
2. Retiene por dos efectos: las curvas (≥ 110° sumados) y un ancho que se cierra apenas hacia el fondo. El cable queda **hundido por completo** y no se sale al soltarlo.
3. Las paredes no flexan: cede la funda del cable. Se mete con el pulgar, sin herramientas.
4. **Pasaje para precinto** bajo el canal, como respaldo opcional. El canal debe funcionar sin él.
5. **Guía de salida a la izquierda:** un tramo corto con la misma sección, hacia la PC. Reemplaza la uña y el poste.
6. Entre ficha y canal queda un bucle flojo. El cable no estorba al celular, al perno ni a la entrada de la cuna desde atrás.

## Interfaces and measurements

| Objeto | Dimensión | Valor | De dónde sale |
|---|---|---|---|
| Soporte, canaleta | boca / piso / profundidad | 30,0 / 42,0 / 6,0 mm, a 45° | malla y `soporte-gttrack` |
| Soporte, tope; agujero del perno | s = 0 a 3,0; gota Ø6,0 en x = 0, s = 8,0 | — | ídem |
| Soporte fuera de la canaleta | rieles hasta \|x\| = 31,2; más afuera, nada sobre h = 1 | — | su spec (33) y modelo |
| Arco original, fuera de los rieles | desde \|x\| = 34, h ≤ 0 | — | medido en la malla |
| S23 Ultra | largo × ancho × espesor | 163,4 × 78,1 × 8,9 mm, sin cámaras | Samsung |
| Cantos largos | radio delantero / trasero | 2,8 / 2,2 mm (±0,5), con unos 4 mm planos entre ambos | **medido en foto 6**, escala 8,9 mm |
| Cantos cortos | radio | 0,8 mm (±0,4) | **medido en foto 6** |
| Esquina en el plano de la pantalla | radio exterior | 2 mm (±1) | **estimado de foto 1**; la tapa un dedo |
| Puerto USB-C | altura sobre el celular | 39 mm nominal; en la foto, 40 a 41 (±2) | **medido en foto 6** |
| Puerto USB-C | en el espesor | centrado (±0,5) | **medido en foto 6** |
| Ficha real | ancho del cuerpo | ≈ 12 mm (±1); entra hasta el fondo en la ventana v2 | **medido en foto 8** |
| Cable real, blanco y redondo | diámetro | ≈ 4,1 mm (±0,4) | **medido en foto 9**, escala: uña de 8 mm |
| Aro de cámara de la esquina | distancia a la punta izquierda | ≈ 3,3 mm (±0,8) | **medido en foto 9**, suponiendo un aro de 15 a 16 mm |
| Aro de cámara de la esquina | altura sobre el celular | ≈ 58 a 74 mm (±3); sobresale 1 a 2 mm | **estimado de foto 9** |
| Volumen y encendido | primer botón | ≈ 33 mm desde la punta izquierda | **medido en fotos 1 y 2** |
| Espalda del celular | stickers | 0,1 a 0,2 mm; alguno llega cerca del borde derecho | **visto en fotos 7 a 9** |

- **Puerto descentrado en la ventana:** parece estar 1 a 2 mm por encima del centro. No se corrige: la medida no es más precisa que ese corrimiento, la ficha real entra y la ventana admite ±3,7 mm con una ficha de 13 mm.
- **Ningún encaje depende de un radio exacto.** Se comprueba con las variantes de Checks.

## Critical dimensions

Se conserva la numeración que cita `model.py`. Las 22 a 27 se redefinen; las 29 a 38 son nuevas.

| # | Dimensión | Valor | Tolerancia | Fuente | Encaje |
|---|---|---|---|---|---|
| 1 | Cola: ancho abajo / en el hombro | 41,13 / 29,43 mm, 45° | ±0,1 | sin cambio | `sliding` |
| 2 | Cola: alto | 5,85 mm | ±0,1 | sin cambio | `sliding` |
| 3 | Cola: tramo | s = 3,2 a 48,0 | +0 / −0,3 atrás | sin cambio | libre |
| 4 | Agujero del perno | Ø6,0; x = 0, s = 8,0 | ±0,1 | sin cambio | ver 5 |
| 5 a 7 | Perno: Ø5,3; interferencia 0,1 a 0,2; entra 3,5 mm | **idéntico al impreso** | — | sin cambio | v2 |
| 8 | Cabeza del perno | 0,4 mm bajo el piso; no toca el celular | — | sin cambio | libre |
| 9 | Inclinación | 15° | ±0,5° | usuario | — |
| 10 | Juego adelante/atrás, celular asentado | **0** abajo; ≤ 0,1 nominal arriba y ≤ 0,3 en el peor caso | — | pedido | contacto |
| 11 | Hueco, largo: paredes laterales | 0,3 mm por lado; no son la referencia | ±0,1 | Samsung | `loose` |
| 12 | Labios sobre la pantalla | ≤ 3,0 mm; el de abajo, 3,0 sobre el piso | — | criterio | libre |
| 13 | Apoyos traseros sobre la espalda | ≤ 2,5 mm; izquierdo por encima de 54 mm: **≤ 1,5 mm** | — | aro de cámara a 3,3 ± 0,8 | libre |
| 14 | Brazo derecho, alto | 57 a 59 mm sobre el piso | — | flexión de la franja | libre |
| 15 | **Brazo izquierdo, alto** | hasta ≤ **5 mm** sobre el borde superior del celular | — | pedido; monitor arriba | libre |
| 16 | Frente | nada delante de s = 0; hasta 1 mm solo en el refuerzo (29) | — | v2 | libre |
| 17 | Material entre el piso y el hombro | ≥ 4 mm | — | v2 | libre |
| 18 | Ancho total | ≤ 193,6 mm; se espera 184,7 | — | v2 | libre |
| 19 | Ventana USB-C, alto | 28,8 a 49,2 mm **sobre el celular** (29,5 a 49,9 sobre el piso) | ±0,3 | v2 | libre |
| 20 | Ventana USB-C, en z | abierta hacia atrás desde z = 2,4 | ±0,1 | v2 | libre |
| 21 | Franja delantera | ≥ 13 mm netos × 2,4 mm | +0,1 / −0 | v2 | libre |
| 22 | **Cable admitido** | Ø3,6 a 4,6 mm (4,1 ± 0,5) | — | foto 9 | apriete |
| 23 | **Canal: ancho** | ≈ 3,2 mm en el fondo, ≈ 5,0 en la boca; cada pared se inclina ≤ 6° | ±0,1 | cubre 22 con ±0,2 | cuña |
| 24 | **Canal: profundidad** | ≥ 9 mm; con Ø4,6 el cable queda ≥ 1 mm bajo el borde | — | v2 se salía | libre |
| 25 | **Canal de retención** | x = −93 a −55; curvas ≥ 110° en total; radio del eje ≥ 10 mm; entrada con y ≤ 30 mm sobre el piso | — | 10 N | — |
| 26 | Bucle entre ficha y canal | radio ≥ 20 mm; bocas redondeadas ≥ 1,5 mm | — | cable | libre |
| 27 | **Paredes del canal** | ≥ 3,0 mm, macizas, con la cara exterior vertical | — | limpieza y 10 N | — |
| 28 | Alojamiento de la cabeza, lado +s | 0,40 mm | ±0,05 | sin cambio | `loose` |
| 29 | **Travesaño reforzado** | entre \|x\| ≥ 34 y los brazos baja hasta h = 2,5; nunca menos | ±0,2 | libra soporte (h ≤ 1) y arco (h ≤ 0) | libre |
| 30 | **Asiento:** altura del celular sobre el piso | 0,7 mm nominal; 0,3 a 1,2 con las variantes | — | cálculo | contacto |
| 31 | Asiento: rampa trasera | 40° desde la vertical de impresión; cruza el piso 2,25 mm por delante del plano de la espalda | ±0,1 | da la 30 | contacto |
| 32 | **Zonas de contacto** en los apoyos | 0,30 mm de aprieto lateral (antes 0,15; revisión v3, hallazgo 2: la queja del usuario es el juego) por lado; ≥ 6 mm de alto; una por brazo, lo más arriba posible | ±0,05 | cálculo | aprieto leve |
| 33 | Resto de los apoyos traseros | 0,3 mm de holgura real | ±0,1 | tope | libre |
| 34 | **Brazo izquierdo, espesor en x** | ≥ 9 mm hasta 30 mm de alto; ≥ 6,5 arriba, en transición gradual | — | rigidez | — |
| 35 | **Nariz: cuánto pasa la punta del celular** | 1,0 mm | ±0,1 en el modelo; 0,7 a 1,3 real | 5 a 15 N | encastre |
| 36 | Nariz: caras | la de abajo a 50–60° de la horizontal, apoyada en la esquina; entrada a ≤ 25° de la vertical; punta con radio ≥ 1 | — | absorbe ±0,4 mm de altura | contacto |
| 37 | Nariz: dónde toca | solo el marco metálico, z ≥ 3,5 (antes 5; revisión v3-2, hallazgo 1); ocupa ≤ 10 mm desde la punta | — | pantalla y botones | libre |
| 38 | Brazo derecho, tramo bajo | ≥ 9 mm de espesor en x, sin pasar el ancho de la franja | — | rigidez y canal | — |

### Cambio v4 (manda sobre las dimensiones 32, 33, 35 y 37 y sobre el radio corto)

La v3 impresa agarra mejor, pero el celular no entra del todo en las puntas: los cantos cortos son **casi rectos** (radio 0,2 ± 0,2 mm en vez de 0,8).

| # | Dimensión | Valor |
|---|---|---|
| 39 | Radio del canto corto para el diseño | 0,2 mm; debe funcionar de 0 a 0,4 |
| 40 | Apoyos traseros de los dos brazos | siguen la esquina recta: el celular llega a apoyar contra los labios delanteros y baja hasta el asiento sin trabarse antes. El hueco en cuña detrás del celular, en la punta del apoyo, puede llegar a 2,4 mm (antes 0,5: imposible con rampa de 40° y esquina recta sin poner soportes dentro de la ranura; queda atrás y no afecta el apoyo) |
| 41 | Aprieto en las zonas de contacto (reemplaza 32) | 0,30 mm lateral por lado con radio 0,2 (antes 0,15; revisión v4-1, hallazgo 3); con radio 0 y paredes 0,2 mm más cerradas todavía entra a mano (≤ 20 N) |
| 42 | Nariz | el celular llega a pasar por debajo con cualquier radio de 0 a 0,4; se mantiene el encastre |
| 43 | Hueco lateral (reemplaza 11) | 0,3 a 0,4 mm por lado |
| 44 | Ranura en los tramos rígidos de los brazos | con radio 0 y **todas** las caras 0,2 mm hacia adentro, el celular todavía entra sin tocar (revisión v4-1, hallazgo 1) |
| 45 | Condición de impresión | brim exterior de 8 mm o más, cama limpia a 65/60 °C, primera capa a 30 mm/s, sin ventilador en las 3 primeras capas y subida gradual hasta la 8, relleno ≤ 25 %, pieza centrada y sin corrientes de aire; antes de despegarla, mirar que ninguna punta se haya levantado más de 0,3 mm. Manda sobre cualquier otra indicación de ventilador o brim de este documento. Sin esto se levantan las esquinas de abajo y se achica la ranura (revisión v4-1, hallazgo 2) |

Se prefieren apoyos sin soportes. Si un apoyo plano de verdad da mejor calce, se admite con soporte, indicando dónde. No cambian: asiento de abajo, canal del cable, ventana, interfaz, perno ni aspecto general.

## Material and environment

**PLA**, lo único que tiene el usuario. Sirve en interior, lejos del motor y sin sol directo. Es frágil en flexión repetida, por eso el encastre se mantiene por debajo de 0,3 % de deformación. No usa fieltro, TPU ni partes móviles.

## Printer constraints

- **Cama:** unos 185 × 90 mm de planta y 47,9 mm de alto. Entra en los 214 × 214 útiles.
- **Orientación:** la misma, pantalla contra la cama. Los brazos y la nariz quedan como paredes verticales y flexan a lo largo de las capas.
- **Soportes: ninguno.** El usuario los acepta, pero marcan la cara que tocan, y aquí esas caras son de contacto o internas.
- **Objetivo para caras nuevas o visibles: ≤ 40° desde la vertical**, sin islas, filos ni puntas de menos de 1,2 mm. `check.py` solo avisa desde 45°, así que lo mide el revisor.

### Repaso de los detalles en ángulo

| Detalle | v2 | v3 |
|---|---|---|
| Anclaje y ganchos | placas inclinadas, base a 45° y dientes de 0,3 mm: capas levantadas en la foto 7 | se eliminan; canal macizo (22 a 27), que nace de caras ya sólidas |
| Base del canal donde sobresale del travesaño | rampa a 45° con escalón | rampa ≤ 40° continua desde el apoyo trasero, sin escalón, a ≥ 1,5 mm de la espalda |
| Apoyos traseros y rampa del asiento | 45° | ≤ 40° |
| Nariz | — | arranca desde la pared con rampa ≤ 40° |
| Pasaje para precinto | — | techo a dos aguas, ≤ 40° |
| Refuerzo del travesaño | — | transición en planta o ≤ 40° |
| **Flancos de la cola** | en la impresión se inclinan solo **≈ 10°**: la cola crece casi vertical | sin cambio; salen limpios con pared exterior lenta |
| Rampa delantera de la cola | 45°, oculta en la canaleta | sin cambio, es la interfaz. Bajar velocidad; si queda un reborde, lijarlo |
| Remate trasero de la cola | cresta fina en las últimas capas | sin cambio; repasar con lija |
| Techo del alojamiento del perno | puente de 20 mm², oculto | sin cambio; un soporte no se podría sacar bien |

Si alguna cara no puede bajar de 40°, la única con sentido para un soporte es la rampa delantera de la cola: tocaría una cara oculta. No se recomienda, porque puede dejar restos en el encaje.

### Recomendaciones para el slicer

Las define el print-engineer; estos son los puntos de partida.

- **Voladizos:** activar la reducción de velocidad: ≈ 50 mm/s al 25 %, 30 al 50 % y 15 a 20 al 75 % o más. Ventilador al 100 % en voladizos.
- **Pared exterior:** 50 a 80 mm/s y constante, aceleración moderada. Las líneas desparejas del costado (foto 7) suelen venir de cambios de velocidad entre capas.
- **Orden de paredes:** interior, exterior, interior, o interior primero. ≥ 5 paredes en brazos y travesaño.
- **Capa:** 0,16 a 0,20 mm. Tiempo mínimo por capa ≥ 8 s.
- **Refrigeración:** apagada en las 3 primeras capas, sube hasta la 8 y de ahí 70 a 100 % (dimensión 45).
- **Costura:** en las aristas exteriores traseras. Nunca en labios, asiento, zonas de contacto, nariz ni flancos de la cola.
- **Hilos:** filamento seco, temperatura en la parte baja del rango y evitar cruzar paredes.

## Open questions

Ninguna frena el modelo. Las respuestas anteriores siguen vigentes: solo la cuna, sin funda, 15° fijos, solo PLA, sin invertir el celular y ficha recta.

1. ¿Los radios de los cantos y de la esquina son los de las fotos? Cambian la altura del asiento y la nariz. Por defecto: 2,8 / 2,2 / 0,8 / 2 mm; el diseño admite las variantes de Checks. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y no preguntar.
2. ¿El cable mide 4,1 mm? Define el canal. Por defecto: Ø3,6 a 4,6, medido en foto. Fuera de ese rango se usa el pasaje para precinto. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y no preguntar.
3. ¿El aro de la cámara está a 3,3 mm de la punta? Limita el apoyo izquierdo. Por defecto: apoyo ≤ 1,5 mm desde 54 mm de alto, con al menos 1 mm libre en el peor caso medido. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y no preguntar.
4. ¿Los stickers llegan hasta el borde? Un borde de sticker bajo el apoyo derecho puede rozar y despegarse. Por defecto: se acepta, porque el contacto queda en el primer medio milímetro del canto. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y no preguntar.
5. ¿La tapa que asoma sobre el brazo derecho es la del S Pen o la bandeja SIM? No cambia el modelo. Por defecto: no se tapa más que en v2. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y no preguntar.
6. `tolerances.yaml` no está calibrado. `/calibrate` haría más confiables los aprietos. Por defecto: valores genéricos y diseño inclinado hacia el aprieto, que se corrige lijando. Sin piezas de prueba, por pedido del usuario. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y no preguntar.

## Checks

```yaml
bodies: 1
tolerance: 0.1
min_wall_mm: 1.2
supports: false
max_overhang_mm2: 30   # solo el techo del alojamiento y el agujero del perno
parts:
  cuna: {bodies: 1, bbox: {z: 47.9}}
  perno: {bodies: 1, bbox: {x: 16.87, y: 7.6, z: 6.6}}
```

El revisor comprueba además:

1. **Interfaz:** cola, agujero y alojamiento iguales a `archive/2026-12-29/model-v2.py`; perno idéntico al de v2.
2. **Celular simulado** de 163,4 × 78,1 × 8,9 con los radios nominales, asentado contra los labios y la rampa. Repetir con radio trasero 1,8 y 2,6, radio corto 0,4 y 1,2, y esquina 1 y 3. Informar altura, juego y aprieto. Debe haber siempre contacto abajo y nariz enganchada.
3. **Entrada desde arriba:** el recorrido solo interfiere en las zonas de contacto y la nariz, con los valores de 32 y 35. Los aros de cámara, con 2 mm de saliente, no tocan nada.
4. **Rigidez** recalculada con las secciones reales, incluido el travesaño: ≤ 0,5 mm con 10 N a 50 mm.
5. **Ficha** de 13 × 8 mm corrida ±3,5 mm: pasa por la ventana.
6. **Cable** Ø3,6, 4,1 y 4,6 en el canal: aprieta en las dos paredes y queda bajo el borde.
7. **Montaje:** cuna deslizada desde atrás en el `soporte` real, con 0 mm³ de intersección en todo el recorrido.
8. **Caras visibles** a más de 40°: listarlas con posición y área.

## Out of scope

- Cambiar el soporte del GT Track, la cola, el tope o el perno. No hace falta reimprimir el perno.
- Nariz en el brazo derecho, por las razones de "Por qué la nariz va de un solo lado".
- Resorte, partes móviles o regulables, fieltro, TPU y cordón de seguridad.
- Piezas de prueba y cortes parciales de impresión.
- Fichas a 90° hacia arriba o abajo, cables planos o de más de 4,6 mm sin precinto, y el precinto en sí.
- Usar el S Pen o la bandeja SIM con el celular puesto.
- Otros celulares, uso con funda o vertical, y configurar SimHub.
