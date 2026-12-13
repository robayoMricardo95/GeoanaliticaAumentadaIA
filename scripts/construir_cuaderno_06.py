"""Genera notebooks/06_accesibilidad.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_06.py .
    python scripts/construir_cuaderno_06.py . soluciones

- 🔍 Primero con poquitos, 📦 después con todos (constitución, regla 24.1): la ruta, la isócrona y
  la cobertura se hacen primero a mano con una ruta, una esquina o tres sectores, y después con la
  función del curso.
- Código sencillo (regla 24.2): networkx y geopandas directo; el porqué en comentarios del código.
- Sencillez ante todo (constitución v5.0.0, reglas 24 a 24.6): la clase dura 1 hora; el cuaderno
  se lee en unos 20 minutos. Las definiciones (red, Dijkstra, isócrona, cobertura y sus límites)
  están en la presentación; aquí, el cómo. Una red de juguete de cinco esquinas muestra el método
  antes de la red de Quito.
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


# ============================================================== Portada
md("""
# Módulo 06 · Accesibilidad y cobertura

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 06. Las definiciones (qué es una red, cómo busca
Dijkstra la ruta, qué es una isócrona y sus límites) están en la presentación; aquí está **cómo se
hace**. Cada lámina dice a qué sección venir (📓 **Cuaderno §N**).

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Las calles como red | — |
| 2 | La ruta más corta | ✏️ Su propia ruta |
| 3 | Isócronas: lo alcanzable en X minutos | ✏️ La isócrona de su lugar |
| 4 | Población cubierta y zonas desatendidas | ✏️ Otro servicio, otro modo |
| 5 | El agente y el tablero | — |
| 6 | Taller: ¿dónde pondría la próxima UPC? | 🧩 Taller con revisión automática |

**Cómo leer este cuaderno:** cada sección empieza con un ejemplo pequeño (🔍) y después usa la
función del curso con toda la ciudad (📦). Cómo leer cada resultado va en los comentarios del código
(`# …`). Las redes de calles de Quito urbano (OpenStreetMap) y la población del Censo 2022 ya están
en `datos/publicos/`: nada se descarga en clase.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

| Librería | Para qué sirve hoy |
| --- | --- |
| `networkx` | Redes: el camino más corto y lo alcanzable desde un punto (§1–§3) |
| `osmnx` | Las calles de OpenStreetMap como red: la esquina más cercana a un punto (§2–§3) |
| `geoia.accesibilidad` (`ga6`) | Las funciones del curso: ruta, isócrona y cobertura |
""")
py("""
import warnings

import geopandas as gpd
import matplotlib.pyplot as plt
import networkx as nx
import osmnx as ox
import pandas as pd
import shapely

from geoia import accesibilidad as ga6
from geoia.tools import HERRAMIENTAS_ACCESIBILIDAD

warnings.filterwarnings("ignore")                 # sin avisos técnicos


def ver_codigo(funcion):                          # muestra, con colores, el código de una función del curso
    import inspect
    from IPython.display import Markdown
    return Markdown("```python\\n" + inspect.getsource(funcion) + "\\n```")
""")

# ============================================================== §1
md("""
## 1. Las calles como red

Una **red** son esquinas (nodos) unidas por tramos (aristas); cada tramo tiene un **peso**: metros o
minutos (lámina «Las calles como red»).

### 1.1 🔍 Una red de juguete: cinco esquinas

Armamos la red a mano, la dibujamos y le pedimos el camino de menos metros de **A** a **E**.
""")
py("""
juguete = nx.Graph()                               # una red vacía
juguete.add_edge("A", "B", metros=300)             # add_edge(esquina, esquina, peso): un tramo
juguete.add_edge("B", "C", metros=200)
juguete.add_edge("C", "E", metros=150)
juguete.add_edge("B", "E", metros=400)
juguete.add_edge("A", "D", metros=250)
juguete.add_edge("D", "C", metros=600)

