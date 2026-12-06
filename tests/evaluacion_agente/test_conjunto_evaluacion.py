"""Conjunto de evaluación del agente (constitución, regla 18.1).

``preguntas.json`` lista preguntas en español y la herramienta que debería usar el agente para
cada una. Cuando el agente exista (módulo 05) se medirá con LangSmith. Mientras tanto, estas
pruebas comprueban que el conjunto está bien formado y que, llamadas con los parámetros
esperados, las herramientas responden sin error.
"""

import json
from pathlib import Path

import pytest
from conftest import HAY_DATA_POINTS

from geoia.tools import HERRAMIENTAS

ARCHIVO = Path(__file__).with_name("preguntas.json")
HAY_OSM = (Path(__file__).resolve().parents[2] / "datos" / "publicos" / "OSM"
           / "colegios.gpkg").exists()
POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}
PREGUNTAS = json.loads(ARCHIVO.read_text(encoding="utf-8"))


def test_cada_herramienta_tiene_al_menos_una_pregunta():
    cubiertas = {p["herramienta_esperada"] for p in PREGUNTAS}
    assert set(POR_NOMBRE) <= cubiertas


def test_hay_una_pregunta_sin_herramienta():
    assert any(p["herramienta_esperada"] is None for p in PREGUNTAS)


@pytest.mark.parametrize(
    "caso",
    [p for p in PREGUNTAS if p["herramienta_esperada"]],
    ids=lambda p: p["herramienta_esperada"],
)
def test_herramienta_esperada_responde(caso):
    if caso["modulo"] in ("02", "03", "07") and not HAY_DATA_POINTS:
        pytest.skip("Descargue Data Points desde el enlace de datos/LEEME.md")
    if caso["herramienta_esperada"] == "zona_de_influencia" and not HAY_OSM:
        pytest.skip("Faltan las capas de datos/publicos/OSM")
    herramienta = POR_NOMBRE[caso["herramienta_esperada"]]
    if herramienta.response_format == "content_and_artifact":
        mensaje = herramienta.invoke(
            {"type": "tool_call", "id": "eval", "name": herramienta.name,
             "args": caso["parametros_esperados"]}
        )
        texto = mensaje.content
    else:
        texto = herramienta.invoke(caso["parametros_esperados"])
    assert texto and "no es válido" not in texto and "No encontré" not in texto
