# Complejidad temporal, espacio y costo total

El análisis usa `n` para transacciones almacenadas, `r` para resultados de fechas, `h` para movimientos de una cuenta, `s` para coincidencias de estado y `k` para el valor de Top K. Los costos hash son esperados bajo distribución razonable; con muchas colisiones pueden llegar a O(n). Las expresiones Big O describen crecimiento y no son tiempos medidos.

## Costos de los candidatos de las seis operaciones

| Operación y candidato | Tiempo de consulta | Espacio adicional | Costo al mantener datos |
|---|---|---|---|
| Buscar ID: tabla hash | O(1) esperado; O(n) peor | O(n) por el índice | inserción/borrado esperan O(1) para esa tabla |
| Buscar ID: recorrido | O(n) | O(1), sin índice | no agrega trabajo de índice en insertar/borrar |
| Fechas: AVL | O(log n+r) | O(r) de salida; árbol O(n) | insertar/borrar O(log n) |
| Fechas: lista ordenada + `bisect` | O(log n+r) | O(r) de salida; lista/claves O(n) | mantener el orden puede desplazar O(n) referencias |
| Top K: `heapq.nsmallest` | O(n log k), 0<k<n; para k>=n usa orden completo O(n log n) | O(k) si k<n; O(n) cuando k>=n | sin índice persistente |
| Top K: `sorted` completo | O(n log n) | O(n) para copia y resultado | sin índice persistente |
| Historial: índice cuenta->IDs | O(1+h log h), porque ordena los h resultados | O(n) IDs en el índice; O(h) salida | insertar/borrar actualiza dos cuentas, O(1) esperado |
| Historial: recorrido | O(n+h log h) | O(h) salida | no mantiene índice |
| Borrar: hash ID/posición y limpieza de índices | O(log n) por el AVL, con búsquedas hash esperadas O(1) | índices compartidos O(n); trabajo temporal O(1) | retira el ID de cada índice; mover la última fila cuesta O(1) |
| Borrar: recorrido y compactación de lista | O(n) | O(1) adicional | no mantiene hash ID/posición; remover de lista cuesta O(n) |
| Estado: índice estado->IDs | O(s log s) al ordenar las coincidencias | O(n) IDs, compartidos por estado | insertar/borrar/cambiar estado actualiza sets, O(1) esperado |
| Estado: recorrido | O(n+s log s) | O(s) salida | no mantiene índice de estado |

Los costos del motor completo incluyen las operaciones de escritura:

| Operación de escritura del motor indexado | Tiempo | Espacio/cambio |
|---|---|---|
| `insert` | O(log n) esperado: varias consultas hash y una inserción AVL; peor O(n) si las tablas hash colisionan | agrega un registro y referencias en ID, posición, fecha, cuentas y estado; el almacenamiento total de índices es O(n) |
| `delete` | O(log n) por AVL y hash esperado para los demás índices | retira las mismas referencias; si no borra el último elemento, mueve ese registro a la posición libre y actualiza su posición |
| `update_status` | O(1) esperado | reemplaza el registro y mueve un ID entre dos sets de estado |

Una búsqueda, historia o filtro implementado por recorrido ahorra un índice dedicado. Sin embargo, si otra operación del motor sigue utilizando el mismo índice, ese índice no desaparece y su costo de mantenimiento no se puede volver a descontar. En las comparaciones siguientes se muestra el costo marginal del candidato y después el promedio del motor integrado, para evitar contar dos veces la misma actualización.

## Promedio ponderado de cada escenario

Sea `B` buscar ID, `R` consultar fechas, `K` Top K, `H` historial, `S` filtrar estado, `D` borrar e `I` insertar. `T_x` es el tiempo de la operación `x` para la elección concreta de candidatos. Los coeficientes vienen de las mezclas declaradas en `docs/candidatos_y_escenarios.md`.

| Escenario y cantidad | Costo temporal esperado por operación de la mezcla |
|---|---|
| Consulta intensiva, n=10.000 | `C_Q = .25T_B + .15T_R + .10T_K + .20T_H + .15T_S + .05T_D + .10T_I` |
| Operación activa, n=100.000 | `C_A = .05T_B + .05T_R + .02T_K + .05T_H + .03T_S + .35T_D + .45T_I` |
| Análisis por lotes, n=1.000.000 | `C_L = .10T_B + .25T_R + .30T_K + .10T_H + .15T_S + .02T_D + .08T_I` |

