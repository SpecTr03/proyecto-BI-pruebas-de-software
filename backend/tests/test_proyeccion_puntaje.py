"""Pruebas de HU24: proyección puntual e intervalo de confianza."""

from __future__ import annotations

import pytest
from backend.app.auth import AuthenticatedUser, get_current_user
from backend.app.controllers import proyeccion_puntaje_controller
from backend.app.routes import proyeccion_puntaje as proyeccion_routes
from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_proyecta_periodos_semestrales_y_devuelve_intervalo(monkeypatch) -> None:
    monkeypatch.setattr(
        proyeccion_puntaje_controller,
        "obtener_historico",
        lambda: [
            {"periodo": "20224", "promedio": 141.0},
            {"periodo": "20222", "promedio": 135.0},
            {"periodo": "20226", "promedio": 152.0},
            {"periodo": "20225", "promedio": 146.0},
        ],
    )

    resultado = proyeccion_puntaje_controller.calcular_proyeccion_puntaje_global()

    assert resultado["periodo_actual"] == "20226"
    assert resultado["periodo_proyectado"] == "20231"
    assert resultado["puntaje_estimado"] == pytest.approx(157.5)
    assert resultado["intervalo_confianza"]["nivel"] == 0.95
    assert resultado["intervalo_confianza"]["limite_inferior"] < 157.5
    assert resultado["intervalo_confianza"]["limite_superior"] > 157.5


def test_proyecta_periodos_anuales(monkeypatch) -> None:
    monkeypatch.setattr(
        proyeccion_puntaje_controller,
        "obtener_historico",
        lambda: [
            {"periodo": "2018", "promedio": 140.0},
            {"periodo": "2016", "promedio": 130.0},
            {"periodo": "2017", "promedio": 135.0},
        ],
    )

    resultado = proyeccion_puntaje_controller.calcular_proyeccion_puntaje_global()

    assert resultado["periodo_actual"] == "2018"
    assert resultado["periodo_proyectado"] == "2019"


def test_proyeccion_requiere_tres_periodos(monkeypatch) -> None:
    monkeypatch.setattr(
        proyeccion_puntaje_controller,
        "obtener_historico",
        lambda: [
            {"periodo": "20225", "promedio": 140.0},
            {"periodo": "20226", "promedio": 145.0},
        ],
    )

    with pytest.raises(ValueError, match="al menos 3 periodos"):
        proyeccion_puntaje_controller.calcular_proyeccion_puntaje_global()


def test_proyeccion_construye_serie_2023_a_2025(monkeypatch) -> None:
    monkeypatch.setattr(
        proyeccion_puntaje_controller,
        "obtener_historico",
        lambda: [
            {"periodo": "2018", "promedio": 140.0},
            {"periodo": "2019", "promedio": 145.0},
            {"periodo": "2020", "promedio": 150.0},
            {"periodo": "2021", "promedio": 155.0},
            {"periodo": "2022", "promedio": 160.0},
        ],
    )

    resultado = proyeccion_puntaje_controller.calcular_proyeccion_puntaje_global()

    assert [p["periodo"] for p in resultado["serie_historica"]] == [
        "2018",
        "2019",
        "2020",
        "2021",
        "2022",
    ]
    assert [p["periodo"] for p in resultado["serie_proyectada"]] == [
        "2023",
        "2024",
        "2025",
    ]
    for punto in resultado["serie_proyectada"]:
        assert punto["limite_inferior"] < punto["puntaje_estimado"]
        assert punto["limite_superior"] > punto["puntaje_estimado"]


def test_endpoint_requiere_autenticacion() -> None:
    app = FastAPI()
    app.include_router(proyeccion_routes.router, prefix="/api")

    response = TestClient(app).get("/api/proyeccion/puntaje-global")

    assert response.status_code == 401


def test_endpoint_responde_con_proyeccion_y_intervalo(monkeypatch) -> None:
    app = FastAPI()
    app.include_router(proyeccion_routes.router, prefix="/api")
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        id="investigador-1",
        email="investigador@universidad.edu.co",
        role="Investigador",
        permissions=frozenset({"dashboard:read"}),
    )
    monkeypatch.setattr(
        proyeccion_puntaje_controller,
        "obtener_historico",
        lambda: [
            {"periodo": "2016", "promedio": 130.0},
            {"periodo": "2017", "promedio": 135.0},
            {"periodo": "2018", "promedio": 140.0},
        ],
    )

    response = TestClient(app).get("/api/proyeccion/puntaje-global")

    assert response.status_code == 200
    resultado = response.json()
    assert resultado["puntaje_estimado"] == pytest.approx(145.0)
    assert resultado["intervalo_confianza"]["nivel"] == 0.95
    assert resultado["periodo_proyectado"] == "2019"
