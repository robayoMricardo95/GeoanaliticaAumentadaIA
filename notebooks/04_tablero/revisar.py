"""La lista de chequeo del curso: seis preguntas antes de mostrarle una página al jefe.

Cómo usarla (en la terminal, desde la carpeta del curso):
    python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_6_tablero_ia.py

Sirve para cualquier página de Streamlit, la haya escrito usted o la IA. Abre la página sin
navegador (con AppTest), cambia de provincia y revisa el código. Cada fila dice ✔ o ✘ y, si falla,
cómo arreglarlo.
"""

import sys                                        # leer lo que se escribió después del nombre del archivo
import warnings                                   # apagar avisos técnicos que confunden

warnings.filterwarnings("ignore")                 # sin avisos técnicos

import pandas as pd                               # noqa: E402 · para mostrar la tabla completa

from geoia import tablero as gb                   # noqa: E402 · la lista de chequeo del curso

if len(sys.argv) != 2:                            # hay que decir qué página revisar
    print(__doc__)                                # si no, mostrar cómo se usa
    sys.exit(1)                                   # y terminar

pd.set_option("display.max_colwidth", 120)        # mostrar el texto de cada fila completo
pd.set_option("display.width", 200)               # usar todo el ancho de la terminal
revision = gb.revisar_pagina(sys.argv[1])         # las seis preguntas, con la página de verdad
print(revision.to_string(index=False))            # la tabla, sin números de fila
