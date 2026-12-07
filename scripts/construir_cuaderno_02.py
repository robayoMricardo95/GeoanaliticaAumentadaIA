"""Genera notebooks/02_operaciones.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_02.py .
    python scripts/construir_cuaderno_02.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/02_operaciones.
"""

import sys
from pathlib import Path

import nbformat as nbf

RAIZ = Path(sys.argv[1])
celdas = []


def md(texto):
    celdas.append(nbf.v4.new_markdown_cell(texto.strip("\n")))


def py(codigo):
    celdas.append(nbf.v4.new_code_cell(codigo.strip("\n")))


SOLUCIONES = len(sys.argv) > 2 and sys.argv[2] == "soluciones"


def manos_a_la_obra(titulo, consigna, codigo):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS."""
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
    py(codigo)


def pregunta_taller(numero, enunciado, pista, solucion):
    md(f"#### Pregunta {numero}\n\n{enunciado.strip()}\n\n"
       f"<details><summary>Pista</summary>\n\n{pista.strip()}\n\n</details>")
    if SOLUCIONES:
        py(solucion.strip() + f'\ngo.revisar("taller_{numero}", respuesta_{numero});')
    else:
        py(f"respuesta_{numero} = ...  # ✏️ su código aquí\n"
           f'go.revisar("taller_{numero}", respuesta_{numero});')


def agente(pregunta, codigo):
    md(f"### 🤖 ¿Cómo se lo pedirás al agente?\n\nEn el módulo 05 bastará con escribir en el chat "
       f"*«{pregunta}»*. El agente no programa: elige una herramienta y sus parámetros. Esto es lo "
       "que hará por dentro:")
    py(codigo)


# ============================================================== Portada
md("""
# Módulo 02 · Datos y operaciones espaciales

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 02. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Las capas de la clase | ✏️ Su capa sobre Quito |
| 2 | La tabla detrás del mapa | ✏️ La encuesta en el mapa |
| 3 | Relaciones espaciales, conteos, tasas y hexágonos | ✏️ Cada incidente con su lugar más cercano · ✏️ ¿Cambia la zona más peligrosa? |
| 4 | Geoprocesos: buffer, intersección, recorte y disolución | ✏️ ¿Cuántos incidentes caen cerca? |
| 5 | Mapas coropléticos, de puntos, de grupos y de calor | ✏️ El mismo dato, cuatro mapas |
| 6 | Taller: ¿están las UPC donde ocurren los incidentes? | 🧩 Taller completo, con revisión automática |
| 7 | Comprobación con `geoia` | — |

**En clase** ejecutamos las celdas en orden (Mayús + Enter) junto con la presentación.

**En casa (opcional):** los ✏️ **Manos a la obra** y el 🧩 **taller** son para practicar. Cada celda
de ejercicio funciona tal como viene: primero ejecútela, mire el resultado y después cambie **solo
los valores en MAYÚSCULAS**. Cada ejercicio trae el paso a paso.

Los incidentes vienen de la base del curso anterior, **modificada por el autor con un factor de
simulación**: se rotulan *simulado*. La población es del INEC (2017) y la encuesta, del INEC.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

`geopandas`, `shapely`, `folium` y `matplotlib` ya las usamos en el módulo 01. Estas son las nuevas:

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `geoia.operaciones` (`go`) | Las funciones oficiales de este módulo: cargar las bases, contar, unir, medir y dibujar | `go.cargar_incidentes()`, `go.contar_por_zona(...)`, `go.mapa_coropletico(...)` |
| `mapclassify` | Decide dónde termina cada color de un mapa coroplético (los "cortes") | `go.mapa_coropletico(..., corte="quantiles")` la usa por dentro |
| `folium.plugins` | Extras de los mapas web: grupos de puntos y mapa de calor | `go.mapa_de_grupos(...)` y `go.mapa_de_calor(...)` la usan por dentro |
| `openpyxl` y `rdata` | Leer las bases del curso anterior en Excel (`.xlsx`) y en R (`.RData`) | `go.cargar_incidentes()` y `go.agregar_encuesta_por_canton()` las usan por dentro |
| `warnings` | Mostrar u ocultar avisos de Python | Aquí ocultamos los avisos técnicos para leer mejor los resultados |
""")
py("""
import warnings

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from shapely import LineString, Point, Polygon

import geoia
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia.tools import HERRAMIENTAS

warnings.filterwarnings("ignore")
herramienta = {h.name: h for h in HERRAMIENTAS}
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
print("Listo: datos del curso encontrados.")
""")

# ============================================================== §1
md("""
## 1. Las capas de la clase

### 1.1 Un dato espacial en tres pisos

