"""Paso 3 · Mapas avanzados: cambiar de capa, hacer clic en una zona o en un lugar y filtrar todo.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_3_mapas.py

Qué es: el mapa deja de ser un dibujo y pasa a ser un FILTRO. Con un clic en una parroquia, los
números, las barras y la tabla de alrededor muestran solo esa parroquia. Con un clic en un cajero,
un colegio o una UPC, se dibuja un círculo de N metros y todo muestra lo que pasa a su alrededor.
Además: cuatro formas de ver los mismos puntos (zonas, puntos, hexágonos en 3D y calor) y un
encuadre automático en lo que se eligió.

La librería es pydeck (mapas en el navegador, con 3D). El círculo en metros lo dibuja geoia
(go.zona_de_influencia, en metros): la página nunca mide por su cuenta.

CÓMO SE DA LA CLASE CON ESTE ARCHIVO
    Comente desde el BLOQUE 1 hasta el final (Ctrl + K, Ctrl + C) y descomente bloque por bloque
    (Ctrl + K, Ctrl + U), explicando antes las definiciones de cada uno. Cada bloque funciona
    aunque los siguientes estén comentados.

Revisión con la lista de chequeo del curso:
    python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_3_mapas.py
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LOS DATOS: incidentes, zonas y lugares (todo con caché)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de mostrar, explique:
#   tres capas          incidentes (puntos, módulo 02), zonas (polígonos INEC) y lugares
#                       (cajeros del módulo 03 en todo el país; colegios, UPC y hospitales de
#                       OpenStreetMap solo en Quito urbano)
#   simplificado=True   bordes más livianos (200 m): el navegador los dibuja rápido
#   GeoJSON             el formato en que viajan los polígonos al navegador
#   lon, lat            pydeck pide columnas en grados (EPSG:4326)
# ══════════════════════════════════════════════════════════════════════════════════════════════

import json                                                    # los polígonos como GeoJSON
import math                                                    # el acercamiento según el tamaño de la zona
import unicodedata                                             # ordenar sin que molesten las tildes

import pandas as pd                                            # tablas
import pydeck as pdk                                           # mapas en el navegador (2D y 3D)
import shapely                                                 # ¿este punto cae dentro de este círculo?
import streamlit as st                                         # el tablero
from shapely.geometry import Point                             # un punto a partir de lon y lat

from geoia import introduccion as gi                           # límites y provincias (módulo 01)
from geoia import operaciones as go                            # incidentes, OSM y zona de influencia
from geoia import tablero as gb                                # cantones de cada provincia
from geoia import tratamiento as gt                            # cajeros validados (módulo 03)

st.set_page_config(page_title="Paso 3 · Mapas", page_icon="🗺️", layout="wide")

PALETA = [[255, 237, 160], [254, 178, 76], [253, 141, 60], [240, 59, 32], [189, 0, 38]]   # 5 clases: amarillo → rojo
COLOR_LUGAR = {"Cajeros": [0, 150, 199], "Colegios": [123, 44, 191], "UPC": [17, 138, 178], "Hospitales": [6, 214, 160]}
NOCHE = list(range(18, 24))                                    # horas de la noche


def en_orden_alfabetico(tabla, columna):
    sin_tildes = lambda serie: serie.map(                      # noqa: E731
        lambda texto: unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower())
    return tabla.sort_values(columna, key=sin_tildes).reset_index(drop=True)


def miles(numero):
    """34821 → '34 821': solo el número lleva espacio de miles (las comas del texto no se tocan)."""
    return f"{numero:,.0f}".replace(",", " ")


@st.cache_data(show_spinner="Leyendo los incidentes (solo la primera vez)…")
def leer_incidentes():
    capa = go.cargar_incidentes()
    capa = capa[capa.geometry.notna() & ~capa.geometry.is_empty]   # solo los que tienen punto
    return pd.DataFrame({
        "lon": capa.geometry.x, "lat": capa.geometry.y,
        "hora": pd.to_numeric(capa["hora"].str[:2], errors="coerce").astype("Int64"),
        "mes": capa["fecha"].dt.month,
        "delito": capa["delito"].str.capitalize(),
        "codigo_provincia": capa["codigo_provincia"].astype(str),
        "codigo_canton": capa["codigo_canton"].astype(str),
        "codigo_parroquia": capa["codigo_parroquia"].astype(str),
    })


@st.cache_data
def leer_zonas(nivel):
    """Cantones o parroquias del INEC con bordes simplificados."""
    return gi.cargar_limites(nivel, simplificado=True)


@st.cache_data(show_spinner="Leyendo los lugares…")
def leer_lugares():
    """Cajeros (abril 2020, todo el país) y colegios, UPC y hospitales de OSM (Quito urbano)."""
    cajeros = gt.cargar_cajeros()
    cajeros = cajeros[cajeros["mes"] == "2020-04-01"].dropna(subset=["latitud", "longitud"])
    partes = [pd.DataFrame({"tipo": "Cajeros", "nombre": cajeros["institucion"].str.title() + " · " + cajeros["nombre_cajero"].str.title(),
                            "lon": cajeros["longitud"], "lat": cajeros["latitud"],
                            "codigo_provincia": cajeros["codigo_provincia"].astype(str),
                            "codigo_canton": cajeros["codigo_canton"].astype(str)})]
    for tipo, capa in [("Colegios", "colegios"), ("UPC", "upc"), ("Hospitales", "hospitales")]:
        osm = go.cargar_osm(capa)
        partes.append(pd.DataFrame({"tipo": tipo, "nombre": osm["nombre"], "lon": osm.geometry.x, "lat": osm.geometry.y,
                                    "codigo_provincia": "17", "codigo_canton": "1701"}))
    return pd.concat(partes, ignore_index=True)


@st.cache_data
def circulo(lon, lat, metros):
    """El círculo de N metros alrededor de un punto (geoia lo dibuja en metros, en UTM 17 S)."""
    return go.zona_de_influencia(Point(lon, lat), metros).geometry.iloc[0]


st.title("🗺️ Paso 3 · Mapas que filtran")
incidentes = leer_incidentes()
lugares = leer_lugares()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · LOS FILTROS DE SIEMPRE Y LOS DEL MAPA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   provincia → cantón   la cadena DPA del paso 2 (alfabética)
#   tipo de delito       por frecuencia
#   capa del mapa        cuatro formas de ver lo mismo: zonas, puntos, hexágonos 3D o calor
#   lugares              qué puntos de interés se dibujan encima (y se pueden tocar)
#   metros               el radio del círculo alrededor del lugar que se toque
# ══════════════════════════════════════════════════════════════════════════════════════════════

provincias = en_orden_alfabetico(gi.listar_provincias(), "provincia")
st.session_state.setdefault("provincia", "Pichincha")
st.session_state.setdefault("canton", "Quito")
with st.sidebar:
    st.markdown("## 🧭 ¿Dónde?")
    provincia = st.selectbox("Provincia", provincias["provincia"], key="provincia")
    codigo_provincia = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
    cantones = en_orden_alfabetico(gb.opciones_cantones(provincia), "nombre")
    opciones = ["Todos"] + cantones["nombre"].tolist()
    if st.session_state.get("canton") not in opciones:
        st.session_state["canton"] = "Todos"
    nombre_canton = st.selectbox("Cantón", opciones, key="canton")
    canton = None if nombre_canton == "Todos" else cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]
    seleccion = incidentes[incidentes["codigo_provincia"] == codigo_provincia]
    if canton:
        seleccion = seleccion[seleccion["codigo_canton"] == canton]
    frecuencia = seleccion["delito"].value_counts()
    nombre_delito = st.selectbox("Tipo de delito", ["Todos"] + frecuencia.index.tolist())
    if nombre_delito != "Todos":
        seleccion = seleccion[seleccion["delito"] == nombre_delito]
    st.markdown("## 🗺️ El mapa")
    capa = st.segmented_control("Capa", ["Zonas", "Puntos", "Hexágonos", "Calor"], default="Zonas")
    ver = st.pills("Lugares encima", list(COLOR_LUGAR), selection_mode="multi", default=["Cajeros"])
    metros = st.slider("Metros alrededor del lugar tocado", 100, 1500, 500, step=100)
    if codigo_provincia != "17":
        st.caption("Colegios, UPC y hospitales solo están en Quito urbano (OpenStreetMap).")
zona = nombre_canton if canton else provincia
st.caption(f"📍 {zona} · {nombre_delito.lower()} · {miles(len(seleccion))} incidentes simulados")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · CUATRO CAPAS PARA LOS MISMOS PUNTOS
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   pdk.Layer("GeoJsonLayer")     polígonos (zonas) pintados por clase: coroplético
#   pdk.Layer("ScatterplotLayer") un círculo por incidente
#   pdk.Layer("HexagonLayer")     cuenta los puntos que caen en cada hexágono y levanta una columna
#   pdk.Layer("HeatmapLayer")     una mancha de calor: dónde se concentran
#   pd.qcut                       5 clases con la MISMA cantidad de zonas (cuantiles)
#   pdk.ViewState                 dónde mira la cámara: centro, acercamiento (zoom), inclinación (pitch)
#   map_style="dark" / "light"    el fondo de CARTO, sin clave
# 👀 Qué mirar: cambie de capa en la barra lateral. Los mismos datos cuentan cosas distintas:
#    las zonas comparan, los puntos muestran el detalle, los hexágonos el volumen, el calor la mancha.
# ══════════════════════════════════════════════════════════════════════════════════════════════

nivel, codigo_zona = ("parroquias", "codigo_parroquia") if canton else ("cantones", "codigo_canton")
zonas = leer_zonas(nivel)
zonas = zonas[zonas["codigo_canton"] == canton] if canton else zonas[zonas["codigo_provincia"] == codigo_provincia]
conteo = seleccion.groupby(codigo_zona).size()
cuantos = zonas[codigo_zona].map(conteo)                       # incidentes de cada zona (vacío = 0)
zonas = zonas.assign(incidentes=cuantos.fillna(0).astype(int))
clases = min(len(PALETA), zonas["incidentes"].nunique())
zonas["clase"] = pd.qcut(zonas["incidentes"].rank(method="first"), clases, labels=False) if clases > 1 else 0
zonas["color"] = zonas["clase"].map(dict(enumerate(PALETA)))
zonas["texto"] = zonas["nombre_visible"] + ": " + zonas["incidentes"].astype(str) + " incidentes"
geojson = json.loads(zonas[[codigo_zona, "nombre_visible", "incidentes", "color", "texto", "geometry"]].to_json())

capas = {
    "Zonas": pdk.Layer("GeoJsonLayer", id="zonas", data=geojson, get_fill_color="properties.color", opacity=0.55,
                       get_line_color=[255, 255, 255], line_width_min_pixels=1, pickable=True, auto_highlight=True),
    "Puntos": pdk.Layer("ScatterplotLayer", id="puntos", data=seleccion, get_position=["lon", "lat"],
                        get_fill_color=[255, 107, 53, 140], get_radius=25, radius_min_pixels=1.5),
    "Hexágonos": pdk.Layer("HexagonLayer", id="hexagonos", data=seleccion, get_position=["lon", "lat"],
                           radius=400 if canton else 1500, elevation_scale=6 if canton else 25, extruded=True,
                           coverage=0.9, color_range=PALETA),
    "Calor": pdk.Layer("HeatmapLayer", id="calor", data=seleccion, get_position=["lon", "lat"], radius_pixels=40,
                       color_range=PALETA),
}
centro = dict(longitude=float(seleccion["lon"].median()), latitude=float(seleccion["lat"].median()))
vista = pdk.ViewState(**centro, zoom=10.5 if canton else 8, pitch=50 if capa == "Hexágonos" else 0)

col_mapa, col_panel = st.columns([7, 3])                       # el mapa a la izquierda, el panel a la derecha
with col_mapa:
    espacio_mapa = st.empty()                                  # un lugar reservado: el bloque 3 dibuja encima
    espacio_mapa.pydeck_chart(pdk.Deck(layers=[capas[capa or "Zonas"]], initial_view_state=vista,
                                       map_style="light" if capa == "Zonas" else "dark", tooltip={"text": "{texto}"}),
                              height=560)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · EL MAPA COMO FILTRO: clic en una zona o en un lugar
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   pickable=True                     esta capa se puede tocar
#   on_select="rerun"                 el clic vuelve a ejecutar la página…
#   selection_mode="single-object"    …con UN objeto elegido
#   st.session_state["mapa_N"]        lo que se tocó queda en la memoria: se lee ANTES de dibujar,
#                                     para resaltarlo y encuadrar la cámara
#   go.zona_de_influencia(punto, m)   el círculo en metros, hecho por geoia (en UTM 17 S)
#   shapely.contains_xy               ¿qué incidentes caen dentro del círculo o de la zona?
#   encuadre                          la cámara se acerca a lo elegido (zoom según su tamaño)
#   «Quitar selección»                el mapa cambia de nombre (key) y olvida el clic
#   espacio_mapa                      el lugar reservado en el bloque 2: este mapa reemplaza al simple
# 👀 Qué mirar: toque una parroquia (capa Zonas) o un cajero: todo lo de la derecha y lo de abajo
#    muestra solo eso, y la cámara se acerca.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.session_state.setdefault("mapa_n", 0)
clave_mapa = f"mapa_{st.session_state['mapa_n']}_{codigo_provincia}_{canton}"   # cambia con la zona: se olvida el clic
tocado = st.session_state.get(clave_mapa, {}).get("selection", {}).get("objects", {})

puntos = lugares[lugares["tipo"].isin(ver or []) & (lugares["codigo_provincia"] == codigo_provincia)]
if canton:
    puntos = puntos[puntos["codigo_canton"] == canton]
puntos = puntos.assign(color=puntos["tipo"].map(COLOR_LUGAR), texto=puntos["tipo"].str[:-1] + " · " + puntos["nombre"])

foco, etiqueta, extra = seleccion, zona, []                    # sin clic: toda la selección
if tocado.get("lugares"):                                      # clic en un lugar → círculo de N metros
    lugar = tocado["lugares"][0]
    forma = circulo(lugar["lon"], lugar["lat"], metros)
    etiqueta = f"{metros} m alrededor de {lugar['texto']}"
    extra.append(pdk.Layer("GeoJsonLayer", id="circulo", data=json.loads(shapely.to_geojson(forma)),
                           get_fill_color=[255, 255, 255, 40], get_line_color=[255, 255, 255], line_width_min_pixels=2))
elif tocado.get("zonas"):                                      # clic en una zona → la zona
    propiedades = tocado["zonas"][0].get("properties", tocado["zonas"][0])
    forma = zonas.loc[zonas[codigo_zona] == propiedades[codigo_zona], "geometry"].iloc[0]
    etiqueta = propiedades["nombre_visible"]
    extra.append(pdk.Layer("GeoJsonLayer", id="borde", data=json.loads(shapely.to_geojson(forma)), filled=False,
                           get_line_color=[255, 107, 53], line_width_min_pixels=4))
if extra:                                                      # filtrar todo y encuadrar la cámara
    foco = seleccion[shapely.contains_xy(forma, seleccion["lon"].to_numpy(), seleccion["lat"].to_numpy())]
    oeste, sur, este, norte = forma.bounds
    lado = max(este - oeste, norte - sur, 0.005)
    vista = pdk.ViewState(longitude=(oeste + este) / 2, latitude=(sur + norte) / 2,
                          zoom=min(16, math.log2(360 / lado) - 0.6), pitch=vista.pitch)

capas_mapa = [capas[capa or "Zonas"]] + extra
if not puntos.empty:
    capas_mapa.append(pdk.Layer("ScatterplotLayer", id="lugares", data=puntos, get_position=["lon", "lat"],
                                get_fill_color="color", get_line_color=[255, 255, 255], stroked=True,
                                get_radius=45, radius_min_pixels=4, line_width_min_pixels=1,
                                pickable=True, auto_highlight=True))
with col_mapa:                                                 # el mismo lugar del bloque 2: lo reemplaza
    espacio_mapa.pydeck_chart(pdk.Deck(layers=capas_mapa, initial_view_state=vista, tooltip={"text": "{texto}"},
                             map_style="light" if capa == "Zonas" else "dark"),
                    on_select="rerun", selection_mode="single-object", key=clave_mapa, height=560)
    st.caption("🖱️ Toque una zona (capa Zonas) o un lugar. Ctrl + arrastrar: girar e inclinar.")
    if extra and st.button("↩️ Quitar selección"):
        st.session_state["mapa_n"] += 1
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · ALREDEDOR DEL MAPA: números, barras y tabla de lo elegido
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   el panel derecho     tres números y las barras de los delitos de LO ELEGIDO EN EL MAPA
#   la tabla de abajo    las zonas (alfabéticas) con su barra; la tocada, marcada con 📌
#   comparación          cada número dice cuánto pesa lo elegido dentro de la zona completa
#   foco                 la tabla de incidentes que dejó el clic (o toda la selección)
# 👀 Qué mirar: toque un cajero en el centro de Quito y luego uno en las afueras: cambian todos.
# ══════════════════════════════════════════════════════════════════════════════════════════════

with col_panel:
    st.markdown(f"##### 🎯 {etiqueta}")
    st.metric("Incidentes", miles(len(foco)),
              f"{len(foco) / max(len(seleccion), 1) * 100:.1f} % de {zona}" if extra else None, delta_color="off", border=True)
    noche = foco["hora"].isin(NOCHE).mean() * 100 if len(foco) else 0
    st.metric("En la noche (18 a 24 h)", f"{noche:.0f} %",
              f"{noche - seleccion['hora'].isin(NOCHE).mean() * 100:+.0f} puntos frente a {zona}" if extra else None,
              delta_color="inverse", border=True)
    vecinos = puntos if not extra else puntos[shapely.contains_xy(forma, puntos["lon"].to_numpy(), puntos["lat"].to_numpy())]
    st.metric("Lugares dentro" if extra else "Lugares en el mapa", miles(len(vecinos)),
              " · ".join(f"{n} {t.lower()}" for t, n in vecinos["tipo"].value_counts().items()) or None,
              delta_color="off", border=True)
    if len(foco):
        st.bar_chart(foco["delito"].value_counts().head(5).sort_values(), horizontal=True, height=220,
                     color="#ff6b35", x_label="", y_label="")

tabla = en_orden_alfabetico(zonas[[codigo_zona, "nombre_visible", "incidentes"]].copy(), "nombre_visible")
if tocado.get("zonas"):
    tabla["nombre_visible"] = tabla.apply(lambda f: ("📌 " if f["nombre_visible"] == etiqueta else "") + f["nombre_visible"], axis=1)
t1, t2 = st.columns([3, 4])
t1.dataframe(tabla.drop(columns=codigo_zona), hide_index=True, width="stretch", height=300, column_config={
    "nombre_visible": "Parroquia" if canton else "Cantón",
    "incidentes": st.column_config.ProgressColumn("Incidentes", format="%d", min_value=0,
                                                  max_value=int(max(tabla["incidentes"].max(), 1)))})
por_mes = foco.groupby("mes").size().reindex(range(1, 13), fill_value=0)
por_mes.index = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
t2.markdown(f"**Mes a mes · {etiqueta}**")
t2.bar_chart(por_mes, height=260, color="#0f2742", x_label="", y_label="", sort=False)
