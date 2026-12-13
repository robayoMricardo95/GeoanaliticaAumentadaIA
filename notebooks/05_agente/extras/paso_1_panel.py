"""Paso 1 · El panel: elegir las bases, la zona y el análisis con selectores (todavía sin IA).

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/05_agente/extras/paso_1_panel.py

Qué es: el tablero «de siempre», pero armado sobre el MOTOR del agente (motor.py). A la izquierda,
el inventario de bases y la zona; en el centro, el mapa o el gráfico; a la derecha, el texto con las
cifras. Ese texto es EXACTAMENTE lo que leerá Claude en los pasos 2 y 3: aquí lo vemos nosotros.

La idea de la clase: cada análisis del panel es una HERRAMIENTA del agente. Aquí la elige una persona
con clics; en el paso 3, la elige Claude a partir de una pregunta en español.

Cómo leer el código:
    🗂️  encima de cada tabla que se carga: sus columnas y dos filas de verdad.
    🔧  cada función con un parámetro por línea y, al lado, para qué sirve.
"""

import streamlit as st

import motor                                                   # el «back»: datos, cálculos, dibujos y herramientas
from pintar import ETIQUETAS, pintar, usar                     # pintar un resultado y usar una herramienta

st.set_page_config(
    page_title="Paso 1 · El panel",                            # page_title: el nombre en la pestaña del navegador
    page_icon="🧭",                                            # page_icon: el dibujito de la pestaña
    layout="wide",                                             # layout: "wide" usa todo el ancho de la pantalla
)
st.title("🧭 Paso 1 · El panel con selectores")
st.caption("Cada análisis es una herramienta del agente. Aquí la elige usted; en el paso 3, la elige Claude.")

# ── 1. EL INVENTARIO: qué bases hay y cuáles usar ─────────────────────────────────────────────
#   Una tabla con cada base, qué tiene, dónde está (todo el país o solo Quito urbano) y sus filas.
#   Los lugares elegidos aquí son los que usan los análisis «cerca de» y «cruce».

# 🗂️ EL INVENTARIO: 10 filas, una por base. Columnas:
#     base        qué tiene                                                  dónde         filas
#     incidentes  Incidentes simulados de 2014: punto, mes, hora, día y tipo  Todo el país  140479
#     población   Personas por parroquia, cantón y provincia (Censo 2022)     Todo el país  1042
inventario = motor.inventario()

# Los nombres de los grupos de lugares que conoce el motor:
#     ['cajeros', 'colegios', 'upc', 'hospitales', 'mercados', 'centros comerciales', 'supermercados']
nombres_lugares = list(motor.LUGARES)

with st.sidebar:
    st.markdown("## 📚 Inventario de bases")
    with st.expander("Ver todas las bases", expanded=False):  # expanded=False: viene cerrado al abrir
        st.dataframe(
            inventario,                                        # data: la tabla que se muestra
            hide_index=True,                                   # hide_index: no muestra la columna 0, 1, 2…
            width="stretch",                                   # width: "stretch" ocupa todo el ancho disponible
        )
    lugares_a = st.multiselect(
        "Lugares de interés (grupo A)",                        # etiqueta: el texto que se ve encima
        nombres_lugares,                                       # opciones: lo que se puede elegir
        default=["cajeros"],                                   # default: lo que viene elegido al abrir
    )
    lugares_b = st.multiselect(
        "Segundo grupo (B), para el cruce",                    # etiqueta
        nombres_lugares,                                       # opciones
        default=["colegios"],                                  # default
    )

# ── 2. LA ZONA Y EL DELITO: provincia → cantón (alfabéticos) y delito (por frecuencia) ────────
#   Por defecto Pichincha y Quito: cargar todo el país en cada clic sería lento.

# 🗂️ LAS PROVINCIAS: 25 filas. La tabla trae el nombre en mayúsculas y el «visible», con tildes:
#     codigo_provincia  provincia  nombre_visible  origen     geometry
#     "01"              AZUAY      Azuay           INEC 2012  MULTIPOLYGON (...)
#     "02"              BOLIVAR    Bolívar         INEC 2012  MULTIPOLYGON (...)
provincias = motor.limites("provincias")
provincias = provincias.sort_values(
    "nombre_visible",                                          # by: la columna que manda el orden
    key=lambda columna: columna.map(motor.sin_tildes),         # key: ordena sin tildes (si no, las letras con tilde se van al final)
)
nombres_provincias = provincias["nombre_visible"].tolist()     # ['Azuay', 'Bolívar', 'Cañar', …]
lugar_pichincha = nombres_provincias.index("Pichincha")        # en qué lugar de la lista está Pichincha

