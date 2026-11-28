"""Prueba de humo del tablero (regla 32): arranca, sus páginas cargan y el agente ve sus
herramientas."""

from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia.tools import HERRAMIENTAS

ENTRADA = str(RAIZ / "app" / "main.py")
PAGINA_01 = str(RAIZ / "app" / "pages" / "01_introduccion.py")


def test_entrada_unica_arranca_en_la_portada():
    app = AppTest.from_file(ENTRADA, default_timeout=60).run()
    assert not app.exception
    textos = " ".join(i.value for i in app.info)
    assert "simulado" in textos


def test_navegacion_a_la_pagina_del_modulo_01():
    app = AppTest.from_file(ENTRADA, default_timeout=120).run()
    app.switch_page("pages/01_introduccion.py").run()
    assert not app.exception
    assert app.selectbox[0].value == "Pichincha"


def test_pagina_modulo_01_interacciones():
    app = AppTest.from_file(PAGINA_01, default_timeout=120).run()
    assert not app.exception
    app.selectbox[0].set_value("Galápagos").run()
    assert not app.exception
    app.radio[0].set_value("Parroquias").run()
    assert not app.exception


def test_no_se_usa_navegacion_automatica():
    texto = (RAIZ / "app" / "main.py").read_text(encoding="utf-8")
    assert "st.navigation" in texto and "st.Page" in texto
    assert not (RAIZ / "app" / "Inicio.py").exists()


def test_agente_ve_las_herramientas_del_modulo_01():
    assert len(HERRAMIENTAS) == 4
