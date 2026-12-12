"""Paso 6 · El tablero que construyó la IA: «Colegios seguros · Quito urbano».

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_6_tablero_ia.py

Qué es: lo que entregó Claude Code a partir del prompt de `prompt_paso_6.md`. En clase solo se
MUESTRA: es el ejemplo de una personalización que a mano tomaría semanas. Usa todo lo de los pasos
1 a 5 (filtros, tablas que filtran, mapas que se tocan, traje propio, IA con streaming y base de
datos) para contar UNA historia en siete capítulos:

    1 · La ciudad         dónde se concentran los incidentes y dónde están colegios y UPC
    2 · A la puerta       qué delitos y a qué horas ocurren cerca de los colegios, frente al resto
    3 · La UPC            qué tan lejos queda la UPC más cercana de cada colegio
    4 · Los imanes        supermercados, mercados y centros comerciales: ¿atraen incidentes?
    5 · Un colegio        la ficha de un colegio, elegido en la lista o tocado en el mapa
    6 · La prioridad      la lista para decidir: muchos incidentes y la UPC lejos
    7 · La IA lo cuenta   el informe que se escribe solo y el chat, con todo guardado

Las distancias las calcula geoia en metros (go.mas_cercano y go.zona_de_influencia). Cada incidente
cuenta para su colegio MÁS CERCANO, así ninguno se cuenta dos veces.

Datos: incidentes SIMULADOS de 2014 (módulo 02); colegios, UPC y comercios de OpenStreetMap (puede
faltar alguno: OSM lo mantienen voluntarios).
"""

import json                                                    # la ficha para Claude
import os                                                      # el modelo, desde el .env
import sqlite3                                                 # la bitácora
import time                                                    # el texto simulado
import uuid                                                    # el código de la sesión
from datetime import datetime                                  # la hora de cada registro

import altair as alt                                           # gráficos
import pandas as pd                                            # tablas
import pydeck as pdk                                           # mapas
import shapely                                                 # el círculo alrededor del colegio
import streamlit as st                                         # el tablero
from dotenv import load_dotenv                                 # el .env
from shapely.geometry import Point                             # un punto

import geoia                                                   # rutas del curso
from geoia import introduccion as gi                           # leer una capa guardada
from geoia import operaciones as go                            # incidentes, OSM, más cercano, zona de influencia
from geoia import tratamiento as gt                            # ¿hay clave de Claude?

st.set_page_config(page_title="Colegios seguros · Quito", page_icon="🎒", layout="wide",
                   initial_sidebar_state="collapsed")
load_dotenv(geoia.RAIZ / ".env")

QUITO_URBANO = "170150"                                        # la parroquia urbana de Quito (INEC)
RUTA_COMERCIOS = geoia.DATOS_PUBLICOS / "OSM" / "comercios.gpkg"
BASE = geoia.DATOS_GENERADOS / "tablero_04.sqlite"
C = {"fondo": "#0a0f1e", "panel": "#121a30", "texto": "#e9edf7", "suave": "#8b95b3", "linea": "#25304f",
     "incidente": "#ff5a5f", "colegio": "#ffd166", "upc": "#4cc9f0", "comercio": "#b388ff", "bien": "#06d6a0"}
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


def miles(numero):
    return f"{numero:,.0f}".replace(",", " ")


def rgb(hexa, alfa=255):
    return [int(hexa[i:i + 2], 16) for i in (1, 3, 5)] + [alfa]


# ── Los datos: todo lo pesado, una sola vez ───────────────────────────────────────────────────

@st.cache_data(show_spinner="Preparando la historia: incidentes, colegios, UPC y comercios…")
def preparar():
    """Incidentes de Quito urbano con su colegio más cercano; colegios con su UPC y su comercio más cercanos."""
    incidentes = go.cargar_incidentes()
    incidentes = incidentes[(incidentes["codigo_parroquia"] == QUITO_URBANO) & incidentes.geometry.notna()
                            & ~incidentes.geometry.is_empty]
    colegios = go.cargar_osm("colegios")
    upc = go.cargar_osm("upc")
    cerca = go.mas_cercano(incidentes, colegios, columna_nombre="osm_id")   # cada incidente → su colegio más cercano
    tabla = pd.DataFrame({
        "lon": cerca.geometry.x, "lat": cerca.geometry.y,
        "hora": pd.to_numeric(cerca["hora"].str[:2], errors="coerce").astype("Int64"),
        "dia": cerca["fecha"].dt.dayofweek, "mes": cerca["fecha"].dt.month,
        "delito": cerca["delito"].str.capitalize(),
        "colegio": cerca["lugar_mas_cercano"], "metros_colegio": cerca["distancia_m"]})
    a_upc = go.mas_cercano(colegios, upc, columna_nombre="nombre")   # cada colegio → su UPC más cercana
    escuelas = pd.DataFrame({
        "osm_id": a_upc["osm_id"], "nombre": a_upc["nombre"], "lon": a_upc.geometry.x, "lat": a_upc.geometry.y,
        "upc": a_upc["lugar_mas_cercano"], "metros_upc": a_upc["distancia_m"]})
    comercios = pd.DataFrame(columns=["tipo", "nombre", "lon", "lat"])
    if RUTA_COMERCIOS.exists():                                # la capa de comercios es opcional
        capa = gi.leer_capa(RUTA_COMERCIOS)
        comercios = pd.DataFrame({"tipo": capa["tipo"], "nombre": capa["nombre"], "lon": capa.geometry.x, "lat": capa.geometry.y})
        a_comercio = go.mas_cercano(colegios, capa, columna_nombre="tipo")
        escuelas["comercio"] = a_comercio["lugar_mas_cercano"].to_numpy()
        escuelas["metros_comercio"] = a_comercio["distancia_m"].to_numpy()
        al_comercio = go.mas_cercano(incidentes, capa, columna_nombre="tipo")
        tabla["comercio"] = al_comercio["lugar_mas_cercano"].to_numpy()
        tabla["metros_comercio"] = al_comercio["distancia_m"].to_numpy()
    lugares_upc = pd.DataFrame({"nombre": upc["nombre"], "lon": upc.geometry.x, "lat": upc.geometry.y})
    return tabla, escuelas, lugares_upc, comercios


