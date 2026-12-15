"""Genera notebooks/06_accesibilidad.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_06.py .
    python scripts/construir_cuaderno_06.py . soluciones

Rehecho el 13 dic 2026 con el estilo del módulo 05:
- Una idea por celda. Cada función nueva se explica la primera vez que aparece, con cada
  argumento; si se repite, ya no.
- Primero se ve cómo vienen los datos (🗂️ con filas reales); después se cuenta o se calcula a
  mano; recién al final, la función del curso y una tabla de qué agrega.
- 🔍 Primero con poquitos (la red de juguete, una ruta, una esquina, tres sectores) y 📦 después
  con todos.
- Tres niveles de resumen antes del código: nivel 1 (una frase), nivel 2 (problema → solución
  numerado), nivel 3 (estrategia en pasos y el código de la función a un clic).
- La clase dura 1 hora: §1 a §4 en clase; los «Manos a la obra», el agente y el taller, en casa.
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


def ver_funcion(*funciones):
    """Aviso para las funciones principales: quien quiera, ve su código; quien no, sigue."""
    lista = " · ".join(f"`ver_codigo({f})`" for f in funciones)
    md(f"> 🔎 **Ver la función:** escriba {lista} en una celda nueva.")


def manos_a_la_obra(titulo, consigna, codigo):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS."""
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
    py(codigo)


# ══════════════════════════════════════════════════════════════════════════ Portada
md("""
# Módulo 06 · Accesibilidad y cobertura

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 06. Las definiciones (qué es una red, cómo busca
Dijkstra la ruta, qué es una isócrona) están en la presentación; aquí está **cómo se hace**. Cada
lámina dice a qué sección venir (📓 **Cuaderno §N**).

| § | Sección | En clase | ✏️ En casa |
| --- | --- | --- | --- |
| 0 | Preparar el entorno | ✔ | — |
| 1 | Las calles como red | ✔ | — |
| 2 | La ruta más corta | ✔ | ✏️ Su propia ruta (también en auto) |
| 3 | Isócronas: lo alcanzable en X minutos | ✔ | ✏️ La isócrona de su lugar |
| 4 | Población cubierta y zonas desatendidas | ✔ | ✏️ Otro servicio, otro modo |
| 5 | 🧩 Taller: ¿dónde pondría la próxima UPC? | — | 🧩 Con revisión automática |

**Cómo leer este cuaderno:** cada idea empieza con un ejemplo pequeño (🔍) y después usa toda la
ciudad (📦). Antes de cada función del curso, el mismo cálculo se hace a mano. Los comentarios
(`# …`) dicen qué hace cada línea; cada función se explica **la primera vez** que aparece.

Las calles de Quito urbano (OpenStreetMap) y la población del Censo 2022 ya están en
`datos/publicos/`: nada se descarga en clase.
""")

# ══════════════════════════════════════════════════════════════════════════ §0
md("""
## 0. Preparar el entorno

| Librería | Para qué sirve hoy |
| --- | --- |
| `networkx` (`nx`) | Redes: armar una red, el camino más corto y lo alcanzable desde un punto |
| `osmnx` (`ox`) | Las calles de OpenStreetMap como red: pasarlas a tablas y buscar la esquina más cercana |
| `geopandas` (`gpd`) y `shapely` | Tablas con geometría, áreas y distancias (módulo 02) |
| `geoia.accesibilidad` (`ga6`) | Las funciones del curso: cargar la red, ruta, isócrona y cobertura |
""")
py(r'''
import warnings

import geopandas as gpd
import matplotlib.pyplot as plt
import networkx as nx
import osmnx as ox
import pandas as pd
import shapely

from geoia import accesibilidad as ga6

warnings.filterwarnings("ignore")                 # sin avisos técnicos


def ver_codigo(funcion):                          # muestra, con colores, el código de una función del curso
    import inspect
    from IPython.display import Markdown
    return Markdown("```python\n" + inspect.getsource(funcion) + "\n```")
''')

