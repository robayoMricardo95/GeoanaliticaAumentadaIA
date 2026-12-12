"""Paso 1 · El panel: elegir las bases, la zona y el análisis con selectores (todavía sin IA).

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/05_agente/paso_1_panel.py

Qué es: el tablero «de siempre», pero armado sobre el MOTOR del agente (motor.py). A la izquierda,
el inventario de bases y la zona; en el centro, el mapa o el gráfico; a la derecha, el texto con las
cifras. Ese texto es EXACTAMENTE lo que leerá Claude en los pasos 2 y 3: aquí lo vemos nosotros.

La idea de la clase: cada análisis del panel es una HERRAMIENTA del agente. Aquí la elige una persona
con clics; en el paso 3, la elige Claude a partir de una pregunta en español.
"""

import pandas as pd
import streamlit as st

import motor                                                   # el «back»: datos, cálculos, dibujos y herramientas
from pintar import ETIQUETAS, pintar, usar                     # pintar un resultado y usar una herramienta

st.set_page_config(page_title="Paso 1 · El panel", page_icon="🧭", layout="wide")
st.title("🧭 Paso 1 · El panel con selectores")
st.caption("Cada análisis es una herramienta del agente. Aquí la elige usted; en el paso 3, la elige Claude.")

# ── 1. EL INVENTARIO: qué bases hay y cuáles usar ─────────────────────────────────────────────
#   Una tabla con cada base, qué tiene, dónde está (todo el país o solo Quito urbano) y sus filas.
#   Los lugares elegidos aquí son los que usan los análisis «cerca de» y «cruce».
with st.sidebar:
    st.markdown("## 📚 Inventario de bases")
    with st.expander("Ver todas las bases", expanded=False):
        st.dataframe(motor.inventario(), hide_index=True, width="stretch")
    lugares_a = st.multiselect("Lugares de interés (grupo A)", list(motor.LUGARES), default=["cajeros"])
    lugares_b = st.multiselect("Segundo grupo (B), para el cruce", list(motor.LUGARES), default=["colegios"])

# ── 2. LA ZONA Y EL DELITO: provincia → cantón (alfabéticos) y delito (por frecuencia) ────────
#   Por defecto Pichincha y Quito: cargar todo el país en cada clic sería lento.
    st.markdown("## 🧭 ¿Dónde y qué?")
    provincias = motor.limites("provincias").sort_values("nombre_visible", key=lambda s: s.map(motor.sin_tildes))
    provincia = st.selectbox("Provincia", provincias["nombre_visible"],
                             index=int((provincias["nombre_visible"] == "Pichincha").to_numpy().argmax()))
    codigo = provincias.loc[provincias["nombre_visible"] == provincia, "codigo_provincia"].iloc[0]
    cantones = motor.limites("cantones")
    cantones = cantones[cantones["codigo_provincia"] == codigo].sort_values("nombre_visible", key=lambda s: s.map(motor.sin_tildes))
    opciones = ["Todos"] + cantones["nombre_visible"].tolist()
    canton = st.selectbox("Cantón", opciones, index=opciones.index("Quito") if "Quito" in opciones else 0)
    delitos = motor.filtrar(codigo)["delito"].value_counts()
    delito = st.selectbox("Tipo de delito", ["Todos"] + delitos.index.tolist(), format_func=str.capitalize)

# ── 3. EL ANÁLISIS: cada opción es una herramienta del motor ──────────────────────────────────
ANALISIS = {
    "Tasas por zona": motor.tasas_por_zona,
    "Tendencia mes a mes": motor.tendencia_mensual,
    "Doce mapas, uno por mes": motor.mapas_por_mes,
    "Hexágonos y calor": motor.hexagonos_y_calor,
    "Calor que se mueve": motor.calor_por_mes,
    "Cerca de lugares": motor.incidentes_cerca_de,
    "Cruce de lugares (Quito urbano)": motor.cruce_de_lugares,
}
eleccion = st.segmented_control("¿Qué quiere analizar?", list(ANALISIS), default="Tasas por zona") or "Tasas por zona"
herramienta = ANALISIS[eleccion]

# Los parámetros de cada análisis: los mismos que el agente llenará solo en el paso 3
comun = {"tipo_delito": None if delito == "Todos" else delito}
c1, c2 = st.columns(2)
if eleccion in ("Tasas por zona", "Tendencia mes a mes", "Doce mapas, uno por mes"):
    nivel = c1.radio("Nivel", ["provincias", "cantones", "parroquias"], horizontal=True, index=2 if eleccion == "Tasas por zona" else 0)
    dentro = c2.toggle(f"Solo dentro de {provincia}", value=nivel != "provincias")
    argumentos = {"nivel": nivel, "provincia": provincia if dentro else None, **comun}
elif eleccion in ("Hexágonos y calor", "Calor que se mueve"):
    argumentos = {"provincia": provincia, "canton": None if canton == "Todos" else canton, **comun}
    if eleccion == "Hexágonos y calor":
        argumentos["lado_metros"] = c1.select_slider("Lado del hexágono (m)", [250, 500, 1000, 2000, 5000], value=500)
elif eleccion == "Cerca de lugares":
    argumentos = {"lugares_de_interes": lugares_a or ["cajeros"], "provincia": provincia,
                  "canton": None if canton == "Todos" else canton, "metros": c1.slider("Metros alrededor", 50, 1000, 300, 50), **comun}
else:
    argumentos = {"lugares_a": lugares_a or ["mercados"], "lugares_b": lugares_b or ["colegios"],
                  "metros": c1.slider("Metros alrededor", 50, 1000, 300, 50), **comun}
    c2.caption("El cruce se calcula en Quito urbano: ahí están los colegios, las UPC y los comercios de OpenStreetMap.")

# ── 4. EL RESULTADO: el dibujo al centro y, a la derecha, lo que leería Claude ────────────────
try:
    texto, receta = usar(herramienta, argumentos)
except ValueError as error:                                    # por ejemplo, un lugar que no existe en esa provincia
    st.warning(str(error))
    st.stop()

centro, derecha = st.columns([3, 2])
with centro:
    st.markdown(f"#### {ETIQUETAS[herramienta.name]}")
    pintar(receta, alto=560)
with derecha:
    st.markdown("#### 🧾 Lo que leería el agente")
    st.markdown(texto)
    with st.expander("🔧 La herramienta y sus parámetros"):
        st.code(f"{herramienta.name}({', '.join(f'{k}={v!r}' for k, v in argumentos.items())})", language="python", wrap_lines=True)
        st.caption(herramienta.description.split("\n\n")[0])
st.caption("Incidentes simulados de 2014 · población Censo 2022 (INEC) · lugares de OpenStreetMap (Quito urbano) y cajeros del módulo 03.")
