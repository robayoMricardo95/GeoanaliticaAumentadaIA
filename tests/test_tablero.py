"""Prueba de humo del tablero: arranca, sus páginas cargan y el agente ve sus herramientas."""

from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia.tools import HERRAMIENTAS

PORTADA = str(RAIZ / "app" / "Inicio.py")
PAGINA_01 = str(RAIZ / "app" / "pages" / "01_introduccion.py")


def test_portada_arranca():
    app = AppTest.from_file(PORTADA, default_timeout=60).run()
    assert not app.exception
    textos = " ".join(i.value for i in app.info)
    assert "simulado" in textos


def test_pagina_modulo_01():
    app = AppTest.from_file(PAGINA_01, default_timeout=120).run()
    assert not app.exception
    assert app.selectbox[0].value == "Pichincha"
    app.selectbox[0].set_value("Galápagos").run()
    assert not app.exception
    app.radio[0].set_value("Número de delitos").run()
    assert not app.exception


def test_agente_ve_las_cinco_herramientas():
    assert len(HERRAMIENTAS) == 5
