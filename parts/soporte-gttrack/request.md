# Soporte del celular sobre el caño del GT Track

Sostiene la cuna ya aprobada de `../soporte-celular-rs50` (celular S23 Ultra como tablero de SimHub) a la izquierda del volante, tomada del parante izquierdo de un cockpit Next Level Racing GT Track. Boceto acordado: `13-acople.png` y `14-en-el-cockpit.png`.

## Palabras del usuario

- "me gusta las idea de ponerlo a la izq. hay que ver tamaño de impresión y como sería, que no quede tapado por la mano, etc"
- "capaz q lo podemos agarrar a la base del soporte next level racing GT track"
- "Capaz que podemos usar estos caños, incluso aprovechar los tornillos. Pues esos tornillos tienen rosca adentro. Y yo como tengo ese recorrido ahí y no lo uso, podemos hacer un acople para ahí, que se enrosque ahí y de ahí salga el soporte del monitor. Ese caño está metido enfundado dentro de un caño de 4x4 [...] ese caño tiene 35 milímetros, 35 por 35, y la saliente de ahí de la arandela de los tornillos es de 1 milímetro más o menos. Pero podemos hacer algo para que encastre ahí, que no tiene que ser cerrado, que lo podamos meter por el costado, tipo una C, y lo apretamos con esos mismos tornillos."
- "Del centro de un tornillo al otro hay 15 milímetros." / "Capaz que usamos dos."
- "no tengo nada de ese lado"
- "muchas preguntas puede asumir alguna de es el gttrack de next level racing. los tornillos son los estándar q trae el cockpit para su armado"

## Datos

Confirmado por el usuario: parante izquierdo, agujeros hacia el conductor; caño 35 × 35 dentro de otro de 40 × 40; agujeros cada 15 mm; borde de la rosca sobresale ~1 mm; le sobraron dos tornillos del armado; solo PLA (decisión de la cuna).

Estimado (fotos del usuario en source/, sin medir): 4 agujeros libres; el más bajo a ~8 mm del borde del caño de 40; ~70 mm libres de caño hasta la placa del volante; boca hexagonal de la rosca ~13-14 mm entre vértices, mayor eje a lo ancho del caño; agujeros centrados en la cara. Según el manual (visto solo en un buscador), los tornillos son M8, varios de M8 × 60; largo de los sobrantes, sin confirmar. La placa lateral del volante apoya en la cara exterior del caño, por encima de los agujeros, con dos tornillos M8 cuya cabeza sobresale hacia afuera.

Desconocido y sin preguntar otra vez: inclinación del caño (por las fotos se inclina), altura de los agujeros respecto del monitor, distancia del caño al centro del volante, tornillería propia del usuario.

Ubicación buscada: centro del celular a ~320 mm a la izquierda del centro del volante (mínimo 300, o la mano lo tapa), detrás del aro, borde superior cerca del borde inferior de la imagen del monitor, pantalla girada ~20° hacia el conductor.

- "no lo sé. haz sido y luego lo ajustamos" (distancia del caño al centro del volante y altura: sin medir; usar el boceto, ~120 mm de salida lateral, y dejarlo ajustable o fácil de cambiar por parámetro).

## Change 2026-12-29: soporte fijo

"no, no sirve. tiene q ser algo fijo. eso se suelta con el tiempo" (rechaza las uniones regulables: eslabón, dentados, cabezal giratorio).

El soporte pasa a ser rígido, sin ninguna unión que gire o se regule. Los datos que faltan (inclinación del caño, altura, alcance) son parámetros del modelo: se fijan con valores estimados y se cambian antes de imprimir la pieza grande, después de probar la C. Valores del boceto: caño inclinado 25° con la parte de arriba hacia el conductor (sin medir), centro del celular ~160 mm por encima del punto medio entre los dos tornillos, ~165 mm a la izquierda del centro del caño, pantalla girada 20° hacia el conductor (normal de la pantalla hacia su derecha).

### Medidas del usuario (2026-12-29)

"inclinación 37.3 grados / 70mm de espacio entre la placa y el caño de 40mm (donde va la c) / más o menos 15 CM de altura y queda a la altura del volante (medio)"

Sin confirmar: si los 37,3° son desde la vertical (caño más bien parado) o desde la horizontal (serían 52,7° desde la vertical), y si los 15 cm son la altura del celular o la del borde del monitor. Por ahora: `inclinacion` 37,3° y `altura` 150 mm.

"son parados sobre la cara de arriba del caño, apoyando el largo del cel" / "en la mesa marca 0". Resuelto: 37,3° es respecto de la horizontal, así que `inclinacion` = 52,7° desde la vertical.

"te dije al revés. horizontal marca 90 vertical 0". Corrige lo anterior: 37,3° es respecto de la vertical, `inclinacion` = 37,3°.

### Fotos del cockpit (2026-12-29, source/lateral.jpeg y source/asiento.jpeg)

"aca te deoj fotos delc año de costado y una foto sentado en el asiento, creo q a la altural de lo q esta el nivel estaria ideal q este el celular". La C de prueba está imprimiéndose.

- Ángulo medido en la foto lateral con puntos de fuga: 36 a 38° desde la vertical, hacia el conductor. Confirma los 37,3°.
- El nivel está justo debajo del borde del monitor izquierdo. Estimación gruesa: 4 a 6 cm por encima del centro del volante y a unos 29 cm de él, unos 13 cm por detrás del aro. La `altura` podría subir de 150 a cerca de 200 mm: falta medirla desde la C.
- Obstáculos nuevos, a la izquierda del caño: la pata redonda del soporte de monitores (hacia adelante) y el gabinete de la PC (abajo). La placa del volante tiene techo ancho hasta el caño, además del ala lateral modelada.

"no es necesario. no hay nada q se toque o obstruya el paso del brazo" / "haz una foto final y luego el modelado. mientras imprimo la c"

Corrección de la estimación anterior: con las dos fotos calibradas por perspectiva, el centro del nivel queda 125 a 155 mm por encima de R, 120 a 165 mm a la izquierda del centro del caño y a ±40 mm en adelante/atrás. Coincide con los 15 cm del usuario: se mantienen `altura` 150, `alcance` 165, `fondo` 0. El fotomontaje con la pieza cae sobre el nivel.

## Change 2026-12-29: versión final

Mismos parámetros. Se corrigen los hallazgos menores 1 y 4 de review-1 y se agrega un cuerpo chico, `encastre`, para probar la canaleta con la cuna y el perno antes de imprimir la pieza grande (hallazgo 3).

### C de prueba montada (2026-12-29, source/c-montada.jpg)

"la c quedó espectacular". Impresa y atornillada al caño con los dos M8 y sus arandelas, justo encima del caño de 40 y debajo de la placa.

"hay q hacer menos pruebas de este tipo. [...] no hay q probar nada": se saltean `encastre` y el corte de la cuna. Se imprimen directo cuna, perno y soporte.
