"""Genera notebooks/04_tableros.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_04.py .
    python scripts/construir_cuaderno_04.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/04_tableros.

En la sección 2 el participante arma su primer tablero en seis archivos .py (paso_1.py a paso_6.py),
cada uno con una función más de Streamlit. Se guardan en datos/generados/mi_tablero/, que no se sube
al repositorio.
"""

import sys
from pathlib import Path

import nbformat as nbf

RAIZ = Path(sys.argv[1])
SOLUCIONES = len(sys.argv) > 2 and sys.argv[2] == "soluciones"
celdas = []


def md(texto):
    celdas.append(nbf.v4.new_markdown_cell(texto.strip("\n")))


def py(codigo):
    celdas.append(nbf.v4.new_code_cell(codigo.strip("\n")))


def manos_a_la_obra(titulo, consigna, codigo):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS."""
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
    py(codigo)


def paso(numero, titulo, explicacion, codigo):
    """Un paso del tablero: el archivo .py (con %%writefile) y su comprobación con AppTest."""
    md(f"### Paso {numero}: {titulo}\n\n{explicacion.strip()}")
    py(f"%%writefile ../datos/generados/mi_tablero/paso_{numero}.py\n{codigo.strip()}")
    py(f'mostrar_pagina(MI_TABLERO / "paso_{numero}.py")')


# ============================================================== Portada
md("""
# Módulo 04 · Tableros en Streamlit

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 04. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

### El hilo del cuaderno

En los módulos 02 y 03 contamos, medimos y limpiamos. Hoy la pregunta es: **¿cómo le entrego eso al
jefe, para que lo use sin pedirnos un Excel cada semana?** La respuesta es un tablero: una página web
con filtros, indicadores y mapas que leen los mismos datos de `geoia`.

| § | Paso | Qué deja listo | ✏️ Para practicar en casa |
| --- | --- | --- | --- |
| 0 | Preparar el entorno | Las librerías y una función para probar páginas | — |
| 1 | **La regla de oro**: cada clic ejecuta todo | Medir cuánto ahorra la caché | ✏️ ¿Cuánto ahorra la caché con otra capa? |
| 2 | **Su primer tablero**, pieza por pieza (seis archivos `.py`) | Título, filtros, indicadores, caché, mapa con clic y tabla | ✏️ Su propio tablero |
| 3 | Del tablero de clase al **tablero oficial** | Las mismas piezas, perfeccionadas | ✏️ El mapa de su cantón · ✏️ Simule un clic |
| 4 | **Memoria** que sobrevive: SQLite | Guardar y recuperar vistas | ✏️ Guarde y recupere su vista |
| 5 | **Crear con IA y revisar** con la lista de chequeo | Seis preguntas antes de mostrarle una página al jefe | ✏️ Revise otra página del tablero |
| 6 | La página del Asistente | Lista para el módulo 05 | — |
| 7 | 🧩 **Taller**: pídale una página a Claude Code y revísela | Junta todo | 🧩 Con revisión automática |
| 8 | Cómo abrir y compartir el tablero | — | — |

### Cómo leer este cuaderno

- **Primero se ve, después se usa:** el tablero de clase se arma de a una pieza (pasos 1 a 6); después
  vemos el oficial, que usa las mismas piezas con más cuidados.
- **En clase** ejecutamos las celdas en orden (Mayús + Enter) junto con la presentación. **En casa
  (opcional)**, los ✏️ **Manos a la obra** y el 🧩 **taller**: cada celda funciona tal como viene;
  primero ejecútela y después cambie **solo los valores en MAYÚSCULAS**.