La forma (`Point`) → la forma con su sistema de coordenadas (`GeoSeries`) → la ficha completa con
atributos (`GeoDataFrame`):
""")
py("""
forma = Point(-78.49, -0.21)                                            # piso 1
con_direccion = gpd.GeoSeries([forma], crs="EPSG:4326")                  # piso 2
ficha = gpd.GeoDataFrame({"lugar": ["Quito"]}, geometry=con_direccion)   # piso 3
print(type(forma).__name__, "→", type(con_direccion).__name__, "→", type(ficha).__name__)
ficha
""")
md("""
### 1.2 Los incidentes y su pertenencia

Así vienen los incidentes en la base original: la longitud perdió el punto decimal.
""")
py("""
originales = go.cargar_incidentes(reparados=False)
originales[["fecha", "hora", "delito", "provincia", "parroquia", "subcircuito",
            "latitud_original", "longitud_original"]].head()
""")
md("""
Cada incidente dice a qué zona **pertenece** (su pertenencia declarada). Con ella le asignamos, una
sola vez, los **códigos DPA** de las capas oficiales. Las coordenadas se reparan con una caja negra
que abriremos en el módulo 03.
""")
py("""
incidentes = go.cargar_incidentes()
_, reporte = go.homologar_pertenencia(originales[["provincia", "canton", "parroquia", "subcircuito"]])
pd.DataFrame(reporte).T[["total", "sin_codigo", "sin_dato", "porcentaje_con_codigo"]]
""")
md("### 1.3 Las capas de OpenStreetMap y los subcircuitos")
py("""
print("Coordenadas reparadas:", round((incidentes["estado_coordenadas"] == "reparada").mean() * 100, 2), "%")
vias, colegios = go.cargar_osm("vias"), go.cargar_osm("colegios")
subcircuitos = go.cargar_subcircuitos()
print(len(vias), "tramos de vía ·", len(colegios), "colegios ·", len(subcircuitos), "subcircuitos")
""")
agente("¿Cuántos incidentes hay por provincia?",
       'print(herramienta["contar_por_zona"].invoke({"nivel": "provincias", "cantidad": 5}))')
manos_a_la_obra("su capa sobre Quito", """
**Objetivo:** cargar una capa de OpenStreetMap, revisar su sistema de coordenadas y verla sobre
Quito urbano.

**Paso a paso**

1. Ejecute la celda tal como está: muestra los **hospitales** sobre Quito urbano.
2. Cambie `CAPA` por `"upc"` (Unidades de Policía Comunitaria) y vuelva a ejecutar. Después pruebe
   con `"colegios"`.
3. Pase el ratón sobre los puntos: verá el nombre y el tipo de cada lugar.

**Qué debería ver:** cuántos lugares hay, en qué sistema se guardan (4326, latitud y longitud) y en
cuál se miden (32717, metros), y un mapa con los puntos rojos.

**Para pensar:** ¿dónde se concentran los hospitales? ¿Las UPC siguen el mismo patrón o están más
repartidas?

**Si sale un error:** revise que el nombre de la capa esté entre comillas y en minúsculas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CAPA = "hospitales"       # "hospitales", "upc" o "colegios"

# --- de aquí para abajo no hace falta cambiar nada ---
lugares = go.cargar_osm(CAPA)
print(f"{len(lugares)} {CAPA} · se guardan en EPSG:{lugares.crs.to_epsg()} "
      f"· para medir: EPSG:{lugares.to_crs(32717).crs.to_epsg()}")
quito_urbano = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
mapa = quito_urbano.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05},
                            tiles="OpenStreetMap", tooltip=False)
lugares.explore(m=mapa, color="#c0392b", tooltip=["nombre", "tipo"], marker_kwds={"radius": 4})
""")

# ============================================================== §2
md("""
## 2. La tabla detrás del mapa

### 2.1 Filtrar, crear y ordenar sin perder el mapa

Un `GeoDataFrame` es una tabla de pandas: `query`, `assign` y `sort_values` funcionan igual y la
geometría viaja con cada fila.
""")
py("""
provincias = go.cargar_poblacion_provincias()
(provincias
 .query("poblacion > 1_000_000")
 .assign(pobreza_redondeada=lambda d: d["pobreza_pct"].round())
 .sort_values("poblacion", ascending=False)
 [["codigo_provincia", "nombre_visible", "poblacion", "pobreza_redondeada", "geometry"]])
""")
md("""
### 2.2 Unir por código, con el mapa a la izquierda