@st.cache_data
def circulo(lon, lat, metros):
    return go.zona_de_influencia(Point(lon, lat), metros).geometry.iloc[0]


incidentes, colegios, upcs, comercios = preparar()
hay_comercios = not comercios.empty


# ── El traje: noche, letra editorial, capítulos numerados ──────────────────────────────────────

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Inter:wght@400;500;700&display=swap');
#MainMenu, header[data-testid="stHeader"], footer, [data-testid="stToolbar"] {{ display: none !important; }}
.stApp {{ background: {C['fondo']}; color: {C['texto']}; }}
.stApp, .stApp p, .stApp li, .stApp label {{ font-family: 'Inter', sans-serif; }}
.block-container {{ max-width: 1300px; padding-top: 1rem; }}
h1, h2, h3, h4 {{ font-family: 'Fraunces', serif !important; color: {C['texto']} !important; }}
[data-testid="stWidgetLabel"] p {{ color: {C['suave']} !important; font-size: .75rem !important; letter-spacing: .12em; text-transform: uppercase; }}
[data-testid="stMetric"] {{ background: {C['panel']}; border: 1px solid {C['linea']}; border-radius: 14px; padding: 14px 16px; }}
[data-testid="stMetricValue"] {{ font-family: 'Fraunces', serif; color: {C['texto']}; }}
[data-testid="stMetricLabel"] p {{ color: {C['suave']} !important; }}
[data-testid="stMetricDelta"] {{ background: {C['linea']} !important; color: {C['texto']} !important; opacity: 1 !important; }}
[data-testid="stMetricDelta"] div {{ color: {C['texto']} !important; }}
[data-testid="stDownloadButton"] button, [data-testid="stExpander"] summary {{ background: {C['panel']} !important;
  color: {C['texto']} !important; border: 1px solid {C['linea']} !important; }}
[data-testid="stDownloadButton"] button p {{ color: {C['texto']} !important; }}
@keyframes subir {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
.portada {{ animation: subir .8s ease both; padding: 44px 46px 34px; border-radius: 22px; margin-bottom: 18px;
  background: radial-gradient(circle at 85% 15%, {C['incidente']}33, transparent 45%),
              radial-gradient(circle at 10% 100%, {C['upc']}26, transparent 50%), {C['panel']};
  border: 1px solid {C['linea']}; }}
.antetitulo {{ color: {C['colegio']}; letter-spacing: .3em; text-transform: uppercase; font-size: .78rem; font-weight: 700; }}
.titular {{ font-family: 'Fraunces', serif; font-size: 3.1rem; font-weight: 800; line-height: 1.05; margin: 12px 0 10px; }}
.titular em {{ color: {C['incidente']}; font-style: normal; }}
.bajada {{ color: {C['suave']}; font-size: 1.1rem; max-width: 820px; }}
.cifras {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 26px; }}
.cifra {{ border-left: 3px solid var(--c); padding: 4px 14px; }}
.cifra b {{ font-family: 'Fraunces', serif; font-size: 2.2rem; display: block; color: {C['texto']}; }}
.cifra span {{ color: {C['suave']}; font-size: .88rem; }}
.capitulo {{ display: flex; gap: 18px; align-items: baseline; margin: 38px 0 6px; border-top: 1px solid {C['linea']}; padding-top: 22px; }}
.capitulo .n {{ font-family: 'Fraunces', serif; font-size: 3.4rem; color: {C['colegio']}; line-height: 1; }}
.capitulo .t {{ font-family: 'Fraunces', serif; font-size: 1.9rem; font-weight: 800; }}
.capitulo .s {{ color: {C['suave']}; font-size: 1rem; }}
.hallazgo {{ background: {C['panel']}; border: 1px solid {C['linea']}; border-left: 4px solid {C['colegio']};
  border-radius: 12px; padding: 14px 18px; margin: 8px 0; font-size: 1.02rem; }}