Streamlit no corre dentro de un cuaderno: un tablero es un archivo `.py` que se abre con
`streamlit run`. Aquí escribimos esos archivos y los comprobamos con **AppTest**, que ejecuta una
página y simula clics **sin abrir el navegador**.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `streamlit` (`st`) | Convertir un archivo de Python en una página web con filtros, indicadores y mapas | En los archivos `paso_1.py` a `paso_6.py` y en las páginas de `app/` |
| `streamlit.testing` (`AppTest`) | Ejecutar una página y simular clics sin abrir el navegador | Comprobar cada paso del tablero |
| `streamlit-folium` (`st_folium`) | Mostrar en el tablero los mapas de folium y devolver qué se tocó | El mapa del paso 6 |
| `sqlite3` | Una base de datos de un solo archivo, incluida con Python | Guardar las "vistas" del tablero (sección 4) |
| `tempfile` | Crear archivos de práctica en una carpeta temporal | Para no tocar la base real del tablero |
| `geoia.tablero` (`gb`) | Las funciones oficiales del tablero: filtros, indicadores, mapa, vistas y revisión | `gb.indicadores(...)`, `gb.mostrar_revision(...)` |
""")
py("""
import sqlite3                        # base de datos de un solo archivo (§4)
import tempfile                       # carpeta temporal para las prácticas
import warnings                       # para ocultar avisos técnicos
from pathlib import Path              # rutas de archivos

import pandas as pd                   # tablas
import streamlit.config               # opciones de Streamlit
import streamlit.logger               # mensajes de Streamlit
from IPython.display import display   # mostrar una tabla en medio de una celda
from streamlit.testing.v1 import AppTest   # ejecuta una página sin abrir el navegador

from geoia import RAIZ                         # la carpeta del curso
from geoia import introduccion as gi           # módulo 01: provincias
from geoia import operaciones as go            # módulo 02: incidentes
from geoia import tablero as gb                # este módulo: piezas del tablero

warnings.filterwarnings("ignore")             # "ignore" = no mostrar los avisos
# Números completos, sin notación científica: -7.85e+13 se ve como -78549370000000
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))
streamlit.config.set_option("logger.level", "error")   # oculta avisos técnicos de Streamlit
streamlit.logger.set_log_level("error")                 # que aparecen fuera del navegador
# Los incidentes no son públicos: si falta la carpeta Data Points, paramos con un mensaje claro
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
PAGINAS = RAIZ / "app" / "pages"                          # las páginas del tablero oficial
EJEMPLOS = RAIZ / "app" / "ejemplos"                      # páginas de ejemplo para la clase
MI_TABLERO = RAIZ / "datos" / "generados" / "mi_tablero"      # aquí se guardan sus archivos .py
MI_TABLERO.mkdir(parents=True, exist_ok=True)                 # crea la carpeta si no existe


def mostrar_pagina(ruta, provincia=None):
    \"\"\"Ejecuta una página con AppTest y cuenta qué dibujó: así se comprueba sin abrir el navegador.\"\"\"
    pagina = AppTest.from_file(str(ruta), default_timeout=240).run()   # ejecuta la página una vez
    if provincia:                                 # si se pide, simula elegir una provincia
        pagina.selectbox(key="provincia").set_value(provincia).run()
    if pagina.exception:                          # la página se cayó: mostramos el mensaje
        print("✘ La página falló:", pagina.exception[0].message)
        return pagina
    print("✔ La página se ejecutó sin errores. Dibujó:")
    # Recorremos lo que dibujó: títulos, filtros, indicadores, pestañas y textos
    for titulo in pagina.title:
        print("   título     ·", titulo.value)
    for filtro in pagina.sidebar.selectbox:
        print(f"   filtro     · {filtro.label}: {filtro.value}  ({len(filtro.options)} opciones)")
    for indicador in pagina.metric:
        print(f"   indicador  · {indicador.label}: {indicador.value}")
    if len(pagina.tabs):
        print("   pestañas   ·", ", ".join(p.label for p in pagina.tabs))
    for texto in pagina.markdown:
        print("   texto      ·", texto.value[:90])
    print(f"Para verla en el navegador: streamlit run {ruta.relative_to(RAIZ).as_posix()}")
    return pagina


print("Listo: datos del curso encontrados. Su tablero se guardará en", MI_TABLERO.relative_to(RAIZ))
""")

# ============================================================== §1
md("""
## 1. La regla de oro y la caché

### 1.1 El menú del curso vive en un solo archivo: `app/main.py`

Cada página del tablero es un archivo de `app/pages/`; el menú que las ordena está en `app/main.py`:
""")
py("""
# read_text lee el archivo · split("SECCIONES = ")[1] = lo que viene después de "SECCIONES = "
print((RAIZ / "app" / "main.py").read_text(encoding="utf-8").split("SECCIONES = ")[1][:900])
""")
md("""
### 1.2 Medir la regla de oro

