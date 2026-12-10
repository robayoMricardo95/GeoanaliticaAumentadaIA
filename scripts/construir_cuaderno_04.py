"""Genera notebooks/04_tableros.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_04.py .
    python scripts/construir_cuaderno_04.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/04_tableros.

En la sección 2 el participante arma su primer tablero en seis archivos .py (paso_1.py a paso_6.py),
cada uno con una función más de Streamlit. Se guardan en datos/generados/mi_tablero/, que no se sube
al repositorio.

Tres niveles de resumen (el resumen va siempre antes del código): 1 · acción corta; 2 · problemas
numerados con su solución y el código marcado `# 1`, `# 2`…; 3 · problema y solución largos, con el
código plegado (`oculto`). En cada paso del tablero, primero "qué agrega" y las líneas nuevas marcadas
con `# ← nuevo`.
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


def oculto(titulo, codigo):
    """Nivel 3: la celda se ejecuta, pero su código queda plegado; se abre con un clic."""
    celda = nbf.v4.new_code_cell(f"# 🔧 Por dentro: {titulo}\n" + codigo.strip("\n"))
    celda.metadata["jupyter"] = {"source_hidden": True}
    celdas.append(celda)


def ver_funcion(*funciones):
    """Aviso para las funciones principales: quien quiera, ve su código; quien no, sigue."""
    lista = " · ".join(f"`ver_codigo({f})`" for f in funciones)
    md(f"> 🔎 **Ver la función:** escriba {lista} en una celda nueva.")


def manos_a_la_obra(titulo, consigna, codigo, ayuda=None):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS.

    ayuda: (título, código) de una función auxiliar que queda plegada antes del ejercicio.
    """
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
    if ayuda:
        oculto(*ayuda)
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
- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.
- **En cada paso del tablero,** primero la lista de lo que agrega y, en el código, las líneas nuevas
  marcadas con `# ← nuevo`.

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
md("""
**Qué hace la celda de abajo**

1. Trae las librerías de la tabla.
2. Oculta los avisos técnicos (también los de Streamlit) y muestra los números completos.
3. Prepara `ver_codigo(...)`, que muestra con colores el código de cualquier función del curso.
4. Revisa que esté la carpeta Data Points; si falta, se detiene con un mensaje claro.
5. Define las tres carpetas de hoy: las páginas del tablero oficial, las de ejemplo y la suya
   (`datos/generados/mi_tablero`).
""")
py("""
import sqlite3
import tempfile
import warnings
from pathlib import Path

import pandas as pd
import streamlit.config
import streamlit.logger
from IPython.display import display
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tablero as gb

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))
streamlit.config.set_option("logger.level", "error")
streamlit.logger.set_log_level("error")


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Los incidentes no son públicos: sin Data Points no se puede seguir
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
# 5 · Las carpetas de hoy
PAGINAS = RAIZ / "app" / "pages"
EJEMPLOS = RAIZ / "app" / "ejemplos"
MI_TABLERO = RAIZ / "datos" / "generados" / "mi_tablero"
MI_TABLERO.mkdir(parents=True, exist_ok=True)
print("Listo: datos del curso encontrados. Su tablero se guardará en", MI_TABLERO.relative_to(RAIZ))
""")
md("""
**`mostrar_pagina(ruta)`**, la función que usaremos para comprobar cada página sin abrir el navegador:

1. **Ejecuta** la página con AppTest (y, si se pide, simula elegir una provincia).
2. **Si se cae,** muestra el mensaje de error.
3. **Si funciona,** cuenta qué dibujó: títulos, filtros, indicadores, pestañas y textos.
4. **Dice** el comando para verla de verdad en el navegador.
""")
oculto("mostrar_pagina: ejecutar una página y contar qué dibujó", """
def mostrar_pagina(ruta, provincia=None):
    # ── 1. Ejecutar la página (y elegir una provincia, si se pide) ──
    pagina = AppTest.from_file(str(ruta), default_timeout=240).run()
    if provincia:
        pagina.selectbox(key="provincia").set_value(provincia).run()
    # ── 2. Si se cayó, el mensaje ──
    if pagina.exception:
        print("✘ La página falló:", pagina.exception[0].message)
        return pagina
    # ── 3. Lo que dibujó ──
    print("✔ La página se ejecutó sin errores. Dibujó:")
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
    # ── 4. Cómo verla en el navegador ──
    print(f"Para verla en el navegador: streamlit run {ruta.relative_to(RAIZ).as_posix()}")
    return pagina
""")

