"""Pieza extra (versión completa) · La IA dentro del tablero: informe que se escribe solo, chat, personalidad y memoria.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/extras/ia_completa.py

Qué es: a la izquierda, el MAPA de la zona; al tocar una parroquia (o un cantón), todo se recalcula
para ella. El tablero le pasa a Claude una FICHA con las cifras que ya calculó y Claude escribe con
ellas: un informe que va apareciendo palabra por palabra, un chat que recuerda lo que se habló y un
«estilo» que el usuario elige (para quién escribe, con qué tono y de qué largo). Todo queda en la
base de datos: qué se preguntó, qué respondió, cuántos tokens costó y qué secuencia de análisis se
siguió, para repetirla en otra provincia con un clic.

Regla de la IA en el curso: Claude NO calcula. Recibe solo la ficha y la instrucción le prohíbe
usar otras cifras. Si se le pregunta algo que no está en la ficha, lo dice.

Sin clave en .env el tablero igual funciona: el informe y el chat muestran un texto SIMULADO
(marcado como tal) para ver cómo se comporta la página sin gastar.

CÓMO LEER ESTE ARCHIVO
    Cada BLOQUE es una parte de la página. Su encabezado dice qué es cada función (📖), qué mirar
    en la página (👀) y qué probar (✏️). Dentro, los sub-bloques (── 1.1 ──) dicen qué se arma en
    cada pedazo, y cada función nueva lleva al lado qué hace y sus parámetros principales.

Revisión con la lista de chequeo del curso:
    python notebooks/04_tablero/revisar.py notebooks/04_tablero/extras/ia_completa.py
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LOS DATOS, EL MAPA Y LA FICHA (lo único que verá Claude)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   el mapa           las parroquias del cantón (o los cantones de la provincia), pintadas por
#                     incidentes; al tocar una, la selección pasa a ser ESA zona (como en mapas_avanzados.py)
#   la ficha          un diccionario con las cifras YA calculadas por el tablero para la zona
#   json.dumps        la ficha convertida en texto para mandarla
#   por qué así       la IA escribe bien, pero puede inventar números; con la ficha no necesita
# 👀 Qué mirar: toque una parroquia: cambian los números de la derecha y la ficha. Abra «La ficha»:
#    eso, y nada más, es lo que sabrá Claude.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 0.1 · Las librerías ───────────────────────────────────────────────────────────────────────
import json                                                    # la ficha como texto
import math                                                    # el acercamiento según el tamaño de la zona
import os                                                      # el modelo, desde el .env
import sqlite3                                                 # la base de datos
import time                                                    # el texto simulado, palabra por palabra
import unicodedata                                             # ordenar sin tildes
import uuid                                                    # el código de la sesión
from datetime import datetime                                  # la hora de cada registro

import altair as alt                                           # el gráfico de las horas
import pandas as pd                                            # tablas
import pydeck as pdk                                           # el mapa que se toca
import streamlit as st                                         # el tablero
from dotenv import load_dotenv                                 # leer el .env

import geoia                                                   # dónde están el .env y la base
from geoia import introduccion as gi                           # provincias
from geoia import operaciones as go                            # incidentes
from geoia import tablero as gb                                # cantones, indicadores, ranking
from geoia import tratamiento as gt                            # cajeros y ¿hay clave?

# ── 0.2 · La página, la clave y las constantes ────────────────────────────────────────────────
st.set_page_config(page_title="Extra · IA en el tablero", page_icon="🤖", layout="wide")
load_dotenv(geoia.RAIZ / ".env")                               # load_dotenv(ruta): las claves del .env pasan al sistema, nunca al código
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


# ── 0.3 · Dos ayudas: ordenar sin tildes y escribir miles ─────────────────────────────────────
def en_orden_alfabetico(tabla, columna):
    sin_tildes = lambda serie: serie.map(                      # noqa: E731
        lambda texto: unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower())
    return tabla.sort_values(columna, key=sin_tildes).reset_index(drop=True)


def miles(numero):
    """34821 → '34 821': solo el número lleva espacio de miles (las comas del texto no se tocan)."""
    return f"{numero:,.0f}".replace(",", " ")


# ── 0.4 · Leer los datos con caché: incidentes, zonas, cifras y cajeros ───────────────────────
@st.cache_data(show_spinner="Leyendo los incidentes…")
def leer_incidentes():
    capa = go.cargar_incidentes()
    return pd.DataFrame({
        "lon": capa.geometry.x, "lat": capa.geometry.y,
        "mes": capa["fecha"].dt.month, "dia": capa["fecha"].dt.day_of_week,  # .dt.day_of_week: 0 = lunes … 6 = domingo
        "hora": pd.to_numeric(capa["hora"].str[:2], errors="coerce").astype("Int64"),
        "delito": capa["delito"], "parroquia": capa["parroquia"].str.title(),
        "codigo_provincia": capa["codigo_provincia"].astype(str), "codigo_canton": capa["codigo_canton"].astype(str),
        "codigo_parroquia": capa["codigo_parroquia"].astype(str)})


@st.cache_data
def leer_zonas(nivel):
    """Cantones o parroquias del INEC, con bordes livianos para el navegador."""
    return gi.cargar_limites(nivel, simplificado=True)


@st.cache_data
def leer_indicadores(provincia, canton, parroquia, delito):
    return gb.indicadores(provincia, canton, parroquia, tipo_delito=delito)   # tasa, puesto y cajeros de la zona


@st.cache_data
def leer_ranking(delito):
    return gb.ranking_tasas(tipo_delito=delito)                # todas las provincias con su tasa (para el país)


@st.cache_data(show_spinner="Leyendo los cajeros…")
def leer_cajeros():
    cajeros = gt.cargar_cajeros()
    abril = cajeros[cajeros["mes"] == "2020-04-01"]
    return pd.DataFrame({"semaforo": abril["semaforo"], "ubicacion": abril["ubicacion"].str.capitalize(),
                         "codigo_provincia": abril["codigo_provincia"].astype(str)})


# ── 0.5 · Recortar la selección y armar la ficha ──────────────────────────────────────────────
# filtrar(incidentes, codigo_provincia, canton, delito, zona_tocada): los incidentes que quedan
def filtrar(incidentes, codigo_provincia, canton, delito, zona_tocada=None):
    """Los incidentes de la selección: provincia, cantón, delito y (si se tocó) la zona del mapa."""
    seleccion = incidentes[incidentes["codigo_provincia"] == codigo_provincia]
    if canton:
        seleccion = seleccion[seleccion["codigo_canton"] == canton]
    if delito:
        seleccion = seleccion[seleccion["delito"] == delito]
    if zona_tocada:                                            # (columna, código) de lo tocado en el mapa
        seleccion = seleccion[seleccion[zona_tocada[0]] == zona_tocada[1]]
    return seleccion


# armar_ficha(seleccion, provincia, nombre_zona, canton, parroquia, delito): el diccionario que verá Claude
def armar_ficha(seleccion, provincia, nombre_zona, canton, parroquia, delito):
    """Las cifras de la selección, ya calculadas, con nombres que se entienden."""
    datos = leer_indicadores(provincia, canton, parroquia, delito)
    ranking = leer_ranking(delito)
    por_hora = seleccion.groupby("hora").size()
    return {
        "zona": nombre_zona, "provincia": provincia,
        "tipo_de_delito": delito.capitalize() if delito else "Todos", "periodo": "2014",
        "incidentes": int(len(seleccion)),
        "tasa_provincial_por_100000": datos["tasa"],
        "tasa_nacional_por_100000": round(float(ranking["incidentes"].sum() / ranking["poblacion"].sum() * 100_000), 1),
        "puesto_nacional": f"{datos['puesto']} de {datos['provincias_con_tasa']}" if datos["puesto"] else "sin dato",
        "incidentes_por_mes": {MESES[m - 1]: int(n) for m, n in seleccion.groupby("mes").size().items()},
        "dia_con_mas_incidentes": DIAS[int(seleccion["dia"].value_counts().idxmax())] if len(seleccion) else None,
        "hora_pico": f"{int(por_hora.idxmax()):02d}:00" if len(por_hora) else None,
        "porcentaje_de_noche": round(float(seleccion["hora"].isin(range(18, 24)).mean() * 100), 1),
        "delitos_mas_frecuentes": {k.capitalize(): int(v) for k, v in seleccion["delito"].value_counts().head(5).items()},
        "parroquias_con_mas_incidentes": {k: int(v) for k, v in seleccion["parroquia"].value_counts().head(5).items()},
        "porcentaje_cajeros_en_verde": datos["porcentaje_cajeros_verde"],
        "nota": "incidentes simulados con fines de enseñanza",
    }


# ── 0.6 · Los selectores en la barra lateral: provincia, cantón y delito ──────────────────────
incidentes = leer_incidentes()
provincias = en_orden_alfabetico(gi.listar_provincias(), "provincia")
st.session_state.setdefault("provincia", "Pichincha")
with st.sidebar:
    st.markdown("## 🧭 La selección")
    provincia = st.selectbox("Provincia", provincias["provincia"], key="provincia")
    cantones = en_orden_alfabetico(gb.opciones_cantones(provincia), "nombre")
    nombre_canton = st.selectbox("Cantón", ["Todos"] + cantones["nombre"].tolist())
    canton = None if nombre_canton == "Todos" else cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]
    codigo = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
    frecuencia = incidentes.loc[incidentes["codigo_provincia"] == codigo, "delito"].value_counts()
    # format_func=str.capitalize: se muestra «Robo a motos»; por dentro el valor sigue igual
    nombre_delito = st.selectbox("Tipo de delito", ["Todos"] + frecuencia.index.tolist(), format_func=str.capitalize)
    delito = None if nombre_delito == "Todos" else nombre_delito

st.title("🤖 Extra · La IA dentro del tablero")

# ── 0.7 · Las zonas del mapa: conteo y color (5 clases) ───────────────────────────────────────
nivel, columna = ("parroquias", "codigo_parroquia") if canton else ("cantones", "codigo_canton")
zonas = leer_zonas(nivel)
zonas = zonas[zonas["codigo_canton"] == canton] if canton else zonas[zonas["codigo_provincia"] == codigo]
de_la_seleccion = filtrar(incidentes, codigo, canton, delito)
zonas = zonas.assign(incidentes=zonas[columna].map(de_la_seleccion.groupby(columna).size()).fillna(0).astype(int))
clases = min(5, zonas["incidentes"].nunique())
zonas["clase"] = pd.qcut(zonas["incidentes"].rank(method="first"), clases, labels=False) if clases > 1 else 0
zonas["color"] = zonas["clase"].map(dict(enumerate([[255, 237, 160], [254, 178, 76], [253, 141, 60], [240, 59, 32], [189, 0, 38]])))
zonas["texto"] = zonas["nombre_visible"] + ": " + zonas["incidentes"].map(miles) + " incidentes"

# ── 0.8 · Lo que pasa al tocar una zona: la selección pasa a ser esa zona ─────────────────────
clave_mapa = f"mapa5_{codigo}_{canton}_{nombre_delito}"     # cambia con la selección: se olvida el clic
# st.session_state[clave_mapa]["selection"]["objects"]: lo que se tocó en el mapa, por id de capa
tocado = st.session_state.get(clave_mapa, {}).get("selection", {}).get("objects", {}).get("zonas", [])
zona_tocada, parroquia, nombre_zona = None, None, nombre_canton if canton else provincia
if tocado:                                                     # se tocó una zona: todo pasa a ser esa zona
    propiedades = tocado[0].get("properties", tocado[0])
    zona_tocada, nombre_zona = (columna, propiedades[columna]), propiedades["nombre_visible"]
    if canton:
        parroquia = propiedades[columna]
    else:                                                      # un cantón de la provincia
        canton = propiedades[columna]
seleccion = filtrar(incidentes, codigo, canton, delito, zona_tocada)
ficha = armar_ficha(seleccion, provincia, nombre_zona, canton, parroquia, delito)
ficha_en_texto = json.dumps(ficha, ensure_ascii=False, indent=1)   # json.dumps(…, ensure_ascii=False): con tildes; indent: en renglones

# ── 0.9 · Las capas del mapa y la cámara sobre lo elegido ─────────────────────────────────────
capas = [pdk.Layer("GeoJsonLayer", id="zonas", data=json.loads(zonas[[columna, "nombre_visible", "color", "texto", "geometry"]].to_json()),
                   get_fill_color="properties.color", opacity=0.6, get_line_color=[255, 255, 255], line_width_min_pixels=1,
                   pickable=True, auto_highlight=True)]
if tocado:                                                     # el borde de lo tocado y sus incidentes, prendidos
    forma = zonas.loc[zonas[columna] == zona_tocada[1], "geometry"]
    capas.append(pdk.Layer("GeoJsonLayer", id="borde", data=json.loads(forma.to_json()), filled=False,
                           get_line_color=[20, 33, 61], line_width_min_pixels=4))
    capas.append(pdk.Layer("ScatterplotLayer", id="puntos", data=seleccion.dropna(subset=["lon"]), get_position=["lon", "lat"],
                           get_fill_color=[20, 33, 61, 160], get_radius=20, radius_min_pixels=1.5))
# .total_bounds: el rectángulo que encierra todas las formas; más chico, más zoom
oeste, sur, este, norte = (zonas[zonas[columna] == zona_tocada[1]] if tocado else zonas).total_bounds
lado = max(este - oeste, norte - sur, 0.01)
vista = pdk.ViewState(longitude=(oeste + este) / 2, latitude=(sur + norte) / 2,
                      zoom=min(14, math.log2(360 / lado) - 0.7))

# ── 0.10 · El mapa a la izquierda; números, horas y delitos a la derecha ──────────────────────
col_mapa, col_ficha = st.columns([3, 2])                       # el mapa a la izquierda, los números a la derecha
with col_mapa:
    # pydeck_chart(…, on_select="rerun", selection_mode="single-object", key): tocar vuelve a ejecutar la página
    st.pydeck_chart(pdk.Deck(layers=capas, initial_view_state=vista, map_style="light", tooltip={"text": "{texto}"}),
                    on_select="rerun", selection_mode="single-object", key=clave_mapa, height=470)
    st.caption("🖱️ Toque una zona: los números, la ficha, el informe y el chat pasan a ser de esa zona. "
               "Tóquela de nuevo para volver.")
with col_ficha:
    st.markdown(f"##### 📍 {ficha['zona']} · {ficha['tipo_de_delito'].lower()}")
    a, b = st.columns(2)
    a.metric("Incidentes (simulados)", miles(ficha["incidentes"]), border=True)
    b.metric("De noche (18 a 24 h)", f"{ficha['porcentaje_de_noche']} %".replace(".", ","), border=True)
    horas = seleccion.groupby("hora").size().reindex(range(24), fill_value=0).rename_axis("hora").reset_index(name="incidentes")
    st.altair_chart(alt.Chart(horas, title=f"¿A qué hora? · pico a las {ficha['hora_pico']}").mark_bar(color="#14213d").encode(
        x=alt.X("hora:O", title=None), y=alt.Y("incidentes:Q", title=None), tooltip=["hora", "incidentes"]
    ).properties(height=150), width="stretch")
    delitos = pd.Series(ficha["delitos_mas_frecuentes"]).rename_axis("delito").reset_index(name="incidentes")
    st.dataframe(delitos, hide_index=True, width="stretch", column_config={
        "delito": "¿Qué pasa?", "incidentes": st.column_config.ProgressColumn(
            "Incidentes", format="%d", min_value=0, max_value=int(max(delitos["incidentes"].max(), 1)) if len(delitos) else 1)})
with st.expander("🧾 La ficha: lo único que ve Claude"):
    st.json(ficha)                                             # st.json(diccionario): lo muestra con sangría y colores


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · DOS CONEXIONES: Claude y la base de datos
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   anthropic.Anthropic()     el cliente de Claude; lee ANTHROPIC_API_KEY del sistema (del .env).
#                             La clave NUNCA se escribe en el código
#   MODELO_ESPECIALISTA       el modelo, también desde el .env (por ejemplo claude-haiku-5-5)
#   gt.hay_clave_ia()         ¿hay clave? Sin clave, el tablero sigue funcionando en modo simulado
#   la tabla «ia»             cada pregunta y cada respuesta, con su zona, su hora y sus tokens
#   token                     el pedacito de texto con que se cobra (≈ ¾ de palabra)
# 👀 Qué mirar: la etiqueta verde (con clave) o gris (simulado).
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 1.1 · ¿Hay clave? y el código de esta sesión ──────────────────────────────────────────────
BASE = geoia.DATOS_GENERADOS / "tablero_04.sqlite"
CON_CLAVE = gt.hay_clave_ia()
st.session_state.setdefault("sesion", uuid.uuid4().hex[:8])  # uuid4().hex[:8]: un código al azar de 8 letras


# ── 1.2 · La base: crear las tablas y anotar cada uso ─────────────────────────────────────────
# sqlite3.connect(ruta): abre (o crea) la base · CREATE TABLE IF NOT EXISTS: la tabla, solo la primera vez
def conectar():
    conexion = sqlite3.connect(BASE)
    conexion.execute("""CREATE TABLE IF NOT EXISTS ia (momento TEXT, sesion TEXT, tipo TEXT, zona TEXT,
                        pregunta TEXT, respuesta TEXT, tokens_entrada INTEGER, tokens_salida INTEGER, simulado INTEGER)""")
    conexion.execute("CREATE TABLE IF NOT EXISTS secuencias (nombre TEXT PRIMARY KEY, pasos TEXT, provincia TEXT, creada TEXT)")
    return conexion


def anotar(tipo, pregunta, respuesta, uso):
    """Guarda una pregunta y su respuesta en la tabla ia."""
    with conectar() as conexion:
        conexion.execute("INSERT INTO ia VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (   # cada ? recibe un valor, en orden
            datetime.now().isoformat(timespec="seconds"), st.session_state["sesion"], tipo, ficha["zona"],
            pregunta, respuesta, uso.get("entrada", 0), uso.get("salida", 0), int(not CON_CLAVE)))


# ── 1.3 · La etiqueta: conectado o simulado ───────────────────────────────────────────────────
# st.badge(texto, icon, color): una etiqueta pequeña de color
if CON_CLAVE:
    st.badge(f"Claude conectado · {os.environ['MODELO_ESPECIALISTA']}", icon="🟢", color="green")
else:
    st.badge("Sin clave en .env: modo simulado (no se gasta nada)", icon="⚪", color="gray")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · PERSONALIZAR LA IA: para quién escribe, con qué tono y de qué largo
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   la instrucción del sistema (system)   lo que Claude debe ser y hacer; va APARTE de la pregunta
#   piezas que elige el usuario           el lector, el tono, el largo y el formato
#   esfuerzo (effort)                     cuánto «piensa» antes de escribir: low es rápido y barato
#   las reglas fijas                      solo cifras de la ficha; si no está, decirlo; avisar
#                                         que los datos son simulados. Eso NO lo cambia el usuario
# 👀 Qué mirar: abra «La instrucción que recibe Claude» y cambie el lector: el texto cambia.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 2.1 · Las opciones: los cuatro lectores ───────────────────────────────────────────────────
LECTORES = {
    "👮 Jefe de policía": "un jefe de policía que decide patrullajes; quiere horas, lugares y una acción",
    "🏛️ Alcaldía": "una autoridad municipal; quiere prioridades, comparación con el país y presupuesto",
    "📰 Periodista": "un periodista; quiere una historia clara con el dato más llamativo primero",
    "🏘️ Vecino": "un vecino sin formación técnica; quiere saber qué pasa cerca y cómo cuidarse",
}
# ── 2.2 · Los selectores de la personalidad, en la barra lateral ──────────────────────────────
with st.sidebar:
    st.markdown("## 🎚️ La personalidad de la IA")
    lector = st.selectbox("¿Para quién escribe?", list(LECTORES))
    tono = st.segmented_control("Tono", ["Formal", "Cercano", "Directo"], default="Directo") or "Directo"
    palabras = st.slider("Largo del informe (palabras)", 80, 400, 180, step=20)   # (etiqueta, mínimo, máximo, valor, step)
    formato = st.radio("Formato", ["Viñetas", "Párrafos"], horizontal=True)   # st.radio: uno de pocos, a la vista
    esfuerzo = st.select_slider("Cuánto piensa antes de escribir", ["low", "medium", "high"], value="low")   # (etiqueta, opciones, value)

# ── 2.3 · Lo que pasa al elegir: se arma la instrucción (reglas fijas + piezas elegidas) ──────
REGLAS = ("Usa SOLO las cifras de la ficha; no inventes ninguna. Si algo no está en la ficha, di "
          "'Eso no está en los datos del tablero'. Recuerda que los incidentes son simulados. Escribe en español.")
instruccion = (f"Eres analista de seguridad ciudadana en Ecuador. Escribes para {LECTORES[lector]}. "
               f"Tono {tono.lower()}. Unas {palabras} palabras, en {formato.lower()}. " + REGLAS)
with st.expander("🧠 La instrucción que recibe Claude (system)"):
    st.code(instruccion, language="text", wrap_lines=True)    # wrap_lines=True: el texto largo baja de renglón


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · EL INFORME QUE SE ESCRIBE SOLO (streaming)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   streaming                    Claude manda el texto a pedacitos, mientras lo escribe: el usuario
#                                lee desde el primer segundo en lugar de esperar 15
#   cliente.messages.stream(…)   el pedido con streaming; flujo.text_stream entrega los pedacitos
#   una función con yield        un «generador»: entrega pedazos uno por uno
#   st.write_stream(generador)   los va pegando en la página, como una máquina de escribir
#   usage                        al final, cuántos tokens entraron y salieron (se anota en la base)
# 👀 Qué mirar: el texto aparece de a poco. Después, el informe queda guardado y se puede bajar.
# ══════════════════════════════════════════════════════════════════════════════════════════════


# ── 3.1 · La función que escribe: simulada o con Claude ───────────────────────────────────────
# escribir(sistema, mensajes, uso, simulado): entrega el texto a pedacitos con yield
#   sistema    la instrucción (system) · mensajes: la conversación [{"role", "content"}, …]
#   uso        un diccionario que al final queda con los tokens · simulado: el texto sin clave
def escribir(sistema, mensajes, uso, simulado=None):
    """Generador: entrega el texto de Claude a pedacitos (o un texto simulado si no hay clave)."""
    if not CON_CLAVE:                                          # sin clave: simular la máquina de escribir
        texto = simulado or (
            f"**(Simulado, sin clave)** En {ficha['zona']} hubo {miles(ficha['incidentes'])} incidentes en 2014. "
            f"El {ficha['porcentaje_de_noche']} % ocurrió de noche y la hora pico fue las {ficha['hora_pico']}. "
            f"El día más cargado fue el {ficha['dia_con_mas_incidentes']}. Con clave, aquí escribiría Claude "
            f"para «{lector}» en tono {tono.lower()}.")
        for palabra in texto.split(" "):
            time.sleep(0.03)
            yield palabra + " "
        uso.update(entrada=0, salida=0)
        return
    import anthropic                                           # la librería oficial (solo si hay clave)
    cliente = anthropic.Anthropic()                            # lee ANTHROPIC_API_KEY del sistema
    # messages.stream(model, max_tokens, output_config={"effort"}, system, messages): el pedido con streaming
    #   max_tokens = el tope de lo que puede escribir · effort = cuánto piensa (low, medium, high)
    with cliente.messages.stream(model=os.environ["MODELO_ESPECIALISTA"], max_tokens=4000,
                                 output_config={"effort": esfuerzo}, system=sistema, messages=mensajes) as flujo:
        yield from flujo.text_stream                           # cada pedacito de texto, apenas llega
        final = flujo.get_final_message()                      # el mensaje completo, con usage (tokens)
    uso.update(entrada=final.usage.input_tokens, salida=final.usage.output_tokens)


# ── 3.2 · El botón: pedir el informe, escribirlo en vivo y guardarlo ──────────────────────────
st.markdown("### 📝 El informe")
if st.button("✍️ Escribir el informe", type="primary"):
    uso = {}
    pedido = f"Ficha del tablero:\n{ficha_en_texto}\n\nEscribe el informe."
    # st.write_stream(generador): pega cada pedacito apenas llega y al final devuelve el texto completo
    informe = st.write_stream(escribir(instruccion, [{"role": "user", "content": pedido}], uso))
    anotar("informe", f"Informe para {lector}, tono {tono}", informe, uso)
    st.session_state["informe"] = (informe, uso)
elif "informe" in st.session_state:                            # queda visible aunque se toque otra cosa
    st.markdown(st.session_state["informe"][0])
# ── 3.3 · Lo que queda: los tokens y el botón para bajarlo ────────────────────────────────────
if "informe" in st.session_state:
    informe, uso = st.session_state["informe"]
    st.caption(f"Escrito por IA con la ficha · tokens: {uso.get('entrada', 0)} de entrada, {uso.get('salida', 0)} de salida · revise las cifras antes de enviarlo")
    st.download_button("⬇️ Bajar el informe (Markdown)", f"# Informe · {ficha['zona']}\n\n{informe}\n".encode("utf-8"),
                       file_name=f"informe_{ficha['zona']}.md", mime="text/markdown", on_click="ignore")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · EL CHAT QUE RECUERDA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.chat_input                  la caja de escribir, fija abajo
#   st.chat_message("user")        la burbuja de quien pregunta; "assistant" la de Claude
#   la memoria del chat            se le manda a Claude TODA la conversación cada vez: así entiende
#                                  «¿y en la noche?» después de «¿cuántos robos hubo?»
#   la ficha va en el system       una sola vez, junto con la personalidad
# 👀 Qué mirar: pregunte «¿cuál es la hora pico?» y después «¿y el día?»: entiende el contexto.
#    Pregunte algo que no está (por ejemplo, el clima): dice que no está en los datos.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 4.1 · La memoria: la conversación vive en session_state ───────────────────────────────────
st.markdown("### 💬 Pregúntele a los datos")
st.session_state.setdefault("chat", [])
if st.session_state.get("chat_zona") != ficha["zona"]:        # cambió la zona: conversación nueva
    st.session_state["chat"], st.session_state["chat_zona"] = [], ficha["zona"]
# ── 4.2 · Mostrar lo que ya se habló ──────────────────────────────────────────────────────────
for mensaje in st.session_state["chat"]:                       # st.chat_message(rol): la burbuja de cada mensaje
    st.chat_message(mensaje["role"]).markdown(mensaje["content"])
# ── 4.3 · Lo que pasa al preguntar: se manda TODA la conversación ─────────────────────────────
# st.chat_input(texto de ayuda): la caja de abajo; devuelve lo escrito (o None) · := guarda y pregunta a la vez
if pregunta := st.chat_input("Por ejemplo: ¿a qué hora conviene reforzar el patrullaje?"):
    st.chat_message("user").markdown(pregunta)
    st.session_state["chat"].append({"role": "user", "content": pregunta})
    sistema_chat = instruccion + " Responde en 3 frases como máximo.\n\nFicha del tablero:\n" + ficha_en_texto
    uso = {}
    with st.chat_message("assistant"):
        respuesta = st.write_stream(escribir(sistema_chat, st.session_state["chat"], uso))
    st.session_state["chat"].append({"role": "assistant", "content": respuesta})
    anotar("chat", pregunta, respuesta, uso)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · LA BITÁCORA DE LA IA: qué se preguntó, qué respondió y cuánto costó
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   pd.read_sql            leer la tabla ia como una tabla de pandas
#   para qué sirve         saber qué preguntan los usuarios (¿qué les preocupa?), reutilizar un
#                          buen informe, auditar lo que dijo la IA y controlar el gasto en tokens
#   ¿y Power BI?           un tablero comercial no guarda las preguntas ni las respuestas en una
#                          base propia que usted pueda consultar
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 5.1 · Leer la bitácora ────────────────────────────────────────────────────────────────────
st.markdown("### 🗂️ La bitácora de la IA")
with conectar() as conexion:
    registro = pd.read_sql("SELECT * FROM ia ORDER BY momento DESC", conexion)   # pd.read_sql(consulta, conexión): la tabla en pandas
# ── 5.2 · Tres números, la tabla y la descarga ────────────────────────────────────────────────
if registro.empty:
    st.caption("Todavía no hay preguntas ni informes.")
else:
    b1, b2, b3 = st.columns(3)
    b1.metric("Preguntas e informes", len(registro), border=True)
    b2.metric("Tokens usados", miles(registro["tokens_entrada"].sum() + registro["tokens_salida"].sum()), border=True)
    b3.metric("Zonas consultadas", registro["zona"].nunique(), border=True)
    st.dataframe(registro[["momento", "tipo", "zona", "pregunta", "respuesta", "tokens_salida", "simulado"]].head(20),
                 hide_index=True, width="stretch", height=240,
                 column_config={"respuesta": st.column_config.TextColumn("Respuesta", width="large")})   # TextColumn(width): columna de texto más ancha
    st.download_button("⬇️ Bajar toda la bitácora (CSV)", registro.to_csv(index=False).encode("utf-8"),
                       file_name="bitacora_ia.csv", mime="text/csv", on_click="ignore")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · LAS SECUENCIAS DE ANÁLISIS: grabar unos pasos y repetirlos en otra provincia
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   una secuencia       una LISTA DE PASOS con nombre: filtrar, analizar cajeros, delitos más
#                       frecuentes, contar en la zona y contar la historia
#   PASOS               un diccionario: nombre del paso → función que lo hace para una provincia
#   grabar              cada clic agrega un paso; «Guardar» la escribe en la tabla secuencias
#   repetir             se elige la secuencia y OTRA provincia: los mismos pasos, otros datos
#   el límite           aquí los pasos son fijos y los elige una persona. Que la IA elija sola
#                       qué herramienta usar (buffers, hexágonos, pertenencia) es el módulo 05
# 👀 Qué mirar: grabe los 5 pasos con Pichincha, guárdela y repítala con Guayas.
# ══════════════════════════════════════════════════════════════════════════════════════════════


# ── 6.1 · Los cinco pasos: cada uno recibe la provincia y anota en «resultados» ───────────────
# paso_…(prov, resultados): hace su parte para la provincia, guarda lo suyo en resultados y devuelve una línea
def paso_filtrar(prov, resultados):
    codigo_p = provincias.loc[provincias["provincia"] == prov, "codigo_provincia"].iloc[0]
    f = armar_ficha(filtrar(incidentes, codigo_p, None, None), prov, prov, None, None, None)
    resultados["provincia"] = prov
    return (f"📍 **{prov}**: {miles(f['incidentes'])} incidentes, tasa {miles(f['tasa_provincial_por_100000'] or 0)} "
            f"por 100 000 (país: {miles(f['tasa_nacional_por_100000'])}).")


def paso_cajeros(prov, resultados):
    codigo_p = provincias.loc[provincias["provincia"] == prov, "codigo_provincia"].iloc[0]
    cajeros = leer_cajeros()
    cajeros = cajeros[cajeros["codigo_provincia"] == codigo_p]
    semaforo = cajeros["semaforo"].value_counts(normalize=True).mul(100).round(0)
    resultados["cajeros_por_semaforo_%"] = semaforo.to_dict()
    return f"🏧 {len(cajeros)} cajeros · " + " · ".join(f"{c} {p:.0f} %" for c, p in semaforo.items())


def paso_delitos(prov, resultados):
    codigo_p = provincias.loc[provincias["provincia"] == prov, "codigo_provincia"].iloc[0]
    f = armar_ficha(filtrar(incidentes, codigo_p, None, None), prov, prov, None, None, None)
    resultados["delitos_mas_frecuentes"] = f["delitos_mas_frecuentes"]
    return "🔎 " + " · ".join(f"{d} ({miles(n)})" for d, n in list(f["delitos_mas_frecuentes"].items())[:3])


def paso_contar(prov, resultados):
    codigo_p = provincias.loc[provincias["provincia"] == prov, "codigo_provincia"].iloc[0]
    cajeros = leer_cajeros()
    ubicacion = cajeros.loc[cajeros["codigo_provincia"] == codigo_p, "ubicacion"].value_counts()
    poblacion = leer_ranking(None).set_index("provincia")["poblacion"].get(prov)
    resultados["conteo"] = {"cajeros_en_agencia (oficinas)": int(ubicacion.get("Agencia", 0)),
                            "cajeros_en_isla": int(ubicacion.get("Isla", 0)),
                            "personas_INEC_2017": None if pd.isna(poblacion) else int(poblacion)}
    return "🧮 " + " · ".join(f"{k}: {miles(v)}" if v is not None else f"{k}: sin dato" for k, v in resultados["conteo"].items())


def paso_historia(prov, resultados):
    uso = {}
    pedido = f"Resultados de los pasos anteriores:\n{json.dumps(resultados, ensure_ascii=False)}\n\nCuenta la historia hasta aquí."
    sistema = instruccion.replace("la ficha", "los resultados")
    delitos = ", ".join(list(resultados.get("delitos_mas_frecuentes", {}))[:2]) or "sin dato"
    simulado = (f"**(Simulado, sin clave)** En {prov} los delitos más frecuentes son {delitos.lower()}. "
                f"Con clave, Claude contaría aquí la historia con todos los resultados de la secuencia.")
    texto = "".join(escribir(sistema, [{"role": "user", "content": pedido}], uso, simulado))
    anotar("historia", f"Secuencia en {prov}", texto, uso)
    return "📖 " + texto


# ── 6.2 · El diccionario de pasos: nombre → función ───────────────────────────────────────────
PASOS = {"Filtrar la provincia": paso_filtrar, "Analizar los cajeros": paso_cajeros,
         "Delitos más frecuentes": paso_delitos, "Contar en la zona": paso_contar, "Contar la historia": paso_historia}

# ── 6.3 · Grabar: un botón por paso ───────────────────────────────────────────────────────────
st.markdown("### 🔁 Secuencias de análisis")
st.markdown(f"**Grabar** con {provincia}: toque los pasos en el orden en que los haría a mano")
st.session_state.setdefault("pasos", [])
botones = st.columns(len(PASOS))
for columna, nombre_paso in zip(botones, PASOS):
    if columna.button(nombre_paso, key=f"agregar_{nombre_paso}", width="stretch"):
        st.session_state["pasos"].append(nombre_paso)
# ── 6.4 · Guardar la secuencia o empezar de nuevo ─────────────────────────────────────────────
s1, s2 = st.columns(2)
with s1, st.container(border=True):                            # st.container(border=True): una caja con borde
    st.markdown("**La secuencia grabada**")
    st.write(" → ".join(f"`{p}`" for p in st.session_state["pasos"]) or "_Toque los pasos en orden._")
    nombre_secuencia = st.text_input("Nombre de la secuencia", placeholder="Cajeros y delitos")
    g1, g2 = st.columns(2)
    if g1.button("💾 Guardar", disabled=not (nombre_secuencia and st.session_state["pasos"])):
        with conectar() as conexion:
            # INSERT OR REPLACE: si ya hay una secuencia con ese nombre, la reemplaza
            conexion.execute("INSERT OR REPLACE INTO secuencias VALUES (?, ?, ?, ?)", (
                nombre_secuencia, json.dumps(st.session_state["pasos"], ensure_ascii=False), provincia,
                datetime.now().isoformat(timespec="seconds")))
        st.toast(f"Secuencia «{nombre_secuencia}» guardada", icon="💾")
    if g2.button("🧹 Empezar de nuevo"):
        st.session_state["pasos"] = []
        st.rerun()
# ── 6.5 · Repetir: la secuencia elegida, en otra provincia ────────────────────────────────────
with s2, st.container(border=True):
    st.markdown("**Repetir en otra provincia**")
    with conectar() as conexion:
        secuencias = pd.read_sql("SELECT * FROM secuencias ORDER BY creada DESC", conexion)
    if secuencias.empty:
        st.caption("Guarde una secuencia a la izquierda.")
    else:
        elegida = st.selectbox("Secuencia", secuencias["nombre"])
        otra = st.selectbox("¿Dónde repetirla?", provincias["provincia"], index=int(provincias.index[provincias["provincia"] == "Guayas"][0]))
        if st.button("▶️ Repetir", type="primary"):
            pasos = json.loads(secuencias.set_index("nombre").loc[elegida, "pasos"])
            resultados = {}
            for nombre_paso in pasos:
                # st.status(título, expanded): una caja que muestra «trabajando…» y luego ✔ con update(state="complete")
                with st.status(nombre_paso, expanded=True) as estado:
                    st.markdown(PASOS[nombre_paso](otra, resultados))
                    estado.update(state="complete")
