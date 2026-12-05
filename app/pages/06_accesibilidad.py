"""Página del módulo 06 · Accesibilidad y cobertura.

Solo usa funciones de geoia.accesibilidad (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import ErrorGeoIA
from geoia import accesibilidad as ga6
from geoia import tratamiento as gt

SERVICIOS = {"UPC": "upc", "Hospitales": "hospitales", "Colegios": "colegios"}
MODOS = {"A pie": "a_pie", "En auto (sin tráfico)": "auto"}
CRITERIOS = {"La más corta": "distancia", "La más rápida": "tiempo"}

st.title("06 · Accesibilidad y cobertura")
st.caption("Quito urbano · calles de OpenStreetMap · población del Censo 2022 (INEC) por "
           "sector censal")

faltan = [nombre for nombre, ruta in {
    "la red a pie": ga6.CARPETA_REDES / "red_a_pie" / "aristas.parquet",
    "la red en auto": ga6.CARPETA_REDES / "red_auto" / "aristas.parquet",
    "la población por sector": ga6.CARPETA_CENSO / f"sectores_{ga6.ZONA}.gpkg",
}.items() if not ruta.exists()]
if faltan:
    st.warning(
        f"Faltan {', '.join(faltan)}. Vienen con el repositorio; si se borraron, vuelva a "
        "generarlos con `python scripts/descargar_redes.py` y `python scripts/preparar_censo.py` "
        "(ver `datos/FUENTES.md`)."
    )
    st.stop()


@st.cache_data(show_spinner="Calculando la cobertura (unos segundos la primera vez)…")
def indicadores(servicio, minutos, modo):
    resultado = ga6.cobertura(servicio, minutos, modo)
    return {clave: resultado[clave] for clave in
            ("puntos", "poblacion_total", "poblacion_cubierta", "poblacion_no_cubierta",
             "porcentaje", "origen")}


@st.cache_data(show_spinner=False)
def desatendidas(servicio, minutos, modo):
    tabla = ga6.zonas_desatendidas(servicio, minutos, modo, cantidad=15)
    return tabla.drop(columns="geometry")


@st.cache_data(show_spinner="Buscando la ruta…")
def ruta(origen, destino, modo, criterio):
    return ga6.ruta_mas_corta(origen, destino, modo, criterio)


def miles(numero):
    return f"{numero:,.0f}".replace(",", " ")


with st.sidebar:
    etiqueta_servicio = st.selectbox("Servicio", list(SERVICIOS))
    etiqueta_modo = st.radio("Modo", list(MODOS), key="modo")
    minutos = st.select_slider("Minutos", options=[5, 10, 15, 20, 30], value=15)

servicio, modo = SERVICIOS[etiqueta_servicio], MODOS[etiqueta_modo]
pestana_cobertura, pestana_ruta = st.tabs(["Cobertura", "Ruta entre dos puntos"])

with pestana_cobertura:
    datos = indicadores(servicio, minutos, modo)
    c1, c2, c3 = st.columns(3)
    c1.metric("Población cubierta", miles(datos["poblacion_cubierta"]))
    c2.metric("Sin cobertura", miles(datos["poblacion_no_cubierta"]))
    c3.metric("Porcentaje cubierto", f"{datos['porcentaje']} %")
    columna_mapa, columna_tabla = st.columns([3, 2])
    with columna_mapa:
        mapa = ga6.mapa_cobertura(servicio, minutos, modo, cantidad=15)
        st_folium(mapa, height=520, use_container_width=True, returned_objects=[],
                  key=f"m06_{servicio}_{modo}_{minutos}")
        st.caption(f"Área a {minutos} min {etiqueta_modo.lower()} de los {datos['puntos']} "
                   f"puntos de {etiqueta_servicio.lower()}. {datos['origen']} Mapa base © "
                   "colaboradores de OpenStreetMap.")
    with columna_tabla:
        st.subheader("Zonas censales desatendidas")
        st.dataframe(desatendidas(servicio, minutos, modo), hide_index=True, width="stretch")
        st.caption("La zona 999 agrupa el área dispersa de la parroquia.")
    with st.expander("¿Cómo se calcula?"):
        st.markdown(
            "1. Desde **todos** los puntos del servicio a la vez se recorren las calles hasta "
            f"los {minutos} minutos (algoritmo de Dijkstra).\n"
            "2. Una rejilla de puntos cada 50 m cubre la ciudad: un punto queda cubierto si está "
            "a menos de 60 m de una calle alcanzada.\n"
            "3. Cada sector censal aporta su población en proporción a sus puntos cubiertos. "
            "**Supuesto:** la gente está repartida de forma pareja dentro del sector.\n\n"
            "En auto, los tiempos son **sin tráfico**: optimistas."
        )

with pestana_ruta:
    st.markdown("Escriba coordenadas (`latitud, longitud`), el nombre de un hospital, UPC o "
                "colegio, o una dirección de Quito.")
    col_origen, col_destino = st.columns(2)
    origen = col_origen.text_input("Origen", value=ga6.PLAZA_GRANDE, key="origen")
    destino = col_destino.text_input("Destino", value=ga6.PARQUE_LA_CAROLINA, key="destino")
    etiqueta_criterio = st.radio("Ruta", list(CRITERIOS), horizontal=True)
    try:
        resultado = ruta(origen, destino, modo, CRITERIOS[etiqueta_criterio])
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        fila = resultado.iloc[0]
        r1, r2, r3 = st.columns(3)
        r1.metric("Por las calles", f"{miles(fila['metros_red'])} m")
        r2.metric("En línea recta", f"{miles(fila['metros_recta'])} m")
        r3.metric("Tiempo", f"{fila['minutos']:.0f} min", help="En auto, sin tráfico.")
        if fila["aviso"]:
            st.info(fila["aviso"])
        mapa_ruta = resultado.explore(color="#c0392b", style_kwds={"weight": 5},
                                      tooltip=["metros_red", "minutos"])
        st_folium(mapa_ruta, height=450, use_container_width=True, returned_objects=[],
                  key=f"r06_{origen}_{destino}_{modo}_{etiqueta_criterio}")
        st.caption(f"La ruta es {fila['cociente']} veces más larga que la línea recta. Calles © "
                   "colaboradores de OpenStreetMap.")
        if modo == "auto" and gt.hay_clave_google():
            with st.expander("Comparar con Google (con tráfico, opcional)"):
                st.dataframe(ga6.comparar_con_google(origen, destino), hide_index=True)
                st.caption("Fuente: Google. Por sus términos, no se guarda ni se dibuja.")