# ══════════════════════════════════════════════════════════════════════════ §1
md("""
## 1. Las calles como red

Una **red** son esquinas (**nodos**) unidas por tramos de calle (**aristas**); cada tramo tiene un
**peso**: metros o minutos (lámina «Las calles como red»).

### 1.1 🔍 Una red de juguete: cinco esquinas

**Qué queremos:** armar a mano la red de la lámina de Dijkstra y pedirle el camino de menos metros
de **A** a **E**.

1. **Una red vacía** → `nx.Graph()`.
2. **Agregarle los tramos** con su peso → `add_edge`.
3. **Dibujarla** con el peso escrito sobre cada tramo → `nx.draw` y `nx.draw_networkx_edge_labels`.
4. **Pedirle el camino más corto** → `nx.shortest_path`.
""")
py(r'''
# 1 · Una red vacía: todavía no tiene esquinas ni tramos
juguete = nx.Graph()                              # nx.Graph(): crea la red; cada tramo va en los dos sentidos

# 2 · Los tramos. La primera línea, explicada:
juguete.add_edge(
    "A",                                          # la esquina de un extremo (si no existe, la crea)
    "B",                                          # la esquina del otro extremo
    metros=300,                                   # el PESO del tramo; el nombre "metros" lo elegimos nosotros
)
juguete.add_edge("B", "C", metros=200)            # las demás, igual
juguete.add_edge("C", "E", metros=150)
juguete.add_edge("B", "E", metros=400)
juguete.add_edge("A", "D", metros=250)
juguete.add_edge("D", "C", metros=600)

print("Esquinas:", list(juguete.nodes))           # .nodes: las esquinas que se crearon
print("Tramos:  ", list(juguete.edges))           # .edges: los pares de esquinas unidas
''')
md("""
Para dibujarla hacen falta dos cosas que la red no sabe: **dónde** poner cada esquina y **qué**
escribir sobre cada tramo. Primero se ve qué se va a escribir:
""")
py(r'''
# 3a · Los pesos de todos los tramos, en un diccionario {(esquina, esquina): peso}
pesos = nx.get_edge_attributes(
    juguete,                                      # la red
    "metros",                                     # el nombre del peso que pusimos en add_edge
)
print(pesos)                                      # {('A', 'B'): 300, ('A', 'D'): 250, …}
''')
py(r'''
# 3b · Dónde se dibuja cada esquina: (x, y) en una cuadrícula inventada; no son coordenadas reales
posicion = {
    "A": (0, 0),
    "B": (1, 0),
    "C": (2, 0),
    "D": (1, -1),
    "E": (2, 1),
}

nx.draw(
    juguete,                                      # la red
    posicion,                                     # dónde va cada esquina
    with_labels=True,                             # escribir el nombre de la esquina (A, B…) en el círculo
    node_color="#f2c14e",                         # color de los círculos
    node_size=700,                                # tamaño de los círculos
)
nx.draw_networkx_edge_labels(                     # escribe un texto sobre cada tramo
    juguete,
    posicion,                                     # las mismas posiciones, para que el texto caiga en su tramo
    edge_labels=pesos,                            # qué escribir: el diccionario de pesos de 3a
)
plt.show()
''')
py(r'''
# 4 · El camino más corto de A a E (Dijkstra, como en la lámina)
camino = nx.shortest_path(
    juguete,                                      # la red
    "A",                                          # de dónde sale
    "E",                                          # a dónde llega
    weight="metros",                              # qué peso sumar; sin weight, cuenta tramos y no metros
)
metros = nx.shortest_path_length(juguete, "A", "E", weight="metros")   # lo mismo, pero devuelve el total
print(camino, "→", metros, "m")

# A → B → C → E suma 300 + 200 + 150 = 650 m. A → B → E tiene menos tramos pero suma 700 m:
# gana el de menos PESO, no el de menos esquinas.
''')