Si el mapa va a la izquierda, el resultado sigue siendo un mapa; si va a la derecha, se pierde:
""")
py("""
tabla_poblacion = provincias.drop(columns="geometry")[["codigo_provincia", "poblacion"]]
bien = gi.cargar_limites("provincias").merge(tabla_poblacion, on="codigo_provincia")
mal = tabla_poblacion.merge(gi.cargar_limites("provincias"), on="codigo_provincia")
print("Mapa a la izquierda:", type(bien).__name__, "| mapa a la derecha:", type(mal).__name__)
""")
md("Y siempre **por código y como texto**. Si el código se lee como número, Azuay (`01`) se vuelve `1` y la unión falla:")
py("""
como_numero = pd.DataFrame({"codigo_provincia": [1, 17], "dato": [10, 20]})
try:
    go.unir_por_codigo(gi.cargar_limites("provincias"), como_numero, "codigo_provincia")
except geoia.ErrorGeoIA as error:
    print("✘", error)
capa, reporte = go.unir_por_codigo(gi.cargar_limites("provincias"),
                                   tabla_poblacion, "codigo_provincia")
print("✔", reporte)
""")
md("El código DPA es **jerárquico**: sus primeros dígitos dicen la provincia y el cantón.")
py("""
ejemplo = incidentes["codigo_parroquia"].dropna().iloc[0]
print(ejemplo, "→ provincia", ejemplo[:2], "· cantón", ejemplo[:4], "· parroquia", ejemplo[:6])
""")
md("""
### 2.3 La tabla de frecuencias

Antes de mapear, contamos: ¿cuántos incidentes hay de cada tipo? (versión de clase)
""")
py("""
frecuencias = incidentes["delito"].value_counts().to_frame("frec_abs")
frecuencias["frec_rel"] = frecuencias["frec_abs"] / frecuencias["frec_abs"].sum() * 100
frecuencias["frec_rel_acum"] = frecuencias["frec_rel"].cumsum()
frecuencias.head(8)
""")
md("""
### 2.4 La encuesta del INEC por cantón

Agregada por cantón (jóvenes de 12 a 26 años), nunca registro por registro:
""")
py("""
encuesta = go.agregar_encuesta_por_canton()
print("Cantones sin pareja en el mapa:", encuesta.attrs["reporte"]["sin_pareja"])
encuesta.dropna(subset=["encuestados"])[["codigo_canton", "nombre_visible", "encuestados",
                                        "primaria_pct", "secundaria_pct", "universitario_pct"]].head()
""")
agente("¿Qué parroquias de Guayas tienen más hurtos?",
       'print(herramienta["contar_por_zona"].invoke({"nivel": "parroquias", "provincia": "Guayas", "tipo_delito": "HURTO", "cantidad": 5}))')
manos_a_la_obra("la encuesta en el mapa", """
**Objetivo:** pintar en un mapa un indicador de la encuesta del INEC para los cantones de una
provincia. La encuesta ya está unida a los cantones **por código**.

**Paso a paso**

1. Ejecute la celda tal como está: muestra el porcentaje de jóvenes universitarios en los cantones
   de Pichincha (`"17"`).
2. Cambie `PROVINCIA` por el código de **su** provincia, **entre comillas y con 2 dígitos**
   (`"09"` es Guayas, `"01"` es Azuay). La lista de códigos está en el cuaderno del módulo 01.
3. Cambie `VARIABLE` por `"primaria_pct"` o `"secundaria_pct"` y compare.

**Qué debería ver:** cuántos cantones tiene la provincia, cuántos no tienen datos de la encuesta y un
mapa coroplético con el nombre de cada cantón.

**Para pensar:** ¿los cantones con más universitarios son los de la capital provincial?

**Si no sale ningún cantón:** seguramente escribió el código sin comillas (`17` en vez de `"17"`).
Es el error de la sección 2.2: los códigos van como texto.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
VARIABLE = "universitario_pct"  # "primaria_pct", "secundaria_pct" o "universitario_pct"
PROVINCIA = "17"                # código de 2 dígitos, como texto ("09" es Guayas)

# --- de aquí para abajo no hace falta cambiar nada ---
cantones = encuesta[encuesta["codigo_provincia"] == PROVINCIA]
print(f"{len(cantones)} cantones · sin datos de la encuesta: {cantones[VARIABLE].isna().sum()}")
go.mapa_coropletico(cantones.dropna(subset=[VARIABLE]), VARIABLE, etiquetas="nombre_visible")
""")

# ============================================================== §3
md("""
## 3. Relaciones espaciales, conteos y tasas

### 3.1 Las relaciones: el polígono, la línea y los cuatro puntos
""")
py("""
e = go.ejemplo_relaciones()
fig, ax = plt.subplots(figsize=(5, 5))
gpd.GeoSeries([e["poligono"]]).plot(ax=ax, color="#dde8f3", edgecolor="#2c5d8a")
gpd.GeoSeries([e["linea"]]).plot(ax=ax, color="#c0392b")
for i, p in enumerate(e["puntos"], start=1):
    ax.plot(p.x, p.y, "ko"); ax.annotate(str(i), (p.x + 0.05, p.y + 0.05))
