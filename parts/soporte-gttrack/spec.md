<!-- print3d: stage=spec status=approved updated=2026-12-29 -->

# Soporte fijo para la cuna del celular, en el parante izquierdo del GT Track

## Summary

Soporte rígido de PLA que sostiene la cuna aprobada de `../soporte-celular-rs50` (S23 Ultra como tablero de SimHub) a la izquierda del volante. La **C**, el **brazo** y la **canaleta** de cola de milano son **un solo cuerpo impreso**, sin ninguna unión que gire, deslice o se regule. Se aprieta al caño de 35 × 35 con dos tornillos M8 y sus arandelas, y nada más.

Lo que antes se regulaba en el cockpit ahora son parámetros del modelo. Se imprime primero `prueba`, se leen dos números, se regenera el modelo y recién ahí se imprime la pieza grande.

| Cuerpo | Qué es | Cantidad |
|---|---|---|
| `prueba` | **Primera impresión:** solo la C, con la geometría actual | 1 |
| `soporte` | Pieza definitiva: C + brazo + canaleta | 1 |

Se eliminan `acople`, `eslabon`, `brazo`, `cabezal`, `separador` y toda la tornillería M6. Esta spec reemplaza a la de `archive/2026-12-29/`.

### Ejes y nombres

- **x**: lateral, positivo hacia la izquierda del conductor. 0 en el centro del caño.
- **t**: a lo largo del caño, hacia arriba. **b**: perpendicular a la cara de agujeros, positivo hacia el conductor.
- **Punto de referencia (R)**: punto medio entre los dos M8, sobre la cara de agujeros, en x = 0. Altura, alcance y fondo se miden desde R, con ejes **horizontales y verticales reales**, no con los del caño.
- **Cara exterior**: la izquierda, donde apoya la placa del volante. **Cara interior**: la derecha, del lado de las piernas.
- **s, h**: los de la cuna. s va del conductor hacia el fondo; h es la altura sobre el piso de la canaleta. El centro del celular está en h ≈ 50,2, s ≈ 19.

### Parámetros de posición

| Parámetro | Qué es | Por defecto | Rango válido |
|---|---|---|---|
| `inclinacion` | ángulo del caño respecto de la vertical, con la parte de arriba hacia el conductor | 37,3° (medido) | 0 a 45° |
| `altura` | centro del celular sobre R, en vertical | 150 mm (medido, aproximado) | 120 a 200 mm |
| `alcance` | centro del celular a la izquierda de R | 165 mm | 130 a 200 mm |
| `giro` | pantalla girada hacia el conductor: su normal apunta hacia la derecha de él | 20° | 0 a 22° |
| `fondo` | centro del celular hacia el conductor (+) o hacia atrás (−) respecto de R | 0 mm | fijo; cambiarlo exige revisar otra vez |
| `caida_lateral` | corrección si el caño, visto de frente, no está vertical | 0° | −3 a 3° |

- Para cualquier valor del rango, **el piso de la canaleta queda horizontal** con el soporte montado. Así la pantalla conserva los 15° hacia atrás de la cuna.
- La geometría se recalcula sola: ningún otro número se retoca a mano.
- **Única excepción: la cama.** Con `alcance` mayor de unos 190 mm, combinado con mucha inclinación, mucha altura o poco giro, la pieza puede no entrar. En ese caso el modelo se detiene con un mensaje claro; no recorta ni achica nada.

## Function and loads

### Por qué una sola pieza

El usuario rechazó las uniones regulables porque se sueltan con el tiempo. Una pieza única es viable y conviene:

- **Resistencia:** con el eje del caño vertical en la impresión, el brazo es una pared parada. El peso y el empuje lateral trabajan a lo largo de las capas.
- **Soportes:** el brazo arranca apoyado en la cama y su borde inferior sube a 45° hasta la canaleta. No hacen falta.
- **Cama:** con los valores por defecto entra girada en diagonal: unos 186 × 185 mm de planta y 130 mm de alto.
- **Aflojamiento:** desaparecen tres uniones y nueve piezas de ferretería.

La contra es que un valor equivocado obliga a reimprimir la pieza grande. Por eso `prueba` va primero.

**Alternativa, solo si el modelo demuestra que una pieza no es viable:** dos cuerpos unidos para siempre por un encastre con forma, que no gira y que carga por sí mismo. El tornillo o el pegamento solo lo mantienen cerrado. Nunca una unión giratoria, dentada o por fricción. El modelador no la elige sin documentar qué falló.