md("""
### 1.2 📦 La red de Quito urbano: cómo viene

**Qué queremos:** abrir la red de verdad y ver qué trae.

1. **Leerla del disco** → `ga6.cargar_red`. Es la misma clase de objeto que `juguete`, pero con
   miles de esquinas.
2. **Verla como tablas** → `ox.graph_to_gdfs` la parte en dos: una tabla de esquinas y una de
   tramos.
""")
py(r'''
# ¿DE DÓNDE SALIÓ ESTA RED? (celda comentada, solo para leer: la red ya está descargada)
#
# Las calles son de OpenStreetMap, un mapa libre hecho por voluntarios. Se piden a su API gratis y
# sin clave (se llama Overpass). La librería osmnx hace la pregunta por nosotros. En tres líneas:

# centro = (-0.2203, -78.5126)
# pedacito = ox.graph_from_point(centro, dist=300, network_type="walk")
# ox.plot_graph(pedacito)

#   · centro       = la Plaza Grande: latitud, longitud
#   · dist         = cuántos metros alrededor del centro
#   · network_type = qué calles: "walk" (a pie) o "drive" (en auto)
# Resultado: unas 200 esquinas y 550 tramos, cada uno con su largo en metros.
#
# Con todo Quito se hizo igual, una sola vez: se descargó la red, se calcularon los minutos de cada
# tramo y se guardó en dos archivos, esquinas y tramos (carpeta datos/publicos/OSM/red_a_pie).
# ga6.cargar_red no descarga nada: lee esos dos archivos y vuelve a armar la red.
#
# Para probar: quite el # de las tres líneas. Si sale un error, la API está llena: espere y repita.
''')
py(r'''
# 1 · La red a pie de Quito urbano (OpenStreetMap), guardada en datos/publicos/OSM
red_a_pie = ga6.cargar_red(
    "a_pie",                                      # "a_pie" (con veredas, escaleras y calles peatonales) o "auto"
)
print("Esquinas:", red_a_pie.number_of_nodes())   # number_of_nodes(): cuántas esquinas
print("Tramos:  ", red_a_pie.number_of_edges())   # number_of_edges(): cuántos tramos
''')
py(r'''
# 2 · La red como dos tablas
esquinas, tramos = ox.graph_to_gdfs(red_a_pie)    # devuelve DOS tablas, en este orden: esquinas y tramos

# 🗂️ ESQUINAS: 68 289 filas, una por esquina. El índice (osmid) es el número de la esquina en OpenStreetMap.
#     osmid       x           y          geometry
#     254961962   -78.497608  -0.105544  POINT (-78.49761 -0.10554)
#   · x = longitud, y = latitud
esquinas.head(3)
''')
py(r'''
# 🗂️ TRAMOS: 193 802 filas, una por tramo. El índice dice de qué esquina (u) a qué esquina (v) va.
#     u          v           key  length  minutos  highway      geometry
#     254961962  1635238375  0    22.3    0.297    tertiary     LINESTRING (…)
#   · length  = el largo en metros (es el peso para la ruta más corta)
#   · minutos = el tiempo a pie: length ÷ 75 m por minuto (4,5 km/h). Es el peso para las isócronas
#   · highway = el tipo de vía: residential, footway (vereda o camino peatonal), primary (avenida)…
#   · key     = 0 casi siempre; 1 si hay dos tramos distintos entre las mismas dos esquinas
tramos.head(3)
''')
py(r'''
# ¿Cuánto se tarda en caminar un tramo, de una esquina a la siguiente?

# 1 · ¿Cuánto camina una persona en un minuto? Suponemos un paso normal: 4,5 km por hora
metros_por_hora = 4500                            # 4,5 km = 4 500 metros
metros_por_minuto = metros_por_hora / 60          # una hora tiene 60 minutos: 4 500 ÷ 60 = 75
print("Metros por minuto:", metros_por_minuto)

# 2 · El primer tramo: su largo ÷ lo que se camina en un minuto = los minutos
primero = tramos.iloc[0]                          # iloc[0]: la primera fila
minutos_tramo = primero["length"] / metros_por_minuto
print(f"{primero['length']:.1f} m ÷ 75 = {minutos_tramo:.3f} min   (la tabla dice {primero['minutos']:.3f})")

# 0,297 minutos son unos 18 segundos (0,297 × 60): lo que se tarda en cruzar ese tramo.
# ¿Para qué sirve? Sumando los minutos de cada tramo se sabe cuánto dura una ruta (§2) y hasta dónde
# se llega en 5 minutos (§3).
''')

md("""
### 1.3 Contar la red a mano

**Qué queremos:** cuántas esquinas, cuántos tramos y cuántos kilómetros de calle tiene Quito urbano.

1. **Esquinas y tramos** → las filas de cada tabla.
2. **Kilómetros** → sumar `length`. **Problema:** en la red, una calle de doble sentido aparece dos
   veces (de `u` a `v` y de `v` a `u`), y se contaría doble. **Solución:** quedarse con un tramo
   por cada par de esquinas.
""")
py(r'''
# 1 · Esquinas y tramos
print("Esquinas:", len(esquinas))
print("Tramos:  ", len(tramos))

# 2 · Kilómetros, sumando todo: cuenta doble las calles de ida y vuelta
print(f"Km (sumando todo):  {tramos['length'].sum() / 1000:,.0f}")
''')
py(r'''
# 2 · Kilómetros, contando cada calle una vez
tabla = tramos.reset_index()                      # reset_index: u y v pasan a ser columnas normales
tabla["esquina_1"] = tabla[["u", "v"]].min(axis=1)   # de las dos esquinas, el número menor…
tabla["esquina_2"] = tabla[["u", "v"]].max(axis=1)   # …y el mayor: así ida y vuelta quedan iguales
una_vez = tabla.drop_duplicates(                  # borra las filas repetidas…
    subset=["esquina_1", "esquina_2"],            # …mirando solo este par de columnas
)
print(f"Km (cada calle una vez): {una_vez['length'].sum() / 1000:,.0f}")
''')
md("""
**La función del curso** hace exactamente esto, para la red a pie y la de auto: `ga6.resumen_red`.
""")
py(r'''
resumen = pd.DataFrame([
    ga6.resumen_red("a_pie"),                     # devuelve un diccionario: modo, esquinas, tramos, km_de_calle
    ga6.resumen_red("auto"),
])
resumen

# A pie hay más del doble de esquinas que en auto: veredas, escaleras y calles peatonales.
# En auto, el peso en minutos sale del tipo de vía, SIN tráfico.
''')

