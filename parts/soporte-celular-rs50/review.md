<!-- print3d: stage=review status=approved updated=2026-12-29 -->

# Revisión de la cuna v3, segunda vuelta: canal más hondo, aprieto 0,30 y nariz con precarga

## Verdict

verdict: approved

Los hallazgos 1, 2, 5 y 6 de la revisión anterior quedaron resueltos y medidos; la cola, el agujero, el alojamiento y el perno no cambiaron ni un milímetro cúbico, la construcción sale limpia y no hacen falta soportes. Quedan solo hallazgos menores: tres son los desvíos que declaró el modelador, que se aceptan, y uno de ellos (dimensión 37) pide una línea de ajuste en la spec, no en el modelo.

## Checked

Cómo se midió:

- Reconstrucción: `scripts/py scripts/build.py <part> --render` → sin ERROR. Los dos STL salen idénticos byte a byte a los que dejó el modelador (cuna `b268ef30…`, perno `b592eca6…`). `cuna` 185,20 × 95,85 × 47,88 mm, 78,937 cm³ (+1,34), estanca, 1 cuerpo.
- Diferencia contra git HEAD: resta booleana de los dos STL (`d1.py`), completa y por zonas, en ejes montados.
- Los mismos cortes de la revisión anterior (trimesh + shapely, `m1.py` a `m14.py`), más tres nuevos: `c1.py` (cables dentro del canal, también sobre el STL de HEAD), `n1.py` (dónde apoya la nariz, por franjas de z) y `f2.py` (macizo entre el canal y el asiento). Todo en `/tmp/claude-0/s/705898644172/scratchpad/rev-cuna3b/`.
- Cortes `render.py --section` sobre el STL nuevo: `x=-69.45`, `x=-78.95`, `x=-59.95`, `z=22`, `z=8`, `y=44.9`.
- Fuerzas: cálculo propio con las flexibilidades de viga medidas en el STL (brazo izquierdo 0,094 mm/N a 72 mm, 0,117 en la nariz, 0,105 cruzada; tramo alto derecho 0,168), E = 3000 MPa. El FEM del modelador da un brazo 7 % más rígido.
- Parámetros: `build.py --set … --quick` en una copia; `out/` no se tocó.

Hallazgos anteriores:

| # | Qué pedía | Medido ahora | |
|---|---|---|---|
| 1 | Ø4,6 a ≥ 1 mm bajo el borde del canal | pared de abajo hasta 11,9 mm del fondo en las crestas y 11,4 en los valles (antes 9,9 y 9,4). Lomo del Ø4,6 suelto a 10,35–10,41: **1,50 a 1,56 mm adentro en las crestas y 0,98 a 1,05 en los valles**. El mismo cálculo sobre HEAD da 0,43 a 0,99 afuera | ✔ justo en los valles; hallazgo 5 |
| 2 | Aprieto de las zonas con margen del lado flojo | 0,30 mm lateral (0,230 normal a la rampa) en los dos brazos. Izquierda 68,0 a 75,5 (7,5 mm); derecha 49,9 a 56,0 (6,1 mm). Spec 32 actualizada a 0,30 ± 0,05 | ✔ |
| 3 | Nariz con algo de carga en reposo | `nose_grip` medido 0,101 mm lateral; solape rígido en reposo 0,41 mm³ (antes 0). Con la elasticidad de los brazos sigue sin cargar en nominal | ✔ hecho; hallazgo 4 |
| 5 | Dos parámetros rompían la construcción | `left_h=82`, `80` y `82.6` → `ValueError: left_h=82 no deja lugar a la nariz y su entrada: mínimo 82.87` (el modelo usa 83,3). `phone_t=10.5` construye. También construyen `chan_depth=14`, `chan_mouth_w=5.4`, `grip=0.4`, `nose_grip=0.2`, `body_over=6`, `phone_l=165`, `wave_len=30` | ✔ |
| 6 | Radio en el rincón de abajo de la ventana | en x = −83,0: z = 2,82 / 2,67 / 2,60 / 2,51 a 29,3 / 29,55 / 29,7 / 29,9 sobre el piso; en x = −82,5: 2,44 / 2,41 / 2,40. Es el radio 0,8 siguiendo el pie del chaflán; antes era 2,400 sin transición | ✔ |
| 7 | Números sueltos fuera de `PARAMS` | pasaron a `PARAMS`: `grip_ramp`, `grip_ease`, `grip_ease_len`, `nose_entry_min`, `chan_mouth_w`, `body_over`. Siguen sueltos los de construcción | ✔ lo pedido; hallazgo 6 |
| 4, 8 | Apretón en el borde inferior; hueco de 164,0 sin calibrar | sin cambio: asiento, labios y paredes ±82,000 idénticos a HEAD | siguen como menores; hallazgo 7 |

