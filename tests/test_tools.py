"""Pruebas de las herramientas del agente (geoia.tools)."""

from pathlib import Path

import folium
import pytest
from conftest import requiere_data_points

from geoia.tools import HERRAMIENTAS

HAY_OSM = Path(__file__).resolve().parent.parent.joinpath(
    "datos", "publicos", "OSM", "colegios.gpkg").exists()

POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}


def test_herramientas_registradas():
    nombres = [h.name for h in HERRAMIENTAS]
    # Las del módulo 01 van primero y no cambian de orden (regla 29).
    assert nombres[:4] == ["listar_provincias", "mostrar_mapa_provincia", "describir_capa",
                           "tabla_frecuencias"]
    assert nombres[4:] == ["contar_por_zona", "calcular_tasa", "zona_de_influencia",
                           "mostrar_mapa_incidentes"]
    for herramienta in HERRAMIENTAS:
        assert herramienta.description.strip()
        assert herramienta.args_schema is not None


def test_listar_provincias():
    respuesta = POR_NOMBRE["listar_provincias"].invoke({})
    assert "01 · Azuay" in respuesta and len(respuesta.splitlines()) == 24


def test_mostrar_mapa_provincia_con_artefacto():
    mensaje = POR_NOMBRE["mostrar_mapa_provincia"].invoke(
        {"type": "tool_call", "id": "1", "name": "mostrar_mapa_provincia",
         "args": {"provincia": "Manabí", "nivel": "parroquias"}}
    )
    assert "Manabí" in mensaje.content and "parroquias" in mensaje.content
    assert "km²" in mensaje.content
    assert isinstance(mensaje.artifact, folium.Map)


def test_describir_capa_incluye_chequeo():
    respuesta = POR_NOMBRE["describir_capa"].invoke({"capa": "parroquias"})
    assert "EPSG:4326" in respuesta and "1040" in respuesta
    assert "codigo_parroquia" in respuesta and "lista para usarse" in respuesta


def test_tabla_frecuencias():
    respuesta = POR_NOMBRE["tabla_frecuencias"].invoke(
        {"capa": "parroquias", "variable": "canton", "provincia": "Loja"}
    )
    assert "LOJA" in respuesta and "frecuencia_absoluta" in respuesta


@pytest.mark.parametrize(
    ("nombre", "argumentos", "esperado"),
    [
        ("mostrar_mapa_provincia", {"provincia": "Atlantis"}, "Azuay"),
        ("mostrar_mapa_provincia", {"provincia": "Loja", "nivel": "barrios"}, "parroquias"),
        ("describir_capa", {"capa": "barrios"}, "cafeterias_simuladas"),
        ("tabla_frecuencias", {"capa": "parroquias", "variable": "color"}, "canton"),
        ("tabla_frecuencias", {"capa": "cafeterias_simuladas", "variable": "nombre",
                               "provincia": "Loja"}, "no tiene provincia"),
    ],
)
def test_entradas_invalidas_responden_con_mensaje(nombre, argumentos, esperado):
    respuesta = POR_NOMBRE[nombre].invoke(argumentos)
    texto = respuesta if isinstance(respuesta, str) else respuesta[0]
    assert esperado in texto


def test_herramientas_no_escriben_en_datos(tmp_path, monkeypatch):
    """Regla 21.1: aunque falten las copias de trabajo, ninguna herramienta crea archivos."""
    from geoia import introduccion as gi

    monkeypatch.setattr(gi, "DATOS_GENERADOS", tmp_path)
    gi._leer_limites.cache_clear()
    try:
        POR_NOMBRE["describir_capa"].invoke({"capa": "cantones"})
        POR_NOMBRE["mostrar_mapa_provincia"].invoke(
            {"type": "tool_call", "id": "2", "name": "mostrar_mapa_provincia",
             "args": {"provincia": "Loja"}}
        )
        assert list(tmp_path.iterdir()) == []
    finally:
        gi._leer_limites.cache_clear()


# ---------------------------------------------------------------- Módulo 02


@requiere_data_points
def test_contar_por_zona():
    respuesta = POR_NOMBRE["contar_por_zona"].invoke(
        {"nivel": "parroquias", "provincia": "Guayas", "tipo_delito": "HURTO", "cantidad": 3})
    assert "simulados" in respuesta and "Guayaquil" in respuesta


@requiere_data_points
def test_calcular_tasa():
    respuesta = POR_NOMBRE["calcular_tasa"].invoke({"tipo_delito": "ROBO A PERSONAS"})
    assert "100 000" in respuesta and "INEC 2017" in respuesta


@requiere_data_points
@pytest.mark.skipif(not HAY_OSM, reason="Faltan las capas de datos/publicos/OSM")
def test_zona_de_influencia_con_artefacto():
    mensaje = POR_NOMBRE["zona_de_influencia"].invoke(
        {"type": "tool_call", "id": "3", "name": "zona_de_influencia",
         "args": {"lugar": "colegios", "metros": 300}})
    assert "a menos de 300 m" in mensaje.content and "simulados" in mensaje.content
    assert isinstance(mensaje.artifact, folium.Map)


@requiere_data_points
def test_mostrar_mapa_incidentes_con_artefacto():
    mensaje = POR_NOMBRE["mostrar_mapa_incidentes"].invoke(
        {"type": "tool_call", "id": "4", "name": "mostrar_mapa_incidentes",
         "args": {"provincia": "Pichincha", "tipo_mapa": "calor"}})
    assert "Pichincha" in mensaje.content and isinstance(mensaje.artifact, folium.Map)


@pytest.mark.parametrize(
    ("nombre", "argumentos", "esperado"),
    [
        ("contar_por_zona", {"tipo_delito": "VOLAR"}, "HURTO"),
        ("calcular_tasa", {"cantidad": 0}, "mayor o igual a 1"),
        ("zona_de_influencia", {"metros": 5}, "mayor o igual a 50"),
        ("mostrar_mapa_incidentes", {"provincia": "Loja", "tipo_mapa": "barras"}, "calor"),
    ],
)
def test_entradas_invalidas_modulo_02(nombre, argumentos, esperado):
    respuesta = POR_NOMBRE[nombre].invoke(argumentos)
    texto = respuesta if isinstance(respuesta, str) else respuesta[0]
    assert esperado in texto


@requiere_data_points
def test_herramientas_02_no_escriben_en_datos(tmp_path, monkeypatch):
    from geoia import introduccion as gi
    from geoia import operaciones as go

    monkeypatch.setattr(gi, "DATOS_GENERADOS", tmp_path)
    monkeypatch.setattr(go, "DATOS_GENERADOS", tmp_path)
    go._incidentes.cache_clear()
    go._encuesta.cache_clear()
    try:
        POR_NOMBRE["calcular_tasa"].invoke({})
        assert list(tmp_path.iterdir()) == []
    finally:
        go._incidentes.cache_clear()
