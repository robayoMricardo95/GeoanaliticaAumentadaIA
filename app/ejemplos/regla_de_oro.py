"""Demostración de la regla de oro de Streamlit (módulo 04).

Cada vez que algo cambia, este archivo se vuelve a ejecutar de arriba abajo. Con
``usar_cache`` en el estado de la sesión, la lectura de la capa se guarda en memoria y las
ejecuciones siguientes son inmediatas. El cuaderno la ejecuta con AppTest.
"""

import time

import streamlit as st

from geoia import introduccion as gi

CAPA = st.session_state.get("capa", "parroquias")


def leer_sin_memoria(nivel):
    return gi._leer_limites.__wrapped__(nivel, False)  # lee el archivo cada vez


@st.cache_data(show_spinner=False)
def leer_con_memoria(nivel):
    return gi._leer_limites.__wrapped__(nivel, False)


# El contador sobrevive entre ejecuciones porque vive en el estado de la sesión.
st.session_state["ejecuciones"] = st.session_state.get("ejecuciones", 0) + 1

inicio = time.perf_counter()
capa = leer_con_memoria(CAPA) if st.session_state.get("usar_cache") else leer_sin_memoria(CAPA)
st.session_state["segundos"] = time.perf_counter() - inicio

st.write(f"Ejecución número {st.session_state['ejecuciones']}: {len(capa)} {CAPA} leídas en "
         f"{st.session_state['segundos']:.2f} s")
