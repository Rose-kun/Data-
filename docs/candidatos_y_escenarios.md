# Candidatos y escenarios

El PDF pide de seis a ocho operaciones calificables y que cada alternativa tenga una ventaja razonable por tiempo total o por espacio. Se analizan seis operaciones. Las complejidades son teóricas salvo las comparaciones de rango de fechas y Top K, que también se midieron con los candidatos indicados en la sección experimental.

## Operaciones y dos alternativas por operación

| Operación | Candidato A | Candidato B | Ventaja de cada alternativa |
|---|---|---|---|
| Buscar ID | Tabla hash ID->registro: O(1) esperado, O(n) peor por colisiones; espacio O(n). | Recorrido de la lista: O(n); sin índice adicional. | La tabla hash reduce el tiempo de las búsquedas repetidas. El recorrido ahorra el índice y gana en espacio cuando la memoria importa y las búsquedas son poco frecuentes. |
| Rango de fechas | AVL por `(timestamp, ID)`: consulta O(log n+r), inserción/borrado O(log n); índice O(n). | Lista ordenada más `bisect`: consulta O(log n+r), pero insertar o borrar puede desplazar O(n) referencias. | AVL gana tiempo en cargas con cambios frecuentes. La lista ordenada gana espacio por sus menores costos por elemento y, en conjuntos casi estáticos, puede ganar tiempo de consulta por las constantes medidas. |
| Top K por monto | `heapq.nsmallest`: O(n log k) y O(k) espacio si 0<k<n; si k>=n ordena todo. | `sorted`: O(n log n), salida y copia O(n). | La selección heap gana tiempo y espacio si K es pequeño. Ordenar todo puede ganar en tiempo cuando K es una parte grande de n y entrega toda la secuencia ordenada. |
| Historial de cuenta | Índice hash cuenta->IDs: O(1+h log h) para buscar y ordenar h resultados; espacio de índice O(n). | Recorrido de todas las transacciones y orden local: O(n+h log h); sin índice persistente. | El índice gana tiempo cuando se consultan historiales a menudo. El recorrido gana espacio y ahorra cambios al insertar o borrar, opción razonable en una carga de escritura con pocos historiales. |
| Borrar ID | Hash ID->posición, mover la última fila y limpiar los índices: O(log n) por el AVL, con las demás búsquedas hash esperadas O(1). | Buscar y borrar de una lista: O(n), sin índices de ID/posición. | El candidato indexado gana tiempo cuando los borrados son frecuentes. El recorrido gana espacio en una colección pequeña o cuando casi no se borra. |
| Filtrar por estado | Índice hash estado->IDs: O(s log s) para ordenar s resultados; espacio O(n). | Recorrido de la lista: O(n+s log s), sin índice. | El índice gana tiempo con consultas de estado repetidas. El recorrido gana espacio y reduce el trabajo de actualización cuando las consultas son raras frente a las escrituras. |

`n` es el número total de transacciones; `r` es el número devuelto por rango de fecha; `h` son los movimientos de una cuenta; `s` son las transacciones del estado consultado; `k` es K. Las búsquedas hash son esperadas porque una distribución desfavorable puede producir colisiones. Los candidatos de historial, borrado y estado comparten índices con otras operaciones dentro del motor completo; por eso su costo de mantenimiento no se puede asignar como si fueran motores independientes.

## Escenarios con cantidades concretas

Los tres conjuntos usan el generador `generate_scenario()` de `src/nexus/scenarios.py`; las cantidades forman parte de `SCENARIO_SIZES`. El generador produce ID consecutivos, mil cuentas sintéticas, origen y destino distintos, marcas de tiempo uniformes en un intervalo de 100 millones de segundos, montos uniformes en centavos entre 0,01 y 99.999,99, tres estados equiprobables y prioridad uniforme de 0 a 9. Los experimentos construyen hasta un millón de registros con el mismo generador. Las mezclas siguientes describen frecuencia de operaciones, no una medición temporal.

