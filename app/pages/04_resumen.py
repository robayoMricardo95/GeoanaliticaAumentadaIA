"""Página Resumen del tablero (módulo 04): los números grandes de cada provincia.

Solo usa funciones de geoia (constitución, regla 5); todas las lecturas pasan por
st.cache_data.
"""

import streamlit as st

from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tablero as gb

st.title("Resumen")
st.caption("Los números grandes de cada provincia, con las mismas cifras de los módulos 02 y 03")

if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    st.warning(
        "Esta página necesita la carpeta **Data Points**. Descárguela desde el enlace de "
        "`datos/LEEME.md` y póngala en `datos/publicos/Data Points/`."
    )
    st.stop()


@st.cache_data(show_spinner=False)
def provincias():
    return gi.listar_provincias()


@st.cache_data(show_spinner="Calculando los indicadores…")
def indicadores(codigo):
    return gb.indicadores(codigo)


@st.cache_data(show_spinner=False)
def ranking():
    return gb.ranking_tasas()


@st.cache_data(show_spinner=False)
def frecuencias(codigo):
    return gb.frecuencias_seleccion(codigo)


tabla = provincias()
nombres = tabla["provincia"].tolist()
with st.sidebar:
    provincia = st.selectbox("Provincia", nombres, index=nombres.index("Pichincha"),
                             key="provincia")
codigo = tabla.loc[tabla["provincia"] == provincia, "codigo_provincia"].iloc[0]
datos = indicadores(codigo)

columnas = st.columns(4)
columnas[0].metric("Incidentes", f"{datos['incidentes']:,}".replace(",", " "))
columnas[0].caption("simulado")
if datos["tasa"] is None:
    columnas[1].metric("Tasa por 100 000 hab.", "sin población")
else:
    columnas[1].metric("Tasa por 100 000 hab.", f"{datos['tasa']:,.1f}".replace(",", " "),
                       f"puesto {datos['puesto']} de {datos['provincias_con_tasa']}",
                       delta_color="off")
columnas[1].caption("simulado · población INEC 2017")
columnas[2].metric("Delito más frecuente", (datos["delito_mas_frecuente"] or "—").capitalize())
columnas[2].caption("simulado")
verde = datos["porcentaje_cajeros_verde"]
columnas[3].metric("Cajeros en verde", "—" if verde is None else f"{verde:.1f} %")
columnas[3].caption("semáforo de calidad · abril 2020 · modificado por el autor")

izquierda, derecha = st.columns(2)
with izquierda:
    st.subheader("Provincias por tasa")
    st.dataframe(ranking(), hide_index=True, width="stretch", height=360)
with derecha:
    st.subheader(f"Tipos de delito en {provincia}")
    st.dataframe(frecuencias(codigo)[["categoria", "frecuencia_absoluta", "frecuencia_relativa"]],
                 hide_index=True, width="stretch", height=360)

st.caption("Incidentes simulados (base del curso modificada por el autor). La tasa se calcula "
           "por provincia porque la población del INEC 2017 es provincial.")
