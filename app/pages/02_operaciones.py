"""Página del módulo 02 · Datos y operaciones espaciales.

Solo usa funciones de geoia.operaciones (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi
from geoia import operaciones as go

TIPOS_DE_MAPA = {
    "Tasa por provincia (coroplético)": "coropletico",
    "Puntos": "puntos",
    "Grupos": "grupos",
    "Calor": "calor",
}
CORTES = {"Cuantiles": "quantiles", "Intervalos iguales": "equalinterval",
          "Cortes naturales": "naturalbreaks"}

st.title("02 · Datos y operaciones espaciales")
st.caption("Incidentes **simulados** contados por la zona a la que pertenecen · población INEC 2017")

if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    st.warning(
        "Esta página necesita la carpeta **Data Points**. Descárguela desde el enlace de "
        "`datos/LEEME.md` y póngala en `datos/publicos/Data Points/`."
    )
    st.stop()


@st.cache_data(show_spinner="Preparando los incidentes (la primera vez tarda unos segundos)…")
def ranking(tipo_delito):
    tabla = go.tasas_por_provincia(tipo_delito)
    return tabla.drop(columns="geometry")[["nombre_visible", "incidentes", "poblacion", "tasa"]]


@st.cache_data(show_spinner="Contando por parroquia…")
def parroquias_top(codigo, tipo_delito):
    conteo = go.contar_por_zona("parroquias", codigo, tipo_delito)
    return (conteo.drop(columns="geometry").sort_values("incidentes", ascending=False)
            .head(10)[["nombre_visible", "canton", "incidentes"]])


@st.cache_data(show_spinner=False)
def frecuencias(codigo):
    tabla = go.cargar_incidentes(reparados=False)
    return go.tabla_frecuencias(tabla[tabla["codigo_provincia"] == codigo], "delito").head(10)


provincias = gi.listar_provincias()
nombres = provincias["provincia"].tolist()
with st.sidebar:
    provincia = st.selectbox("Provincia", nombres, index=nombres.index("Pichincha"))
    delito = st.selectbox("Tipo de delito", ["Todos", *go.tipos_de_delito()])
    etiqueta_mapa = st.radio("Tipo de mapa", list(TIPOS_DE_MAPA))
    etiqueta_corte = st.radio("Corte de colores", list(CORTES),
                              disabled=TIPOS_DE_MAPA[etiqueta_mapa] != "coropletico")

codigo = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
tipo_delito = None if delito == "Todos" else delito
tipo_mapa = TIPOS_DE_MAPA[etiqueta_mapa]

columna_mapa, columna_lateral = st.columns([3, 2])
with columna_mapa:
    mapa = go.mapa_incidentes(codigo, tipo_delito, tipo_mapa, CORTES[etiqueta_corte])
    st_folium(mapa, height=550, use_container_width=True, returned_objects=[],
              key=f"m02_{codigo}_{delito}_{tipo_mapa}_{etiqueta_corte}")
    if getattr(mapa, "aviso", ""):
        st.caption(mapa.aviso)
    st.caption("Incidentes simulados (base del curso modificada por el autor). Mapa base © "
               "colaboradores de OpenStreetMap.")

with columna_lateral:
    st.subheader("Provincias por tasa (por 100 000 hab.)")
    st.dataframe(ranking(tipo_delito), hide_index=True, width="stretch", height=280)
    st.subheader(f"Parroquias de {provincia} con más incidentes")
    st.dataframe(parroquias_top(codigo, tipo_delito), hide_index=True, width="stretch")
    st.subheader("Tipos de delito más frecuentes")
    st.dataframe(frecuencias(codigo), hide_index=True, width="stretch")

with st.expander("¿Por qué contamos por la zona a la que pertenece cada incidente?"):
    st.markdown(
        "Cada incidente dice a qué provincia, cantón, parroquia y subcircuito pertenece. "
        "Contamos con esa información (como en los scripts del curso anterior) y unimos el "
        "conteo al mapa **por código**. La tasa por 100 000 habitantes se calcula por provincia, "
        "porque es donde tenemos la población del INEC."
    )
