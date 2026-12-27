# Contratos de operaciones

El motor almacena transacciones sintéticas en memoria. Un `Transaction` necesita ID entero no negativo, cuentas de origen/destino enteras no negativas y distintas, monto `Decimal` finito positivo, timestamp entero no negativo, estado válido (`pending`, `approved`, `rejected`) y prioridad entre 0 y 9. No existe catálogo separado de cuentas; un ID de cuenta se considera válido si cumple el tipo y rango indicados. `TypeError` señala un tipo incorrecto y `ValueError` un valor fuera de las reglas.

## Seis operaciones calificables

| Operación | Entradas -> salida | Cambios y casos borde |
|---|---|---|
| Buscar por ID | ID entero no negativo -> `Transaction` o `None` | No modifica datos. Motor vacío o ID inexistente -> `None`; tipo incorrecto -> `TypeError`; ID negativo -> `ValueError`. |
| Rango de tiempo | `start`, `end` enteros no negativos -> lista ordenada por `(timestamp,id)` | No modifica. Incluye ambos extremos; rango invertido o motor vacío -> lista vacía; límites de otro tipo -> `TypeError`; negativos -> `ValueError`. |
| Top K por monto | `k` entero no negativo -> hasta k transacciones, monto descendente e ID ascendente en empates | No modifica. `k=0` o motor vacío -> lista vacía; `k>n` devuelve todos; flotante, string o booleano -> `TypeError`; negativo -> `ValueError`. El motor rápido usa `heapq.nsmallest`; el lento usa `sorted`. |
| Historial por cuenta | ID de cuenta entero no negativo -> lista ordenada por `(timestamp,id)` | No modifica. Cuenta sin movimientos o motor vacío -> lista vacía; tipo incorrecto -> `TypeError`; negativo -> `ValueError`. |
| Eliminar por ID | ID entero no negativo -> booleano | ID existente: elimina el registro y todas sus referencias, devuelve `True`; ID inexistente o motor vacío -> `False`; tipo incorrecto o negativo se rechaza. |
| Filtrar por estado | estado permitido -> lista ordenada por ID | No modifica. Motor vacío o estado sin registros -> lista vacía; estado inválido -> `ValueError`. |

## Operaciones auxiliares

### Insertar (`insert`)

- **Entrada:** una instancia completa de `Transaction` ya validada.
- **Salida:** la misma transacción tras insertarla.
- **Cambios:** añade el registro a la lista, crea su posición y actualiza los índices de ID, fecha, cuenta y estado.
- **Motor vacío:** la inserción válida se acepta; el tamaño pasa de cero a uno.
- **ID repetido:** lanza `ValueError` y deja el estado sin cambios.
- **Entrada incompleta o tipo incorrecto:** si el objeto no es `Transaction`, lanza `TypeError`. Si se intenta construir una transacción con campos faltantes o tipos incorrectos, la validación del modelo lanza `TypeError`; valores fuera de rango lanzan `ValueError`.

### Actualizar estado (`update_status`)

- **Entradas:** ID entero no negativo y estado enumerado o una de las cadenas válidas.
- **Salida:** `True` si el ID existe; `False` si no existe.
- **Cambios:** si el nuevo estado difiere, crea una transacción inmutable actualizada, reemplaza el registro y mueve su ID entre los índices de estado. Si el estado ya coincide, devuelve `True` sin cambio.
- **Motor vacío o ID inexistente:** con un estado válido devuelve `False` y no modifica datos.
- **ID inválido:** tipo incorrecto lanza `TypeError`; negativo lanza `ValueError`.
- **Estado inválido:** lanza `ValueError` antes de buscar el ID, incluso cuando ese ID no existe.

`snapshot()` devuelve los registros ordenados por ID. Las pruebas de ambas implementaciones confirman los contratos de operaciones, incluidos los casos indicados.