### Cargas

- **Peso:** celular 234 g, cuna 66 g y brazo unos 250 g. Son menos de 0,8 N·m sobre la C.
- **Toque en la pantalla:** 10 N hacia atrás en el borde superior, a unos 200 mm sobre R y 165 mm al costado.
- **Golpe accidental:** 30 N en el mismo punto. No debe romper: **≤ 20 MPa a lo largo de las capas y ≤ 5 MPa entre capas**.
- **Vibración:** continua, de una base direct drive de 8 N·m. Con 10 N en el borde superior, la flecha calculada debe ser **≤ 1,0 mm** (E = 3000 MPa). Eso pone la frecuencia propia por encima de unos 25 Hz.
- **Apriete de los M8:** 2 a 3 N·m, unos 1250 a 1900 N por tornillo. La presión sostenida sobre el PLA debe ser **≤ 8 MPa**, bajo la arandela y contra el caño.

### Dirección de las capas

Las capas son perpendiculares al eje del caño. Lo que tira en la dirección t es lo que puede separarlas:

- **Raíz del brazo:** toma toda la altura de la C y se une al **frente de 12 mm**, no solo al costado de 5,5 mm. Las cargas principales corren a lo largo de las capas.
- **Columna bajo la canaleta:** el toque la flexiona entre capas. Con 18 mm de espesor, un golpe de 30 N da cerca de 1 MPa.
- **Rieles de la canaleta: el punto más cargado entre capas.** La cuna tiende a levantarlos. Con ≥ 8,5 mm de raíz, el golpe da cerca de 5 MPa y el toque normal 1,6 MPa. No se pueden afinar.
- **Costados de la C:** flexan a lo largo de las capas.

### Que no se afloje

Los dos M8 son lo único que puede aflojarse. Hay dos causas distintas:

1. **El PLA cede y el tornillo pierde tensión.** Medidas: arandela Ø24, presión ≤ 8 MPa, zona de los tornillos maciza y ningún plástico adicional en el apriete. Por eso se elimina el `separador` impreso.
2. **La vibración hace girar el tornillo.** Medida: fijador de roscas de fuerza **media** (removible, tipo azul), solo en los últimos milímetros de la punta. No debe tocar el PLA, porque puede atacarlo. Sin fijador, cinta de teflón en la rosca: frena menos.

**La C debe seguir firme aunque pierda el 80 % del apriete.** Con 250 N por tornillo, un toque de 10 N no debe despegarla ni hacerla deslizar. Los costados impiden que gire aun con los tornillos flojos.

Secuencia de montaje:

1. Montar en seco y apretar a 2–3 N·m: fuerza de dos dedos en una llave Allen corta.
2. Reapretar a las 24 horas y a la semana.
3. Después de la semana, sacar **un tornillo por vez**, poner fijador en la punta y volver a apretar.
4. Marcar con pintura una línea que cruce cabeza, arandela y plástico. Si la línea se corta, el tornillo giró. Mirarla una vez por mes.

### Requisitos

1. La C entra **de frente**, desde el conductor, con la espalda abierta.
2. Usa los agujeros libres **2.º y 4.º desde abajo**, separados 30 mm. El 1.º no se usa: queda contra el escalón del caño de 40.
3. Los tornillos que fijan la altura del volante y los de su placa **no se tocan ni se aflojan**.
4. La C apoya plana contra el caño, con un canal corrido que libra las roscas, también la del agujero 3.
5. Los dos M8 se aprietan con llave Allen desde el frente. El brazo no tapa las cabezas ni las arandelas.
6. La cuna entra deslizándose desde atrás. Detrás de la canaleta no hay nada a su altura, y el brazo pasa por debajo de la cuna y de su cable.
7. El perno de la cuna entra desde arriba, como en el arco original.

### Tornillería

| Pieza | Cantidad | Origen |
|---|---|---|
| tornillo M8 Allen, 30 a 40 mm sin contar la cabeza | 2 | sobrantes del cockpit, si miden eso; si no, comprar M8 × 40 |
| arandela ancha M8, Ø24 (DIN 9021) | 2 | sobrantes si miden Ø24; si no, comprar |
| fijador de roscas de fuerza media | unas gotas | comprar |

