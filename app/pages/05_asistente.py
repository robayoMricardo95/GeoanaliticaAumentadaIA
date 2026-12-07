"""Página Asistente (módulo 05): el chat con el equipo de agentes del curso.

El coordinador reparte cada pregunta al especialista "datos y mapas", que responde solo con
las herramientas de geoia (constitución, reglas 17 a 22). Las conversaciones y la bitácora se
guardan en datos/generados/agente.sqlite. Sin clave, la página solo muestra cómo activarla.
"""

import threading

import streamlit as st
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
from streamlit_folium import st_folium

from geoia import agentes as ga
from geoia.tools import HERRAMIENTAS

st.title("Asistente")
st.caption("Pregunte en español: el agente responde solo con las funciones del curso, sin "
           "inventar cifras")

GUION = st.session_state.get("modelo_ensayo")      # solo para pruebas y demostraciones
RUTA = st.session_state.get("ruta_memoria") or str(ga.RUTA_MEMORIA)
POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}

if GUION is None and not ga.hay_clave():
    st.info("💬 El chat necesita una clave de Claude (es de cada participante).")
    st.warning(ga.AVISO_SIN_CLAVE + " El archivo `.env` nunca se sube al repositorio.")
    st.markdown(
        """
Cuando la tenga, podrá preguntar cosas como:

- ¿Qué provincia tiene la tasa más alta de robos a personas?
- Muéstrame el mapa de calor de Pichincha.
- ¿Cuántos puntos tienen calidad baja en Guayas?
- Estandariza esta dirección: av. amazonas n36-152 y nnuu s/n
"""
    )
    st.stop()


@st.cache_resource(show_spinner="Preparando el equipo de agentes…")
def equipo(ruta: str):
    return ga.crear_coordinador(checkpointer=ga.abrir_memoria(ruta))


def agente():
    if GUION is None:
        return equipo(RUTA)
    if "agente_ensayo" not in st.session_state:
        st.session_state["agente_ensayo"] = ga.crear_coordinador(
            ga.ModeloEnsayo.con_guion(GUION["coordinador"]),
            modelo_especialista=ga.ModeloEnsayo.con_guion(GUION["especialista"]),
            checkpointer=ga.abrir_memoria(RUTA))
    return st.session_state["agente_ensayo"]


def dibujar(artefactos, clave: str):
    for i, artefacto in enumerate(artefactos):
        if hasattr(artefacto, "get_root"):
            st_folium(artefacto, height=420, use_container_width=True, returned_objects=[],
                      key=f"{clave}_{i}")
        elif hasattr(artefacto, "columns"):
            st.dataframe(artefacto, hide_index=True, width="stretch")
        elif hasattr(artefacto, "savefig"):                 # gráficos (variograma, módulo 08)
            st.pyplot(artefacto)


def volver_a_ejecutar(llamadas) -> list:
    """Rehace los mapas de una respuesta guardada: las herramientas son de solo lectura."""
    artefactos = []
    for llamada in llamadas:
        herramienta = POR_NOMBRE.get(llamada["herramienta"])
        if herramienta is None:
            continue
        mensaje = herramienta.invoke({"type": "tool_call", "id": "redibujar",
                                      "name": herramienta.name, "args": llamada["parametros"]})
        if getattr(mensaje, "artifact", None) is not None:
            artefactos.append(mensaje.artifact)
    return artefactos


def mostrar_herramientas(llamadas, segundos=None, tokens=None):
    with st.expander("Herramientas usadas"):
        if not llamadas:
            st.write("Ninguna: la respuesta no necesitó datos.")
        for llamada in llamadas:
            quien = f" · especialista «{llamada['especialista']}»" if llamada.get("especialista") \
                else ""
            st.markdown(f"**{llamada['herramienta']}**{quien}")
            st.json({k: v for k, v in llamada["parametros"].items() if v is not None})
        if segundos is not None:
            st.caption(f"{segundos:.1f} s · {tokens} tokens")


st.session_state.setdefault("conversacion", ga.nueva_conversacion())

with st.sidebar:
    if st.button("➕ Nueva conversación", key="nueva"):
        st.session_state["conversacion"] = ga.nueva_conversacion()
        st.session_state.pop("ultima", None)
    anteriores = ga.listar_conversaciones(ruta=RUTA)
    titulos = dict(zip(anteriores["id"], anteriores["titulo"]))
    elegida = st.selectbox("Conversaciones anteriores", ["—", *titulos],
                           format_func=lambda c: "—" if c == "—" else titulos[c],
                           key="conversacion_elegida")
    if elegida != "—" and elegida != st.session_state.get("ultima_elegida"):
        st.session_state["conversacion"] = elegida
        st.session_state["ultima_elegida"] = elegida
        st.session_state.pop("ultima", None)
    if ga.hay_langsmith():
        st.caption("🔎 Las trazas se guardan en LangSmith.")

conversacion = st.session_state["conversacion"]
pestana_chat, pestana_historial = st.tabs(["Chat", "Historial"])

with pestana_chat:
    mensajes = ga.mensajes_de(agente(), conversacion)
    bitacora = ga.leer_bitacora(conversacion, n=200, ruta=RUTA)
    turnos = bitacora[bitacora["error"].isna()].iloc[::-1].reset_index(drop=True)
    ultima = st.session_state.get("ultima")
    numero = 0
    for indice, mensaje in enumerate(mensajes):
        with st.chat_message("user" if mensaje["rol"] == "usuario" else "assistant"):
            st.markdown(mensaje["texto"])
            if mensaje["rol"] != "asistente":
                continue
            fila = turnos.iloc[numero] if numero < len(turnos) else None
            numero += 1
            llamadas = fila["llamadas"] if fila is not None else []
            es_la_ultima = indice == len(mensajes) - 1 and ultima is not None
            if es_la_ultima:
                dibujar(ultima.artefactos, f"ultima_{conversacion}")
            elif llamadas and st.button("Volver a dibujar", key=f"redibujar_{indice}"):
                dibujar(volver_a_ejecutar(llamadas), f"redibujo_{indice}")
            mostrar_herramientas(llamadas, *(
                (fila["segundos"], int(fila["tokens_entrada"] + fila["tokens_salida"]))
                if fila is not None else (None, None)))

    pregunta = st.chat_input("Pregunte en español…", key="pregunta")
    if pregunta:
        with st.chat_message("user"):
            st.markdown(pregunta)
        with st.chat_message("assistant"):
            with st.status("Pensando…") as estado:
                contexto = get_script_run_ctx()

                def avanzar(texto):
                    # las herramientas corren en otro hilo: se le presta el contexto de la página
                    add_script_run_ctx(threading.current_thread(), contexto)
                    estado.update(label=texto)

                respuesta = ga.preguntar(agente(), pregunta, conversacion, al_avanzar=avanzar,
                                         ruta=RUTA)
                estado.update(label="Listo", state="error" if respuesta.error else "complete")
        if respuesta.error:
            st.error(respuesta.error)
        else:
            st.session_state["ultima"] = respuesta
            st.rerun()

with pestana_historial:
    historial = ga.leer_bitacora(n=100, ruta=RUTA)
    st.caption("Cada consulta: qué se preguntó, qué herramientas usó el agente, cuánto tardó y "
               "cuántos tokens gastó.")
    st.dataframe(historial.drop(columns=["llamadas", "conversacion"]), hide_index=True,
                 width="stretch")
