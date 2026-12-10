"""Genera notebooks/06_accesibilidad.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_06.py .
    python scripts/construir_cuaderno_06.py . soluciones

- 🔍 Primero con poquitos, 📦 después con todos (constitución, regla 24.1): la ruta, la isócrona y
  la cobertura se hacen primero a mano con una ruta, una esquina o tres sectores, y después con la
  función del curso.
- Código sencillo (regla 24.2): networkx y geopandas directo; el porqué en comentarios del código.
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

Este es el **cuaderno de práctica** del módulo 06. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Las calles como red | ✏️ Compare las dos redes |
| 2 | La ruta más corta y la más rápida | ✏️ Su propia ruta |
| 3 | Isócronas: lo alcanzable en X minutos | ✏️ La isócrona de su lugar |
| 4 | Población cubierta y zonas desatendidas | ✏️ Otro servicio, otro modo |
| 5 | El agente gana un especialista | — |
| 6 | La página del tablero | — |
| 7 | Sus propios insumos: otra ciudad, otra zona | ✏️ Prepare su zona |
| 8 | Taller: ¿dónde pondría la próxima UPC? | 🧩 Taller con revisión automática |

### Cómo leer este cuaderno

- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.
- **🔍 Primero con poquitos, 📦 después con todos.** Antes de usar la función del curso sobre toda la
  ciudad, el mismo cálculo a mano con una ruta, una esquina o tres sectores. Cómo leer cada resultado
  va en los comentarios del código (`# …`).

**Sin internet.** Las redes de calles de Quito urbano (OpenStreetMap) y la población del Censo
2022 por sector censal (INEC) ya vienen en `datos/publicos/`. Nada se descarga en clase.

**En casa (opcional):** los ✏️ **Manos a la obra** y el 🧩 **taller** son para practicar. Primero
ejecute la celda tal como viene y después cambie **solo los valores en MAYÚSCULAS**.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `osmnx` | Descargar calles de OpenStreetMap y trabajar con ellas como red | Esquina más cercana a un punto, dibujar una ruta (§1–§2) |
| `networkx` | Algoritmos de redes: caminos más cortos, alcances | Dijkstra desde uno o varios orígenes (§2–§4) |
| `shapely` | Geometrías: envolventes, buffers, uniones | Dibujar las isócronas (§3) |
| `pyarrow` | Leer y escribir GeoParquet, un formato compacto | Las redes se guardan así (§1, §7) |
| `geopandas` / `folium` | Tablas con geometría y mapas interactivos | Todos los mapas |
| `geoia.accesibilidad` (`ga6`) | Las funciones oficiales del módulo | `ga6.ruta_mas_corta(...)`, `ga6.cobertura(...)` |
""")
md("""
**Qué hace la celda de abajo**

1. Trae las librerías de la tabla.
2. Oculta los avisos técnicos y muestra los números completos (sin `e+`).
3. Prepara `ver_codigo(...)`, que muestra con colores el código de cualquier función del curso.
4. Dice qué redes de calles y qué capas de población hay en el disco.
""")
py("""
import subprocess
import sys
import time
import warnings

import geopandas as gpd
import networkx as nx
import osmnx as ox
import pandas as pd
import shapely
from IPython.display import display
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import accesibilidad as ga6
from geoia import agentes as ga
from geoia.tools import HERRAMIENTAS_ACCESIBILIDAD

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Lo que hay en el disco
print("Redes:", ", ".join(p.name for p in ga6.CARPETA_REDES.glob("red_*")))
print("Población:", ", ".join(p.name for p in ga6.CARPETA_CENSO.glob("sectores_*.gpkg")))
""")