Qué cambió y qué no (resta contra HEAD):

| Zona | Medido | |
|---|---|---|
| Todo lo que hay en \|x\| < 53,9 (cola, tope, agujero, alojamiento, lengua, asiento central) | 0,000 / 0,000 mm³ de 34 557 | ✔ intacto |
| Cola, agujero y tope: h < 6, \|x\| < 34 | 0,000 / 0,000 mm³ | ✔ |
| Alojamiento de la cabeza | 0,000 / 0,000 mm³ | ✔ |
| Frente, s < 3,2, todo el ancho | 0,000 / 0,000 mm³ | ✔ |
| Material agregado (1413 mm³) | los dos bloques del canal (x = −93,2 a −55,2 y 54 a 92): 1404 mm³. Apoyo izquierdo y nariz: 3,9. Apoyo derecho alto: 3,8. Pasaje del precinto: 1,7. Radio de la ventana: 0,4 | ✔ solo lo declarado |
| Material quitado (70 mm³) | canales: 63. Pasaje: 4,2. Entrada de la nariz: 2,1. Punta del apoyo derecho bajo: 0,6 | ✔ |
| Cara trasera de los bloques del canal | z = 27,80 (antes 25,96). Alto total igual: 47,88 | ✔ |

Interfaz y perno:

| # | Dimensión | Medido | |
|---|---|---|---|
| 5 a 7 | Perno | STL con el mismo sha256 que git HEAD y e3f99d1; `pin()` contra v2: 0,000 mm³; 31 parámetros de interfaz iguales | ✔ no se reimprime |
| 6 | Perno puesto en la cuna | 0,858 mm³ en los dos nervios (0,532 + 0,326); sale libre desde 5 mm | ✔ igual |
| 8 | Perno contra el soporte | 0,000 mm³; punta en h = −3,5 | ✔ |
| 1, 2 | Cola contra canaleta | medio ancho 20,215 / 17,715 / 15,215 contra 20,5 / 18,0 / 15,5: 0,285 por lado, en s = 10, 25, 40 y 47 | ✔ |
| — | Montaje desde atrás en el soporte real | 0,000 mm³ en 30 posiciones, apoyada y levantada 0,1. Los bloques, 1,84 mm más atrás, no encuentran nada | ✔ |
| 29 | Travesaño y bloques | h mínimo 2,500 para \|x\| ≥ 34, incluidos los bloques nuevos | ✔ |

Canal del cable:

| # | Dimensión | Spec | Medido | |
|---|---|---|---|---|
| 23 | Ancho | ≈ 3,2 fondo; ≈ 5,0 boca; ≤ 6° | 3,15 a 0,3 mm del fondo; 4,61 a 8; 4,99 a 10; 5,00 desde 10,5 (paredes paralelas). 0,19 por mm: 5,4° por pared | ✔ |
| 24 | Profundidad | ≥ 9 | pared de abajo 11,9 / 11,4; pared de arriba 14,1 | ✔ |
| 22 | Ø3,6 y Ø4,1 | aprietan y quedan bajo el borde | Ø3,6: toca las dos paredes a 1,0 del fondo, lomo 6,8 a 7,4 bajo el borde. Ø4,1: lomo 3,9 a 4,5 bajo el borde | ✔ |
| 24 | Ø4,6 con la ranura impresa 0,1 más angosta | — | 0,97 a 1,04 adentro en las crestas; 0,44 a 0,52 en los valles. En HEAD quedaba 1,0 a 1,5 afuera | ✔ no asoma |
| 27 | Paredes | ≥ 3,0 | de abajo, crestas: 5,9 a 4,2. De abajo, valles: 3,93 en el fondo, 3,20 a 8 mm, 3,10 a 9, 2,81 a 10, 2,2 a 11 (chaflán y redondeo; borde en 11,4). De arriba ≥ 3,41 | ✔ salvo el remate, como antes |
| — | Macizo entre el fondo del canal y la rampa del asiento | ≥ 3,0 | 3,00 en las crestas; 2,49 bajo el pasaje del precinto, en 4,5 mm de ancho (HEAD: 2,45) | ✔ |
| 25, 26 | Recorrido y bocas | sin cambio | x = −93,2 a −55,2; bocas de 7,1 a 4,6 de ancho en 1,5 mm | ✔ |