La página de ejemplo `app/ejemplos/regla_de_oro.py` lee las parroquias del INEC. La ejecutamos tres
veces **sin caché** y tres veces **con** `@st.cache_data`:
""")
py("""
def medir(usar_cache, veces=3, capa="parroquias"):
    \"\"\"Ejecuta la página de ejemplo varias veces y devuelve cuántos segundos tardó cada vez.

    usar_cache: True = con @st.cache_data · veces: cuántas ejecuciones · capa: qué límites leer
    \"\"\"
    app = AppTest.from_file(str(EJEMPLOS / "regla_de_oro.py"), default_timeout=120)
    app.session_state["usar_cache"] = usar_cache   # el estado de la sesión: lo que la página recuerda
    app.session_state["capa"] = capa
    tiempos = []
    for _ in range(veces):                         # "_" = no necesitamos el número de vuelta
        app.run()                                  # cada run() = un clic: toda la página otra vez
        tiempos.append(round(app.session_state["segundos"], 3))
    return tiempos, app.session_state["ejecuciones"]

sin_memoria, _ = medir(False)
con_memoria, ejecuciones = medir(True)
pd.DataFrame({"ejecución": [1, 2, 3], "sin caché (s)": sin_memoria, "con caché (s)": con_memoria})
""")
md("La misma página cuenta en el **estado de la sesión** (`st.session_state`) cuántas veces se ejecutó:")
py("""
print("Ejecuciones contadas en el estado de la sesión:", ejecuciones)
""")
manos_a_la_obra("¿cuánto ahorra la caché con otra capa?", """
**Objetivo:** medir cuánto tarda la página de ejemplo con y sin caché según el tamaño de la capa.

**Paso a paso**

1. Ejecute la celda tal como está: mide con los **cantones** (224 polígonos).
2. Cambie `CAPA` por `"provincias"` (25 polígonos) y después por `"parroquias"` (1 040).
3. Compare las dos listas de tiempos de cada capa.

**Qué debería ver:** tres tiempos sin caché (todos parecidos) y tres con caché (el primero lento y
los otros casi cero).

**Para pensar:** ¿con qué capa se nota más la diferencia? ¿Por qué con provincias casi no importa?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CAPA = "cantones"   # "provincias", "cantones" o "parroquias"

# --- de aquí para abajo no hace falta cambiar nada ---
sin, _ = medir(False, capa=CAPA)
con, _ = medir(True, capa=CAPA)
print(f"{CAPA}: sin caché {sin} s · con caché {con} s")
""")

# ============================================================== §2
md("""
## 2. Su primer tablero, paso a paso

Un tablero es **un solo archivo** `.py`. Aquí lo escribimos seis veces solo para aprender: cada
archivo es el mismo tablero con una pieza más, para ver qué hace cada función. El tablero final es
`paso_6.py`; los anteriores se pueden borrar. Cada
celda con `%%writefile` **escribe** el archivo; la celda de abajo lo **ejecuta** con AppTest y dice
qué dibujó. Para verlo de verdad, abra una terminal en la carpeta del curso y escriba el comando
`streamlit run ...` que aparece al final.

| Parte de la página | Función de Streamlit | Paso |
| --- | --- | --- |
| Título y texto | `st.title`, `st.write` | 1 |
| Filtro en la barra lateral | `st.sidebar.selectbox` | 2 |
| Indicadores (números grandes) | `st.metric` | 3 |
| Memoria para lo que tarda | `@st.cache_data` | 4 |
| Filtro en cadena y columnas | `st.sidebar.selectbox`, `st.columns` | 5 |
| Mapa con clic, pestañas y tabla | `st_folium`, `st.tabs`, `st.dataframe` | 6 |

Las cifras no se calculan en la página: las pide a `geoia`, igual que el tablero oficial.
""")
paso(1, "el título", """
Lo mínimo: un título y un texto. Cada vez que algo cambie, este archivo se vuelve a ejecutar de
arriba abajo (la regla de oro).
""", """
import streamlit as st

st.title("Mi primer tablero")
st.write("Incidentes simulados del curso, por provincia.")
""")
paso(2, "un filtro en la barra lateral", """
`st.sidebar.selectbox` dibuja una lista desplegable a la izquierda y **devuelve lo que eligió** el
usuario. Las opciones vienen de `gi.listar_provincias()` (módulo 01).
""", """
import streamlit as st

