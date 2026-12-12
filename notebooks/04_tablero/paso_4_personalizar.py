"""Paso 4 · Personalizar: el mismo tablero con tres «trajes» que no se parecen a Streamlit.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_4_personalizar.py

Qué es: los datos son los mismos de los pasos 2 y 3; lo que cambia es TODO lo demás. Se esconde
el menú de Streamlit, se cambia la letra, el fondo y los colores, se arma un encabezado propio, unas
tarjetas hechas a mano, gráficos con el mismo traje y un mapa que combina. Con un clic se pasa de
«Institucional» a «Noche» o a «Periódico». La personalización es la diferencia entre «una página de
Python» y «el tablero de mi institución».

Las tres herramientas de la personalización:
    CSS          el idioma del estilo de la web: colores, letras, bordes, sombras y animaciones
    HTML         pedazos de página hechos a mano (st.html): encabezados, tarjetas, etiquetas
    configure_*  el traje de los gráficos de altair (letra, colores, ejes)

CÓMO SE DA LA CLASE CON ESTE ARCHIVO
    Comente desde el BLOQUE 1 hasta el final (Ctrl + K, Ctrl + C) y descomente bloque por bloque
    (Ctrl + K, Ctrl + U). Lo más vistoso: descomente el BLOQUE 1 y vea cómo la página de Streamlit
    «desaparece». Cada bloque funciona aunque los siguientes estén comentados.
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LOS DATOS Y LOS TRES TRAJES
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de mostrar, explique:
#   TRAJES           un diccionario por traje: fondo, texto, acento, letra y fondo del mapa
#   variables CSS    --fondo, --acento…: se definen una vez y todo el estilo las usa
#   Google Fonts     letras gratuitas que el navegador descarga (Fraunces, Inter, Space Grotesk…)
#   los datos        la provincia y el delito, como en los pasos anteriores
# ══════════════════════════════════════════════════════════════════════════════════════════════

import unicodedata                                             # ordenar sin que molesten las tildes

import altair as alt                                           # gráficos con traje propio
import pandas as pd                                            # tablas
import pydeck as pdk                                           # el mapa
import streamlit as st                                         # el tablero

from geoia import introduccion as gi                           # provincias
from geoia import operaciones as go                            # incidentes
from geoia import tablero as gb                                # cantones, indicadores y ranking

st.set_page_config(page_title="Paso 4 · Personalizar", page_icon="🎨", layout="wide",
                   initial_sidebar_state="collapsed")          # sin barra lateral: los filtros van arriba

TRAJES = {
    "🏛️ Institucional": {"fondo": "#f4f6fa", "tarjeta": "#ffffff", "texto": "#0f2742", "suave": "#5b6b82",
                         "acento": "#c8102e", "segundo": "#0f2742", "letra": "Inter", "titulo": "Fraunces",
                         "mapa": "light", "esquema": "reds", "radio": "14px"},
    "🌙 Noche": {"fondo": "#0b1020", "tarjeta": "#141b33", "texto": "#e8ecff", "suave": "#8a93b8",
                "acento": "#00e5ff", "segundo": "#ff2e93", "letra": "Space Grotesk", "titulo": "Space Grotesk",
                "mapa": "dark", "esquema": "plasma", "radio": "4px"},
    "📰 Periódico": {"fondo": "#f6f1e7", "tarjeta": "#fffdf8", "texto": "#1d1b16", "suave": "#6f675a",
                    "acento": "#b5432a", "segundo": "#1d1b16", "letra": "Source Serif 4", "titulo": "Playfair Display",
                    "mapa": "light", "esquema": "browns", "radio": "0px"},
}
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def en_orden_alfabetico(tabla, columna):
    sin_tildes = lambda serie: serie.map(                      # noqa: E731
        lambda texto: unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower())
    return tabla.sort_values(columna, key=sin_tildes).reset_index(drop=True)


def miles(numero):
    """34821 → '34 821': solo el número lleva espacio de miles (las comas del texto no se tocan)."""
    return f"{numero:,.0f}".replace(",", " ")


@st.cache_data(show_spinner="Leyendo los incidentes…")
def leer_incidentes():
    capa = go.cargar_incidentes()
    capa = capa[capa.geometry.notna() & ~capa.geometry.is_empty]
    return pd.DataFrame({
        "lon": capa.geometry.x, "lat": capa.geometry.y, "mes": capa["fecha"].dt.month,
        "hora": pd.to_numeric(capa["hora"].str[:2], errors="coerce").astype("Int64"),
        "delito": capa["delito"],                              # como viene (ROBO A MOTOS): geoia lo pide así
        "codigo_provincia": capa["codigo_provincia"].astype(str),
        "codigo_canton": capa["codigo_canton"].astype(str)})


@st.cache_data
def leer_indicadores(provincia, delito):
    return gb.indicadores(provincia, tipo_delito=delito)


@st.cache_data
def leer_ranking(delito):
    return gb.ranking_tasas(tipo_delito=delito)


incidentes = leer_incidentes()
provincias = en_orden_alfabetico(gi.listar_provincias(), "provincia")
st.session_state.setdefault("traje", "🏛️ Institucional")
st.session_state.setdefault("provincia", "Pichincha")
a, b, c = st.columns([3, 2, 3])                                # los filtros arriba, en una fila
traje = a.segmented_control("Traje", list(TRAJES), key="traje") or "🏛️ Institucional"
provincia = b.selectbox("Provincia", provincias["provincia"], key="provincia")
codigo_provincia = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
seleccion = incidentes[incidentes["codigo_provincia"] == codigo_provincia]
frecuencia = seleccion["delito"].value_counts()                # delitos por frecuencia
nombre_delito = c.selectbox("Tipo de delito", ["Todos"] + frecuencia.index.tolist(),
                            format_func=str.capitalize)        # se muestra «Robo a motos»; por dentro sigue igual
delito = None if nombre_delito == "Todos" else nombre_delito
if delito:
    seleccion = seleccion[seleccion["delito"] == delito]
T = TRAJES[traje]                                              # el traje elegido: T["acento"], T["letra"]…


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · EL TRAJE: esconder Streamlit y cambiar letra, fondo y colores (CSS)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   <style> … </style>          todo el estilo va en un solo bloque al principio
#   @import url(…)              trae las letras de Google Fonts
#   :root { --acento: … }       las variables del traje; luego se usan con var(--acento)
#   #MainMenu, header, footer   el menú, la barra de arriba y el pie de Streamlit: display:none
#   .stApp                      el fondo de toda la página
#   [data-testid="…"]           el «nombre» de cada pieza de Streamlit (se ve con clic derecho →
#                               Inspeccionar en el navegador)
#   @keyframes aparecer         una animación: cada caja entra subiendo y aclarándose
# 👀 Qué mirar: ya no parece Streamlit. Cambie de traje arriba: cambia todo de golpe.
# ✏️ Pruebe: cambie "acento" del traje Institucional por el color de su institución.
# ══════════════════════════════════════════════════════════════════════════════════════════════

letras = "|".join(sorted({T["letra"], T["titulo"]})).replace(" ", "+")
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family={letras.replace("|", ":wght@400;600;800&family=")}:wght@400;600;800&display=swap');
:root {{ --fondo:{T['fondo']}; --tarjeta:{T['tarjeta']}; --texto:{T['texto']}; --suave:{T['suave']};
        --acento:{T['acento']}; --segundo:{T['segundo']}; --radio:{T['radio']}; }}
#MainMenu, header[data-testid="stHeader"], footer, [data-testid="stToolbar"] {{ display: none !important; }}
.stApp {{ background: var(--fondo); color: var(--texto); font-family: '{T['letra']}', sans-serif; }}
.stApp p, .stApp label, .stApp li, .stApp input {{ font-family: '{T['letra']}', sans-serif; }}
.block-container {{ padding-top: 1.2rem; max-width: 1280px; }}
h1, h2, h3, h4 {{ font-family: '{T['titulo']}', serif !important; color: var(--texto) !important; letter-spacing: -0.02em; }}
[data-testid="stWidgetLabel"] p {{ color: var(--suave) !important; text-transform: uppercase; font-size: .72rem !important;
                                   letter-spacing: .12em; }}
@keyframes aparecer {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
.caja {{ animation: aparecer .7s ease both; }}
.caja:nth-child(2) {{ animation-delay: .1s; }} .caja:nth-child(3) {{ animation-delay: .2s; }} .caja:nth-child(4) {{ animation-delay: .3s; }}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · EL ENCABEZADO PROPIO: una portada, no un título
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.html(…)          un pedazo de página escrito a mano; aquí, la portada del tablero
#   f"…{variable}…"     los números de la selección entran al texto
#   la frase grande     un tablero bueno empieza diciendo QUÉ pasa, no mostrando controles
# 👀 Qué mirar: la portada cambia de forma con cada traje (degradado, neón o diario).
# ══════════════════════════════════════════════════════════════════════════════════════════════

noche = seleccion["hora"].isin(range(18, 24)).mean() * 100
principal = (frecuencia.index[0] if delito is None else delito).capitalize()
portada = {
    "🏛️ Institucional": f"background: linear-gradient(115deg, {T['segundo']} 0%, #24507f 70%, {T['acento']} 140%); color: white;",
    "🌙 Noche": f"background: radial-gradient(circle at 80% 0%, {T['segundo']}55, transparent 50%), "
               f"radial-gradient(circle at 0% 100%, {T['acento']}44, transparent 50%), {T['tarjeta']}; color: {T['texto']};"
               f"border: 1px solid {T['acento']}55;",
    "📰 Periódico": f"background: {T['tarjeta']}; color: {T['texto']}; border-top: 6px double {T['texto']}; "
                   f"border-bottom: 1px solid {T['texto']};",
}[traje]
st.html(f"""
<div class="caja" style="{portada} padding: 34px 40px; border-radius: {T['radio']}; margin: 6px 0 18px 0;">
  <div style="font-size:.8rem; letter-spacing:.25em; text-transform:uppercase; opacity:.75; font-family:'{T['letra']}'">
    Seguridad ciudadana · {provincia} · 2014</div>
  <div style="font-family:'{T['titulo']}', serif; font-size: 2.7rem; font-weight: 800; line-height: 1.1; margin: 10px 0;">
    {noche:.0f} de cada 100 incidentes de {provincia} ocurren de noche</div>
  <div style="font-size:1.05rem; opacity:.85; font-family:'{T['letra']}'">
    {principal} es el delito más frecuente · {miles(len(seleccion))} incidentes simulados en el año</div>
