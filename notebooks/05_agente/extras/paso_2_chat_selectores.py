"""Paso 2 · Un chat con selectores: el agente ya elige la herramienta, pero los selectores mandan.

Cómo abrirlo:
    streamlit run notebooks/05_agente/extras/paso_2_chat_selectores.py

Qué es: un primer chat. A la izquierda siguen los selectores (zona, delito y lugares); lo elegido se
PEGA a cada pregunta como contexto. Claude lee la pregunta y el contexto, elige una de las 8
herramientas, la usa y escribe la respuesta con sus cifras.

Para qué sirve: ver que funciona… y ver su límite. Si el contexto dice «Pichincha» y la
pregunta dice «Esmeraldas», ¿a quién le hace caso? Con selectores, la conversación queda amarrada.
Por eso el paso 3 es solo conversación, con memoria de verdad.

La memoria aquí es corta: vive en la sesión del navegador (InMemorySaver). Se pierde al recargar.

Cómo leer el código:
    🗂️  encima de cada tabla que se carga: sus columnas y dos filas de verdad.
    🔧  cada función con un parámetro por línea y, al lado, para qué sirve.
"""

import uuid

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver         # memoria que vive solo en esta sesión

import motor
from pintar import ETIQUETAS, insignia_modelo, pintar

st.set_page_config(
    page_title="Paso 2 · Chat con selectores",                 # page_title: el nombre en la pestaña del navegador
    page_icon="🎛️",                                            # page_icon: el dibujito de la pestaña
    layout="wide",                                             # layout: "wide" usa todo el ancho
)
st.title("🎛️ Paso 2 · Un chat con selectores")
insignia_modelo()                                              # dice si hay Claude (con clave) o el modo de ensayo

# ── 1. LOS SELECTORES: lo que se pegará a cada pregunta ────────────────────────────────────────

# 🗂️ LAS PROVINCIAS: 25 filas. Columnas:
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
    st.markdown("## 🎛️ El contexto")
    provincia = st.selectbox(
        "Provincia",                                           # etiqueta: el texto que se ve encima
        nombres_provincias,                                    # opciones: lo que se puede elegir
        index=lugar_pichincha,                                 # index: cuál viene elegida al abrir (su lugar en la lista)
    )

# El código de la provincia elegida ("17" para Pichincha): con él se filtran los cantones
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

# Los tipos de delito de todo el país, del más frecuente al menos:
#     ['ROBO A PERSONAS', 'HURTO', 'ROBO DOMICILIOS', …]
opciones_delito = ["Todos"] + motor.tipos_de_delito()

# Los grupos de lugares que conoce el motor:
#     ['cajeros', 'colegios', 'upc', 'hospitales', 'mercados', 'centros comerciales', 'supermercados']
nombres_lugares = list(motor.LUGARES)

with st.sidebar:
    canton = st.selectbox(
        "Cantón",                                              # etiqueta
        opciones_canton,                                       # opciones
        index=lugar_canton,                                    # index: cuál viene elegido al abrir
    )
    delito = st.selectbox(
        "Tipo de delito",                                      # etiqueta
        opciones_delito,                                       # opciones
        format_func=str.capitalize,                            # format_func: cómo se MUESTRA cada opción («Robo a motos»)
    )
    lugares = st.multiselect(
        "Lugares de interés",                                  # etiqueta
        nombres_lugares,                                       # opciones
        default=["cajeros"],                                   # default: lo que viene elegido al abrir
    )

# El contexto: una línea de texto con lo elegido. Se pega ANTES de cada pregunta.
if lugares:
    texto_lugares = ", ".join(lugares)                         # ['cajeros', 'upc'] → "cajeros, upc"
else:
    texto_lugares = "ninguno"
contexto = (
    f"[Contexto de los selectores: provincia={provincia}; cantón={canton}; "
    f"tipo de delito={delito.lower()}; lugares de interés={texto_lugares}]"
)
# Así queda: [Contexto de los selectores: provincia=Pichincha; cantón=Quito; tipo de delito=todos; lugares de interés=cajeros]

with st.sidebar:
    st.markdown("**Se pega a cada pregunta:**")
    st.code(
        contexto,                                              # body: el texto que se muestra
        language="text",                                       # language: "text" = sin colores
        wrap_lines=True,                                       # wrap_lines: corta las líneas largas
    )

# ── 2. EL AGENTE: el mismo del paso 3, con una memoria que vive en esta sesión ─────────────────
#   session_state guarda cosas entre clic y clic. El agente se crea UNA sola vez (la primera).
if "agente_2" not in st.session_state:
    st.session_state["agente_2"] = motor.crear_agente(
        memoria=InMemorySaver(),                               # memoria: dónde recuerda la conversación (aquí, solo en esta sesión)
    )
    st.session_state["hilo_2"] = uuid.uuid4().hex[:8]          # un hilo = una conversación; un código al azar, como "a3f9c2e1"
    st.session_state["turnos_2"] = []                          # lo conversado, para volver a pintarlo en cada clic
