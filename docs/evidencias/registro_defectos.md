# Registro de defectos controlados

Este documento registra los defectos introducidos de forma controlada en el código para validar la capacidad de detección del pipeline de integración continua. Cada defecto incluye su descripción, el test que lo detectó, la evidencia del pipeline y la corrección aplicada.

---

## DEF-01 — Bug lógico en clasificación ICFES (Persona 1)

| Campo | Valor |
|-------|-------|
| **ID** | DEF-01 |
| **Módulo** | `backend/app/controllers/kpi_controller.py` → `clasificar_desempeno()` |
| **HU asociada** | HU-12 (KPIs por Competencia) |
| **Severidad** | Alta (afecta la lógica de negocio) |
| **Tipo** | Lógico (operador relacional incorrecto) |
| **Autor** | Sebastian Cifuentes (Persona 1) |
| **Fecha de introducción** | 18/11/2026 15:26 |
| **Commit de introducción** | `6b47ad3` |
| **Commit de corrección** | `4f2246b` |

### Descripción del defecto

Se cambió el operador relacional `<` por `<=` en la primera condición de la función `clasificar_desempeno`. El código con el bug quedó así:

if promedio <= 120:
return "Deficiente"


**Efecto:** el valor exacto `120.0` (que debería ser "Aceptable" según la escala ICFES) se clasifica como "Deficiente".

### Pasos para reproducir

1. Abrir `backend/app/controllers/kpi_controller.py`.
2. Localizar la función `clasificar_desempeno`.
3. Cambiar `if promedio < 120:` por `if promedio <= 120:`.
4. Ejecutar `python -m pytest backend/tests/ -v`.

### Tests que detectaron el defecto

| Test | Resultado | Mensaje de error |
|------|-----------|------------------|
| `test_clasificar_desempeno_respeta_los_limites_icfes` | FAILED | `assert 'Deficiente' == 'Aceptable'` |
| `test_calcular_kpi_competencias_agrega_indicadores` | FAILED | `'lectura': 'Deficiente' != 'Aceptable'` |

**Total:** 2 tests fallaron (de 53), 51 pasaron.

### Resultado del pipeline

- **Run fallido:** commit `6b47ad3` → GitHub Actions en rojo.
- **Step que falló:** `Test with pytest`.
- **Salida del step:** `2 failed, 51 passed, 85 warnings in 1.47s`.
- **Exit code:** 1.

### Corrección aplicada

Se restauró el operador original:

if promedio < 120:
return "Deficiente"


### Verificación post-corrección

- **Run exitoso:** commit `4f2246b` → GitHub Actions en verde.
- **Tests:** 53 passed, 0 failed.

### Métricas de detección

| Métrica | Valor |
|---------|-------|
| Tiempo entre push y detección (local) | 1.47s |
| Tiempo entre push y detección (GitHub Actions) | ~30-39s |
| Tests que fallaron | 2 de 53 (3.8%) |
| Commits necesarios para corregir | 1 |

### Estado

✅ **Corregido y verificado.**

---

## DEF-02 — Bug semántico en porcentaje B1+B2 (Persona 2)

| Campo | Valor |
|-------|-------|
| **ID** | DEF-02 |
| **Módulo** | `backend/app/controllers/kpi_controller.py` → `calcular_kpi_ingles()` |
| **HU asociada** | HU-13 (Distribución de Inglés) |
| **Severidad** | Alta (afecta un KPI del negocio) |
| **Tipo** | Semántico (cálculo incompleto) |
| **Autor** | Diego Tolosa (Persona 2) |
| **Fecha de introducción** | 20/11/2026 |
| **Commit de introducción** | `d3e3d22` |
| **Commit de corrección** | `6a5a707` |
| **Rama** | `persona2/defecto-02` |

### Descripción del defecto

Se omitió el nivel B2 del cálculo de `porcentaje_b1_bplus`, dejando solo B1. El código con el bug quedó así:

total_b1_b2 = distribucion.get("B1", 0) # DEF-02: bug intencional, se omite B2


**Efecto:** el porcentaje de estudiantes en B1 o superior se reduce drásticamente (de ~30.92% a ~21.24% en datos reales).

### Pasos para reproducir

1. Abrir `backend/app/controllers/kpi_controller.py`.
2. Localizar la función `calcular_kpi_ingles`.
3. Cambiar `total_b1_b2 = distribucion.get("B1", 0) + distribucion.get("B2", 0)` por `total_b1_b2 = distribucion.get("B1", 0)`.
4. Ejecutar `python -m pytest backend/tests/ -v`.

