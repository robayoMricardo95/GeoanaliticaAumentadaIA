"""Paso 2 · Un chat con selectores: el agente ya elige la herramienta, pero los selectores mandan.

Cómo abrirlo:
    streamlit run notebooks/05_agente/paso_2_chat_selectores.py

Qué es: un primer chat. A la izquierda siguen los selectores (zona, delito y lugares); lo elegido se
PEGA a cada pregunta como contexto. Claude lee la pregunta y el contexto, elige una de las 8
herramientas, la usa y escribe la respuesta con sus cifras.

Para qué sirve en clase: ver que funciona… y ver su límite. Si el contexto dice «Pichincha» y la
pregunta dice «Esmeraldas», ¿a quién le hace caso? Con selectores, la conversación queda amarrada.
Por eso el paso 3 es solo conversación, con memoria de verdad.

La memoria aquí es corta: vive en la sesión del navegador (InMemorySaver). Se pierde al recargar.
"""

import uuid

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver         # memoria que vive solo en esta sesión

import motor
from pintar import ETIQUETAS, insignia_modelo, pintar

st.set_page_config(page_title="Paso 2 · Chat con selectores", page_icon="🎛️", layout="wide")
st.title("🎛️ Paso 2 · Un chat con selectores")
insignia_modelo()

# ── 1. LOS SELECTORES: lo que se pegará a cada pregunta ────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ El contexto")
    provincias = sorted(motor.limites("provincias")["nombre_visible"], key=motor.sin_tildes)
    provincia = st.selectbox("Provincia", provincias, index=provincias.index("Pichincha"))
    cantones = motor.limites("cantones")
    cantones = sorted(cantones.loc[cantones["provincia"].map(motor.sin_tildes) == motor.sin_tildes(provincia),
                                   "nombre_visible"], key=motor.sin_tildes)
    canton = st.selectbox("Cantón", ["Todos"] + cantones, index=(cantones.index("Quito") + 1) if "Quito" in cantones else 0)
    delito = st.selectbox("Tipo de delito", ["Todos"] + motor.tipos_de_delito(), format_func=str.capitalize)
    lugares = st.multiselect("Lugares de interés", list(motor.LUGARES), default=["cajeros"])
    contexto = (f"[Contexto de los selectores: provincia={provincia}; cantón={canton}; "
                f"tipo de delito={delito.lower()}; lugares de interés={', '.join(lugares) or 'ninguno'}]")
    st.markdown("**Se pega a cada pregunta:**")
    st.code(contexto, language="text", wrap_lines=True)

# ── 2. EL AGENTE: el mismo del paso 3, con una memoria que vive en esta sesión ─────────────────
if "agente_2" not in st.session_state:
    st.session_state["agente_2"] = motor.crear_agente(memoria=InMemorySaver())
    st.session_state["hilo_2"] = uuid.uuid4().hex[:8]          # un hilo = una conversación
    st.session_state["turnos_2"] = []
agente = st.session_state["agente_2"]

# ── 3. LO YA CONVERSADO: pregunta, pasos del agente, dibujo y respuesta ───────────────────────
for turno in st.session_state["turnos_2"]:
    st.chat_message("user").markdown(turno["pregunta"])
    with st.chat_message("assistant"):
        for receta in turno["recetas"]:
            pintar(receta)
        st.markdown(turno["respuesta"])

# ── 4. UNA PREGUNTA NUEVA: se arma con el contexto y el agente trabaja paso a paso ────────────
sugerencias = [f"¿Qué tan cerca de {lugares[0] if lugares else 'los cajeros'} ocurren los incidentes?",
               "¿Cuáles son las parroquias con la tasa más alta?", "¿Cómo cambia mes a mes?"]


def usar_idea():
    """La idea tocada pasa a ser la pregunta UNA vez, y la píldora se desmarca."""
    st.session_state["pendiente_2"], st.session_state["ideas_2"] = st.session_state["ideas_2"], None


st.pills("Ideas", sugerencias, key="ideas_2", on_change=usar_idea, label_visibility="collapsed")
pregunta = st.chat_input("Pregúntele al tablero…") or st.session_state.pop("pendiente_2", None)
if pregunta:
    st.chat_message("user").markdown(pregunta)
    turno = {"pregunta": pregunta, "recetas": [], "respuesta": ""}
    with st.chat_message("assistant"):
        with st.status("Pensando…", expanded=True) as estado:
            try:
                for evento in motor.conversar(agente, f"{contexto}\n\n{pregunta}", st.session_state["hilo_2"]):
                    if evento["tipo"] == "herramienta":       # Claude decidió usar una herramienta
                        estado.write(f"{ETIQUETAS.get(evento['nombre'], evento['nombre'])} · `{evento['argumentos']}`")
                    elif evento["tipo"] == "resultado" and evento["receta"]:
                        turno["recetas"].append(evento["receta"])
                    elif evento["tipo"] == "respuesta":
                        turno["respuesta"] = evento["texto"]
                estado.update(label="Listo", state="complete", expanded=False)
            except Exception as error:                         # noqa: BLE001 - se muestra y la página sigue
                estado.update(label="No pude responder", state="error")
                turno["respuesta"] = f"⚠️ {error}"
        for receta in turno["recetas"]:
            pintar(receta)
        st.markdown(turno["respuesta"])
    st.session_state["turnos_2"].append(turno)

st.info("👉 **El límite:** el contexto de los selectores viaja con cada pregunta. Pregunte por «Esmeraldas» con "
        "«Pichincha» elegido y mire qué pasa. En el paso 3 no hay selectores: la conversación es el contexto.")
