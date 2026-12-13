"""Paso 3 · El tablero que construyó la IA: «Colegios seguros · Quito urbano».

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_3_tablero_ia.py

Qué es: UN EJEMPLO de lo que entrega Claude Code con el prompt de `prompt_paso_3.md` (al final del
prompt están las respuestas que dieron este tablero). A mano tomaría semanas. Combina el paso
2 con las piezas de extras/ (hexágonos, círculos de N metros, traje propio, IA con streaming y
bitácora) para contar UNA historia en siete capítulos:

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

CÓMO LEER ESTE ARCHIVO
    Cada BLOQUE es una parte de la página; su encabezado dice qué es cada cosa (📖) y qué mirar (👀).
    Dentro, los sub-bloques (── 4.1 ──) dicen qué se arma en cada pedazo.
    🗂️ Cada tabla trae, encima, sus columnas y dos filas de ejemplo.
    🔧 Cada función va con UN parámetro por línea y, al lado, para qué sirve.
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LOS DATOS: incidentes, colegios, UPC y comercios, con sus distancias
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   go.mas_cercano     a cada elemento de una tabla le pone el más cercano de otra
#                      (lugar_mas_cercano) y a cuántos metros está (distancia_m)
#   preparar()         todo lo pesado, una sola vez (caché)
#   C                  los colores del traje, en un diccionario
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 0.1 · Las librerías ───────────────────────────────────────────────────────────────────────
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

# ── 0.2 · La página, las rutas y los colores ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Colegios seguros · Quito",                     # page_title: el texto de la pestaña
    page_icon="🎒",                                            # page_icon: el ícono de la pestaña
    layout="wide",                                             # layout: todo el ancho
    initial_sidebar_state="collapsed",                         # initial_sidebar_state: la barra lateral empieza cerrada
)
load_dotenv(geoia.RAIZ / ".env")                               # la clave va en el .env, nunca en el código

QUITO_URBANO = "170150"                                        # el código de la parroquia urbana de Quito (INEC)
RUTA_COMERCIOS = geoia.DATOS_PUBLICOS / "OSM" / "comercios.gpkg"
BASE = geoia.DATOS_GENERADOS / "tablero_04.sqlite"             # la bitácora de la IA
C = {                                                          # los colores del traje
    "fondo": "#0a0f1e", "panel": "#121a30", "texto": "#e9edf7", "suave": "#8b95b3", "linea": "#25304f",
    "incidente": "#ff5a5f", "colegio": "#ffd166", "upc": "#4cc9f0", "comercio": "#b388ff", "bien": "#06d6a0",
}


# ── 0.3 · Dos ayudas: miles y colores para pydeck ─────────────────────────────────────────────
def miles(numero):
    """12345 → "12 345"."""
    return f"{numero:,.0f}".replace(",", " ")


def rgb(hexa, alfa=255):
    """El color de texto a la lista que pide pydeck: "#ffd166" → [255, 209, 102, alfa].

    hexa: el color como "#rrggbb" · alfa: la transparencia, de 0 (invisible) a 255 (sólido).
    """
    rojo = int(hexa[1:3], 16)                                  # "ff" en base 16 → 255
    verde = int(hexa[3:5], 16)
    azul = int(hexa[5:7], 16)
    return [rojo, verde, azul, alfa]


# ── 0.4 · Preparar: cada incidente con su colegio; cada colegio con su UPC y su comercio ──────
@st.cache_data(
    show_spinner="Preparando la historia: incidentes, colegios, UPC y comercios…",   # show_spinner: el aviso mientras prepara
)
def preparar():
    """Las cuatro tablas de la historia, con sus distancias en metros."""
    # Los incidentes de Quito urbano, solo los que tienen un punto en el mapa
    incidentes = go.cargar_incidentes()
    en_quito = incidentes["codigo_parroquia"] == QUITO_URBANO  # True en las filas de Quito urbano
    con_punto = incidentes.geometry.notna() & ~incidentes.geometry.is_empty   # tiene punto y no está vacío
    incidentes = incidentes[en_quito & con_punto]              # 29 451 incidentes

    # 🗂️ COLEGIOS y UPC de OpenStreetMap (540 colegios, 195 UPC). Las dos tablas tienen las mismas columnas:
    #     osm_id      nombre                 tipo     origen          geometry
    #     472570739   sin nombre             school   OpenStreetMap   POINT (-78.497 -0.113)
    #     785161048   Marcelino Champagnat   school   OpenStreetMap   POINT (-78.527 -0.305)
    colegios = go.cargar_osm("colegios")
    upc = go.cargar_osm("upc")

    # Cada incidente → su colegio más cercano y a cuántos metros
    cerca = go.mas_cercano(
        incidentes,                                            # a cada incidente…
        colegios,                                              # …se le busca el más cercano de los colegios
        columna_nombre="osm_id",                               # columna_nombre: qué columna del colegio se copia
    )                                                          # agrega lugar_mas_cercano (el osm_id) y distancia_m

    # 🗂️ LA TABLA DE INCIDENTES de la historia: 29 451 filas, una por incidente
    #     lon        lat      hora  dia  mes  delito         colegio      metros_colegio  comercio      metros_comercio
    #     -78.5494   -0.3550  5     6    12   Robo a motos   5933685386   44.5            Supermercado  1631.3
    #     -78.5448   -0.2585  1     4    8    Robo a motos   5564832225   137.2           Supermercado  160.6
    #   · dia: 0 = lunes … 6 = domingo · colegio: el osm_id de su colegio más cercano
    #   · comercio y metros_comercio se agregan abajo, solo si existe la capa de comercios
    tabla = pd.DataFrame({
        "lon": cerca.geometry.x,                               # .x: la longitud del punto
        "lat": cerca.geometry.y,                               # .y: la latitud
        "hora": pd.to_numeric(cerca["hora"].str[:2], errors="coerce").astype("Int64"),   # "19:30" → 19 (número)
        "dia": cerca["fecha"].dt.day_of_week,                  # 0 = lunes … 6 = domingo
        "mes": cerca["fecha"].dt.month,                        # 1 = enero … 12 = diciembre
        "delito": cerca["delito"].str.capitalize(),            # ROBO A MOTOS → Robo a motos
        "colegio": cerca["lugar_mas_cercano"],                 # el osm_id del colegio más cercano
        "metros_colegio": cerca["distancia_m"],                # a cuántos metros está
    })

    # Cada colegio → su UPC más cercana
    a_upc = go.mas_cercano(
        colegios,                                              # a cada colegio…
        upc,                                                   # …su UPC más cercana
        columna_nombre="nombre",                               # columna_nombre: se copia el nombre de la UPC
    )

    # 🗂️ LA TABLA DE COLEGIOS de la historia: 540 filas
    #     osm_id      nombre                 lon        lat       upc                     metros_upc  comercio      metros_comercio
    #     472570739   sin nombre             -78.4971   -0.1132   Policia de Cotocollao   288.4       Mercado       129.5
    #     785161048   Marcelino Champagnat   -78.5274   -0.3052   UPC Pueblo Unido        812.9       Supermercado  176.8
    escuelas = pd.DataFrame({
        "osm_id": a_upc["osm_id"],
        "nombre": a_upc["nombre"],
        "lon": a_upc.geometry.x,
        "lat": a_upc.geometry.y,
        "upc": a_upc["lugar_mas_cercano"],                     # el nombre de su UPC más cercana
        "metros_upc": a_upc["distancia_m"],                    # a cuántos metros
    })

    # 🗂️ LA TABLA DE COMERCIOS: 408 filas (322 supermercados, 45 centros comerciales, 41 mercados)
    #     tipo               nombre          lon        lat
    #     Supermercado       Minimarket JB   -78.5082   -0.1934
    #     Centro comercial   El Bosque       -78.4983   -0.1621
    comercios = pd.DataFrame(columns=["tipo", "nombre", "lon", "lat"])   # vacía, por si no existe la capa
    if RUTA_COMERCIOS.exists():                                # la capa de comercios es opcional
        capa = gi.leer_capa(RUTA_COMERCIOS)
        comercios = pd.DataFrame({
            "tipo": capa["tipo"],
            "nombre": capa["nombre"],
            "lon": capa.geometry.x,
            "lat": capa.geometry.y,
        })
        # Cada colegio → su comercio más cercano
        a_comercio = go.mas_cercano(colegios, capa, columna_nombre="tipo")
        escuelas["comercio"] = a_comercio["lugar_mas_cercano"].to_numpy()   # .to_numpy(): pegar fila por fila, en orden
        escuelas["metros_comercio"] = a_comercio["distancia_m"].to_numpy()
        # Cada incidente → su comercio más cercano
        al_comercio = go.mas_cercano(incidentes, capa, columna_nombre="tipo")
        tabla["comercio"] = al_comercio["lugar_mas_cercano"].to_numpy()
        tabla["metros_comercio"] = al_comercio["distancia_m"].to_numpy()

    # 🗂️ LA TABLA DE UPC: 195 filas
    #     nombre                               lon        lat
    #     Medicina legal Policia del Ecuador   -78.5039   -0.1820
    #     Policia de Cotocollao                -78.4989   -0.1151
    lugares_upc = pd.DataFrame({
        "nombre": upc["nombre"],
        "lon": upc.geometry.x,
        "lat": upc.geometry.y,
    })
    return tabla, escuelas, lugares_upc, comercios


# ── 0.5 · El círculo en metros (geoia) y leer todo ────────────────────────────────────────────
@st.cache_data
def circulo(lon, lat, metros):
    """El círculo de «metros» alrededor de un punto, medido en metros por geoia."""
    zona = go.zona_de_influencia(
        Point(lon, lat),                                       # el centro: el colegio
        metros,                                                # el radio en metros
    )
    return zona.geometry.iloc[0]                               # la forma del círculo


incidentes, colegios, upcs, comercios = preparar()
hay_comercios = not comercios.empty                            # True si se pudo leer la capa de comercios


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · EL TRAJE: noche, letra editorial y capítulos numerados (extras/tres_trajes.py)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   <style>            el CSS de toda la página: esconde Streamlit, pone fondo y letras, y viste
#                      los st.metric, los botones y las cajas por su [data-testid]
#   .portada .cifras   las clases de la portada; .capitulo y .hallazgo, las de cada capítulo
#   capitulo()         el título numerado de cada capítulo; hallazgo(): la caja amarilla con la idea
#   traje()            el traje de los gráficos de altair (como con_traje de extras/tres_trajes.py)
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 1.1 · El estilo completo en un solo <style> ───────────────────────────────────────────────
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
""", unsafe_allow_html=True)                                   # unsafe_allow_html: deja pasar el HTML y el CSS


