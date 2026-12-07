"""Entrada única del tablero GeoIA con Python (constitución, regla 2.1).

Arma el menú con st.Page y st.navigation y agrupa las páginas en secciones. No se usa la
navegación automática de la carpeta pages/.

Ejecutar desde la carpeta del curso:

    streamlit run app/main.py
"""

from pathlib import Path

import streamlit as st

PAGINAS = Path(__file__).resolve().parent / "pages"

st.set_page_config(page_title="GeoIA con Python", page_icon="🗺️", layout="wide")

#: Secciones del menú (Datos, Tablero, Asistente, Análisis). Cada módulo agrega su página a la
#: sección que le corresponde; una sección sin páginas no se muestra.
SECCIONES = {
    "": [
        st.Page(PAGINAS / "inicio.py", title="Inicio", icon="🏠", default=True),
    ],
    "Datos": [
        st.Page(PAGINAS / "01_introduccion.py", title="01 · Introducción", icon="📍"),
        st.Page(PAGINAS / "03_tratamiento.py", title="03 · Tratamiento", icon="🧹"),
    ],
    "Tablero": [
        st.Page(PAGINAS / "04_resumen.py", title="Resumen", icon="📊"),
        st.Page(PAGINAS / "04_mapa.py", title="Mapa", icon="🗺️"),
    ],
    "Asistente": [
        st.Page(PAGINAS / "05_asistente.py", title="Asistente", icon="💬"),
    ],
    "Análisis": [
        st.Page(PAGINAS / "02_operaciones.py", title="02 · Operaciones", icon="🗺️"),
        st.Page(PAGINAS / "06_accesibilidad.py", title="06 · Accesibilidad", icon="🚶"),
        st.Page(PAGINAS / "07_estadistica.py", title="07 · Estadística espacial", icon="📈"),
        st.Page(PAGINAS / "08_geoestadistica.py", title="08 · Geoestadística y ML", icon="🌧️"),
        st.Page(PAGINAS / "09_modelos.py", title="09 · Modelos predictivos", icon="🤖"),
    ],
}

# La página del taller del módulo 04 la crea cada participante; aparece solo si existe.
if (PAGINAS / "04_taller_cajeros.py").exists():
    SECCIONES["Tablero"].append(
        st.Page(PAGINAS / "04_taller_cajeros.py", title="Taller: cajeros", icon="🧩"))

navegacion = st.navigation({nombre: paginas for nombre, paginas in SECCIONES.items() if paginas})
navegacion.run()
