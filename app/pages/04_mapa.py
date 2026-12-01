"""Página Mapa del tablero (módulo 04): filtros en cadena, mapa conectado y clic de vuelta.

Solo usa funciones de geoia (constitución, regla 5); todas las lecturas pasan por
st.cache_data. Las vistas guardadas viven en una base SQLite pequeña (datos/generados).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tablero as gb

NIVELES = {"Incidentes por parroquia": "parroquias", "Incidentes por subcircuito": "subcircuitos",
           "Mapa de calor": "calor"}
TODOS = "Todos"

st.title("Mapa")
st.caption("Cada filtro mueve el mapa y los números; un clic en una parroquia la elige")

if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    st.warning(
        "Esta página necesita la carpeta **Data Points**. Descárguela desde el enlace de "
        "`datos/LEEME.md` y póngala en `datos/publicos/Data Points/`."
    )
    st.stop()


@st.cache_data(show_spinner=False)
def provincias():
    return gi.listar_provincias()


@st.cache_data(show_spinner=False)
def cantones(codigo_provincia):
    return gb.opciones_cantones(codigo_provincia)


@st.cache_data(show_spinner=False)
def parroquias(codigo_canton):
    return gb.opciones_parroquias(codigo_canton)


@st.cache_data(show_spinner=False)
def tipos():
    return go.tipos_de_delito()


@st.cache_data(show_spinner=False)
def indicadores(codigo_provincia, codigo_canton, codigo_parroquia, tipo_delito):
    return gb.indicadores(codigo_provincia, codigo_canton, codigo_parroquia, tipo_delito)


@st.cache_data(show_spinner=False)
def frecuencias(codigo_provincia, codigo_canton, codigo_parroquia, tipo_delito):
    return gb.frecuencias_seleccion(codigo_provincia, codigo_canton, codigo_parroquia,
                                    tipo_delito)


def ruta_vistas():
    return st.session_state.get("ruta_vistas") or gb.RUTA_VISTAS


def al_cambiar_provincia():
    # Regla de los filtros en cadena: si cambia la provincia, se borra lo de abajo.
    st.session_state["canton"] = TODOS
    st.session_state["parroquia"] = TODOS
    st.session_state["parroquia_clic"] = None


def al_cambiar_canton():
    st.session_state["parroquia"] = TODOS
    st.session_state["parroquia_clic"] = None


def aplicar_vista():
    nombre = st.session_state.get("vista_elegida")
    if not nombre or nombre == "—":
        return
    try:
        vista = gb.cargar_vista(nombre, ruta_vistas())
    except gi.ErrorGeoIA as error:
        st.session_state["aviso_vista"] = str(error)
        return
    tabla = provincias().set_index("codigo_provincia")
    st.session_state["provincia"] = tabla.loc[vista["provincia"], "provincia"]
    opciones_c = cantones(vista["provincia"]).set_index("codigo")["nombre"]
    st.session_state["canton"] = opciones_c.get(vista["canton"], TODOS) if vista["canton"] else TODOS
    if vista["canton"] and vista["parroquia"]:
        opciones_p = parroquias(vista["canton"]).set_index("codigo")["nombre"]
        st.session_state["parroquia"] = opciones_p.get(vista["parroquia"], TODOS)
    else:
        st.session_state["parroquia"] = TODOS
    st.session_state["tipo_delito"] = vista["tipo_delito"] or TODOS
    st.session_state["nivel"] = {v: k for k, v in NIVELES.items()}[vista["nivel"]]
    st.session_state["parroquia_clic"] = None


tabla_provincias = provincias()
nombres = tabla_provincias["provincia"].tolist()
st.session_state.setdefault("provincia", "Pichincha")
st.session_state.setdefault("canton", TODOS)
st.session_state.setdefault("parroquia", TODOS)
st.session_state.setdefault("parroquia_clic", None)

with st.sidebar:
    vistas = gb.listar_vistas(ruta_vistas())
    st.selectbox("Mis vistas", ["—", *vistas["nombre"].tolist()], key="vista_elegida",
                 on_change=aplicar_vista)
    provincia = st.selectbox("Provincia", nombres, key="provincia", on_change=al_cambiar_provincia)
    codigo_provincia = tabla_provincias.loc[tabla_provincias["provincia"] == provincia,
                                            "codigo_provincia"].iloc[0]
    opciones_cantones = cantones(codigo_provincia)
    canton = st.selectbox("Cantón", [TODOS, *opciones_cantones["nombre"]], key="canton",
                          on_change=al_cambiar_canton)
    codigo_canton = None if canton == TODOS else opciones_cantones.set_index("nombre").loc[
        canton, "codigo"]
    opciones_parroquias = parroquias(codigo_canton) if codigo_canton else None
    parroquia = st.selectbox("Parroquia",
                             [TODOS, *([] if opciones_parroquias is None
                                       else opciones_parroquias["nombre"])],
                             key="parroquia", disabled=codigo_canton is None)
    codigo_parroquia = None if parroquia == TODOS or opciones_parroquias is None else \
        opciones_parroquias.set_index("nombre").loc[parroquia, "codigo"]
    tipo = st.selectbox("Tipo de delito", [TODOS, *tipos()], key="tipo_delito")
    tipo_delito = None if tipo == TODOS else tipo
    etiqueta_nivel = st.radio("Mapa", list(NIVELES), key="nivel")
    nivel = NIVELES[etiqueta_nivel]

    st.divider()
    nombre_vista = st.text_input("Nombre de la vista", max_chars=60, key="nombre_vista")
    if st.button("Guardar esta vista", key="guardar_vista"):
        try:
            actualizada = gb.guardar_vista(nombre_vista, {
                "provincia": codigo_provincia, "canton": codigo_canton,
                "parroquia": codigo_parroquia, "tipo_delito": tipo_delito, "nivel": nivel},
                ruta_vistas())
            st.success(f"Vista «{nombre_vista.strip()}» "
                       f"{'actualizada' if actualizada else 'guardada'}.")
        except gi.ErrorGeoIA as error:
            st.error(str(error))

if st.session_state.pop("aviso_vista", None):
    st.warning("Esa vista estaba dañada: se usan los filtros por defecto.")

# La parroquia tocada en el mapa manda sobre el filtro de parroquia.
elegida = st.session_state.get("parroquia_clic") or codigo_parroquia
datos = indicadores(codigo_provincia, codigo_canton, elegida, tipo_delito)

columnas = st.columns(3)
columnas[0].metric(f"Incidentes en {datos['zona']}", f"{datos['incidentes']:,}".replace(",", " "))
columnas[1].metric("Delito más frecuente", (datos["delito_mas_frecuente"] or "—").capitalize())
columnas[2].metric("Tasa de la provincia (por 100 000)",
                   "sin población" if datos["tasa"] is None
                   else f"{datos['tasa']:,.1f}".replace(",", " "))
if st.session_state.get("parroquia_clic"):
    if st.button("Ver todo", key="ver_todo"):
        st.session_state["parroquia_clic"] = None
        st.rerun()

izquierda, derecha = st.columns([3, 2])
with izquierda:
    try:
        # El mapa no se guarda en caché (un objeto de folium no siempre se puede copiar);
        # los conteos que lo alimentan sí quedan guardados dentro de geoia.
        respuesta = st_folium(gb.mapa_tablero(codigo_provincia, codigo_canton, tipo_delito,
                                              nivel),
                              height=520, use_container_width=True,
                              returned_objects=["last_active_drawing"],
                              key=f"mapa_{codigo_provincia}_{codigo_canton}_{tipo}_{nivel}")
        tocada = gb.parroquia_desde_clic(respuesta)
        if tocada and tocada != st.session_state.get("parroquia_clic"):
            st.session_state["parroquia_clic"] = tocada
            st.rerun()
    except gi.ErrorGeoIA as error:
        st.info(str(error))
    st.caption("Incidentes simulados contados por la zona a la que pertenecen. Haga clic en una "
               "parroquia para ver solo sus números. Mapa base © colaboradores de OpenStreetMap.")
with derecha:
    st.subheader(f"Tipos de delito · {datos['zona']}")
    st.dataframe(frecuencias(codigo_provincia, codigo_canton, elegida, tipo_delito)[
        ["categoria", "frecuencia_absoluta", "frecuencia_relativa"]],
        hide_index=True, width="stretch", height=460)
