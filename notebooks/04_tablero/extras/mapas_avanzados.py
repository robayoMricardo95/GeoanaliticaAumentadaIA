"""Pieza extra (versión completa) · Mapas avanzados: cambiar de capa, hacer clic en una zona o en un lugar y filtrar todo.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/extras/mapas_avanzados.py

Qué es: el mapa deja de ser un dibujo y pasa a ser un FILTRO. Con un clic en una parroquia, los
números, las barras y la tabla de alrededor muestran solo esa parroquia. Con un clic en un cajero,
un colegio o una UPC, se dibuja un círculo de N metros y todo muestra lo que pasa a su alrededor.
Además: cuatro formas de ver los mismos puntos (zonas, puntos, hexágonos en 3D y calor), un
encuadre automático en lo que se eligió, una zona DIBUJADA con el mouse (bloque 5) y hexágonos que
se tocan (bloque 6): en los dos, todo lo de la derecha se recalcula con lo que quedó adentro.

La librería es pydeck (mapas en el navegador, con 3D). El círculo en metros lo dibuja geoia
(go.zona_de_influencia, en metros): la página nunca mide por su cuenta.

CÓMO LEER ESTE ARCHIVO
    Cada BLOQUE es una parte de la página. Su encabezado dice qué es cada función (📖), qué mirar
    en la página (👀) y qué probar (✏️). Dentro, los sub-bloques (── 3.1 ──) dicen qué se arma en
    cada pedazo, y cada función nueva lleva al lado qué hace y sus parámetros principales.

Revisión con la lista de chequeo del curso:
    python notebooks/04_tablero/revisar.py notebooks/04_tablero/extras/mapas_avanzados.py
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LOS DATOS: incidentes, zonas y lugares (todo con caché)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   cuatro capas        incidentes (puntos, módulo 02), zonas (polígonos INEC), lugares
#                       (cajeros del módulo 03 en todo el país; colegios, UPC, hospitales y
#                       comercios de OpenStreetMap solo en Quito urbano) y población por sector
#                       censal (Censo 2022, dato real, solo Quito urbano)
#   simplificado=True   bordes más livianos (200 m): el navegador los dibuja rápido
#   GeoJSON             el formato en que viajan los polígonos al navegador
#   lon, lat            pydeck pide columnas en grados (EPSG:4326)
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 0.1 · Las librerías ───────────────────────────────────────────────────────────────────────
import json                                                    # los polígonos como GeoJSON
import math                                                    # el acercamiento según el tamaño de la zona
import unicodedata                                             # ordenar sin que molesten las tildes

import pandas as pd                                            # tablas
import pydeck as pdk                                           # mapas en el navegador (2D y 3D)
import shapely                                                 # ¿este punto cae dentro de este círculo?
import streamlit as st                                         # el tablero
from shapely.geometry import Point, shape                      # un punto; un dibujo (GeoJSON) a polígono

from geoia import accesibilidad as ga6                          # población por sector censal (módulo 06)
from geoia import introduccion as gi                           # límites, provincias y leer capas (módulo 01)
from geoia import operaciones as go                            # incidentes, OSM y zona de influencia
from geoia import tablero as gb                                # cantones de cada provincia
from geoia import tratamiento as gt                            # cajeros validados (módulo 03)

# ── 0.2 · La página y los colores ─────────────────────────────────────────────────────────────
st.set_page_config(page_title="Extra · Mapas", page_icon="🗺️", layout="wide")

PALETA = [[255, 237, 160], [254, 178, 76], [253, 141, 60], [240, 59, 32], [189, 0, 38]]   # 5 clases: amarillo → rojo (pydeck pide [rojo, verde, azul])
COLOR_LUGAR = {"Cajeros": [0, 150, 199], "Colegios": [123, 44, 191], "UPC": [17, 138, 178], "Hospitales": [6, 214, 160],
               "Comercios": [255, 190, 11]}
NOCHE = list(range(18, 24))                                    # horas de la noche


# ── 0.3 · Dos ayudas: ordenar sin tildes y escribir miles ─────────────────────────────────────
def en_orden_alfabetico(tabla, columna):
    sin_tildes = lambda serie: serie.map(                      # noqa: E731
        lambda texto: unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower())
    return tabla.sort_values(columna, key=sin_tildes).reset_index(drop=True)


def miles(numero):
    """34821 → '34 821': solo el número lleva espacio de miles (las comas del texto no se tocan)."""
    return f"{numero:,.0f}".replace(",", " ")


# ── 0.4 · Los incidentes: un punto por fila, con lon y lat ────────────────────────────────────
@st.cache_data(show_spinner="Leyendo los incidentes (solo la primera vez)…")
def leer_incidentes():
    capa = go.cargar_incidentes()
    capa = capa[capa.geometry.notna() & ~capa.geometry.is_empty]   # solo los que tienen punto
    return pd.DataFrame({
        "lon": capa.geometry.x, "lat": capa.geometry.y,       # geometry.x / .y: la longitud y la latitud del punto
        "hora": pd.to_numeric(capa["hora"].str[:2], errors="coerce").astype("Int64"),
        "mes": capa["fecha"].dt.month,
        "delito": capa["delito"].str.capitalize(),
        "codigo_provincia": capa["codigo_provincia"].astype(str),
        "codigo_canton": capa["codigo_canton"].astype(str),
        "codigo_parroquia": capa["codigo_parroquia"].astype(str),
    })


# ── 0.5 · Las zonas: cantones o parroquias con bordes livianos ────────────────────────────────
@st.cache_data
def leer_zonas(nivel):
    """Cantones o parroquias del INEC con bordes simplificados."""
    return gi.cargar_limites(nivel, simplificado=True)         # gi.cargar_limites(nivel, simplificado): los polígonos del INEC


# ── 0.6 · Los lugares de interés: cajeros, colegios, UPC, hospitales y comercios ──────────────
@st.cache_data(show_spinner="Leyendo los lugares…")
def leer_lugares():
    """Cajeros (abril 2020, todo el país) y colegios, UPC, hospitales y comercios de OSM (Quito urbano)."""
    # Cajeros: los del módulo 03, solo abril de 2020 y solo los que tienen coordenadas
    cajeros = gt.cargar_cajeros()                              # gt.cargar_cajeros(): los cajeros ya limpios (módulo 03)
    cajeros = cajeros[cajeros["mes"] == "2020-04-01"].dropna(subset=["latitud", "longitud"])   # dropna(subset): sin coordenadas, fuera
    partes = [pd.DataFrame({"tipo": "Cajeros", "nombre": cajeros["institucion"].str.title() + " · " + cajeros["nombre_cajero"].str.title(),
                            "lon": cajeros["longitud"], "lat": cajeros["latitud"],
                            "codigo_provincia": cajeros["codigo_provincia"].astype(str),
                            "codigo_canton": cajeros["codigo_canton"].astype(str)})]
    # Colegios, UPC y hospitales de OpenStreetMap (Quito urbano)
    for tipo, capa in [("Colegios", "colegios"), ("UPC", "upc"), ("Hospitales", "hospitales")]:
        osm = go.cargar_osm(capa)                              # go.cargar_osm(nombre): una capa de OSM del curso
        partes.append(pd.DataFrame({"tipo": tipo, "nombre": osm["nombre"], "lon": osm.geometry.x, "lat": osm.geometry.y,
                                    "codigo_provincia": "17", "codigo_canton": "1701"}))
    # Comercios de OpenStreetMap (Quito urbano)
    comercios = gi.leer_capa("datos/publicos/OSM/comercios.gpkg")   # supermercados, mercados y centros comerciales
    partes.append(pd.DataFrame({"tipo": "Comercios", "nombre": comercios["tipo"] + " · " + comercios["nombre"].fillna("sin nombre"),
                                "lon": comercios.geometry.x, "lat": comercios.geometry.y,
                                "codigo_provincia": "17", "codigo_canton": "1701"}))
    return pd.concat(partes, ignore_index=True)                # pd.concat: todas las partes, una debajo de otra


# ── 0.7 · La población: un punto por sector censal con sus personas ───────────────────────────
@st.cache_data(show_spinner="Leyendo la población por sector censal…")
def leer_poblacion():
    """Personas por sector censal de Quito urbano (Censo 2022): un punto por sector, dentro del sector."""
    sectores = ga6.cargar_poblacion_sectores()                 # ga6.cargar_poblacion_sectores(): sectores con su población
    punto = sectores.geometry.representative_point()           # un punto que SIEMPRE cae dentro del sector
    return pd.DataFrame({"lon": punto.x, "lat": punto.y, "poblacion": sectores["poblacion"]})


# ── 0.8 · El círculo en metros, hecho por geoia ───────────────────────────────────────────────
@st.cache_data
def circulo(lon, lat, metros):
    """El círculo de N metros alrededor de un punto (geoia lo dibuja en metros, en UTM 17 S)."""
    return go.zona_de_influencia(Point(lon, lat), metros).geometry.iloc[0]   # go.zona_de_influencia(capa, metros): el buffer


# ── 0.9 · El título y los datos ───────────────────────────────────────────────────────────────
st.title("🗺️ Extra · Mapas que filtran")
incidentes = leer_incidentes()
lugares = leer_lugares()
poblacion = leer_poblacion()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · LOS FILTROS DE SIEMPRE Y LOS DEL MAPA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   provincia → cantón   la cadena DPA del paso 2 (alfabética)
#   tipo de delito       por frecuencia
#   capa del mapa        cuatro formas de ver lo mismo: zonas, puntos, hexágonos 3D o calor
#   lugares              qué puntos de interés se dibujan encima (y se pueden tocar)
#   metros               el radio del círculo alrededor del lugar que se toque
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 1.1 · Las opciones por defecto: abre en Pichincha, Quito ──────────────────────────────────
provincias = en_orden_alfabetico(gi.listar_provincias(), "provincia")
st.session_state.setdefault("provincia", "Pichincha")
st.session_state.setdefault("canton", "Quito")

# ── 1.2 · Los selectores en la barra lateral: dónde y qué delito ──────────────────────────────
with st.sidebar:
    st.markdown("## 🧭 ¿Dónde?")
    # Provincia → cantón (la cadena del paso 2); cada elección ya recorta la tabla «seleccion»
    provincia = st.selectbox("Provincia", provincias["provincia"], key="provincia")
    codigo_provincia = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
    cantones = en_orden_alfabetico(gb.opciones_cantones(provincia), "nombre")
    opciones = ["Todos"] + cantones["nombre"].tolist()
    if st.session_state.get("canton") not in opciones:         # cambió la provincia: el cantón vuelve a «Todos»
        st.session_state["canton"] = "Todos"
    nombre_canton = st.selectbox("Cantón", opciones, key="canton")
    canton = None if nombre_canton == "Todos" else cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]
    seleccion = incidentes[incidentes["codigo_provincia"] == codigo_provincia]
    if canton:
        seleccion = seleccion[seleccion["codigo_canton"] == canton]
    # Tipo de delito: del más frecuente al menos frecuente en ESTA zona
    frecuencia = seleccion["delito"].value_counts()
    nombre_delito = st.selectbox("Tipo de delito", ["Todos"] + frecuencia.index.tolist())
    if nombre_delito != "Todos":
        seleccion = seleccion[seleccion["delito"] == nombre_delito]

# ── 1.3 · Los selectores del mapa: capa, lugares y metros ─────────────────────────────────────
    st.markdown("## 🗺️ El mapa")
    capa = st.segmented_control("Capa", ["Zonas", "Puntos", "Hexágonos", "Calor"], default="Zonas")   # uno solo, botones pegados
    ver = st.pills("Lugares encima", list(COLOR_LUGAR), selection_mode="multi", default=["Cajeros"])   # st.pills(…, selection_mode="multi"): varios a la vista
    metros = st.slider("Metros alrededor del lugar tocado", 100, 1500, 500, step=100)   # st.slider(etiqueta, mínimo, máximo, valor, step)
    if codigo_provincia != "17":
        st.caption("Colegios, UPC, hospitales, comercios y población por sector solo están en Quito urbano.")
zona = nombre_canton if canton else provincia
st.caption(f"📍 {zona} · {nombre_delito.lower()} · {miles(len(seleccion))} incidentes simulados")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · CUATRO CAPAS PARA LOS MISMOS PUNTOS
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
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

# ── 2.1 · Las zonas con su conteo y su color (5 clases por cuantiles) ─────────────────────────
nivel, codigo_zona = ("parroquias", "codigo_parroquia") if canton else ("cantones", "codigo_canton")
zonas = leer_zonas(nivel)
zonas = zonas[zonas["codigo_canton"] == canton] if canton else zonas[zonas["codigo_provincia"] == codigo_provincia]
conteo = seleccion.groupby(codigo_zona).size()
cuantos = zonas[codigo_zona].map(conteo)                       # incidentes de cada zona (vacío = 0)
zonas = zonas.assign(incidentes=cuantos.fillna(0).astype(int))
clases = min(len(PALETA), zonas["incidentes"].nunique())
zonas["clase"] = pd.qcut(zonas["incidentes"].rank(method="first"), clases, labels=False) if clases > 1 else 0   # pd.qcut(valores, n, labels=False): la clase 0..n-1 de cada zona
zonas["color"] = zonas["clase"].map(dict(enumerate(PALETA)))
zonas["texto"] = zonas["nombre_visible"] + ": " + zonas["incidentes"].astype(str) + " incidentes"   # lo que sale al pasar el mouse
geojson = json.loads(zonas[[codigo_zona, "nombre_visible", "incidentes", "color", "texto", "geometry"]].to_json())   # to_json(): la capa como GeoJSON

# ── 2.2 · Las cuatro capas de pydeck ──────────────────────────────────────────────────────────
# pdk.Layer(tipo, id, data, …): una capa del mapa. Parámetros que se repiten:
#   get_position=["lon", "lat"]   de qué columnas sale cada punto
#   get_fill_color                el color de relleno ([r, g, b, transparencia] o el nombre de una columna)
#   pickable=True                 se puede tocar · auto_highlight=True: se ilumina al pasar el mouse
#   radius / elevation_scale      el tamaño del hexágono (m) y cuánto se levanta la columna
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

# ── 2.3 · La cámara y el mapa (a la izquierda; el panel va a la derecha) ──────────────────────
centro = dict(longitude=float(seleccion["lon"].median()), latitude=float(seleccion["lat"].median()))
vista = pdk.ViewState(**centro, zoom=10.5 if canton else 8, pitch=50 if capa == "Hexágonos" else 0)   # pdk.ViewState(longitude, latitude, zoom, pitch)

col_mapa, col_panel = st.columns([7, 3])                       # el mapa a la izquierda, el panel a la derecha
with col_mapa:
    espacio_mapa = st.empty()                                  # st.empty(): un lugar reservado; el bloque 3 dibuja encima
    # pdk.Deck(layers, initial_view_state, map_style, tooltip): el mapa completo
    # st.pydeck_chart(deck, height): lo muestra en la página
    espacio_mapa.pydeck_chart(pdk.Deck(layers=[capas[capa or "Zonas"]], initial_view_state=vista,
                                       map_style="light" if capa == "Zonas" else "dark", tooltip={"text": "{texto}"}),
                              height=560)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · EL MAPA COMO FILTRO: clic en una zona o en un lugar
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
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

# ── 3.1 · Leer lo que se tocó en el mapa (antes de dibujarlo) ─────────────────────────────────
st.session_state.setdefault("mapa_n", 0)
clave_mapa = f"mapa_{st.session_state['mapa_n']}_{codigo_provincia}_{canton}"   # cambia con la zona: se olvida el clic
tocado = st.session_state.get(clave_mapa, {}).get("selection", {}).get("objects", {})   # {id de la capa: [objetos tocados]}

# ── 3.2 · Los lugares que se dibujan encima, con su color y su texto ──────────────────────────
puntos = lugares[lugares["tipo"].isin(ver or []) & (lugares["codigo_provincia"] == codigo_provincia)]
if canton:
    puntos = puntos[puntos["codigo_canton"] == canton]
puntos = puntos.assign(color=puntos["tipo"].map(COLOR_LUGAR), texto=puntos["tipo"].str[:-1] + " · " + puntos["nombre"])

# ── 3.3 · Lo que pasa al tocar: un lugar da un círculo; una zona, su borde ────────────────────
foco, etiqueta, extra = seleccion, zona, []                    # sin clic: toda la selección
if tocado.get("lugares"):                                      # clic en un lugar → círculo de N metros
    lugar = tocado["lugares"][0]
    forma = circulo(lugar["lon"], lugar["lat"], metros)
    etiqueta = f"{metros} m alrededor de {lugar['texto']}"
    extra.append(pdk.Layer("GeoJsonLayer", id="circulo", data=json.loads(shapely.to_geojson(forma)),   # shapely.to_geojson(forma): la forma como texto GeoJSON
                           get_fill_color=[255, 255, 255, 40], get_line_color=[255, 255, 255], line_width_min_pixels=2))
elif tocado.get("zonas"):                                      # clic en una zona → la zona
    propiedades = tocado["zonas"][0].get("properties", tocado["zonas"][0])
    forma = zonas.loc[zonas[codigo_zona] == propiedades[codigo_zona], "geometry"].iloc[0]
    etiqueta = propiedades["nombre_visible"]
    extra.append(pdk.Layer("GeoJsonLayer", id="borde", data=json.loads(shapely.to_geojson(forma)), filled=False,
                           get_line_color=[255, 107, 53], line_width_min_pixels=4))

# ── 3.4 · Filtrar lo que cae dentro y acercar la cámara ───────────────────────────────────────
if extra:                                                      # filtrar todo y encuadrar la cámara
    # shapely.contains_xy(forma, x, y): True para cada punto que cae dentro (miles a la vez)
    foco = seleccion[shapely.contains_xy(forma, seleccion["lon"].to_numpy(), seleccion["lat"].to_numpy())]
    oeste, sur, este, norte = forma.bounds                     # .bounds: el rectángulo que encierra la forma
    lado = max(este - oeste, norte - sur, 0.005)
    vista = pdk.ViewState(longitude=(oeste + este) / 2, latitude=(sur + norte) / 2,
                          zoom=min(16, math.log2(360 / lado) - 0.6), pitch=vista.pitch)   # más chica la forma, más zoom

# ── 3.5 · El mapa que se puede tocar (reemplaza al del bloque 2) ──────────────────────────────
capas_mapa = [capas[capa or "Zonas"]] + extra
if not puntos.empty:                                           # los lugares, encima y tocables
    capas_mapa.append(pdk.Layer("ScatterplotLayer", id="lugares", data=puntos, get_position=["lon", "lat"],
                                get_fill_color="color", get_line_color=[255, 255, 255], stroked=True,
                                get_radius=45, radius_min_pixels=4, line_width_min_pixels=1,
                                pickable=True, auto_highlight=True))
with col_mapa:                                                 # el mismo lugar del bloque 2: lo reemplaza
    # st.pydeck_chart(…, on_select="rerun", selection_mode="single-object", key): tocar un objeto
    # vuelve a ejecutar la página y lo guarda en st.session_state[key]
    espacio_mapa.pydeck_chart(pdk.Deck(layers=capas_mapa, initial_view_state=vista, tooltip={"text": "{texto}"},
                             map_style="light" if capa == "Zonas" else "dark"),
                    on_select="rerun", selection_mode="single-object", key=clave_mapa, height=560)
    st.caption("🖱️ Toque una zona (capa Zonas) o un lugar. Ctrl + arrastrar: girar e inclinar.")
    if extra and st.button("↩️ Quitar selección"):             # otro nombre (key) para el mapa = se olvida el clic
        st.session_state["mapa_n"] += 1
        st.rerun()                                             # st.rerun(): vuelve a ejecutar la página ya


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · ALREDEDOR DEL MAPA: números, barras y tabla de lo elegido
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   el panel derecho     tres números y las barras de los delitos de LO ELEGIDO EN EL MAPA
#   la tabla de abajo    las zonas (alfabéticas) con su barra; la tocada, marcada con 📌
#   comparación          cada número dice cuánto pesa lo elegido dentro de la zona completa
#   foco                 la tabla de incidentes que dejó el clic (o toda la selección)
# 👀 Qué mirar: toque un cajero en el centro de Quito y luego uno en las afueras: cambian todos.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 4.1 · El panel de la derecha: tres números y los delitos de lo elegido ────────────────────
with col_panel:
    st.markdown(f"##### 🎯 {etiqueta}")
    st.metric("Incidentes", miles(len(foco)),                  # el delta compara con la zona completa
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
        st.bar_chart(foco["delito"].value_counts().head(5).sort_values(), horizontal=True, height=220,   # los 5 delitos, en barras acostadas
                     color="#ff6b35", x_label="", y_label="")

# ── 4.2 · Abajo: la tabla de zonas (la tocada con 📌) y el mes a mes ──────────────────────────
tabla = en_orden_alfabetico(zonas[[codigo_zona, "nombre_visible", "incidentes"]].copy(), "nombre_visible")
if tocado.get("zonas"):
    tabla["nombre_visible"] = tabla.apply(lambda f: ("📌 " if f["nombre_visible"] == etiqueta else "") + f["nombre_visible"], axis=1)
t1, t2 = st.columns([3, 4])
t1.dataframe(tabla.drop(columns=codigo_zona), hide_index=True, width="stretch", height=300, column_config={
    "nombre_visible": "Parroquia" if canton else "Cantón",
    "incidentes": st.column_config.ProgressColumn("Incidentes", format="%d", min_value=0,   # una barra dentro de la celda
                                                  max_value=int(max(tabla["incidentes"].max(), 1)))})
por_mes = foco.groupby("mes").size().reindex(range(1, 13), fill_value=0)
por_mes.index = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
t2.markdown(f"**Mes a mes · {etiqueta}**")
t2.bar_chart(por_mes, height=260, color="#0f2742", x_label="", y_label="", sort=False)   # sort=False: los meses en su orden


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · DIBUJAR UNA ZONA CON EL MOUSE Y RECALCULAR TODO
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   folium + st_folium           el mapa de Leaflet (módulo 01) dentro de Streamlit, y lo que el
#                                usuario hace en él vuelve a Python
#   plugins.Draw                 la barra de dibujo: rectángulo, polígono o círculo
#   returned_objects             qué devuelve el mapa; aquí SOLO el último dibujo (así mover o
#                                acercar el mapa no vuelve a ejecutar la página)
#   GeoJSON → shape()            el dibujo llega como texto GeoJSON; shapely lo vuelve polígono
#   círculo dibujado             llega como un punto con su radio: geoia lo vuelve círculo en metros
#   shapely.contains_xy          ¿qué incidentes, lugares y sectores censales caen dentro?
#   población dentro             la suma de los sectores censales cuyo punto cae dentro (Censo 2022)
#   tasa por 1 000 habitantes    incidentes ÷ población × 1 000: compara zonas de distinto tamaño
#   el panel derecho             números, la hora del día, la tabla de delitos y los lugares de adentro
# 👀 Qué mirar: en Quito, dibuje un rectángulo sobre el centro histórico y después uno en el
#    norte: los incidentes de adentro se prenden y todo el panel cambia. Pruebe también un círculo.
# ✏️ Pruebe: dibuje un polígono que siga una avenida. ¿Cambia mucho la hora pico?
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 5.1 · Las librerías de este bloque ────────────────────────────────────────────────────────
import altair as alt                                           # el gráfico de las horas
import numpy as np                                             # cuentas con muchos puntos a la vez
import folium                                                  # el mapa de Leaflet
from folium import plugins                                     # la barra de dibujo y el calor
from streamlit_folium import st_folium                         # el mapa de folium dentro de Streamlit


# ── 5.2 · El panel de la derecha (lo usan este bloque y el 6) ─────────────────────────────────
def panel_de(dentro, lugares_dentro, personas, etiqueta, total):
    """El panel derecho: lo que pasa DENTRO de la forma elegida (dibujo o hexágono)."""
    st.markdown(f"##### 🎯 {etiqueta}")
    # Dos números: incidentes dentro y personas que viven ahí (con la tasa por 1 000)
    a, b = st.columns(2)
    a.metric("Incidentes dentro", miles(len(dentro)), f"{len(dentro) / max(total, 1) * 100:.1f} % de {zona}",
             delta_color="off", border=True)
    if personas:                                               # solo hay población por sector en Quito urbano
        b.metric("Personas que viven ahí", miles(personas), f"{len(dentro) / personas * 1000:.1f} por 1 000 hab.".replace(".", ","),
                 delta_color="off", border=True)
    else:
        b.metric("Personas que viven ahí", "—", "solo en Quito urbano", delta_color="off", border=True)
    if len(dentro):
        # ¿A qué hora? Barras por hora; las de la noche, en otro color
        horas = dentro.groupby("hora").size().reindex(range(24), fill_value=0).rename_axis("hora").reset_index(name="incidentes")
        horas["franja"] = horas["hora"].map(lambda h: "Noche" if h in NOCHE else "Día")
        st.altair_chart(alt.Chart(horas, title="¿A qué hora?").mark_bar().encode(
            x=alt.X("hora:O", title=None), y=alt.Y("incidentes:Q", title=None),   # :O = categoría ordenada · :Q = número
            color=alt.Color("franja:N", scale=alt.Scale(domain=["Día", "Noche"], range=["#f4a261", "#264653"]), legend=None),   # domain → range: qué color a cada valor
            tooltip=["hora", "incidentes"]).properties(height=170), width="stretch")
        # ¿Qué pasa? La tabla de delitos con una barra en cada fila
        delitos = dentro["delito"].value_counts().rename_axis("delito").reset_index(name="incidentes")
        st.dataframe(delitos, hide_index=True, width="stretch", height=210, column_config={
            "delito": "¿Qué pasa?",
            "incidentes": st.column_config.ProgressColumn("Incidentes", format="%d", min_value=0,
                                                          max_value=int(delitos["incidentes"].max()))})
    if len(lugares_dentro):                                    # los lugares de adentro, contados por tipo
        st.markdown("**Lugares dentro:** " + " · ".join(f"{n} {t if t == 'UPC' else t.lower()}"
                                                     for t, n in lugares_dentro["tipo"].value_counts().items()))


# ── 5.3 · El mapa de folium: calor de fondo y la barra de dibujo ──────────────────────────────
st.divider()
st.subheader("✏️ Dibuje una zona: todo se recalcula con lo que quede adentro")
st.session_state.setdefault("dibujo", None)                    # el último dibujo queda en la memoria
# folium.Map(location=[lat, lon], zoom_start, tiles): el mapa base · tiles = el fondo
mapa_dibujo = folium.Map(location=[centro["latitude"], centro["longitude"]], zoom_start=13 if canton else 9,
                         tiles="OpenStreetMap")              # sin clave (CARTO ahora pide una en folium)
# plugins.HeatMap(lista de [lat, lon], radius, blur, min_opacity): la mancha de calor
plugins.HeatMap(seleccion[["lat", "lon"]].to_numpy().tolist(), radius=9, blur=12, min_opacity=0.25,
                name="Incidentes (calor)").add_to(mapa_dibujo)   # de fondo: dónde se concentran
# plugins.Draw(draw_options, edit_options): qué formas se pueden dibujar (True) y cuáles no (False)
plugins.Draw(draw_options={"polyline": False, "marker": False, "circlemarker": False,
                           "rectangle": True, "polygon": True, "circle": True},
             edit_options={"edit": False}).add_to(mapa_dibujo)

# ── 5.4 · Lo que pasa cuando hay un dibujo: qué cae adentro y cómo se pinta ───────────────────
dibujo = st.session_state["dibujo"]
if dibujo:                                                     # hay una zona dibujada: se filtra todo
    # El dibujo → una forma de shapely (el círculo, con geoia en metros)
    geometria = dibujo["geometry"]
    if geometria["type"] == "Point":                           # un círculo llega como punto + radio en metros
        lon_c, lat_c = geometria["coordinates"]
        forma_dibujo = circulo(lon_c, lat_c, round(dibujo["properties"]["radius"]))
    else:
        forma_dibujo = shape(geometria)                        # shape(GeoJSON): rectángulo o polígono, ya en lon y lat
    # Qué cae adentro: incidentes, lugares y personas
    dentro = seleccion[shapely.contains_xy(forma_dibujo, seleccion["lon"].to_numpy(), seleccion["lat"].to_numpy())]
    lugares_zona = lugares[(lugares["codigo_provincia"] == codigo_provincia)]
    lugares_dentro = lugares_zona[shapely.contains_xy(forma_dibujo, lugares_zona["lon"].to_numpy(), lugares_zona["lat"].to_numpy())]
    personas = int(poblacion.loc[shapely.contains_xy(forma_dibujo, poblacion["lon"].to_numpy(),
                                                     poblacion["lat"].to_numpy()), "poblacion"].sum())
    # Pintar en el mapa: el borde del dibujo, los incidentes de adentro y los lugares
    folium.GeoJson(shapely.to_geojson(forma_dibujo), name="Zona dibujada",   # folium.GeoJson(datos, style_function): una forma con su estilo
                   style_function=lambda _: {"color": "#e63946", "weight": 3, "fillOpacity": 0.05}).add_to(mapa_dibujo)
    prendidos = folium.FeatureGroup(name="Incidentes dentro").add_to(mapa_dibujo)   # folium.FeatureGroup: un grupo de puntos que se prende o apaga junto
    for fila in dentro.head(3000).itertuples():               # se prenden (hasta 3 000, para que el mapa no se ponga lento)
        # folium.CircleMarker([lat, lon], radius, color, fill_opacity, tooltip): un punto de tamaño fijo en pantalla
        folium.CircleMarker([fila.lat, fila.lon], radius=2, color="#e63946", fill=True, weight=0,
                            fill_opacity=0.8, tooltip=f"{fila.delito} · {fila.hora} h").add_to(prendidos)
    for fila in lugares_dentro.itertuples():                   # y los lugares de adentro, con su color
        r, g, b = COLOR_LUGAR[fila.tipo]
        folium.CircleMarker([fila.lat, fila.lon], radius=6, color="white", weight=1, fill=True,
                            fill_color=f"#{r:02x}{g:02x}{b:02x}", fill_opacity=1, tooltip=fila.nombre).add_to(mapa_dibujo)   # [r, g, b] → "#rrggbb"
    oeste, sur, este, norte = forma_dibujo.bounds
    mapa_dibujo.fit_bounds([[sur, oeste], [norte, este]])     # fit_bounds([[sur, oeste], [norte, este]]): la cámara va a la zona dibujada

# ── 5.5 · El mapa a la izquierda (devuelve el dibujo) y el panel a la derecha ─────────────────
izquierda, derecha = st.columns([3, 2])                        # el mapa a la izquierda, el panel a la derecha
with izquierda:
    # st_folium(mapa, key, height, use_container_width, returned_objects): muestra el mapa de folium
    # y devuelve lo que pidamos; aquí solo «last_active_drawing», el último dibujo
    salida = st_folium(mapa_dibujo, key=f"dibujo_{codigo_provincia}_{canton}", height=560, use_container_width=True,
                       returned_objects=["last_active_drawing"])
    nuevo = (salida or {}).get("last_active_drawing")
    if nuevo and nuevo != st.session_state["dibujo"]:         # un dibujo nuevo: se guarda y se recalcula
        st.session_state["dibujo"] = nuevo
        st.rerun()
    st.caption("✏️ Use la barra de la izquierda del mapa: ⬛ rectángulo, ⬟ polígono o ⚪ círculo.")
    if dibujo and st.button("🧽 Borrar el dibujo"):
        st.session_state["dibujo"] = None
        st.rerun()
with derecha:
    if dibujo:
        panel_de(dentro, lugares_dentro, personas, "La zona dibujada", len(seleccion))
    else:
        st.info("Dibuje un rectángulo, un polígono o un círculo sobre el mapa. Aquí aparecerá lo que pasa adentro: "
                "cuántos incidentes, a qué hora, qué delitos, cuánta gente vive ahí y qué lugares hay.")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · HEXÁGONOS QUE SE TOCAN
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   hexágono             una celda de seis lados; todas iguales, así se comparan sin que el tamaño
#                        de la parroquia engañe (módulo 02)
#   lado en metros       el tamaño de la celda; más chico = más detalle, más celdas
#   el número del hexágono   a cada punto (incidente, lugar o sector censal) se le calcula en qué
#                        hexágono cae, con una fórmula (no hace falta unir capas)
#   PolygonLayer         dibuja los hexágonos; pickable + on_select: se pueden tocar
#   al tocar uno         sus incidentes se prenden en el mapa y el panel muestra solo ese hexágono
# 👀 Qué mirar: toque el hexágono más rojo y luego uno amarillo. ¿Cambia la hora pico?
#    ¿Cuánta gente vive en cada uno?
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 6.1 · La rejilla de hexágonos: en qué hexágono cae cada punto y sus seis esquinas ─────────
RAIZ_3 = math.sqrt(3)
LON_0, LAT_0 = -78.5, -1.5                                     # un origen fijo para todo Ecuador
METROS_LON = 111_320 * math.cos(math.radians(LAT_0))           # metros por grado de longitud (cerca del ecuador)
METROS_LAT = 110_574                                           # metros por grado de latitud


def hexagono_de(lon, lat, lado):
    """El número del hexágono (de lado `lado` metros) donde cae cada punto: 'q_r'."""
    x = (np.asarray(lon) - LON_0) * METROS_LON                 # 1. pasar a metros desde el origen
    y = (np.asarray(lat) - LAT_0) * METROS_LAT
    q = (RAIZ_3 / 3 * x - y / 3) / lado                        # 2. coordenadas en la rejilla hexagonal
    r = (2 / 3 * y) / lado
    s = -q - r                                                 #    (las tres suman cero)
    qr, rr, sr = np.round(q), np.round(r), np.round(s)         # 3. redondear al hexágono más cercano…
    dq, dr, ds = abs(qr - q), abs(rr - r), abs(sr - s)
    arreglar_q = (dq > dr) & (dq > ds)                         #    …corrigiendo la coordenada que más se movió
    arreglar_r = ~arreglar_q & (dr > ds)
    qr, rr = np.where(arreglar_q, -rr - sr, qr), np.where(arreglar_r, -qr - sr, rr)   # np.where(condición, si, no)
    return np.char.add(np.char.add(qr.astype(int).astype(str), "_"), rr.astype(int).astype(str))   # 4. el nombre: "q_r"


def esquinas(numero, lado):
    """Las seis esquinas (lon, lat) del hexágono 'q_r'."""
    q, r = map(int, numero.split("_"))
    cx, cy = lado * RAIZ_3 * (q + r / 2), lado * 1.5 * r       # el centro, en metros
    return [[LON_0 + (cx + lado * math.cos(math.radians(60 * k + 30))) / METROS_LON,   # una esquina cada 60°
             LAT_0 + (cy + lado * math.sin(math.radians(60 * k + 30))) / METROS_LAT] for k in range(6)]


# ── 6.2 · El selector del tamaño y el conteo por hexágono ─────────────────────────────────────
st.divider()
st.subheader("⬡ Toque un hexágono: sus incidentes se prenden y el panel muestra solo ese hexágono")
lado = st.select_slider("Lado del hexágono (metros)", [250, 400, 600, 1000, 2000, 5000],   # st.select_slider(etiqueta, opciones, value)
                        value=400 if canton else 5000)
con_hex = seleccion.assign(hexagono=hexagono_de(seleccion["lon"], seleccion["lat"], lado))   # cada incidente con su hexágono
celdas = con_hex.groupby("hexagono").size().rename("incidentes").reset_index()   # una fila por hexágono con su conteo
celdas["clase"] = pd.qcut(celdas["incidentes"].rank(method="first"), min(5, len(celdas)), labels=False) if len(celdas) > 1 else 0
celdas["color"] = celdas["clase"].map(dict(enumerate(PALETA)))
celdas["poligono"] = celdas["hexagono"].map(lambda h: esquinas(h, lado))   # las seis esquinas, para dibujarlo
celdas["texto"] = celdas["incidentes"].astype(str) + " incidentes"

# ── 6.3 · Lo que pasa al tocar un hexágono: borde, incidentes prendidos y cámara ──────────────
clave_hex = f"hex_{codigo_provincia}_{canton}_{lado}_{nombre_delito}"
tocado_hex = st.session_state.get(clave_hex, {}).get("selection", {}).get("objects", {}).get("hexagonos", [])
# pdk.Layer("PolygonLayer", data, get_polygon, get_fill_color, pickable): un polígono por fila,
# con las esquinas de la columna «poligono»
capas_hex = [pdk.Layer("PolygonLayer", id="hexagonos", data=celdas, get_polygon="poligono", get_fill_color="color",
                       get_line_color=[255, 255, 255], line_width_min_pixels=0.5, opacity=0.6,
                       pickable=True, auto_highlight=True)]
vista_hex = pdk.ViewState(**centro, zoom=11 if canton else 7.5)
if tocado_hex:
    elegido = tocado_hex[0]["hexagono"]
    dentro_hex = con_hex[con_hex["hexagono"] == elegido]       # los incidentes de ese hexágono
    capas_hex += [pdk.Layer("PolygonLayer", id="borde_hex", data=[{"poligono": esquinas(elegido, lado)}],   # el borde negro
                            get_polygon="poligono", filled=False, get_line_color=[0, 0, 0], line_width_min_pixels=3),
                  pdk.Layer("ScatterplotLayer", id="prendidos", data=dentro_hex, get_position=["lon", "lat"],   # sus incidentes, en rojo
                            get_fill_color=[230, 57, 70], get_radius=15, radius_min_pixels=2.5)]
    # Los lugares y las personas de ese hexágono: la misma fórmula, sin unir capas
    lugares_zona = lugares[lugares["codigo_provincia"] == codigo_provincia]
    lugares_hex = lugares_zona[hexagono_de(lugares_zona["lon"], lugares_zona["lat"], lado) == elegido]
    personas_hex = int(poblacion.loc[hexagono_de(poblacion["lon"], poblacion["lat"], lado) == elegido, "poblacion"].sum())
    lon_h, lat_h = pd.DataFrame(esquinas(elegido, lado)).mean()   # el centro del hexágono
    vista_hex = pdk.ViewState(longitude=lon_h, latitude=lat_h, zoom=max(8, 15 - math.log2(lado / 250)))

# ── 6.4 · El mapa a la izquierda y el panel a la derecha ──────────────────────────────────────
izquierda, derecha = st.columns([3, 2])
with izquierda:
    st.pydeck_chart(pdk.Deck(layers=capas_hex, initial_view_state=vista_hex, map_style="light",
                             tooltip={"text": "{texto}"}),
                    on_select="rerun", selection_mode="single-object", key=clave_hex, height=560)
with derecha:
    if tocado_hex:
        panel_de(dentro_hex, lugares_hex, personas_hex, f"El hexágono de {lado} m de lado", len(seleccion))
    else:
        st.info("Toque un hexágono del mapa. Aquí aparecerá lo que pasa dentro de él.")
