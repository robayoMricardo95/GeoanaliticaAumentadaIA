"""Portada del tablero del curso GeoIA con Python.

Es una página del menú que arma app/main.py. Ejecutar desde la carpeta del curso:

    streamlit run app/main.py
"""

import streamlit as st



st.title("GeoIA con Python")
st.caption("Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez")

st.markdown(
    """
Este tablero reúne lo que construimos en el curso. Cada módulo agrega una página: lo que se
aprende en el cuaderno se automatiza en el paquete `geoia`, se muestra aquí y, desde el
módulo 05, se podrá consultar con una pregunta en español a un agente de IA.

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
st.caption("Elija una provincia, véala con sus cantones o parroquias del INEC y revise si la "
           "capa está lista para usarse.")

st.page_link(
    "pages/02_operaciones.py",
    label="02 · Datos y operaciones espaciales",
    icon="🗺️",
)
st.caption("Cuente los incidentes simulados por zona, compare tasas por provincia y vea mapas "
           "de puntos, grupos y calor.")

st.page_link(
    "pages/03_tratamiento.py",
    label="03 · Tratamiento de datos",
    icon="🧹",
)
st.caption("Vea el semáforo de calidad de los cajeros y estandarice una dirección.")

st.subheader("Tablero")
st.page_link("pages/04_resumen.py", label="Resumen", icon="📊")
st.caption("Los números grandes de cada provincia: incidentes, tasa, delito más frecuente y "
           "cajeros en verde.")
st.page_link("pages/04_mapa.py", label="Mapa", icon="🗺️")
st.caption("Filtros en cadena provincia → cantón → parroquia, un clic en el mapa elige la "
           "parroquia y sus vistas quedan guardadas.")
st.page_link("pages/05_asistente.py", label="Asistente", icon="💬")
st.caption("El chat con el agente de IA (se activa en el módulo 05).")

st.divider()
st.caption("El chat con el agente de IA se activa en el módulo 05. Sin clave configurada, "
           "todo lo demás funciona.")