md("""
### 1.4 🔍 Un pedacito: alrededor de la Plaza Grande

**Qué queremos:** ver la red sobre el mapa. Con 193 802 tramos el mapa sería ilegible, así que
recortamos un cuadrado de unas cuatro cuadras.

1. **Dónde está la Plaza Grande** → `ga6.ubicar` convierte un nombre o unas coordenadas en latitud
   y longitud.
2. **Recortar** → `.cx[oeste:este, sur:norte]` se queda con los tramos dentro de ese cuadrado.
3. **Dibujar** → `.explore`, como en el módulo 02.
""")
py(r'''
# 1 · La Plaza Grande
lat, lon, descripcion = ga6.ubicar(              # devuelve tres cosas: latitud, longitud y una descripción
    ga6.PLAZA_GRANDE,                             # acepta "lat, lon", el nombre de un hospital, UPC o colegio, o una dirección
)
print(lat, lon, descripcion)
''')
py(r'''
# 2 · Un cuadrado alrededor de la plaza
margen = 0.004                                    # en grados: 0,004° ≈ 450 m
oeste = lon - margen
este = lon + margen
sur = lat - margen
norte = lat + margen
cerca = tramos.cx[oeste:este, sur:norte]          # .cx[x desde:hasta, y desde:hasta]: recorta por coordenadas
print("Tramos en el cuadrado:", len(cerca))

# 3 · Al mapa: cada línea es un tramo; al pasar el mouse se ven su tipo, metros y minutos
cerca[["highway", "length", "minutos", "geometry"]].explore(
    color="#2c5d8a",                              # todas las líneas en azul
)
''')

# ══════════════════════════════════════════════════════════════════════════ §2
md("""
## 2. La ruta más corta

### 2.1 🔍 De la Plaza Grande al parque La Carolina, paso a paso

**Qué queremos:** lo mismo que A → E en la red de juguete, ahora en Quito.

1. **Los dos puntos no son esquinas.** La plaza y el parque son coordenadas; la red solo conoce
   esquinas → `ox.distance.nearest_nodes` busca la esquina más cercana a cada punto.
2. **El camino** → `nx.shortest_path`, igual que en 1.1. Devuelve una lista de números de esquina.
3. **De la lista a una tabla de tramos** → `ox.routing.route_to_gdf`, para sumar metros y minutos
   y dibujarla.
4. **Compararla con la línea recta** → la distancia del módulo 02 y el **cociente** red ÷ recta.
""")
py(r'''
# 1 · Los dos puntos y su esquina más cercana
lat_1, lon_1, _ = ga6.ubicar(ga6.PLAZA_GRANDE)    # _ : la descripción no la necesitamos
lat_2, lon_2, _ = ga6.ubicar(ga6.PARQUE_LA_CAROLINA)

esquina_1 = ox.distance.nearest_nodes(
    red_a_pie,                                    # la red donde buscar
    lon_1,                                        # X = la LONGITUD (¡primero la longitud!)
    lat_1,                                        # Y = la latitud
)
esquina_2 = ox.distance.nearest_nodes(red_a_pie, lon_2, lat_2)

print("Esquina de la plaza: ", esquina_1)         # un número: el osmid de la tabla de esquinas
esquinas.loc[[esquina_1, esquina_2]]              # sus filas en la tabla: dónde quedan
''')
py(r'''
# 2 · El camino: una lista de esquinas, de la plaza al parque
camino = nx.shortest_path(red_a_pie, esquina_1, esquina_2, weight="length")   # length: los metros
print("Esquinas en el camino:", len(camino))
print("Las cuatro primeras:  ", camino[:4])
''')
py(r'''
# 3 · De la lista de esquinas a la tabla de sus tramos
tramos_ruta = ox.routing.route_to_gdf(
    red_a_pie,                                    # la red
    camino,                                       # la lista de esquinas del paso 2
    weight="length",                              # si hay dos tramos entre dos esquinas, toma el más corto
)
metros_red = tramos_ruta["length"].sum()
minutos = tramos_ruta["minutos"].sum()
print(f"Por las calles: {metros_red:,.0f} m · {minutos:.0f} minutos a pie")

tramos_ruta.explore(
    color="#c0392b",                              # rojo
    style_kwds={"weight": 5},                     # weight: el grosor de la línea
)
''')
py(r'''
# 4 · La línea recta (módulo 02): los dos puntos en metros (EPSG:32717) y la distancia entre ellos
puntos = gpd.GeoSeries(
    [shapely.Point(lon_1, lat_1), shapely.Point(lon_2, lat_2)],   # Point(longitud, latitud)
    crs=4326,                                     # vienen en grados
).to_crs(32717)                                   # a metros, para medir
metros_recta = puntos.iloc[0].distance(puntos.iloc[1])

cociente = metros_red / metros_recta
print(f"Línea recta: {metros_recta:,.0f} m")
print(f"Cociente:    {metros_red:,.0f} ÷ {metros_recta:,.0f} = {cociente:.2f}")

# 1,14: por las calles se camina un 14 % más que en línea recta.
''')