from geoia import introduccion as gi

st.title("Mi primer tablero")
provincias = gi.listar_provincias()                     # código y nombre de cada provincia
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")
st.write("Usted eligió:", provincia)
""")
paso(3, "los indicadores", """
`st.metric` dibuja un número grande con su etiqueta. Los valores vienen de `gb.indicadores`, que
junta lo de los módulos 02 y 03.
""", """
import streamlit as st

from geoia import introduccion as gi
from geoia import tablero as gb

st.title("Mi primer tablero")
provincias = gi.listar_provincias()
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")

datos = gb.indicadores(provincia)                       # incidentes, tasa, delito, cajeros
st.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
st.metric("Tasa por 100 000 hab.", f"{datos['tasa']:.1f}")
st.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
""")
paso(4, "la caché, para no repetir lo que tarda", """
Cada clic vuelve a ejecutar todo. Si una consulta tarda (por ejemplo, a una base de datos en otro
servidor), el usuario espera en **cada** clic. Aquí la **simulamos** con una pausa de 2 segundos.
Con `@st.cache_data` el resultado se guarda: la segunda vez que se pide la misma provincia, sale de
la memoria al instante.
""", """
import time

import streamlit as st

from geoia import introduccion as gi
from geoia import tablero as gb


@st.cache_data                                          # guarda el resultado de cada provincia
def leer_indicadores(provincia):
    time.sleep(2)                                       # simulamos una consulta lenta (2 segundos)
    return gb.indicadores(provincia)


st.title("Mi primer tablero")
provincias = gi.listar_provincias()
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")

inicio = time.perf_counter()
datos = leer_indicadores(provincia)
st.caption(f"Indicadores leídos en {time.perf_counter() - inicio:.3f} s")
st.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
st.metric("Tasa por 100 000 hab.", f"{datos['tasa']:.1f}")
st.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
""")
md("Lo comprobamos ejecutando la misma página dos veces: la primera espera los 2 segundos; la segunda sale de la memoria.")
py("""
import streamlit as st
st.cache_data.clear()                     # empezamos con la memoria vacía
pagina = AppTest.from_file(str(MI_TABLERO / "paso_4.py"), default_timeout=240)
pagina.run()
print("Primera vez :", pagina.caption[0].value)
pagina.run()
print("Segunda vez :", pagina.caption[0].value)
""")
paso(5, "el filtro en cadena y las columnas", """
El segundo filtro depende del primero: sus opciones salen de `gb.opciones_cantones(provincia)`, que
cruza por código DPA. `st.columns(3)` pone los tres indicadores uno al lado del otro.
""", """
import streamlit as st

from geoia import introduccion as gi
from geoia import tablero as gb


@st.cache_data
def leer_indicadores(provincia, canton):
    return gb.indicadores(provincia, canton)


st.title("Mi primer tablero")
provincias = gi.listar_provincias()
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")
cantones = gb.opciones_cantones(provincia)              # solo los cantones de esa provincia
nombre_canton = st.sidebar.selectbox("Cantón", cantones["nombre"], key="canton")
canton = cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]

datos = leer_indicadores(provincia, canton)
columna_1, columna_2, columna_3 = st.columns(3)        # tres indicadores en una fila
columna_1.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
columna_2.metric("Tasa provincial", f"{datos['tasa']:.1f}")
columna_3.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
""")
paso(6, "el mapa con clic, las pestañas y la tabla", """
`st_folium` dibuja el mapa del tablero y devuelve qué parroquia se tocó (solo eso, para que mover el
mapa no vuelva a ejecutar la página). Con ese clic, la tabla muestra los delitos de esa parroquia.
`st.tabs` separa el mapa y la tabla en dos pestañas.
""", """
import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi
from geoia import tablero as gb


@st.cache_data
def leer_indicadores(provincia, canton, parroquia):
    return gb.indicadores(provincia, canton, parroquia)


st.title("Mi primer tablero")
provincias = gi.listar_provincias()
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")
cantones = gb.opciones_cantones(provincia)
nombre_canton = st.sidebar.selectbox("Cantón", cantones["nombre"], key="canton")
canton = cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]

