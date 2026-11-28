"""Página del módulo 01 · Introducción a la geoanalítica: lectura y chequeo de capas.

Solo usa funciones de geoia.introduccion (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi

NIVELES = {"Cantones": "cantones", "Parroquias": "parroquias"}


@st.cache_data(show_spinner="Cargando provincias…")
def provincias():
    return gi.listar_provincias()


@st.cache_data(show_spinner="Revisando la capa…")
def resumen(codigo: str, nivel: str):
    zonas = gi.filtrar_provincias(codigo, nivel=nivel)
    crs = gi.describir_crs(zonas)
    chequeo = gi.chequear_capa(zonas)
    area = gi.medir_area(gi.filtrar_provincias(codigo))["area_km2"].iloc[0]
    if nivel == "parroquias":
        conteo = gi.tabla_frecuencias(zonas, "canton")
    else:
        conteo = gi.tabla_frecuencias(gi.filtrar_provincias(codigo, nivel="parroquias"), "canton")
    return crs, chequeo, area, conteo


st.title("01 · Introducción a la geoanalítica")
st.caption("Lectura y chequeo de las capas oficiales del INEC (2012)")

tabla = provincias()
nombres = tabla["provincia"].tolist()
with st.sidebar:
    provincia = st.selectbox("Provincia", nombres, index=nombres.index("Pichincha"))
    etiqueta_nivel = st.radio("Dibujar", list(NIVELES))

codigo = tabla.loc[tabla["provincia"] == provincia, "codigo_provincia"].iloc[0]
nivel = NIVELES[etiqueta_nivel]

columna_mapa, columna_lateral = st.columns([3, 2])
with columna_mapa:
    mapa = gi.mapa_limites_provincia(codigo, nivel=nivel)
    st_folium(mapa, height=550, use_container_width=True, returned_objects=[],
              key=f"mapa_{codigo}_{nivel}")
    st.caption("Límites del INEC (2012). Mapa base © colaboradores de OpenStreetMap.")

crs, chequeo, area_km2, conteo = resumen(codigo, nivel)
with columna_lateral:
    st.subheader("¿Qué sistema de coordenadas usa este mapa?")
    st.write(crs["explicacion"])
    st.metric(f"Área de {provincia} (medida en EPSG:32717)", f"{area_km2:,.0f} km²")

    st.subheader(f"Chequeo de la capa de {etiqueta_nivel.lower()}")
    if chequeo["lista_para_usar"]:
        st.success(f"Lista para usarse: {chequeo['numero_elementos']} elementos, código único "
                   f"'{chequeo['columna_codigo']}' leído como texto, sin vacíos ni geometrías "
                   "inválidas.")
    else:
        for problema in chequeo["problemas"]:
            st.warning(problema)

    st.subheader("Parroquias por cantón")
    st.dataframe(conteo, hide_index=True, width="stretch")

with st.expander("¿Por qué se lee el código como texto?", expanded=False):
    st.markdown(
        "Los códigos del INEC empiezan con cero (Azuay es **01**). Si se leen como número, el "
        "cero se pierde y '01' se vuelve 1: los cruces entre capas fallan. Por eso los códigos "
        "de provincia (2 dígitos), cantón (4) y parroquia (6) se leen siempre como texto."
    )