# ── 1.2 · Tres ayudas de diseño: capítulo, hallazgo y traje de los gráficos ───────────────────
def capitulo(numero, titulo, subtitulo):
    """El título numerado de un capítulo. {numero:02d}: el número con dos cifras (01, 02…)."""
    st.html(f'<div class="capitulo"><div class="n">{numero:02d}</div><div><div class="t">{titulo}</div>'
            f'<div class="s">{subtitulo}</div></div></div>')


def hallazgo(texto):
    """La caja amarilla con la idea principal del capítulo."""
    st.html(f'<div class="hallazgo">💡 {texto}</div>')


def traje(grafico, alto):
    """El traje de los gráficos de altair: fondo del panel, letra Inter, ejes suaves.

    grafico: un gráfico de altair · alto: su alto en píxeles.
    """
    grafico = grafico.properties(
        height=alto,                                           # height: el alto
        background=C["panel"],                                 # background: el color de fondo
    )
    grafico = grafico.configure(font="Inter")                  # la letra de todo el gráfico
    grafico = grafico.configure_view(stroke=None)              # sin marco alrededor
    grafico = grafico.configure_axis(
        labelColor=C["suave"],                                 # labelColor: el color de los números del eje
        titleColor=C["suave"],                                 # titleColor: el color del título del eje
        gridColor=C["linea"],                                  # gridColor: el color de la cuadrícula
        domain=False,                                          # domain: False = sin la raya del eje
        tickColor="transparent",                               # tickColor: las rayitas, invisibles
        labelFontSize=12,                                      # labelFontSize: el tamaño de los números
        titleFontWeight="normal",                              # titleFontWeight: el título sin negrita
    )
    grafico = grafico.configure_legend(
        labelColor=C["suave"],                                 # labelColor: el color de los textos de la leyenda
        titleColor=C["suave"],                                 # titleColor: el color del título de la leyenda
        orient="top",                                          # orient: la leyenda arriba
    )
    grafico = grafico.configure_title(
        color=C["texto"],                                      # color del título
        font="Fraunces",                                       # font: la letra del título
        fontSize=17,                                           # fontSize: su tamaño
        anchor="start",                                        # anchor: "start" = a la izquierda
    )
    return grafico


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · LOS CONTROLES Y LAS CUENTAS QUE USAN TODOS LOS CAPÍTULOS
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   metros            el radio alrededor del colegio: un incidente es «cerca» si su colegio más
#                     cercano está a esa distancia o menos
#   horario escolar   de 6 a 18 h, de lunes a viernes
#   prioridad         muchos incidentes cerca (el 25 % más alto) Y la UPC lejos (más que la mediana)
#   puntaje           60 % incidentes y 40 % distancia a la UPC, en percentiles (de 0 a 1)
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 2.1 · Los tres selectores, arriba en una fila ─────────────────────────────────────────────
frecuencia = incidentes["delito"].value_counts()               # los delitos, del más al menos frecuente
f1, f2, f3 = st.columns([2, 3, 3])                             # [2, 3, 3]: la primera columna, más angosta

metros = f1.select_slider(
    "Radio alrededor del colegio",                             # etiqueta
    [100, 150, 200, 300, 400, 500],                            # options: los radios posibles
    value=300,                                                 # value: con cuál arranca
    format_func=lambda m: f"{m} m",                            # format_func: cómo se escribe cada opción (300 → «300 m»)
)
delitos = f2.multiselect(
    "Delitos (vacío = todos)",                                 # etiqueta
    frecuencia.index.tolist(),                                 # opciones: los delitos, por frecuencia
    placeholder="Todos los delitos",                           # placeholder: el texto gris cuando no hay nada elegido
)
horario = f3.segmented_control(
    "Horario",                                                 # etiqueta
    ["Todo el día", "Horario escolar", "Fuera de clases"],     # opciones
    default="Todo el día",                                     # default: la que viene elegida
)
if horario is None:                                            # si el usuario lo deselecciona, vuelve a «Todo el día»
    horario = "Todo el día"

# ── 2.2 · Lo que pasa al elegir: filtrar y marcar los incidentes «cerca» ──────────────────────
if delitos:                                                    # una lista vacía cuenta como «no»: entonces, todos
    datos = incidentes[incidentes["delito"].isin(delitos)]     # .isin: los que están en la lista elegida
