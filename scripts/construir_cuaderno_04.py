"""Genera notebooks/04_tableros.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_04.py .
    python scripts/construir_cuaderno_04.py . soluciones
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


def saber_mas(texto):
    md(f"<details>\n<summary><b>Para saber más</b> (notas para el expositor)</summary>\n\n"
       f"{texto.strip()}\n\n</details>")


def manos_a_la_obra(titulo, consigna, codigo):
    md(f"### ✏️ Manos a la obra: {titulo}\n\n{consigna.strip()}\n\n"
       "Cambie los valores en MAYÚSCULAS de la primera parte de la celda y vuelva a ejecutarla.")
    py(codigo)


# ============================================================== Portada
md("""
# Módulo 04 · Tableros en Streamlit

**GeoIA con Python** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

> "¿Cómo le muestro mis análisis al jefe sin mandarle un notebook?"

Un **tablero** junta en un solo lugar lo que construimos en los módulos 01 a 03: cada filtro
mueve los números y el mapa a la vez. Lo armamos con **Streamlit**, que convierte un archivo de
Python en una página web.

### Contenido
4.1 Estructura de la app: páginas, filtros, indicadores y secciones
4.2 Mapas conectados a los filtros (y el clic de vuelta)
- Memoria que sobrevive: una base de datos pequeña
4.3 Crear el tablero con IA… y revisarlo
4.4 La página del Asistente
- Taller final y cómo abrir el tablero

> Streamlit no corre dentro de un cuaderno. Aquí usamos **AppTest**, la herramienta de pruebas
> de Streamlit, que ejecuta una página y simula clics **sin abrir el navegador**. Al final
> abrimos el tablero de verdad.
""")
py("""
import sqlite3
import tempfile
import time
import warnings
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tablero as gb

warnings.filterwarnings("ignore")
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
PAGINAS = RAIZ / "app" / "pages"
EJEMPLOS = RAIZ / "app" / "ejemplos"
print("Listo: datos del curso encontrados.")
""")

# ============================================================== 4.1
md("""
## 4.1 Estructura de la app: páginas, filtros, indicadores y secciones

Un tablero se arma con cuatro piezas:

| Pieza | Qué es | En Streamlit |
| --- | --- | --- |
| **Páginas** | Pestañas del menú lateral | `st.Page` y `st.navigation` |
| **Filtros** | Lo que el usuario elige | `st.sidebar.selectbox`, `multiselect`, `slider` |
| **Indicadores** | Los números grandes de arriba | `st.metric` |
| **Secciones** | Cómo se acomoda la página | `st.columns`, `st.tabs`, `st.container` |

El menú del curso vive en un solo archivo, `app/main.py`:
""")
py("""
print((RAIZ / "app" / "main.py").read_text(encoding="utf-8").split("SECCIONES = ")[1][:900])
""")
md("""
### La regla de oro

**Cada vez que el usuario mueve un filtro, el archivo se vuelve a ejecutar de arriba abajo.**
Todo lo demás se entiende desde ahí.

> **Gancho:** "Streamlit es como el mesero que, cada vez que cambias el pedido, vuelve a cocinar
> todo el almuerzo. Por eso hay que enseñarle a guardar lo que ya está listo."

Lo medimos con una página de ejemplo (`app/ejemplos/regla_de_oro.py`) que lee las parroquias del
INEC. La ejecutamos tres veces **sin memoria guardada** y tres veces **con** `@st.cache_data`:
""")
py("""
def medir(usar_cache, veces=3, capa="parroquias"):
    app = AppTest.from_file(str(EJEMPLOS / "regla_de_oro.py"), default_timeout=120)
    app.session_state["usar_cache"] = usar_cache
    app.session_state["capa"] = capa
    tiempos = []
    for _ in range(veces):
        app.run()
        tiempos.append(round(app.session_state["segundos"], 3))
    return tiempos, app.session_state["ejecuciones"]

sin_memoria, _ = medir(False)
con_memoria, ejecuciones = medir(True)
pd.DataFrame({"ejecución": [1, 2, 3], "sin caché (s)": sin_memoria, "con caché (s)": con_memoria})
""")
md("""
Sin caché, **cada** ejecución vuelve a leer el archivo. Con `@st.cache_data`, la primera lee y
las siguientes son casi instantáneas: es el error número uno de quien empieza.