.hallazgo b {{ color: {C['colegio']}; }}
.leyenda span {{ display: inline-flex; align-items: center; gap: 6px; margin-right: 16px; color: {C['suave']}; font-size: .85rem; }}
.leyenda i {{ width: 11px; height: 11px; border-radius: 50%; display: inline-block; }}
</style>
""", unsafe_allow_html=True)


def capitulo(numero, titulo, subtitulo):
    st.html(f'<div class="capitulo"><div class="n">{numero:02d}</div><div><div class="t">{titulo}</div>'
            f'<div class="s">{subtitulo}</div></div></div>')


def hallazgo(texto):
    st.html(f'<div class="hallazgo">💡 {texto}</div>')


def traje(grafico, alto):
    """El traje de los gráficos de altair: fondo del panel, letra Inter, ejes suaves."""
    return (grafico.properties(height=alto, background=C["panel"])
            .configure(font="Inter").configure_view(stroke=None)
            .configure_axis(labelColor=C["suave"], titleColor=C["suave"], gridColor=C["linea"], domain=False,
                            tickColor="transparent", labelFontSize=12, titleFontWeight="normal")
            .configure_legend(labelColor=C["suave"], titleColor=C["suave"], orient="top")
            .configure_title(color=C["texto"], font="Fraunces", fontSize=17, anchor="start"))


# ── Los controles: arriba, discretos ───────────────────────────────────────────────────────────

frecuencia = incidentes["delito"].value_counts()               # los delitos, por frecuencia
f1, f2, f3 = st.columns([2, 3, 3])
metros = f1.select_slider("Radio alrededor del colegio", [100, 150, 200, 300, 400, 500], value=300,
                          format_func=lambda m: f"{m} m")
delitos = f2.multiselect("Delitos (vacío = todos)", frecuencia.index.tolist(), placeholder="Todos los delitos")
horario = f3.segmented_control("Horario", ["Todo el día", "Horario escolar", "Fuera de clases"], default="Todo el día") or "Todo el día"

datos = incidentes[incidentes["delito"].isin(delitos)] if delitos else incidentes
if horario == "Horario escolar":                               # 6 a 18 h, lunes a viernes
    datos = datos[datos["hora"].between(6, 17) & (datos["dia"] < 5)]
elif horario == "Fuera de clases":
    datos = datos[~(datos["hora"].between(6, 17) & (datos["dia"] < 5))]
datos = datos.assign(cerca=datos["metros_colegio"] <= metros)
por_colegio = datos[datos["cerca"]].groupby("colegio").size()
colegios = colegios.assign(incidentes=colegios["osm_id"].map(por_colegio).fillna(0).astype(int))
limite_incidentes = colegios["incidentes"].quantile(0.75)
limite_upc = colegios["metros_upc"].median()
colegios["prioridad"] = (colegios["incidentes"] >= max(limite_incidentes, 1)) & (colegios["metros_upc"] >= limite_upc)
colegios["puntaje"] = (colegios["incidentes"].rank(pct=True) * 0.6 + colegios["metros_upc"].rank(pct=True) * 0.4).round(2)
parte_cerca = datos["cerca"].mean() * 100


# ── Portada ────────────────────────────────────────────────────────────────────────────────────

st.html(f"""
<div class="portada">
  <div class="antetitulo">Colegios seguros · Quito urbano · 2014</div>
  <div class="titular"><em>{parte_cerca:.0f} de cada 100</em> incidentes ocurren<br>a menos de {metros} m de un colegio</div>
  <div class="bajada">¿Qué pasa a la puerta de los {len(colegios)} colegios de la ciudad, a qué hora, qué tan lejos
    queda la policía y qué lugares atraen el delito? Una historia en siete capítulos.</div>
  <div class="cifras">
    <div class="cifra" style="--c:{C['incidente']}"><b>{miles(datos['cerca'].sum())}</b><span>incidentes a menos de {metros} m</span></div>
    <div class="cifra" style="--c:{C['colegio']}"><b>{(colegios['incidentes'] > 0).mean() * 100:.0f} %</b><span>de colegios con algún incidente cerca</span></div>
    <div class="cifra" style="--c:{C['upc']}"><b>{miles(limite_upc)} m</b><span>mediana a la UPC más cercana</span></div>
    <div class="cifra" style="--c:{C['bien']}"><b>{int(colegios['prioridad'].sum())}</b><span>colegios prioritarios</span></div>
  </div>
