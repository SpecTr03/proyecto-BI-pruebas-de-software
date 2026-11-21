# Línea base — Sin pipeline 

## Configuración del entorno

- **Sistema operativo:** Linux (Ubuntu 24.04 / WSL2)
- **Python:** 3.12.3
- **pytest:** 9.2.0
- **pytest-cov:** 7.1.0
- **Entorno:** virtualenv local (`./venv`)
- **Ejecución:** manual (`python -m pytest backend/tests/`)

## Métricas baseline (post-pull del 20/11)

| Métrica | Valor |
|---------|-------|
| Tests unitarios | 63 |
| Tests aprobados | 63 |
| Tests fallidos | 0 |
| Tiempo run 1 (real) | 1.122s |
| Tiempo run 2 (real) | 1.910s |
| Tiempo run 3 (real) | 1.020s |
| Tiempo promedio (real) | 1.35s |
| Tiempo pytest (interno) | 0.73s / 1.42s / 0.68s |
| Cobertura total | 60% |
| Statements cubiertos | 999 / 1675 |
| Statements no cubiertos | 676 |

## Módulos con cobertura crítica (0%)

| Módulo | Cobertura |
|--------|-----------|
| `backend/app/main.py` | 0% |
| `backend/app/auth.py` | 0% |
| `backend/app/models/auth.py` | 0% |
| `backend/app/models/users.py` | 0% |
| `backend/app/routes/auth.py` | 0% |
| `backend/app/routes/users.py` | 0% |
| `backend/app/routes/prediccion.py` | 0% |
| `backend/app/routes/graficas.py` | 0% |
| `backend/app/routes/health.py` | 0% |
| `backend/app/routes/neon.py` | 0% |

## Módulos con cobertura del 100%

- `backend/app/models/filtro.py`
- `backend/app/models/grafica.py`
- `backend/app/models/health.py`
- `backend/app/models/kpi.py`
- `backend/app/models/modelo.py`
- `backend/app/models/prediccion.py`
- `backend/app/models/proyeccion.py`
- `backend/app/models/salud.py`
- `backend/app/routes/filtros.py`
- `backend/app/routes/salud_bd.py`

## Observaciones

- El pull del 20/11 agregó `test_prediccion_probabilidad.py` con 10 tests nuevos (de 53 a 63).
- La cobertura subió de 58% a 60% con los nuevos tests.
- La primera ejecución es más lenta (~1.9s) por el cold start de pytest.
- Las ejecuciones 2 y 3 son estables (~1.0-1.1s).
- **Hallazgo clave para el informe:** una cobertura del 60% no implica que el sistema esté bien probado; módulos críticos como `auth.py`, `routes/users.py` y `routes/prediccion.py` no tienen pruebas unitarias. Esto justifica la necesidad de integrar `pytest-cov` con un umbral mínimo en el pipeline.

## Evidencias adjuntas

- `tests_baseline_sin_pipeline.txt`: salida completa de pytest -v (53 tests, versión anterior).
- `cobertura_sin_pipeline.txt`: reporte de cobertura con 53 tests.
- `cobertura_sin_pipeline_63tests.txt`: reporte de cobertura con 63 tests (versión actual).