posicion = {"A": (0, 0), "B": (1, 0), "C": (2, 0), "D": (1, -1), "E": (2, 1)}   # dónde dibujar cada esquina
nx.draw(juguete, posicion, with_labels=True, node_color="#f2c14e", node_size=700)
nx.draw_networkx_edge_labels(juguete, posicion, edge_labels=nx.get_edge_attributes(juguete, "metros"))
plt.show()

camino = nx.shortest_path(juguete, "A", "E", weight="metros")          # Dijkstra: el de menos metros
metros = nx.shortest_path_length(juguete, "A", "E", weight="metros")
print(camino, metros, "m")

# A → B → C → E suma 300 + 200 + 150 = 650 m. A → B → E tiene menos tramos pero suma 700 m:
# el camino más corto es el de menos PESO, no el de menos esquinas.
""")
md("""
### 1.2 📦 La red de Quito urbano

La misma idea, con casi 200 000 tramos. Cada tramo sabe su largo (`length`, en metros) y su tiempo
(`minutos`): a pie se camina a 4,5 km/h; en auto, la velocidad sale del tipo de vía, **sin tráfico**.
Dibujamos solo los tramos alrededor de la Plaza Grande.
""")
py("""
red_a_pie = ga6.cargar_red("a_pie")                # se lee del disco, no se descarga
red_auto = ga6.cargar_red("auto")
display(pd.DataFrame([ga6.resumen_red("a_pie"), ga6.resumen_red("auto")]))

_, tramos = ox.graph_to_gdfs(red_a_pie)            # la red como tabla: un tramo por fila
lat, lon, _ = ga6.ubicar(ga6.PLAZA_GRANDE)
cerca = tramos.cx[lon - 0.004:lon + 0.004, lat - 0.004:lat + 0.004]   # .cx[…]: un cuadrado de unas 4 cuadras
cerca[["highway", "length", "minutos", "geometry"]].explore(color="#2c5d8a")

# La red a pie tiene más tramos que la de auto: veredas, gradas y calles peatonales.
""")

# ============================================================== §2
md("""
## 2. La ruta más corta

### 2.1 🔍 A mano: de la Plaza Grande al parque La Carolina, a pie

Lo mismo que en la red de juguete, con dos pasos más: buscar la **esquina más cercana** a cada punto
y sumar los tramos del camino.
""")
py("""
lat_1, lon_1, _ = ga6.ubicar(ga6.PLAZA_GRANDE)
lat_2, lon_2, _ = ga6.ubicar(ga6.PARQUE_LA_CAROLINA)
esquina_1 = ox.distance.nearest_nodes(red_a_pie, lon_1, lat_1)   # la esquina más cercana (primero longitud)
esquina_2 = ox.distance.nearest_nodes(red_a_pie, lon_2, lat_2)
camino = nx.shortest_path(red_a_pie, esquina_1, esquina_2, weight="length")   # Dijkstra, como en A → E
tramos_ruta = ox.routing.route_to_gdf(red_a_pie, camino, weight="length")     # los tramos del camino
print(f"{tramos_ruta['length'].sum():.0f} m · {tramos_ruta['minutos'].sum():.0f} minutos")

# Unos 7,6 km y 101 minutos caminando: la suma de los tramos del camino.
""")
md("""
### 2.2 📦 Con la función del curso

`ga6.ruta_mas_corta` hace lo mismo y agrega la línea recta y el **cociente** red ÷ recta. Acepta
coordenadas, el nombre de un hospital, UPC o colegio, o una dirección de Quito. Se ajusta con
`modo` (`"a_pie"` o `"auto"`) y `criterio` (`"distancia"` o `"tiempo"`).
""")
ver_funcion("ga6.ruta_mas_corta")
py("""
ruta = ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, modo="a_pie")
display(ruta[["metros_red", "minutos", "metros_recta", "cociente"]])
ruta.explore(color="#c0392b", style_kwds={"weight": 5})   # una línea gruesa y roja

# cociente = metros_red ÷ metros_recta: la ruta real es 1,14 veces la línea recta del módulo 02.
""")
md("En auto, la ruta de menos metros y la de menos minutos no siempre son la misma:")
py("""
en_auto = pd.concat([ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, "auto", criterio)
                     for criterio in ("distancia", "tiempo")])
