"""Paso 3 · El chat del analista: solo conversación, con memoria, hilos y dibujos.

Cómo abrirlo:
    streamlit run notebooks/05_agente/extras/paso_3_chat.py

Qué es: no hay selectores. El usuario conversa («¿qué provincias tienen la tasa más alta?»,
«ahora en el tiempo», «hagámoslo por parroquias», «doble clic en Esmeraldas»…) y el agente decide,
en cada pregunta, qué herramienta usar y con qué parámetros. Lo que entiende de «ahora» o «ahí»
sale de la MEMORIA: la conversación completa se guarda en datos/generados/agente_05.sqlite.

Cómo está armado (front ↔ back):
    esta página (front)    muestra la conversación, los pasos y los dibujos; no calcula nada
    motor.conversar        le pasa la pregunta al agente y entrega lo que pasa, paso a paso
    motor.HERRAMIENTAS     las 8 herramientas (geoia por dentro)
    la memoria (SQLite)    un HILO por conversación: se puede volver a cualquiera desde la barra lateral

Sin clave: el agente de ensayo sigue el guion de la demostración (las 7 sugerencias, en orden).

Cómo leer el código:
    🗂️  encima de cada dato que se carga: cómo se ve, con un ejemplo de verdad.
    🔧  cada función con un parámetro por línea y, al lado, para qué sirve.
"""

import uuid

import streamlit as st

import motor
from pintar import ETIQUETAS, insignia_modelo, pintar

st.set_page_config(
    page_title="Paso 3 · El chat del analista",                # page_title: el nombre en la pestaña del navegador
    page_icon="🤖",                                            # page_icon: el dibujito de la pestaña
    layout="wide",                                             # layout: "wide" usa todo el ancho
)


# ── 1. EL AGENTE Y SU MEMORIA: se crean una sola vez para todo el servidor ────────────────────
#   cache_resource: la función corre UNA vez; los demás clics (y las demás personas) reciben lo mismo.
@st.cache_resource(show_spinner="Despertando al agente…")     # show_spinner: el aviso mientras se crea
def preparar():
    memoria = motor.abrir_memoria()                            # el archivo SQLite con todas las conversaciones
    agente = motor.crear_agente(
        memoria=memoria,                                       # memoria: dónde guarda lo conversado
    )
    return agente, memoria


agente, memoria = preparar()

# La conversación de esta pestaña: un código al azar como "a3f9c2e1". Se crea solo la primera vez.
if "hilo" not in st.session_state:
    st.session_state["hilo"] = uuid.uuid4().hex[:8]


def titulo_de(hilo: str) -> str:
    """El nombre de una conversación: su primera pregunta, cortada a 42 letras."""
    turnos = motor.historial(agente, hilo)                     # lo conversado en ese hilo (ver la sección 3)
    if not turnos:
        return "(vacía)"
    primera_pregunta = turnos[0]["pregunta"]
    return primera_pregunta[:42] + "…"


# ── 2. LA BARRA LATERAL: conversaciones guardadas, una nueva y la demostración ───────────────

# 🗂️ LOS HILOS GUARDADOS: una lista de códigos, del más nuevo al más viejo:
#     ['a3f9c2e1', '7b0d44fa', …]
guardados = motor.hilos_guardados(memoria)
guardados = guardados[:12]                                     # solo los 12 más nuevos

# 🗂️ LA DEMOSTRACIÓN: 7 preguntas en orden. Cada una: (pregunta, herramienta que usa, parámetros)
#     ('¿Qué provincias tienen la tasa de incidentes más alta?', 'tasas_por_zona', {'nivel': 'provincias', 'cuantas': 8})
#     ('Analicémoslo en el tiempo: construye un gráfico…',       'tendencia_mensual', {'nivel': 'provincias', 'cuantas': 5})
demostracion = motor.DEMOSTRACION

with st.sidebar:
    st.markdown("## 🧵 Conversaciones")
    if st.button(
        "➕ Nueva conversación",                                # etiqueta: el texto del botón
        width="stretch",                                       # width: "stretch" ocupa todo el ancho
    ):
        st.session_state["hilo"] = uuid.uuid4().hex[:8]        # un código nuevo = una conversación vacía
        st.rerun()                                             # rerun: vuelve a correr la página ya con el hilo nuevo

    for hilo in guardados:
        es_el_actual = (hilo == st.session_state["hilo"])
        if es_el_actual:                                       # el hilo abierto se marca con ▶️ y en color
            texto_boton = "▶️ " + titulo_de(hilo)
            tipo_boton = "primary"
        else:
            texto_boton = titulo_de(hilo)
            tipo_boton = "secondary"
        if st.button(
            texto_boton,                                       # etiqueta
            key=f"hilo_{hilo}",                                # key: un nombre único por botón (si no, Streamlit los confunde)
            width="stretch",                                   # width
            type=tipo_boton,                                   # type: "primary" en color, "secondary" gris
        ):
            st.session_state["hilo"] = hilo                    # se abre esa conversación
            st.rerun()

    st.markdown("## 🎬 La demostración")
    st.caption("Las preguntas de la clase, en orden. Cada una se apoya en la anterior.")
    numero = 0
    for paso_demo in demostracion:
        numero = numero + 1
        sugerencia = paso_demo[0]                              # solo la pregunta; la herramienta y los parámetros no se usan aquí
        if st.button(
            f"{numero}. {sugerencia}",                         # etiqueta
            key=f"demo_{numero}",                              # key: único por botón
            width="stretch",                                   # width
        ):
            st.session_state["pendiente"] = sugerencia         # queda esperando a ser preguntada (sección 4)