else:
    datos = incidentes

en_horario_escolar = datos["hora"].between(6, 17) & (datos["dia"] < 5)   # de 6:00 a 17:59 y de lunes (0) a viernes (4)
if horario == "Horario escolar":
    datos = datos[en_horario_escolar]
elif horario == "Fuera de clases":
    datos = datos[~en_horario_escolar]                         # ~: lo contrario

datos = datos.assign(cerca=datos["metros_colegio"] <= metros)  # nueva columna: True si su colegio está a «metros» o menos

# ── 2.3 · Cada colegio: incidentes cerca, prioridad y puntaje ─────────────────────────────────
por_colegio = datos[datos["cerca"]].groupby("colegio").size()  # cuántos incidentes cerca tiene cada colegio (por osm_id)
incidentes_por_colegio = colegios["osm_id"].map(por_colegio)   # .map: a cada colegio, su número (vacío si no tiene)
colegios = colegios.assign(incidentes=incidentes_por_colegio.fillna(0).astype(int))   # vacío → 0

limite_incidentes = colegios["incidentes"].quantile(0.75)      # .quantile(0.75): el valor que deja abajo al 75 %
limite_upc = colegios["metros_upc"].median()                   # la mediana de la distancia a la UPC
muchos_incidentes = colegios["incidentes"] >= max(limite_incidentes, 1)   # al menos 1, para no marcar colegios en 0
upc_lejos = colegios["metros_upc"] >= limite_upc
colegios["prioridad"] = muchos_incidentes & upc_lejos          # las dos cosas a la vez

# .rank(pct=True): el puesto como fracción (0 = el menor, 1 = el mayor)
puesto_incidentes = colegios["incidentes"].rank(pct=True)
puesto_upc = colegios["metros_upc"].rank(pct=True)
colegios["puntaje"] = (puesto_incidentes * 0.6 + puesto_upc * 0.4).round(2)

parte_cerca = datos["cerca"].mean() * 100                      # qué % de los incidentes está cerca de un colegio


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · LA PORTADA: el titular y cuatro cifras
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.html            la portada escrita a mano con las clases del bloque 1
#   style="--c:…"      cada cifra le pasa su color a la raya de la izquierda (var(--c))
# 👀 Qué mirar: cambie el radio arriba: el titular y las cifras cambian.
# ══════════════════════════════════════════════════════════════════════════════════════════════

con_algo_cerca = (colegios["incidentes"] > 0).mean() * 100    # % de colegios con al menos un incidente cerca
st.html(f"""
<div class="portada">
  <div class="antetitulo">Colegios seguros · Quito urbano · 2014</div>
  <div class="titular"><em>{parte_cerca:.0f} de cada 100</em> incidentes ocurren<br>a menos de {metros} m de un colegio</div>
  <div class="bajada">¿Qué pasa a la puerta de los {len(colegios)} colegios de la ciudad, a qué hora, qué tan lejos
    queda la policía y qué lugares atraen el delito? Una historia en siete capítulos.</div>
  <div class="cifras">
    <div class="cifra" style="--c:{C['incidente']}"><b>{miles(datos['cerca'].sum())}</b><span>incidentes a menos de {metros} m</span></div>
    <div class="cifra" style="--c:{C['colegio']}"><b>{con_algo_cerca:.0f} %</b><span>de colegios con algún incidente cerca</span></div>
    <div class="cifra" style="--c:{C['upc']}"><b>{miles(limite_upc)} m</b><span>mediana a la UPC más cercana</span></div>
    <div class="cifra" style="--c:{C['bien']}"><b>{int(colegios['prioridad'].sum())}</b><span>colegios prioritarios</span></div>
  </div>
</div>""")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · CAPÍTULO 1 · LA CIUDAD: el mapa de todo y tres cifras
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   HexagonLayer        las columnas de incidentes (extras/mapas_avanzados.py)
#   ScatterplotLayer    colegios (se pueden tocar: id="colegios"), UPC y comercios
#   evento              lo que devuelve st.pydeck_chart: el colegio tocado lo usa el capítulo 5
# 👀 Qué mirar: toque un colegio y baje al capítulo 5.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 4.1 · Las capas: columnas, colegios, UPC y comercios ──────────────────────────────────────
capitulo(1, "La ciudad", "Las columnas son incidentes; los puntos amarillos, colegios; los celestes, UPC. Toque un colegio.")
mapa, texto = st.columns([7, 3])                               # el mapa ancho y una columna angosta a la derecha

columnas_de_incidentes = pdk.Layer(
    "HexagonLayer",                                            # hexágonos: cuenta los puntos de cada uno y lo levanta
    data=datos,                                                # data: los incidentes filtrados
    get_position=["lon", "lat"],                               # get_position: [longitud, latitud]
    radius=180,                                                # radius: el tamaño de cada hexágono, en metros
    elevation_scale=4,                                         # elevation_scale: cuánto sube la columna por incidente
    extruded=True,                                             # extruded: True = columnas en 3D
    coverage=0.88,                                             # coverage: 0,88 = deja un espacio entre hexágonos
    color_range=[                                              # color_range: de pocos (morado) a muchos (crema)
        rgb("#3a0ca3"), rgb("#7209b7"), rgb("#b5179e"), rgb("#f72585"), rgb("#ff5a5f"), rgb("#ffd6a5"),
    ],
)
puntos_colegios = pdk.Layer(
    "ScatterplotLayer",                                        # un círculo por fila
    id="colegios",                                             # id: su nombre; con él se sabe qué colegio se tocó
    data=colegios.assign(texto="🎒 " + colegios["nombre"]),    # data: los colegios, con el texto del tooltip
    get_position=["lon", "lat"],                               # get_position
    get_fill_color=rgb(C["colegio"], 230),                     # get_fill_color: amarillo
    get_radius=40,                                             # get_radius: el radio en metros
    radius_min_pixels=3,                                       # radius_min_pixels: al alejarse, nunca más chico que 3 píxeles
    pickable=True,                                             # pickable: responde al mouse y al clic
    auto_highlight=True,                                       # auto_highlight: se ilumina al pasar el mouse
)
puntos_upc = pdk.Layer(
    "ScatterplotLayer",
    data=upcs.assign(texto="🚓 " + upcs["nombre"]),            # data: las UPC, con el texto del tooltip
    get_position=["lon", "lat"],
    get_fill_color=rgb(C["upc"]),                              # celeste
    get_line_color=[255, 255, 255],                            # get_line_color: el borde, blanco
    stroked=True,                                              # stroked: True = con borde
    line_width_min_pixels=1,                                   # line_width_min_pixels: el borde, de 1 píxel
    get_radius=60,
    radius_min_pixels=4,
    pickable=True,
)
capas = [columnas_de_incidentes, puntos_colegios, puntos_upc]
if hay_comercios:
    puntos_comercios = pdk.Layer(
        "ScatterplotLayer",
        data=comercios.assign(texto="🛒 " + comercios["tipo"] + " · " + comercios["nombre"]),
        get_position=["lon", "lat"],
        get_fill_color=rgb(C["comercio"], 200),                # violeta
        get_radius=50,
        radius_min_pixels=3,
        pickable=True,
    )
    capas.append(puntos_comercios)

