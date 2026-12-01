"""Prueba de humo del tablero (regla 32): arranca, sus páginas cargan y el agente ve sus
herramientas."""

import time

from streamlit.testing.v1 import AppTest

from conftest import HAY_DATA_POINTS

from geoia import RAIZ
from geoia.tools import HERRAMIENTAS

ENTRADA = str(RAIZ / "app" / "main.py")
PAGINA_01 = str(RAIZ / "app" / "pages" / "01_introduccion.py")
PAGINA_02 = str(RAIZ / "app" / "pages" / "02_operaciones.py")
PAGINA_03 = str(RAIZ / "app" / "pages" / "03_tratamiento.py")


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


def test_navegacion_a_la_pagina_del_modulo_02():
    app = AppTest.from_file(ENTRADA, default_timeout=180).run()
    app.switch_page("pages/02_operaciones.py").run()
    assert not app.exception


def test_pagina_modulo_02_tipos_de_mapa():
    app = AppTest.from_file(PAGINA_02, default_timeout=240).run()
    assert not app.exception
    if not HAY_DATA_POINTS:
        assert any("LEEME" in w.value for w in app.warning)
        return
    for tipo in ["Puntos", "Grupos", "Calor", "Tasa por provincia (coroplético)"]:
        app.radio[0].set_value(tipo).run()
        assert not app.exception, tipo
    app.selectbox[1].set_value("HURTO").run()
    assert not app.exception


def test_navegacion_a_la_pagina_del_modulo_03():
    app = AppTest.from_file(ENTRADA, default_timeout=180).run()
    app.switch_page("pages/03_tratamiento.py").run()
    assert not app.exception


def test_pagina_modulo_03_semaforo_y_direccion():
    app = AppTest.from_file(PAGINA_03, default_timeout=240).run()
    assert not app.exception
    if not HAY_DATA_POINTS:
        assert any("LEEME" in w.value for w in app.warning)
        assert app.text_input(key="direccion").value
        return
    assert app.selectbox(key="provincia").value == "Guayas"
    inicio = time.perf_counter()
    app.selectbox(key="provincia").set_value("Pichincha").run()
    assert not app.exception
    assert time.perf_counter() - inicio < 5                     # SC-008
    app.text_input(key="direccion").set_value("Av. 10 de Agosto y Cuero y Caicedo").run()
    assert not app.exception
    assert any("10 DE AGOSTO" in m.value for m in app.markdown)
    assert any("simulado" in c.value for c in app.caption)


def test_agente_ve_todas_las_herramientas():
    assert len(HERRAMIENTAS) == 11