en_auto[["criterio", "metros_red", "minutos"]]

# La de menos minutos es unos 70 m más larga, pero va por avenidas más rápidas. Sin tráfico.
""")
manos_a_la_obra("su propia ruta", """
**Objetivo:** medir una ruta que usted conozca.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `ORIGEN` y `DESTINO` (coordenadas de Google Maps: clic derecho sobre el mapa → copiar
   las coordenadas), `MODO` y `CRITERIO`.

**Qué debería ver:** los metros por las calles, los minutos y el cociente con la línea recta. Si un
punto queda fuera de Quito urbano, un mensaje lo explica.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
ORIGEN = "Hospital Eugenio Espejo"
DESTINO = "-0.1807, -78.4678"
MODO = "a_pie"            # o "auto"
CRITERIO = "distancia"    # o "tiempo"

# --- de aquí para abajo no hace falta cambiar nada ---
mia = ga6.ruta_mas_corta(ORIGEN, DESTINO, MODO, CRITERIO)
print(mia[["metros_red", "minutos", "metros_recta", "cociente"]].iloc[0].to_dict())
mia.explore(color="#c0392b", style_kwds={"weight": 5})
""")

# ============================================================== §3
md("""
## 3. Isócronas: lo alcanzable en X minutos

### 3.1 🔍 En la red de juguete: ¿hasta dónde llego con 500 m desde A?

En vez de un camino a un destino, todas las esquinas a las que se llega sin pasar de un límite.
""")
py("""
alcance = nx.single_source_dijkstra_path_length(juguete, "A", cutoff=500, weight="metros")
print(alcance)

# {esquina: metros para llegar}. Con 500 m se llega a A, D (250), B (300) y C (500); E queda afuera.
# La isócrona es la mancha que envuelve esas esquinas.
""")
md("""
### 3.2 🔍 En Quito: 5 minutos a pie desde el Hospital Eugenio Espejo

La misma línea, con minutos en lugar de metros; después, el polígono que envuelve las esquinas.
""")
py("""
lat, lon, _ = ga6.ubicar("Hospital Eugenio Espejo")
origen = ox.distance.nearest_nodes(red_a_pie, lon, lat)
tiempos = nx.single_source_dijkstra_path_length(red_a_pie, origen, cutoff=5, weight="minutos")
puntos = [shapely.Point(red_a_pie.nodes[n]["x"], red_a_pie.nodes[n]["y"]) for n in tiempos]
esquinas = gpd.GeoDataFrame({"minutos": list(tiempos.values())}, geometry=puntos, crs=4326)
mancha = gpd.GeoSeries([esquinas.union_all().convex_hull], crs=4326)   # el polígono que las envuelve
mapa = mancha.explore(style_kwds={"fillOpacity": 0.2})
esquinas.explore(m=mapa, column="minutos", cmap="viridis_r", marker_kwds={"radius": 4})

# Cada punto es una esquina a la que se llega en 5 minutos o menos; el color dice en cuántos.
# La mancha no es un círculo: se estira por donde las calles siguen y se corta donde no hay paso.
""")
md("""
### 3.3 📦 Con la función del curso: 5, 10 y 15 minutos

`ga6.isocrona` dibuja varios anillos a la vez, con un polígono más ajustado (cóncavo), y compara con
el círculo del mismo tiempo. Se ajusta con la lista de `minutos` y el `modo`.
""")
ver_funcion("ga6.isocrona")
py("""
anillos = ga6.isocrona("Hospital Eugenio Espejo", [5, 10, 15])
display(anillos[["minutos", "area_km2", "area_buffer_km2"]])
anillos.explore(column="minutos", cmap="viridis_r", style_kwds={"fillOpacity": 0.3})

# area_buffer_km2 es el círculo del mismo tiempo (4,5 km/h × 15 min = 1 125 m de radio).
# A 15 minutos, la isócrona es la mitad del círculo: el buffer promete el doble de lo que se camina.
""")
manos_a_la_obra("la isócrona de su lugar", """
**Objetivo:** ver hasta dónde se llega desde un lugar que usted conozca.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `PUNTO`, `MINUTOS` y `MODO`.