### Lo que sobrevive entre ejecuciones: `st.session_state`

Si todo se vuelve a ejecutar, ¿cómo recuerda el tablero lo que eligió el usuario? Con el
**estado de la sesión**, un diccionario que no se borra entre ejecuciones. La página de ejemplo
cuenta cuántas veces se ejecutó:
""")
py("""
print("Ejecuciones contadas en el estado de la sesión:", ejecuciones)
""")
saber_mas("""
- **Guardar lo que ya está listo:** `@st.cache_data` para leer las capas del INEC y los datos
  una sola vez. Sin esto, cada clic vuelve a leer el GeoPackage y el tablero se arrastra.
- **Recordar entre ejecuciones:** `st.session_state` guarda los filtros elegidos y, en el
  módulo 05, el historial del chat. Pero se **borra al cerrar el navegador**: para recordar de
  verdad hace falta una base de datos (más abajo).
- **Varias páginas:** `st.Page` y `st.navigation` en un archivo de entrada (`app/main.py`) es la
  forma que recomienda la documentación actual. La carpeta `pages/` automática es la antigua.
- **Separar lógica de pantalla:** la app solo llama funciones de `geoia`; así el agente del
  módulo 05 usa exactamente las mismas.
""")
manos_a_la_obra("¿cuánto ahorra la caché con otra capa?", """
Elija una capa del INEC y mida los tiempos con y sin caché. ¿Con cuál se nota más la diferencia?
""", """
CAPA = "cantones"   # ✏️ "provincias", "cantones" o "parroquias"

sin, _ = medir(False, capa=CAPA)
con, _ = medir(True, capa=CAPA)
print(f"{CAPA}: sin caché {sin} s · con caché {con} s")
""")
md("""
### Filtros en cadena: provincia → cantón → parroquia

Las opciones del segundo filtro dependen del primero. El tablero no las calcula: las pide a
`geoia`, que cruza **por código DPA leído como texto**.
""")
py("""
cantones = gb.opciones_cantones("Pichincha")
print(len(cantones), "cantones de Pichincha; todos empiezan con '17':",
      cantones["codigo"].str.startswith("17").all())
display(cantones.head())
gb.opciones_parroquias("1701").head()
""")
md("""
### Los indicadores de la página Resumen

`gb.indicadores` junta las cifras de los módulos 02 y 03: incidentes por pertenencia declarada,
tasa por 100 000 (solo por provincia, porque la población del INEC 2017 es provincial), el
delito más frecuente y los cajeros en verde del semáforo.
""")
py("""
gb.indicadores("Pichincha")
""")
md("Y así se ve la página Resumen, ejecutada con AppTest (sin navegador):")
py("""
resumen = AppTest.from_file(str(PAGINAS / "04_resumen.py"), default_timeout=240).run()
resumen.selectbox(key="provincia").set_value("Guayas").run()
pd.DataFrame([{"indicador": m.label, "valor": m.value} for m in resumen.metric])
""")
manos_a_la_obra("la cadena de filtros de su provincia", """
Elija una provincia: vea sus cantones, las parroquias del primer cantón y sus indicadores.
""", """
PROVINCIA = "Manabí"   # ✏️ nombre o código

cantones = gb.opciones_cantones(PROVINCIA)
primero = cantones.iloc[0]
print(f"{len(cantones)} cantones; el primero es {primero['nombre']} ({primero['codigo']})")
display(gb.opciones_parroquias(primero["codigo"]))
gb.indicadores(PROVINCIA)
""")

# ============================================================== 4.2
md("""
## 4.2 Mapas conectados a los filtros

El mapa es una pieza más del tablero: cuando cambio la provincia, el mapa se acerca y se vuelve a
pintar. Y se puede ir al revés: hago clic en una parroquia y los indicadores muestran solo esa
parroquia.

- **Del filtro al mapa:** el filtro recorta la capa y se dibuja lo que queda.
- **Del mapa al tablero:** el clic devuelve qué parroquia se tocó y eso se usa como filtro.

> **Gancho:** "Un mapa que no responde a los filtros es un póster. Bonito, pero de adorno."
""")
py("""
gb.mapa_tablero("Pichincha", "1701", nivel="parroquias")
""")
md("""
### El clic de vuelta