pestana_mapa, pestana_tabla = st.tabs(["Mapa", "Delitos"])
with pestana_mapa:
    respuesta = st_folium(gb.mapa_tablero(provincia, canton), height=420,
                          returned_objects=["last_active_drawing"], key="mapa")
parroquia = gb.parroquia_desde_clic(respuesta)          # None hasta que se toque una parroquia

datos = leer_indicadores(provincia, canton, parroquia)
columna_1, columna_2, columna_3 = st.columns(3)
columna_1.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
columna_2.metric("Zona", datos["zona"])
columna_3.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
with pestana_tabla:
    st.dataframe(gb.frecuencias_seleccion(provincia, canton, parroquia, cantidad=10))
""")
md("""
Ya tiene un tablero que funciona: filtros, indicadores, mapa con clic y tabla. Le faltan cosas que
tiene el oficial (guardar vistas, mapa de calor, avisos claros…): eso se **perfecciona con IA** en la
sección 5, pidiendo cambios concretos y revisándolos.
""")
manos_a_la_obra("su propio tablero", """
**Objetivo:** hacer su versión del tablero del paso 6, con su título, su provincia de inicio y otro
tipo de mapa, y abrirla en el navegador.

**Paso a paso**

1. Ejecute la celda tal como está: escribe `paso_7.py` con el título "Mi tablero de incidentes".
2. Cambie `TITULO` por el suyo, `PROVINCIA_INICIAL` por su provincia (tal como aparece en la
   lista: `"Azuay"`, `"Manabí"`…) y `NIVEL_MAPA` por `"subcircuitos"` o `"calor"`.
3. Ejecute esta celda y la de abajo, que comprueba el archivo.
4. Ábralo en el navegador: en una terminal, en la carpeta del curso, escriba
   `streamlit run datos/generados/mi_tablero/paso_7.py`. Toque una parroquia del mapa y mire la tabla.

**Qué debería ver:** su título, la barra lateral con su provincia ya elegida, el mapa con el nivel
que eligió y los tres indicadores.

**Si el navegador muestra un error:** lea la última línea del mensaje; casi siempre es un nombre de
provincia mal escrito en `PROVINCIA_INICIAL`.
""", """
%%writefile ../datos/generados/mi_tablero/paso_7.py
# ✏️ Cambie los valores en MAYÚSCULAS
TITULO = "Mi tablero de incidentes"
PROVINCIA_INICIAL = "Pichincha"          # tal como aparece en la lista de provincias
NIVEL_MAPA = "parroquias"                # "parroquias", "subcircuitos" o "calor"

# --- de aquí para abajo no hace falta cambiar nada ---
import streamlit as st
from streamlit_folium import st_folium

from geoia import introduccion as gi
from geoia import tablero as gb

st.title(TITULO)
provincias = gi.listar_provincias()["provincia"].tolist()
provincia = st.sidebar.selectbox("Provincia", provincias, index=provincias.index(PROVINCIA_INICIAL),
                                 key="provincia")
cantones = gb.opciones_cantones(provincia)
nombre_canton = st.sidebar.selectbox("Cantón", cantones["nombre"], key="canton")
canton = cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]

respuesta = st_folium(gb.mapa_tablero(provincia, canton, nivel=NIVEL_MAPA), height=420,
                      returned_objects=["last_active_drawing"], key="mapa")
parroquia = gb.parroquia_desde_clic(respuesta)
datos = gb.indicadores(provincia, canton, parroquia)
columna_1, columna_2, columna_3 = st.columns(3)
columna_1.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
columna_2.metric("Zona", datos["zona"])
columna_3.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
st.dataframe(gb.frecuencias_seleccion(provincia, canton, parroquia, cantidad=10))
""")
py("""
mostrar_pagina(MI_TABLERO / "paso_7.py")
""")

# ============================================================== §3
md("""
## 3. Del tablero de clase al tablero oficial