# ============================================================== §1
md("""
## 1. Las calles como red

En el módulo 02 las vías eran **líneas para dibujar**. Hoy son una **red**: esquinas (nodos) unidas
por tramos (aristas), y cada tramo tiene un **peso**: metros o minutos.

### 1.1 Cargar las dos redes

Se leen del disco (no se descargan) y quedan en memoria para todo el cuaderno. Cronometramos la
carga y vemos el resumen de cada red: esquinas, tramos y kilómetros.
""")
ver_funcion("ga6.cargar_red")
py("""
inicio = time.perf_counter()
red_a_pie = ga6.cargar_red("a_pie")
red_auto = ga6.cargar_red("auto")
print(f"Cargadas en {time.perf_counter() - inicio:.1f} s")
pd.DataFrame([ga6.resumen_red("a_pie"), ga6.resumen_red("auto")])
""")
md("""
### 1.2 Un tramo por dentro

Cada tramo sabe su largo (`length`, en metros) y su tiempo (`minutos`). A pie se camina a 4,5 km/h;
en auto la velocidad sale del tipo de vía, **sin tráfico**: los tiempos en auto son optimistas.
Tomamos el primer tramo de la red en auto y miramos cuatro de sus datos: tipo de vía, largo,
velocidad y minutos.
""")
py("""
u, v, datos = next(iter(red_auto.edges(data=True)))
{clave: datos[clave] for clave in ("highway", "length", "speed_kph", "minutos")}
""")
md("""
### 1.3 La red alrededor de la Plaza Grande

Dibujamos solo los tramos cercanos (la red completa tiene casi 200 000):

1. **La red como tabla:** un tramo por fila, con su geometría.
2. **Dónde está la Plaza Grande:** su latitud y longitud.
3. **Recortamos** un cuadrado de unas cuatro cuadras por lado alrededor de ella.
4. **El mapa** de esos tramos.
""")
py("""
_, aristas = ox.graph_to_gdfs(red_a_pie)                                     # 1
lat, lon, _ = ga6.ubicar(ga6.PLAZA_GRANDE)                                    # 2
cerca = aristas.cx[lon - 0.004:lon + 0.004, lat - 0.004:lat + 0.004]          # 3
print(f"{len(cerca)} tramos a pie cerca de la Plaza Grande")
cerca[["highway", "length", "minutos", "geometry"]].explore(color="#2c5d8a")  # 4
""")
manos_a_la_obra("compare las dos redes", """
**Objetivo:** ver qué calles existen a pie y no en auto.

**Paso a paso:**
1. Ejecute la celda tal como está: cuenta los tramos por tipo de vía en la red a pie.
2. Cambie `MODO` por `"auto"` y compare.

**Qué debería ver:** a pie aparecen `footway`, `steps` y `pedestrian` (veredas, gradas, calles
peatonales); en auto, no.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
MODO = "a_pie"   # o "auto"

# --- de aquí para abajo no hace falta cambiar nada ---
_, tramos = ox.graph_to_gdfs(ga6.cargar_red(MODO))
tramos["highway"].value_counts().head(10)
""")

