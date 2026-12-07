"""Página del módulo 08 · Geoestadística.

Solo usa funciones de geoia.geoestadistica (constitución, regla 5).
"""

import streamlit as st
from streamlit_folium import st_folium

from geoia import ErrorGeoIA
from geoia import geoestadistica as gg

VARIABLES = {"Lluvia anual (mm)": "lluvia", "Temperatura media (°C)": "temperatura"}
MODELOS = {"Esférico": "esferico", "Exponencial": "exponencial", "Gaussiano": "gaussiano"}
ZONAS = {"Ecuador continental": "pais", "Quito (cantón y 15 km)": "quito"}
MODELOS_ML = {"Procesos gaussianos": "procesos_gaussianos", "XGBoost": "xgboost",
              "Random forest": "bosque"}

st.title("08 · Geoestadística y machine learning")
st.caption("¿Cuánto vale algo donde no se midió, y qué modelo lo estima mejor? · estaciones **reales** del INAMHI (datos "
           "abiertos, CC-BY), normal 1981–2010 · altura SRTM")

if not (gg.CARPETA_INAMHI / gg.VARIABLES["lluvia"][0]).exists() or not gg.ARCHIVO_MALLA.exists():
    st.warning("Faltan las estaciones del INAMHI o la malla con altura. Vienen con el repositorio; "
               "si se borraron, vuelva a generarlas con `python scripts/descargar_inamhi.py` y "
               "`python scripts/descargar_elevacion.py` (ver `datos/FUENTES.md`).")
    st.stop()


@st.cache_data(show_spinner="Ajustando el variograma…")
def ajustar(variable, modelo, zona):
    return gg.variograma(variable, modelo, zona=zona)


@st.cache_data(show_spinner="Calculando el kriging en la malla…")
def krigear(variable, modelo, zona):
    return gg.kriging(variable, modelo, zona)


@st.cache_data(show_spinner="Entrenando y comparando los modelos (unos segundos)…")
def competir(variable):
    return gg.comparar_modelos_ml(variable)


@st.cache_data(show_spinner="Prediciendo en la malla…")
def malla_ml(variable, modelo):
    return gg.predecir_malla_ml(variable, modelo)


@st.cache_data(show_spinner="Validación cruzada: se quita cada estación y se predice…")
def validar(variable, modelo, zona):
    return gg.validacion_cruzada(variable, modelo, zona).attrs["resumen"]


with st.sidebar:
    etiqueta_zona = st.radio("Zona", list(ZONAS), key="zona")
    zona = ZONAS[etiqueta_zona]
    opciones_variable = list(VARIABLES) if zona == "pais" else ["Lluvia anual (mm)"]
    etiqueta_variable = st.radio("Variable", opciones_variable, key="variable")
    etiqueta_modelo = st.radio("Modelo de variograma", list(MODELOS), key="modelo")
    if zona == "quito":
        st.caption("En Quito solo hay 4 a 9 estaciones de temperatura: no alcanzan para un "
                   "variograma.")

variable = VARIABLES[etiqueta_variable]
modelo = MODELOS[etiqueta_modelo]
unidad = gg.VARIABLES[variable][1]
decimales = 0 if variable == "lluvia" else 1

pestana_variograma, pestana_kriging, pestana_punto, pestana_ml, pestana_real = st.tabs(
    ["Variograma", "Kriging e incertidumbre", "Un punto", "Machine learning", "El dato real"])

with pestana_variograma:
    try:
        resultado = ajustar(variable, modelo, zona)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Rango", f"{gg._coma(resultado['rango_km'])} km")
        c2.metric("Meseta total", f"{gg._coma(resultado['meseta_total'])} {unidad}²")
        c3.metric("Pepita", f"{gg._coma(resultado['pepita'])} {unidad}²")
        st.info(resultado["interpretacion"])
        if resultado.get("advertencia"):
            st.warning(resultado["advertencia"])
        st.pyplot(gg.grafico_variograma(resultado, gg.nube_variograma(variable, zona)))
        st.dataframe(gg.comparar_modelos(variable, zona).round(1), hide_index=True,
                     width="stretch")
        st.caption(f"{resultado['estaciones']} estaciones · distancias medidas en metros "
                   "(proyección UTM 17 Sur) · meseta total = meseta parcial + pepita.")

with pestana_kriging:
    mostrar = st.radio("Mostrar", ["Predicción", "Incertidumbre"], horizontal=True,
                       key="mostrar")
    try:
        malla = krigear(variable, modelo, zona)
        resumen = validar(variable, modelo, zona)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        columna_mapa, columna_datos = st.columns([3, 2])
        with columna_mapa:
            st_folium(gg.mapa_kriging(malla, "prediccion" if mostrar == "Predicción"
                                      else "incertidumbre"),
                      height=540, use_container_width=True, returned_objects=[],
                      key=f"k08_{zona}_{variable}_{modelo}_{mostrar}")
            st.caption("Mapa base © colaboradores de OpenStreetMap · cada círculo es un punto de "
                       "la malla (no es una imagen) · estaciones en negro.")
        with columna_datos:
            cerca = malla.loc[malla["distancia_estacion_km"] < 5, "desviacion"].mean()
            lejos = malla.loc[malla["distancia_estacion_km"] > 40, "desviacion"].mean()
            st.metric("Incertidumbre cerca de una estación (< 5 km)",
                      f"± {gg._coma(cerca, decimales)} {unidad}")
            if zona == "pais":
                st.metric("Incertidumbre lejos (> 40 km)", f"± {gg._coma(lejos, decimales)} {unidad}")
            st.subheader("Validación cruzada")
            st.dataframe(resumen.round(decimales + 1), hide_index=True, width="stretch")
            st.caption("Se quita cada estación, se predice con las demás y se compara con lo "
                       "medido. El método de arriba es el que menos se equivoca.")