</div>""")


# ── 1 · La ciudad ──────────────────────────────────────────────────────────────────────────────

capitulo(1, "La ciudad", "Las columnas son incidentes; los puntos amarillos, colegios; los celestes, UPC. Toque un colegio.")
mapa, texto = st.columns([7, 3])
capas = [
    pdk.Layer("HexagonLayer", data=datos, get_position=["lon", "lat"], radius=180, elevation_scale=4, extruded=True,
              coverage=0.88, color_range=[rgb("#3a0ca3"), rgb("#7209b7"), rgb("#b5179e"), rgb("#f72585"), rgb("#ff5a5f"), rgb("#ffd6a5")]),
    pdk.Layer("ScatterplotLayer", id="colegios", data=colegios.assign(texto="🎒 " + colegios["nombre"]),
              get_position=["lon", "lat"], get_fill_color=rgb(C["colegio"], 230), get_radius=40, radius_min_pixels=3,
              pickable=True, auto_highlight=True),
    pdk.Layer("ScatterplotLayer", data=upcs.assign(texto="🚓 " + upcs["nombre"]), get_position=["lon", "lat"],
              get_fill_color=rgb(C["upc"]), get_line_color=[255, 255, 255], stroked=True, line_width_min_pixels=1,
              get_radius=60, radius_min_pixels=4, pickable=True),
]
if hay_comercios:
    capas.append(pdk.Layer("ScatterplotLayer", data=comercios.assign(texto="🛒 " + comercios["tipo"] + " · " + comercios["nombre"]),
                           get_position=["lon", "lat"], get_fill_color=rgb(C["comercio"], 200), get_radius=50,
                           radius_min_pixels=3, pickable=True))
with mapa:
    evento = st.pydeck_chart(pdk.Deck(layers=capas, map_style="dark", tooltip={"text": "{texto}"},
                                      initial_view_state=pdk.ViewState(longitude=-78.50, latitude=-0.20, zoom=11.3,
                                                                       pitch=50, bearing=-18)),
                             on_select="rerun", selection_mode="single-object", key="mapa_ciudad", height=560)
    st.html(f'<div class="leyenda"><span><i style="background:{C["colegio"]}"></i>Colegio</span>'
            f'<span><i style="background:{C["upc"]}"></i>UPC</span>'
            + (f'<span><i style="background:{C["comercio"]}"></i>Comercio</span>' if hay_comercios else "")
            + '<span>▮ Altura = incidentes</span></div>')
with texto:
    top_cerca = datos[datos["cerca"]]["delito"].value_counts()
    st.metric("Incidentes en la ciudad", miles(len(datos)))
    st.metric(f"A menos de {metros} m de un colegio", miles(datos["cerca"].sum()), f"{parte_cerca:.0f} % del total", delta_color="off")
    st.metric("Delito más común a la puerta", top_cerca.index[0] if len(top_cerca) else "—",
              f"{top_cerca.iloc[0] / max(top_cerca.sum(), 1) * 100:.0f} % de los de cerca" if len(top_cerca) else None, delta_color="off")
    hallazgo(f"Los <b>{len(colegios)}</b> colegios cubren buena parte de la ciudad: con {metros} m de radio, "
             f"<b>{parte_cerca:.0f} %</b> de los incidentes cae cerca de alguno.")


# ── 2 · A la puerta ────────────────────────────────────────────────────────────────────────────

capitulo(2, "A la puerta del colegio", f"Qué delitos y a qué horas, a menos de {metros} m frente al resto de la ciudad.")
mezcla = (datos.groupby(["cerca", "delito"]).size().rename("n").reset_index()
          .assign(porcentaje=lambda t: t["n"] / t.groupby("cerca")["n"].transform("sum") * 100))
mezcla["donde"] = mezcla["cerca"].map({True: "Cerca de colegios", False: "Resto de la ciudad"})
orden = top_cerca.head(8).index.tolist() if len(top_cerca) else frecuencia.head(8).index.tolist()
g1, g2 = st.columns(2)
g1.altair_chart(traje(alt.Chart(mezcla[mezcla["delito"].isin(orden)]).mark_bar(cornerRadiusEnd=3, height=11).encode(
    y=alt.Y("delito", sort=orden, title=None, axis=alt.Axis(labelLimit=230)),
    x=alt.X("porcentaje", title="% de los incidentes de cada zona"),
    yOffset="donde", color=alt.Color("donde", title=None, scale=alt.Scale(range=[C["colegio"], C["suave"]])),
    tooltip=["donde", "delito", alt.Tooltip("porcentaje", format=".1f")]).properties(title="La mezcla de delitos"), 380),
    width="stretch", theme=None)
horas = (datos.groupby(["cerca", "hora"]).size().rename("n").reset_index()
         .assign(porcentaje=lambda t: t["n"] / t.groupby("cerca")["n"].transform("sum") * 100))
horas["donde"] = horas["cerca"].map({True: "Cerca de colegios", False: "Resto de la ciudad"})
banda = alt.Chart(pd.DataFrame({"desde": [6], "hasta": [18]})).mark_rect(color=C["colegio"], opacity=0.08).encode(x="desde", x2="hasta")
etiqueta = alt.Chart(pd.DataFrame({"x": [12], "texto": ["horario escolar"]})).mark_text(color=C["colegio"], dy=-150, fontSize=12).encode(x="x", text="texto")
lineas = alt.Chart(horas).mark_line(strokeWidth=3, interpolate="monotone").encode(
    x=alt.X("hora", title="Hora del día", scale=alt.Scale(domain=[0, 23])), y=alt.Y("porcentaje", title="% del día"),
    color=alt.Color("donde", title=None, scale=alt.Scale(range=[C["colegio"], C["suave"]])),
    tooltip=["donde", "hora", alt.Tooltip("porcentaje", format=".1f")])
g2.altair_chart(traje((banda + etiqueta + lineas).properties(title="El reloj, cerca y lejos"), 380), width="stretch", theme=None)
cerca_t = horas[horas["cerca"]].set_index("hora")["porcentaje"]
lejos_t = horas[~horas["cerca"]].set_index("hora")["porcentaje"]
escolar_cerca, escolar_lejos = cerca_t.reindex(range(6, 18)).sum(), lejos_t.reindex(range(6, 18)).sum()
mezcla_tabla = mezcla.pivot_table(index="delito", columns="cerca", values="porcentaje").fillna(0)
mas_cerca = (mezcla_tabla.get(True, 0) - mezcla_tabla.get(False, 0)).sort_values(ascending=False)
hallazgo(f"Entre las 6 y las 18 h ocurre el <b>{escolar_cerca:.0f} %</b> de los incidentes cercanos a colegios, frente al "
         f"<b>{escolar_lejos:.0f} %</b> en el resto de la ciudad. El delito que más gana peso a la puerta es "
         f"<b>{mas_cerca.index[0].lower()}</b> (+{mas_cerca.iloc[0]:.1f} puntos).")


# ── 3 · La UPC ─────────────────────────────────────────────────────────────────────────────────

capitulo(3, "¿Qué tan lejos está la UPC?", "Cada punto es un colegio: a la derecha, la UPC más lejos; arriba, más incidentes.")
d1, d2 = st.columns([3, 2])
cuadrantes = alt.Chart(colegios).mark_circle(opacity=0.85, stroke=C["fondo"], strokeWidth=0.5).encode(
    x=alt.X("metros_upc", title="Metros a la UPC más cercana", scale=alt.Scale(type="sqrt")),
    y=alt.Y("incidentes", title=f"Incidentes a menos de {metros} m", scale=alt.Scale(type="sqrt")),
    size=alt.Size("incidentes", legend=None, scale=alt.Scale(range=[15, 260])),
    color=alt.condition(alt.datum.prioridad, alt.value(C["incidente"]), alt.value(C["suave"])),
    tooltip=["nombre", "incidentes", alt.Tooltip("metros_upc", format=",.0f", title="metros a la UPC"), "upc"])
reglas = (alt.Chart(pd.DataFrame({"x": [limite_upc]})).mark_rule(color=C["upc"], strokeDash=[5, 4]).encode(x="x")
          + alt.Chart(pd.DataFrame({"y": [limite_incidentes]})).mark_rule(color=C["upc"], strokeDash=[5, 4]).encode(y="y"))
nota = alt.Chart(pd.DataFrame({"x": [colegios["metros_upc"].max()], "y": [colegios["incidentes"].max()], "t": ["PRIORIDAD ▸"]})).mark_text(
    align="right", color=C["incidente"], fontWeight="bold", fontSize=13).encode(x="x", y="y", text="t")
d1.altair_chart(traje((cuadrantes + reglas + nota).properties(title="Incidentes cerca vs. distancia a la UPC"), 400), width="stretch", theme=None)
tramos = pd.cut(colegios["metros_upc"], [0, 500, 1000, 1500, 2000, 3000, 1e9],
                labels=["< 500 m", "500 m–1 km", "1–1,5 km", "1,5–2 km", "2–3 km", "> 3 km"]).value_counts(sort=False)
tramos = tramos.rename_axis("tramo").reset_index(name="colegios")
d2.altair_chart(traje(alt.Chart(tramos).mark_bar(color=C["upc"], cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
    x=alt.X("tramo", sort=None, title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y("colegios", title=None),
    tooltip=["tramo", "colegios"]).properties(title="Colegios por distancia a la UPC"), 400), width="stretch", theme=None)
lejos = colegios[colegios["metros_upc"] > 1500]
hallazgo(f"La mitad de los colegios tiene una UPC a menos de <b>{miles(limite_upc)} m</b>. <b>{len(lejos)}</b> colegios la tienen "
         f"a más de 1,5 km y, entre ellos, <b>{int(lejos['prioridad'].sum())}</b> también tienen muchos incidentes cerca.")


# ── 4 · Los imanes ─────────────────────────────────────────────────────────────────────────────

capitulo(4, "Los imanes", "Supermercados, mercados y centros comerciales: donde hay gente, hay oportunidad.")
if not hay_comercios:
    st.info("La capa de comercios de OpenStreetMap todavía no está en `datos/publicos/OSM/comercios.gpkg` "
            "(se descarga con `python scripts/descargar_comercios.py`). El resto de la historia no la necesita.")
else:
    datos_c = datos.assign(cerca_comercio=datos["metros_comercio"] <= metros)
    colegios["con_comercio"] = colegios["metros_comercio"] <= metros
    m1, m2, m3 = st.columns(3)
    m1.metric("Comercios en Quito urbano", miles(len(comercios)),
              " · ".join(f"{n} {t.lower()}" for t, n in comercios["tipo"].value_counts().items()), delta_color="off")
    m2.metric(f"Incidentes a menos de {metros} m de un comercio", f"{datos_c['cerca_comercio'].mean() * 100:.0f} %",
              delta_color="off")
    con = colegios.loc[colegios["con_comercio"], "incidentes"].mean()
    sin = colegios.loc[~colegios["con_comercio"], "incidentes"].mean()
    m3.metric("Colegios con un comercio cerca", f"{colegios['con_comercio'].mean() * 100:.0f} %",
              f"{con / max(sin, 0.1):.1f} veces más incidentes que los demás", delta_color="inverse")
    comparacion = pd.DataFrame({"grupo": [f"Con comercio a < {metros} m", "Sin comercio cerca"], "promedio": [con, sin]})
    i1, i2 = st.columns(2)
    i1.altair_chart(traje(alt.Chart(comparacion).mark_bar(cornerRadiusEnd=4, height=34).encode(
        y=alt.Y("grupo", title=None), x=alt.X("promedio", title="Incidentes promedio por colegio"),
        color=alt.Color("grupo", legend=None, scale=alt.Scale(range=[C["comercio"], C["suave"]]))).properties(
        title="Un comercio al lado cambia el colegio"), 220), width="stretch", theme=None)
    por_tipo = datos_c[datos_c["cerca_comercio"]].groupby("comercio").size().rename("incidentes").reset_index()
    por_tipo = por_tipo.merge(comercios["tipo"].value_counts().rename("lugares"), left_on="comercio", right_index=True)
    por_tipo["por_lugar"] = por_tipo["incidentes"] / por_tipo["lugares"]
    i2.altair_chart(traje(alt.Chart(por_tipo).mark_bar(color=C["comercio"], cornerRadiusEnd=4, height=34).encode(
        y=alt.Y("comercio", sort="-x", title=None), x=alt.X("por_lugar", title=f"Incidentes por lugar (< {metros} m)"),
        tooltip=["comercio", "lugares", "incidentes", alt.Tooltip("por_lugar", format=".1f")]).properties(
        title="¿Qué comercio atrae más?"), 220), width="stretch", theme=None)
    hallazgo(f"Los colegios con un supermercado, mercado o centro comercial a menos de {metros} m tienen en promedio "
             f"<b>{con:.1f}</b> incidentes cerca, frente a <b>{sin:.1f}</b> de los demás.")


# ── 5 · Un colegio ─────────────────────────────────────────────────────────────────────────────

capitulo(5, "Un colegio", "Elíjalo en la lista (alfabética) o tóquelo en el mapa del capítulo 1.")
con_nombre = colegios[colegios["nombre"] != "sin nombre"].sort_values("nombre", key=lambda s: s.str.lower())
tocado = evento.selection.get("objects", {}).get("colegios", [])
inicial = tocado[0]["osm_id"] if tocado else colegios.sort_values("puntaje", ascending=False).iloc[0]["osm_id"]
opciones = con_nombre["osm_id"].tolist()
if inicial not in opciones:
    opciones = [inicial] + opciones
nombres = colegios.set_index("osm_id")["nombre"]
elegido = st.selectbox("Colegio", opciones, index=opciones.index(inicial), format_func=lambda i: nombres[i])
fila = colegios.set_index("osm_id").loc[elegido]
alrededor = datos[(datos["colegio"] == elegido) & datos["cerca"]]
e1, e2, e3 = st.columns([2, 2, 3])
with e1:
    st.markdown(f"#### 🎒 {fila['nombre']}")
    st.metric(f"Incidentes a menos de {metros} m", miles(len(alrededor)),
              f"puesto {int((colegios['incidentes'] > fila['incidentes']).sum()) + 1} de {len(colegios)}", delta_color="off")
    st.metric("UPC más cercana", f"{miles(fila['metros_upc'])} m", fila["upc"], delta_color="off")
    if hay_comercios:
        st.metric("Comercio más cercano", f"{miles(fila['metros_comercio'])} m", fila["comercio"], delta_color="off")
    if fila["prioridad"]:
        st.badge("Colegio prioritario", icon="🚨", color="red")
with e2:
    if len(alrededor):
        st.altair_chart(traje(alt.Chart(alrededor["delito"].value_counts().head(5).rename_axis("delito").reset_index(name="n"))
                              .mark_bar(color=C["incidente"], cornerRadiusEnd=3).encode(
                                  y=alt.Y("delito", sort="-x", title=None, axis=alt.Axis(labelLimit=170)), x=alt.X("n", title=None))
                              .properties(title="Qué pasa aquí"), 180), width="stretch", theme=None)
        st.altair_chart(traje(alt.Chart(alrededor.groupby("hora").size().reindex(range(24), fill_value=0).rename_axis("hora").reset_index(name="n"))
                              .mark_bar(color=C["colegio"]).encode(x=alt.X("hora:O", title=None), y=alt.Y("n", title=None))
                              .properties(title="A qué hora"), 150), width="stretch", theme=None)
    else:
        st.info("Sin incidentes en ese radio con estos filtros.")
with e3:
    forma = circulo(float(fila["lon"]), float(fila["lat"]), metros)
    st.pydeck_chart(pdk.Deck(map_style="dark", tooltip={"text": "{texto}"},
                             initial_view_state=pdk.ViewState(longitude=float(fila["lon"]), latitude=float(fila["lat"]), zoom=15.2, pitch=35),
                             layers=[pdk.Layer("GeoJsonLayer", data=json.loads(shapely.to_geojson(forma)), get_fill_color=rgb(C["colegio"], 30),
                                               get_line_color=rgb(C["colegio"]), line_width_min_pixels=2),
                                     pdk.Layer("ScatterplotLayer", data=alrededor.assign(texto=alrededor["delito"]), get_position=["lon", "lat"],
                                               get_fill_color=rgb(C["incidente"], 200), get_radius=12, radius_min_pixels=3, pickable=True),
                                     pdk.Layer("ScatterplotLayer", data=upcs.assign(texto="🚓 " + upcs["nombre"]), get_position=["lon", "lat"],
                                               get_fill_color=rgb(C["upc"]), get_radius=40, radius_min_pixels=6, pickable=True),
                                     pdk.Layer("ScatterplotLayer", data=pd.DataFrame([{"lon": fila["lon"], "lat": fila["lat"], "texto": "🎒 " + fila["nombre"]}]),
                                               get_position=["lon", "lat"], get_fill_color=rgb(C["colegio"]), get_radius=30, radius_min_pixels=8, pickable=True)]),
                    height=400)


# ── 6 · La prioridad ───────────────────────────────────────────────────────────────────────────

capitulo(6, "La lista de prioridad", "Muchos incidentes cerca y la UPC lejos. Puntaje: 60 % incidentes, 40 % distancia a la UPC.")
lista = colegios.sort_values("puntaje", ascending=False).head(25)
columnas = ["nombre", "incidentes", "metros_upc", "upc", "puntaje"] + (["comercio", "metros_comercio"] if hay_comercios else [])
st.dataframe(lista[columnas], hide_index=True, width="stretch", height=420, column_config={
    "nombre": "Colegio",
    "incidentes": st.column_config.ProgressColumn(f"Incidentes < {metros} m", format="%d", min_value=0, max_value=int(colegios["incidentes"].max())),
    "metros_upc": st.column_config.ProgressColumn("Metros a la UPC", format="%.0f", min_value=0, max_value=float(colegios["metros_upc"].max())),
    "upc": "UPC más cercana", "puntaje": st.column_config.NumberColumn("Puntaje", format="%.2f"),
    "comercio": "Comercio más cercano", "metros_comercio": st.column_config.NumberColumn("Metros al comercio", format="%.0f")})
st.download_button("⬇️ Bajar la lista completa (CSV)", colegios.sort_values("puntaje", ascending=False).to_csv(index=False).encode("utf-8"),
                   file_name=f"colegios_prioridad_{metros}m.csv", mime="text/csv", on_click="ignore")


# ── 7 · La IA lo cuenta ────────────────────────────────────────────────────────────────────────

capitulo(7, "La IA lo cuenta", "Claude recibe solo las cifras de arriba y escribe; todo queda en la bitácora.")
ficha = {
    "tema": "incidentes alrededor de colegios, Quito urbano, 2014 (simulados)", "radio_metros": metros, "horario": horario,
    "delitos": delitos or "todos", "incidentes_en_la_ciudad": int(len(datos)),
    "porcentaje_a_menos_del_radio_de_un_colegio": round(parte_cerca, 1),
    "delitos_mas_frecuentes_cerca_de_colegios": {k: int(v) for k, v in top_cerca.head(5).items()},
    "porcentaje_entre_6_y_18_h_cerca": round(float(escolar_cerca), 1), "porcentaje_entre_6_y_18_h_lejos": round(float(escolar_lejos), 1),
    "mediana_metros_a_la_upc": round(float(limite_upc)), "colegios": len(colegios), "colegios_prioritarios": int(colegios["prioridad"].sum()),
    "cinco_colegios_con_mas_prioridad": lista.head(5)[["nombre", "incidentes", "metros_upc"]].to_dict("records"),
}
if hay_comercios:
    ficha["incidentes_promedio_colegio_con_comercio_cerca"] = round(float(con), 1)
    ficha["incidentes_promedio_colegio_sin_comercio_cerca"] = round(float(sin), 1)
instruccion = ("Eres analista de seguridad escolar en Quito. Escribes para la Secretaría de Seguridad, en español claro. "
               "Usa SOLO las cifras de la ficha; si algo no está, di 'Eso no está en los datos del tablero'. "
               "Recuerda que los incidentes son simulados.")
con_clave = gt.hay_clave_ia()
st.session_state.setdefault("sesion", uuid.uuid4().hex[:8])


def anotar(tipo, pregunta, respuesta, uso):
    with sqlite3.connect(BASE) as conexion:
        conexion.execute("""CREATE TABLE IF NOT EXISTS ia (momento TEXT, sesion TEXT, tipo TEXT, zona TEXT, pregunta TEXT,
                            respuesta TEXT, tokens_entrada INTEGER, tokens_salida INTEGER, simulado INTEGER)""")
        conexion.execute("INSERT INTO ia VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (
            datetime.now().isoformat(timespec="seconds"), st.session_state["sesion"], tipo, "Colegios · Quito urbano",
            pregunta, respuesta, uso.get("entrada", 0), uso.get("salida", 0), int(not con_clave)))


def escribir(sistema, mensajes, uso):
    """El texto de Claude a pedacitos (streaming), o uno simulado si no hay clave."""
    if not con_clave:
        texto = (f"**(Simulado, sin clave)** El {parte_cerca:.0f} % de los incidentes de Quito urbano ocurrió a menos de "
                 f"{metros} m de un colegio. Hay {int(colegios['prioridad'].sum())} colegios prioritarios: muchos incidentes "
                 f"cerca y la UPC a más de {miles(limite_upc)} m. Con clave, aquí escribiría Claude.")
        for palabra in texto.split(" "):
            time.sleep(0.025)
            yield palabra + " "
        return
    import anthropic
    with anthropic.Anthropic().messages.stream(model=os.environ["MODELO_ESPECIALISTA"], max_tokens=4000,
                                               output_config={"effort": "low"}, system=sistema, messages=mensajes) as flujo:
        yield from flujo.text_stream
        final = flujo.get_final_message()
    uso.update(entrada=final.usage.input_tokens, salida=final.usage.output_tokens)


ia1, ia2 = st.columns(2)
with ia1, st.container(border=True):
    st.markdown("**📝 Nota para la Secretaría de Seguridad**")
    if st.button("✍️ Escribir la nota", type="primary"):
        uso = {}
        pedido = f"Ficha:\n{json.dumps(ficha, ensure_ascii=False)}\n\nEscribe una nota de 5 viñetas y una recomendación final."
        nota = st.write_stream(escribir(instruccion, [{"role": "user", "content": pedido}], uso))
        anotar("informe", "Nota para la Secretaría", nota, uso)
        st.session_state["nota_colegios"] = nota
    elif "nota_colegios" in st.session_state:
        st.markdown(st.session_state["nota_colegios"])
    with st.expander("🧾 La ficha que recibe Claude"):
        st.json(ficha)
with ia2, st.container(border=True):
    st.markdown("**💬 Pregúntele a la historia**")
    st.session_state.setdefault("chat_colegios", [])
    caja = st.container(height=300)
    for mensaje in st.session_state["chat_colegios"]:
        caja.chat_message(mensaje["role"]).markdown(mensaje["content"])
    if pregunta := st.chat_input("¿Qué colegio atendería primero y por qué?"):
        caja.chat_message("user").markdown(pregunta)
        st.session_state["chat_colegios"].append({"role": "user", "content": pregunta})
        uso = {}
        with caja.chat_message("assistant"):
            respuesta = st.write_stream(escribir(instruccion + " Responde en 3 frases como máximo.\n\nFicha:\n"
                                                 + json.dumps(ficha, ensure_ascii=False), st.session_state["chat_colegios"], uso))
        st.session_state["chat_colegios"].append({"role": "assistant", "content": respuesta})
        anotar("chat", pregunta, respuesta, uso)

st.html(f'<div style="margin-top:36px; padding-top:14px; border-top:1px solid {C["linea"]}; color:{C["suave"]}; font-size:.8rem">'
        'Incidentes simulados con fines de enseñanza (módulo 02) · Colegios, UPC y comercios: © colaboradores de OpenStreetMap (ODbL) · '
        'Distancias calculadas por geoia en metros · Mapa © CARTO · Geoanalítica aumentada con IA · Paso 6, construido con Claude Code</div>')