# ============================================================== §2
md("""
## 2. La ruta más corta y la más rápida

`ga6.ruta_mas_corta` busca la esquina más cercana a cada punto y pide a la red el camino de menor
peso (algoritmo de Dijkstra). Los puntos pueden ser coordenadas, el nombre de un hospital, UPC o
colegio, o una dirección de Quito.

### 2.1 De la Plaza Grande al parque La Carolina, a pie

**🔍 Primero a mano**, con networkx: la esquina más cercana a cada punto y el camino de menos metros
entre las dos.
""")
py("""
lat_1, lon_1, _ = ga6.ubicar(ga6.PLAZA_GRANDE)
lat_2, lon_2, _ = ga6.ubicar(ga6.PARQUE_LA_CAROLINA)
esquina_1 = ox.distance.nearest_nodes(red_a_pie, lon_1, lat_1)   # la esquina más cercana (primero longitud)
esquina_2 = ox.distance.nearest_nodes(red_a_pie, lon_2, lat_2)
camino = nx.shortest_path(red_a_pie, esquina_1, esquina_2, weight="length")   # Dijkstra: el de menos metros
tramos = ox.routing.route_to_gdf(red_a_pie, camino, weight="length")         # los tramos del camino, como tabla
print(f"{len(camino)} esquinas · {len(tramos)} tramos · {tramos['length'].sum():.0f} m · "
      f"{tramos['minutos'].sum():.0f} minutos")

# El camino es una lista de esquinas; entre cada par hay un tramo, por eso hay un tramo menos.
# Los metros y los minutos son la suma de los tramos: unos 7,6 km y 101 minutos caminando.
""")
md("""
**📦 Con la función del curso:** lo mismo, más la línea recta, el cociente y cuánto hay de cada punto
a su esquina. La tabla y, abajo, el mapa:
""")
ver_funcion("ga6.ruta_mas_corta")
py("""
ruta = ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, modo="a_pie")
ruta.drop(columns="geometry").T

# metros_red, minutos     → lo mismo que a mano: por las calles, a 4,5 km/h
# metros_recta            → la línea recta entre los dos puntos, como en el módulo 02
# cociente                → metros_red ÷ metros_recta: la ruta real es 1,14 veces la recta
# metros_a_esquina_...    → del punto a la esquina más cercana; si pasa de 500 m, "aviso" lo dice
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** es una línea, no puntos ni polígonos; se
pinta de un solo color (`color=`) y más gruesa (`style_kwds={"weight": 5}`).
""")
py("""
ruta.explore(color="#c0392b", style_kwds={"weight": 5})
""")
md("""
La ruta por las calles es más larga que la línea recta: el **cociente** red / recta dice cuánto.
Ese es el argumento de todo el módulo: el círculo del buffer promete más de lo que se recorre.

### 2.2 En auto: ¿la más corta es la más rápida?

La misma ruta, dos veces: buscando la de menos metros y la de menos minutos.
""")
py("""
en_auto = pd.concat([ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, "auto", criterio)
                     for criterio in ("distancia", "tiempo")])
en_auto[["criterio", "metros_red", "minutos", "cociente"]]

# distancia → busca la de menos metros · tiempo → la de menos minutos (cada tramo, a la velocidad de su vía)
# La de menos minutos es unos 70 m más larga, pero se gana unos segundos por avenidas más rápidas.
# Sin tráfico: en hora pico, los minutos reales son más.
""")
md("""
### 2.3 Opcional: comparar con Google (con tráfico)

Con `GOOGLE_MAPS_API_KEY` en `.env` (y la **Routes API** activada en su proyecto de Google Cloud),
se comparan los minutos sin tráfico con los de Google. Por los términos de Google, su resultado
**no se guarda ni se dibuja** sobre OpenStreetMap: solo la tabla. Sin clave, la fila lo dice.
""")
py("""
ga6.comparar_con_google(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)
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

Una **isócrona** es la mancha de todo lo alcanzable en el mismo tiempo desde un punto. Sigue las
calles: se estira por las avenidas y se corta en las quebradas.

### 3.1 Anillos de 5, 10 y 15 minutos a pie

**🔍 Primero a mano, 5 minutos** desde el Hospital Eugenio Espejo: qué esquinas se alcanzan y el
polígono que las envuelve.
""")
py("""
lat, lon, _ = ga6.ubicar("Hospital Eugenio Espejo")
origen = ox.distance.nearest_nodes(red_a_pie, lon, lat)
tiempos = nx.single_source_dijkstra_path_length(red_a_pie, origen, cutoff=5, weight="minutos")
print(len(tiempos), "esquinas a 5 minutos o menos")      # tiempos = {esquina: minutos para llegar}

esquinas = gpd.GeoDataFrame(
    {"minutos": list(tiempos.values())},
    geometry=[shapely.Point(red_a_pie.nodes[n]["x"], red_a_pie.nodes[n]["y"]) for n in tiempos],
    crs=4326,
)
mancha = gpd.GeoSeries([esquinas.union_all().convex_hull], crs=4326)   # el polígono más simple que las envuelve
mapa = mancha.explore(style_kwds={"fillOpacity": 0.2})
esquinas.explore(m=mapa, column="minutos", cmap="viridis_r", marker_kwds={"radius": 4})

# Cada punto es una esquina a la que se llega en 5 minutos o menos; el color dice en cuántos.
# La mancha no es un círculo: se estira por donde las calles siguen y se corta donde no hay paso.
""")
md("""
**📦 Con la función del curso:** 5, 10 y 15 minutos a la vez, con un polígono más ajustado (cóncavo)
y el área del círculo del mismo tiempo para comparar. La tabla y, abajo, el mapa:
""")
ver_funcion("ga6.isocrona")
py("""
anillos = ga6.isocrona("Hospital Eugenio Espejo", [5, 10, 15])
anillos.drop(columns="geometry")

# area_km2        → el área de la isócrona: lo que de verdad se alcanza por las calles
# area_buffer_km2 → el círculo del mismo tiempo (4,5 km/h × 15 min = 1 125 m de radio): lo que
#                   "promete" el buffer. A 15 minutos, la isócrona es la mitad del círculo
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** `column="minutos"` pinta cada anillo según su
tiempo, `cmap="viridis_r"` da la escala de colores (más oscuro, más cerca) y `fillOpacity` deja ver
las calles debajo.
""")
py("""
anillos.explore(column="minutos", cmap="viridis_r", style_kwds={"fillOpacity": 0.3})
""")
md("""

### 3.2 Tres formas de dibujar la misma isócrona

- **convexa:** el polígono más simple que envuelve las esquinas alcanzadas: rellena huecos a los
  que no se llega;
- **cóncava:** se ajusta mejor a la forma (la del curso por defecto);
- **calles:** las calles alcanzadas con un margen de 40 m: la más fiel.

Las tres, para 15 minutos desde el mismo hospital: su área y el mapa.
""")
py("""
formas = ga6.comparar_metodos_isocrona("Hospital Eugenio Espejo", 15)
display(formas[["metodo", "area_km2"]])
# convexa (2,2 km²) rellena huecos; cóncava (2,0) y calles (2,0) casi coinciden; el buffer (4,0)
# es el doble: el círculo promete el doble de lo que se camina en 15 minutos.
formas.explore(column="metodo", style_kwds={"fillOpacity": 0.15})   # column con texto: un color por método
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

La pregunta de negocio: **¿cuánta gente vive a 15 minutos caminando de una UPC?**

1. Un solo cálculo desde **todas** las UPC a la vez da las esquinas alcanzables.
2. Una rejilla de puntos cada 50 m cubre la ciudad: un punto está cubierto si queda a menos de
   60 m de una calle alcanzada.
3. Cada sector censal aporta su población en proporción a sus puntos cubiertos.

**Supuesto, en voz alta:** la gente está repartida de forma pareja dentro de cada sector (unas 400
personas). No es cierto del todo, pero a esta escala el error es pequeño.

### 4.1 La población del Censo 2022
""")
py("""
sectores = ga6.cargar_poblacion_sectores()
print(f"{len(sectores):,} sectores · {sectores['poblacion'].sum():,} habitantes".replace(",", " "))
sectores.head()

# codigo_sector → 12 dígitos: parroquia (6) + zona (3) + sector (3) · codigo_zona → los 9 primeros
# poblacion     → personas censadas en el sector (unas 400 en promedio) · geometry → su polígono
""")
md("""
### 4.2 La cobertura de las UPC

**🔍 Primero con una UPC y tres sectores.** La isócrona de 15 minutos de la UPC de Santo Domingo
(junto a la Plaza Grande) y tres sectores censales: uno adentro, uno cortado por el borde y uno
afuera. Cada sector aporta su población en proporción a la parte que queda adentro.
""")
py("""
mancha = ga6.isocrona("Policia Comunitaria Santo Domingo", 15).to_crs(32717)       # en metros, para medir áreas
tres = sectores[sectores["codigo_sector"].isin(["170150237005", "170150235006", "170150257002"])].to_crs(32717)
tres["fraccion"] = tres.intersection(mancha.geometry.iloc[0]).area / tres.area     # qué parte del sector queda adentro
tres["poblacion_cubierta"] = (tres["poblacion"] * tres["fraccion"]).round()
mapa = mancha.explore(style_kwds={"fillOpacity": 0.15})
display(tres[["codigo_sector", "poblacion", "fraccion", "poblacion_cubierta"]])
tres.explore(m=mapa, column="fraccion", cmap="Greens", tooltip=["codigo_sector", "poblacion", "fraccion"])

# 170150237005 → fraccion 1: todo el sector queda adentro, sus 335 personas quedan cubiertas
# 170150235006 → fraccion 0,5: la mitad adentro; se cuenta la mitad de su gente (supuesto: repartida pareja)
# 170150257002 → fraccion 0: afuera de ESTA UPC. Con todas las UPC (abajo) sí queda cubierto, por otra
""")
md("""
**📦 Con la función del curso**, para todas las UPC a la vez y toda la ciudad. En lugar de recortar
polígonos usa una rejilla de puntos cada 50 m (más rápido, mismo resultado): lo cronometramos.
""")
ver_funcion("ga6.cobertura")
py("""
inicio = time.perf_counter()
upc = ga6.cobertura("upc", 15, "a_pie")
print(f"Calculada en {time.perf_counter() - inicio:.1f} s")
{clave: upc[clave] for clave in ("puntos", "poblacion_total", "poblacion_cubierta",
                                 "poblacion_no_cubierta", "porcentaje")}

# puntos            → cuántas UPC hay en Quito urbano (los orígenes)
# poblacion_total   → toda la gente de los sectores · poblacion_cubierta → a 15 minutos o menos de una UPC
# porcentaje        → cubierta ÷ total: unas 3 de cada 4 personas
""")
md("### 4.3 Las zonas desatendidas\n\nLas 10 zonas censales con más gente fuera de los 15 minutos:")
ver_funcion("ga6.zonas_desatendidas")
py("""
ga6.zonas_desatendidas("upc", 15, cantidad=10).drop(columns="geometry")

# Una fila por zona censal (un grupo de sectores), de más a menos gente sin cobertura.
# poblacion_cubierta + poblacion_sin_cobertura = poblacion · porcentaje_cubierto = qué parte llega
# 170150999 → agrupa el área dispersa de la parroquia: pocas casas muy repartidas
# Las de 0 % → ninguna calle a 15 minutos de una UPC pasa por ellas: ahí iría la próxima
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** tres capas con `m=mapa` (el área cubierta en
azul, las zonas desatendidas pintadas por su población sin cobertura con `column=` y `cmap="Reds"`, y
las UPC como puntos negros), cada una con `name=` y el selector de capas.
""")
py("""
ga6.mapa_cobertura("upc", 15)
""")
md("### 4.4 La cobertura nunca baja al dar más tiempo\n\nLa misma cobertura con 5, 10, 15 y 20 minutos:")
py("""
pd.DataFrame([{"minutos": m, "porcentaje": ga6.cobertura("upc", m)["porcentaje"]}
              for m in (5, 10, 15, 20)])

# Cada fila suma gente: quien llega en 5 minutos también llega en 10. El salto más grande es de 5 a
# 10 minutos; de 15 a 20 se gana poco: los que faltan viven lejos de cualquier UPC.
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
## 5. El agente gana un especialista

El equipo del módulo 05 suma un especialista, **accesibilidad**, con 4 herramientas de solo
lectura. El coordinador no se reescribe: solo se agrega al registro `ESPECIALISTAS`. Primero, los
especialistas del registro y las herramientas nuevas:
""")
py("""
for nombre, (descripcion, _) in ga.ESPECIALISTAS.items():
    print(f"• {nombre}: {descripcion[:110]}…")
print()
for herramienta in HERRAMIENTAS_ACCESIBILIDAD:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")
md("""
Sin clave, un modelo de ensayo sigue un guion fijo y deja ver la delegación:

1. **Quién pregunta:** la persona le pregunta al coordinador cuánta gente vive a 15 minutos a pie de
   una UPC.
2. **A quién se la pasa:** al especialista **accesibilidad**.
3. **Qué herramienta usa:** `poblacion_cubierta`, con el servicio y los minutos.
4. **Qué devuelve:** el resumen de la herramienta, que el coordinador convierte en respuesta.
""")
oculto("el equipo con los dos guiones del modelo de ensayo", """
equipo = ga.crear_coordinador(
    ga.ModeloEnsayo.con_guion([
        ("herramienta", "accesibilidad", {"pregunta": "¿Cuánta gente vive a 15 min a pie de una UPC?"}),
        ("responder", "Según el especialista, unas 1,37 millones de personas.")]),
    modelo_especialista=ga.ModeloEnsayo.con_guion([
        ("herramienta", "poblacion_cubierta", {"servicio": "upc", "minutos": 15}),
        ("responder", "Listo.")]))
""")
py("""
respuesta = ga.preguntar(equipo, "¿Cuánta gente vive a 15 min a pie de una UPC?",
                         ga.nueva_conversacion(), registrar=False)
for llamada in respuesta.llamadas:
    print(f"{llamada.especialista} → {llamada.herramienta}: {llamada.resumen[:200]}…")
""")

# ============================================================== §6
md("""
## 6. La página del tablero

La página **06 · Accesibilidad** (sección Análisis) junta todo: servicio, modo y minutos en la
barra lateral; cobertura y zonas desatendidas; y una pestaña de rutas. Aquí la abrimos con AppTest y
vemos los indicadores que dibuja:
""")
py("""
pagina = AppTest.from_file(str(RAIZ / "app" / "pages" / "06_accesibilidad.py"), default_timeout=240).run()
[(m.label, m.value) for m in pagina.metric]
""")
md("Para usarla de verdad: `streamlit run app/main.py` → **Análisis** → **06 · Accesibilidad**.")

# ============================================================== §7
md("""
## 7. Sus propios insumos: otra ciudad, otra zona

Todo lo que usamos hoy se puede **volver a generar** con un script, para Quito o para **cualquier
parroquia o cantón del Ecuador**. Es su caja de herramientas:

| Insumo | Script | Para otra zona |
| --- | --- | --- |
| Redes de calles (OpenStreetMap) | `python scripts/descargar_redes.py` | `--parroquia 090150` · `--canton 0101` · `--modos bicicleta` |
| Población por sector censal (INEC, Censo 2022) | `python scripts/preparar_censo.py` | `--codigo 0901` (Guayaquil) · `--codigo 17` (Pichincha) |

Cada script deja junto a los datos un `fuente.md` con el origen, la fecha, la licencia y las cifras.
El catálogo completo de fuentes, con todos los enlaces, está en `datos/FUENTES.md`.

### 7.1 La ayuda de cada script

Ejecutamos cada script con `--help` y mostramos lo que responde: sus opciones.
""")
py("""
for script in ("descargar_redes.py", "preparar_censo.py"):
    ayuda = subprocess.run([sys.executable, str(RAIZ / "scripts" / script), "--help"],
                           capture_output=True, text=True, encoding="utf-8", cwd=RAIZ)
    print(ayuda.stdout)
""")
md("### 7.2 De dónde salieron los datos de hoy\n\nEl `fuente.md` de la red a pie y el de la población:")
py("""
print((ga6.CARPETA_REDES / "red_a_pie" / "fuente.md").read_text(encoding="utf-8"))
print((ga6.CARPETA_CENSO / f"fuente_{ga6.ZONA}.md").read_text(encoding="utf-8"))
""")
manos_a_la_obra("prepare su zona", """
**Objetivo:** tener las calles y la población de **su** ciudad.

**Paso a paso (en la terminal, con internet):**
1. Busque el código DPA de su parroquia o cantón: `gi.cargar_limites("parroquias")` o
   `gi.cargar_limites("cantones")`.
2. Descargue las calles: `python scripts/descargar_redes.py --canton CODIGO_CANTON` (≈ 2 a 5 min).
3. Prepare la población: `python scripts/preparar_censo.py --codigo CODIGO_CANTON` (descarga una
   vez 595 MB del INEC).
4. Ejecute la celda de abajo con su código: carga su red desde su carpeta.

**Qué debería ver:** el resumen de su red. Si todavía no la descargó, un mensaje dice qué script
correr.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CODIGO = "0101"   # su cantón (4 dígitos) o parroquia (6 dígitos)

# --- de aquí para abajo no hace falta cambiar nada ---
carpeta = ga6.CARPETA_REDES / f"red_a_pie_{CODIGO}"
if (carpeta / "aristas.parquet").exists():
    suya = ga6.cargar_red("a_pie", zona=CODIGO)
    print(f"Red de {CODIGO}: {suya.number_of_nodes():,} esquinas y "
          f"{suya.number_of_edges():,} tramos".replace(",", " "))
else:
    print(f"Todavía no existe {carpeta.name}. Ejecute en la terminal:\\n"
          f"  python scripts/descargar_redes.py --canton {CODIGO}")
""")

# ============================================================== §8 · Taller
md("""
## 8. 🧩 Taller (en casa): ¿dónde pondría la próxima UPC?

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
## Cierre

Hoy las calles dejaron de ser líneas: son una **red** que responde cuánto se tarda, hasta dónde se
llega y a cuánta gente se atiende. **Fuera de alcance:** el problema del viajante (recorrer muchos
puntos en el mejor orden) y el tráfico en tiempo real; los tiempos en auto son optimistas.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
nombre = "06_accesibilidad_soluciones.ipynb" if SOLUCIONES else "06_accesibilidad.ipynb"
destino = RAIZ / "notebooks" / nombre
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
