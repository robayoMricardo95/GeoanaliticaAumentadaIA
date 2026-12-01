"""Página MALA a propósito (módulo 04): así se ve lo que a veces genera una IA sin revisión.

Funciona, pero rompe cinco puntos de la lista de chequeo. El cuaderno la revisa con
``gb.revisar_pagina`` para que se vea cada error. La "clave" de abajo es FALSA: solo imita el
formato para que la revisión la detecte.
"""

import geopandas as gpd
import streamlit as st

from geoia import CARPETA_INEC

API_KEY = "sk-ant-EJEMPLOFALSO123"  # ✘ punto 5: nunca escriba una clave en el código

st.title("Colegios cerca de cada provincia (página mala)")

# ✘ punto 1 y punto 2: lee el archivo por su cuenta y sin @st.cache_data
provincias = gpd.read_file(CARPETA_INEC / "nxprovincias.shp")

# ✘ punto 3: convierte el código DPA en número
provincias["codigo"] = provincias["DPA_PROVIN"].astype(int)
codigo_provincia = provincias["codigo"]
pichincha = provincias[codigo_provincia == 17]

# ✘ punto 4: mide en metros dentro de la página, en lugar de usar geoia
zona = pichincha.to_crs(32717).buffer(500)

st.write(f"Pichincha con un borde de 500 m: {zona.area.sum() / 1e6:,.0f} km²")