Los coeficientes representan proporciones y no multiplicadores de segundos reales. Para obtener la cota de un escenario se sustituye cada `T_x` por la complejidad del candidato elegido en la tabla anterior. Como referencia, el motor completamente indexado usa `T_B=O(1)` esperado, `T_R=O(log n+r)`, `T_K=O(n log k)` para k<n, `T_H=O(1+h log h)`, `T_S=O(s log s)`, `T_D=O(log n)` y `T_I=O(log n)` esperado. La parte de escrituras ya aparece en `T_D` y `T_I`; su efecto sobre cada estructura está descrito en la tabla de mantenimiento.

La consulta por fecha produce un número variable `r` y el historial `h`; la selección de Top K depende de `k`; el filtro depende de `s`. Por eso no es correcto sustituir esas variables por una constante o presentar la suma como un tiempo numérico. El costo extra persistente del motor indexado es O(n) para sus tablas hash y árbol AVL, además de la lista base. El motor lento usa solo la lista base O(n), y sus consultas por recorrido no tienen índices persistentes.

## Comparación ponderada de cada pareja en los tres escenarios

En cada fila, las expresiones son el aporte marginal de la operación candidata al término ponderado del escenario. Para las estructuras de consulta el término se multiplica por la frecuencia de consulta. Cuando la estructura persiste, también debe considerarse su parte de `T_I` y `T_D`, ya incluida una sola vez en el promedio total. Los nombres de candidatos y supuestos de uso están en `docs/candidatos_y_escenarios.md`.

### Consulta intensiva, 10.000 transacciones

| Operación | Aporte con candidato A | Aporte con candidato B | Comparación de tiempo, espacio y escritura |
|---|---|---|---|
| Buscar ID (25%) | `.25 O(1)` hash | `.25 O(n)` recorrido | Hash reduce el tiempo total de búsqueda; recorrido ahorra O(n) de índice. |
| Fechas (15%), insertar 10%, borrar 5% | `.15 O(log n+r)` AVL; escrituras de ese índice O(log n) | `.15 O(log n+r)` arreglo; cada inserción/borrado puede ser O(n) | El arreglo tuvo menores tiempos de consulta en el CSV y usa menos espacio por elemento; AVL reduce desplazamientos si las escrituras son intercaladas. |
| Top K (10%) | `.10 O(n log 10)`, O(10) temporal, si K=10 | `.10 O(n log n)`, O(n) | Heap gana tiempo y espacio con K pequeño. Si se solicita todo el orden, `sorted` puede ganar tiempo y entrega la secuencia completa. |
| Historial (20%) | `.20 O(1+h log h)` indexado | `.20 O(n+h log h)` recorrido | Índice gana tiempo por frecuencia; recorrido gana espacio O(n) de índice. |
| Borrar (5%) | `.05 O(log n)` AVL + hash esperado | `.05 O(n)` recorrido | Índice gana tiempo; recorrido evita el índice ID/posición si la memoria adicional pesa más. |
| Estado (15%) | `.15 O(s log s)` indexado | `.15 O(n+s log s)` recorrido | Índice reduce el tiempo de filtros repetidos; recorrido ahorra el índice de estados y sus actualizaciones. |

El costo temporal total de referencia es `C_Q`. Este escenario consulta mucho un lote residente, por eso acepta O(n) de índices para acelerar ID, historial y estado. La tabla ordenada puede ahorrar memoria y, en las mediciones de consulta, fue más rápida; si las inserciones pasan a ser frecuentes, el término de escrituras favorece al AVL.

### Operación activa, 100.000 transacciones