El apriete es 12 mm de plástico + 2 mm de arandela. La punta debe entrar 14 a 28 mm en el caño: menos puede no tomar la rosca, y más puede tocar la pared del fondo.

| Largo sin cabeza | Qué hacer |
|---|---|
| 20 a 25 mm | no sirve: comprar M8 × 40 |
| 30 / 35 / 40 mm | directo: entra 16 / 21 / 26 mm |
| 45 mm o más | **comprar M8 × 40**. Para no comprar: suplemento **de acero** entre la cabeza y la arandela Ø24, por ejemplo tuercas M10 (~8 mm cada una; el M8 pasa libre). Nunca de plástico |

Con M8 × 60 harían falta tres tuercas M10 por tornillo, y el conjunto sobresaldría unos 24 mm más hacia la pierna.

## Interfaces and measurements

| Objeto | Dimensión | Valor | De dónde sale |
|---|---|---|---|
| Caño interior | sección | 35 × 35 mm | usuario; instrumento sin aclarar |
| Caño exterior | sección | 40 × 40 mm; escalón de ~2,5 mm por cara | usuario; escalón calculado |
| Agujeros | separación entre centros | 15 mm | usuario |
| Roscas | cuánto sobresale el borde | ~1 mm | usuario |
| Roscas | borde hexagonal exterior | ~16 mm entre vértices, a lo ancho del caño | **estimado de foto** |
| Roscas | medida | M8 | manual, visto solo en un buscador |
| Roscas | largo útil | desconocido | lo verifica `prueba` |
| Agujeros libres | posición sobre el borde del caño de 40 | ~8, 23, 38 y 53 mm | **estimado de foto** |
| Agujeros | posición a lo ancho | centrados | **estimado de foto** |
| Placa del volante | dónde empieza, sobre la cara exterior | ~70 mm sobre el borde del caño de 40 | **estimado de foto** |
| Placa del volante | cuánto avanza hacia el conductor | ~65 mm | **estimado de foto** |
| Tornillos de la placa | cuánto sobresalen de la cara exterior | ~15 mm | **estimado**: placa 4 + arandela 2 + cabeza 8 |
| Tornillos M8 sobrantes | largo | desconocido, quizá 60 mm | sin confirmar |
| Caño | inclinación | 37,3° desde la vertical | usuario, app de nivel: marca 0° en vertical y 90° en horizontal |
| Monitor | borde inferior de la imagen sobre R | ~205 mm, implícito en el boceto | boceto; **se lee con `prueba`** |
| Caño a centro del volante | distancia | ~155 mm, implícita en el boceto | sin medir; `alcance` por defecto |
| Cuna, cola macho | ancho abajo / hombro, alto | 41,13 / 29,43 / 5,85 mm; s = 3,2 a 48,0 | `soporte-celular-rs50/model.py` |
| Cuna, ancho total | x | ≤ 193,6 mm; cable y ganchos en h ≥ 6 | spec de la cuna |
| Arco RS50, canaleta | boca / piso / profundidad | 30,0 / 42,0 / 6,0 mm, a 45° | malla `rs50_base_clean.3mf` |
| Arco RS50, tope y rieles | tope; cara superior de los rieles | s = 0 a 3,0; \|x\| = 15 a 29 en h = 6,0 | misma malla |
| Arco RS50, agujero del perno | gota Ø6,0, punta hacia +s | x = 0, s = 8,0 | misma malla |
| Perno de la cuna | cuánto entra bajo el piso | 3,5 mm (+0,4) | spec de la cuna |

Los valores estimados de foto **no definen ningún encaje justo**: tienen holgura, y `prueba` los verifica antes de imprimir `soporte`.

**Ficha USB-C:** con los valores por defecto, una ficha recta llega hasta x ≈ 50 y pasa por fuera de la placa. Con `alcance` menor de unos 155 mm puede chocar con la placa o sus tornillos: ahí hace falta una ficha a 90° con el cable hacia atrás.

## Critical dimensions

Las dimensiones 1 a 9 y 19 a 23 conservan su número, porque `model.py` las cita. Las 10 a 18, 24 y 26 anteriores quedan anuladas con las uniones; las nuevas empiezan en 27.

