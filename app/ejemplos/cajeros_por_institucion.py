"""Página de referencia del taller del módulo 04: «Cajeros por institución».

Es la solución de la especificación de ejemplo (app/ejemplos/especificacion_taller.md) y pasa
los 6 puntos de la lista de chequeo. Solo usa funciones de geoia; todas las lecturas pasan por
st.cache_data.
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tratamiento as gt

MES = "2020-04-01"
TODAS = "Todas"

st.title("Cajeros por institución")
st.caption("Semáforo de calidad de coordenadas de abril de 2020 · datos simulados (modificados "
           "por el autor)")

if not (go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx").exists():
    st.warning(
        "Esta página necesita la carpeta **Data Points**. Descárguela desde el enlace de "
        "`datos/LEEME.md` y póngala en `datos/publicos/Data Points/`."
    )
    st.stop()


@st.cache_data(show_spinner="Cargando los cajeros…")
def cajeros():
    return gt.cargar_cajeros()


@st.cache_data(show_spinner=False)
def provincias():
    return gi.listar_provincias()


@st.cache_data(show_spinner=False)
def instituciones(codigo_provincia):
    datos = cajeros()
    return sorted(datos.loc[datos["codigo_provincia"] == codigo_provincia, "institucion"].unique())


@st.cache_data(show_spinner=False)
def resumen(codigo_provincia, institucion):
    datos = cajeros()
    return gt.resumen_semaforo(datos[datos["mes"] == MES], codigo_provincia, institucion)


def al_cambiar_provincia():
    st.session_state["institucion"] = TODAS


tabla = provincias()
nombres = tabla["provincia"].tolist()
with st.sidebar:
    provincia = st.selectbox("Provincia", nombres, index=nombres.index("Guayas"),
                             key="provincia", on_change=al_cambiar_provincia)
    codigo = tabla.loc[tabla["provincia"] == provincia, "codigo_provincia"].iloc[0]
    institucion = st.selectbox("Institución", [TODAS, *instituciones(codigo)], key="institucion")
elegida = None if institucion == TODAS else institucion

conteo = resumen(codigo, elegida).set_index("semaforo")
total = int(conteo["registros"].sum())
columnas = st.columns(3)
columnas[0].metric("Cajeros (abril)", f"{total:,}".replace(",", " "))
columnas[1].metric("En verde", f"{conteo.loc['verde', 'porcentaje']:.1f} %")
columnas[2].metric("En rojo", f"{conteo.loc['rojo', 'porcentaje']:.1f} %")

izquierda, derecha = st.columns([3, 2])
with izquierda:
    try:
        st_folium(gt.mapa_semaforo(cajeros(), codigo, elegida, MES), height=480,
                  use_container_width=True, returned_objects=[], key=f"cajeros_{codigo}_{institucion}")
    except gi.ErrorGeoIA as error:
        st.info(str(error))
with derecha:
    st.subheader("Semáforo")
    st.dataframe(conteo.reset_index(), hide_index=True, width="stretch")