# ── 4.2 · El mapa que se toca y su leyenda ────────────────────────────────────────────────────
camara = pdk.ViewState(
    longitude=-78.50,                                          # el centro de Quito
    latitude=-0.20,
    zoom=11.3,                                                 # zoom: el acercamiento
    pitch=50,                                                  # pitch: la inclinación (0 = desde arriba)
    bearing=-18,                                               # bearing: el giro del mapa, en grados
)
with mapa:
    evento = st.pydeck_chart(
        pdk.Deck(
            layers=capas,                                      # layers: las capas de arriba
            map_style="dark",                                  # map_style: fondo oscuro
            tooltip={"text": "{texto}"},                       # tooltip: el texto al pasar el mouse
            initial_view_state=camara,                         # initial_view_state: la cámara
        ),
        on_select="rerun",                                     # on_select: al tocar algo, vuelve a ejecutar la página…
        selection_mode="single-object",                        # selection_mode: …con UN objeto tocado
        key="mapa_ciudad",                                     # key: su nombre en la memoria
        height=560,                                            # height: alto en píxeles
    )                                                          # evento: lo que se tocó (lo usa el capítulo 5)
    leyenda = (f'<div class="leyenda"><span><i style="background:{C["colegio"]}"></i>Colegio</span>'
               f'<span><i style="background:{C["upc"]}"></i>UPC</span>')
    if hay_comercios:
        leyenda += f'<span><i style="background:{C["comercio"]}"></i>Comercio</span>'
    leyenda += '<span>▮ Altura = incidentes</span></div>'
    st.html(leyenda)

# ── 4.3 · A la derecha: tres cifras y el hallazgo ─────────────────────────────────────────────
with texto:
    top_cerca = datos[datos["cerca"]]["delito"].value_counts()   # los delitos de cerca, del más al menos frecuente
    st.metric(
        "Incidentes en la ciudad",                             # etiqueta
        miles(len(datos)),                                     # valor
    )
    st.metric(
        f"A menos de {metros} m de un colegio",                # etiqueta
        miles(datos["cerca"].sum()),                           # valor: cuántos están cerca
        f"{parte_cerca:.0f} % del total",                      # delta: la nota de abajo
        delta_color="off",                                     # delta_color: gris
    )
    if len(top_cerca):                                         # si hay incidentes cerca
        delito_comun = top_cerca.index[0]                      # el primero: el más frecuente
        nota_comun = f"{top_cerca.iloc[0] / top_cerca.sum() * 100:.0f} % de los de cerca"
    else:
        delito_comun = "—"
        nota_comun = None                                      # None: sin nota
    st.metric(
        "Delito más común a la puerta",                        # etiqueta
        delito_comun,                                          # valor
        nota_comun,                                            # delta
        delta_color="off",                                     # delta_color: gris
    )
    hallazgo(f"Los <b>{len(colegios)}</b> colegios cubren buena parte de la ciudad: con {metros} m de radio, "
             f"<b>{parte_cerca:.0f} %</b> de los incidentes cae cerca de alguno.")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · CAPÍTULO 2 · A LA PUERTA: qué delitos y a qué horas, cerca y lejos
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   porcentaje          cada delito como % de SU zona: así se comparan cerca y lejos aunque
#                       tengan distinta cantidad de incidentes
#   yOffset             dos barras por delito, una debajo de la otra (cerca y resto)
#   banda               un rectángulo de fondo que marca el horario escolar
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 5.1 · La mezcla de delitos: barras pareadas ───────────────────────────────────────────────
capitulo(2, "A la puerta del colegio", f"Qué delitos y a qué horas, a menos de {metros} m frente al resto de la ciudad.")
DONDE = {True: "Cerca de colegios", False: "Resto de la ciudad"}   # cómo se llama cada zona en los gráficos

# 🗂️ LA MEZCLA: cuántos de cada delito en cada zona, y su %
#     cerca   delito            n      porcentaje   donde
#     True    Robo a personas   4870   25.8         Cerca de colegios
#     False   Robo a personas   2522   23.9         Resto de la ciudad
#   (con 300 m: de cada 100 incidentes cerca de colegios, 25,8 son robo a personas)
mezcla = datos.groupby(["cerca", "delito"]).size()             # cuántos por zona y delito
mezcla = mezcla.rename("n").reset_index()                      # a una tabla: cerca | delito | n
total_zona = mezcla.groupby("cerca")["n"].transform("sum")     # .transform("sum"): el total de SU zona, en cada fila
mezcla["porcentaje"] = mezcla["n"] / total_zona * 100
mezcla["donde"] = mezcla["cerca"].map(DONDE)                   # True → "Cerca de colegios"

if len(top_cerca):                                             # los 8 delitos que se muestran, en orden
    orden = top_cerca.head(8).index.tolist()
else:
    orden = frecuencia.head(8).index.tolist()

g1, g2 = st.columns(2)
barras = alt.Chart(mezcla[mezcla["delito"].isin(orden)]).mark_bar(
    cornerRadiusEnd=3,                                         # cornerRadiusEnd: la punta redondeada
    height=11,                                                 # height: el grosor de cada barra
).encode(
    y=alt.Y("delito", sort=orden, title=None, axis=alt.Axis(labelLimit=230)),   # y: los delitos, en ese orden; labelLimit: ancho del nombre
    x=alt.X("porcentaje", title="% de los incidentes de cada zona"),            # x: el %
    yOffset="donde",                                           # yOffset: dos barras por delito (cerca y resto)
    color=alt.Color("donde", title=None, scale=alt.Scale(range=[C["colegio"], C["suave"]])),   # color: amarillo y gris
    tooltip=["donde", "delito", alt.Tooltip("porcentaje", format=".1f")],      # tooltip: al pasar el mouse
).properties(title="La mezcla de delitos")
g1.altair_chart(
    traje(barras, 380),                                        # el gráfico con su traje, 380 píxeles de alto
    width="stretch",                                           # width: todo el ancho de la columna
    theme=None,                                                # theme: None = sin el tema de Streamlit (usa el traje)
)

# ── 5.2 · El reloj: dos líneas sobre la banda del horario escolar ─────────────────────────────
horas = datos.groupby(["cerca", "hora"]).size()                # cuántos por zona y hora
horas = horas.rename("n").reset_index()                        # a una tabla: cerca | hora | n
horas["porcentaje"] = horas["n"] / horas.groupby("cerca")["n"].transform("sum") * 100
horas["donde"] = horas["cerca"].map(DONDE)

# La banda amarilla de fondo: un rectángulo de las 6 a las 18
banda = alt.Chart(pd.DataFrame({"desde": [6], "hasta": [18]})).mark_rect(
    color=C["colegio"],                                        # color
    opacity=0.08,                                              # opacity: casi transparente
).encode(x="desde", x2="hasta")                                # x y x2: de dónde a dónde va
# El texto «horario escolar» encima de la banda
etiqueta = alt.Chart(pd.DataFrame({"x": [12], "texto": ["horario escolar"]})).mark_text(
    color=C["colegio"],
    dy=-150,                                                   # dy: lo sube 150 píxeles
    fontSize=12,
).encode(x="x", text="texto")
# Las dos líneas: cerca y resto
lineas = alt.Chart(horas).mark_line(
    strokeWidth=3,                                             # strokeWidth: el grosor
    interpolate="monotone",                                    # interpolate: una línea suave que no inventa picos
).encode(
    x=alt.X("hora", title="Hora del día", scale=alt.Scale(domain=[0, 23])),   # domain: el eje de 0 a 23
    y=alt.Y("porcentaje", title="% del día"),
    color=alt.Color("donde", title=None, scale=alt.Scale(range=[C["colegio"], C["suave"]])),
    tooltip=["donde", "hora", alt.Tooltip("porcentaje", format=".1f")],
)
reloj = (banda + etiqueta + lineas).properties(title="El reloj, cerca y lejos")   # +: uno encima de otro
g2.altair_chart(traje(reloj, 380), width="stretch", theme=None)

