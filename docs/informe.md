# Nexus Transaction Engine

## 1. Descripción de la aplicación

Nexus Transaction Engine es un motor en memoria para registrar y consultar transacciones sintéticas entre cuentas. Su usuario previsto es un estudiante o docente de estructuras de datos que quiera ejecutar operaciones conocidas y comparar sus costos. Por ejemplo, puede cargar un conjunto sintético y observar cómo cambia una consulta al usar una lista, una tabla hash o un árbol. El programa no transfiere dinero ni usa información de clientes reales.

## 2. Alcance y limitaciones

El trabajo se concentra en el almacenamiento temporal de registros, sus índices, las operaciones de consulta y el análisis de algoritmos. Incluye una demostración breve por consola. No incluye una aplicación visual, persistencia en disco, concurrencia, API ni conexión bancaria. Por tanto, no está pensado para procesar operaciones financieras reales.

## 3. Modelo de datos

Cada `Transaction` es un registro inmutable con ID, cuenta de origen, cuenta de destino, monto, marca de tiempo, estado y prioridad. Los ID, cuentas y marcas de tiempo son enteros no negativos. Una cuenta se considera válida si su ID cumple esa regla; no se mantiene un catálogo separado de cuentas. El origen y destino deben ser distintos.

El monto se guarda como `Decimal` y debe ser finito y positivo. Así se evitan los errores de redondeo binario propios de los números de punto flotante. La prioridad va de 0 a 9. Los únicos estados permitidos son `pending`, `approved` y `rejected`. El programa informa los tipos incorrectos con `TypeError` y los valores fuera de las reglas con `ValueError`.

## 4. Operaciones y casos borde

El proyecto analiza seis operaciones: buscar una transacción por ID, consultar un rango de fechas, obtener las K transacciones de mayor monto, consultar el historial de una cuenta, eliminar por ID y filtrar por estado.

La búsqueda devuelve el registro o `None`. El borrado devuelve `False` si el ID no existe y `True` si lo elimina. El rango incluye ambos extremos y ordena por fecha e ID; un rango invertido o sin resultados devuelve una lista vacía. Top K ordena el monto de mayor a menor y usa el ID ascendente para desempatar. Si K es cero o el motor está vacío, devuelve una lista vacía; si K supera la cantidad de registros, devuelve todos. El historial se ordena por fecha e ID y el filtro de estado por ID. Una consulta sin coincidencias devuelve una lista vacía.

También se implementan `insert` y `update_status`. `insert` recibe una transacción completa, devuelve el registro insertado y actualiza la lista y sus índices. En un motor vacío acepta la primera transacción; si el ID ya existe, lanza `ValueError` y no cambia los datos. Un objeto que no es `Transaction` produce `TypeError`; campos incompletos o tipos incorrectos se rechazan durante la validación del modelo.

`update_status` recibe un ID no negativo y un estado válido. Devuelve `True` si el ID existe y `False` si no existe, incluso con el motor vacío. Si el estado cambia, actualiza el registro y su índice; si ya coincide, devuelve `True` sin modificarlo. Un ID de tipo incorrecto produce `TypeError`, uno negativo `ValueError`, y un estado inválido produce `ValueError` antes de buscar el ID. El contrato completo de las operaciones está en `docs/operaciones.md`.

## 5. Candidatos y razones para compararlos

Se comparan dos alternativas para cada operación. En cada pareja, el candidato indexado reduce tiempo de consulta; el recorrido evita memoria persistente adicional. La conclusión cambia con la mezcla y el tamaño del conjunto:

- **Buscar ID:** la tabla hash cuesta O(1) esperado y usa O(n) memoria; el recorrido cuesta O(n) y usa O(1) espacio auxiliar. La hash es razonable en consulta intensiva (25% de operaciones) y lote grande (10%); el recorrido gana por espacio si hay pocas búsquedas y la memoria es prioritaria.
- **Rango de fechas:** AVL y arreglo ordenado consultan en O(log n+r). El arreglo obtuvo menor tiempo en las consultas aisladas medidas y ocupa menos espacio por clave que los nodos AVL; gana en lotes casi estáticos. El AVL mantiene inserciones y borrados en O(log n), por lo que es preferible en operación activa, donde suman 80% de la mezcla; el arreglo puede desplazar O(n) elementos.
- **Top K:** `heapq.nsmallest` cuesta O(n log k) y usa O(k) espacio para k pequeño; `sorted` cuesta O(n log n) y crea un resultado de O(n). El heap conviene para K=10; el ordenamiento completo ganó en la medición con K=n/2. La consulta intensiva incluye solicitudes pequeñas; en lotes, el resultado depende de qué fracción del 30% de consultas pida K amplio.
- **Historial de cuenta:** el índice cuenta->IDs evita recorrer n filas y cuesta O(1+h log h), con O(n) IDs mantenidos; el recorrido cuesta O(n+h log h), sin índice. El índice conviene cuando el historial es frecuente, como el 20% de consulta intensiva; en operación activa, con 5% de historiales y 80% de escrituras, el recorrido ahorra memoria y mantenimiento.
- **Borrar ID:** hash de ID/posición más limpieza de índices evita buscar en toda la lista; el candidato requiere memoria compartida O(n). El recorrido requiere O(n), pero no mantiene ese índice dedicado. La búsqueda indexada tiene mayor beneficio temporal con 35% de borrados en operación activa; el recorrido puede ganar por espacio cuando el borrado es raro y la colección pequeña.
- **Filtrar estado:** el índice estado->IDs ordena solo las s coincidencias, con memoria O(n); el recorrido revisa n filas y no mantiene un índice. El índice favorece el 15% de consultas de estado en lotes; en operación activa el filtro es 3%, por lo que el recorrido ahorra espacio y trabajo de actualización.

Estas son comparaciones de candidatos aislados y de su contribución marginal. En el motor completo varios comparten índices, así que cada inserción o borrado los actualiza una sola vez. `docs/candidatos_y_escenarios.md` y `docs/complejidad.md` detallan las hipótesis, los costos ponderados por mezcla y la comparación espacial; las mediciones reales se limitaron a fechas y Top K.

## 6. Escenarios de uso

Se plantearon tres situaciones con tamaños concretos. La consulta intensiva usa 10.000 transacciones y su mezcla es 25% búsqueda por ID, 15% rango, 10% Top K, 20% historial, 15% estado, 5% borrado y 10% inserción. La operación activa usa 100.000 transacciones: 5% búsqueda, 5% rango, 2% Top K, 5% historial, 3% estado, 35% borrado y 45% inserción. El análisis por lotes usa 1.000.000 de transacciones: 10% búsqueda, 25% rango, 30% Top K, 10% historial, 15% estado, 2% borrado y 8% inserción. Cada mezcla suma 100%.

El generador `generate_scenario()` produce cada tamaño con la semilla indicada. Usa mil cuentas, fechas uniformes en un intervalo de 100 millones de segundos, montos uniformes en centavos y tres estados equiprobables. Los escenarios representan conciliación frecuente, recambio de registros y análisis periódico. Sus mezclas, distribuciones y razones están en `docs/candidatos_y_escenarios.md`.

## 7. Análisis de complejidad temporal y espacial

En esta sección, n representa el número de transacciones, r los resultados de una consulta de fechas, h los movimientos de una cuenta, s los registros de un estado y k el valor de K. La búsqueda hash tiene costo esperado O(1), pero puede llegar a O(n) si muchas claves colisionan. Una búsqueda lineal cuesta O(n). El rango AVL cuesta O(log n + r); la lista ordenada tiene el mismo costo de consulta, aunque insertar en ella puede requerir O(n) desplazamientos.

`heapq.nsmallest` selecciona Top K en O(n log k) cuando 0 < k < n y utiliza O(k) espacio adicional. Cuando K se aproxima a n, la selección puede costar casi tanto como ordenar todos; el candidato de ordenamiento completo cuesta O(n log n) y usa O(n) espacio para crear el resultado. En el motor lento Top K usa ordenamiento completo.

