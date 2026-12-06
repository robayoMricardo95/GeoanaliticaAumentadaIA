"""Página del módulo 07 · Estadística espacial.

Solo usa funciones de geoia.estadistica (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import ErrorGeoIA
from geoia import estadistica as ge
from geoia import operaciones as go

CRITERIOS = {"Reina (lado o esquina)": "reina", "Torre (solo lado)": "torre",
             "5 vecinos más cercanos": "knn", "A menos de 10 km": "distancia"}
METODOS = {"LISA (calientes, frías y atípicas)": "lisa", "Getis-Ord (calientes y frías)": "getis"}

st.title("07 · Estadística espacial")
st.caption("¿Los incidentes se agrupan de verdad o es casualidad? · incidentes **simulados** · "
           "población INEC, Censo 2022, por parroquia")

if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    st.warning("Esta página necesita la carpeta **Data Points**. Descárguela desde el enlace de "
               "`datos/LEEME.md` y póngala en `datos/publicos/Data Points/`.")
    st.stop()
if not ge.ARCHIVO_PARROQUIAS.exists():
    st.warning("Falta la población por parroquia. Viene con el repositorio; si se borró, vuelva a "
               "generarla con `python scripts/preparar_censo.py --nivel parroquia` (ver "
               "`datos/FUENTES.md`).")
    st.stop()


@st.cache_data(show_spinner="Calculando el I de Moran…")
def moran(tipo_delito, criterio):
    return ge.moran_global(tipo_delito=tipo_delito, criterio=criterio)


@st.cache_data(show_spinner="Calculando los indicadores locales (unos segundos)…")
def local(tipo_delito, criterio, metodo, corregir):
    funcion = ge.lisa if metodo == "lisa" else ge.getis_ord
    resultado = funcion(tipo_delito=tipo_delito, criterio=criterio, corregir=corregir)
    return resultado


@st.cache_data(show_spinner="Buscando grupos de puntos…")
def grupos(tipo_delito, tamano_minimo):
    return ge.clusters_puntos(tipo_delito, tamano_minimo)


with st.sidebar:
    delito = st.selectbox("Tipo de delito", ["Todos", *go.tipos_de_delito()], key="delito")
    etiqueta_criterio = st.radio("¿Quién es vecino?", list(CRITERIOS), key="criterio")

tipo_delito = None if delito == "Todos" else delito
criterio = CRITERIOS[etiqueta_criterio]
pestana_moran, pestana_local, pestana_puntos = st.tabs(
    ["¿Se agrupan? (Moran)", "¿Dónde? (LISA y Getis-Ord)", "Grupos de puntos (HDBSCAN)"])

with pestana_moran:
    try:
        resultado = moran(tipo_delito, criterio)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("I de Moran", ge._coma(resultado["I"]))
        c2.metric("Si fuera azar", ge._coma(resultado["esperado"]))
        c3.metric("p-valor (una cola)", ge._coma(resultado["p_valor"]))
        st.info(resultado["interpretacion"])
        st.pyplot(ge.diagrama_moran(tipo_delito=tipo_delito, criterio=criterio))
        st.caption(f"{resultado['zonas']} parroquias de Ecuador continental · "
                   f"{resultado['permutaciones']} permutaciones · islas excluidas: "
                   f"{', '.join(resultado['islas_excluidas']) or 'ninguna'}.")

with pestana_local:
    col_metodo, col_corregir = st.columns([3, 2])
    etiqueta_metodo = col_metodo.radio("Método", list(METODOS), horizontal=True, key="metodo")
    corregir = col_corregir.toggle("Corregir por falsos descubrimientos", key="corregir")
    try:
        zonas = local(tipo_delito, criterio, METODOS[etiqueta_metodo], corregir)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        columna_mapa, columna_tabla = st.columns([3, 2])
        with columna_mapa:
            st_folium(ge.mapa_local(zonas), height=520, use_container_width=True,
                      returned_objects=[],
                      key=f"m07_{delito}_{criterio}_{etiqueta_metodo}_{corregir}")
            st.caption("Mapa base © colaboradores de OpenStreetMap · límites INEC 2012.")
        with columna_tabla:
            st.subheader("Parroquias por grupo")
            st.dataframe(zonas["grupo"].value_counts().rename("parroquias"), width="stretch")
            st.caption(f"Sin corregir: {zonas.attrs['significativas_sin_corregir']} "
                       f"significativas · con la corrección: {zonas.attrs['significativas_fdr']}.")
            calientes = zonas[zonas["grupo"].isin(["Alto-Alto", "Caliente"])]
            st.subheader("Zonas calientes con la tasa más alta")
            st.dataframe(calientes.sort_values("tasa", ascending=False).head(10)[
                ["nombre_visible", "canton", "incidentes", "poblacion", "tasa"]].round(1),
                hide_index=True, width="stretch")

with pestana_puntos:
    tamano = st.select_slider("Tamaño mínimo de un grupo", options=[25, 50, 100, 200],
                              value=100, key="tamano")
    try:
        puntos = grupos(tipo_delito, tamano)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        a = puntos.attrs
        p1, p2, p3 = st.columns(3)
        p1.metric("Grupos", a["grupos"])
        p2.metric("Ruido", f"{a['ruido']:,}".replace(",", " "))
        p3.metric("Incidentes en Quito urbano", f"{a['puntos']:,}".replace(",", " "))
        st_folium(ge.mapa_clusters(puntos), height=500, use_container_width=True,
                  returned_objects=[], key=f"h07_{delito}_{tamano}")
        st.caption("Un grupo no es una prueba: HDBSCAN siempre encuentra algo. Para saber si el "
                   "patrón es real, mire Moran y LISA.")