md("""
### 2.2 📦 Con la función del curso

`ga6.ruta_mas_corta` hace los cuatro pasos de 2.1 en una línea. Además:

| Qué agrega | Para qué |
| --- | --- |
| Acepta coordenadas, el nombre de un hospital, UPC o colegio, o una dirección | No hay que buscar latitud y longitud |
| `modo="auto"` | Usa la red de auto |
| `criterio="tiempo"` | Busca la más **rápida** (peso = minutos) en vez de la más corta |
| Avisa si un punto queda fuera de Quito urbano o lejos de toda calle | Evita rutas engañosas |
""")
ver_funcion("ga6.ruta_mas_corta")
py(r'''
ruta = ga6.ruta_mas_corta(
    ga6.PLAZA_GRANDE,                             # origen
    ga6.PARQUE_LA_CAROLINA,                       # destino
    modo="a_pie",                                 # "a_pie" o "auto"
)
ruta[["metros_red", "minutos", "metros_recta", "cociente"]]

# Los mismos números de 2.1: 7 574 m, 101 minutos, 6 640 m en línea recta y cociente 1,14.
''')
manos_a_la_obra("su propia ruta (también en auto)", """
**Objetivo:** medir una ruta que usted conozca, a pie y en auto.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `ORIGEN` y `DESTINO` (coordenadas de Google Maps: clic derecho sobre el mapa → copiar
   las coordenadas), `MODO` y `CRITERIO`.

**Qué debería ver:** los metros por las calles, los minutos y el cociente con la línea recta. En
auto, compare `CRITERIO = "distancia"` con `"tiempo"`: la más rápida puede ser más larga, porque va
por avenidas (sin tráfico).
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
ORIGEN = "Hospital Eugenio Espejo"
DESTINO = "-0.1807, -78.4678"
MODO = "a_pie"            # o "auto"
CRITERIO = "distancia"    # o "tiempo"

# --- de aquí para abajo no hace falta cambiar nada ---
mia = ga6.ruta_mas_corta(ORIGEN, DESTINO, MODO, CRITERIO)
print(mia[["metros_red", "minutos", "metros_recta", "cociente"]].iloc[0].to_dict())
mia.explore(color="#c0392b", style_kwds={"weight": 5})
''')

# ══════════════════════════════════════════════════════════════════════════ §3
md("""
## 3. Isócronas: lo alcanzable en X minutos

### 3.1 🔍 En la red de juguete: ¿hasta dónde llego con 500 m desde A?

**Qué queremos:** ya no un camino a un destino, sino **todas** las esquinas a las que se llega sin
pasar de un límite → `nx.single_source_dijkstra_path_length`: Dijkstra desde un solo origen, sin
destino, que se detiene en el límite.
""")
py(r'''
alcance = nx.single_source_dijkstra_path_length(
    juguete,                                      # la red
    "A",                                          # el origen
    cutoff=500,                                   # el límite: no seguir más allá de 500
    weight="metros",                              # qué peso sumar
)
print(alcance)                                    # {esquina: cuánto cuesta llegar}

# Con 500 m se llega a A (0), D (250), B (300) y C (500); E queda afuera (650).
# La isócrona es la mancha que envuelve esas esquinas.
''')

md("""
### 3.2 🔍 En Quito: 5 minutos a pie desde el Hospital Eugenio Espejo

**Qué queremos:** la misma línea en la red de Quito, con minutos en vez de metros, y después la
mancha.

1. **El origen** → la esquina más cercana al hospital (como en 2.1).
2. **Las esquinas alcanzables** → `nx.single_source_dijkstra_path_length` con `cutoff=5` y
   `weight="minutos"`.
3. **Ponerlas en el mapa** → buscar esas esquinas en la tabla `esquinas` (1.2).
4. **La mancha** → el polígono que las envuelve: `.union_all()` junta los puntos en uno solo y
   `.convex_hull` lo rodea con una «liga elástica» (la isócrona convexa).
5. **Compararla con el círculo** del mismo tiempo: radio = 75 m por minuto × 5 minutos = 375 m.
""")
py(r'''
# 1 · El origen
lat_h, lon_h, _ = ga6.ubicar("Hospital Eugenio Espejo")
origen = ox.distance.nearest_nodes(red_a_pie, lon_h, lat_h)

# 2 · Las esquinas a 5 minutos o menos
tiempos = nx.single_source_dijkstra_path_length(red_a_pie, origen, cutoff=5, weight="minutos")
print("Esquinas alcanzables:", len(tiempos))

tiempos = pd.Series(tiempos)                      # el diccionario como columna: índice = esquina, valor = minutos
tiempos.head(3)
''')
py(r'''
# 3 · Sus filas en la tabla de esquinas: así tienen geometría y se pueden dibujar
alcanzadas = esquinas.loc[tiempos.index].copy()   # .loc[lista]: las filas de esas esquinas
alcanzadas["minutos"] = tiempos                   # cuántos minutos se tarda en llegar a cada una

alcanzadas.explore(
    column="minutos",                             # el color según los minutos
    cmap="viridis_r",                             # amarillo = cerca, morado = lejos
    marker_kwds={"radius": 4},                    # tamaño de los puntos
)
''')
py(r'''
# 4 · La mancha que las envuelve
todas_juntas = alcanzadas.union_all()             # union_all(): los 62 puntos como un solo objeto
mancha = todas_juntas.convex_hull                 # convex_hull: el polígono más simple que los rodea

mancha = gpd.GeoSeries([mancha], crs=4326).to_crs(32717)   # como GeoSeries y en metros, para medir y dibujar

# 5 · El círculo del mismo tiempo (el buffer del módulo 02)
# El 75 es el de 1.2: a 4,5 km por hora se caminan 75 metros en un minuto. En 5 minutos, 75 × 5 = 375 m
radio = 75 * 5
hospital = gpd.GeoSeries([shapely.Point(lon_h, lat_h)], crs=4326).to_crs(32717)   # en metros
circulo = hospital.buffer(radio)

print(f"Círculo:  {circulo.area.iloc[0] / 1_000_000:.2f} km²")   # área en m² ÷ 1 000 000 = km²
print(f"Isócrona: {mancha.area.iloc[0] / 1_000_000:.2f} km²")

mapa = circulo.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.1})   # azul: el círculo
mancha.explore(m=mapa, color="#c0392b")           # rojo: lo que se alcanza caminando

# El círculo promete 0,44 km²; caminando se llega a mucho menos: la mancha no es un círculo,
# se estira por donde las calles siguen y se corta donde no hay paso.
''')

md("""
### 3.3 📦 Con la función del curso: 5, 10 y 15 minutos

`ga6.isocrona` hace los pasos de 3.2 y además:

| Qué agrega | Para qué |
| --- | --- |
| Varios tiempos a la vez (`[5, 10, 15]`) | Anillos anidados en un solo mapa |
| Polígono **cóncavo** (ajustado) por defecto | La convexa exagera: rellena huecos a los que no se llega |
| `area_km2` y `area_buffer_km2` | Compara cada anillo con su círculo |
| `modo="auto"` | Lo alcanzable en auto (sin tráfico) |
""")
ver_funcion("ga6.isocrona")
py(r'''
anillos = ga6.isocrona(
    "Hospital Eugenio Espejo",                    # el punto: nombre, coordenadas o dirección
    [5, 10, 15],                                  # los minutos: un número o una lista
)
display(anillos[["minutos", "area_km2", "area_buffer_km2"]])
anillos.explore(column="minutos", cmap="viridis_r", style_kwds={"fillOpacity": 0.3})

# area_buffer_km2 es el círculo del mismo tiempo (75 m por minuto × 15 = 1 125 m de radio).
# A 15 minutos, la isócrona es la mitad del círculo: el buffer promete el doble de lo que se camina.
''')
manos_a_la_obra("la isócrona de su lugar", """
**Objetivo:** ver hasta dónde se llega desde un lugar que usted conozca.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `PUNTO`, `MINUTOS` y `MODO`.

**Qué debería ver:** anillos anidados; en auto, una mancha mucho más grande (y sin tráfico).
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
PUNTO = "-0.2203, -78.5126"
MINUTOS = [5, 10, 15]
MODO = "a_pie"   # o "auto"

# --- de aquí para abajo no hace falta cambiar nada ---
zona = ga6.isocrona(PUNTO, MINUTOS, MODO)
display(zona.drop(columns="geometry"))
zona.explore(column="minutos", cmap="viridis_r", style_kwds={"fillOpacity": 0.3})
''')

# ══════════════════════════════════════════════════════════════════════════ §4
md("""
## 4. Población cubierta y zonas desatendidas

La pregunta: **¿cuánta gente vive a 15 minutos caminando de una UPC?**

### 4.1 La población: cómo viene

El Censo 2022 del INEC no dice dónde vive cada persona: dice **cuántas personas viven en cada sector
censal**, el área más pequeña que publica (unas pocas manzanas).
""")
py(r'''
sectores = ga6.cargar_poblacion_sectores()        # Censo 2022, Quito urbano, un polígono por sector

# 🗂️ SECTORES: 4 758 filas, una por sector censal
#     codigo_sector  codigo_zona  poblacion  origen             geometry
#     "170150017007" "170150017"  221        INEC, Censo 2022   POLYGON (…)
#     "170150017005" "170150017"  557        INEC, Censo 2022   POLYGON (…)
#   · codigo_sector: 12 dígitos (provincia 2 + cantón 2 + parroquia 2 + zona 3 + sector 3)
#   · codigo_zona:   los 9 primeros; una zona agrupa unos 10 sectores
print("Sectores:", len(sectores))
print("Personas:", sectores["poblacion"].sum())
print("Promedio por sector:", round(sectores["poblacion"].mean()))   # 1 775 989 ÷ 4 758 = 373
sectores.head(3)
''')

md("""
### 4.2 🔍 Una UPC y tres sectores

**Qué queremos:** cuánta gente de tres sectores vive a 15 minutos a pie de la UPC de Santo Domingo.

1. **La mancha de 15 minutos** → `ga6.isocrona` (3.3), pasada a metros para medir áreas.
2. **Tres sectores**: uno adentro, uno cortado por el borde y uno afuera.
3. **Qué parte de cada sector queda adentro** → el área de su pedazo adentro ÷ su área total.
4. **Cuánta gente cuenta** → población × esa fracción. **Supuesto:** la gente está repartida pareja
   dentro del sector.
""")
py(r'''
# 1 · La mancha de 15 minutos de la UPC
mancha_upc = ga6.isocrona("Policia Comunitaria Santo Domingo", 15).to_crs(32717)   # 32717: metros

# 2 · Tres sectores
codigos = ["170150237005", "170150235006", "170150257002"]
tres = sectores[sectores["codigo_sector"].isin(codigos)].to_crs(32717)   # isin: los que están en la lista

mapa = mancha_upc.explore(style_kwds={"fillOpacity": 0.15})
tres.explore(m=mapa, color="green")               # m=mapa: dibuja encima del mapa anterior
''')
py(r'''
# 3 · Qué parte de cada sector queda adentro
pedazo_adentro = tres.intersection(mancha_upc.geometry.iloc[0])   # intersection: el pedazo del sector dentro de la mancha
tres["fraccion"] = (pedazo_adentro.area / tres.area).round(2)   # área adentro ÷ área total: de 0 a 1

# 4 · Cuánta gente cuenta
tres["poblacion_cubierta"] = (tres["poblacion"] * tres["fraccion"]).round()
tres[["codigo_sector", "poblacion", "fraccion", "poblacion_cubierta"]]

# fraccion 1   → todo adentro: cuenta toda su gente (335)
# fraccion 0,5 → la mitad adentro: cuenta la mitad (188 de 376)
# fraccion 0   → afuera de ESTA UPC; con todas las UPC (abajo) puede quedar cubierto por otra.
''')

md("""
### 4.3 🔍 Varias UPC a la vez, en la red de juguete

Con 182 UPC no se hacen 182 isócronas: Dijkstra puede salir de **todas a la vez** y anotar, para
cada esquina, cuánto falta para la UPC **más cercana** → `nx.multi_source_dijkstra_path_length`.
""")
py(r'''
# Dos UPC inventadas, en A y en E: ¿qué esquinas quedan a 300 m o menos de alguna?
cerca_de_alguna = nx.multi_source_dijkstra_path_length(
    juguete,
    {"A", "E"},                                   # los orígenes: un conjunto de esquinas
    cutoff=300,
    weight="metros",
)
print(cerca_de_alguna)

# A y E valen 0 (ahí están las UPC); C queda a 150 de E; D a 250 de A; B a 300 de A.
# Todas quedan cubiertas, aunque ninguna UPC sola llega a todas.
''')

md("""
### 4.4 📦 Toda la ciudad: `ga6.cobertura`

**Qué hace por dentro**, en tres pasos (lámina «Población cubierta: tres pasos»):

1. **¿A qué calles se llega?** Dijkstra desde las 182 UPC a la vez (4.3), con `cutoff=15` minutos.
2. **¿Qué casas quedan cerca de esas calles?** La ciudad se cubre con puntos cada 50 m, como casas
   de muestra. Un punto está cubierto si tiene una calle alcanzada a menos de 60 m (media cuadra).
3. **¿Cuánta gente?** En cada sector, el % de sus puntos cubiertos × su población, como la
   `fraccion` de 4.2. Se suma toda la ciudad.

Los puntos reemplazan a recortar 4 758 polígonos: dan el mismo resultado (77,1 % frente a 77,2 %)
en unos 4 segundos.
""")
ver_funcion("ga6.cobertura")
py(r'''
upc = ga6.cobertura(
    "upc",                                        # el servicio: "upc", "hospitales" o "colegios"
    15,                                           # los minutos
    "a_pie",                                      # el modo
)
print("UPC en Quito urbano:     ", upc["puntos"])
print("Personas en total:       ", upc["poblacion_total"])
print("A 15 min de alguna UPC:  ", upc["poblacion_cubierta"])
print("A más de 15 min:         ", upc["poblacion_no_cubierta"])
print("Porcentaje cubierto:     ", upc["porcentaje"], "%")

# Unas 3 de cada 4 personas (77,1 %) viven a 15 minutos a pie de una UPC; 407 424 no.
''')

md("""
### 4.5 Las zonas desatendidas

**Qué queremos:** **dónde** vive la gente sin UPC cerca. Un sector es muy pequeño para leerlo en un
mapa; se agrupan en **zonas censales** (unos 10 sectores).

1. **Juntar los sectores por zona** → `groupby("codigo_zona")` y sumar.
2. **El % cubierto de cada zona** → cubierta ÷ población.
3. **Las que tienen 0 %** → ahí iría la próxima UPC.
""")
py(r'''
por_sector = upc["sectores"]                      # la tabla de sectores con poblacion_cubierta (de ga6.cobertura)

# 1 · Por zona
por_zona = por_sector.groupby("codigo_zona")[["poblacion", "poblacion_cubierta"]].sum()

# 2 · El % cubierto
por_zona["porcentaje"] = (100 * por_zona["poblacion_cubierta"] / por_zona["poblacion"]).round(1)

# 3 · Las de 0 %
sin_upc = por_zona[por_zona["porcentaje"] == 0]
print("Zonas con 0 % cubierto:", len(sin_upc))
print("Personas en ellas:     ", round(sin_upc["poblacion"].sum()))
''')
md("""
**La función del curso** `ga6.zonas_desatendidas` hace lo mismo, ordena de más a menos gente sin
cobertura y trae el polígono de cada zona. `ga6.mapa_cobertura` las dibuja.
""")
py(r'''
peores = ga6.zonas_desatendidas(
    "upc", 15, "a_pie",                           # servicio, minutos y modo, como en cobertura
    cantidad=10,                                  # cuántas zonas mostrar
)
peores.drop(columns="geometry")

# codigo_zona             → la zona censal (9 dígitos); la 999 es el área dispersa (laderas casi vacías)
# poblacion               → cuánta gente vive en la zona
# poblacion_cubierta      → cuánta vive a 15 min o menos de una UPC
# poblacion_sin_cobertura → la diferencia: por eso está en la lista
# porcentaje_cubierto     → 0 % = ninguna calle de la zona está a 15 min de una UPC: candidata a una nueva
''')
py(r'''
ga6.mapa_cobertura("upc", 15)                     # azul: área cubierta · rojo: zonas desatendidas · puntos: UPC
''')
manos_a_la_obra("otro servicio, otro modo", """
**Objetivo:** comparar la cobertura de hospitales y colegios, a pie y en auto.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `SERVICIO`, `MINUTOS` y `MODO`.

**Qué debería ver:** el porcentaje cubierto y las 5 zonas con más gente sin cobertura.
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
SERVICIO = "hospitales"   # "upc", "hospitales" o "colegios"
MINUTOS = 15
MODO = "a_pie"            # o "auto"

# --- de aquí para abajo no hace falta cambiar nada ---
resultado = ga6.cobertura(SERVICIO, MINUTOS, MODO)
print(f"{resultado['porcentaje']} % cubierto")
ga6.zonas_desatendidas(SERVICIO, MINUTOS, MODO, cantidad=5).drop(columns="geometry")
''')

