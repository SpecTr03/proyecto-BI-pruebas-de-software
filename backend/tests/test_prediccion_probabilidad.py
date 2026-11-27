"""Pruebas de la métrica probabilística HU21."""

from __future__ import annotations

import math

from backend.app.controllers import prediccion_controller


def test_probabilidad_es_porcentual_y_limita_el_resultado() -> None:
    artifact = {"test_rmse": 20.0}

    igual_a_media = prediccion_controller._calcular_probabilidad_superar_media(
        150.0,
        150.0,
        artifact,
    )
    superior = prediccion_controller._calcular_probabilidad_superar_media(
        170.0,
        150.0,
        artifact,
    )
    inferior = prediccion_controller._calcular_probabilidad_superar_media(
        130.0,
        150.0,
        artifact,
    )

    assert 0 <= igual_a_media <= 100
    assert math.isclose(igual_a_media, 50.0, abs_tol=0.01)
    assert superior > 50
    assert inferior < 50


def test_probabilidad_supera_media_aumenta_con_el_puntaje() -> None:
    artifact = {"test_mae": 25.0}
    probabilidades = [
        prediccion_controller._calcular_probabilidad_superar_media(
            puntaje,
            150.0,
            artifact,
        )
        for puntaje in (120.0, 150.0, 180.0)
    ]

    assert probabilidades == sorted(probabilidades)


def test_riesgo_quintil_inferior_disminuye_al_subir_el_puntaje() -> None:
    artifact = {"test_rmse": 20.0}
    riesgos = [
        prediccion_controller._calcular_probabilidad_riesgo(
            puntaje,
            125.6,
            artifact,
        )
        for puntaje in (100.0, 125.6, 160.0)
    ]

    assert riesgos == sorted(riesgos, reverse=True)
    assert math.isclose(riesgos[1], 50.0, abs_tol=0.01)


def test_clasificar_riesgo_devuelve_niveles_cuantitativos() -> None:
    assert prediccion_controller._clasificar_riesgo(70) == "Alto"
    assert prediccion_controller._clasificar_riesgo(40) == "Medio"
    assert prediccion_controller._clasificar_riesgo(20) == "Bajo"


def test_simular_escenarios_predice_perfil_base_y_accesos_contrafactuales(
    monkeypatch,
) -> None:
    perfiles: list[dict[str, str]] = []

    def fake_predecir(input_data: dict[str, str]) -> dict[str, float]:
        perfiles.append(input_data)
        puntaje = (
            140
            + (10 if input_data["tiene_internet"] == "Si" else 0)
            + (20 if input_data["tiene_computador"] == "Si" else 0)
        )
        return {"puntaje_predicho": puntaje, "media_nacional": 150}

    monkeypatch.setattr(prediccion_controller, "predecir", fake_predecir)
    profile = {"tiene_internet": "No", "tiene_computador": "No"}

    result = prediccion_controller.simular_escenarios(profile)

    assert result == {
        "puntaje_predicho": 140,
        "puntaje_base": 140,
        "puntaje_internet": 150,
        "puntaje_computador": 160,
        "puntaje_ambos": 170,
        "media_nacional": 150,
    }
    assert len(perfiles) == 4
    assert profile == {"tiene_internet": "No", "tiene_computador": "No"}


def test_simular_escenarios_no_ofrece_mejoras_si_ya_hay_acceso(
    monkeypatch,
) -> None:
    def fake_predecir(_: dict[str, str]) -> dict[str, float]:
        return {"puntaje_predicho": 155, "media_nacional": 150}

    monkeypatch.setattr(prediccion_controller, "predecir", fake_predecir)

    result = prediccion_controller.simular_escenarios({
        "tiene_internet": "Si",
        "tiene_computador": "Si",
    })

    assert result == {
        "puntaje_predicho": 155,
        "puntaje_base": 155,
        "puntaje_internet": 155,
        "puntaje_computador": 155,
        "puntaje_ambos": 155,
        "media_nacional": 150,
    }
