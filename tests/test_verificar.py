"""Pruebas del comando de verificación del entorno (python -m geoia.verificar)."""

import importlib.metadata

from conftest import HAY_DATA_POINTS

from geoia import verificar


def test_revisar_librerias_cubre_requirements():
    requisitos = verificar.leer_requisitos()
    assert "geopandas" in requisitos and "-e" not in requisitos
    resultados = verificar.revisar_librerias()
    assert {r["nombre"] for r in resultados} == set(requisitos)
    for r in resultados:
        assert {"nombre", "version_esperada", "version_instalada", "ok", "motivo"} <= set(r)



def test_pruebas_minimas_pasan():
    pruebas = verificar.pruebas_minimas()
    assert len(pruebas) == 4
    assert all(p["ok"] for p in pruebas[:3]), pruebas
    assert pruebas[3]["ok"] is HAY_DATA_POINTS
    if not HAY_DATA_POINTS:
        assert "LEEME" in pruebas[3]["detalle"]


def test_main_entorno_completo(capsys):
    assert verificar.main() == (0 if HAY_DATA_POINTS else 1)
    salida = capsys.readouterr().out
    assert ("Entorno listo" in salida) is HAY_DATA_POINTS


def test_main_detecta_libreria_faltante(monkeypatch, capsys):
    original = importlib.metadata.version

    def version_falsa(nombre):
        if nombre == "folium":
            raise importlib.metadata.PackageNotFoundError(nombre)
        return original(nombre)

    monkeypatch.setattr(importlib.metadata, "version", version_falsa)
    assert verificar.main() == 1
    salida = capsys.readouterr().out
    assert "folium" in salida and "pip install -r requirements.txt" in salida