st.title("🤖 El analista: pregúntele al tablero")
insignia_modelo()                                              # dice si hay Claude (con clave) o el modo de ensayo
st.caption(f"Conversación `{st.session_state['hilo']}` · la memoria se guarda en datos/generados/agente_05.sqlite")


def mostrar_pasos(pasos) -> None:
    """Qué herramientas usó el agente y con qué parámetros (para revisar su razonamiento).

    pasos: una lista de (nombre, argumentos), por ejemplo
        [('tasas_por_zona', {'nivel': 'provincias', 'cuantas': 8})]
    """
    if not pasos:
        return
    if len(pasos) == 1:
        titulo = "🔧 Qué hizo el agente (1 paso)"
    else:
        titulo = f"🔧 Qué hizo el agente ({len(pasos)} pasos)"
    with st.expander(titulo):
        for nombre, argumentos in pasos:
            etiqueta = ETIQUETAS.get(nombre, nombre)           # el nombre bonito; si no hay, el de siempre
            st.markdown(f"**{etiqueta}** · `{nombre}`")
            st.json(
                argumentos,                                    # body: el diccionario de parámetros
                expanded=False,                                # expanded: viene cerrado
            )


# ── 3. LO YA CONVERSADO: se vuelve a pintar desde la memoria ───────────────────────────────────

# 🗂️ EL HISTORIAL DE UN HILO: una lista de turnos. Cada turno es un diccionario:
#     {'pregunta':  '¿Qué provincias tienen la tasa de incidentes más alta?',
#      'pasos':     [('tasas_por_zona', {'nivel': 'provincias', 'cuantas': 8})],
#      'recetas':   [{'dibujo': 'coropletico', 'parametros': {...}}],
#      'respuesta': 'Pichincha encabeza con …'}
turnos = motor.historial(agente, st.session_state["hilo"])
for turno in turnos:
    st.chat_message("user").markdown(turno["pregunta"])
    with st.chat_message("assistant"):
        mostrar_pasos(turno["pasos"])
        for receta in turno["recetas"]:
            pintar(receta)
        st.markdown(turno["respuesta"])

# ── 4. UNA PREGUNTA NUEVA: el agente trabaja y la página va mostrando cada paso ───────────────

# La pregunta viene de la caja de chat… o de un botón de la demostración.
pregunta = st.chat_input("Por ejemplo: ¿qué provincias tienen la tasa de incidentes más alta?")
if not pregunta:
    pregunta = st.session_state.pop("pendiente", None)         # pop: la saca de session_state (se usa UNA vez)

if pregunta:
    st.chat_message("user").markdown(pregunta)
    pasos = []                                                 # las herramientas que usa, en orden
    recetas = []                                               # los dibujos que salen
    respuesta = ""                                             # el texto final de Claude
    tokens = 0                                                 # cuánto texto leyó y escribió (lo que se paga)

    with st.chat_message("assistant"):
        with st.status("Pensando qué herramienta usar…", expanded=True) as estado:
            try:
                # motor.conversar entrega lo que pasa, paso a paso. Cada evento es un diccionario:
                #   {'tipo': 'herramienta', 'nombre': 'tasas_por_zona', 'argumentos': {...}}  → decidió usar una
                #   {'tipo': 'resultado', 'nombre': …, 'texto': …, 'receta': {...}}         → la herramienta respondió
                #   {'tipo': 'respuesta', 'texto': 'Pichincha encabeza…', 'tokens': 1234}    → la respuesta final
                eventos = motor.conversar(
                    agente,                                    # agente: el que responde
                    pregunta,                                  # pregunta: tal cual la escribió la persona
                    st.session_state["hilo"],                  # hilo: en qué conversación va (para que recuerde)
                )
                for evento in eventos:
                    if evento["tipo"] == "herramienta":       # Claude decidió usar una herramienta
                        nombre = evento["nombre"]
                        argumentos = evento["argumentos"]
                        pasos.append((nombre, argumentos))
                        etiqueta = ETIQUETAS.get(nombre, nombre)
                        estado.write(f"{etiqueta} · `{argumentos}`")
                        estado.update(label=f"Usando {nombre}…")
                    elif evento["tipo"] == "resultado":       # la herramienta respondió: se guarda su dibujo
                        if evento["receta"]:
                            recetas.append(evento["receta"])
                    elif evento["tipo"] == "respuesta":       # la respuesta final
                        respuesta = evento["texto"]
                        tokens = evento["tokens"]
                tokens_con_espacios = f"{tokens:,}".replace(",", " ")   # 12345 → "12 345"
                estado.update(
                    label=f"Listo · {len(pasos)} herramienta(s) · {tokens_con_espacios} tokens",   # label: el nuevo título
                    state="complete",                          # state: "complete" pone el visto verde
                    expanded=False,                            # expanded: se cierra para dejar ver la respuesta
                )
            except Exception as error:                         # noqa: BLE001 - la conversación no se pierde
                estado.update(
                    label="No pude responder",                 # label
                    state="error",                             # state: "error" la pone en rojo
                )
                respuesta = f"⚠️ {error}"
        mostrar_pasos(pasos)
        for receta in recetas:
            pintar(receta)
        st.markdown(respuesta)