with pestana_punto:
    c1, c2 = st.columns(2)
    latitud = c1.number_input("Latitud", value=gg.EPN[0], format="%.4f", key="latitud")
    longitud = c2.number_input("Longitud", value=gg.EPN[1], format="%.4f", key="longitud")
    st.caption("Por defecto, la Escuela Politécnica Nacional (Quito).")
    try:
        punto = gg.predecir_en_punto(variable, latitud, longitud, modelo, zona)
    except ErrorGeoIA as error:
        st.error(str(error))
    else:
        p1, p2, p3 = st.columns(3)
        p1.metric("Estimado", f"{gg._coma(punto['prediccion'], decimales)} {unidad}")
        p2.metric("Más o menos", f"± {gg._coma(punto['desviacion'], decimales)} {unidad}")
        p3.metric("Estación más cercana", f"{gg._coma(punto['distancia_km'], 1)} km")
        st.info(punto["interpretacion"])

with pestana_ml:
    if zona != "pais":
        st.info("La comparación con machine learning usa todo el país (la altura de la malla es "
                "de Ecuador continental). Cambie la zona a Ecuador continental.")
    else:
        tabla = competir(variable)
        st.markdown(f"**¿Quién estima mejor la {gg.VARIABLES[variable][2]}?** Validación cruzada "
                    f"de {tabla.attrs['grupos']} grupos; los modelos usan este, norte, altura y "
                    "rezago espacial.")
        st.dataframe(tabla[["nombre", "error_medio_absoluto", "raiz_error_cuadratico"]]
                     .round(decimales + 1), hide_index=True, width="stretch")
        st.caption(f"Gana: {gg.NOMBRES_METODOS[tabla.attrs['ganador']]}. {tabla.attrs['nota']}")
        etiqueta_ml = st.radio("Modelo para el mapa", list(MODELOS_ML), horizontal=True,
                               key="modelo_ml")
        prediccion_ml = malla_ml(variable, MODELOS_ML[etiqueta_ml])
        st_folium(gg.mapa_kriging(prediccion_ml, "prediccion"), height=480,
                  use_container_width=True, returned_objects=[],
                  key=f"ml08_{variable}_{etiqueta_ml}")
        st.caption(f"Predicción de {etiqueta_ml} en la malla: de "
                   f"{gg._coma(prediccion_ml['prediccion'].min(), decimales)} a "
                   f"{gg._coma(prediccion_ml['prediccion'].max(), decimales)} {unidad}. Los "
                   "modelos de árboles no extrapolan: en las cumbres no bajan de lo que vieron.")

with pestana_real:
    st.markdown("**¿Un modelo global o un satélite reemplazan a la estación?** Se compara lo "
                "medido por el INAMHI con lo estimado, estación por estación.")
    if gg.ARCHIVO_NASA.exists():
        global_ = gg.comparar_modelo_global()
        e = global_.attrs["errores"]
        g1, g2, g3 = st.columns(3)
        g1.metric("Kriging (validación cruzada)", f"{gg._coma(e['kriging'])} mm")
        g2.metric("Estación más cercana", f"{gg._coma(e['estacion_cercana'])} mm")
        g3.metric("NASA POWER (modelo)", f"{gg._coma(e['modelo_global'])} mm")
        st.pyplot(gg.grafico_medido_estimado(global_, ["modelo_global", "kriging"],
                                             "Ecuador continental: medido frente a estimado"))
        st.caption("Error medio absoluto en mm/año · INAMHI (real) y NASA POWER (modelo, "
                   "celdas de unos 50 km), 1981–2010.")
    else:
        st.info("Falta la tabla de NASA POWER: `python scripts/descargar_nasa_power.py`.")
    if gg.ARCHIVO_CHIRPS.exists():
        st.subheader("Zoom a Quito: pocas estaciones y microclimas")
        quito = gg.comparar_quito()
        st.dataframe(quito.round(0), hide_index=True, width="stretch")
        st.caption(f"{quito.attrs['estaciones']} estaciones · gana: "
                   f"{quito.attrs['ganador'].replace('_', ' ')} · CHIRPS (satélite, celdas de "
                   "unos 5 km) suaviza el norte seco y la ladera occidental húmeda.")
    else:
        st.info("Falta la tabla de CHIRPS: `python scripts/descargar_chirps.py`.")