# ── 5.3 · El hallazgo: horario escolar y el delito que más gana ───────────────────────────────
cerca_t = horas[horas["cerca"]].set_index("hora")["porcentaje"]     # el % de cada hora, cerca
lejos_t = horas[~horas["cerca"]].set_index("hora")["porcentaje"]    # el % de cada hora, en el resto
escolar_cerca = cerca_t.reindex(range(6, 18)).sum()            # suma de las 6 a las 17: el % en horario escolar
escolar_lejos = lejos_t.reindex(range(6, 18)).sum()

# Una fila por delito y una columna por zona (True = cerca, False = resto)
mezcla_tabla = mezcla.pivot_table(
    index="delito",                                            # index: las filas
    columns="cerca",                                           # columns: las columnas
    values="porcentaje",                                       # values: lo que va en cada celda
).fillna(0)
mas_cerca = mezcla_tabla.get(True, 0) - mezcla_tabla.get(False, 0)   # cuántos puntos gana cada delito cerca
mas_cerca = mas_cerca.sort_values(ascending=False)             # el que más gana, primero
hallazgo(f"Entre las 6 y las 18 h ocurre el <b>{escolar_cerca:.0f} %</b> de los incidentes cercanos a colegios, frente al "
         f"<b>{escolar_lejos:.0f} %</b> en el resto de la ciudad. El delito que más gana peso a la puerta es "
         f"<b>{mas_cerca.index[0].lower()}</b> (+{mas_cerca.iloc[0]:.1f} puntos).")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · CAPÍTULO 3 · LA UPC: qué tan lejos queda la policía
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   los cuadrantes      cada colegio es un punto; las dos rayas son la mediana a la UPC y el
#                       límite de incidentes: arriba a la derecha está la prioridad
#   scale type="sqrt"   la raíz: separa los valores chicos, que son la mayoría
#   pd.cut              los colegios en tramos de distancia (< 500 m, 500 m–1 km…)
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 6.1 · Los cuadrantes: incidentes frente a distancia a la UPC ──────────────────────────────
capitulo(3, "¿Qué tan lejos está la UPC?", "Cada punto es un colegio: a la derecha, la UPC más lejos; arriba, más incidentes.")
d1, d2 = st.columns([3, 2])

cuadrantes = alt.Chart(colegios).mark_circle(
    opacity=0.85,                                              # opacity: un poco transparente
    stroke=C["fondo"],                                         # stroke: el color del borde
    strokeWidth=0.5,                                           # strokeWidth: su grosor
).encode(
    x=alt.X("metros_upc", title="Metros a la UPC más cercana", scale=alt.Scale(type="sqrt")),     # sqrt: separa los chicos
    y=alt.Y("incidentes", title=f"Incidentes a menos de {metros} m", scale=alt.Scale(type="sqrt")),
    size=alt.Size("incidentes", legend=None, scale=alt.Scale(range=[15, 260])),   # size: más incidentes, punto más grande
    color=alt.condition(alt.datum.prioridad, alt.value(C["incidente"]), alt.value(C["suave"])),   # rojo si es prioridad
    tooltip=["nombre", "incidentes", alt.Tooltip("metros_upc", format=",.0f", title="metros a la UPC"), "upc"],
)
# Las dos rayas punteadas: la mediana a la UPC (vertical) y el límite de incidentes (horizontal)
raya_upc = alt.Chart(pd.DataFrame({"x": [limite_upc]})).mark_rule(
    color=C["upc"],
    strokeDash=[5, 4],                                         # strokeDash: [5, 4] = 5 píxeles de raya y 4 de espacio
).encode(x="x")
raya_incidentes = alt.Chart(pd.DataFrame({"y": [limite_incidentes]})).mark_rule(
    color=C["upc"],
    strokeDash=[5, 4],
).encode(y="y")
# El texto «PRIORIDAD ▸» en la esquina de arriba a la derecha
esquina = pd.DataFrame({"x": [colegios["metros_upc"].max()], "y": [colegios["incidentes"].max()], "t": ["PRIORIDAD ▸"]})
nota = alt.Chart(esquina).mark_text(
    align="right",                                             # align: el texto termina en ese punto
    color=C["incidente"],
    fontWeight="bold",
    fontSize=13,
).encode(x="x", y="y", text="t")
grafico_upc = (cuadrantes + raya_upc + raya_incidentes + nota).properties(title="Incidentes cerca vs. distancia a la UPC")
d1.altair_chart(traje(grafico_upc, 400), width="stretch", theme=None)

# ── 6.2 · Los colegios por tramo de distancia y el hallazgo ───────────────────────────────────
tramos = pd.cut(
    colegios["metros_upc"],                                    # los valores
    [0, 500, 1000, 1500, 2000, 3000, 1e9],                     # los bordes de cada tramo (1e9 = sin tope)
    labels=["< 500 m", "500 m–1 km", "1–1,5 km", "1,5–2 km", "2–3 km", "> 3 km"],   # labels: el nombre de cada tramo
)                                                              # pd.cut: a cada colegio le pone su tramo
tramos = tramos.value_counts(sort=False)                       # cuántos colegios en cada tramo; sort=False: en orden de tramo
tramos = tramos.rename_axis("tramo").reset_index(name="colegios")   # a una tabla: tramo | colegios
barras_tramos = alt.Chart(tramos).mark_bar(
    color=C["upc"],
    cornerRadiusTopLeft=4,                                     # las esquinas de arriba, redondeadas
    cornerRadiusTopRight=4,
).encode(
    x=alt.X("tramo", sort=None, title=None, axis=alt.Axis(labelAngle=0)),   # sort=None: en el orden de la tabla; labelAngle: texto derecho
    y=alt.Y("colegios", title=None),
    tooltip=["tramo", "colegios"],
).properties(title="Colegios por distancia a la UPC")
d2.altair_chart(traje(barras_tramos, 400), width="stretch", theme=None)

lejos = colegios[colegios["metros_upc"] > 1500]                # los colegios con la UPC a más de 1,5 km
hallazgo(f"La mitad de los colegios tiene una UPC a menos de <b>{miles(limite_upc)} m</b>. <b>{len(lejos)}</b> colegios la tienen "
         f"a más de 1,5 km y, entre ellos, <b>{int(lejos['prioridad'].sum())}</b> también tienen muchos incidentes cerca.")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 7 · CAPÍTULO 4 · LOS IMANES: ¿los comercios atraen incidentes?
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   con / sin           incidentes promedio de los colegios CON un comercio a menos del radio y SIN él
#   por_lugar           incidentes cerca de cada tipo de comercio ÷ cuántos hay de ese tipo
#                       (así un tipo con muchos locales no gana solo por ser más)
# ══════════════════════════════════════════════════════════════════════════════════════════════

capitulo(4, "Los imanes", "Supermercados, mercados y centros comerciales: donde hay gente, hay oportunidad.")
if not hay_comercios:
    st.info("La capa de comercios de OpenStreetMap todavía no está en `datos/publicos/OSM/comercios.gpkg` "
            "(se descarga con `python scripts/descargar_comercios.py`). El resto de la historia no la necesita.")