plt.show()
pd.DataFrame([go.relaciones_espaciales(p, e["poligono"]) for p in e["puntos"]],
             index=["punto 1", "punto 2", "punto 3", "punto 4"])
""")
md("""
### 3.2 De puntos a zonas: conteo y tasa

Primero la tasa por 100 000 habitantes **en clase**, con el ejemplo de la presentación:
""")
py("""
def calcular_tasa_clase(casos, poblacion, por=100_000):
    \"\"\"Tasa por cada 100 000 habitantes (versión de clase).\"\"\"
    return round(casos / poblacion * por, 2)

print("Cantón grande :", calcular_tasa_clase(1_000, 2_000_000))
print("Cantón pequeño:", calcular_tasa_clase(60, 40_000))
""")
md("Ahora con los datos: contamos cada incidente en la provincia a la que **pertenece** y calculamos la tasa con la población del INEC 2017.")
py("""
conteo_provincias = go.contar_por_zona("provincias")
conteo_provincias.drop(columns="geometry").sort_values("tasa", ascending=False)[
    ["nombre_visible", "incidentes", "poblacion", "tasa", "aviso"]].head(8)
""")
md("""
### 3.3 Contar por pertenencia o por ubicación

¿Cuánto coinciden los dos caminos en Quito? Las diferencias se estudian en el módulo 03.
""")
py("""
comparacion = go.comparar_conteos("1701")
print("Parroquias de Quito con el mismo conteo:", comparacion.attrs["porcentaje_coinciden"], "%")
comparacion.head(8)
""")
md("### 3.4 El lugar más cercano: la UPC de cada incidente de Iñaquito (en metros)")
py("""
inaquito = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)].head(200)
go.mas_cercano(inaquito, go.cargar_osm("upc"))[["delito", "lugar_mas_cercano", "distancia_m"]].head()
""")
agente("¿Qué provincia tiene la tasa más alta de robos a personas?",
       'print(herramienta["calcular_tasa"].invoke({"tipo_delito": "ROBO A PERSONAS"}))')
manos_a_la_obra("cada incidente con su lugar más cercano", """
**Objetivo:** unir cada incidente de un subcircuito de Quito con su lugar más cercano y ver en el mapa
qué tan lejos queda.

**Paso a paso**

1. Ejecute la celda tal como está: une los incidentes de Iñaquito con su UPC más cercana.
2. Cambie `SUBCIRCUITO` por otro de Quito, en MAYÚSCULAS y sin tildes salvo la Ñ: `"MARISCAL"`,
   `"COTOCOLLAO"` o `"CHILLOGALLO"`.
3. Cambie `LUGAR` por `"hospitales"` o `"colegios"`.

**Qué debería ver:** cuántos incidentes hay, la distancia promedio y la más lejana, y un mapa donde
cada línea une un incidente con su lugar más cercano. El color es la distancia: amarillo es cerca y
morado es lejos.

**Para pensar:** ¿hay incidentes lejos de toda UPC? ¿Dónde pondría una nueva?

**Si sale "0 incidentes" o un error de división:** el subcircuito no existe con ese nombre. Revise la
ortografía.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
SUBCIRCUITO = "IÑAQUITO"  # por ejemplo "MARISCAL", "COTOCOLLAO", "CHILLOGALLO"
LUGAR = "upc"             # "upc", "hospitales" o "colegios"

# --- de aquí para abajo no hace falta cambiar nada ---
zona = incidentes[incidentes["subcircuito"].str.startswith(SUBCIRCUITO, na=False)
                  & (incidentes["estado_coordenadas"] == "reparada")]
lugares = go.cargar_osm(LUGAR)
cerca = go.mas_cercano(zona, lugares, "osm_id")
print(f"{len(cerca)} incidentes · distancia promedio a {LUGAR}: {cerca['distancia_m'].mean():.0f} m "
      f"· la más lejana: {cerca['distancia_m'].max():.0f} m")
