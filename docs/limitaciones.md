# Limitaciones

- Todo el estado vive en memoria; no hay persistencia, concurrencia, recuperación ante fallos ni integración financiera real.
- Los sets secundarios usan contenedores de Python, mientras el hash ID y el AVL son propios. El tiempo hash depende de distribución de claves.
- Top K del motor optimizado usa `heapq.nsmallest`; el método puede cambiar a ordenar todos los registros cuando K llega al tamaño total. Para K cercano a n, el candidato de ordenamiento completo puede ser más rápido.
- Fechas se modelan como segundos enteros, sin parseo de zona horaria.
- El generador utiliza distribuciones uniformes simples, no representa fraude ni comportamiento financiero real.
- Las pruebas diferenciales exploran una semilla y una ejecución finita; no prueban formalmente todos los estados.
- Las mediciones realizadas en un computador pueden dar tiempos distintos en otros sistemas. Se mide consulta aislada; construcción y actualización de índices se consideran en el análisis de escenarios, no en esos cronómetros.
- No se evalúan persistencia, concurrencia, atomicidad ante fallo de proceso, controles regulatorios o precisión contable más allá de Decimal.