**Qué debería ver:** anillos anidados; en auto, una mancha mucho más grande (y sin tráfico).
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PUNTO = "-0.2203, -78.5126"
MINUTOS = [5, 10, 15]
MODO = "a_pie"   # o "auto"

# --- de aquí para abajo no hace falta cambiar nada ---
zona = ga6.isocrona(PUNTO, MINUTOS, MODO)
display(zona.drop(columns="geometry"))
zona.explore(column="minutos", cmap="viridis_r", style_kwds={"fillOpacity": 0.3})
""")

# ============================================================== §4
md("""
## 4. Población cubierta y zonas desatendidas

La pregunta: **¿cuánta gente vive a 15 minutos caminando de una UPC?** La población sale del Censo
2022 por sector censal (unas 400 personas por sector).

### 4.1 🔍 Una UPC y tres sectores

La isócrona de 15 minutos de la UPC de Santo Domingo y tres sectores: uno adentro, uno cortado por el
borde y uno afuera. Cada sector aporta su gente **en proporción a la parte que queda adentro**.
""")
py("""
sectores = ga6.cargar_poblacion_sectores()                                           # Censo 2022, por sector
mancha = ga6.isocrona("Policia Comunitaria Santo Domingo", 15).to_crs(32717)         # en metros, para medir áreas
tres = sectores[sectores["codigo_sector"].isin(["170150237005", "170150235006", "170150257002"])].to_crs(32717)
tres["fraccion"] = tres.intersection(mancha.geometry.iloc[0]).area / tres.area     # qué parte queda adentro
tres["poblacion_cubierta"] = (tres["poblacion"] * tres["fraccion"]).round()
display(tres[["codigo_sector", "poblacion", "fraccion", "poblacion_cubierta"]])
mapa = mancha.explore(style_kwds={"fillOpacity": 0.15})
tres.explore(m=mapa, column="fraccion", cmap="Greens", tooltip=["codigo_sector", "poblacion", "fraccion"])

# fraccion 1 → todo adentro: cuenta toda su gente · 0,5 → la mitad (supuesto: la gente está pareja)
# fraccion 0 → afuera de ESTA UPC; con todas las UPC (abajo) puede quedar cubierto por otra.
""")
md("""
### 4.2 📦 Todas las UPC y toda la ciudad

`ga6.cobertura` hace lo mismo para todas las UPC a la vez. Se ajusta con el `servicio` (`"upc"`,
`"hospitales"` o `"colegios"`), los `minutos` y el `modo`.
""")
ver_funcion("ga6.cobertura")
py("""
upc = ga6.cobertura("upc", 15, "a_pie")
{clave: upc[clave] for clave in ("puntos", "poblacion_total", "poblacion_cubierta", "porcentaje")}

# puntos → cuántas UPC hay · poblacion_cubierta → a 15 minutos o menos de alguna
# porcentaje → cubierta ÷ total: unas 3 de cada 4 personas
""")
md("""
### 4.3 Las zonas desatendidas

Las 10 zonas censales con más gente fuera de los 15 minutos, y el mapa: el área cubierta en azul, las
zonas desatendidas en rojo y las UPC como puntos.
""")
py("""
display(ga6.zonas_desatendidas("upc", 15, cantidad=10).drop(columns="geometry"))
ga6.mapa_cobertura("upc", 15)

# Una fila por zona censal, de más a menos gente sin cobertura. Las de 0 % no tienen ninguna calle a
# 15 minutos de una UPC: ahí iría la próxima.
""")
manos_a_la_obra("otro servicio, otro modo", """
**Objetivo:** comparar la cobertura de hospitales y colegios, a pie y en auto.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `SERVICIO`, `MINUTOS` y `MODO`.

**Qué debería ver:** el porcentaje cubierto y las 5 zonas con más gente sin cobertura.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
SERVICIO = "hospitales"   # "upc", "hospitales" o "colegios"
MINUTOS = 15
MODO = "a_pie"            # o "auto"

