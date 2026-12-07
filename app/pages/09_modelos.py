"""Página del módulo 09 · Modelos predictivos.

Solo usa funciones de geoia.modelos (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import ErrorGeoIA
from geoia import modelos as gm

CATEGORIAS = {"Seguridad ciudadana": "seguridad", "Robos": "robos",
              "Violencia intrafamiliar": "violencia", "Tránsito": "transito",
              "Gestión sanitaria": "sanitaria"}
AFINABLES = {"XGBoost": "xgboost", "Random forest": "bosque", "Red neuronal": "red_neuronal"}

st.title("09 · Modelos predictivos")
st.caption("¿Qué modelo gana con una nota honesta, y por qué? · tasa **real** de emergencias del "
           "ECU 911 por parroquia (2022, CC-BY) · población INEC, Censo 2022")


@st.cache_data(show_spinner="Compitiendo: 7 modelos × 2 validaciones (hasta 2 minutos la primera vez)…")
def competir(categoria, afinados):
    return gm.competencia(categoria, afinados=afinados)


@st.cache_data(show_spinner="Optuna probando ajustes…")
def afinar(modelo, categoria, pruebas):
    return gm.afinar(modelo, categoria, pruebas)


@st.cache_data(show_spinner="Entrenando la red de grafos…")
def grafos(capas, tipo, categoria):
    return gm.red_de_grafos(capas, tipo, categoria=categoria)


with st.sidebar:
    etiqueta = st.selectbox("Tipo de emergencia", list(CATEGORIAS), key="categoria")
categoria = CATEGORIAS[etiqueta]

pestana_competencia, pestana_optuna, pestana_shap, pestana_redes, pestana_iowa = st.tabs(
    ["La nota honesta", "Optuna", "SHAP: ¿por qué?", "Redes neuronales", "Iowa: ventas"])

with pestana_competencia:
    try:
        tabla = competir(categoria, False)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Gana con la nota honesta", gm.MODELOS[tabla.attrs["ganador_espacial"]])
        c2.metric("Gana con la nota al azar", gm.MODELOS[tabla.attrs["ganador_aleatoria"]])
        c3.metric("Error si se predice el promedio", gm._n(tabla.attrs["error_media"]))
        st.dataframe(tabla[["nombre", "aleatoria", "espacial", "diferencia", "segundos"]]
                     .round(1), hide_index=True, width="stretch")
        st.caption("Error medio absoluto en emergencias por 1 000 habitantes. La nota espacial "
                   "entrena con unas provincias y prueba en otras que el modelo nunca vio: es la "
                   "honesta.")

with pestana_optuna:
    c1, c2 = st.columns(2)
    etiqueta_modelo = c1.radio("Modelo", list(AFINABLES), horizontal=True, key="afinar")
    pruebas = c2.select_slider("Pruebas", options=[5, 10, 20, 30], value=10, key="pruebas")
    resultado = afinar(AFINABLES[etiqueta_modelo], categoria, pruebas)
    o1, o2 = st.columns(2)
    o1.metric("Nota espacial por defecto", gm._n(resultado["nota_defecto"]))
    o2.metric("Nota espacial afinada", gm._n(resultado["nota_afinada"]),
              delta=gm._n(resultado["nota_afinada"] - resultado["nota_defecto"]),
              delta_color="inverse")
    st.pyplot(gm.grafico_optuna(resultado))
    st.caption(f"Mejores ajustes: {resultado['mejores_ajustes']} · "
               f"{gm._n(resultado['segundos'], 0)} s")

with pestana_shap:
    st.dataframe(gm.explicar(categoria=categoria).round(2), hide_index=True, width="stretch")
    zona = st.text_input("Parroquia (nombre o código)", value="Tababela", key="zona")
    try:
        explicacion = gm.explicar_zona(zona, categoria=categoria)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        st.info(explicacion["interpretacion"])
        st.pyplot(gm.grafico_explicacion(explicacion))
    variable = st.selectbox("Mapa del aporte de", [*gm.VARIABLES, "rezago"],
                            index=len(gm.VARIABLES), key="variable_shap",
                            format_func=gm.NOMBRES_VARIABLES.get)
    st_folium(gm.mapa_shap(variable, categoria=categoria), height=460,
              use_container_width=True, returned_objects=[], key=f"shap_{categoria}_{variable}")
    st.caption(gm.ADVERTENCIA_SHAP + " Mapa base © colaboradores de OpenStreetMap.")

with pestana_redes:
    c1, c2 = st.columns(2)
    capas = c1.radio("Capas", [1, 2, 3], horizontal=True, key="capas")
    tipo = c2.radio("Tipo", ["sage", "gcn"], horizontal=True, key="tipo",
                    format_func={"sage": "GraphSAGE", "gcn": "GCN"}.get)
    red = grafos(capas, tipo, categoria)
    st.metric("Error con la nota honesta", gm._n(red.attrs["error_espacial"]))
    st_folium(gm.mapa_prediccion(red), height=460, use_container_width=True,
              returned_objects=[], key=f"grafo_{categoria}_{capas}_{tipo}")
    st.caption("Cada parroquia escucha a sus vecinas (comparten frontera). GraphSAGE guarda "
               "aparte sus propios datos; GCN los promedia con los de las vecinas.")

with pestana_iowa:
    try:
        tiendas = gm.competencia_tiendas()
    except ErrorGeoIA as error:
        st.info(str(error))
    else:
        st.markdown("**¿Qué tienda vende más y por qué?** Ventas reales de licor de 2025 por "
                    "tienda en Iowa (EE. UU.), datos abiertos CC BY 4.0.")
        st.dataframe(tiendas[["nombre", "aleatoria", "espacial", "diferencia"]].round(3),
                     hide_index=True, width="stretch")
        st.dataframe(gm.ventas_por_cadena().head(8).round(0), hide_index=True, width="stretch")
        st_folium(gm.mapa_tiendas(), height=460, use_container_width=True,
                  returned_objects=[], key="iowa")
        st.caption("Validación espacial por condado. Error en log10 de las ventas. Ubicaciones © "
                   "colaboradores de OpenStreetMap (Nominatim).")