agente = st.session_state["agente_2"]

# ── 3. LO YA CONVERSADO: pregunta, dibujo y respuesta ─────────────────────────────────────────
#   Cada turno es un diccionario:
#     {'pregunta': '¿Cuáles son las parroquias…?', 'recetas': [{'dibujo': 'coropletico', …}], 'respuesta': 'La más alta es…'}
for turno in st.session_state["turnos_2"]:
    st.chat_message("user").markdown(turno["pregunta"])
    with st.chat_message("assistant"):
        for receta in turno["recetas"]:
            pintar(receta)
        st.markdown(turno["respuesta"])

# ── 4. UNA PREGUNTA NUEVA: se arma con el contexto y el agente trabaja paso a paso ────────────

# Tres ideas de pregunta. La primera usa el primer lugar elegido.
if lugares:
    primer_lugar = lugares[0]
else:
    primer_lugar = "los cajeros"
sugerencias = [
    f"¿Qué tan cerca de {primer_lugar} ocurren los incidentes?",
    "¿Cuáles son las parroquias con la tasa más alta?",
    "¿Cómo cambia mes a mes?",
]


def usar_idea():
    """Cuando se toca una idea: se guarda como pregunta pendiente y la píldora se desmarca."""
    idea_tocada = st.session_state["ideas_2"]                  # el texto de la píldora que se tocó
    st.session_state["pendiente_2"] = idea_tocada              # queda esperando a ser preguntada
    st.session_state["ideas_2"] = None                         # la píldora vuelve a quedar sin marcar


st.pills(
    "Ideas",                                                   # etiqueta (escondida, ver abajo)
    sugerencias,                                               # opciones: las tres ideas
    key="ideas_2",                                             # key: el nombre con el que se guarda en session_state
    on_change=usar_idea,                                       # on_change: la función que se llama al tocar una
    label_visibility="collapsed",                              # label_visibility: no muestra la etiqueta
)

# La pregunta viene de la caja de chat… o de una idea tocada.
pregunta = st.chat_input("Pregúntele al tablero…")             # None mientras nadie escriba
if not pregunta:
    pregunta = st.session_state.pop("pendiente_2", None)       # pop: la saca de session_state (se usa UNA vez)

if pregunta:
    st.chat_message("user").markdown(pregunta)
    turno = {"pregunta": pregunta, "recetas": [], "respuesta": ""}
    pregunta_con_contexto = f"{contexto}\n\n{pregunta}"         # lo que de verdad recibe Claude

    with st.chat_message("assistant"):
        with st.status("Pensando…", expanded=True) as estado:  # una caja que muestra los pasos mientras trabaja
            try:
                # motor.conversar entrega lo que pasa, paso a paso. Cada evento es un diccionario:
                #   {'tipo': 'herramienta', 'nombre': 'tasas_por_zona', 'argumentos': {...}}  → decidió usar una
                #   {'tipo': 'resultado', 'nombre': …, 'texto': …, 'receta': {...}}         → la herramienta respondió
                #   {'tipo': 'respuesta', 'texto': 'La parroquia con…', 'tokens': 1234}      → la respuesta final
                eventos = motor.conversar(
                    agente,                                    # agente: el que responde
                    pregunta_con_contexto,                     # pregunta: el contexto + lo que escribió la persona
                    st.session_state["hilo_2"],                # hilo: en qué conversación va (para que recuerde)
                )
                for evento in eventos:
                    if evento["tipo"] == "herramienta":       # Claude decidió usar una herramienta: se anota
                        nombre = evento["nombre"]
                        etiqueta = ETIQUETAS.get(nombre, nombre)   # el nombre bonito; si no hay, el de siempre
                        estado.write(f"{etiqueta} · `{evento['argumentos']}`")
                    elif evento["tipo"] == "resultado":       # la herramienta respondió: se guarda su dibujo
                        if evento["receta"]:
                            turno["recetas"].append(evento["receta"])
                    elif evento["tipo"] == "respuesta":       # la respuesta final de Claude
                        turno["respuesta"] = evento["texto"]
                estado.update(
                    label="Listo",                             # label: el nuevo título de la caja
                    state="complete",                          # state: "complete" pone el visto verde
                    expanded=False,                            # expanded: se cierra para dejar ver la respuesta
                )
            except Exception as error:                         # noqa: BLE001 - se muestra y la página sigue
                estado.update(
                    label="No pude responder",                 # label
                    state="error",                             # state: "error" la pone en rojo
                )
                turno["respuesta"] = f"⚠️ {error}"
        for receta in turno["recetas"]:
            pintar(receta)
        st.markdown(turno["respuesta"])
    st.session_state["turnos_2"].append(turno)                 # se guarda para pintarlo en el próximo clic

st.info("👉 **El límite:** el contexto de los selectores viaja con cada pregunta. Pregunte por «Esmeraldas» con "
        "«Pichincha» elegido y mire qué pasa. En el paso 3 no hay selectores: la conversación es el contexto.")