| # | Dimensión | Valor | Tolerancia | Fuente | Encaje |
|---|---|---|---|---|---|
| 1 | C: ancho interior | 35,8 mm (35 + 2 × 0,4) | ±0,1 | usuario + `tolerances.yaml` | `loose` |
| 2 | C: espesor entre la cara del caño y el apoyo de la arandela | 12,0 mm | ±0,2 | largo de los M8 | — |
| 3 | C: agujeros para M8 | Ø11, en gota; centrados, separados 30,0 mm | ±0,1 | tolera ±1,5 mm de error de posición | libre |
| 4 | C: asiento plano para la arandela | ≥ Ø25 | — | arandela Ø24 | libre |
| 5 | C: canal para las roscas | 20 mm de ancho × 2,0 mm de profundidad, en todo el largo | ±0,2 | borde ~16 mm y ~1 mm de alto | libre |
| 6 | C: extremo inferior | 13 a 15 mm bajo el tornillo inferior | — | foto | libre |
| 7 | C: extremo superior | ≤ 13 mm sobre el tornillo superior; costados ≤ 8 mm | — | la placa empieza ~17 mm arriba de ese tornillo | libre |
| 8 | C de `soporte`: cuánto abrazan los costados | 25 a 32 mm de los 35 (`prueba`: 15 mm) | — | evita que gire; espalda libre | libre |
| 9 | C: costado interior | 5 a 6 mm de espesor, sin nada que sobresalga | — | pierna izquierda | libre |
| 19 | Canaleta: boca / piso / profundidad | 30,0 / 42,0 / 6,0 mm, lados a 45° | ±0,1 | malla del arco | `sliding`; la holgura ya está en la cola |
| 20 | Canaleta: tope / largo | s = 0 a 3,0, hasta h = 6,0 / abierta en s = 48,0 | ±0,1 | malla del arco | — |
| 21 | Agujero del perno | gota Ø6,0, punta hacia +s; x = 0, s = 8,0 | ±0,1 | malla del arco | perno de Ø5,3 |
| 22 | Profundidad libre del agujero del perno | ≥ 4,5 mm bajo el piso | — | el perno entra 3,5 + 0,4 | libre |
| 23 | Rieles | planos en h = 6,0 al menos hasta \|x\| = 29; nada más alto | ±0,1 | apoyo de la cuna y cable | — |
| 25 | Material bajo el piso de la canaleta | ≥ 6 mm, y ≥ 3 mm bajo el agujero del perno | — | arco original, sin tuerca debajo | — |
| 27 | Brazo: separación de la placa del volante | todo lo que suba más de 8 mm sobre el tornillo superior queda a ≥ 20 mm de la cara exterior (x ≥ 37,5) | — | cabezas ~15 mm | libre |
| 28 | Brazo: espesor de la pared | ≥ 18 mm | — | flecha y torsión | — |
| 29 | Raíz del brazo | toda la altura del costado de la C (~53 mm), unida al frente de 12 mm | — | cargas | — |
| 30 | Raíz de cada riel, en h = 0 | ≥ 8,5 mm | — | ≤ 5 MPa entre capas con 30 N | — |
| 31 | Piso de la canaleta, montado | horizontal en las dos direcciones, para la `inclinacion` y la `caida_lateral` elegidas | ±0,2° | pedido | — |
| 32 | Centro del celular respecto de R | `altura`, `alcance` y `fondo` elegidos | ±0,5 mm | parámetros | — |
| 33 | Brazo fuera de la canaleta | h ≤ 1 en toda la zona que cubren la cuna y su cable | — | cuna en h ≥ 6 | libre |

El ancho del caño, la separación de agujeros, el espesor de la C y el canal son parámetros **únicos**, compartidos por `prueba` y `soporte`. Si la prueba pide un cambio, se corrige una vez.

## Material and environment

**PLA**, por decisión del usuario. Sirve en interior, lejos del motor y sin sol directo.

- **Cede con carga sostenida:** ver "Que no se afloje".
- **Es frágil.** Raíces y cambios de sección con transición gradual, sobre todo donde el brazo nace de la C y donde sube la columna.
- El apriete comprime el PLA a lo largo de las capas, la dirección buena.

## Printer constraints

