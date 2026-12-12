"""Paso 3 · El chat del analista: solo conversación, con memoria, hilos y dibujos.

Cómo abrirlo:
    streamlit run notebooks/05_agente/paso_3_chat.py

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
"""

import uuid

import streamlit as st

import motor
from pintar import ETIQUETAS, insignia_modelo, pintar

st.set_page_config(page_title="Paso 3 · El chat del analista", page_icon="🤖", layout="wide")


# ── 1. EL AGENTE Y SU MEMORIA: se crean una sola vez para todo el servidor ────────────────────
@st.cache_resource(show_spinner="Despertando al agente…")
def preparar():
    memoria = motor.abrir_memoria()                            # el archivo SQLite con todas las conversaciones
    return motor.crear_agente(memoria=memoria), memoria


agente, memoria = preparar()
st.session_state.setdefault("hilo", uuid.uuid4().hex[:8])     # la conversación de esta pestaña


def titulo_de(hilo: str) -> str:
    """El nombre de una conversación: su primera pregunta (cortada)."""
    turnos = motor.historial(agente, hilo)
    return (turnos[0]["pregunta"][:42] + "…") if turnos else "(vacía)"


# ── 2. LA BARRA LATERAL: conversaciones guardadas, una nueva y la demostración ───────────────
with st.sidebar:
    st.markdown("## 🧵 Conversaciones")
    if st.button("➕ Nueva conversación", width="stretch"):
        st.session_state["hilo"] = uuid.uuid4().hex[:8]
        st.rerun()
    guardados = motor.hilos_guardados(memoria)[:12]
    for hilo in guardados:
        actual = hilo == st.session_state["hilo"]
        if st.button(("▶️ " if actual else "") + titulo_de(hilo), key=f"hilo_{hilo}", width="stretch",
                     type="primary" if actual else "secondary"):
            st.session_state["hilo"] = hilo
            st.rerun()
    st.markdown("## 🎬 La demostración")
    st.caption("Las preguntas de la clase, en orden. Cada una se apoya en la anterior.")
    for numero, (sugerencia, _, _) in enumerate(motor.DEMOSTRACION, start=1):
        if st.button(f"{numero}. {sugerencia}", key=f"demo_{numero}", width="stretch"):
            st.session_state["pendiente"] = sugerencia

st.title("🤖 El analista: pregúntele al tablero")
insignia_modelo()
st.caption(f"Conversación `{st.session_state['hilo']}` · la memoria se guarda en datos/generados/agente_05.sqlite")


def mostrar_pasos(pasos) -> None:
    """Qué herramientas usó el agente y con qué parámetros (para revisar su razonamiento)."""
    if pasos:
        with st.expander(f"🔧 Qué hizo el agente ({len(pasos)} paso{'s' if len(pasos) > 1 else ''})"):
            for nombre, argumentos in pasos:
                st.markdown(f"**{ETIQUETAS.get(nombre, nombre)}** · `{nombre}`")
                st.json(argumentos, expanded=False)


# ── 3. LO YA CONVERSADO: se vuelve a pintar desde la memoria ───────────────────────────────────
for turno in motor.historial(agente, st.session_state["hilo"]):
    st.chat_message("user").markdown(turno["pregunta"])
    with st.chat_message("assistant"):
        mostrar_pasos(turno["pasos"])
        for receta in turno["recetas"]:
            pintar(receta)
        st.markdown(turno["respuesta"])

# ── 4. UNA PREGUNTA NUEVA: el agente trabaja y la página va mostrando cada paso ───────────────
pregunta = st.chat_input("Por ejemplo: ¿qué provincias tienen la tasa de incidentes más alta?") \
    or st.session_state.pop("pendiente", None)
if pregunta:
    st.chat_message("user").markdown(pregunta)
    pasos, recetas, respuesta, tokens = [], [], "", 0
    with st.chat_message("assistant"):
        with st.status("Pensando qué herramienta usar…", expanded=True) as estado:
            try:
                for evento in motor.conversar(agente, pregunta, st.session_state["hilo"]):
                    if evento["tipo"] == "herramienta":
                        pasos.append((evento["nombre"], evento["argumentos"]))
                        estado.write(f"{ETIQUETAS.get(evento['nombre'], evento['nombre'])} · `{evento['argumentos']}`")
                        estado.update(label=f"Usando {evento['nombre']}…")
                    elif evento["tipo"] == "resultado" and evento["receta"]:
                        recetas.append(evento["receta"])
                    elif evento["tipo"] == "respuesta":
                        respuesta, tokens = evento["texto"], evento["tokens"]
                estado.update(label=f"Listo · {len(pasos)} herramienta(s) · {tokens:,} tokens".replace(",", " "),
                              state="complete", expanded=False)
            except Exception as error:                         # noqa: BLE001 - la conversación no se pierde
                estado.update(label="No pude responder", state="error")
                respuesta = f"⚠️ {error}"
        mostrar_pasos(pasos)
        for receta in recetas:
            pintar(receta)
        st.markdown(respuesta)
