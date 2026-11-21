# Comparativa: sin pipeline vs con pipeline

Este documento compara las métricas del proceso de pruebas antes y después de implementar el pipeline de integración continua con GitHub Actions.

## 1. Contexto

- **Sin pipeline:** el desarrollador ejecuta `pytest` manualmente en su máquina local antes de hacer push. No hay validación automática del código que llega a `main`.
- **Con pipeline:** GitHub Actions ejecuta `pytest` y `npm run build` automáticamente en cada push a `main` y en cada Pull Request. Si algún test falla, el merge se bloquea.

## 2. Tabla comparativa

| Métrica | Sin pipeline (local) | Con pipeline (GitHub Actions) | Diferencia |
|---------|----------------------|-------------------------------|------------|
| **Tiempo de ejecución de tests** | 1.35s promedio (local) | ~30-40s (incluye setup de Python, Node y npm) | +30s por el setup del entorno |
| **Tiempo de feedback al desarrollador** | Manual: el dev corre pytest y espera (~2 min con setup) | Automático: GitHub notifica en ~40s | -80s (más rápido y sin intervención) |
| **Número de pruebas ejecutadas** | 63 | 63 | 0 (mismo conjunto) |
| **Cobertura de código** | 60% (medida con pytest-cov) | No medida actualmente | -60% (oportunidad de mejora) |
| **Validación del frontend** | Manual: el dev corre `npm run build` | Automática: `npm run build --prefix frontend` | +1 validación automática |
| **Defectos detectados en PR** | 0 (no hay PRs sin pipeline) | 3 (DEF-01, DEF-02, DEF-03) | +3 defectos detectados antes del merge |
| **Frecuencia de detección** | Al hacer push manual (si el dev se acuerda) | En cada push y cada PR | ∞ (siempre se ejecuta) |
| **Bloqueo de merge con tests fallidos** | No (el dev puede hacer merge igual) | Sí (GitHub bloquea el merge) | +1 garantía de calidad |
| **Commits necesarios para recuperar el pipeline** | N/A | 1 (un push con la corrección) | N/A |
| **Python en CI vs local** | 3.12.3 (local) | 3.14.10 (CI) | Diferencia de versión (riesgo de falsos positivos) |

## 3. Análisis de los resultados

### 3.1. Ventajas del pipeline

1. **Detección temprana de defectos:** los 3 defectos controlados (DEF-01, DEF-02, DEF-03) fueron detectados automáticamente por el pipeline antes de que llegaran a `main`. Sin pipeline, estos bugs habrían pasado a producción si el desarrollador olvidaba correr los tests.

2. **Bloqueo de merge:** GitHub bloquea el merge de un Pull Request si el pipeline falla. Esto garantiza que ningún código con tests rotos llegue a `main`, independientemente de si el desarrollador se acuerda de correr los tests localmente.

3. **Validación del frontend:** el pipeline no solo ejecuta `pytest`, sino que también construye el frontend con `npm run build`. Esto detecta errores de TypeScript y de compilación que los tests de backend no cubren.

4. **Feedback automático:** el desarrollador recibe una notificación en GitHub (~40s) sin tener que recordar correr los tests manualmente.

### 3.2. Limitaciones del pipeline actual

1. **No mide cobertura:** el pipeline ejecuta `pytest` sin `--cov`, por lo que no hay evidencia de qué porcentaje del código está cubierto. La cobertura local es del 60%, pero el pipeline no la valida ni establece un umbral mínimo.

2. **No ejecuta el smoke test:** los 14 endpoints de integración (que requieren MongoDB y credenciales de Neon) no se validan en el pipeline. Solo se ejecutan los 63 tests unitarios.

3. **Diferencia de versión de Python:** el pipeline usa Python 3.14.10, mientras que el entorno local usa 3.12.3. Esto puede generar falsos positivos o falsos negativos en el futuro (especialmente con pandas 3.x).

4. **No cachea dependencias de pip:** cada run reinstala todas las dependencias de Python, lo que aumenta el tiempo del pipeline.

### 3.3. Impacto de los defectos controlados

| Defecto | Tests que fallaron | Tiempo de detección | Tiempo de corrección | Impacto |
|---------|-------------------|---------------------|----------------------|---------|
| DEF-01 | 2 | ~30-39s (GitHub) | 1 push | Bug lógico en clasificación ICFES |
| DEF-02 | 3 | ~30-40s (GitHub) | 1 push | Bug semántico en KPI de inglés |
| DEF-03 | 1 | ~30-40s (GitHub) | 1 push | Bug de normalización de estrato |

**Total:** 3 defectos detectados, 6 tests fallaron en total, 3 pushes necesarios para corregir.

## 4. Recomendaciones de mejora

1. **Agregar `pytest-cov` al pipeline** con un umbral mínimo del 60%:
   ```yaml
   - name: Test with coverage
     run: python -m pytest backend/tests --cov=backend/app --cov-fail-under=60

2. **Alinear la versión de Python** del pipeline con la local (3.12) para evitar falsos positivos.

3. **Agregar caché de pip** para reducir el tiempo de instalación:
    ```yaml
    - uses: actions/setup-python@v5
        with:
            python-version: "3.12"
            cache: "pip"

4. **Agregar un job de smoke test** que levante MongoDB y ejecute los 14 endpoints de integración (requiere configurar secretos en GitHub).

5. ## Conclusión
El pipeline de integración continua **mejora significativamente la detección temprana de defectos**. Los 3 defectos controlados fueron detectados automáticamente en ~40s, bloqueando el merge y evitando que llegaran a main. Sin embargo, el pipeline actual tiene oportunidades de mejora (cobertura, smoke test, versión de Python) que se recomienda abordar en futuras iteraciones.

6. ## Evidencias
- defecto_01_pr_fallido.png: pipeline en rojo para DEF-01.

- defecto_01_pr_exitoso.png: pipeline en verde para DEF-01.

- defecto_02_pr_fallido.png: pipeline en rojo para DEF-02.

- defecto_02_pr_exitoso.png: pipeline en verde para DEF-02.

- defecto_03_pr_fallido.png: pipeline en rojo para DEF-03.

- defecto_03_pr_exitoso.png: pipeline en verde para DEF-03.

- linea_base_sin_pipeline.md: métricas del estado sin pipeline.

- registro_defectos.md: documentación completa de los 3 defectos.