El tablero del curso (`app/pages/04_resumen.py` y `04_mapa.py`) usa las mismas piezas, perfeccionadas
con IA y revisadas. Así se ve la página Resumen, ejecutada con AppTest:
""")
py("""
resumen = AppTest.from_file(str(PAGINAS / "04_resumen.py"), default_timeout=240).run()
resumen.selectbox(key="provincia").set_value("Guayas").run()   # simula elegir Guayas en el filtro
# Una fila por indicador que dibujó la página
pd.DataFrame([{"indicador": m.label, "valor": m.value} for m in resumen.metric])
""")
md("""
### 3.1 El clic de vuelta en la página Mapa

AppTest no puede hacer clic dentro del mapa, pero sí poner la parroquia en el estado de la sesión,
que es lo que hace el clic. Un clic llega así:
""")
py("""
# Lo que devuelve st_folium al tocar una parroquia: sus propiedades
respuesta_de_un_clic = {"last_active_drawing": {"properties": {
    "codigo_parroquia": "170150", "nombre_visible": "Quito", "incidentes": 29454}}}
print("Parroquia tocada:", gb.parroquia_desde_clic(respuesta_de_un_clic))

base = Path(tempfile.gettempdir()) / "vistas_clase.sqlite"   # base de práctica (no la del tablero)
base.unlink(missing_ok=True)
mapa = AppTest.from_file(str(PAGINAS / "04_mapa.py"), default_timeout=240)
mapa.session_state["ruta_vistas"] = str(base)     # que guarde las vistas en la base de práctica
mapa.run()
mapa.selectbox(key="canton").set_value("Quito").run()   # elegir el cantón Quito
mapa.session_state["parroquia_clic"] = "170150"         # lo que haría un clic en la parroquia Quito
mapa.run()
# Los indicadores que muestra la página después del "clic"
[(m.label, m.value) for m in mapa.metric]
""")
manos_a_la_obra("el mapa de su cantón", """
**Objetivo:** dibujar el mapa del tablero para un cantón y comparar el coroplético con el de calor.

**Paso a paso**

1. Ejecute la celda tal como está: parroquias de Guayaquil.
2. Cambie `PROVINCIA` y `CANTON` por los suyos. El cantón va con su **código de 4 dígitos, entre
   comillas** (`"0101"` es Cuenca).
3. Cambie `NIVEL` por `"subcircuitos"` y después por `"calor"`.

**Qué debería ver:** un mapa interactivo del cantón con el nivel elegido.

**Para pensar:** ¿qué cuenta el mapa de calor que no cuenta el coroplético?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PROVINCIA = "Guayas"
CANTON = "0901"              # código de 4 dígitos, como texto (Guayaquil)
NIVEL = "parroquias"         # "parroquias", "subcircuitos" o "calor"

# --- de aquí para abajo no hace falta cambiar nada ---
gb.mapa_tablero(PROVINCIA, CANTON, nivel=NIVEL)
""")
manos_a_la_obra("simule un clic en otra parroquia", """
**Objetivo:** ver los indicadores de una parroquia del cantón Quito como si la hubiera tocado en el
mapa.

**Paso a paso**

1. Ejecute la celda tal como está: Conocoto.
2. Cambie `PARROQUIA` por otra del cantón Quito: `"TUMBACO"` o `"CALDERON (CARAPUNGO)"`.
3. Ojo: los barrios urbanos (Chillogallo, Iñaquito) no son parroquias del INEC; están dentro de la
   parroquia `"QUITO"`.

**Qué debería ver:** los indicadores de la parroquia y sus cinco delitos más frecuentes.

**Si sale "No está en Quito":** la celda le muestra algunos nombres válidos.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PARROQUIA = "CONOCOTO"

# --- de aquí para abajo no hace falta cambiar nada ---
opciones = gb.opciones_parroquias("1701")
fila = opciones[opciones["nombre"].str.upper() == PARROQUIA.upper()]
if fila.empty:
    print("No está en Quito. Algunas opciones:", ", ".join(opciones["nombre"].head(8)))
else:
    codigo = fila["codigo"].iloc[0]
    clic = {"last_active_drawing": {"properties": {"codigo_parroquia": codigo}}}
    display(gb.indicadores("17", "1701", gb.parroquia_desde_clic(clic)))
    display(gb.frecuencias_seleccion("17", "1701", codigo, cantidad=5))
""")

# ============================================================== §4
md("""
## 4. Memoria que sobrevive: SQLite

