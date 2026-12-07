"""Concurso del curso "Geoanalítica aumentada con IA".

Uso (desde la carpeta del curso):

    streamlit run concurso/app.py

Tres páginas: Participar (celular de cada participante), Presentador (proyector, con clave) y
Resultados (ranking e histórico, con clave). Las preguntas están en concurso/preguntas/*.json.
"""

import streamlit as st

import estilo

st.set_page_config(page_title="Concurso · Geoanalítica aumentada con IA", page_icon="🏆",
                   layout="wide")
estilo.aplicar()

pagina = st.navigation(
    [st.Page("paginas/participar.py", title="Participar", icon="🙋", default=True),
     st.Page("paginas/presentador.py", title="Presentador", icon="🎤"),
     st.Page("paginas/resultados.py", title="Resultados", icon="📊")],
    position="top",
)
pagina.run()