En el tablero, `st_folium` dibuja el mapa y devuelve qué se tocó. Le pedimos **solo** eso
(`returned_objects=["last_active_drawing"]`), para que la página no se vuelva a ejecutar cada vez
que se mueve o acerca el mapa. Lo que devuelve un clic se ve así:
""")
py("""
respuesta_de_un_clic = {"last_active_drawing": {"properties": {
    "codigo_parroquia": "170150", "nombre_visible": "Quito", "incidentes": 29454}}}
parroquia = gb.parroquia_desde_clic(respuesta_de_un_clic)
print("Parroquia tocada:", parroquia)
gb.indicadores("17", "1701", parroquia)
""")
md("""
AppTest no puede hacer clic dentro del mapa, pero sí poner la parroquia en el estado de la
sesión, que es exactamente lo que hace el clic:
""")
py("""
base = Path(tempfile.gettempdir()) / "vistas_clase.sqlite"   # base de práctica (no la del tablero)
base.unlink(missing_ok=True)
mapa = AppTest.from_file(str(PAGINAS / "04_mapa.py"), default_timeout=240)
mapa.session_state["ruta_vistas"] = str(base)
mapa.run()
mapa.selectbox(key="canton").set_value("Quito").run()
mapa.session_state["parroquia_clic"] = "170150"
mapa.run()
[(m.label, m.value) for m in mapa.metric]
""")
saber_mas("""
- **Librería:** `streamlit-folium` (`st_folium`) muestra los mapas de folium del módulo 2 (también
  `.explore()`); se reutilizan `mapa_coropletico` y `mapa_de_calor` de `geoia/operaciones.py`.
- **El clic de vuelta:** `st_folium` devuelve un diccionario con el último objeto tocado, el zoom
  y los límites visibles. Con `returned_objects` se le pide solo lo necesario.
- **Rendimiento:** geometrías simplificadas antes de dibujar (paso 4 del chequeo del módulo 1).
- **Coordenadas:** se dibuja en EPSG:4326; las distancias y áreas se calculan en EPSG:32717
  **dentro de `geoia`**, nunca en la app.
- **Alternativa:** `st.pydeck_chart` tiene selección nativa y maneja muchos puntos; el curso usa
  folium para no cambiar de herramienta.
""")
manos_a_la_obra("el mapa de su cantón", """
Elija provincia, cantón y tipo de mapa. ¿Qué cuenta el mapa de calor que no cuenta el coroplético?
""", """
PROVINCIA = "Guayas"         # ✏️
CANTON = "0901"              # ✏️ código de 4 dígitos, como texto (Guayaquil)
NIVEL = "parroquias"         # ✏️ "parroquias", "subcircuitos" o "calor"

gb.mapa_tablero(PROVINCIA, CANTON, nivel=NIVEL)
""")
manos_a_la_obra("simule un clic en otra parroquia", """
Elija una parroquia del cantón Quito y vea sus indicadores, como si la hubiera tocado en el mapa.
""", """
PARROQUIA = "CONOCOTO"   # ✏️ una parroquia del cantón Quito: "CALDERON (CARAPUNGO)", "TUMBACO"…
# (los barrios urbanos como Chillogallo están dentro de la parroquia "QUITO")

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