| Operación | Aporte con candidato A | Aporte con candidato B | Comparación de tiempo, espacio y escritura |
|---|---|---|---|
| Buscar ID (5%) | `.05 O(1)` hash | `.05 O(n)` recorrido | Hash ahorra tiempo; recorrido conserva la ventaja de no usar O(n) de índice. |
| Fechas (5%), insertar 45%, borrar 35% | `.05 O(log n+r)` AVL; escrituras O(log n) | `.05 O(log n+r)` arreglo; escrituras O(n) por desplazamientos | AVL gana en tiempo total cuando las inserciones y borrados llegan mezclados con las consultas; arreglo ahorra memoria. |
| Top K (2%) | `.02 O(n log k)`, O(k), si K pequeño | `.02 O(n log n)`, O(n) | Heap resulta adecuado si se pide un grupo pequeño; si pocas solicitudes requieren ranking amplio, ordenar todos puede ganar en tiempo y permite reusar ese orden. |
| Historial (5%) | `.05 O(1+h log h)` indexado más actualizaciones esperadas O(1) al escribir | `.05 O(n+h log h)` recorrido | El índice responde rápido; el recorrido evita tanto su espacio O(n) como sus actualizaciones en una carga dominada por escrituras. |
| Borrar (35%) | `.35 O(log n)` AVL + hash esperado | `.35 O(n)` recorrido | La búsqueda indexada gana tiempo total claramente con 35% de borrados; el recorrido solo gana espacio. |
| Estado (3%) | `.03 O(s log s)` y actualización de set en escritura | `.03 O(n+s log s)` sin índice | Recorrido ahorra espacio y mantenimiento porque se filtra poco; el índice sería útil si esa proporción aumentara. |

El costo total es `C_A`. Las escrituras suman 80% de las operaciones, así que el costo de mantener ordenado un arreglo puede superar su ventaja observada en consultas. Una política con menos índices ahorra espacio, pero paga recorridos lineales en los borrados frecuentes. La mezcla justifica mantener el índice ID y el AVL para tiempo, mientras historia y estado son los primeros índices que se podrían retirar si la memoria fuera más importante que esas consultas.

### Análisis por lotes, 1.000.000 de transacciones

| Operación | Aporte con candidato A | Aporte con candidato B | Comparación de tiempo, espacio y escritura |
|---|---|---|---|
| Buscar ID (10%) | `.10 O(1)` hash | `.10 O(n)` recorrido | Hash gana tiempo sobre una colección grande; recorrido gana espacio si el millón debe mantenerse con la menor memoria adicional. |
| Fechas (25%), insertar 8%, borrar 2% | `.25 O(log n+r)` AVL; cambios O(log n) | `.25 O(log n+r)` arreglo; cambios O(n) | El arreglo gana en las consultas aisladas medidas y tiene menores constantes de almacenamiento; AVL gana si las escrituras intercaladas pasan a ser prioridad. |
| Top K (30%) | `.30 O(n log k)`, O(k) cuando K es pequeño | `.30 O(n log n)`, O(n) | Para K=10 ganó heap; para K=n/2 `sorted` ganó tiempo en los datos medidos. El perfil del 30% debe indicar qué K se solicita; si mitad son pequeños y mitad amplios, ambos candidatos tienen uso. |
| Historial (10%) | `.10 O(1+h log h)` indexado | `.10 O(n+h log h)` recorrido | Índice reduce recorridos repetidos en n grande; recorrido evita O(n) memoria si el límite de memoria prevalece. |
| Borrar (2%) | `.02 O(log n)` AVL + hash esperado | `.02 O(n)` recorrido | Índice evita barrer el millón; recorrido puede ganar espacio porque el borrado es poco frecuente. |
| Estado (15%) | `.15 O(s log s)` indexado | `.15 O(n+s log s)` recorrido | Índice gana tiempo con muchas consultas sobre un millón; recorrido conserva O(1) de espacio adicional. |

El costo total es `C_L`. El bajo porcentaje de escrituras hace razonables el arreglo ordenado y el ordenamiento completo cuando se consulta un rango ya cargado o se solicita un K amplio. Si los datos cambian entre consultas, esos costos de mantenimiento deben volver a incluirse; las mediciones existentes no midieron esa secuencia de actualizaciones.

## Alcance de la comparación

Las ecuaciones comparan mezclas y complejidades, no predicen segundos. Las únicas cifras de tiempo son las medianas del CSV, que compara consultas aisladas de fecha y Top K. En todas las alternativas, una reducción de espacio de índice puede ser una ventaja por sí misma, como permite el criterio del curso. El diseño integrado escoge varias estructuras a la vez; cada inserción y borrado actualiza una sola vez cada índice compartido, no una vez por operación que lo consulta.