# ============================================================== §1
md("""
## 1. La regla de oro y la caché

### 1.1 El menú del curso vive en un solo archivo: `app/main.py`

Cada página del tablero es un archivo de `app/pages/`; el menú que las ordena está en `app/main.py`.
Leemos el archivo y mostramos solo la parte del menú (lo que viene después de `SECCIONES = `):
""")
py("""
print((RAIZ / "app" / "main.py").read_text(encoding="utf-8").split("SECCIONES = ")[1][:900])
""")
md("""
### 1.2 Medir la regla de oro

La página de ejemplo `app/ejemplos/regla_de_oro.py` lee las parroquias del INEC. **Cómo medimos**
(la función `medir`):

1. **Ejecutamos** la página tres veces **sin caché** y tres veces **con** `@st.cache_data`.
2. **Cada ejecución equivale a un clic** del usuario: toda la página otra vez.
3. **Anotamos** cuántos segundos tardó cada una.
""")
oculto("medir: ejecutar la página de ejemplo varias veces y cronometrar", """
def medir(usar_cache, veces=3, capa="parroquias"):
    # ── 1. La página, con o sin caché y con la capa elegida (en el estado de la sesión) ──
    app = AppTest.from_file(str(EJEMPLOS / "regla_de_oro.py"), default_timeout=120)
    app.session_state["usar_cache"] = usar_cache
    app.session_state["capa"] = capa
    # ── 2 y 3. Cada run() es un clic; anotamos lo que tardó ──
    tiempos = []
    for _ in range(veces):
        app.run()
        tiempos.append(round(app.session_state["segundos"], 3))
    return tiempos, app.session_state["ejecuciones"]
""")
py("""
sin_memoria, _ = medir(False)
con_memoria, ejecuciones = medir(True)
pd.DataFrame({"ejecución": [1, 2, 3], "sin caché (s)": sin_memoria, "con caché (s)": con_memoria})

# Cada fila es una ejecución, es decir, un clic del usuario; los números son segundos.
# sin caché → las tres tardan casi lo mismo: cada clic vuelve a leer el archivo de parroquias.
# con caché → la 1 tarda igual o un poco más (lee el archivo y lo guarda en memoria);
#             la 2 y la 3 salen de la memoria y tardan casi cero.
# Los segundos exactos cambian en cada computadora; lo que se repite es esa forma.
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
**Qué tiene:** lo mínimo.

1. Un título (`st.title`).
2. Un texto (`st.write`).

Cada vez que algo cambie, este archivo se vuelve a ejecutar de arriba abajo (la regla de oro).
""", """
import streamlit as st

st.title("Mi primer tablero")
st.write("Incidentes simulados del curso, por provincia.")
""")
paso(2, "un filtro en la barra lateral", """
**Qué agrega al paso 1:**

1. Las provincias, de `gi.listar_provincias()` (módulo 01).
2. Una lista desplegable a la izquierda (`st.sidebar.selectbox`), que **devuelve lo que eligió** el
   usuario.
3. Un texto que repite la elección.
""", """
import streamlit as st

from geoia import introduccion as gi                    # ← nuevo

st.title("Mi primer tablero")
provincias = gi.listar_provincias()                     # ← nuevo (1)
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")   # ← nuevo (2)
st.write("Usted eligió:", provincia)                    # ← nuevo (3)
""")
paso(3, "los indicadores", """
**Qué agrega al paso 2:**

1. Los datos de la provincia elegida, de `gb.indicadores` (junta lo de los módulos 02 y 03).
2. Tres números grandes con su etiqueta (`st.metric`): incidentes, tasa y delito más frecuente.

**Lo demás no cambia:** el título y el filtro. El texto "Usted eligió" ya no hace falta.
""", """
import streamlit as st

from geoia import introduccion as gi
from geoia import tablero as gb                         # ← nuevo

st.title("Mi primer tablero")
provincias = gi.listar_provincias()
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")

datos = gb.indicadores(provincia)                       # ← nuevo (1)
st.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))   # ← nuevo (2)
st.metric("Tasa por 100 000 hab.", f"{datos['tasa']:.1f}")
st.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
""")
paso(4, "la caché, para no repetir lo que tarda", """
**El problema:** cada clic vuelve a ejecutar todo. Si una consulta tarda (por ejemplo, a una base de
datos en otro servidor), el usuario espera en **cada** clic.

**Qué agrega al paso 3:**

1. Una función `leer_indicadores` que **simula** una consulta lenta: una pausa de 2 segundos.
2. La marca `@st.cache_data`: guarda el resultado de cada provincia; la segunda vez que se pide la
   misma, sale de la memoria al instante.
3. Un texto pequeño que dice cuánto tardó la lectura.

**Lo demás no cambia:** el título, el filtro y los tres indicadores.
""", """
import time

import streamlit as st

from geoia import introduccion as gi
from geoia import tablero as gb


@st.cache_data                                          # ← nuevo (2)
def leer_indicadores(provincia):                        # ← nuevo (1)
    time.sleep(2)
    return gb.indicadores(provincia)


st.title("Mi primer tablero")
provincias = gi.listar_provincias()
provincia = st.sidebar.selectbox("Provincia", provincias["provincia"], key="provincia")

inicio = time.perf_counter()                            # ← nuevo (3)
datos = leer_indicadores(provincia)
st.caption(f"Indicadores leídos en {time.perf_counter() - inicio:.3f} s")
st.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
st.metric("Tasa por 100 000 hab.", f"{datos['tasa']:.1f}")
st.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
""")
md("Lo comprobamos ejecutando la misma página dos veces: la primera espera los 2 segundos; la segunda sale de la memoria.")
py("""
import streamlit as st
st.cache_data.clear()                     # la memoria vacía, para empezar
pagina = AppTest.from_file(str(MI_TABLERO / "paso_4.py"), default_timeout=240)
pagina.run()
print("Primera vez :", pagina.caption[0].value)
pagina.run()
print("Segunda vez :", pagina.caption[0].value)
""")
paso(5, "el filtro en cadena y las columnas", """
**Qué agrega al paso 4:**

1. **Un segundo filtro que depende del primero:** los cantones de la provincia elegida, de
   `gb.opciones_cantones(provincia)` (cruza por código DPA).
2. **Los indicadores del cantón** (la caché ahora guarda por provincia y cantón; ya sin la pausa).
3. **Tres columnas** (`st.columns(3)`): los indicadores uno al lado del otro.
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
cantones = gb.opciones_cantones(provincia)              # ← nuevo (1)
nombre_canton = st.sidebar.selectbox("Cantón", cantones["nombre"], key="canton")
canton = cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]

datos = leer_indicadores(provincia, canton)             # ← nuevo (2)
columna_1, columna_2, columna_3 = st.columns(3)        # ← nuevo (3)
columna_1.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
columna_2.metric("Tasa provincial", f"{datos['tasa']:.1f}")
columna_3.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
""")
paso(6, "el mapa con clic, las pestañas y la tabla", """
**Qué agrega al paso 5:**

1. **Dos pestañas** (`st.tabs`): "Mapa" y "Delitos".
2. **El mapa con clic** (`st_folium`): dibuja el mapa del tablero y devuelve **solo** qué parroquia se
   tocó, para que mover el mapa no vuelva a ejecutar la página.
3. **Los indicadores de la parroquia tocada** (hasta el primer clic, los del cantón).
4. **La tabla** con los diez delitos más frecuentes de esa selección.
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

pestana_mapa, pestana_tabla = st.tabs(["Mapa", "Delitos"])   # ← nuevo (1)
with pestana_mapa:                                      # ← nuevo (2)
    respuesta = st_folium(gb.mapa_tablero(provincia, canton), height=420,
                          returned_objects=["last_active_drawing"], key="mapa")
parroquia = gb.parroquia_desde_clic(respuesta)          # ← nuevo (2): None hasta el primer clic

datos = leer_indicadores(provincia, canton, parroquia)  # ← nuevo (3)
columna_1, columna_2, columna_3 = st.columns(3)
columna_1.metric("Incidentes (simulado)", f"{datos['incidentes']:,}".replace(",", " "))
columna_2.metric("Zona", datos["zona"])
columna_3.metric("Delito más frecuente", datos["delito_mas_frecuente"].capitalize())
with pestana_tabla:                                     # ← nuevo (4)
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
con IA y revisadas. Así se ve la página Resumen, ejecutada con AppTest y con Guayas elegida en el
filtro (una fila por indicador que dibujó):
""")
py("""
resumen = AppTest.from_file(str(PAGINAS / "04_resumen.py"), default_timeout=240).run()
resumen.selectbox(key="provincia").set_value("Guayas").run()
pd.DataFrame([{"indicador": m.label, "valor": m.value} for m in resumen.metric])

# Cada fila es un número grande (st.metric) que la página dibujó para Guayas:
# indicador → la etiqueta que ve el usuario · valor → el número, ya con su formato.
# Son los mismos tres de su paso 3, más "Cajeros en verde": el % de cajeros de Guayas en verde en
# el semáforo de calidad del módulo 03 (abril de 2020).
""")
md("""
### 3.1 El clic de vuelta en la página Mapa

AppTest no puede hacer clic dentro del mapa, pero sí poner la parroquia en el estado de la sesión,
que es lo que hace el clic.

1. **Así llega un clic:** `st_folium` devuelve las propiedades de la parroquia tocada.
2. **Una base de práctica** para las vistas (no la del tablero real).
3. **Ejecutamos la página Mapa** y elegimos el cantón Quito.
4. **"Hacemos clic":** ponemos la parroquia Quito en el estado de la sesión y volvemos a ejecutar.
5. **Los indicadores** que muestra la página después del "clic".
""")
py("""
respuesta_de_un_clic = {"last_active_drawing": {"properties": {                       # 1
    "codigo_parroquia": "170150", "nombre_visible": "Quito", "incidentes": 29454}}}
print("Parroquia tocada:", gb.parroquia_desde_clic(respuesta_de_un_clic))

base = Path(tempfile.gettempdir()) / "vistas_clase.sqlite"                             # 2
base.unlink(missing_ok=True)
mapa = AppTest.from_file(str(PAGINAS / "04_mapa.py"), default_timeout=240)             # 3
mapa.session_state["ruta_vistas"] = str(base)
mapa.run()
mapa.selectbox(key="canton").set_value("Quito").run()
mapa.session_state["parroquia_clic"] = "170150"                                        # 4
mapa.run()
[(m.label, m.value) for m in mapa.metric]                                              # 5

# 1 → de todo lo que trae el clic, gb.parroquia_desde_clic se queda solo con el código: 170150.
# 5 → cada par es (etiqueta, valor) de un número grande. Después del "clic", la página ya no
#     habla del cantón: muestra los incidentes de la parroquia Quito y su delito más frecuente.
#     La tasa sigue siendo la de la provincia: la población que usa el tablero (INEC 2017) viene
#     solo por provincia.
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

1. **Abrir** (o crear) el archivo de la base.
2. **Crear la tabla** `vistas`, si no existe.
3. **Guardar** una vista (los valores van siempre con `?`, nunca pegados al texto).
4. **Otro día: leer** la vista por su nombre.
""")
py("""
a_mano = Path(tempfile.gettempdir()) / "ejemplo_a_mano.sqlite"
a_mano.unlink(missing_ok=True)

conexion = sqlite3.connect(a_mano)                                  # 1
conexion.execute("CREATE TABLE IF NOT EXISTS vistas "               # 2
                 "(nombre TEXT PRIMARY KEY, provincia TEXT, canton TEXT)")
conexion.execute("INSERT INTO vistas VALUES (?, ?, ?)",             # 3
                 ("Robos en Guayaquil", "09", "0901"))
conexion.commit()
conexion.close()

conexion = sqlite3.connect(a_mano)                                  # 4
print(conexion.execute("SELECT * FROM vistas WHERE nombre = ?", ("Robos en Guayaquil",)).fetchall())
conexion.close()
""")
md("""
### 4.2 Las vistas del tablero

La página Mapa tiene "Guardar esta vista" y "Mis vistas". Por dentro usa tres funciones de `geoia`
que hacen los mismos cuatro pasos de arriba, con tres cuidados más (están en los comentarios de la
celda).
""")
md("Con la base de práctica de §3.1 (en el tablero real es `gb.RUTA_VISTAS`): guardamos una vista con sus filtros en un diccionario, listamos las vistas y cargamos la que guardamos.")
ver_funcion("gb.guardar_vista", "gb.cargar_vista")
py("""
gb.guardar_vista("Hurtos en Quito", {"provincia": "17", "canton": "1701",
                                     "tipo_delito": "HURTO", "nivel": "calor"}, base)
display(gb.listar_vistas(base))
gb.cargar_vista("Hurtos en Quito", base)

# Lo mismo que §4.1 (abrir, crear la tabla, guardar, leer), con tres cuidados más:
# 1. Todos los filtros van juntos en un diccionario; a mano era una columna por filtro.
# 2. Guardar con un nombre que ya existe actualiza esa vista; a mano, el INSERT daba error.
# 3. El nombre se revisa: de 1 a 60 letras.
#
# La tabla de gb.listar_vistas: una fila por vista guardada.
#   nombre → el que usted le puso · provincia, canton, parroquia → códigos DPA (None = sin elegir)
#   tipo_delito y nivel → los otros filtros · guardada_el → fecha y hora en que se guardó
# Lo de abajo es gb.cargar_vista: los filtros de esa vista, listos para volver a ponerlos en la página.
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
for numero, pregunta in enumerate(gb.LISTA_DE_CHEQUEO, start=1):
    print(f"{numero}. {pregunta}")
""")
md("""
### 5.2 Una página mala, una buena… y la suya

Los puntos 1 a 5 se revisan **leyendo el código**; el 6 **ejecuta** la página con AppTest y cambia la
provincia. La página mala trae una "clave" **falsa**. `gb.mostrar_revision(página)` da los seis puntos
con ✔ o ✘:
""")
ver_funcion("gb.mostrar_revision")
py("""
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
from IPython.display import Markdown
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
