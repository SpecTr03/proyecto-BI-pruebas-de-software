"""Cálculo independiente de la proyección del puntaje global (HU24)."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.stats import t

from .proyeccion_controller import obtener_historico

NIVEL_CONFIANZA = 0.95
PUNTAJE_MINIMO = 0.0
PUNTAJE_MAXIMO = 300.0


def _clave_periodo(periodo: str) -> tuple[int, int]:
    """Convierte periodos YYYY o YYYYn en una clave cronológica."""
    texto = str(periodo).strip()
    if len(texto) == 4 and texto.isdigit():
        return int(texto), 0
    if len(texto) == 5 and texto.isdigit() and 1 <= int(texto[4]) <= 6:
        return int(texto[:4]), int(texto[4])
    raise ValueError(f"Formato de periodo no válido: {periodo!r}.")


def _siguiente_periodo(periodo: str) -> str:
    """Avanza un año o un semestre, preservando el formato de los datos."""
    anio, semestre = _clave_periodo(periodo)
    if semestre == 0:
        return f"{anio + 1:04d}"
    if semestre < 6:
        return f"{anio}{semestre + 1}"
    return f"{anio + 1}1"


def _intervalo_confianza_regresion(
    valores: np.ndarray,
    estimacion: float,
) -> tuple[float, float]:
    """Calcula el IC del 95% para la media de la regresión en el periodo siguiente."""
    cantidad = len(valores)
    if cantidad < 3:
        raise ValueError(
            "Se requieren al menos 3 periodos para estimar la proyección "
            "y su intervalo de confianza."
        )

    indices = np.arange(cantidad, dtype=float)
    pendiente, intercepto = np.polyfit(indices, valores, 1)
    residuos = valores - (pendiente * indices + intercepto)
    grados_libertad = cantidad - 2
    error_residual = max(
        1.0,
        float(np.sqrt(np.sum(residuos**2) / grados_libertad)),
    )
    suma_cuadrados = float(np.sum((indices - np.mean(indices)) ** 2))
    error_estimacion = error_residual * float(
        np.sqrt((1 / cantidad) + ((cantidad - np.mean(indices)) ** 2 / suma_cuadrados))
    )
    valor_critico = float(t.ppf((1 + NIVEL_CONFIANZA) / 2, grados_libertad))
    margen_error = valor_critico * error_estimacion
    return (
        round(max(PUNTAJE_MINIMO, estimacion - margen_error), 2),
        round(min(PUNTAJE_MAXIMO, estimacion + margen_error), 2),
    )


def calcular_proyeccion_puntaje_global() -> dict[str, Any]:
    """Estima el puntaje medio del periodo siguiente con una regresión lineal."""
    historico = obtener_historico()
    if len(historico) < 3:
        raise ValueError(
            "Se requieren al menos 3 periodos históricos para proyectar "
            "el puntaje global."
        )

    historico = sorted(historico, key=lambda item: _clave_periodo(item["periodo"]))
    periodos = [str(item["periodo"]) for item in historico]
    valores = np.array([float(item["promedio"]) for item in historico], dtype=float)
    indices = np.arange(len(valores), dtype=float)
    pendiente, intercepto = np.polyfit(indices, valores, 1)
    estimacion = float(
        max(PUNTAJE_MINIMO, min(PUNTAJE_MAXIMO, pendiente * len(valores) + intercepto))
    )
    limite_inferior, limite_superior = _intervalo_confianza_regresion(
        valores,
        estimacion,
    )

    historico_anual = [
        item
        for item in historico
        if len(str(item["periodo"]).strip()) == 4
    ][-5:]
    serie_historica = [
        {
            "periodo": str(item["periodo"]),
            "promedio": round(float(item["promedio"]), 2),
        }
        for item in historico_anual
    ]

    serie_proyectada: list[dict[str, Any]] = []
    if len(serie_historica) >= 3:
        valores_anuales = np.array(
            [float(item["promedio"]) for item in serie_historica],
            dtype=float,
        )
        indices = np.arange(len(valores_anuales), dtype=float)
        pendiente, intercepto = np.polyfit(indices, valores_anuales, 1)
        residuos = valores_anuales - (pendiente * indices + intercepto)
        grados_libertad = len(valores_anuales) - 2
        error_residual = max(
            1.0,
            float(np.sqrt(np.sum(residuos**2) / grados_libertad)),
        )
        suma_cuadrados = float(
            np.sum((indices - np.mean(indices)) ** 2)
        )
        valor_critico = float(t.ppf(0.975, grados_libertad))
        ultimo_anio = int(serie_historica[-1]["periodo"])

        for horizonte in range(1, 4):
            indice_futuro = len(valores_anuales) - 1 + horizonte
            estimacion_futura = float(
                max(
                    PUNTAJE_MINIMO,
                    min(
                        PUNTAJE_MAXIMO,
                        pendiente * indice_futuro + intercepto,
                    ),
                )
            )
            error_estimacion = error_residual * float(
                np.sqrt(
                    1
                    + (1 / len(valores_anuales))
                    + (
                        (indice_futuro - np.mean(indices)) ** 2
                        / suma_cuadrados
                    )
                )
            )
            margen_error = valor_critico * error_estimacion
            serie_proyectada.append(
                {
                    "periodo": str(ultimo_anio + horizonte),
                    "puntaje_estimado": round(estimacion_futura, 2),
                    "limite_inferior": round(
                        max(PUNTAJE_MINIMO, estimacion_futura - margen_error),
                        2,
                    ),
                    "limite_superior": round(
                        min(PUNTAJE_MAXIMO, estimacion_futura + margen_error),
                        2,
                    ),
                }
            )

    return {
        "periodo_actual": periodos[-1],
        "periodo_proyectado": _siguiente_periodo(periodos[-1]),
        "puntaje_estimado": round(estimacion, 2),
        "intervalo_confianza": {
            "nivel": NIVEL_CONFIANZA,
            "limite_inferior": limite_inferior,
            "limite_superior": limite_superior,
        },
        "metodo": "regresion_lineal",
        "periodos_analizados": len(historico),
        "serie_historica": serie_historica,
        "historico": serie_historica,
        "serie_proyectada": serie_proyectada,
        "proyecciones": serie_proyectada,
    }
