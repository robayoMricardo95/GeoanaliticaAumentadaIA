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
PAGINA_06 = str(RAIZ / "app" / "pages" / "06_accesibilidad.py")
PAGINA_07 = str(RAIZ / "app" / "pages" / "07_estadistica.py")
PAGINA_08 = str(RAIZ / "app" / "pages" / "08_geoestadistica.py")
PAGINA_09 = str(RAIZ / "app" / "pages" / "09_modelos.py")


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
    assert len(HERRAMIENTAS) == 25    # 11 + 4 + 3 + 4 de geoestadística + 3 de modelos predictivos


# ---------------------------------------------------------------- Módulo 04

PAGINA_RESUMEN = str(RAIZ / "app" / "pages" / "04_resumen.py")
PAGINA_MAPA = str(RAIZ / "app" / "pages" / "04_mapa.py")
PAGINA_ASISTENTE = str(RAIZ / "app" / "pages" / "05_asistente.py")


def test_menu_tiene_las_cuatro_secciones():
    texto = (RAIZ / "app" / "main.py").read_text(encoding="utf-8")
    for seccion in ('"Datos"', '"Tablero"', '"Asistente"', '"Análisis"'):
        assert seccion in texto
    for pagina in ("04_resumen.py", "04_mapa.py", "05_asistente.py", "01_introduccion.py",
                   "02_operaciones.py", "03_tratamiento.py", "06_accesibilidad.py", "07_estadistica.py",
                   "08_geoestadistica.py", "09_modelos.py"):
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