with st.sidebar:
    st.markdown("## 🧭 ¿Dónde y qué?")
    provincia = st.selectbox(
        "Provincia",                                           # etiqueta
        nombres_provincias,                                    # opciones
        index=lugar_pichincha,                                 # index: cuál viene elegida al abrir (su lugar en la lista)
    )

# El código de la provincia elegida ("17" para Pichincha): con él se filtran las otras tablas
fila_provincia = provincias[provincias["nombre_visible"] == provincia]
codigo = fila_provincia["codigo_provincia"].iloc[0]

# 🗂️ LOS CANTONES: 224 filas en todo el país. Columnas:
#     codigo_canton  canton     codigo_provincia  provincia  nombre_visible  origen     geometry
#     "0201"         GUARANDA   "02"              BOLIVAR    Guaranda        INEC 2012  MULTIPOLYGON (...)
#     "0202"         CHILLANES  "02"              BOLIVAR    Chillanes       INEC 2012  MULTIPOLYGON (...)
cantones = motor.limites("cantones")
cantones = cantones[cantones["codigo_provincia"] == codigo]   # solo los de la provincia elegida (por código)
cantones = cantones.sort_values(
    "nombre_visible",                                          # by
    key=lambda columna: columna.map(motor.sin_tildes),         # key: sin tildes, como las provincias
)
opciones_canton = ["Todos"] + cantones["nombre_visible"].tolist()   # ['Todos', 'Cayambe', 'Mejía', …, 'Quito', …]

# Quito viene elegido si la provincia lo tiene; si no, «Todos» (el lugar 0)
if "Quito" in opciones_canton:
    lugar_canton = opciones_canton.index("Quito")
else:
    lugar_canton = 0

# 🗂️ LOS INCIDENTES DE LA PROVINCIA (motor.filtrar): 38 131 filas para Pichincha. Columnas:
#     lon         lat        mes  dia  hora  delito        codigo_provincia  codigo_canton  codigo_parroquia
#     -78.549367  -0.355038  12   6    5.0   ROBO A MOTOS  "17"              "1701"         "170150"
#     -78.544768  -0.258476  8    4    1.0   ROBO A MOTOS  "17"              "1701"         "170150"
incidentes = motor.filtrar(codigo)
cuantos_por_delito = incidentes["delito"].value_counts()      # de más frecuente a menos: ROBO A PERSONAS, HURTO, …
opciones_delito = ["Todos"] + cuantos_por_delito.index.tolist()

with st.sidebar:
    canton = st.selectbox(
        "Cantón",                                              # etiqueta
        opciones_canton,                                       # opciones
        index=lugar_canton,                                    # index: cuál viene elegido al abrir
    )
    delito = st.selectbox(
        "Tipo de delito",                                      # etiqueta
        opciones_delito,                                       # opciones (las más frecuentes primero)
        format_func=str.capitalize,                            # format_func: cómo se MUESTRA cada opción («Robo a motos»)
    )

# ── 3. EL ANÁLISIS: cada opción es una herramienta del motor ──────────────────────────────────
#   Un diccionario: a la izquierda lo que ve la persona; a la derecha, la herramienta que se usa.
ANALISIS = {
    "Tasas por zona": motor.tasas_por_zona,
    "Tendencia mes a mes": motor.tendencia_mensual,
    "Doce mapas, uno por mes": motor.mapas_por_mes,
    "Hexágonos y calor": motor.hexagonos_y_calor,
    "Calor que se mueve": motor.calor_por_mes,
    "Cerca de lugares": motor.incidentes_cerca_de,
    "Cruce de lugares (Quito urbano)": motor.cruce_de_lugares,
}
eleccion = st.segmented_control(
    "¿Qué quiere analizar?",                                   # etiqueta
    list(ANALISIS),                                            # opciones: los nombres de la izquierda del diccionario
    default="Tasas por zona",                                  # default: la que viene elegida al abrir
)
if eleccion is None:                                           # si la persona vuelve a hacer clic, queda sin elección:
    eleccion = "Tasas por zona"                                # entonces se usa la primera
herramienta = ANALISIS[eleccion]

# Los parámetros de cada análisis: los mismos que el agente llenará solo en el paso 3.
# Se arman en un diccionario «argumentos», un paso a la vez.
if delito == "Todos":                                          # «Todos» para la persona = None para la herramienta
    tipo_delito = None
else:
    tipo_delito = delito

if canton == "Todos":                                          # igual con el cantón
    canton_elegido = None
else:
    canton_elegido = canton

c1, c2 = st.columns(2)                                         # dos columnas para los controles del análisis
argumentos = {}

