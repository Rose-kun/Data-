# Preparación para la defensa

## Decisión de diseño: rango de fechas

Se compararon dos candidatos: un árbol AVL ordenado por `(timestamp, ID)` y una lista de claves ordenadas que se consulta con `bisect`. Para una consulta ya preparada ambos localizan el inicio en O(log n) y recorren los `r` resultados en O(r). En los datos medidos, el arreglo ordenado respondió más rápido a las consultas aisladas. El AVL conviene cuando se intercalan muchas inserciones o eliminaciones, porque actualiza en O(log n); el arreglo puede desplazar O(n) claves. La elección depende de si predominan consultas sobre un conjunto estable o modificaciones continuas.

## Propiedades de las estructuras propias

- **Tabla hash encadenada:** cada clave aparece una sola vez y está en el bucket calculado por la función hash; el contador coincide con la cantidad de pares almacenados. Al superar el factor de carga de 0,75, la tabla crece y redistribuye las claves.
- **Árbol AVL:** las claves respetan el orden de búsqueda y, en cada nodo, la diferencia entre alturas de los subárboles izquierdo y derecho no supera uno. Las rotaciones restauran el balance después de insertar o borrar.

## Una prueba difícil

La prueba diferencial aplica 10.000 operaciones reproducibles a `TransactionEngine` y `SlowTransactionEngine`, que usa recorridos de lista. Después de cada operación compara resultados, excepciones, contenido y cantidad de registros; también comprueba los índices del motor rápido. Que no aparezcan diferencias respalda que ambas implementaciones coinciden en esa secuencia y semilla. No demuestra que coincidan para toda secuencia posible.

## Complejidad de una operación

Buscar por ID en la tabla hash cuesta O(1) esperado y O(n) en el peor caso de colisiones. La tabla ocupa O(n) espacio adicional. El recorrido de referencia cuesta O(n) tiempo y O(1) espacio auxiliar. En el motor completo, la tabla se mantiene durante inserciones y borrados, así que ese costo forma parte del costo de escritura.

## Medición real

En el CSV de mediciones, con un millón de registros y K=10, la mediana de `heapq.nsmallest` fue 0,301790 s y la de ordenar todo fue 3,918563 s. En esa configuración el heap necesitó menos tiempo y su espacio temporal teórico es O(K), frente a O(n) para ordenar la colección. Son mediciones de esa máquina, ejecución y consulta; no son una garantía para otro equipo ni una medida de inserciones, borrados o memoria física.

## Qué no demuestran las pruebas ni las mediciones

Las pruebas son finitas y deterministas; no prueban formalmente la ausencia de errores ni cubren todas las entradas. Las mediciones no convierten Big O en segundos universales, no estiman el costo de mantener todos los índices durante una carga mixta y no prueban rendimiento de un sistema financiero real. El proyecto utiliza transacciones sintéticas en memoria y no implementa persistencia, concurrencia ni transferencias reales.