# ============================================================== SQLite
md("""
## Memoria que sobrevive: una base de datos pequeña

El estado de la sesión se **borra al cerrar el navegador**. Para que el tablero recuerde de un día
para otro hace falta guardar en un archivo: una **base de datos**. Usamos **SQLite**, que viene
incluida con Python: es un solo archivo, sin servidor.

Vamos a guardar **vistas**: un nombre y los filtros elegidos. Primero, a mano, en cuatro pasos:
""")
py("""
a_mano = Path(tempfile.gettempdir()) / "ejemplo_a_mano.sqlite"
a_mano.unlink(missing_ok=True)

conexion = sqlite3.connect(a_mano)                                  # 1. abrir (o crear) el archivo
conexion.execute("CREATE TABLE IF NOT EXISTS vistas "               # 2. crear la tabla
                 "(nombre TEXT PRIMARY KEY, provincia TEXT, canton TEXT)")
conexion.execute("INSERT INTO vistas VALUES (?, ?, ?)",             # 3. guardar (con ?)
                 ("Robos en Guayaquil", "09", "0901"))
conexion.commit()
conexion.close()

conexion = sqlite3.connect(a_mano)                                  # 4. otro día: leer
print(conexion.execute("SELECT * FROM vistas WHERE nombre = ?", ("Robos en Guayaquil",)).fetchall())
conexion.close()
""")
md("""
**Siempre con `?`**: nunca se arma la consulta pegando texto, porque un nombre como
`'; DROP TABLE vistas; --` borraría la tabla (*inyección SQL*).

En el tablero, la página **Mapa** tiene "Guardar esta vista" y "Mis vistas". Por dentro usa tres
funciones de `geoia`:
""")
py("""
# La base de práctica de arriba; en el tablero real es gb.RUTA_VISTAS
gb.guardar_vista("Hurtos en Quito", {"provincia": "17", "canton": "1701",
                                     "tipo_delito": "HURTO", "nivel": "calor"}, base)
display(gb.listar_vistas(base))
gb.cargar_vista("Hurtos en Quito", base)
""")
saber_mas("""
- **Qué se guarda:** solo filtros. Nunca datos de personas ni claves. El archivo del tablero
  (`datos/generados/vistas_tablero.sqlite`) no se sube al repositorio.
- **Si el archivo se daña,** `geoia` lo renombra a `.danado`, crea uno nuevo y avisa.
- **Las herramientas del agente no escriben** en esta base (regla 21.1).
- **Módulo 05:** aquí solo se ve la idea. Allí la base de datos guarda el **historial de las
  conversaciones** del agente y datos históricos.
""")
manos_a_la_obra("guarde y recupere su vista", """
Guarde una vista con su nombre y sus filtros, y recupérela como si fuera otro día.
""", """
NOMBRE_VISTA = "Mi primera vista"   # ✏️ de 1 a 60 caracteres
PROVINCIA = "Azuay"                 # ✏️

actualizada = gb.guardar_vista(NOMBRE_VISTA, {"provincia": PROVINCIA, "nivel": "parroquias"}, base)
print("Se actualizó una vista existente." if actualizada else "Vista nueva guardada.")
display(gb.listar_vistas(base))
gb.cargar_vista(NOMBRE_VISTA, base)
""")

# ============================================================== 4.3
md("""
## 4.3 Crear el tablero con IA… y revisarlo

No escribimos el tablero línea por línea: se lo pedimos a **Claude Code** con una especificación
clara. El trabajo del analista cambia de "escribir código" a **pedir bien y revisar bien**:

1. **Especificar:** qué páginas, qué filtros, qué mapa, qué funciones de `geoia` usar.
2. **Generar:** Claude Code escribe la página.
3. **Revisar:** con una lista de chequeo, no a ojo.
4. **Ajustar:** pedir cambios concretos ("el filtro de cantón debe depender de la provincia").

> **Gancho:** "La IA es un practicante muy rápido: hace en cinco minutos lo que tú en una tarde,
> pero alguien tiene que revisarle el trabajo antes de que llegue al gerente."

### La lista de chequeo
""")
py("""
for numero, pregunta in enumerate(gb.LISTA_DE_CHEQUEO, start=1):
    print(f"{numero}. {pregunta}")
""")
md("""
`gb.mostrar_revision` revisa cualquier página con esa lista y responde ✔ o ✘ en cada punto. Los
puntos 1 a 5 se revisan **leyendo el código**; el 6 **ejecuta** la página con AppTest y cambia la
provincia. Así se ve una página **mala** (la "clave" que trae es falsa):
""")
py("""
gb.mostrar_revision(EJEMPLOS / "pagina_mala.py");
""")
md("Y así, una página del tablero oficial:")
py("""
gb.mostrar_revision(PAGINAS / "04_mapa.py");
""")
md("### La especificación de ejemplo (la del taller)")
py("""
from IPython.display import Markdown
Markdown((EJEMPLOS / "especificacion_taller.md").read_text(encoding="utf-8"))
""")
saber_mas("""
- **Demo en vivo sugerida:** pedir a Claude Code una página nueva en clase, revisarla con la lista
  y encontrar al menos un error real.
- **Conexión con Spec Kit:** este módulo muestra el ciclo completo que usamos para construir el
  curso: constitución → especificación → plan → tareas → código.
- **Pruebas:** AppTest simula clics sin abrir el navegador; el curso tiene una prueba mínima por
  página (`tests/test_tablero.py`).
- **Claves:** la revisión nunca muestra una clave completa; si encuentra una real, hay que
  **revocarla**, no solo borrarla (ya pasó en el script 3.1 del curso anterior).
""")
manos_a_la_obra("revise otra página del tablero", """
Elija una página del tablero y revísela con la lista. ¿Todas pasan?
""", """
PAGINA = "03_tratamiento.py"   # ✏️ "01_introduccion.py", "02_operaciones.py", "04_resumen.py"…

gb.mostrar_revision(PAGINAS / PAGINA);
""")

