"""Portada del tablero del curso GeoIA con Python.

Ejecutar desde la carpeta del curso:

    streamlit run app/Inicio.py
"""

import streamlit as st

st.set_page_config(page_title="GeoIA con Python", page_icon="🗺️", layout="wide")

st.title("GeoIA con Python")
st.caption("Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez")

st.markdown(
    """
Este tablero reúne lo que construimos en el curso. Cada módulo agrega una página: lo que se
aprende en el cuaderno se automatiza en el paquete `geoia`, se muestra aquí y, desde el
módulo 04, se podrá consultar con una pregunta en español a un agente de IA.

La pregunta de fondo es la misma que se hizo John Snow en 1854: **¿dónde?**
"""
)

st.info("Los datos marcados como *simulado* no son reales: se generan con una semilla fija "
        "para practicar sin exponer información de personas ni empresas.")

st.subheader("Módulos disponibles")
st.page_link(
    "pages/01_introduccion.py",
    label="01 · Introducción a la geoanalítica",
    icon="📍",
)
st.caption("Elija una provincia y compare el número de delitos simulados con su tasa por "
           "100 000 habitantes.")

st.divider()
st.caption("El chat con el agente de IA se activa en el módulo 04. Sin clave configurada, "
           "todo lo demás funciona.")