destino = lugares.set_index("osm_id").geometry
lineas = gpd.GeoDataFrame(
    {"distancia_m": cerca["distancia_m"].to_numpy()},
    geometry=[LineString([punto, destino[lugar]])
              for punto, lugar in zip(cerca.geometry, cerca["lugar_mas_cercano"])],
    crs=4326,
)
mapa = lineas.explore(column="distancia_m", cmap="viridis_r", tiles="OpenStreetMap")
lugares[lugares["osm_id"].isin(cerca["lugar_mas_cercano"])].explore(
    m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"])
""")
md("""
### 3.5 El mismo dato, otras zonas: contar en hexágonos

Los subcircuitos tienen tamaños muy distintos, así que comparar sus conteos es injusto. Una **malla de
hexágonos** reparte la ciudad en celdas **iguales**: así, el conteo de cada celda ya se puede comparar.
Además, permite ver el cuidado de la presentación: si cambian las zonas, cambia el resultado.

Primero escribimos la función **en clase**. Trabaja en metros (EPSG:32717), como todo lo que mide.
""")
py("""
def malla_hexagonos(zona, lado_m):
    \"\"\"Hexágonos iguales, de lado `lado_m` metros, que cubren la zona (versión de clase).\"\"\"
    zona_m = zona.to_crs(32717)
    xmin, ymin, xmax, ymax = zona_m.total_bounds
    alto = np.sqrt(3) * lado_m                       # alto de un hexágono
    angulos = np.radians(range(0, 360, 60))          # sus seis vértices
    hexagonos = []
    for columna, x in enumerate(np.arange(xmin, xmax + 2 * lado_m, 1.5 * lado_m)):
        desfase = alto / 2 if columna % 2 else 0     # las columnas impares bajan medio hexágono
        for y in np.arange(ymin - alto, ymax + alto, alto):
            hexagonos.append(Polygon([(x + lado_m * np.cos(a), y + desfase + lado_m * np.sin(a))
                                      for a in angulos]))
    malla = gpd.GeoDataFrame(geometry=hexagonos, crs=32717)
    return malla[malla.intersects(zona_m.union_all())].reset_index(drop=True)
""")
md("Quito urbano: los subcircuitos cuyo centro cae en la parroquia urbana Quito (INEC 170150) y los incidentes que caen en ellos.")
py("""
parroquia_urbana = gi.cargar_limites("parroquias").query("codigo_parroquia == '170150'")
subcircuitos = go.cargar_subcircuitos()
centros = subcircuitos.representative_point()
urbanos = subcircuitos[centros.within(parroquia_urbana.union_all())].to_crs(32717)

puntos_quito = incidentes[incidentes["estado_coordenadas"] == "reparada"].to_crs(32717)
puntos_quito = gpd.sjoin(puntos_quito, urbanos[["subcircuito", "geometry"]], predicate="within")
print(len(urbanos), "subcircuitos urbanos ·", len(puntos_quito), "incidentes")
""")
md("Contamos los mismos incidentes de tres formas: por subcircuito, en hexágonos de 1 km de lado y en hexágonos de 500 m.")
py("""
def contar_en(zonas, puntos):
    \"\"\"Cuántos puntos caen en cada zona (las zonas sin puntos quedan en 0).\"\"\"
    conteo = gpd.sjoin(puntos[["geometry"]], zonas, predicate="within").groupby("index_right").size()
    return zonas.assign(incidentes=conteo.reindex(zonas.index, fill_value=0))

formas = {
    "Subcircuitos": contar_en(urbanos[["geometry"]], puntos_quito),
    "Hexágonos de 1 km": contar_en(malla_hexagonos(urbanos, 1000), puntos_quito),
    "Hexágonos de 500 m": contar_en(malla_hexagonos(urbanos, 500), puntos_quito),
}
pd.DataFrame({
    nombre: {"zonas": len(z),
             "área de cada zona (km²)": f"{z.area.min() / 1e6:.2f} a {z.area.max() / 1e6:.2f}",
             "la zona con más incidentes": z["incidentes"].max()}
    for nombre, z in formas.items()
}).T
""")
py("""
fig, ejes = plt.subplots(1, 3, figsize=(15, 6))
for eje, (nombre, z) in zip(ejes, formas.items()):
    z.plot(ax=eje, column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5,
           edgecolor="white", linewidth=0.2)
    z.loc[[z["incidentes"].idxmax()]].boundary.plot(ax=eje, color="black", linewidth=2)
    eje.set_title(nombre)
    eje.set_axis_off()
fig.suptitle("Los mismos incidentes simulados de Quito urbano, contados en tres tipos de zona "
             "(borde negro: la zona con más)")
plt.show()
""")
md("""
**Lea los tres mapas:**

- **Celdas iguales:** con los hexágonos, el conteo ya se puede comparar entre celdas, porque todas
  tienen la misma área. Con los subcircuitos no: unos miden menos de 1 km² y otros más de 10.
- **Cambia el resultado:** la zona "más peligrosa" cambia de tamaño y de lugar según cómo se
  dibujaron las zonas. Ese es el **problema de la unidad de área modificable**.
- **No es una tasa:** sabemos cuántos incidentes hay en cada hexágono, pero no cuánta gente vive en
  él. En el módulo 06 se usa la población del Censo 2022 por sector censal.
""")
manos_a_la_obra("¿cambia la zona más peligrosa?", """
**Objetivo:** comprobar con sus propios ojos que el tamaño de las zonas cambia la respuesta.

**Paso a paso**

1. Ejecute la celda tal como está: cuenta los incidentes en hexágonos de 300 m de lado.
2. Cambie `LADO_M` a `2000` y luego a `150`.
3. Cambie `DELITO` por `"HURTO"` o `"ROBO DOMICILIOS"`.

**Qué debería ver:** cuántos hexágonos hay, en cuántos no hubo ningún incidente y un mapa interactivo
con el conteo de cada celda.

**Para pensar:** con hexágonos muy grandes, ¿qué se pierde? Y con hexágonos muy pequeños, ¿qué
pasa con las celdas en cero?

**Si tarda mucho:** con lados menores a 150 m salen decenas de miles de hexágonos. Vuelva a 300.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
LADO_M = 300                 # lado del hexágono, en metros
DELITO = "ROBO A PERSONAS"   # "HURTO", "ROBO DOMICILIOS"...

# --- de aquí para abajo no hace falta cambiar nada ---
puntos = puntos_quito[puntos_quito["delito"] == DELITO]
malla = contar_en(malla_hexagonos(urbanos, LADO_M), puntos)
print(f"{len(malla)} hexágonos · {(malla['incidentes'] == 0).mean():.0%} sin incidentes · "
      f"el que más tiene: {malla['incidentes'].max()}")
malla[malla["incidentes"] > 0].to_crs(4326).explore(
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5, tiles="CartoDB positron")
""")

# ============================================================== §4
md("""
## 4. Geoprocesos: buffer, intersección, recorte y disolución

### 4.1 El buffer, siempre en metros

Con latitud y longitud, un buffer "de 300" mide 300 *grados*: casi el planeta entero. En metros
(EPSG:32717), sí son 300 m:
""")
py("""
con_lat_lon = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326).buffer(300)
print("Buffer 'de 300' con latitud y longitud → ancho:",
      round(con_lat_lon.total_bounds[2] - con_lat_lon.total_bounds[0]), "unidades: ¡el planeta!")
