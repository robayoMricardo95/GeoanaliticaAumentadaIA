"""Pruebas de las herramientas del agente (geoia.tools)."""

import folium
import pytest

from geoia.tools import HERRAMIENTAS

POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}


def test_cinco_herramientas_registradas():
    assert set(POR_NOMBRE) == {
        "listar_provincias",
        "mostrar_mapa_provincia",
        "describir_capa",
        "tabla_frecuencias",
        "zonas_con_mayor_tasa",
    }
    for herramienta in HERRAMIENTAS:
        assert herramienta.description.strip()
        assert herramienta.args_schema is not None


def test_listar_provincias():
    respuesta = POR_NOMBRE["listar_provincias"].invoke({})
    assert "01 · Azuay" in respuesta and len(respuesta.splitlines()) == 24


def test_mostrar_mapa_provincia_con_artefacto():
    mensaje = POR_NOMBRE["mostrar_mapa_provincia"].invoke(
        {"type": "tool_call", "id": "1", "name": "mostrar_mapa_provincia",
         "args": {"provincia": "Manabí"}}
    )
    assert "simulado" in mensaje.content and "Manabí" in mensaje.content
    assert isinstance(mensaje.artifact, folium.Map)


def test_describir_capa():
    respuesta = POR_NOMBRE["describir_capa"].invoke({"capa": "delitos_simulados"})
    assert "EPSG:4326" in respuesta and "10000" in respuesta


def test_tabla_frecuencias():
    respuesta = POR_NOMBRE["tabla_frecuencias"].invoke(
        {"capa": "delitos_simulados", "variable": "categoria"}
    )
    assert "contra la propiedad" in respuesta and "simulados" in respuesta
    filtrada = POR_NOMBRE["tabla_frecuencias"].invoke(
        {"capa": "delitos_simulados", "variable": "tipo", "provincia": "Loja"}
    )
    assert "hurto" in filtrada


def test_zonas_con_mayor_tasa():
    respuesta = POR_NOMBRE["zonas_con_mayor_tasa"].invoke(
        {"nivel": "parroquias", "provincia": "Pichincha"}
    )
    filas = [l for l in respuesta.splitlines() if l.startswith("| PICHINCHA")]
    assert len(filas) == 5


@pytest.mark.parametrize(
    ("nombre", "argumentos", "esperado"),
    [
        ("mostrar_mapa_provincia", {"provincia": "Atlantis"}, "Azuay"),
        ("describir_capa", {"capa": "barrios"}, "delitos_simulados"),
        ("tabla_frecuencias", {"capa": "delitos_simulados", "variable": "color"}, "categoria"),
        ("zonas_con_mayor_tasa", {"cantidad": 0}, "entre 1 y 20"),
        ("zonas_con_mayor_tasa", {"nivel": "barrios"}, "parroquias"),
    ],
)
def test_entradas_invalidas_responden_con_mensaje(nombre, argumentos, esperado):
    respuesta = POR_NOMBRE[nombre].invoke(argumentos)
    texto = respuesta if isinstance(respuesta, str) else respuesta[0]
    assert esperado in texto
