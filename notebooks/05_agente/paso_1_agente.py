"""Paso 1 · Mi primer agente: el cuaderno 05 en un tablero pequeño.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/05_agente/paso_1_agente.py

Qué es: un chat al que se le pregunta en secuencia («¿cuántos incidentes en Manabí?», «¿y en
Guayas?», «¿y solo hurtos?»). Por dentro está lo mismo del cuaderno, ordenado en seis partes:

    ①  la página y los datos             (cuaderno §2)
    ②  el modelo y el system prompt      (cuaderno §0 y §1)
    ③  las herramientas                  (cuaderno §4)
    ④  el grafo pensar ⇄ actuar          (cuaderno §5.5)
    ⑤  la memoria: un hilo por pestaña   (cuaderno §6)
    ⑥  el chat                           (lo único nuevo: Streamlit, como en el módulo 04)

Sin clave en el .env, la página lo dice y no se cae.
"""

import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

import geoia
from geoia import operaciones as go

load_dotenv(geoia.RAIZ / ".env")                               # la clave va en el .env, nunca en el código


# ══════════════════════════════════════════════════════════════════════════════════════════════
# ① LA PÁGINA Y LOS DATOS
# ══════════════════════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Paso 1 · Mi primer agente",                    # page_title: el texto de la pestaña
    page_icon="🤖",                                            # page_icon: el ícono de la pestaña
)
st.title("🤖 Mi primer agente")
st.caption("Pregunte en secuencia: «¿cuántos incidentes en Manabí?», «¿y en Guayas?», «¿y solo hurtos?»")


@st.cache_data(show_spinner="Leyendo los incidentes (solo la primera vez)…")
def leer_incidentes():
    return go.cargar_incidentes()


# 🗂️ LA TABLA DE INCIDENTES: 140 479 filas, una por incidente (simulados, 2014). Columnas que se usan:
#     hora   delito        provincia
#     05:00  ROBO A MOTOS  PICHINCHA
#     21:00  ROBO A MOTOS  LOS RIOS
incidentes = leer_incidentes()

if not os.environ.get("ANTHROPIC_API_KEY"):                    # sin clave: se avisa y no sigue
    st.info("Falta la clave de Claude en el .env. Vea notebooks/04_tablero/LEEME.md, sección 5 «Conectar la IA».")
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# ② EL MODELO Y EL SYSTEM PROMPT
# ══════════════════════════════════════════════════════════════════════════════════════════════
modelo = ChatAnthropic(
    model=os.environ["MODELO_ESPECIALISTA"],                   # model: qué Claude responde; sale del .env
    max_tokens=1000,                                           # max_tokens: el largo máximo de la respuesta
    thinking={"type": "disabled"},                             # thinking: que responda directo (si no, puede salir vacío)
)

SYSTEM = """Eres analista de seguridad ciudadana en Ecuador.
Respondes preguntas sobre los incidentes de 2014 (simulados).
Respondes en máximo tres frases, sin tecnicismos.
Usas solo las cifras que te dan las herramientas; si ninguna sirve, dices «no lo sé»."""
#   1 · rol   2 · tarea   3 · formato   4 · límites


# ══════════════════════════════════════════════════════════════════════════════════════════════
# ③ LAS HERRAMIENTAS: funciones comunes; el docstring es lo que lee el modelo
# ══════════════════════════════════════════════════════════════════════════════════════════════
@tool
def contar_incidentes(provincia: str, delito: str = "TODOS") -> int:
    """Cuenta los incidentes de 2014 de una provincia del Ecuador.

    provincia: cualquiera de las 24 provincias, en MAYÚSCULAS como en la tabla (ejemplos: PICHINCHA, MANABI, LOS RIOS, CAÑAR).
    delito: TODOS, o uno como HURTO, ROBO A PERSONAS, ROBO A MOTOS, ROBO DOMICILIOS.
    """
    filas = incidentes[incidentes["provincia"] == provincia]
    if delito != "TODOS":
        filas = filas[filas["delito"] == delito]
    return len(filas)


@tool
def hora_pico(provincia: str) -> str:
    """Dice a qué hora pasan más incidentes en una provincia del Ecuador.

    provincia: cualquiera de las 24 provincias, en MAYÚSCULAS como en la tabla (ejemplos: PICHINCHA, MANABI, LOS RIOS, CAÑAR).
    """
    filas = incidentes[incidentes["provincia"] == provincia]
    por_hora = filas["hora"].str[:2].value_counts()             # "19:30" → "19"; cuántos en cada hora
    hora = por_hora.index[0]                                    # la primera: la que más tiene
    cuantos = por_hora.iloc[0]
    return f"{hora}:00, con {cuantos} incidentes"


herramientas = [contar_incidentes, hora_pico]
modelo_con_herramientas = modelo.bind_tools(herramientas)       # el modelo ya sabe qué herramientas hay


# ══════════════════════════════════════════════════════════════════════════════════════════════
# ④ EL GRAFO: pensar ⇄ actuar (el mismo del cuaderno §5.5)
# ══════════════════════════════════════════════════════════════════════════════════════════════
def pensar(estado):
    mensajes = [SystemMessage(SYSTEM)] + estado["messages"]     # el system prompt va siempre primero
    respuesta = modelo_con_herramientas.invoke(mensajes)
    return {"messages": [respuesta]}                            # se AGREGA a la lista de mensajes


# ⑤ LA MEMORIA: cache_resource crea el agente UNA vez; así la memoria sobrevive a cada clic
@st.cache_resource
def crear_agente():
    grafo = StateGraph(MessagesState)                           # el estado: la lista de mensajes
    grafo.add_node("pensar", pensar)
    grafo.add_node("tools", ToolNode(herramientas))             # actuar: ejecuta las herramientas pedidas
    grafo.add_edge(START, "pensar")
    grafo.add_conditional_edges("pensar", tools_condition)      # ¿pidió herramientas? → "tools"; si no → fin
    grafo.add_edge("tools", "pensar")                           # después de actuar, vuelve a pensar
    return grafo.compile(
        checkpointer=InMemorySaver(),                           # checkpointer: guarda cada conversación
    )


agente = crear_agente()

if "hilo" not in st.session_state:                              # un hilo por pestaña: «a3f9c2e1»
    st.session_state["hilo"] = uuid.uuid4().hex[:8]
configuracion = {
    "configurable": {"thread_id": st.session_state["hilo"]},    # thread_id: qué conversación es
    "recursion_limit": 10,                                      # baranda: máximo 10 vueltas por pregunta
}


# ══════════════════════════════════════════════════════════════════════════════════════════════
# ⑥ EL CHAT: lo conversado sale de la memoria; cada pregunta nueva pasa por el grafo
# ══════════════════════════════════════════════════════════════════════════════════════════════
memoria = agente.get_state(configuracion).values                # lo que el agente recuerda de este hilo
for mensaje in memoria.get("messages", []):
    if mensaje.type == "human":
        st.chat_message("user").markdown(mensaje.text)
    elif mensaje.type == "ai" and mensaje.tool_calls:           # pensó y pidió herramientas: se muestra en gris
        for llamada in mensaje.tool_calls:
            st.caption(f"🔧 {llamada['name']} {llamada['args']}")
    elif mensaje.type == "ai":                                  # la respuesta final
        st.chat_message("assistant").markdown(mensaje.text)

pregunta = st.chat_input("Pregúntele a los incidentes…")
if pregunta:
    with st.spinner("Pensando y usando herramientas…"):
        agente.invoke({"messages": [HumanMessage(pregunta)]}, configuracion)
    st.rerun()                                                  # vuelve a pintar: la respuesta ya está en la memoria