en_metros = go.zona_de_influencia(Point(-78.49, -0.21), 300)
gi.medir_area(en_metros)
""")
md("### 4.2 ¿Cuántos incidentes simulados ocurren a menos de 300 m de un colegio en Quito urbano?")
py("""
cerca = go.contar_cerca_de("colegios", 300)
print(cerca["incidentes_unicos"], "incidentes únicos cerca de", cerca["lugares"], "colegios")
cerca["por_lugar"].head()
""")
md("### 4.3 Intersección y recorte")
py("""
parroquia = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
radios = go.zona_de_influencia(go.cargar_osm("colegios"), 300)
parte = go.interseccion(parroquia[["codigo_parroquia", "geometry"]], radios[["nombre", "geometry"]])
print("Pedazos de Quito urbano a menos de 300 m de un colegio:", len(parte))
vias_cerca = go.recortar(vias, go.zona_de_influencia(Point(-78.488945, -0.208713), 500))
vias_cerca.plot(figsize=(5, 5), color="#555555"); plt.title("Vías a 500 m de la EPN"); plt.show()
""")
md("""
### 4.4 Disolver sin promediar

Al juntar provincias en regiones se **suman** incidentes y población, y la tasa se recalcula. La
última columna muestra el error de promediar las tasas:
""")
py("""
con_poblacion = conteo_provincias.dropna(subset=["poblacion"]).copy()
con_poblacion["region"] = con_poblacion["codigo_provincia"].map(go.REGION_POR_PROVINCIA)
regiones = go.disolver_por(con_poblacion, "region", ["incidentes", "poblacion"])
promedio_mal = con_poblacion.groupby("region")["tasa"].mean().round(2).rename("promedio_de_tasas")
regiones.drop(columns="geometry").merge(promedio_mal, on="region")
""")
agente("¿Cuántos delitos hay a menos de 300 m de un colegio en Quito?",
       """# Esta herramienta devuelve dos cosas: un texto para el agente y la zona para el tablero.
mensaje = herramienta["zona_de_influencia"].invoke(
    {"type": "tool_call", "id": "1", "name": "zona_de_influencia",
     "args": {"lugar": "colegios", "metros": 300}})
print(mensaje.content)""")
manos_a_la_obra("¿cuántos incidentes caen cerca?", """
**Objetivo:** dibujar radios de varias distancias alrededor de un tipo de lugar y contar cuántos
incidentes caen dentro de cada uno.

**Paso a paso**

1. Ejecute la celda tal como está: radios de 300, 500 y 1 000 m alrededor de los hospitales de Quito
   urbano.
2. Cambie `LUGAR` por `"upc"` o `"colegios"`.
3. Cambie `DISTANCIAS` por otras tres, **en metros y de menor a mayor**, por ejemplo
   `[100, 250, 500]`.

**Qué debería ver:** una tabla con los incidentes de cada distancia y un mapa con los radios en tres
colores: morado el más pequeño, amarillo el más grande.

