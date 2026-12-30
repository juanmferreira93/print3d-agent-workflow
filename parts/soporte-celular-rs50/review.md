<!-- print3d: stage=review status=approved updated=2026-12-30 -->

# Revisión de la cuna v4, segunda vuelta: ranura más abierta en los tramos rígidos y aprieto 0,30

## Verdict

verdict: approved

Los tres hallazgos de la revisión v4-1 que pedían cambios quedaron resueltos y medidos: el celular entra hasta los labios y el asiento también con todas las caras 0,2 mm hacia adentro, el aprieto aguanta 0,1 mm de error del lado flojo y la condición de impresión está en la spec. Solo se movieron las rampas de los apoyos traseros. Quedan hallazgos menores; dos son cosas que faltan en la lista de ajustes que se le pasa al usuario.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → sin ERROR. `cuna` 185,20 × 95,85 × 47,88 mm, 78,696 cm³, estanca, 1 cuerpo, sha256 `4589dac5…` (el esperado). `perno` `b592eca6…`, el impreso.
- Malla anterior: el `model.py` actual con `--set back_gap=0.37 --set grip=0.15`, en una copia del scratch, da el STL de la v4-1 byte a byte (`9dceb56a…`). El modelo solo difiere en esos dos valores.
- Resta booleana contra esa malla y comparación de cortes (`e1.py`, `e2.py`).
- El mismo celular simulado de la v4-1 (`phone.py`): asentado, 28 alturas del recorrido de entrada, y con todas las caras ±0,1 y ±0,2 (`e1.py`, `t1b.py`).
- Soporte real y perno: `mnt.py`, con el marco del `model.py` del soporte.
- Fuerzas: con las flexibilidades de la revisión v3-2 (0,094 y 0,168 mm/N), sin volver a medirlas.
- Todo en `/tmp/claude-0/s/705898644172/scratchpad/rev-cuna4/`.

Hallazgos de la revisión v4-1:

| # | Qué pedía | Medido ahora | |
|---|---|---|---|
| 1 | Margen en los tramos rígidos con todas las caras 0,2 hacia adentro | rampa en z = 11,823 en la punta del celular (antes 11,543): 0,523 mm libres con canto 0, 0,650 con 0,2. Con todas las caras +0,1: 0,27. Con +0,2: **+0,012** con canto 0 y +0,139 con 0,2. Intersección 3D en ese caso: 0,000 mm³ fuera de las zonas y la nariz, asentado y en todo el recorrido | ✔ cumple la 44, sin sobra |
| 1 | Cuña en la punta del apoyo | 2,31 mm (límite nuevo 2,4); 1,30 en las zonas | ✔ |
| 2 | Condición de impresión contra el warping | dimensión 45 en la spec. Geometría de las esquinas sin cambio; con la impresión exacta la ranura ahora admite 0,5 mm de labio levantado antes de tocar (0,27 si además las caras salen 0,1 gordas) | ✔ hallazgos 1 y 2 |
| 3 | Aprieto con margen del lado flojo | 0,300 mm lateral por lado (rampa en 10,815). Zonas: izquierda h 68,0–75,5, derecha 49,9–56,0 | ✔ |
| 4, 5 | Nariz sin precarga; pendientes de la v3-2 | sin cambio | siguen menores, hallazgo 3 |

Sujeción (celular centrado; + = juego en z, − = interferencia lateral que cede el brazo; canto 0 / 0,2 / 0,4):

| Corte | caras −0,2 | −0,1 | nominal | +0,1 | +0,2 |
|---|---|---|---|---|---|
| Zonas | +0,03 / +0,15 / +0,28 | −0,19 / −0,09 / +0,03 | −0,41 / −0,30 / −0,19 | −0,62 / −0,52 / −0,41 | −0,84 / −0,73 / −0,62 |
| Tramos rígidos | +1,03 / +1,16 / +1,29 | +0,78 / +0,91 / +1,03 | +0,52 / +0,65 / +0,78 | +0,27 / +0,39 / +0,52 | +0,01 / +0,14 / +0,27 |

- Fuerza de las zonas: 2,3 N laterales por lado en nominal (1,5 a 3,1 según el canto); 6,4 N en el caso más apretado, que entra a mano.
- Caso flojo (caras 0,2 abiertas): juego arriba de 0,03 a 0,28 mm, dentro del 0,3 de la dimensión 10. El celular sigue en la cuña de abajo por su peso y la nariz lo retiene: punta en x = 80,600, pasa 1,100 mm; para sacarlo el brazo abre 0,35 mm en ese caso.
- Asiento: 0,714 mm (0,927 y 0,500 con radio trasero 1,8 y 2,6), igual.

Lo que no tenía que cambiar:

| Zona | Medido | |
|---|---|---|
| Resta contra la v4-1 | agregado 6,39 mm³ (rampas de las dos zonas, z ≥ 10,0); quitado 46,39 mm³ (rampas de los tramos sueltos: izquierda h 1,7–67,2, derecha h 1,7–29,5). Todo en \|x\| 80,2–83,25 | ✔ solo las rampas |
| Por debajo de z = 10 y por encima de 16,41 | 0,0000 mm³; contorno de la nariz igual a 0,0001 mm | ✔ |
| Cortes z = 1, 2,39, 8 y 20; x = 0, 40, −70, ±86 | área distinta 0,0000 mm² en todos | ✔ |
| Soporte real | 0,000 mm³ en 33 posiciones; cola a 0,150 del piso; medio ancho 20,216 / 17,716 / 15,216 | ✔ |
| Perno | ∩ cuna 0,858 mm³ (nervios); ∩ soporte 0,0000; punta en h = −3,50 | ✔ no se reimprime |

Imprimibilidad:

| Qué | Medido | |
|---|---|---|
| Soportes, islas, orientación | ninguno; sin aviso `orientation` | ✔ |
| Voladizo > 45° | 27,2 mm² (límite 30), igual | ✔ |
| Caras de los apoyos | 353 mm² hacia abajo, máximo 40,07° | ✔ |
| `layers.thin` | las mismas siete | ✔ |
| Apoyos | 2,85 mm de espesor en la punta en los tramos (antes 3,13); 1,14 a 1,65 en los últimos 0,3 mm de cada extremo, igual que en v4-1 | ✔ |
| Cama | contacto 3864 mm²; con borde de 8 mm, 201 × 112 en 214 útiles | ✔ |

Ajustes que se le pasan al usuario (dimensión 45 y lista del coordinador):

| Ajuste | Valor | |
|---|---|---|
| Borde | exterior, 8 mm, separación 0,1 | ✔ fijarlo a mano: en "auto" el slicer puede no ponerlo |
| Cama | 65 °C la primera capa, 60 después | ✔ dentro del rango del material (55–65) |
| Primera capa | 30 mm/s | ✔ |
| Ventilador | apagado 3 capas, 100 % en la capa 8 | ✔ el primer voladizo (rampa de la cola) empieza en z ≈ 3, capa 15 |
| Paredes; techo y piso | 5; 6 y 6 | ✔ los labios de 2,4 mm quedan macizos (12 capas) |
| Relleno | 25 % giroide | ✔ |
| Capa | 0,20 mm | ✔ |
| Corrientes de aire, posición en la cama, control antes de despegar | no figuran | hallazgo 1 |
| Orientación y soportes, costura, cantidad de filamento | no figuran | hallazgo 2 |

## Findings

1. **minor — A la condición de impresión le faltan tres puntos del hallazgo 2 de la v4-1, y la spec se contradice con el ventilador.**
   Evidencia: `spec.md`, dimensión 45 y lista del coordinador. No figuran: imprimir sin corrientes de aire (la impresora es abierta), la pieza centrada en la cama, y mirar las cuatro puntas antes de despegar. "Recomendaciones para el slicer" sigue diciendo "Refrigeración: 100 % desde la capa 3", contra la 45.
   Arreglo: sumar los tres puntos a lo que se le pasa al usuario. El control es: con la pieza todavía pegada, si alguna punta se levantó más de 0,3 mm es probable que el celular no entre de ese lado. En la spec, cambiar esa línea por la de la 45 cuando se la toque.

2. **minor — Para que la lista alcance sola, sin `print-setup.md`, faltan cuatro datos.**
   - Orientación y soportes: la del archivo, pantalla contra la cama, **sin soportes**.
   - Qué se imprime: solo la cuna; el perno ya impreso sirve.
   - Costura: atrás, en las aristas exteriores; nunca en labios, rampas, nariz ni flancos de la cola. Paredes de adentro hacia afuera y reducción de velocidad en voladizos activada (ya están en "Recomendaciones para el slicer").
   - Filamento: la v3 se cortó por falta de material. La cuna tiene 78,7 cm³ (98 g si fuera maciza): laminar y comparar el peso que da el slicer con lo que queda en el carrete antes de empezar.
   Arreglo: agregarlos al mensaje. Opcional: compensación de pata de elefante 0,10 a 0,15 mm, porque la cama a 65 °C la agranda.

3. **minor — Siguen abiertos, sin cambio, los hallazgos 4 y 5 de la v4-1.**
   Con esquina de radio 3 el celular sube 0,69 mm antes de que la nariz enganche (0,000 con radio 2; 0,24 de precarga con 1,5). Tirón de hasta 17–19 N si todo cae del lado apretado; margen de 1,0 mm con cable Ø4,6; números de construcción fuera de `PARAMS`; el asiento en cuña cede ante un apretón firme en el borde inferior.
   Arreglo: ninguno ahora; ninguno frena la impresión.