# ══════════════════════════════════════════════════════════════════════════ §5 · Taller
md("""
## 5. 🧩 Taller (en casa): ¿dónde pondría la próxima UPC?

**Parte A.** Responda con lo que aprendió (revisión ✔ / ✘ sin revelar el valor):
""")
py(r'''
for clave, pregunta in ga6.PREGUNTAS_TALLER.items():
    print(f"{clave}: {pregunta}")
''')
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Cada respuesta sale de una función del curso.")
    py(r'''
upc = ga6.cobertura("upc", 15, "a_pie")
RESPUESTAS = {
    "taller_1": upc["poblacion_cubierta"],
    "taller_2": ga6.cobertura("hospitales", 15, "a_pie")["porcentaje"],
    "taller_3": ga6.zonas_desatendidas("upc", 15, cantidad=1)["codigo_zona"].iloc[0],
    "taller_4": ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)["cociente"].iloc[0],
}
''')
else:
    py(r'''
RESPUESTAS = {
    "taller_1": ...,   # ✏️ personas
    "taller_2": ...,   # ✏️ porcentaje
    "taller_3": ...,   # ✏️ código de la zona censal (texto de 9 dígitos)
    "taller_4": ...,   # ✏️ cociente red / recta
}
''')
py(r'''
for ejercicio, respuesta in RESPUESTAS.items():
    ga6.revisar(ejercicio, respuesta)
''')
md("""
**Parte B.** Proponga **un** lugar para una UPC nueva. La revisión calcula cuánta gente que hoy vive
a más de 15 minutos a pie pasaría a estar cubierta. Da ✔ desde **10 000 personas nuevas**.

Pista: mire el mapa de zonas desatendidas (§4.5) y elija un punto **dentro** de una zona roja,
cerca de calles.
""")
if SOLUCIONES:
    py(r'''
PROPUESTA = "-0.0892, -78.5048"   # norte de Quito urbano, en una zona desatendida
''')
else:
    py(r'''
PROPUESTA = ...   # ✏️ "latitud, longitud" de su nueva UPC
''')
py(r'''
ga6.revisar_propuesta(PROPUESTA)
''')

md("""
## Para ir más lejos (en casa)

- **El agente:** las funciones de hoy ya son herramientas del agente (especialista
  **accesibilidad**: `ruta_mas_corta`, `isocrona`, `poblacion_cubierta`, `zonas_desatendidas`). En
  el chat del tablero (`streamlit run app/main.py`) se puede preguntar «¿cuánta gente vive a 15
  minutos a pie de un hospital?». La página **06 · Accesibilidad** junta servicio, modo y minutos
  con el mapa de cobertura.
- **Con tráfico:** con `GOOGLE_MAPS_API_KEY` en `.env`,
  `ga6.comparar_con_google(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)` compara los minutos sin
  tráfico con los de Google. Solo devuelve la tabla: las condiciones de Google no permiten guardar
  ni dibujar sus rutas fuera de Google Maps.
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