**Para pensar:** ¿cuánto crece el conteo al pasar de 300 a 1 000 m? ¿Por qué el radio más grande
casi cubre Quito urbano?

**Si se demora:** con 1 000 m o más hay muchos radios que se superponen; espere unos segundos.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
LUGAR = "hospitales"           # "hospitales", "upc" o "colegios"
DISTANCIAS = [300, 500, 1000]  # en metros, de menor a mayor (tres valores)

# --- de aquí para abajo no hace falta cambiar nada ---
resultados = [go.contar_cerca_de(LUGAR, metros) for metros in DISTANCIAS]
tabla = pd.DataFrame({"metros": DISTANCIAS,
                      "incidentes": [r["incidentes_unicos"] for r in resultados]})
print(tabla.to_string(index=False))
mapa = None
for resultado, color in zip(reversed(resultados), ["#fde725", "#21918c", "#440154"]):
    mapa = resultado["zona"].explore(m=mapa, color=color, style_kwds={"fillOpacity": 0.35},
                                     tiles="OpenStreetMap", tooltip=False)
mapa
""")

# ============================================================== §5
md("""
## 5. Mapas coropléticos, de puntos, de grupos y de calor

### 5.1 Un mismo dato, tres cortes de color

La tasa por provincia con cuantiles, intervalos iguales y cortes naturales:
""")
py("go.mapa_coropletico(conteo_provincias, 'tasa', corte='quantiles')")
py("go.mapa_coropletico(conteo_provincias, 'tasa', corte='equalinterval')")
py("go.mapa_coropletico(conteo_provincias, 'tasa', corte='naturalbreaks', etiquetas='nombre_visible')")
md("### 5.2 Puntos, grupos y calor en Iñaquito")
py("""
inaquito_todos = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)]
go.mapa_de_puntos(inaquito_todos[inaquito_todos["delito"].isin(["ROBO A PERSONAS", "HURTO"])])
""")
py("go.mapa_de_grupos(inaquito_todos)")
py("go.mapa_de_calor(incidentes[incidentes['codigo_canton'] == '1701'])")
agente("Muéstrame el mapa de calor de Pichincha",
       """# Esta herramienta devuelve dos cosas: un texto para el agente y el mapa para el tablero.
mensaje = herramienta["mostrar_mapa_incidentes"].invoke(
    {"type": "tool_call", "id": "2", "name": "mostrar_mapa_incidentes",
     "args": {"provincia": "Pichincha", "tipo_mapa": "calor"}})
print(mensaje.content)
mensaje.artifact""")
manos_a_la_obra("el mismo dato, cuatro mapas", """
**Objetivo:** ver un mismo conjunto de incidentes con los cuatro tipos de mapa y comparar qué cuenta
cada uno.

**Paso a paso**

1. Ejecute la celda tal como está: el mapa de calor de robos a personas en Guayas.
2. Cambie `TIPO_MAPA` por `"coropletico"`, `"puntos"` y `"grupos"`, uno a la vez.
3. Cambie `PROVINCIA` por la suya (nombre con o sin tildes, o código entre comillas).
4. Cambie `TIPO_DELITO` por otro tipo (por ejemplo `"HURTO"`) o por `None`, **sin comillas**, para
   ver todos.
5. Con `"coropletico"`, cambie `CORTE` y vea cómo cambia la historia.

**Qué debería ver:** un mapa interactivo distinto en cada caso.

**Para pensar:** ¿qué cuenta el mapa de calor que no cuenta el coroplético? ¿Con cuál
recomendaría dónde patrullar?

**Si sale un error de tipo de delito:** el mensaje lista los tipos válidos; copie uno exactamente.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PROVINCIA = "Guayas"             # nombre o código entre comillas
TIPO_DELITO = "ROBO A PERSONAS"  # un tipo de go.tipos_de_delito(), o None para todos
TIPO_MAPA = "calor"              # "coropletico", "puntos", "grupos" o "calor"
CORTE = "quantiles"              # "quantiles", "equalinterval" o "naturalbreaks"

# --- de aquí para abajo no hace falta cambiar nada ---
go.mapa_incidentes(PROVINCIA, TIPO_DELITO, TIPO_MAPA, CORTE)
""")

# ============================================================== §6 · Taller
md("""
## 6. 🧩 Taller (en casa): ¿están las UPC donde ocurren los incidentes?

Ahora usted junta todo el módulo. Trabaje con **Quito urbano** (parroquia `170150`) y las
**UPC de OpenStreetMap**.

**Cómo funciona:** cada pregunta tiene una celda con `respuesta_N = ...`. Reemplace los `...` por su
código y ejecute. `go.revisar` dice ✔ si acertó, ✘ si no, o "pendiente" si aún no responde, **sin
revelar la respuesta correcta**. Si se traba, abra la pista. Las preguntas van en orden: cada una usa
lo que guardó en la anterior.

