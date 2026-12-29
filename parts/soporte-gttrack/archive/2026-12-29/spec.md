<!-- print3d: stage=spec status=approved updated=2026-12-29 -->

# Soporte regulable para la cuna del celular, en el parante izquierdo del GT Track

## Summary

Soporte de PLA que sostiene la cuna aprobada de `../soporte-celular-rs50` (S23 Ultra como tablero de SimHub) a la izquierda del volante. Una **C** abraza el caño de 35 × 35 y se aprieta con los dos tornillos M8 sobrantes, en dos agujeros libres. De su costado exterior sale un brazo que sube hacia la izquierda y termina en la misma cola de milano del arco RS50.

La inclinación del caño, la altura y el alcance no se conocen. Por eso el brazo del boceto se divide en piezas con uniones que se traban, y todo eso se regula en el cockpit.

Cuerpos, cada uno en su archivo:

| Cuerpo | Qué es | Cantidad |
|---|---|---|
| `prueba` | **Primera impresión:** solo la C, sin unión ni brazo | 1 |
| `acople` | C definitiva, con la unión U1 en el costado exterior | 1 |
| `eslabon` | Barra entre U1 y U2: da altura | 1 |
| `brazo` | Tramo horizontal hacia la izquierda: da alcance | 1 |
| `cabezal` | Giro hacia el conductor (U3) y canaleta para la cuna | 1 |
| `separador` | Suplemento de 12 mm para tornillos M8 largos | 0, 2 o 4, según el largo |

### Ejes y nombres

- **x**: lateral, positivo hacia la izquierda del conductor. 0 en el centro del caño.
- **t**: a lo largo del caño, hacia arriba. 0 en el borde superior del caño de 40.
- **Cara de agujeros**: la que mira al conductor. **Cara exterior**: la izquierda, donde apoya la placa del volante. **Cara interior**: la derecha, del lado de las piernas.
- **s, h**: los de la cuna. s va del conductor hacia el fondo; h es la altura sobre el piso de la canaleta. En esa spec la derecha del conductor es −x, igual que acá.

## Function and loads

### Regulaciones

| Unión | Eje | Qué regula | Rango | Traba |
|---|---|---|---|---|
| U1, `acople`–`eslabon` | lateral (x) | inclinación del caño, altura y adelante/atrás | ≥ ±90° respecto del caño hacia arriba | **por forma**, paso ≤ 10° |
| U2, `eslabon`–`brazo` | lateral (x) | nivela el cabezal, cualquiera sea U1 | ≥ ±90° | **por forma**, paso ≤ 10° |
| Posición de U3 en el `brazo` | — | alcance lateral | ver dimensión 15 | tornillo en agujeros separados |
| U3, `brazo`–`cabezal` | vertical | giro de la pantalla hacia el conductor | 0 a 40°, nominal 20° | fricción, continuo |

- U1 y U2 llevan dentado radial u otra traba equivalente. La fricción sola no alcanza: el PLA pierde apriete con el tiempo.
- Con 10° de paso, la pantalla queda a ≤ 5° de la inclinación buscada.
- El soporte se regula una vez. La cuna se saca pocas veces y el celular en cada sesión.

### Cargas

- **Peso:** celular 234 g, cuna 66 g, más cabezal y brazo. Con 200 mm de alcance son unos 0,9 N·m sobre el acople. El eje de U1 y U2 es lateral, así que este momento **no tiende a girarlas**: las flexiona.
- **Toque en la pantalla:** 10 N hacia atrás en el borde superior, a unos 240 mm de U1. **U1 y U2 no deben girar con 3 N·m.** U3 no debe girar con 1,6 N·m, el doble de un toque en la punta de la pantalla.
- **Golpe accidental:** 30 N en el celular, unos 7,5 N·m. Se admite que haya que reajustar, no que se rompa: ≤ 20 MPa a lo largo de las capas y ≤ 5 MPa entre capas.
- **Vibración:** continua, de una base direct drive de 8 N·m. Con 10 N en el borde superior, la flecha calculada debe ser **≤ 2,5 mm** (E = 3000 MPa, sin contar las uniones). Eso pone la frecuencia propia cerca de 15 Hz, así que puede vibrar con algunos efectos. Prima la rigidez: eslabón corto, secciones gruesas.
- **Apriete de los M8:** 2 a 3 N·m, unos 1250 a 1900 N por tornillo. La presión sostenida sobre el PLA debe ser **≤ 8 MPa**, tanto bajo la arandela como contra el caño. Por eso la arandela es de Ø24: una de Ø16 sobre el agujero de 11 daría más de 15 MPa.