else:
    # ── 7.1 · Tres cifras: comercios, incidentes cerca y colegios con comercio ────────────────
    datos_c = datos.assign(cerca_comercio=datos["metros_comercio"] <= metros)   # True si su comercio está a «metros» o menos
    colegios["con_comercio"] = colegios["metros_comercio"] <= metros
    con = colegios.loc[colegios["con_comercio"], "incidentes"].mean()    # promedio de los colegios CON comercio cerca
    sin = colegios.loc[~colegios["con_comercio"], "incidentes"].mean()   # promedio de los demás
    cuantos_por_tipo = " · ".join(f"{n} {t.lower()}" for t, n in comercios["tipo"].value_counts().items())   # "322 supermercado · 45 …"

    m1, m2, m3 = st.columns(3)
    m1.metric(
        "Comercios en Quito urbano",                           # etiqueta
        miles(len(comercios)),                                 # valor
        cuantos_por_tipo,                                      # delta: cuántos de cada tipo
        delta_color="off",                                     # delta_color: gris
    )
    m2.metric(
        f"Incidentes a menos de {metros} m de un comercio",    # etiqueta
        f"{datos_c['cerca_comercio'].mean() * 100:.0f} %",     # valor
    )
    m3.metric(
        "Colegios con un comercio cerca",                      # etiqueta
        f"{colegios['con_comercio'].mean() * 100:.0f} %",      # valor
        f"{con / max(sin, 0.1):.1f} veces más incidentes que los demás",   # delta (max: para no dividir para 0)
        delta_color="inverse",                                 # delta_color: subir es malo (rojo)
    )

    # ── 7.2 · Dos gráficos: con y sin comercio; qué tipo atrae más ────────────────────────────
    i1, i2 = st.columns(2)
    comparacion = pd.DataFrame({
        "grupo": [f"Con comercio a < {metros} m", "Sin comercio cerca"],
        "promedio": [con, sin],
    })
    barras_comparacion = alt.Chart(comparacion).mark_bar(cornerRadiusEnd=4, height=34).encode(
        y=alt.Y("grupo", title=None),
        x=alt.X("promedio", title="Incidentes promedio por colegio"),
        color=alt.Color("grupo", legend=None, scale=alt.Scale(range=[C["comercio"], C["suave"]])),
    ).properties(title="Un comercio al lado cambia el colegio")
    i1.altair_chart(traje(barras_comparacion, 220), width="stretch", theme=None)

    # 🗂️ POR TIPO DE COMERCIO: incidentes cerca, lugares y su cociente
    #     comercio           incidentes   lugares   por_lugar
    #     Centro comercial   2593         45        57.6
    #     Supermercado       13541        322       42.1
    #   (con 300 m: un centro comercial tiene más incidentes por local que un supermercado)
    por_tipo = datos_c[datos_c["cerca_comercio"]].groupby("comercio").size()   # incidentes cerca de cada tipo
    por_tipo = por_tipo.rename("incidentes").reset_index()
    lugares_por_tipo = comercios["tipo"].value_counts().rename("lugares")      # cuántos lugares hay de cada tipo
    por_tipo = por_tipo.merge(
        lugares_por_tipo,                                      # la tabla que se pega
        left_on="comercio",                                    # left_on: la columna de por_tipo que se compara…
        right_index=True,                                      # right_index: …con los nombres de lugares_por_tipo
    )
    por_tipo["por_lugar"] = por_tipo["incidentes"] / por_tipo["lugares"]
    barras_tipo = alt.Chart(por_tipo).mark_bar(color=C["comercio"], cornerRadiusEnd=4, height=34).encode(
        y=alt.Y("comercio", sort="-x", title=None),            # sort="-x": el más largo arriba
        x=alt.X("por_lugar", title=f"Incidentes por lugar (< {metros} m)"),
        tooltip=["comercio", "lugares", "incidentes", alt.Tooltip("por_lugar", format=".1f")],
    ).properties(title="¿Qué comercio atrae más?")
    i2.altair_chart(traje(barras_tipo, 220), width="stretch", theme=None)

    hallazgo(f"Los colegios con un supermercado, mercado o centro comercial a menos de {metros} m tienen en promedio "
             f"<b>{con:.1f}</b> incidentes cerca, frente a <b>{sin:.1f}</b> de los demás.")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 8 · CAPÍTULO 5 · UN COLEGIO: su ficha, elegido en la lista o tocado en el mapa
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   evento.selection   lo que se tocó en el mapa del capítulo 1; si no se tocó nada, abre el
#                      colegio con el puntaje más alto
#   format_func        la lista guarda el código (osm_id) pero muestra el nombre
# 👀 Qué mirar: toque otro colegio en el capítulo 1: esta ficha cambia.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 8.1 · La lista y lo que pasa al elegir (o tocar) un colegio ───────────────────────────────
capitulo(5, "Un colegio", "Elíjalo en la lista (alfabética) o tóquelo en el mapa del capítulo 1.")

# Los colegios con nombre, en orden alfabético (sin importar mayúsculas)
con_nombre = colegios[colegios["nombre"] != "sin nombre"]
con_nombre = con_nombre.sort_values("nombre", key=lambda s: s.str.lower())

# ¿Se tocó un colegio en el mapa? evento.selection trae {"objects": {"colegios": [ {…el colegio…} ]}}
tocados = evento.selection.get("objects", {}).get("colegios", [])   # .get(clave, si_no_está): una lista, vacía si no se tocó
if tocados:
    inicial = tocados[0]["osm_id"]                             # el colegio tocado
else:
    mejor = colegios.sort_values("puntaje", ascending=False).iloc[0]   # el de puntaje más alto
    inicial = mejor["osm_id"]

opciones = con_nombre["osm_id"].tolist()                       # la lista guarda los códigos…
if inicial not in opciones:                                    # (un colegio «sin nombre» tocado se agrega al inicio)
    opciones = [inicial] + opciones
nombres = colegios.set_index("osm_id")["nombre"]               # …y esta tabla dice el nombre de cada código

elegido = st.selectbox(
    "Colegio",                                                 # etiqueta
    opciones,                                                  # opciones: los osm_id
    index=opciones.index(inicial),                             # index: abre en el tocado (o en el de más puntaje)
    format_func=lambda codigo: nombres[codigo],                # format_func: muestra el nombre, no el código
)                                                              # devuelve el osm_id elegido
fila = colegios.set_index("osm_id").loc[elegido]               # la fila del colegio elegido
es_suyo = datos["colegio"] == elegido                          # los incidentes cuyo colegio más cercano es este…
alrededor = datos[es_suyo & datos["cerca"]]                    # …y que están a «metros» o menos

# ── 8.2 · Tres columnas: cifras, gráficos y el mapa del colegio ───────────────────────────────
e1, e2, e3 = st.columns([2, 2, 3])
with e1:
    st.markdown(f"#### 🎒 {fila['nombre']}")
    puesto = int((colegios["incidentes"] > fila["incidentes"]).sum()) + 1   # cuántos tienen más, + 1
    st.metric(
        f"Incidentes a menos de {metros} m",                   # etiqueta
        miles(len(alrededor)),                                 # valor
        f"puesto {puesto} de {len(colegios)}",                 # delta
        delta_color="off",                                     # gris
    )
    st.metric(
        "UPC más cercana",                                     # etiqueta
        f"{miles(fila['metros_upc'])} m",                      # valor
        fila["upc"],                                           # delta: el nombre de la UPC
        delta_color="off",
    )
    if hay_comercios:
        st.metric("Comercio más cercano", f"{miles(fila['metros_comercio'])} m", fila["comercio"], delta_color="off")
    if fila["prioridad"]:
        st.badge(
            "Colegio prioritario",                             # el texto
            icon="🚨",                                         # icon
            color="red",                                       # color
        )