El historial con índice cuesta O(1 + h log h), pues localiza los movimientos y luego los ordena. Sin el índice, se recorren n transacciones. El filtro por estado indexado ordena s resultados, mientras que el recorrido revisa n registros. El borrado indexado cuesta O(log n) por la actualización del AVL, además de las búsquedas hash esperadas; borrarlo desde una lista simple cuesta O(n). La tabla hash y los índices secundarios agregan O(n) memoria. Las cotas por operación y las ecuaciones de costo ponderado de cada escenario aparecen en `docs/complejidad.md`. Al ponderar cada término, consulta intensiva da más peso a búsqueda, historial y estado; operación activa carga principalmente inserciones y borrados; análisis por lotes enfatiza rango y Top K. La huella persistente indexada es O(n) además de la lista base; el motor lento conserva O(n) para la lista y recorre. Estas sumas comparan crecimiento, no predicen segundos. Las mediciones de consultas no incluyen el costo de actualizar todos los índices.

## 8. Diseño y arquitectura del motor

El motor rápido usa tres tipos de estructuras. Guarda las transacciones en una lista. También usa una tabla hash para encontrarlas por ID y un árbol AVL para consultarlas por fecha. Mantiene índices adicionales por cuenta y estado. Así puede responder distintas consultas sin recorrer siempre toda la lista.

Para borrar sin desplazar todos los elementos, coloca la última transacción en el espacio que quedó libre y después quita la última posición. La tabla de posiciones se actualiza para que el ID movido siga apuntando al lugar correcto. Las respuestas públicas usan un orden definido por la operación y no dependen del orden interno de la lista. La descripción de módulos se encuentra en `docs/arquitectura.md`.

## 9. Estructuras propias e invariantes

La tabla hash usa encadenamiento: cada posición contiene una lista de pares clave y valor. Cuando la cantidad de elementos supera el 75% de la capacidad, aumenta el número de posiciones y vuelve a distribuir las claves. Su método `validate()` comprueba que cada par esté en la posición que le corresponde, que no haya claves repetidas y que el contador coincida con los elementos almacenados.

El árbol AVL mantiene las claves en orden y limita a uno la diferencia entre las alturas de los subárboles de cada nodo. Después de inserciones y borrados, las rotaciones restablecen esa propiedad. `AVLTree.validate()` revisa el orden, las alturas y el balance. Además, `TransactionEngine.check_consistency()` valida los índices hash, el AVL y las referencias de cada transacción.

## 10. Actualización y mantenimiento de las estructuras

Al insertar, el motor primero comprueba que el ID no exista. Después agrega la transacción a la lista, registra su posición y actualiza los índices de ID, fecha, cuenta y estado. Al borrar, retira esas referencias y, si hace falta, mueve el último elemento a la posición vacía. Al cambiar el estado, reemplaza el registro inmutable y mueve el ID entre los grupos de estado.

Estas estructuras adicionales aceleran algunas consultas, pero cada escritura debe mantenerlas al día y consumen memoria. Las operaciones validan sus datos antes de modificar el motor. El diseño no cubre una interrupción del proceso ni un error de memoria durante una actualización; las pruebas comprueban consistencia después de operaciones normales.

## 11. Motor lento

`SlowTransactionEngine` almacena registros en una lista y busca mediante recorridos. No comparte los índices del motor rápido. Sus operaciones devuelven los mismos resultados y aplican las mismas reglas, pero la implementación es más sencilla de revisar. Se utiliza como referencia para comparar el comportamiento del motor indexado.

## 12. Pruebas y comparación de los motores

Las pruebas cubren las dos estructuras propias, las operaciones, los valores inválidos, los casos de motor vacío, los ID repetidos y las eliminaciones inexistentes. También comprueban Top K, las invariantes del hash y del AVL, y la consistencia de los índices. La ficha para presentar una decisión, una propiedad de cada estructura y los límites de la evidencia está en `docs/preparacion_defensa.md`.

Para comparar los motores, se generaron 10.000 operaciones reproducibles con semilla 1640 y se ejecutó la misma secuencia en ambos. Después de cada operación se compararon la respuesta, las excepciones, el contenido ordenado y la cantidad de registros. También se revisó la consistencia del motor rápido. Las diez pruebas terminaron correctamente y no encontraron diferencias; una de ellas comprueba que el generador produce exactamente los tres tamaños de escenario. Este resultado corresponde a una semilla y no demuestra todos los estados posibles.