**Capas:** no cargar separando capas la raíz del `brazo`, la del `eslabon` ni los costados de la C. El alojamiento de cada tuerca debe tirar sobre material continuo en la capa.

### Requisitos

1. La C entra **de frente**, desde el conductor, con la espalda abierta. La sujetan los tornillos; los costados solo impiden que gire.
2. Usa los agujeros libres **2.º y 4.º desde abajo**, separados 30 mm. No se usa el 1.º: el borde de su rosca queda contra el caño de 40 y la C chocaría con ese escalón. La altura se regula con U1 y U2.
3. Los dos tornillos que fijan la altura del volante y los de su placa **no se tocan ni se aflojan**.
4. La C apoya plana contra el caño, con un canal corrido que libra las roscas, también la del agujero 3.
5. **Tuercas y cabezas cautivas:** las uniones se aprietan con una sola llave. Nada sobresale hacia el caño, y ninguna punta de tornillo llega a tocarlo.
6. **U3 se afloja y se aprieta desde abajo**, con la cuna puesta. Su tornillo no asoma sobre el piso de la canaleta ni invade el agujero del perno.
7. La cuna entra deslizándose desde atrás: sin obstáculos detrás del cabezal, a la altura de la canaleta.

### Tornillería

| Uso | Pieza | Cantidad | Origen |
|---|---|---|---|
| C al caño | tornillo M8 Allen | 2 | sobrantes del cockpit |
| C al caño | arandela ancha M8, Ø24 (DIN 9021) | 2 | sobrantes si miden Ø24; si no, comprar |
| U1, U2, U3 | tornillo M6, **un mismo largo para los tres**: 30 o 40 mm, a fijar por el modelador | 3 | comprar |
| U1, U2, U3 | tuerca M6 **autofrenante** (la vibración afloja una común) | 3 | comprar |
| U1, U2, U3 | arandela ancha M6, Ø18 | 3 a 6 | comprar |
| Alternativa | tornillo M8 × 40 | 2 | solo si los sobrantes no sirven |

**Qué hacer según el largo del M8.** El apriete es 12 mm de plástico + 2 mm de arandela + separadores. La punta debe entrar 14 a 28 mm en el caño: menos puede no tomar la rosca, y más puede tocar la pared del fondo.

| Largo sin cabeza | Separadores por tornillo | Entra en el caño |
|---|---|---|
| 20 a 25 mm | no sirve: comprar M8 × 40 | 6 a 11 mm |
| 30 / 35 / 40 mm | 0 | 16 / 21 / 26 mm |
| 45 / 50 mm | 1 | 19 / 24 mm |
| 55 / 60 / 65 mm | 2 | 17 / 22 / 27 mm |
| 70 mm o más | no sirve: comprar M8 × 40 | — |

Con M8 × 60 y dos separadores, el conjunto sobresale unos 46 mm hacia el conductor, contra 22 mm sin separadores. Si molesta a la pierna, conviene M8 × 40.

## Interfaces and measurements

| Objeto | Dimensión | Valor | De dónde sale |
|---|---|---|---|
| Caño interior | sección | 35 × 35 mm | usuario; instrumento sin aclarar |
| Caño exterior | sección | 40 × 40 mm; escalón de ~2,5 mm por cara | usuario; escalón calculado |
| Agujeros | separación entre centros | 15 mm | usuario |
| Roscas | cuánto sobresale el borde | ~1 mm | usuario |
| Roscas | borde hexagonal exterior | ~16 mm entre vértices, a lo ancho del caño | **estimado de foto** |
| Roscas | medida | M8 | manual, visto solo en un buscador |
| Roscas | profundidad, largo útil | desconocido | se resuelve con separadores |
| Agujeros libres | posición t | ~8, 23, 38 y 53 mm | **estimado de foto** |
| Agujeros | posición a lo ancho | centrados | **estimado de foto** |
| Placa del volante | dónde empieza, sobre la cara exterior | t ≈ 70 mm | **estimado de foto** |
| Placa del volante | cuánto avanza hacia el conductor, por delante de la cara de agujeros | ~65 mm | **estimado de foto** |
| Tornillos de la placa | cuánto sobresalen de la cara exterior, con placa y arandela | ~15 mm | **estimado**: placa 4 + arandela 2 + cabeza 8 |
| Tornillos M8 sobrantes | largo | desconocido, quizá 60 mm | sin confirmar |
| Caño | inclinación | desconocida; se ve inclinado | se absorbe con U1 y U2 |
| Caño a centro del volante | distancia | desconocida; ~150 mm en el boceto | se absorbe con el alcance |
| Cuna, cola macho | ancho abajo / hombro, alto | 41,13 / 29,43 / 5,85 mm; s = 3,2 a 48,0 | `soporte-celular-rs50/model.py` |
| Arco RS50, canaleta | boca / piso / profundidad | 30,0 / 42,0 / 6,0 mm, a 45° | malla `rs50_base_clean.3mf` |
| Arco RS50, tope y rieles | tope; cara superior de los rieles | s = 0 a 3,0; \|x\| = 15 a 29 en h = 6,0 | misma malla |
| Arco RS50, agujero del perno | gota Ø6,0, punta hacia +s | x = 0, s = 8,0; ocupa s = 5,0 a 12,2 | misma malla, vuelto a medir |
| Perno de la cuna | cuánto entra bajo el piso | 3,5 mm (+0,4) | spec de la cuna |
| Centro del celular | sobre el piso de la canaleta | h ≈ 49, s ≈ 19 mm | spec anterior de la cuna |