def test_pagina_asistente_sin_clave(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    app = AppTest.from_file(PAGINA_ASISTENTE, default_timeout=60).run()
    assert not app.exception
    assert any("clave" in i.value for i in app.info)
    assert any(".env" in w.value for w in app.warning)


GUION_CHAT = {
    "coordinador": [("herramienta", "datos_y_mapas", {"pregunta": "provincias del Ecuador"}),
                    ("responder", "El Ecuador tiene 24 provincias.")],
    "especialista": [("herramienta", "listar_provincias", {}),
                     ("responder", "Son 24 provincias.")],
}


def test_chat_con_modelo_de_ensayo_y_memoria(tmp_path):
    base = str(tmp_path / "agente.sqlite")
    app = AppTest.from_file(PAGINA_ASISTENTE, default_timeout=120)
    app.session_state["modelo_ensayo"] = GUION_CHAT
    app.session_state["ruta_memoria"] = base
    app.run()
    assert not app.exception
    app.chat_input(key="pregunta").set_value("¿Cuántas provincias tiene el Ecuador?").run()
    assert not app.exception
    textos = [m.markdown[0].value for m in app.chat_message if m.markdown]
    assert "El Ecuador tiene 24 provincias." in textos
    assert any(e.label == "Herramientas usadas" for e in app.expander)
    assert "listar_provincias" in app.dataframe[-1].value["herramientas"].iloc[0]  # historial
    # sesión nueva: la conversación sigue en la lista (SC-004)
    nueva = AppTest.from_file(PAGINA_ASISTENTE, default_timeout=120)
    nueva.session_state["modelo_ensayo"] = GUION_CHAT
    nueva.session_state["ruta_memoria"] = base
    nueva.run()
    lista = nueva.selectbox(key="conversacion_elegida")
    assert len(lista.options) == 2
    lista.set_value(lista.options[1]).run()
    textos = [m.markdown[0].value for m in nueva.chat_message if m.markdown]
    assert "¿Cuántas provincias tiene el Ecuador?" in textos


def test_pagina_asistente_pasa_la_lista_de_chequeo():
    from geoia import tablero as gb

    assert gb.revisar_pagina(PAGINA_ASISTENTE).attrs["aprobada"]


# ---------------------------------------------------------------- Módulo 06


def test_pagina_accesibilidad_cambia_con_los_minutos():
    app = AppTest.from_file(PAGINA_06, default_timeout=240).run()
    assert not app.exception
    antes = app.metric[2].value
    app.select_slider[0].set_value(5).run()
    assert not app.exception
    assert app.metric[2].value != antes                              # cambia el porcentaje
    app.radio(key="modo").set_value("En auto (sin tráfico)").run()
    assert not app.exception


def test_pagina_accesibilidad_ruta_y_errores():
    app = AppTest.from_file(PAGINA_06, default_timeout=240).run()
    assert any("m" in m.value for m in app.metric[3:])                # métricas de la ruta
    app.text_input(key="origen").set_value("-2.19, -79.88").run()
    assert not app.exception
    assert any("fuera de Quito urbano" in e.value for e in app.error)


def test_pagina_accesibilidad_sin_datos(monkeypatch, tmp_path):
    from geoia import accesibilidad as ga6

    monkeypatch.setattr(ga6, "CARPETA_REDES", tmp_path)
    app = AppTest.from_file(PAGINA_06, default_timeout=120).run()
    assert not app.exception
    assert any("descargar_redes.py" in w.value for w in app.warning)


def test_pagina_accesibilidad_pasa_la_lista_de_chequeo():
    from geoia import tablero as gb

    revision = gb.revisar_pagina(PAGINA_06)
    assert revision.attrs["aprobada"], revision.to_string()


# ---------------------------------------------------------------- Módulo 07


def test_pagina_estadistica_cambia_con_el_criterio():
    app = AppTest.from_file(PAGINA_07, default_timeout=300).run()
    assert not app.exception
    if not HAY_DATA_POINTS:
        assert any("LEEME" in w.value for w in app.warning)
        return
    antes = app.metric[0].value
    app.radio(key="criterio").set_value("5 vecinos más cercanos").run()
    assert not app.exception
    assert app.metric[0].value != antes                               # cambia el I de Moran
    app.radio(key="metodo").set_value("Getis-Ord (calientes y frías)").run()
    app.toggle(key="corregir").set_value(True).run()
    assert not app.exception


def test_pagina_estadistica_grupos_de_puntos():
    app = AppTest.from_file(PAGINA_07, default_timeout=300).run()
    if not HAY_DATA_POINTS:
        return
    antes = [m.value for m in app.metric if m.label == "Grupos"]
    app.select_slider(key="tamano").set_value(50).run()
    assert not app.exception
    assert [m.value for m in app.metric if m.label == "Grupos"] != antes


def test_pagina_estadistica_pasa_la_lista_de_chequeo():
    from geoia import tablero as gb

    revision = gb.revisar_pagina(PAGINA_07)
    assert revision.attrs["aprobada"], revision.to_string()


# ---------------------------------------------------------------- Módulo 08


def test_pagina_geoestadistica_cambia_con_el_modelo():
    app = AppTest.from_file(PAGINA_08, default_timeout=300).run()
    assert not app.exception
    antes = app.metric[0].value                                       # rango del variograma
    app.radio(key="modelo").set_value("Exponencial").run()
    assert not app.exception
    assert app.metric[0].value != antes
    app.radio(key="mostrar").set_value("Incertidumbre").run()
    app.radio(key="variable").set_value("Temperatura media (°C)").run()
    assert not app.exception
    assert any("°C" in m.value for m in app.metric)


def test_pagina_geoestadistica_punto_y_quito():
    app = AppTest.from_file(PAGINA_08, default_timeout=300).run()
    app.number_input(key="latitud").set_value(-12.0).run()            # Lima: fuera del país
    assert any("fuera de Ecuador" in e.value for e in app.error)
    app.number_input(key="latitud").set_value(-0.2105).run()
    app.radio(key="zona").set_value("Quito (cantón y 15 km)").run()
    assert not app.exception
    assert any("estaciones" in w.value for w in app.warning)          # advertencia de pocas


def test_pagina_geoestadistica_machine_learning():
    app = AppTest.from_file(PAGINA_08, default_timeout=300).run()
    app.radio(key="variable").set_value("Temperatura media (°C)").run()
    app.radio(key="modelo_ml").set_value("XGBoost").run()
    assert not app.exception
    assert any("Gana" in c.value for c in app.caption)


def test_pagina_geoestadistica_pasa_la_lista_de_chequeo():
    from geoia import tablero as gb

    revision = gb.revisar_pagina(PAGINA_08)
    assert revision.attrs["aprobada"], revision.to_string()


# ---------------------------------------------------------------- Módulo 09


def test_pagina_modelos_competencia_y_shap():
    app = AppTest.from_file(PAGINA_09, default_timeout=600).run()
    assert not app.exception
    assert any(m.label == "Gana con la nota honesta" for m in app.metric)
    app.text_input(key="zona").set_value("Atlantis").run()
    assert any("No encontré" in e.value for e in app.error)
    app.radio(key="capas").set_value(2).run()
    assert not app.exception


def test_pagina_modelos_pasa_la_lista_de_chequeo():
    from geoia import tablero as gb

    revision = gb.revisar_pagina(PAGINA_09)
    assert revision.attrs["aprobada"], revision.to_string()