Aprieto, nariz y fuerzas:

| Caso | Spec | Medido o calculado | |
|---|---|---|---|
| Aprieto en reposo, nominal | leve | 2,3 N por lado; nariz 0 N | ✔ |
| Una sola tolerancia en contra (canto corto de radio 1,2, o paredes 0,2 afuera) | — | 0,7 y 0,8 N: sigue apretando. Con 0,20 era cero | ✔ |
| Las dos en contra | juego ≤ 0,3 (dim. 10) | sin aprieto; 0,27 mm adelante/atrás en una punta (antes 0,45) | ✔ |
| Lado duro (canto de radio 0,4 y paredes 0,2 adentro) | se mete a mano | 5,5 N por lado; franja derecha 8 MPa sostenidos (3,4 en nominal) | ✔ |
| 30 | Altura del asiento | 0,7; 0,3 a 1,2 | 0,713; 0,927 y 0,500 con radio trasero 1,8 y 2,6 | ✔ igual |
| 35 | Nariz pasa la punta | 1,0 ± 0,1 | 1,100 (x = 80,600, a 79,25 sobre el piso) | ✔ en el límite, igual |
| 36 | Caras de la nariz | 50–60°; ≤ 25°; radio ≥ 1 | 55,0°; 25,0° | ✔ |
| 37 | Dónde toca la nariz | z ≥ 5 | apoya desde **z = 3,73** hasta 11,06 (desde 3,59 con esquina de radio 1). El 13 % del contacto queda por debajo de z = 5 | ✘ hallazgo 1 |
| Rigidez (Checks 4) | ≤ 0,5 y ≤ 1,3 | 0,44 y 1,15 mm | ✔ igual |
| Sacarlo, nominal | 5 a 15 N | 8,9 a 11,4 N (roce 0,2 a 0,3); 9,9 a 12,7 con el brazo del FEM | ✔ |
| Sacarlo, todo apretado | 15 N | 13,2 a 16,8 N; hasta 18,7 con el brazo del FEM. Raíz del brazo: 2,3 MPa, 0,08 % | hallazgo 2 |
| Meterlo | ≤ 20 N | ≈ 9 N nominal; ≈ 13 a 15 todo apretado | ✔ |
| Nariz en reposo, todo apretado | 5 N | 5,8 N (6,2 con el FEM); 1,3 MPa en la raíz | hallazgo 3 |
| Entrada desde arriba (Checks 3) | solo zonas y nariz | 23 posiciones, centrado y contra la pared derecha: solo zonas y nariz. Aros de cámara: 0,000 mm³; a 1,80 mm (1,00 con el aro a 2,5 de la punta) | ✔ |
| Ficha (Checks 5) | 13 × 8 corrida ±3,5 | 0,000 mm³ | ✔ |

"Todo apretado" = canto corto de radio 0,4, esquina de radio 1, radio trasero 1,8 y las caras impresas 0,2 mm hacia adentro, todo a la vez.

Imprimibilidad:

| Qué | Medido | |
|---|---|---|
| Soportes | `supports_needed` vacío; sin islas; `check.py` no avisa `orientation` | ✔ ninguno |
| Voladizo > 45° | 27,2 mm² (límite 30): techo del alojamiento, oculto, igual que antes | ✔ |
| Caras entre 40° y 45° | las mismas tres de la interfaz: rampa de la cola 226,5 mm², gota del agujero 52,6, hueco de acceso 22,3 | ✔ ninguna nueva |
| Caras nuevas | 1631 mm² entre 20° y 40°, máximo 40,0°. Paredes del canal: ≤ 20,4° | ✔ |
| `layers.thin` | las siete de antes. La del pasaje bajó de z = 16,7 a 16,5: arista del piso del pasaje, 0,5 mm de ancho en una capa | ✔ |
| Cama | contacto 3864 mm²; chaflán 0,5; planta 185,2 × 95,9 en 220 × 220 | ✔ |
| Corte x = −78,95 | la pared de abajo aparece suelta (4,8 × 7,8): es el puente sobre el pasaje del precinto, de 4,5 mm de luz y techo a 36°; unida a los dos lados | ✔ |

## Findings

1. **minor — La nariz empieza a apoyar en z = 3,73 y la dimensión 37 pide z ≥ 5.**
   Evidencia: `n1.py`. Solape nariz–celular en reposo: z de 3,73 a 11,06 (x 80,95 a 81,59; 77,45 a 78,38 sobre el piso). Con esquina de radio 1 o radio trasero 1,8 arranca en 3,59 a 3,62. Entre z = 3,7 y 5 la nariz todavía está creciendo desde la pared (rampa a 38°: x = 81,58 / 81,38 / 80,99 / 80,60 a z = 3,75 / 4 / 4,5 / 5) y ya pasa el canto del celular (81,64 a esa altura). Por debajo de z = 5 queda el 12 a 14 % del contacto. En HEAD pasaba casi lo mismo (línea de contacto desde z ≈ 4,05; 3,59 con esquina de radio 1); la precarga lo adelantó 0,3 mm.
   Juicio: se acepta. Ahí el modelo del celular empieza en z = 2,9 a 3,2, así que el apoyo arranca 0,5 a 0,8 mm por detrás del canto delantero, sobre el costado de la esquina, con menos de 1 N en ese tramo. No tapa pantalla ni botones. Lo que no se puede medir acá es dónde termina el vidrio en esa esquina del teléfono real.
   Arreglo: en la spec, dejar la 37 en "z ≥ 3,5". Si se prefiere cumplir el 5 literal, `nose_z` de 5,0 a 6,3 en el próximo cambio del modelo: se pierden 1,3 de los 7,3 mm de apoyo. No justifica otra vuelta.

2. **minor — Sacar el celular puede pedir hasta 17–19 N si todas las tolerancias caen del lado apretado; la spec acepta 5 a 15.**
   Evidencia: cálculo propio. Todo apretado, la nariz tiene que abrir 1,3 mm, el celular se corre 0,18 hasta la pared derecha y quedan 9,6 N laterales en la nariz: 13,2 N de tirón con roce 0,2 y 16,8 con 0,3. Con el brazo del FEM, 14,6 a 18,7. En nominal son 9 a 13 N.
   Juicio: se acepta. Es el caso extremo de cuatro tolerancias a la vez, la deformación es 0,08 % (límite 0,3 %) y la spec prefiere el lado apretado, que se corrige lijando.
   Arreglo: ninguno en el modelo. Si cuesta sacarlo, abrir la punta del brazo con el pulgar; si molesta, lijar la cara de abajo de la nariz.

3. **minor — Carga de la nariz en reposo de 5,8 a 6,2 N en ese mismo caso extremo; la spec dice 5.**
   Evidencia: equilibrio de tres contactos con las flexibilidades medidas. La zona izquierda se despega y la nariz toma todo: 5,8 N (6,2 con el FEM). Son 1,3 MPa en la raíz del brazo, contra "unos 2 MPa" de la spec. En nominal la nariz queda en 0 N (spec: 0 a 2).
   Juicio: se acepta. La diferencia es menor que la incertidumbre del módulo del PLA impreso, y si la precarga se relaja el encastre sigue reteniendo por forma.
   Arreglo: ninguno.