Los valores estimados de foto **no definen ningún encaje justo**: cada uno tiene holgura o regulación, y `prueba` los verifica antes de imprimir el resto.

## Critical dimensions

| # | Dimensión | Valor | Tolerancia | Fuente | Encaje |
|---|---|---|---|---|---|
| 1 | C: ancho interior | 35,8 mm (35 + 2 × 0,4) | ±0,1 | usuario + `tolerances.yaml` | `loose` |
| 2 | C: espesor entre la cara del caño y el apoyo de la arandela, **igual en `prueba` y `acople`** | 12,0 mm | ±0,2 | tabla de largos | — |
| 3 | C: agujeros para M8 | Ø11, en gota; centrados, separados 30,0 mm | ±0,1 | tolera ±1,5 mm de error de posición | libre |
| 4 | C: asiento plano para la arandela | ≥ Ø25 | — | arandela Ø24 | libre |
| 5 | C: canal para las roscas | 20 mm de ancho × 2,0 mm de profundidad, en todo el largo | ±0,2 | borde ~16 mm y ~1 mm de alto | libre |
| 6 | C: extremo inferior | 13 a 15 mm bajo el tornillo inferior: queda a unos 8 mm del caño de 40 | — | foto | libre |
| 7 | C: extremo superior | ≤ 13 mm sobre el tornillo superior. **Todo lo que quede más afuera que la cara exterior: ≤ 8 mm** | — | la placa empieza ~17 mm arriba de ese tornillo | libre |
| 8 | C: cuánto abrazan los costados | 25 a 32 mm de los 35 | — | evita que gire; espalda libre | libre |
| 9 | C: costado interior | 5 a 6 mm de espesor, sin nada que sobresalga | — | pierna izquierda | libre |
| 10 | Plano de contacto de U1 | ≥ 20 mm afuera de la cara exterior. Eslabón, brazo y tornillos nunca más adentro | — | cabezas de la placa ~15 mm | libre |
| 11 | U1 y U2: diámetro del dentado | ≥ 40 mm; paso ≤ 10°; flancos a 45°, crestas truncadas | — | 3 N·m sin girar | sin juego al apretar |
| 12 | `eslabon`: distancia entre U1 y U2 | 110 mm | ±0,5 | altura del boceto | — |
| 13 | Centro del celular sobre U1, en vertical | regulable, al menos de 90 a 190 mm | — | boceto ~160 mm; 90 mm de cabezal y celular sobre U2 | — |
| 14 | `eslabon`: sección mínima | 16 × 40 mm | — | torsión y vibración | — |
| 15 | Alcance: eje de U3 al centro del caño | de 130 a 200 mm, en pasos ≤ 20 mm | ±0,5 | 320 mm al volante menos ~150, con margen | — |
| 16 | Agujeros para M6 | Ø6,4 + extra de `tolerances.yaml` | ±0,1 | `tolerances.yaml` | libre |
| 17 | Alojamientos de tuerca M6 | 10 mm entre caras + 0,15 a 0,25 por lado; fondo para tuerca autofrenante (~6 mm) | — | norma M6 | `snug` a `sliding` |
| 18 | U3: diámetro de apoyo | ≥ 40 mm | — | fricción | plano |
| 19 | Canaleta: boca / piso / profundidad | 30,0 / 42,0 / 6,0 mm, lados a 45° | ±0,1 | malla del arco | `sliding`; la holgura ya está en la cola |
| 20 | Canaleta: tope / largo | s = 0 a 3,0, hasta h = 6,0 / abierta en s = 48,0 | ±0,1 | malla del arco | — |
| 21 | Agujero del perno | gota Ø6,0, punta hacia +s; x = 0, s = 8,0 | ±0,1 | malla del arco | perno de Ø5,3 |
| 22 | Profundidad libre del agujero del perno | ≥ 4,5 mm bajo el piso | — | el perno entra 3,5 + 0,4 | libre |
| 23 | Rieles del cabezal | planos en h = 6,0 al menos hasta \|x\| = 29; nada más alto | ±0,1 | apoyo de la cuna y cable | — |
| 24 | Eje de U3 en el cabezal | x = 0, s entre 20 y 28 | — | cerca del centro de masa, lejos del perno | — |
| 25 | Material bajo el piso de la canaleta | ≥ 4,4 mm; ≥ 3 mm sobre el tornillo o la tuerca de U3 | — | arco original | — |
| 26 | `separador` | Ø24 × 12,0 mm, agujero Ø9 | ±0,1 | tabla de largos | libre |