# ============================================================== 4.4
md("""
## 4.4 La página del Asistente

Este módulo no crea herramientas del agente; deja lista la página **Asistente**, que se llena en
el módulo 05. Sin clave, muestra cómo activarla; con o sin clave, todavía no consulta ningún
modelo.
""")
py("""
asistente = AppTest.from_file(str(PAGINAS / "05_asistente.py"), default_timeout=60).run()
print(asistente.info[0].value)
""")

# ============================================================== Taller
md("""
## Taller final: pídale la página a Claude Code y revísela

1. Abra Claude Code en la carpeta del curso.
2. Péguele la especificación de ejemplo (arriba) y pídale: *"Crea la página
   `app/pages/04_taller_cajeros.py` siguiendo esta especificación"*.
3. Ejecute la celda de abajo. Si algún punto da ✘, pídale el ajuste **concreto** y vuelva a
   revisar.
4. Abra el tablero: la página aparece sola en la sección **Tablero** como "Taller: cajeros".

Mientras la página no exista, la revisión dice **pendiente**.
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

¿Qué ajuste tuvo que pedirle a la IA, y por qué? Escríbalo en una frase: se comenta en clase.
""")
saber_mas("""
- **Sin Claude Code:** la página se puede escribir a mano o partir de
  `app/ejemplos/cajeros_por_institucion.py`; la revisión es la misma.
- **Errores típicos que aparecen:** leer `Cajeros_2020.xlsx` directamente (punto 2), olvidar
  `@st.cache_data` (punto 1) y un filtro de institución que no depende de la provincia (punto 6).
""")

# ============================================================== Cierre
md("""
## Cómo abrir el tablero

En la terminal, desde la carpeta del curso (con el entorno activado):

```
streamlit run app/main.py
```

Se abre el navegador con el menú: **Datos**, **Tablero**, **Asistente** y **Análisis**.

**¿Y publicarlo en la nube?** Es **opcional** y no es parte del curso: se puede (el expositor lo
muestra), pero las claves irían en los *secretos* del servicio y las bases del curso no son
públicas. La guía está en `app/PUBLICAR_EN_LA_NUBE.md`.

## Cierre

El tablero ya muestra todo lo construido. En el **módulo 05**, la página **Asistente** se vuelve
un chat: el gerente pregunta en español y un agente responde con las mismas funciones de `geoia`.

## Glosario

| Término | Definición sencilla |
| --- | --- |
| Tablero | Página web con filtros, indicadores y mapas que se usa sin código |
| Regla de oro | Con cada cambio, la página se vuelve a ejecutar de arriba abajo |
| Caché (`st.cache_data`) | Memoria que guarda lo ya calculado entre ejecuciones |
| Estado de la sesión | Lo que el tablero recuerda mientras el navegador está abierto |
| Filtros en cadena | Filtros cuyas opciones dependen del anterior |
| Clic de vuelta | Tocar el mapa para filtrar el resto del tablero |
| SQLite | Base de datos de un solo archivo, incluida con Python |
| Inyección SQL | Ataque que mete órdenes en una consulta armada con texto |
| AppTest | Herramienta que ejecuta una página y simula clics sin navegador |
| Lista de chequeo | Los 6 puntos para revisar una página generada con IA |

## Bibliografía

- Documentación de Streamlit: páginas y navegación, caché, estado de la sesión y AppTest.
  docs.streamlit.io
- streamlit-folium: documentación de `st_folium`.
- Documentación de `sqlite3` en la biblioteca estándar de Python.

**Datos:** incidentes simulados; población INEC 2017; cajeros modificados por el autor; capas del
INEC y SEMPLADES.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("04_tableros_soluciones.ipynb" if SOLUCIONES
                                 else "04_tableros.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