4. **minor — La precarga de la nariz no alcanza a cargar en nominal, y con una esquina filosa despega la zona izquierda.**
   Evidencia: con 2,3 N en las zonas el brazo izquierdo se abre 0,24 mm a la altura de la nariz y el celular se corre 0,08 hacia la derecha; los 0,10 de `nose_grip` no lo cubren y la nariz queda a 0,22 mm de la esquina: el celular sube 0,32 mm antes de que retenga (HEAD: 0,31; con esquina de radio 3, 1,0 mm contra 1,15). Para moverlo hay que vencer el peso y el roce de las zonas, unos 4 a 5 N. Con esquina de radio 1 la nariz carga 3,1 N, la zona izquierda se despega 0,24 mm y arriba a la izquierda quedan 0,29 mm adelante/atrás (límite de la dimensión 10: 0,3).
   Arreglo: ninguno ahora; los dos casos cumplen la spec. Si al usarlo se nota, se ajusta `nose_grip` con el radio real de la esquina medido.

5. **minor — Con el cable más grueso admitido, el margen bajo el borde es de 1,0 mm justo en los valles.**
   Evidencia: `c1.py`, cortes en x = −59,95 y 77,75: 1,05 y 0,98 mm; con la ranura impresa 0,1 más angosta, 0,44 a 0,52. No se contó el aprieto de la funda, que lo hunde unos 0,8 mm más. Con el cable estimado (3,7 a 4,1) el margen es de 3,9 a 6,8 mm.
   Arreglo (opcional): `chan_depth` = 13,0; `chan_depth=14` construye. No hace falta para imprimir.

6. **minor — Quedan números de construcción fuera de `PARAMS`.**
   Evidencia en `model.py`: `wall + 2` y `wall + 3` (nariz y chaflán), `chan_depth + 4`, `ext = 3.0`, `over = 0.5`, `z_end = 60.0`, `seat + 15`. Son solapes y largos de corte; ninguno es una medida de la spec.
   Arreglo: nombrarlos cuando se toque el modelo.

7. **minor — Siguen abiertos, sin cambio, los hallazgos 4 y 8 de la revisión anterior.**
   El asiento en cuña cede ante un apretón firme en el borde inferior (es el concepto aprobado; asentar empujando hacia abajo). El hueco de 164,0 deja 0,3 mm por lado con un taller sin calibrar; ahora una contracción cae del lado apretado, que entra a mano (5,5 N por lado en el peor caso).
   Arreglo: sin pieza de prueba; compensar la contracción XY en el slicer con la medida de la v2 impresa.

### Ajustes de impresión recomendados

Los define el print-engineer; estos son los puntos de partida.

- **Orientación:** la del modelo, pantalla contra la cama. Sin soportes y sin borde (3864 mm² de contacto). Cama limpia a 60 °C; que no se levanten las puntas, porque los labios son la referencia del celular.
- **Capa:** 0,20 mm (los labios de 2,4 son 12 capas justas) o 0,16. Primera capa de 0,20.
- **Macizo abajo:** 6 capas de piso y 6 de techo a 0,20, para que labios y franja (2,4 mm) queden 100 % llenos.
- **Paredes:** 5 o más. Relleno 25 % giroide.
- **Orden y velocidad:** interior antes que exterior; pared exterior a 50–80 mm/s constante; reducción en voladizos activada (≈ 50 / 30 / 15–20 mm/s a 25 / 50 / 75 %).
- **Refrigeración:** 100 % desde la capa 3 y en voladizos; tiempo mínimo por capa ≥ 8 s. La rampa del asiento, los apoyos y las zonas de contacto son voladizos de 40°.
- **Costura:** en las aristas exteriores traseras. Nunca en labios, rampa del asiento, zonas de contacto, nariz, canal ni flancos de la cola.
- **Dimensiones:** compensación de pata de elefante 0,10 a 0,15 mm. Contracción XY según la medida de la v2 impresa (hueco nominal 164,2 en aquella).
- **Hilos:** filamento seco y temperatura en la parte baja del rango; el canal es una ranura de 3 a 5 mm y ahora 12 mm de honda.
- **Perno:** no se reimprime.
- **Al terminar:** probar la cola en el soporte y repasar su cresta trasera. Meter el celular empujando hacia abajo hasta el clic. Si entra duro, lijar solo las dos zonas de contacto (izquierda a 68–75 mm del piso, derecha a 50–56 mm, sobre la rampa trasera). Si cuesta sacarlo, lijar la cara de abajo de la nariz. Meter el cable con el pulgar, cresta por cresta, desde el lado de afuera.
