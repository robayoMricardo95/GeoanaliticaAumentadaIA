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


# ---------------------------------------------------------------- Módulo 04

PAGINA_RESUMEN = str(RAIZ / "app" / "pages" / "04_resumen.py")
PAGINA_MAPA = str(RAIZ / "app" / "pages" / "04_mapa.py")
PAGINA_ASISTENTE = str(RAIZ / "app" / "pages" / "05_asistente.py")


def test_menu_tiene_las_cuatro_secciones():
    texto = (RAIZ / "app" / "main.py").read_text(encoding="utf-8")
    for seccion in ('"Datos"', '"Tablero"', '"Asistente"', '"Análisis"'):
        assert seccion in texto
    for pagina in ("04_resumen.py", "04_mapa.py", "05_asistente.py", "01_introduccion.py",
                   "02_operaciones.py", "03_tratamiento.py"):
        assert pagina in texto
    portada = (RAIZ / "app" / "pages" / "inicio.py").read_text(encoding="utf-8")
    assert "desde el\nmódulo 05" in portada and "05_asistente.py" in portada


def test_pagina_resumen():
    app = AppTest.from_file(PAGINA_RESUMEN, default_timeout=240).run()
    assert not app.exception
    if not HAY_DATA_POINTS:
        assert any("LEEME" in w.value for w in app.warning)
        return
    from geoia import tablero as gb

    app.selectbox(key="provincia").set_value("Guayas").run()
    assert not app.exception
    esperado = f"{gb.indicadores('09')['incidentes']:,}".replace(",", " ")
    assert app.metric[0].value == esperado
    app.selectbox(key="provincia").set_value("Galápagos").run()
    assert app.metric[1].value == "sin población"


def test_pagina_mapa_cadena_clic_y_vistas(tmp_path):
    app = AppTest.from_file(PAGINA_MAPA, default_timeout=240)
    app.session_state["ruta_vistas"] = str(tmp_path / "vistas.sqlite")
    app.run()
    assert not app.exception
    if not HAY_DATA_POINTS:
        assert any("LEEME" in w.value for w in app.warning)
        return
    from geoia import tablero as gb

    # filtros en cadena
    app.selectbox(key="canton").set_value("Quito").run()
    inicio = time.perf_counter()
    app.selectbox(key="provincia").set_value("Azuay").run()
    assert time.perf_counter() - inicio < 5                     # SC-001
    assert not app.exception
    assert app.selectbox(key="canton").value == "Todos"        # se reinició
    validos = set(gb.opciones_cantones("Azuay")["nombre"]) | {"Todos"}
    assert set(app.selectbox(key="canton").options) <= validos  # SC-003
    # el clic en una parroquia (lo que hace st_folium) se simula en el estado de la sesión
    app.selectbox(key="provincia").set_value("Pichincha").run()
    app.session_state["parroquia_clic"] = "170150"
    app.run()
    assert not app.exception
    assert app.metric[0].label == "Incidentes en Quito"
    app.button(key="ver_todo").click().run()
    assert app.session_state["parroquia_clic"] is None
    # guardar una vista y recuperarla en una sesión nueva
    app.selectbox(key="canton").set_value("Quito").run()
    app.text_input(key="nombre_vista").set_value("Quito de prueba").run()
    app.button(key="guardar_vista").click().run()
    assert any("guardada" in s.value for s in app.success)
    nueva = AppTest.from_file(PAGINA_MAPA, default_timeout=240)
    nueva.session_state["ruta_vistas"] = str(tmp_path / "vistas.sqlite")
    nueva.run()
    nueva.selectbox(key="provincia").set_value("Loja").run()
    nueva.selectbox(key="vista_elegida").set_value("Quito de prueba").run()
    assert not nueva.exception
    assert nueva.selectbox(key="provincia").value == "Pichincha"
    assert nueva.selectbox(key="canton").value == "Quito"      # SC-008


def test_pagina_asistente_con_y_sin_clave(monkeypatch):
    texto = (RAIZ / "app" / "pages" / "05_asistente.py").read_text(encoding="utf-8")
    assert "langchain" not in texto and "anthropic" not in texto.lower().replace(
        "anthropic_api_key", "")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    app = AppTest.from_file(PAGINA_ASISTENTE, default_timeout=60).run()
    assert not app.exception and any("módulo 05" in i.value for i in app.info)
    assert any(".env" in w.value for w in app.warning)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "clave-de-prueba")
    app = AppTest.from_file(PAGINA_ASISTENTE, default_timeout=60).run()
    assert not app.exception and app.success