### 4.1 A mano, en cuatro pasos
""")
py("""
a_mano = Path(tempfile.gettempdir()) / "ejemplo_a_mano.sqlite"
a_mano.unlink(missing_ok=True)

conexion = sqlite3.connect(a_mano)                                  # 1. abrir (o crear) el archivo
conexion.execute("CREATE TABLE IF NOT EXISTS vistas "               # 2. crear la tabla
                 "(nombre TEXT PRIMARY KEY, provincia TEXT, canton TEXT)")
conexion.execute("INSERT INTO vistas VALUES (?, ?, ?)",             # 3. guardar (siempre con ?)
                 ("Robos en Guayaquil", "09", "0901"))
conexion.commit()
conexion.close()

conexion = sqlite3.connect(a_mano)                                  # 4. otro día: leer
print(conexion.execute("SELECT * FROM vistas WHERE nombre = ?", ("Robos en Guayaquil",)).fetchall())
conexion.close()
""")
md("""
### 4.2 Las vistas del tablero

La página Mapa tiene "Guardar esta vista" y "Mis vistas". Por dentro usa tres funciones de `geoia`,
que hacen los mismos cuatro pasos de arriba con más cuidados:

| | A mano (§4.1) | `gb.guardar_vista`, `gb.listar_vistas`, `gb.cargar_vista` |
| --- | --- | --- |
| Abrir, crear la tabla, guardar y leer | ✔ | ✔ |
| Guardar todos los filtros juntos (provincia, cantón, delito, nivel…) | una columna por filtro | ✔ en una sola columna, como texto JSON |
| Mismo nombre = actualizar, no repetir | ✘ da error | ✔ |
| Revisar el nombre (1 a 60 letras) | ✘ | ✔ |
""")
py("""
# La base de práctica de la sección 3; en el tablero real es gb.RUTA_VISTAS
# guardar_vista(nombre, filtros, base): los filtros van en un diccionario
gb.guardar_vista("Hurtos en Quito", {"provincia": "17", "canton": "1701",
                                     "tipo_delito": "HURTO", "nivel": "calor"}, base)
display(gb.listar_vistas(base))
gb.cargar_vista("Hurtos en Quito", base)          # devuelve los filtros guardados
""")
manos_a_la_obra("guarde y recupere su vista", """
**Objetivo:** guardar una vista con su nombre y sus filtros, y recuperarla como si fuera otro día.

**Paso a paso**

1. Ejecute la celda tal como está: guarda "Mi primera vista" con Azuay.
2. Cambie `NOMBRE_VISTA` (de 1 a 60 letras) y `PROVINCIA` por los suyos, y vuelva a ejecutar.
3. Ejecute otra vez **con el mismo nombre**: verá que la vista se actualiza en lugar de repetirse.

**Qué debería ver:** si la vista es nueva o se actualizó, la lista de vistas guardadas y los filtros
de la que acaba de cargar.

**Para pensar:** la base de práctica está en una carpeta temporal. ¿Qué pasaría si cerrara el
cuaderno y lo volviera a abrir?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
NOMBRE_VISTA = "Mi primera vista"   # de 1 a 60 caracteres
PROVINCIA = "Azuay"

# --- de aquí para abajo no hace falta cambiar nada ---
actualizada = gb.guardar_vista(NOMBRE_VISTA, {"provincia": PROVINCIA, "nivel": "parroquias"}, base)
print("Se actualizó una vista existente." if actualizada else "Vista nueva guardada.")
display(gb.listar_vistas(base))
gb.cargar_vista(NOMBRE_VISTA, base)
""")

# ============================================================== §5
md("""
## 5. Crear con IA y revisar con la lista de chequeo

### 5.1 La lista de chequeo
""")
py("""
# enumerate(..., start=1) = numera las preguntas desde 1
for numero, pregunta in enumerate(gb.LISTA_DE_CHEQUEO, start=1):
    print(f"{numero}. {pregunta}")
""")
md("""
### 5.2 Una página mala, una buena… y la suya