El ancho del caño, la separación de agujeros, el espesor de la C y el canal son parámetros **únicos**, compartidos por `prueba` y `acople`. Si la prueba pide un cambio, se corrige una vez.

## Material and environment

**PLA**, por decisión del usuario. Sirve en interior, lejos del motor y sin sol directo.

- **Cede con carga sostenida.** Por eso se limita la presión, se usan arandelas anchas y U1 y U2 se traban por forma. Reapretar los M8 y los M6 a las 24 horas, a la semana y después cada mes.
- **Es frágil.** Aristas y raíces con transición gradual. No apretar de más: 2 a 3 N·m es fuerza de dos dedos en una llave Allen corta.
- **Los separadores** también ceden: sumar uno agrega otra pieza que reapretar.
- Tuercas autofrenantes en las uniones. No hace falta pegamento ni fijador de roscas.

## Printer constraints

- **Cama:** 214 × 214 mm útiles. En una sola pieza, el brazo del boceto no se podría regular y mezclaría cargas en direcciones que ninguna orientación resuelve. Separado, la pieza más larga (`brazo` o `eslabon`) queda bajo 190 mm.
- **Soportes: ninguno**, en ningún cuerpo.

| Cuerpo | Orientación | Por qué |
|---|---|---|
| `acople`, `prueba` | con el eje del caño vertical, la C dibujada sobre la cama | los costados flexan a lo largo de las capas; canal e interior son paredes verticales. Agujeros horizontales en gota |
| `eslabon` | acostado, con la barra plana sobre la cama | la flexión y el peso van a lo largo de las capas |
| `brazo` | acostado a lo largo | ídem; el apoyo de U3 y sus agujeros quedan verticales |
| `cabezal` | base en la cama, canaleta hacia arriba | flancos a 45°, justo en el límite; el agujero del perno queda vertical |
| `separador` | cara plana en la cama | comprime las capas, no las separa |

- **Dentados:** en `acople` y `brazo` quedan sobre una pared vertical, y sus flancos no deben pasar de 45°. En el `eslabon`, U1 y U2 están en caras opuestas y una queda contra la cama. Esa cara necesita crestas truncadas y alivio de pie de elefante, para que encastre a fondo.
- **Extremos redondos:** en `brazo` y `acople`, los discos de las uniones terminan en plano o a 45° del lado de la cama. Un disco completo empezaría en voladizo.
- **Alojamientos de tuerca:** techo plano de ≤ 11 mm, en puente. Si uno queda sobre un agujero, usar membrana de 0,2 mm o techo escalonado.
- **Forma del boceto:** el brazo quebrado y facetado se reemplaza por tramos rectos con uniones. Es un cambio visible, a favor de la función. Chaflanes de 45°, nunca redondeos del lado de la cama.
- **Aristas hacia el conductor:** chaflán o radio de ≥ 2 mm en `acople` y `eslabon`, por la pierna.
- **Paredes:** ≥ 2,4 mm en todo lo que carga; ≥ 1,2 mm en el resto. Chaflán de cama de 0,4 a 0,6 mm, salvo en el dentado.
- **Relleno:** la rigidez y el apriete dependen de las paredes. El setup debe prever ≥ 5 perímetros y zonas densas alrededor de los tornillos.

### Primera prueba: `prueba`

La misma C, con dimensiones 1 a 7 idénticas, sin U1 ni brazo. Para que imprima rápido, los costados pueden bajar a unos 15 mm. El espesor de 12 mm **no se reduce**, porque también prueba el largo de los tornillos. Lleva marcado cuál es el lado de arriba. No sirve para colgar nada.