</div>""")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · TARJETAS HECHAS A MANO: ícono, número, comparación y una barra
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   por qué no st.metric   st.metric es rápido pero se ve siempre igual; con HTML se decide todo:
#                          el ícono, el tamaño, la barra de comparación, el color del juicio
#   una función tarjeta()  se escribe UNA vez y se usa cuatro (menos errores)
#   width:{x}%             la barra dibujada con CSS: un div dentro de otro
# 👀 Qué mirar: la tasa trae su barra frente al país; el color dice si es peor o mejor.
# ══════════════════════════════════════════════════════════════════════════════════════════════

datos = leer_indicadores(provincia, delito)
ranking = leer_ranking(delito)
nacional = ranking["incidentes"].sum() / ranking["poblacion"].sum() * 100_000


def tarjeta(icono, titulo, valor, nota, parte=None, malo=False):
    """Una tarjeta en HTML. parte: de 0 a 1, el largo de la barra."""
    color = T["acento"] if malo else T["suave"]
    barra = "" if parte is None else (
        f'<div style="background:{T["suave"]}33; height:6px; border-radius:3px; margin-top:12px">'
        f'<div style="background:{color}; width:{min(parte, 1) * 100:.0f}%; height:6px; border-radius:3px"></div></div>')
    return (f'<div class="caja" style="background:{T["tarjeta"]}; border-radius:{T["radio"]}; padding:18px 20px; '
            f'box-shadow: 0 6px 24px #0000001a; border-top: 3px solid {T["acento"]}; height: 100%">'
            f'<div style="font-size:1.6rem">{icono}</div>'
            f'<div style="color:{T["suave"]}; font-size:.75rem; letter-spacing:.12em; text-transform:uppercase">{titulo}</div>'
            f'<div style="font-family:\'{T["titulo"]}\'; font-size:2.1rem; font-weight:800; color:{T["texto"]}">{valor}</div>'
            f'<div style="color:{color}; font-size:.9rem">{nota}</div>{barra}</div>')


tasa = datos["tasa"] or 0
tarjetas = [
    tarjeta("🚨", "Incidentes", miles(len(seleccion)), nombre_delito.capitalize()),
    tarjeta("📈", "Tasa por 100 000", miles(tasa),
            f"{'▲' if tasa > nacional else '▼'} país: {miles(nacional)}", tasa / (max(tasa, nacional) * 1.2 or 1), malo=tasa > nacional),
    tarjeta("🏅", "Puesto", f"{datos['puesto']}.º" if datos["puesto"] else "—", f"de {datos['provincias_con_tasa']} provincias",
            1 - (datos["puesto"] or 24) / 25, malo=(datos["puesto"] or 99) <= 5),
    tarjeta("🌙", "De noche", f"{noche:.0f} %", "entre las 18 y las 24 h", noche / 100, malo=noche > 35),
]
st.html('<div style="display:grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 18px">'
        + "".join(tarjetas) + "</div>")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · GRÁFICOS CON EL MISMO TRAJE
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   .configure(background=…, font=…)   el fondo y la letra del gráfico = los del traje
#   .configure_axis(…)                 ejes suaves, sin líneas de cuadrícula que distraigan
#   anotación                          un texto DENTRO del gráfico que señala el dato clave
#   resaltar                           el mes más alto con el color de acento; los demás, apagados
#   theme=None                         que Streamlit no ponga su traje encima del nuestro
# 👀 Qué mirar: el gráfico parece del mismo diseñador que la portada.
# ══════════════════════════════════════════════════════════════════════════════════════════════


def con_traje(grafico, alto):
    return (grafico.properties(height=alto, background=T["tarjeta"])
            .configure(font=T["letra"])
            .configure_view(stroke=None)
            .configure_axis(labelColor=T["suave"], titleColor=T["suave"], gridColor=T["suave"] + "22",
                            domain=False, tickColor="transparent", labelFontSize=12)
            .configure_title(color=T["texto"], font=T["titulo"], fontSize=18, anchor="start"))


por_mes = seleccion.groupby("mes").size().reindex(range(1, 13), fill_value=0).rename("incidentes").reset_index()
por_mes["mes"] = por_mes["mes"].map(lambda m: MESES[m - 1])
mes_max = por_mes.loc[por_mes["incidentes"].idxmax(), "mes"]
base = alt.Chart(por_mes).encode(x=alt.X("mes", sort=MESES, title=None), y=alt.Y("incidentes", title=None))
barras = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
    color=alt.condition(alt.datum.mes == mes_max, alt.value(T["acento"]), alt.value(T["suave"] + "55")))
nota = base.transform_filter(alt.datum.mes == mes_max).mark_text(dy=-12, color=T["acento"], fontWeight="bold").encode(
    text=alt.value(f"▼ {mes_max}: el mes más alto"))
por_hora = seleccion.groupby("hora").size().reindex(range(24), fill_value=0).rename("incidentes").reset_index()
reloj = alt.Chart(por_hora).mark_arc(innerRadius=60, stroke=T["tarjeta"]).encode(
    theta=alt.Theta("hora:O", sort=None), radius=alt.Radius("incidentes", scale=alt.Scale(type="sqrt", zero=True, rangeMin=60)),
    color=alt.Color("incidentes", scale=alt.Scale(scheme=T["esquema"]), legend=None), tooltip=["hora", "incidentes"])
g1, g2 = st.columns([3, 2])
g1.altair_chart(con_traje((barras + nota).properties(title="Mes a mes"), 320), width="stretch", theme=None)
g2.altair_chart(con_traje(reloj.properties(title="El reloj del delito (0 h arriba)"), 320), width="stretch", theme=None)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · UNA TABLA CON ESTILO (pandas Styler)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   tabla.style                el «traje» de una tabla de pandas
#   .background_gradient       el fondo de cada celda según su valor (más oscuro = más)
#   .format                    miles con espacio y porcentajes, sin tocar los datos
#   cantones en orden alfabético; la intensidad del color dice cuál es el peor
# 👀 Qué mirar: la tabla se lee como un mapa de calor.
# ══════════════════════════════════════════════════════════════════════════════════════════════

cantones = gb.opciones_cantones(provincia).rename(columns={"codigo": "codigo_canton", "nombre": "Cantón"})
resumen = seleccion.groupby("codigo_canton").agg(Incidentes=("mes", "size"),
                                                 Noche=("hora", lambda h: h.isin(range(18, 24)).mean()))
resumen = en_orden_alfabetico(cantones.merge(resumen, left_on="codigo_canton", right_index=True), "Cantón")
estilo = (resumen.drop(columns="codigo_canton").style
          .background_gradient(subset=["Incidentes"], cmap="Reds" if traje != "🌙 Noche" else "cool")
          .background_gradient(subset=["Noche"], cmap="Purples")
          .format({"Incidentes": miles, "Noche": "{:.0%}"}))
st.markdown("### Cantón por cantón")
st.dataframe(estilo, hide_index=True, width="stretch", height=min(420, 38 + 35 * len(resumen)))


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · EL MAPA QUE COMBINA CON EL TRAJE
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   map_style      el fondo de CARTO: claro para Institucional y Periódico, oscuro para Noche
#   color_range    los colores de los hexágonos, tomados del traje
#   el mapa no es el protagonista aquí: es una pieza más del diseño
# ══════════════════════════════════════════════════════════════════════════════════════════════


def rgb(hexa):
    return [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]


gama = [rgb(T["suave"]) + [60], rgb(T["suave"]) + [140], rgb(T["segundo"]) + [180], rgb(T["acento"]) + [220], rgb(T["acento"]) + [255]]
st.markdown("### Dónde")
st.pydeck_chart(pdk.Deck(
    layers=[pdk.Layer("HexagonLayer", data=seleccion, get_position=["lon", "lat"], radius=1200, extruded=True,
                      elevation_scale=30, coverage=0.85, color_range=gama, upper_percentile=99)],
    initial_view_state=pdk.ViewState(longitude=float(seleccion["lon"].median()), latitude=float(seleccion["lat"].median()),
                                     zoom=9, pitch=50, bearing=-15),
    map_style=T["mapa"]), height=460)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 7 · EL PIE Y CÓMO HACER EL TRAJE PERMANENTE
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   .streamlit/config.toml   el archivo de configuración: el traje BASE (colores de botones,
#                            fondo, letra) para TODAS las páginas, sin CSS
#   CSS                      para lo que config.toml no alcanza (portadas, tarjetas, animaciones)
#   el pie                   fuentes y advertencias: un tablero serio dice de dónde salen los datos
# ══════════════════════════════════════════════════════════════════════════════════════════════

with st.expander("🧵 Cómo dejar el traje fijo en todas las páginas (.streamlit/config.toml)"):
    st.code(f"""[theme]
base = "{'dark' if traje == '🌙 Noche' else 'light'}"
primaryColor = "{T['acento']}"
backgroundColor = "{T['fondo']}"
secondaryBackgroundColor = "{T['tarjeta']}"
textColor = "{T['texto']}"
font = "{T['letra']}"
""", language="toml")
st.html(f'<div style="margin-top:28px; padding-top:14px; border-top:1px solid {T["suave"]}44; color:{T["suave"]}; '
        f'font-size:.8rem">Incidentes simulados con fines de enseñanza (módulo 02) · Población INEC 2017 · '
        f'Mapa © CARTO, © OpenStreetMap · Geoanalítica aumentada con IA</div>')