Los puntos 1 a 5 se revisan **leyendo el código**; el 6 **ejecuta** la página con AppTest y cambia la
provincia. La página mala trae una "clave" **falsa**:
""")
py("""
# mostrar_revision(página): los seis puntos con ✔ o ✘ · ";" = no repetir lo que devuelve
gb.mostrar_revision(EJEMPLOS / "pagina_mala.py");
""")
py("""
gb.mostrar_revision(PAGINAS / "04_mapa.py");
""")
md("Y su propio tablero del paso 6: ¿qué le pediría a la IA para dejarlo como el oficial?")
py("""
gb.mostrar_revision(MI_TABLERO / "paso_6.py");
""")
md("### 5.3 La especificación de ejemplo (la del taller)")
py("""
from IPython.display import Markdown    # Markdown = texto con formato
Markdown((EJEMPLOS / "especificacion_taller.md").read_text(encoding="utf-8"))
""")
manos_a_la_obra("revise otra página del tablero", """
**Objetivo:** pasar la lista de chequeo a otra página.

**Paso a paso**

1. Ejecute la celda tal como está: revisa la página del módulo 03.
2. Cambie `PAGINA` por otra del tablero: `"01_introduccion.py"`, `"02_operaciones.py"` o
   `"04_resumen.py"`.

**Qué debería ver:** los seis puntos de la lista, cada uno con ✔ o ✘.

**Para pensar:** si una página pasa los seis puntos, ¿ya está lista para el gerente? ¿Qué no revisa
la lista?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PAGINA = "03_tratamiento.py"

# --- de aquí para abajo no hace falta cambiar nada ---
gb.mostrar_revision(PAGINAS / PAGINA);
""")

# ============================================================== §6
md("""
## 6. La página del Asistente

Queda lista: en el módulo 05 se vuelve el chat. Sin clave, explica cómo activarla; con clave, ya
muestra el chat.
""")
py("""
asistente = AppTest.from_file(str(PAGINAS / "05_asistente.py"), default_timeout=60).run()
# Sin clave, la página muestra un aviso; con clave, ya muestra el chat (módulo 05).
print(asistente.info[0].value if asistente.info else "Hay clave de Claude: la página ya muestra el chat.")
""")

# ============================================================== §7 · Taller
md("""
## 7. 🧩 Taller (en casa): pídale una página a Claude Code y revísela

1. Abra Claude Code en la carpeta del curso.
2. Péguele la especificación de ejemplo (sección 5.3) y pídale: *"Crea la página
   `app/pages/04_taller_cajeros.py` siguiendo esta especificación"*.
3. Ejecute la celda de abajo. Si algún punto da ✘, pídale el ajuste **concreto** (por ejemplo, *"lee
   los cajeros con una función de geoia y guárdalos con @st.cache_data"*) y vuelva a revisar.
4. Abra el tablero (sección 8): la página aparece sola en la sección **Tablero** como "Taller:
   cajeros".

Mientras la página no exista, la revisión dice **pendiente**. Si no tiene Claude Code, puede escribir
la página a mano partiendo de `app/ejemplos/cajeros_por_institucion.py`: la revisión es la misma.
""")
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Se revisa la página de referencia "
       "`app/ejemplos/cajeros_por_institucion.py`.")
    py('aprobada = gb.mostrar_revision(EJEMPLOS / "cajeros_por_institucion.py")\n'
       'assert aprobada')
else:
    py('gb.mostrar_revision(PAGINAS / "04_taller_cajeros.py");')
md("""
#### Pregunta abierta

¿Qué ajuste tuvo que pedirle a la IA, y por qué? Escríbalo en una frase: se comenta en la próxima
clase.
""")

# ============================================================== §8
md("""
## 8. Cómo abrir y compartir el tablero

En la terminal, desde la carpeta del curso (con el entorno activado):

```
streamlit run app/main.py
```

La terminal muestra dos direcciones:

- **Local URL** (`http://localhost:8501`): el tablero en su computadora.
- **Network URL** (`http://192.168.…:8501`): quien esté en su misma red (la oficina, la casa) lo
  abre con esa dirección, mientras su computadora esté encendida.

Publicarlo en la nube es opcional; la guía está en `app/PUBLICAR_EN_LA_NUBE.md`.

---
**Datos:** incidentes simulados; población INEC 2017; cajeros modificados con un factor de simulación; capas del
INEC y SEMPLADES. El glosario y la bibliografía están al final de la presentación.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("04_tableros_soluciones.ipynb" if SOLUCIONES
                                 else "04_tableros.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