- **Orientación de los dos cuerpos: el eje del caño vertical y la C apoyada en la cama.** No depende de `inclinacion`: la C siempre queda plana y lo que se inclina es la canaleta.
- **Por qué no acostado.** Con el brazo plano sobre la cama, la C quedaría inclinada respecto de las capas. Harían falta soportes dentro de ella y sus costados flexarían separando capas.
- **Cama:** 214 × 214 mm útiles. Sin girar, `soporte` mide unos 226 mm de largo y no entra. **Se exporta ya girado** en diagonal, con el ángulo que menos ocupa. El alto máximo del rango es de unos 187 mm.
- **Soportes: ninguno**, en ningún cuerpo.

**Cómo se logra sin soportes**

- La pared del brazo apoya en la cama desde la C hacia la izquierda, hasta donde haga falta para que el borde inferior suba a 45° o menos y llegue a la canaleta. Ese apoyo también evita que la pieza se despegue.
- En planta, el brazo va en diagonal hacia atrás: con el caño inclinado, el celular queda detrás de la C.
- La cara de abajo de la canaleta se ensancha a 45° desde la columna. Una base paralela al piso de la canaleta sería un voladizo.
- Si se aliviana la pared con ventanas, su techo va a 45° y no se tocan la raíz ni la columna.
- **Única superficie a más de 45°:** un flanco de la canaleta. Al combinar inclinación y giro llega a unos 48° (380 mm²; menos de 50° en todo el rango). Imprime sin soporte en PLA, pero puede quedar áspero: antes de montar, probar la cuna y limpiar ese flanco si roza.

**Forma y detalles**

- **Del boceto:** se mantiene el brazo que sale hacia afuera y sube. Será más alto y macizo que el dibujado, como una escuadra: es lo que evita soportes y vibración. El cabezal giratorio desaparece.
- Chaflanes de 45°, nunca redondeos, del lado de la cama. Chaflán de cama de 0,4 a 0,6 mm.
- Aristas hacia la pierna: chaflán o radio ≥ 2 mm.
- Paredes ≥ 2,4 mm en todo lo que carga; ≥ 1,2 mm en el resto.
- **Relleno:** el setup debe prever ≥ 5 perímetros y la zona de los tornillos maciza. También conviene reforzar los rieles.
- **Volumen:** buscar ≤ 350 cm³ de modelo. Es una guía, no un límite.

### Primera prueba: `prueba`

**Conserva la geometría actual, sin ningún cambio** (46,8 × 27,0 × 58,0 mm). No sirve para colgar nada.

Qué mirar, en orden:

1. Entra de frente, sin forzar, y apoya plana sin balancear.
2. No toca el caño de 40, la placa del volante ni sus tornillos.
3. Los dos M8 entran a mano **al menos 6 vueltas** en los agujeros 2 y 4. Si no llegan, son cortos.
4. Al apretar, la C queda firme. Si el tornillo se frena y la C sigue floja, tocó fondo: es largo (ver Tornillería).
5. Con una regla: las cabezas de la placa del volante sobresalen **menos de 18 mm** de la cara exterior.
6. Con la app de nivel: el caño visto de frente está vertical. Si se va más de 1°, anotar cuánto y hacia qué lado (`caida_lateral`).
7. Sentado y pisando el embrague, la pierna no roza los tornillos.

**Y dos números para anotar, con la C puesta:**

| Número | Cómo se lee | Qué parámetro da |
|---|---|---|
| **A. Inclinación del caño** | app de nivel, con el canto largo del celular apoyado a lo largo del caño, visto de costado. Se anotan los grados **respecto de la vertical** y si la parte de arriba va hacia el conductor | `inclinacion` = A |
| **B. Altura hasta el monitor** | distancia **vertical** desde el centro de la flecha grabada en la C hasta el borde inferior de la imagen | `altura` = B − 50 |

Con B − 50, el borde superior del celular queda unos 7 mm por debajo de la imagen. El valor por defecto equivale a B = 210 mm.

`soporte` no se imprime hasta cargar A y B. Si A queda fuera de 0–45°, B fuera de 170–250 mm, o el caño se inclina hacia el otro lado, hay que revisar la spec.

### Segunda prueba: `encastre`

Solo la canaleta con su tope y el agujero del perno, tomada de la misma geometría de `soporte` y **con la misma inclinación de impresión**, para comprobar la cola de milano y el perno antes de la pieza grande. Base mínima que apoye plana en la cama, sin soportes, y lo más chica y rápida posible (resultó de 65,8 cm³ macizos; se imprime con relleno de 10 a 15 %). La cuna debe entrar desde atrás con la mano, sin juego apreciable, y el perno trabarla.