## 13. Experimentos y mediciones

Se midieron consultas de rango de fechas y Top K. Cada una compara dos candidatos, dos escenarios y cuatro tamaños: 1.000, 10.000, 100.000 y 1.000.000 registros. El CSV conserva 96 mediciones, equivalentes a 32 combinaciones con tres repeticiones cada una. Se usó `time.perf_counter()` y semilla 1640. La preparación de los datos y los índices se hizo antes de medir las consultas.

Para el rango de fechas se comparó el AVL con un arreglo ordenado cuyas claves ya estaban preparadas. Para Top K se comparó `heapq.nsmallest` con `sorted`. Antes de medir, el programa comprueba que ambos candidatos produzcan los mismos resultados. El CSV se generó con tres repeticiones por combinación. Los gráficos se regeneran desde el CSV con `python benchmarks/generate_charts.py`.

![Rango de fechas](../results/charts/date_range.svg)

![Top K](../results/charts/top_k.svg)

## 14. Interpretación de resultados

En el conjunto de 1.000.000 de registros, el rango selectivo tomó una mediana de 0,000207 segundos con el AVL y 0,000006 con el arreglo ordenado. En el rango amplio, los tiempos fueron 6,098463 y 0,066720 segundos, respectivamente. En esta ejecución el arreglo fue más rápido para ambas consultas. Aunque el árbol ofrece un costo logarítmico más la salida, recorrer sus nodos en Python tiene un costo constante alto. El AVL conserva una ventaja distinta: permite inserciones en O(log n), mientras que mantener ordenado un arreglo puede desplazar O(n) elementos. Esa actualización no se midió en esta comparación de consultas.

Para Top K con K=10 y un millón de registros, `heapq.nsmallest` tardó 0,301790 segundos y ordenar todo tardó 3,918563. Cuando K=n/2, el ordenamiento completo tardó 3,961649 segundos y `heapq.nsmallest` 9,420917. Los datos favorecen el heap cuando se necesitan pocos resultados y `sorted` cuando se solicita una parte grande. Los tiempos son medianas de tres repeticiones en un computador; pueden cambiar en otro equipo o con otra versión de Python. Estos resultados describen las consultas medidas, no el costo total de actualizar estructuras durante un uso continuo.

## 15. Herramientas y fuentes utilizadas

La fuente principal de requisitos fue el PDF de CMP3002 proporcionado para el proyecto. El código del motor, las pruebas y los scripts de medición utilizan Python 3 y su biblioteca estándar. Los gráficos SVG se generan sin dependencias externas. La copia PDF del informe se generó con Pandoc; no es necesario para ejecutar el motor.

Usé asistentes de programación con IA (Codex y Claude) como apoyo para escribir parte del código, revisar errores y mejorar la redacción de la documentación. Revisé, ejecuté y probé el resultado, y las decisiones de diseño y el análisis son míos. No consulté otras fuentes web ni usé datos personales. El profesor autorizó que realizara el proyecto de forma individual.

## 16. Limitaciones

El motor conserva los datos solo en memoria. No aborda persistencia, concurrencia, recuperación ante fallos ni reglas reales de un sistema financiero. El generador utiliza distribuciones sencillas y los experimentos estudian consultas aisladas; no miden cuánto cuesta insertar o borrar durante toda la duración de cada escenario. Las pruebas cubren muchos casos, pero solo una cantidad finita de secuencias aleatorias. Los detalles están en `docs/limitaciones.md`.

## 17. Conclusiones

El proyecto compara listas, tablas hash y árboles AVL en un motor pequeño con una versión lenta que sirve de referencia. Las pruebas no encontraron diferencias en las 10.000 operaciones ejecutadas. En las mediciones, el heap fue conveniente para K pequeño y el ordenamiento completo para K amplio. El arreglo ordenado superó al AVL en las consultas de fechas aisladas de esta ejecución, aunque tiene un costo mayor al insertar. Por eso, la elección de estructura depende de la mezcla entre consultas y modificaciones.