with e2:
    if len(alrededor):
        # Los 5 delitos de este colegio, como tabla: delito | n
        que_pasa = alrededor["delito"].value_counts().head(5)
        que_pasa = que_pasa.rename_axis("delito").reset_index(name="n")
        barras_colegio = alt.Chart(que_pasa).mark_bar(color=C["incidente"], cornerRadiusEnd=3).encode(
            y=alt.Y("delito", sort="-x", title=None, axis=alt.Axis(labelLimit=170)),
            x=alt.X("n", title=None),
        ).properties(title="Qué pasa aquí")
        st.altair_chart(traje(barras_colegio, 180), width="stretch", theme=None)

        # Cuántos en cada hora, de 0 a 23 (las horas sin incidentes quedan en 0)
        a_que_hora = alrededor.groupby("hora").size().reindex(range(24), fill_value=0)
        a_que_hora = a_que_hora.rename_axis("hora").reset_index(name="n")
        barras_hora = alt.Chart(a_que_hora).mark_bar(color=C["colegio"]).encode(
            x=alt.X("hora:O", title=None),                     # :O = la hora como categoría (una barra por hora)
            y=alt.Y("n", title=None),
        ).properties(title="A qué hora")
        st.altair_chart(traje(barras_hora, 150), width="stretch", theme=None)
    else:
        st.info("Sin incidentes en ese radio con estos filtros.")

with e3:                                                       # el círculo del radio, sus incidentes, las UPC y el colegio
    lon_colegio = float(fila["lon"])
    lat_colegio = float(fila["lat"])
    forma = circulo(lon_colegio, lat_colegio, metros)          # el círculo de «metros» alrededor del colegio
    capa_circulo = pdk.Layer(
        "GeoJsonLayer",                                        # dibuja una forma (aquí, el círculo)
        data=json.loads(shapely.to_geojson(forma)),            # data: la forma en el formato que pide pydeck (GeoJSON)
        get_fill_color=rgb(C["colegio"], 30),                  # el relleno, casi transparente
        get_line_color=rgb(C["colegio"]),                      # el borde
        line_width_min_pixels=2,                               # el grosor del borde
    )
    capa_incidentes = pdk.Layer(
        "ScatterplotLayer",
        data=alrededor.assign(texto=alrededor["delito"]),      # los incidentes del círculo
        get_position=["lon", "lat"],
        get_fill_color=rgb(C["incidente"], 200),
        get_radius=12,
        radius_min_pixels=3,
        pickable=True,
    )
    capa_upc = pdk.Layer(
        "ScatterplotLayer",
        data=upcs.assign(texto="🚓 " + upcs["nombre"]),
        get_position=["lon", "lat"],
        get_fill_color=rgb(C["upc"]),
        get_radius=40,
        radius_min_pixels=6,
        pickable=True,
    )
    el_colegio = pd.DataFrame([{"lon": lon_colegio, "lat": lat_colegio, "texto": "🎒 " + fila["nombre"]}])
    capa_colegio = pdk.Layer(
        "ScatterplotLayer",
        data=el_colegio,
        get_position=["lon", "lat"],
        get_fill_color=rgb(C["colegio"]),
        get_radius=30,
        radius_min_pixels=8,
        pickable=True,
    )
    camara_colegio = pdk.ViewState(
        longitude=lon_colegio,                                 # centrado en el colegio
        latitude=lat_colegio,
        zoom=15.2,                                             # muy cerca
        pitch=35,
    )
    st.pydeck_chart(
        pdk.Deck(
            layers=[capa_circulo, capa_incidentes, capa_upc, capa_colegio],   # en este orden: el colegio queda encima
            map_style="dark",
            tooltip={"text": "{texto}"},
            initial_view_state=camara_colegio,
        ),
        height=400,
    )


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 9 · CAPÍTULO 6 · LA LISTA DE PRIORIDAD: para decidir
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   ProgressColumn     una barra dentro de la celda (paso 2)
#   NumberColumn       un número con formato (%.2f = dos decimales; %.0f = sin decimales)
#   la descarga        la lista completa, no solo los 25 primeros
# ══════════════════════════════════════════════════════════════════════════════════════════════

capitulo(6, "La lista de prioridad", "Muchos incidentes cerca y la UPC lejos. Puntaje: 60 % incidentes, 40 % distancia a la UPC.")
# ── 9.1 · Los 25 primeros en una tabla, y la descarga ─────────────────────────────────────────
ordenados = colegios.sort_values("puntaje", ascending=False)   # del puntaje más alto al más bajo
lista = ordenados.head(25)
columnas = ["nombre", "incidentes", "metros_upc", "upc", "puntaje"]
if hay_comercios:
    columnas = columnas + ["comercio", "metros_comercio"]

st.dataframe(
    lista[columnas],                                           # data: solo esas columnas
    hide_index=True,                                           # hide_index: sin la columna 0, 1, 2…
    width="stretch",                                           # width: todo el ancho
    height=420,                                                # height: alto en píxeles
    column_config={                                            # column_config: cómo se ve cada columna
        "nombre": "Colegio",                                   #   solo un texto = cambiar el título
        "incidentes": st.column_config.ProgressColumn(
            f"Incidentes < {metros} m",                        #     el título
            format="%d",                                       #     entero
            min_value=0,                                       #     la barra vacía
            max_value=int(colegios["incidentes"].max()),       #     la barra llena: el colegio con más
        ),
        "metros_upc": st.column_config.ProgressColumn(
            "Metros a la UPC",
            format="%.0f",                                     #     sin decimales
            min_value=0,
            max_value=float(colegios["metros_upc"].max()),
        ),
        "upc": "UPC más cercana",
        "puntaje": st.column_config.NumberColumn("Puntaje", format="%.2f"),   # dos decimales
        "comercio": "Comercio más cercano",
        "metros_comercio": st.column_config.NumberColumn("Metros al comercio", format="%.0f"),
    },
)
st.download_button(
    "⬇️ Bajar la lista completa (CSV)",                         # etiqueta
    ordenados.to_csv(index=False).encode("utf-8"),             # data: TODOS los colegios, no solo 25
    file_name=f"colegios_prioridad_{metros}m.csv",             # file_name
    mime="text/csv",                                           # mime
    on_click="ignore",                                         # on_click: bajar no vuelve a ejecutar la página
)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 10 · CAPÍTULO 7 · LA IA LO CUENTA: la nota y el chat (extras/ia_completa.py)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   la ficha          las cifras de los capítulos anteriores: lo único que ve Claude
#   anotar()          cada uso queda en la tabla ia de la misma base de extras/ia_completa.py
#   escribir()        el texto a pedacitos (streaming), o simulado si no hay clave
#   st.container(height=300)   una caja de alto fijo con su propia barra: el chat no estira la página
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 10.1 · La ficha y la instrucción ──────────────────────────────────────────────────────────
capitulo(7, "La IA lo cuenta", "Claude recibe solo las cifras de arriba y escribe; todo queda en la bitácora.")
ficha = {
    "tema": "incidentes alrededor de colegios, Quito urbano, 2014 (simulados)",
    "radio_metros": metros,
    "horario": horario,
    "delitos": delitos or "todos",
    "incidentes_en_la_ciudad": int(len(datos)),
    "porcentaje_a_menos_del_radio_de_un_colegio": round(parte_cerca, 1),
    "delitos_mas_frecuentes_cerca_de_colegios": {k: int(v) for k, v in top_cerca.head(5).items()},
    "porcentaje_entre_6_y_18_h_cerca": round(float(escolar_cerca), 1),
    "porcentaje_entre_6_y_18_h_lejos": round(float(escolar_lejos), 1),
    "mediana_metros_a_la_upc": round(float(limite_upc)),
    "colegios": len(colegios),
    "colegios_prioritarios": int(colegios["prioridad"].sum()),
    "cinco_colegios_con_mas_prioridad": lista.head(5)[["nombre", "incidentes", "metros_upc"]].to_dict("records"),
}
if hay_comercios:
    ficha["incidentes_promedio_colegio_con_comercio_cerca"] = round(float(con), 1)
    ficha["incidentes_promedio_colegio_sin_comercio_cerca"] = round(float(sin), 1)