Ajustes aceptados en la canaleta (dimensiones 19, 20 y 23): chaflán de 1 mm en la arista delantera superior del tope, y guía de entrada a 45° en la boca trasera, que empieza en s ≥ 45. Las medidas de la canaleta valen hasta donde empieza la guía.

## Open questions

Ninguna frena el modelo: rigen los valores por defecto, y `prueba` los verifica antes de imprimir la pieza grande.

1. ¿Cuánto se inclina el caño y a qué altura está el borde inferior de la imagen? Definen la forma del brazo; con un valor equivocado hay que reimprimir `soporte`. Por defecto: 37,3° y 150 mm de `altura`, medidos por el usuario, para modelar y revisar. Los definitivos salen de los números A y B. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y medir después con la C de prueba.
2. ¿Qué largo tienen los dos M8 sobrantes? No cambia el modelo, solo si se usan o se compran otros. Por defecto: comprar dos M8 × 40 si pasan de 40 mm. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y medir después con la C de prueba.
3. ¿Las arandelas sobrantes miden Ø24? Con arandelas chicas el PLA cede y el tornillo se afloja. Por defecto: comprar dos M8 de Ø24. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y medir después con la C de prueba.
4. ¿El celular queda bien 165 mm a la izquierda del caño? Define `alcance`. Por defecto: 165 mm, el valor del boceto. Para comprobarlo antes de imprimir, sostener el celular en ese lugar con las manos en el volante. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y medir después con la C de prueba.
5. ¿Agujeros, placa y cabezas de tornillos están donde se estimó en las fotos? Definen el alto de la C y la separación del brazo. Por defecto: los valores de la tabla de interfaces; se confirman en los pasos 2 y 5. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y medir después con la C de prueba.
6. Las holguras de `tolerances.yaml` son genéricas (`calibrated: false`). `/calibrate` haría más confiables la C y la canaleta. Por defecto: valores genéricos. `prueba` verifica la C, pero no la canaleta. [non-blocking]
   **Answer:** (default) el usuario pidió asumir y medir después con la C de prueba.

## Checks

`bodies: 1` vale para cada archivo exportado. El tope de voladizo de `soporte` admite solo el flanco de la canaleta a unos 48° y detalles menores. El tamaño de `soporte` no se fija, porque depende de los parámetros.

```yaml
bodies: 1
tolerance: 0.1
min_wall_mm: 1.2
supports: false
parts:
  prueba: {bodies: 1, bbox: {x: 46.8, y: 27.0, z: 58.0}, max_overhang_mm2: 10}
  encastre: {bodies: 1}
  soporte: {bodies: 1, max_overhang_mm2: 420}
```

El revisor verifica con secciones las dimensiones 1 a 9, 19 a 25 y 27 a 33. Además comprueba en CAD, con las piezas montadas:

- que la cuna y su perno entren desde atrás y desde arriba sin interferencia;
- que el piso de la canaleta quede horizontal y el centro del celular en su lugar;
- que `prueba` sea idéntica a la versión archivada (34,8 cm³), y que `soporte` tenga el mismo contacto con el caño;
- las tensiones y la flecha de "Cargas", con los valores por defecto;
- que el modelo se genere y pase los controles también en estos casos, con `giro` 20°:

| `inclinacion` | `altura` | `alcance` |
|---|---|---|
| 0° | 120 mm | 130 mm |
| 0° | 200 mm | 200 mm |
| 45° | 120 mm | 200 mm |
| 45° | 200 mm | 165 mm |
| 45° | 200 mm | 200 mm: debe detenerse con el aviso de que no entra en la cama |

## Out of scope

- Regular cualquier cosa en el cockpit: cambiar una posición exige reimprimir `soporte`.
- Cambiar la cuna, su perno o el arco RS50. La cuna sigue siendo desmontable, con su cola y su perno.
- Tocar los tornillos de altura del volante o los de su placa.
- Usar los agujeros 1 y 3, el parante derecho u otro cockpit.
- Bujes metálicos dentro de la C. Si aun con fijador pierde apriete, el paso siguiente es un buje de acero dentro del agujero de Ø11, que recibe el apriete en lugar del PLA.
- Guiar el cable USB por el brazo.
- Sostener el monitor, una tablet u otro objeto más pesado que el celular con su cuna.
