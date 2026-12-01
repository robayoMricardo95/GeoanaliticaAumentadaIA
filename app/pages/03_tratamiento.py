"""Página del módulo 03 · Tratamiento de datos.

Solo usa funciones de geoia.tratamiento (constitución, regla 5).
"""

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tratamiento as gt

MESES = {"Enero 2020": "2020-01-01", "Febrero 2020": "2020-02-01", "Marzo 2020": "2020-03-01",
         "Abril 2020": "2020-04-01"}
SIGNIFICADO = pd.DataFrame({
    "Semáforo": ["🟢 Verde", "🟡 Amarillo", "🟠 Naranja", "🟣 Revisión", "🔴 Rojo", "⚪ Gris"],
    "Calidad": ["Alta: cae en su provincia", "Media: heredada de otro mes o a ≤ 200 m del borde",
                "Baja: corregida moviendo el punto o el signo",
                "Ambigua: más de una corrección posible", "Sin corregir",
                "Imputada al centro de la provincia"],
    "¿Se usa?": ["Sí", "Sí, avisando", "Con cuidado", "No, hasta revisarla", "No", "Nunca"],
})

st.title("03 · Tratamiento de datos")
st.caption("Cajeros 2020 **simulados (modificados por el autor)** · cada punto dice de dónde "
           "salió y cuánto se le puede creer")

hay_datos = (go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx").exists()


@st.cache_data(show_spinner="Validando los cajeros (la primera vez tarda unos segundos)…")
def cajeros_validados():
    return gt.cargar_cajeros()


@st.cache_data(show_spinner=False)
def catalogo():
    return gt.catalogo_geocodificacion(cajeros_validados())


def seccion_direccion(codigo_provincia=None):
    st.subheader("Estandarice una dirección")
    texto = st.text_input("Escriba una dirección", "Av. 9 de Octubre y Malecón, frente al parque",
                          key="direccion")
    st.markdown(f"**Versión limpia:** `{gt.limpiar_direccion(texto)}`")
    st.markdown("**Palabras útiles:** " + (", ".join(gt.palabras_direccion(texto)) or "ninguna"))
    st.dataframe(pd.DataFrame([gt.separar_campos(texto)]).drop(columns=["metodo", "estado",
                                                                        "nota"]),
                 hide_index=True, width="stretch")
    if codigo_provincia is None:
        return
    cantones = gi.filtrar_provincias(codigo_provincia, "cantones")
    nombres = cantones.sort_values("canton")["nombre_visible"].tolist()
    canton = st.selectbox("Cantón donde buscarla en el catálogo", nombres)
    codigo_canton = cantones.loc[cantones["nombre_visible"] == canton, "codigo_canton"].iloc[0]
    resultado = gt.geocodificar(texto, codigo_canton, catalogo=catalogo()).iloc[0]
    if resultado["resultado"] == "encontrado":
        st.success(f"Par más parecido: **{resultado['direccion_encontrada']}** · similitud "
                   f"{resultado['similitud']:.2f} → {gt.clasificar_similitud(resultado['similitud'])}")
    else:
        st.info(f"Sin resultado: {resultado['motivo']}. No se inventa un punto.")


if not hay_datos:
    st.warning(
        "El mapa necesita la carpeta **Data Points**. Descárguela desde el enlace de "
        "`datos/LEEME.md` y póngala en `datos/publicos/Data Points/`. La limpieza de direcciones "
        "sí funciona sin ella."
    )
    seccion_direccion()
    st.stop()

validados = cajeros_validados()
provincias = gi.listar_provincias()
nombres = provincias["provincia"].tolist()
with st.sidebar:
    provincia = st.selectbox("Provincia", nombres, index=nombres.index("Guayas"), key="provincia")
    codigo = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
    instituciones = sorted(validados.loc[validados["codigo_provincia"] == codigo,
                                         "institucion"].unique())
    institucion = st.selectbox("Institución", ["Todas", *instituciones])
    etiqueta_mes = st.selectbox("Mes", list(MESES), index=3)

elegida = None if institucion == "Todas" else institucion
resumen = gt.resumen_semaforo(validados[validados["mes"] == MESES[etiqueta_mes]], codigo, elegida)
columnas = st.columns(len(resumen))
for columna, fila in zip(columnas, resumen.itertuples()):
    columna.metric(fila.semaforo.capitalize(), f"{fila.registros:,}".replace(",", " "),
                   f"{fila.porcentaje:.1f} %", delta_color="off")

columna_mapa, columna_lateral = st.columns([3, 2])
with columna_mapa:
    try:
        mapa = gt.mapa_semaforo(validados, codigo, elegida, MESES[etiqueta_mes])
        st_folium(mapa, height=520, use_container_width=True, returned_objects=[],
                  key=f"m03_{codigo}_{institucion}_{etiqueta_mes}")
    except gi.ErrorGeoIA as error:
        st.info(str(error))
    st.caption("Cajeros simulados (base del curso modificada por el autor). Mapa base © "
               "colaboradores de OpenStreetMap.")
with columna_lateral:
    with st.expander("¿Qué significa cada color?", expanded=True):
        st.dataframe(SIGNIFICADO, hide_index=True, width="stretch")
    seccion_direccion(codigo)