# --- de aquí para abajo no hace falta cambiar nada ---
resultado = ga6.cobertura(SERVICIO, MINUTOS, MODO)
print(f"{resultado['porcentaje']} % cubierto")
ga6.zonas_desatendidas(SERVICIO, MINUTOS, MODO, cantidad=5).drop(columns="geometry")
""")

# ============================================================== §5
md("""
## 5. El agente y el tablero

Las funciones de hoy ya son **herramientas** del agente (especialista **accesibilidad**): en el chat
del tablero se puede preguntar «¿cuánta gente vive a 15 minutos a pie de una UPC?». La página
**06 · Accesibilidad** del tablero (`streamlit run app/main.py` → Análisis) junta servicio, modo y
minutos con el mapa de cobertura. Las herramientas nuevas:
""")
py("""
for herramienta in HERRAMIENTAS_ACCESIBILIDAD:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")

# ============================================================== §6 · Taller
md("""
## 6. 🧩 Taller (en casa): ¿dónde pondría la próxima UPC?

**Parte A.** Responda con lo que aprendió (revisión ✔ / ✘ sin revelar el valor):
""")
py("""
for clave, pregunta in ga6.PREGUNTAS_TALLER.items():
    print(f"{clave}: {pregunta}")
""")
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Cada respuesta sale de una función del curso.")
    py("""
upc = ga6.cobertura("upc", 15, "a_pie")
RESPUESTAS = {
    "taller_1": upc["poblacion_cubierta"],
    "taller_2": ga6.cobertura("hospitales", 15, "a_pie")["porcentaje"],
    "taller_3": ga6.zonas_desatendidas("upc", 15, cantidad=1)["codigo_zona"].iloc[0],
    "taller_4": ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)["cociente"].iloc[0],
}
""")
else:
    py("""
RESPUESTAS = {
    "taller_1": ...,   # ✏️ personas
    "taller_2": ...,   # ✏️ porcentaje
    "taller_3": ...,   # ✏️ código de la zona censal (texto de 9 dígitos)
    "taller_4": ...,   # ✏️ cociente red / recta
}
""")
py("""
for ejercicio, respuesta in RESPUESTAS.items():
    ga6.revisar(ejercicio, respuesta)
""")
md("""
**Parte B.** Proponga **un** lugar para una UPC nueva. La revisión calcula cuánta gente que hoy vive
a más de 15 minutos a pie pasaría a estar cubierta. Da ✔ desde **10 000 personas nuevas**.

Pista: mire el mapa de zonas desatendidas (§4.3) y elija un punto **dentro** de una zona roja,
cerca de calles.
""")
if SOLUCIONES:
    py("""
PROPUESTA = "-0.0892, -78.5048"   # norte de Quito urbano, en una zona desatendida
""")
else:
    py("""
PROPUESTA = ...   # ✏️ "latitud, longitud" de su nueva UPC
""")
py("""
ga6.revisar_propuesta(PROPUESTA)
""")

md("""
## Para ir más lejos (en casa)

- **Con tráfico:** con `GOOGLE_MAPS_API_KEY` en `.env`,
  `ga6.comparar_con_google(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)` compara los minutos sin
  tráfico con los de Google (solo la tabla: por sus términos, no se guarda ni se dibuja).
- **Tres formas de dibujar la isócrona** (convexa, cóncava y por calles):
  `ga6.comparar_metodos_isocrona("Hospital Eugenio Espejo", 15)`.
- **Otra ciudad:** `python scripts/descargar_redes.py --canton 0101` baja las calles y
  `python scripts/preparar_censo.py --codigo 0101` prepara la población; después,
  `ga6.cargar_red("a_pie", zona="0101")`. El origen de cada dato queda en su `fuente.md`.

## Cierre

Hoy las calles dejaron de ser líneas: son una **red** que responde cuánto se tarda, hasta dónde se
llega y a cuánta gente se atiende. Los tiempos en auto son optimistas (sin tráfico).
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
nombre = "06_accesibilidad_soluciones.ipynb" if SOLUCIONES else "06_accesibilidad.ipynb"
destino = RAIZ / "notebooks" / nombre
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