Qué mirar, en orden:

1. Entra de frente, sin forzar, y apoya plana sin balancear.
2. No toca el caño de 40, la placa del volante ni sus tornillos.
3. Los dos M8 entran a mano **al menos 6 vueltas** en los agujeros 2 y 4. Si no llegan, son cortos.
4. Al apretar, la C queda firme. Si el tornillo se frena y la C sigue floja, tocó fondo: agregar un separador.
5. Con una regla: las cabezas de la placa del volante sobresalen **menos de 18 mm** de la cara exterior.
6. Con la app de nivel: el caño visto de frente está vertical (menos de 2° hacia un costado).
7. Sentado y pisando el embrague, la pierna no roza los tornillos.

Después conviene imprimir el `cabezal` y probar la cuna con su perno, antes que el `eslabon` y el `brazo`.

## Open questions

Ninguna frena el modelo. El usuario pidió asumir: rigen los valores por defecto y `prueba` los verifica.

1. ¿Qué largo tienen los dos M8 sobrantes? Define si hacen falta separadores. Por defecto: la C sirve sin cambios para 30 a 65 mm, según la tabla. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.
2. ¿El caño está vertical visto de frente? Las uniones corrigen la inclinación hacia adelante o atrás, pero no hacia un costado: el celular quedaría torcido. Por defecto: vertical, con un parámetro de corrección lateral en 0° en el apoyo de U3. Se confirma en el paso 6 de la prueba. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.
3. ¿Las cabezas de los tornillos de la placa sobresalen menos de 18 mm? Define cuánto se separa el eslabón. Por defecto: ~15 mm estimados y 20 mm de separación. Se confirma en el paso 5. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.
4. ¿Los agujeros y la placa están donde se estimó en las fotos? Define el alto de la C. Por defecto: t = 23 y 53 mm, con la placa en 70 mm; quedan unos 8 mm libres abajo y 9 mm arriba, del lado de la placa. Se confirma en el paso 2. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.
5. ¿A qué distancia está el caño del centro del volante? Define el alcance. Por defecto: ~150 mm. El rango cubre de 120 a 190 mm con el celular a 320 mm del centro. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.
6. ¿Las arandelas sobrantes miden Ø24? Con arandelas chicas, el PLA cede bajo el tornillo. Por defecto: comprar dos M8 de Ø24. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.
7. Las holguras de `tolerances.yaml` son genéricas (`calibrated: false`). `/calibrate` haría más confiables la C, la canaleta y las tuercas. Por defecto: valores genéricos, con `prueba` y `cabezal` como primeras impresiones. [non-blocking]
   **Answer:** (default) el usuario pidió asumir: rige el valor por defecto.

## Checks

`bodies: 1` vale para cada archivo exportado. Solo el `separador` tiene tamaño fijado por la spec. El tope de voladizo admite únicamente techos en puente de alojamientos de tuerca o tornillo.

```yaml
bodies: 1
tolerance: 0.1
min_wall_mm: 1.2
supports: false
max_overhang_mm2: 70   # solo techos en puente de alojamientos de tuerca o tornillo
parts:
  prueba: {bodies: 1, max_overhang_mm2: 10}
  acople: {bodies: 1}
  eslabon: {bodies: 1}
  brazo: {bodies: 1}
  cabezal: {bodies: 1}
  separador: {bodies: 1, bbox: {x: 24, y: 24, z: 12}, max_overhang_mm2: 0}
```

El revisor verifica con secciones las dimensiones 1 a 7, 11 y 19 a 25. Además comprueba, con las piezas montadas en CAD:

- que la cuna y su perno entren en el `cabezal` sin interferencia;
- que `eslabon` y `brazo` no invadan los 20 mm de la dimensión 10 en ninguna posición de U1;
- que `prueba` y `acople` tengan la misma geometría de contacto con el caño.

## Out of scope

- Cambiar la cuna, su perno o el arco RS50.
- Tocar los tornillos de altura del volante o los de su placa.
- Usar los agujeros 1 y 3, el parante derecho u otro cockpit.
- Corregir la inclinación lateral en el cockpit: solo hay un parámetro del modelo (pregunta 2).
- Guiar el cable USB por el brazo. Se deja un bucle flojo para poder girar el cabezal.
- Tornillería impresa, perillas y ajuste sin herramientas.
- Sostener el monitor, una tablet u otro objeto más pesado que el celular con su cuna.
