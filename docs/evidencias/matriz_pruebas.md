# Matriz de pruebas — Saber Pro Analytics

Esta matriz documenta los casos de prueba ejecutados sobre el backend del sistema, con su identificador, precondiciones, datos de entrada, pasos, resultado esperado, resultado obtenido y estado final.

| ID | Módulo | HU | Precondición | Datos de entrada | Pasos | Resultado esperado | Resultado obtenido | Estado |
|----|--------|-----|--------------|------------------|-------|-------------------|--------------------|--------|
| TC-01 | `clasificar_desempeno` | HU-12 | Ninguna | 119.99 | Ejecutar `test_clasificar_desempeno_respeta_los_limites_icfes` | "Deficiente" | "Deficiente" | ✅ Pasa |
| TC-02 | `clasificar_desempeno` | HU-12 | Ninguna | 120.00 | Ídem | "Aceptable" | "Aceptable" | ✅ Pasa |
| TC-03 | `clasificar_desempeno` | HU-12 | Ninguna | 180.01 | Ídem | "Sobresaliente" | "Sobresaliente" | ✅ Pasa |
| TC-04 | `calcular_kpi_cobertura` | HU-14 | MongoDB corriendo | Sin filtros | Ejecutar `test_calcular_kpi_cobertura_calcula_total_y_porcentaje` | 50.73% | 50.73% | ✅ Pasa |
| TC-05 | `calcular_kpi_cobertura` | HU-14 | MongoDB corriendo | Variantes "Sin Estrato", "SIN ESTRATO" | Ejecutar `test_calcular_kpi_cobertura_unifica_variantes_de_sin_estrato` | Una sola clave "Sin estrato" | Una sola clave | ✅ Pasa |
| TC-06 | `calcular_kpi_ingles` | HU-13 | MongoDB corriendo | Sin filtros | Ejecutar `test_calcular_kpi_ingles_porcentaje_b1_bplus_incluye_b2` | 30.92% | 30.92% | ✅ Pasa |
| TC-07 | `_medir_consultas` | HU-04 | Ninguna | Mock de 5 consultas | Ejecutar `test_medir_consultas_ejecuta_cinco_consultas_y_promedia` | num=5, min≤prom≤max | num=5, coherente | ✅ Pasa |
| TC-08 | `calcular_importancia` | HU-23 | Modelo .pkl existe | Sin filtros | Ejecutar `test_modelo_importancia` | top_variable no vacío | "caracter academico UNIVERSIDAD" | ✅ Pasa |
| TC-09 | `calcular_proyeccion_crecimiento` | HU-25 | MongoDB corriendo | método=promedio_movil | Ejecutar `test_proyeccion_crecimiento` | tasa float | 149.59 proyectado | ✅ Pasa |
| TC-10 | Autenticación JWT | HU-01 | Backend corriendo | Token inválido | Ejecutar smoke test sin token | 401 | 401 | ✅ Pasa |

## Resumen

| Estado | Cantidad |
|--------|----------|
| ✅ Pasa | 10 |
| ❌ Falla | 0 |
| **Total** | **10** |

## Observaciones

- Los 10 casos de prueba cubren los módulos más críticos del backend: clasificación ICFES, cobertura socioeconómica, distribución de inglés, salud de la BD, feature importance, proyección de crecimiento y autenticación.
- Cada caso está vinculado a una Historia de Usuario (HU) y se ejecuta con `pytest` (excepto TC-10, que se ejecuta con el smoke test).
- La matriz se actualizará en futuras iteraciones si se agregan nuevos módulos o se modifican los existentes.