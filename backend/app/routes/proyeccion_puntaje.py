"""Endpoint de proyección del puntaje global para HU24."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from ..auth import require_permission
from ..controllers.proyeccion_puntaje_controller import (
    calcular_proyeccion_puntaje_global,
)
from ..models.proyeccion_puntaje import ProyeccionPuntajeGlobalResponse

router = APIRouter(
    prefix="/proyeccion",
    tags=["Proyección de puntaje"],
    dependencies=[Depends(require_permission("dashboard:read"))],
)


@router.get(
    "/puntaje-global",
    response_model=ProyeccionPuntajeGlobalResponse,
    summary="Proyección del puntaje global para el siguiente periodo",
    responses={
        400: {"description": "Histórico insuficiente para la proyección"},
        503: {"description": "MongoDB no disponible o error de consulta"},
    },
)
def obtener_proyeccion_puntaje_global() -> ProyeccionPuntajeGlobalResponse:
    """Devuelve la estimación del puntaje global y su IC del 95%."""
    try:
        resultado = calcular_proyeccion_puntaje_global()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return ProyeccionPuntajeGlobalResponse(**resultado)
