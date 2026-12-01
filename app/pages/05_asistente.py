"""Página Asistente del tablero. La deja lista el módulo 04 y la llena el módulo 05 (chat).

Todavía no consulta ningún modelo de lenguaje ni ningún servicio externo.
"""

import os

import streamlit as st

st.title("Asistente")
st.caption("Pregunte en español y reciba un texto, una tabla y un mapa")

st.info("💬 El chat se activa en el **módulo 05 · Agentes de IA para geoanalítica**.")

st.markdown(
    """
Aquí podrá escribir preguntas como estas, y el agente responderá usando **solo** las funciones
del curso (nunca inventa cifras):

- ¿Qué provincia tiene la tasa más alta de robos a personas?
- Muéstrame el mapa de calor de Pichincha.
- ¿Cuántos puntos tienen calidad baja en Guayas?
- Estandariza esta dirección: av. amazonas n36-152 y nnuu s/n
"""
)

hay_clave = bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())
if hay_clave:
    st.success("Hay una clave configurada: el chat estará listo en el módulo 05.")
else:
    st.warning(
        "Para usar el chat necesitará una clave de Claude. Copie `.env.ejemplo` como `.env` y "
        "complete `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR` y `MODELO_ESPECIALISTA`. El archivo "
        "`.env` nunca se sube al repositorio. Sin clave, todo lo demás del tablero funciona."
    )