Ya tiene cargados `incidentes` (con `codigo_parroquia` y `estado_coordenadas`). Cargue las UPC:
""")
py('upc = go.cargar_osm("upc")\nprint(len(upc), "UPC en Quito urbano")')
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Las celdas de respuesta ya están resueltas.")
pregunta_taller(1, "¿Cuántos incidentes **con coordenadas reparadas** hay en Quito urbano?",
    "Filtre por `codigo_parroquia == '170150'` y por `estado_coordenadas == 'reparada'`. Guarde ese "
    "filtro como `quito_urbano`: lo usará en las siguientes preguntas.", """
quito_urbano = incidentes[(incidentes["codigo_parroquia"] == "170150")
                          & (incidentes["estado_coordenadas"] == "reparada")]
respuesta_1 = len(quito_urbano)
""")
pregunta_taller(2, "¿Cuál es el **tipo de delito más frecuente** en Quito urbano?",
    "`value_counts()` sobre la columna `delito`, y luego `idxmax()`; o la tabla de frecuencias.", """
respuesta_2 = quito_urbano["delito"].value_counts().idxmax()
""")
pregunta_taller(3, "¿A qué **distancia promedio** (en metros) está un incidente de su UPC más cercana?",
    "`go.mas_cercano(quito_urbano, upc, \"osm_id\")` agrega `lugar_mas_cercano` y `distancia_m`. "
    "Guarde el resultado como `cerca`.", """
cerca = go.mas_cercano(quito_urbano, upc, "osm_id")
respuesta_3 = cerca["distancia_m"].mean()
""")
pregunta_taller(4, "¿Cuál es el `osm_id` de la UPC que tiene **más incidentes** para los que es la más cercana?",
    "Agrupe `cerca` por `lugar_mas_cercano`, cuente con `size()` y busque el máximo con `idxmax()`. "
    "Muchas UPC no tienen nombre en OpenStreetMap; por eso se usa el `osm_id`.", """
respuesta_4 = cerca.groupby("lugar_mas_cercano").size().idxmax()
print(upc.loc[upc["osm_id"] == respuesta_4, "nombre"].iloc[0])
""")
pregunta_taller(5, "¿Cuántos incidentes quedan a **más de 1 000 m** de cualquier UPC? ¿En qué subcircuitos se concentran?",
    "Compare `distancia_m > 1000` y súmelo. Para los subcircuitos: `value_counts()` sobre `subcircuito`.", """
lejanos = cerca[cerca["distancia_m"] > 1000]
respuesta_5 = len(lejanos)
print(lejanos.loc[lejanos["subcircuito"] != "S/D", "subcircuito"].value_counts().head())
""")
md("""
#### Pregunta 6: el mapa que lo cuenta

Haga un mapa con los incidentes lejanos (más de 1 000 m) y todas las UPC encima. Escriba debajo, en
una frase, qué recomendaría a la Policía. Esta pregunta no tiene revisión automática: se comenta en
la próxima clase. Recuerde que los incidentes son **simulados** y que OpenStreetMap no tiene todas
las UPC: se evalúa el método, no a la Policía.
""")
if SOLUCIONES:
    py("""
mapa = lejanos.explore(color="#c0392b", marker_kwds={"radius": 3}, tiles="OpenStreetMap",
                       tooltip=["delito", "subcircuito", "distancia_m"])
upc.explore(m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"])
""")
else:
    py("# ✏️ su mapa aquí")

# ============================================================== §7
md("""
## 7. Comprobación con `geoia`

Las funciones escritas en clase deben dar lo mismo que la versión oficial del paquete.
""")
py("""
comprobaciones = {
    "tasa": calcular_tasa_clase(60, 40_000) == go.calcular_tasa(60, 40_000),
    "frecuencias": frecuencias["frec_abs"].tolist()
        == go.tabla_frecuencias(incidentes, "delito")["frecuencia_absoluta"].tolist(),
    "unión por código": bien["poblacion"].sum() == go.unir_por_codigo(
        gi.cargar_limites("provincias"), tabla_poblacion, "codigo_provincia")[0]["poblacion"].sum(),
}
for nombre, igual in comprobaciones.items():
    assert igual, nombre
    print(f"✔ {nombre}: igual a la versión oficial")
""")
md("""
---
**Datos:** incidentes y conteos de delitos modificados por el autor (**simulados**); población 2017
y encuesta sociodemográfica: INEC; capas: INEC y SEMPLADES; vías y lugares: © colaboradores de
OpenStreetMap. El glosario y la bibliografía están al final de la presentación.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("02_operaciones_soluciones.ipynb" if SOLUCIONES
                                 else "02_operaciones.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