instruccion = ("Eres analista de seguridad escolar en Quito. Escribes para la Secretaría de Seguridad, en español claro. "
               "Usa SOLO las cifras de la ficha; si algo no está, di 'Eso no está en los datos del tablero'. "
               "Recuerda que los incidentes son simulados.")

# ── 10.2 · ¿Hay clave?, la bitácora y la función que escribe ──────────────────────────────────
con_clave = gt.hay_clave_ia()                                  # True si hay ANTHROPIC_API_KEY en el .env
if "sesion" not in st.session_state:                           # un código corto por pestaña abierta (para la bitácora)
    st.session_state["sesion"] = uuid.uuid4().hex[:8]


def anotar(tipo, pregunta, respuesta, uso):
    """Guarda un uso de la IA en la bitácora (una base SQLite).

    tipo: "informe" o "chat" · pregunta y respuesta: los textos · uso: los tokens de entrada y salida.
    """
    with sqlite3.connect(BASE) as conexion:                    # abre la base (la crea si no existe)
        conexion.execute("""CREATE TABLE IF NOT EXISTS ia (momento TEXT, sesion TEXT, tipo TEXT, zona TEXT, pregunta TEXT,
                            respuesta TEXT, tokens_entrada INTEGER, tokens_salida INTEGER, simulado INTEGER)""")
        fila_nueva = (
            datetime.now().isoformat(timespec="seconds"),      # momento: la fecha y hora
            st.session_state["sesion"],                        # sesion
            tipo,                                              # tipo
            "Colegios · Quito urbano",                         # zona
            pregunta,                                          # pregunta
            respuesta,                                         # respuesta
            uso.get("entrada", 0),                             # tokens_entrada (0 si no hay)
            uso.get("salida", 0),                              # tokens_salida
            int(not con_clave),                                # simulado: 1 si no había clave
        )
        conexion.execute("INSERT INTO ia VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", fila_nueva)   # cada ? se llena con la fila


def escribir(sistema, mensajes, uso):
    """El texto de Claude a pedacitos (streaming), o uno simulado si no hay clave.

    sistema: la instrucción · mensajes: la conversación · uso: un diccionario donde se anotan los tokens.
    """
    if not con_clave:
        texto = (f"**(Simulado, sin clave)** El {parte_cerca:.0f} % de los incidentes de Quito urbano ocurrió a menos de "
                 f"{metros} m de un colegio. Hay {int(colegios['prioridad'].sum())} colegios prioritarios: muchos incidentes "
                 f"cerca y la UPC a más de {miles(limite_upc)} m. Con clave, aquí escribiría Claude.")
        for palabra in texto.split(" "):
            time.sleep(0.025)                                  # una pausa: se ve como si escribiera
            yield palabra + " "                                # yield: entrega un pedacito y sigue
        return
    import anthropic
    pedido = anthropic.Anthropic().messages.stream(
        model=os.environ["MODELO_ESPECIALISTA"],               # model: qué modelo responde; sale del .env
        max_tokens=4000,                                       # max_tokens: el largo máximo de la respuesta
        output_config={"effort": "low"},                       # effort: "low" = piensa poco y responde rápido
        system=sistema,                                        # system: la instrucción (quién es y qué reglas sigue)
        messages=mensajes,                                     # messages: la conversación
    )
    with pedido as flujo:                                      # .stream: la respuesta llega a pedacitos
        yield from flujo.text_stream                           # entrega cada pedacito de texto apenas llega
        final = flujo.get_final_message()                      # al terminar, el mensaje completo (con los tokens)
    uso.update(entrada=final.usage.input_tokens, salida=final.usage.output_tokens)


# ── 10.3 · La nota (izquierda) y el chat (derecha) ────────────────────────────────────────────
ia1, ia2 = st.columns(2)
with ia1:
    with st.container(border=True):                            # border: una caja con borde
        st.markdown("**📝 Nota para la Secretaría de Seguridad**")
        if st.button("✍️ Escribir la nota", type="primary"):
            uso = {}
            pedido = f"Ficha:\n{json.dumps(ficha, ensure_ascii=False)}\n\nEscribe una nota de 5 viñetas y una recomendación final."
            mensajes = [{"role": "user", "content": pedido}]
            nota = st.write_stream(escribir(instruccion, mensajes, uso))   # st.write_stream: muestra el texto mientras llega
            anotar("informe", "Nota para la Secretaría", nota, uso)
            st.session_state["nota_colegios"] = nota           # se guarda: no se pierde con el siguiente clic
        elif "nota_colegios" in st.session_state:
            st.markdown(st.session_state["nota_colegios"])
        with st.expander("🧾 La ficha que recibe Claude"):    # st.expander: una sección que se abre con un clic
            st.json(ficha)

with ia2:
    with st.container(border=True):
        st.markdown("**💬 Pregúntele a la historia**")
        if "chat_colegios" not in st.session_state:            # la conversación, en la memoria de la sesión
            st.session_state["chat_colegios"] = []
        caja = st.container(height=300)                        # alto fijo: los mensajes se desplazan adentro
        for mensaje in st.session_state["chat_colegios"]:      # se vuelve a dibujar todo lo anterior
            caja.chat_message(mensaje["role"]).markdown(mensaje["content"])
        pregunta = st.chat_input("¿Qué colegio atendería primero y por qué?")   # la caja para escribir; None si no escribió
        if pregunta:
            caja.chat_message("user").markdown(pregunta)
            st.session_state["chat_colegios"].append({"role": "user", "content": pregunta})
            uso = {}
            sistema_chat = (instruccion + " Responde en 3 frases como máximo.\n\nFicha:\n"
                            + json.dumps(ficha, ensure_ascii=False))
            with caja.chat_message("assistant"):
                respuesta = st.write_stream(escribir(sistema_chat, st.session_state["chat_colegios"], uso))
            st.session_state["chat_colegios"].append({"role": "assistant", "content": respuesta})
            anotar("chat", pregunta, respuesta, uso)

# ── 10.4 · El pie: de dónde salen los datos ───────────────────────────────────────────────────
st.html(f'<div style="margin-top:36px; padding-top:14px; border-top:1px solid {C["linea"]}; color:{C["suave"]}; font-size:.8rem">'
        'Incidentes simulados con fines de enseñanza (módulo 02) · Colegios, UPC y comercios: © colaboradores de OpenStreetMap (ODbL) · '
        'Distancias calculadas por geoia en metros · Mapa © CARTO · Geoanalítica aumentada con IA · Paso 3, construido con Claude Code</div>')
