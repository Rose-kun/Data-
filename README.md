# Nexus Transaction Engine

Motor académico en memoria para procesar transacciones sintéticas. No realiza transferencias reales ni incorpora interfaz, API o conexión externa. Requisitos: Python 3.10 o posterior; runtime estándar, sin dependencias de terceros.

## Ejecutar

Desde PowerShell, en la carpeta raíz:

```powershell
python -m src.nexus.cli
python tests/test_all.py
python benchmarks/run_benchmarks.py
python benchmarks/generate_charts.py
```

En Linux/macOS, los mismos comandos funcionan con `python3` si `python` apunta a otra versión. La prueba diferencial incluye 10.000 acciones deterministas. El benchmark predeterminado ejecuta tamaños 1.000, 10.000, 100.000 y 1.000.000, con tres repeticiones (así se generó el CSV incluido). El último tamaño puede requerir memoria y tiempo sustanciales. Use `--sizes 1000,10000,100000` para una corrida corta. Las mediciones reemplazan `results/csv/benchmarks.csv`; guarde una copia si desea conservar corridas.

## Arquitectura

- `src/nexus/domain.py`: Transaction inmutable, Decimal, estados y validación.
- `src/nexus/structures/`: hash encadenado y árbol AVL propios, con `validate()` para comprobar sus invariantes.
- `src/nexus/engine.py`: motor optimizado con secuencia/hash/AVL y referencia lenta basada solo en listas.
- `src/nexus/scenarios.py`: generador sintético con semilla y `generate_scenario()` para los conjuntos de 10.000, 100.000 y 1.000.000.
- `benchmarks/`: candidatos y medición independiente del motor.
- `tests/test_all.py`: pruebas de estructuras, operaciones, bordes y diferencial.
- `docs/`: contratos, escenarios, análisis e informe.
- `results/csv/` y `results/charts/`: mediciones y gráficos regenerables.

## Operaciones y documentos

Las seis operaciones evaluables son búsqueda por ID, rango de fechas, top K por monto, historial por cuenta, eliminación por ID y filtro por estado. `insert` y `update_status` completan la API. El motor rápido usa selección con heap para Top K; la versión lenta ordena todos los registros. Consulte `docs/operaciones.md`, `docs/candidatos_y_escenarios.md`, `docs/complejidad.md`, `docs/preparacion_defensa.md` y `docs/informe.md`.

La prueba completa (incluida la diferencial de 10.000 operaciones y la generación de los tres tamaños documentados) se ejecuta con `python tests/test_all.py`. El benchmark escribe CSV; los gráficos se regeneran desde ese CSV.

## Limitaciones

Estado solo en memoria; sin persistencia ni concurrencia. Las pruebas no constituyen demostración formal y los tiempos pueden variar en otros computadores. Consulte `docs/limitaciones.md`. Proyecto individual, con autorización del profesor.