if eleccion in ("Tasas por zona", "Tendencia mes a mes", "Doce mapas, uno por mes"):
    if eleccion == "Tasas por zona":                           # las tasas se ven mejor por parroquia (lugar 2)
        lugar_nivel = 2
    else:                                                      # la tendencia y los doce mapas, por provincia (lugar 0)
        lugar_nivel = 0
    nivel = c1.radio(
        "Nivel",                                               # etiqueta
        ["provincias", "cantones", "parroquias"],              # opciones
        horizontal=True,                                       # horizontal: las opciones en fila, no en columna
        index=lugar_nivel,                                     # index: cuál viene elegida al abrir
    )
    dentro = c2.toggle(
        f"Solo dentro de {provincia}",                         # etiqueta
        value=(nivel != "provincias"),                         # value: encendido si el nivel es cantones o parroquias
    )
    argumentos["nivel"] = nivel
    if dentro:
        argumentos["provincia"] = provincia
    else:
        argumentos["provincia"] = None                         # None = todo el país

elif eleccion in ("Hexágonos y calor", "Calor que se mueve"):
    argumentos["provincia"] = provincia
    argumentos["canton"] = canton_elegido
    if eleccion == "Hexágonos y calor":
        argumentos["lado_metros"] = c1.select_slider(
            "Lado del hexágono (m)",                           # etiqueta
            [250, 500, 1000, 2000, 5000],                      # opciones: solo estos valores
            value=500,                                         # value: el que viene elegido al abrir
        )

elif eleccion == "Cerca de lugares":
    if not lugares_a:                                          # si la persona vació el grupo A, se usan los cajeros
        lugares_a = ["cajeros"]
    argumentos["lugares_de_interes"] = lugares_a
    argumentos["provincia"] = provincia
    argumentos["canton"] = canton_elegido
    argumentos["metros"] = c1.slider(
        "Metros alrededor",                                    # etiqueta
        50,                                                    # min_value: lo menos
        1000,                                                  # max_value: lo más
        300,                                                   # value: con cuánto empieza
        50,                                                    # step: de cuánto en cuánto se mueve
    )

else:                                                          # «Cruce de lugares (Quito urbano)»
    if not lugares_a:
        lugares_a = ["mercados"]
    if not lugares_b:
        lugares_b = ["colegios"]
    argumentos["lugares_a"] = lugares_a
    argumentos["lugares_b"] = lugares_b
    argumentos["metros"] = c1.slider(
        "Metros alrededor",                                    # etiqueta
        50,                                                    # min_value
        1000,                                                  # max_value
        300,                                                   # value
        50,                                                    # step
    )
    c2.caption("El cruce se calcula en Quito urbano: ahí están los colegios, las UPC y los comercios de OpenStreetMap.")

argumentos["tipo_delito"] = tipo_delito                        # todos los análisis filtran por delito
# Ejemplo de cómo queda, con «Tasas por zona»:
#     {'nivel': 'parroquias', 'provincia': 'Pichincha', 'tipo_delito': None}

# ── 4. EL RESULTADO: el dibujo al centro y, a la derecha, lo que leería Claude ────────────────
#   usar() devuelve dos cosas: el TEXTO con las cifras y la RECETA del dibujo.
#     texto  → "Provincias del país · todos los delitos · 2014 … Tasa del conjunto: 829.3 por 100 000 …"
#     receta → {'dibujo': 'coropletico', 'parametros': {...}}
try:
    texto, receta = usar(herramienta, argumentos)
except ValueError as error:                                    # por ejemplo, un lugar que no existe en esa provincia
    st.warning(str(error))
    st.stop()

centro, derecha = st.columns([3, 2])                           # [3, 2]: el centro ocupa 3 partes; la derecha, 2
with centro:
    st.markdown(f"#### {ETIQUETAS[herramienta.name]}")
    pintar(
        receta,                                                # receta: qué dibujar y con qué datos
        alto=560,                                              # alto: la altura del mapa, en píxeles
    )
with derecha:
    st.markdown("#### 🧾 Lo que leería el agente")
    st.markdown(texto)
    with st.expander("🔧 La herramienta y sus parámetros"):
        # Se escribe la llamada tal como la haría el agente: tasas_por_zona(nivel='parroquias', …)
        partes = []
        for nombre, valor in argumentos.items():
            partes.append(f"{nombre}={valor!r}")               # !r pone comillas a los textos: 'Pichincha'
        llamada = f"{herramienta.name}({', '.join(partes)})"
        st.code(
            llamada,                                           # body: el texto que se muestra
            language="python",                                 # language: colores de Python
            wrap_lines=True,                                   # wrap_lines: corta las líneas largas
        )
        descripcion = herramienta.description                  # el texto que lee Claude para decidir cuándo usarla
        primer_parrafo = descripcion.split("\n\n")[0]
        st.caption(primer_parrafo)
st.caption("Incidentes simulados de 2014 · población Censo 2022 (INEC) · lugares de OpenStreetMap (Quito urbano) y cajeros del módulo 03.")
