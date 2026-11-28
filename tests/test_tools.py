"""Pruebas de las herramientas del agente (geoia.tools)."""

import folium
import pytest

from geoia.tools import HERRAMIENTAS

POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}


def test_herramientas_del_modulo_01():
    assert set(POR_NOMBRE) == {
        "listar_provincias",
        "mostrar_mapa_provincia",
        "describir_capa",
        "tabla_frecuencias",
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