| Escenario | Cantidad residente | Mezcla de operaciones (100%) | Situación representada |
|---|---:|---|---|
| Consulta intensiva | 10.000 | 25% buscar ID, 15% rango, 10% Top K, 20% historial, 15% estado, 5% borrar, 10% insertar | Lote cargado y luego consultado con frecuencia; historiales y estados se revisan durante la conciliación. |
| Operación activa | 100.000 | 5% buscar ID, 5% rango, 2% Top K, 5% historial, 3% estado, 35% borrar, 45% insertar | Ventana de ingestión y expiración. La mitad de los borrados puede apuntar a IDs inexistentes para representar eventos repetidos o ya expirados. |
| Análisis por lotes | 1.000.000 | 10% buscar ID, 25% rango, 30% Top K, 10% historial, 15% estado, 2% borrar, 8% insertar | Conjunto grande con cambios menos frecuentes; se hacen rangos estrechos y amplios y Top K pequeño o cercano a n/2. |

Las distribuciones de cuentas, fechas, montos y estados son las mismas en los tres conjuntos; lo que cambia es la cantidad y la mezcla de operaciones. Esto permite atribuir las diferencias al tamaño y al uso, no a que un escenario tenga claves artificialmente más favorables. La generación de las transacciones está cubierta por una comprobación de conteo para los tres tamaños.

## Relación entre candidatos y escenarios

La tabla indica qué alternativa obtiene ventaja por **tiempo** o por **espacio** en cada escenario. La ventaja de espacio se refiere al índice adicional persistente; no significa que la lista de datos base desaparezca. El costo temporal del conjunto se obtiene con las mezclas de cada fila y las expresiones de `docs/complejidad.md`.

| Operación | Consulta intensiva, 10.000 | Operación activa, 100.000 | Análisis por lotes, 1.000.000 |
|---|---|---|---|
| Buscar ID | Hash gana por tiempo con 25% de búsquedas; recorrido gana por espacio. | Hash reduce el costo de 5% de búsquedas; recorrido aún usa menos espacio en este conjunto mayor. | Hash reduce 10% de búsquedas sobre un millón; recorrido ahorra O(n) de índice si la memoria es la limitación. |
| Rango | La lista ordenada gana espacio y puede ganar consulta tras carga inicial; AVL ahorra desplazamientos si siguen entrando datos. | AVL gana tiempo total de mantenimiento con 45% de inserciones y 35% de borrados; lista evita el nodo AVL y gana espacio. | La lista gana en las consultas aisladas medidas y usa menos espacio; AVL gana si los 8% de inserciones llegan intercaladas y se prioriza su O(log n) frente a desplazar O(n). |
| Top K | Para K=10, heap gana por tiempo y espacio; coincide con la medición de K pequeño. | Heap es adecuado para las pocas solicitudes con K pequeño; si se pide un ranking amplio, ordenar todo puede aprovecharse. | Con K=n/2, el orden completo ganó en las mediciones; con K pequeño, heap fue más rápido. La decisión depende de cuál de esos dos usos componga el 30%. |
| Historial | El índice gana por tiempo ante 20% de consultas repetidas; recorrido ahorra memoria. | El recorrido gana espacio y evita actualizar el índice en el escenario con 5% de historiales y muchas escrituras. | El índice puede ganar tiempo si se consultan muchas cuentas; recorrido ahorra O(n) memoria persistente si la prioridad es guardar el millón de filas con menor espacio adicional. |
| Borrar ID | Hash y posición ahorran recorridos para el 5% de borrados; lista gana espacio. | Hash y posición ganan tiempo con 35% de borrados; lista ahorra los índices, pero paga O(n) por cada borrado. | Hash y posición reducen el costo de los borrados aunque solo sean 2%; lista gana espacio si ese costo temporal es aceptable. |
| Filtrar estado | Índice gana tiempo con 15% de consultas; recorrido gana espacio. | Recorrido gana espacio y evita mantener el índice cuando solo 3% son consultas de estado y casi todo son escrituras. | Índice gana tiempo con 15% de consultas sobre una colección grande; recorrido evita O(n) memoria adicional cuando el espacio manda. |

Estos escenarios muestran ventajas de ambos lados, pero no son una prueba de que cada índice deba retirarse del motor final. En el diseño elegido, la tabla hash de ID también sirve para borrar; el AVL sirve para rangos y actualiza al insertar o borrar; los índices de cuenta y estado se mantienen junto con esos cambios. La suma ponderada debe contar ese trabajo compartido. El benchmark mide consultas aisladas, no la inserción intercalada; por eso las ventajas de escritura de AVL y los ahorros de índices de los recorridos se justifican con análisis asintótico, no con tiempos inventados.