### Tests que detectaron el defecto

| Test | Esperado | Obtenido | Estado |
|------|----------|----------|--------|
| `test_calcular_kpi_ingles_devuelve_distribucion_y_porcentajes` | 60.0 | 40.0 | FAILED |
| `test_calcular_kpi_ingles_normaliza_variantes_y_omite_nulos` | 37.5 | 25.0 | FAILED |
| `test_calcular_kpi_ingles_porcentaje_b1_bplus_incluye_b2` | 25.0 | 0.0 | FAILED |

**Total:** 3 tests fallaron (de 63), 60 pasaron.

### Resultado del pipeline

- **Run fallido:** commit `d3e3d22` → GitHub Actions en rojo.
- **Step que falló:** `Test with pytest`.
- **Salida del step:** `3 failed, 60 passed, 91 warnings in 1.56s`.
- **Exit code:** 1.

### Corrección aplicada

Se restauró el cálculo original:

total_b1_b2 = distribucion.get("B1", 0) + distribucion.get("B2", 0)


### Verificación post-corrección

- **Run exitoso:** commit `6a5a707` → GitHub Actions en verde.
- **Tests locales:** 63 passed, 0 failed (1.53s).
- **Tests en CI:** 63 passed, 0 failed.
- **Tiempo de recuperación:** 1 push.
- **Captura:** `defecto_02_pr_exitoso.png`.

### Métricas de detección

| Métrica | Valor |
|---------|-------|
| Tiempo entre push y detección (local) | 1.30s |
| Tiempo entre push y detección (GitHub Actions) | ~30-40s |
| Tests que fallaron | 3 de 63 (4.8%) |
| Commits necesarios para corregir | 1 |

### Estado

✅ **Corregido y verificado.** Pipeline pasó de rojo a verde.

---

## DEF-03 — Bug de normalización de estrato (Persona 2)

| Campo | Valor |
|-------|-------|
| **ID** | DEF-03 |
| **Módulo** | `backend/app/controllers/kpi_controller.py` → `_normalizar_estrato()` |
| **HU asociada** | HU-14 (Cobertura Socioeconómica) |
| **Severidad** | Media (afecta la presentación de datos, no el cálculo principal) |
| **Tipo** | Lógico (condición de normalización) |
| **Autor** | Diego Tolosa (Persona 2) |
| **Fecha de introducción** | 20/11/2026 |
| **Rama** | `persona2/defecto-03` |

### Descripción del defecto

Se omitió el `casefold()` en la comparación de "sin estrato", por lo que las variantes con mayúsculas ("Sin Estrato", "SIN ESTRATO") no se unificaban con "Sin estrato". El código con el bug quedó así:

if not texto or texto == "sin estrato": # DEF-03: bug intencional, se omite casefold()
return "Sin estrato"


**Efecto:** el endpoint `/api/kpis/cobertura` devolvería dos claves separadas ("Sin Estrato" y "Sin estrato") en lugar de una sola, confundiendo al usuario del dashboard.

### Pasos para reproducir

1. Abrir `backend/app/controllers/kpi_controller.py`.
2. Localizar la función `_normalizar_estrato`.
3. Cambiar `texto.casefold() == "sin estrato"` por `texto == "sin estrato"`.
4. Ejecutar `python -m pytest backend/tests/test_kpi_cobertura.py -v`.

### Tests que detectaron el defecto

| Test | Resultado |
|------|-----------|
| `test_calcular_kpi_cobertura_unifica_variantes_de_sin_estrato` | FAILED |

**Total:** 1 test falló (de 63), 62 pasaron.

### Resultado del pipeline

- **Run fallido:** commit de introducción del DEF-03 → GitHub Actions en rojo.
- **Step que falló:** `Test with pytest`.
- **Exit code:** 1.
- **Captura:** `defecto_03_pr_fallido.png`.

### Corrección aplicada

Se restauró el `casefold()`:

if not texto or texto.casefold() == "sin estrato":
return "Sin estrato"


### Verificación post-corrección

- **Run exitoso:** commit de corrección → GitHub Actions en verde.
- **Tests locales:** 63 passed, 0 failed.
- **Tests en CI:** 63 passed, 0 failed.
- **Tiempo de recuperación:** 1 push.
- **Captura:** `defecto_03_pr_exitoso.png`.

### Métricas de detección

| Métrica | Valor |
|---------|-------|
| Tests que fallaron | 1 de 63 (1.6%) |
| Commits necesarios para corregir | 1 |

### Estado

✅ **Corregido y verificado.** Pipeline pasó de rojo a verde.