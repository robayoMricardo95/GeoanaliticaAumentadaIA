"""Página del módulo 01 · Introducción a la geoanalítica.

Solo usa funciones de geoia.introduccion (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi

st.set_page_config(page_title="01 · Introducción", page_icon="📍", layout="wide")


@st.cache_data(show_spinner="Cargando provincias…")
def provincias():
    return gi.listar_provincias()


@st.cache_data(show_spinner="Preparando el resumen…")
def resumen(codigo: str):
    datos = gi.describir_crs(gi.cargar_limites("provincias", simplificado=True))
    area = gi.medir_area(gi.filtrar_provincias(codigo))["area_km2"].iloc[0]
    ranking = gi.zonas_con_mayor_tasa("parroquias", codigo, 5)
    delitos = gi.simular_delitos()
    frecuencias = gi.tabla_frecuencias(delitos[delitos["codigo_provincia"] == codigo],
                                       "categoria")
    return datos, area, ranking, frecuencias


st.title("01 · Introducción a la geoanalítica")
st.caption("Delitos **simulados** por cantón: ¿conteo o tasa?")

tabla = provincias()
nombres = tabla["provincia"].tolist()
with st.sidebar:
    provincia = st.selectbox("Provincia", nombres, index=nombres.index("Pichincha"))
    color = st.radio("Colorear por", ["Tasa por 100 000 hab.", "Número de delitos"])
    con_delitos = st.checkbox("Mostrar delitos simulados", value=True)

codigo = tabla.loc[tabla["provincia"] == provincia, "codigo_provincia"].iloc[0]
color_por = "tasa" if color.startswith("Tasa") else "conteo"

columna_mapa, columna_lateral = st.columns([3, 2])
with columna_mapa:
    mapa = gi.mapa_provincia(codigo, color_por=color_por, con_delitos=con_delitos)
    st_folium(mapa, height=550, use_container_width=True, returned_objects=[],
              key=f"mapa_{codigo}_{color_por}_{con_delitos}")
    st.caption("Datos simulados. Mapa base © colaboradores de OpenStreetMap.")

crs, area_km2, ranking, frecuencias = resumen(codigo)
with columna_lateral:
    st.subheader("¿Qué sistema de coordenadas usa este mapa?")
    st.write(crs["explicacion"])
    st.metric(f"Área de {provincia} (medida en EPSG:32717)", f"{area_km2:,.0f} km²")

    st.subheader("Parroquias con mayor tasa (simulado)")
    vista = ranking[["canton", "parroquia", "delitos", "poblacion", "tasa", "aviso"]]
    st.dataframe(vista, hide_index=True, width="stretch")

    st.subheader("Delitos por categoría (simulado)")
    st.dataframe(frecuencias, hide_index=True, width="stretch")

with st.expander("¿Conteo o tasa?", expanded=False):
    st.markdown(
        "Decir que Quito tiene más robos que Puerto Quito es como decir que una familia de "
        "diez come más arroz que una de dos: es cierto, pero no dice quién come más por "
        "persona. La **tasa por 100 000 habitantes** divide los casos para la población y "
        "permite comparar zonas de distinto tamaño."
    )
