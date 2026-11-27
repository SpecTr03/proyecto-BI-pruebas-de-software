"""Esquemas de respuesta de la proyección del puntaje global (HU24)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PuntajeIntervaloConfianza(BaseModel):
    """Intervalo de confianza del puntaje global proyectado."""

    nivel: float = Field(..., gt=0, lt=1)
    limite_inferior: float = Field(..., ge=0, le=300)
    limite_superior: float = Field(..., ge=0, le=300)


class PuntoHistoricoPuntaje(BaseModel):
    """Punto observado de la serie histórica anual."""

    periodo: str
    promedio: float = Field(..., ge=0, le=300)


class PuntoProyeccionPuntaje(BaseModel):
    """Punto proyectado anual y su margen de error."""

    periodo: str
    puntaje_estimado: float = Field(..., ge=0, le=300)
    limite_inferior: float = Field(..., ge=0, le=300)
    limite_superior: float = Field(..., ge=0, le=300)


class ProyeccionPuntajeGlobalResponse(BaseModel):
    """Estimación puntual del puntaje global del siguiente periodo."""

    periodo_actual: str
    periodo_proyectado: str
    puntaje_estimado: float = Field(..., ge=0, le=300)
    intervalo_confianza: PuntajeIntervaloConfianza
    metodo: str
    periodos_analizados: int = Field(..., ge=3)
    serie_historica: list[PuntoHistoricoPuntaje] = Field(default_factory=list)
    historico: list[PuntoHistoricoPuntaje] = Field(default_factory=list)
    serie_proyectada: list[PuntoProyeccionPuntaje] = Field(default_factory=list)
    proyecciones: list[PuntoProyeccionPuntaje] = Field(default_factory=list)
