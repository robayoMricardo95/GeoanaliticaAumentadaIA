"""Genera notebooks/02_operaciones.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_02.py .
    python scripts/construir_cuaderno_02.py . soluciones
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


def saber_mas(texto):
    md(f"<details>\n<summary><b>Para saber más</b> (notas para el expositor)</summary>\n\n"
       f"{texto.strip()}\n\n</details>")


SOLUCIONES = len(sys.argv) > 2 and sys.argv[2] == "soluciones"


def manos_a_la_obra(titulo, consigna, codigo):
    md(f"### ✏️ Manos a la obra: {titulo}\n\n{consigna.strip()}\n\n"
       "Cambie los valores en MAYÚSCULAS de la primera parte de la celda y vuelva a ejecutarla.")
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
    md(f"### ¿Cómo se lo pedirás al agente?\n\nEn el módulo 05 bastará con escribir: "
       f"*«{pregunta}»*. El agente elige la herramienta y sus parámetros; esto es lo que hará:")
    py(codigo)


md("""
# Módulo 02 · Datos y operaciones espaciales

**GeoIA con Python** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

> "Un mapa es como una lasaña: la gracia no está en cada capa por separado, sino en lo que pasa
> cuando las juntas."

### Contenido
8. Los tres tipos de datos espaciales
10. Anatomía de un dato espacial y las capas de la clase
11. Trabajar con los atributos sin romper el mapa
12. Relaciones entre geometrías, conteos y tasas
13. Geoprocesos: buffer, intersección, recorte y disolución
14. Mapas coropléticos, de puntos, de grupos y de calor
15. Del material en R al módulo 2, y comprobación con `geoia`

> Los incidentes vienen de la base del curso anterior, **modificada por el autor con un factor de
> simulación**: se rotulan *simulado*. La población es del INEC (2017) y las estadísticas
> sociodemográficas, de la encuesta del INEC.
""")
py("""
import warnings

import geopandas as gpd
import matplotlib.pyplot as plt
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

# ============================================================== §8
md("""
## 8. Los tres tipos de datos espaciales

Antes de analizar cualquier dato espacial hay que hacerse **una sola pregunta: ¿qué es lo que
varía por azar?**

| Tipo | Qué tengo | Ejemplo cotidiano | La pregunta típica |
| --- | --- | --- | --- |
| **1. Geoestadístico** | Mediciones en algunos puntos de algo que existe en todas partes | La temperatura en las estaciones | ¿Cuánto hace en mi casa, donde no hay estación? |
| **2. De áreas (lattice)** | Un valor por cada zona | Tasa de robos por parroquia | ¿Las parroquias con más robos están juntas? |
| **3. Patrón de puntos** | La ubicación de eventos | Dónde ocurrió cada accidente | ¿Los accidentes se amontonan en ciertas esquinas? |

> **Gancho:** "Es como el clima, la libreta de calificaciones y los mosquitos. El clima está en
> todas partes y solo lo medimos en algunos puntos. Las notas vienen por materia, ya agrupadas. Y
> los mosquitos… aparecen donde les da la gana."
""")
saber_mas("""
- **Fuente:** Cressie, *Statistics for Spatial Data* (1993). Geoestadístico: región fija y
  continua, lo aleatorio es el valor. Lattice: zonas fijas que se cuentan, lo aleatorio es el valor
  de cada zona. Patrón de puntos: lo aleatorio son las ubicaciones.
- **Corrección del blog:** "fijo" no significa "elegido por el investigador", sino **dado de
  antemano**.
- Aquí solo se aprende a **reconocer** el tipo; el variograma, el kriging o el índice de Moran van
  en sus módulos.
""")
md("""
### 8.2 Datos geoestadísticos

Llueve en todas partes, pero solo hay estaciones en algunos puntos. Estimar donde no se midió se
llama **interpolar**.

> **Gancho:** "Interpolar es lo que hacen las abuelas cuando dicen *si en la casa de la vecina
> llovió, aquí también llovió*."
""")
py("gi.graficar_geoestadistico()")
saber_mas("""
- **Corrección del blog:** el investigador elige los **puntos de muestreo**, no "el área". El mapa
  de burbujas de Argentina eran datos de área; aquí se usan estaciones simuladas en Quito.
""")
md("""
### 8.3 Datos de áreas (lattice) y la tasa por 100 000

Zonas con un valor cada una. **El mapa de conteos que miente:** con el *número* de incidentes,
Guayas y Pichincha siempre salen arriba, porque ahí vive más gente. La solución es la **tasa**:

$$\\text{tasa} = \\frac{\\text{número de casos}}{\\text{población}} \\times 100\\,000$$

| Cantón (simulado) | Robos | Población | Tasa por 100 000 hab. |
| --- | --- | --- | --- |
| Grande | 1 000 | 2 000 000 | 50 |
| Pequeño | 60 | 40 000 | 150 |

> **Gancho:** "Decir que Quito tiene más robos que Puerto Quito es como decir que una familia de
> diez come más arroz que una de dos."
""")
py("""
def calcular_tasa_clase(casos, poblacion, por=100_000):
    \"\"\"Tasa por cada 100 000 habitantes (versión de clase).\"\"\"
    return round(casos / poblacion * por, 2)

print("Grande :", calcular_tasa_clase(1_000, 2_000_000))
print("Pequeño:", calcular_tasa_clase(60, 40_000))
""")
saber_mas("""
- **Corrección del blog:** las zonas **vienen dadas** (INEC, municipio); "accidentalidad en sitios
  de una ciudad" son puntos: el ejemplo correcto es "por parroquia urbana".
- **Advertencias:** con poca gente la tasa salta por azar; en salud se usan tasas ajustadas por
  edad. Lo importante es el **mismo denominador** para todas las zonas.
""")
md("""
### 8.4 Patrones de puntos

| Patrón | Cómo se ve | Ejemplo |
| --- | --- | --- |
| **Aleatorio** | Sin orden | La referencia teórica |
| **Agrupado** | Amontonados | Robos alrededor de un centro comercial |
| **Regular** | Espaciados | Gasolineras en una carretera |
""")
py("gi.graficar_patrones()")
saber_mas("""
- **Correcciones del blog:** en un patrón de puntos **no se seleccionan sitios**; los eventos son
  discretos, lo que puede ser continuo es su marca (patrón marcado: el tipo de delito).
""")
md("""
#### Mini-ejercicio

Clasifique: (1) contaminación en 12 estaciones de Quito; (2) matrículas por parroquia;
(3) nidos de cóndor en el Antisana; (4) pobreza por cantón; (5) baches reportados este mes.

<details><summary>Respuestas</summary>

1 Geoestadístico · 2 Lattice · 3 Patrón de puntos · 4 Lattice · 5 Patrón de puntos
</details>
""")

# ============================================================== §10
md("""
## 10. Anatomía de un dato espacial y las capas de la clase

Un dato espacial en Python se arma en tres pisos, como una casa:

| Piso | Qué es | En Python | Analogía |
| --- | --- | --- | --- |
| 1. La forma | Una geometría suelta | `shapely.Point`, `Polygon`… | Un dibujo en una servilleta |
| 2. La forma con dirección | Geometrías con su sistema de coordenadas | `GeoSeries` | El dibujo pegado en el mapa con chinches |
| 3. La ficha completa | Tabla con atributos y geometría | `GeoDataFrame` | El expediente: quién es, qué hizo y dónde vive |
""")
py("""
forma = Point(-78.49, -0.21)                                   # piso 1
con_direccion = gpd.GeoSeries([forma], crs="EPSG:4326")         # piso 2
ficha = gpd.GeoDataFrame({"lugar": ["Quito"]}, geometry=con_direccion)  # piso 3
print(type(forma).__name__, "→", type(con_direccion).__name__, "→", type(ficha).__name__)
ficha
""")
md("""
### Las capas de la clase

| Capa | Tipo | De dónde sale |
| --- | --- | --- |
| **Incidentes** | Puntos | Base del curso (simulada por el autor), con fecha, hora, delito y su **pertenencia** declarada |
| **Vías** y **colegios** | Líneas y puntos | OpenStreetMap (Quito urbano, descargadas una sola vez) |
| **Provincias, parroquias y subcircuitos** | Polígonos | INEC y SEMPLADES |
""")
md("Así vienen los incidentes en la base original: la longitud perdió el punto decimal.")
py("""
originales = go.cargar_incidentes(reparados=False)
originales[["fecha", "hora", "delito", "provincia", "parroquia", "subcircuito",
            "latitud_original", "longitud_original"]].head()
""")
md("""
Cada incidente dice a qué provincia, cantón, parroquia y subcircuito **pertenece**. Con esa
pertenencia le asignamos, una sola vez, los **códigos** de las capas oficiales. Las coordenadas se
reparan con una **caja negra** que veremos a fondo en el módulo 03.
""")
py("""
incidentes = go.cargar_incidentes()
_, reporte = go.homologar_pertenencia(originales[["provincia", "canton", "parroquia", "subcircuito"]])
pd.DataFrame(reporte).T[["total", "sin_codigo", "sin_dato", "porcentaje_con_codigo"]]
""")
py("""
print("Coordenadas reparadas:", (incidentes["estado_coordenadas"] == "reparada").mean().round(4) * 100, "%")
vias, colegios = go.cargar_osm("vias"), go.cargar_osm("colegios")
subcircuitos = go.cargar_subcircuitos()
print(len(vias), "tramos de vía ·", len(colegios), "colegios ·", len(subcircuitos), "subcircuitos")
""")
saber_mas("""
- **Equivalencia con R:** `sfg` → `shapely`; `sfc` → `GeoSeries`; `sf` → `GeoDataFrame`.
- **Corrección del blog:** `sfg` significa *simple feature geometry*, no "sf objects".
- **Corrección del blog:** el texto decía EPSG 4236; es **4326**.
- **Corrección del blog:** la comparación con `sp`, `rgdal` y `rgeos` ya no aplica: se retiraron.
- **Las vías** son solo líneas para dibujar, medir y cruzar; tratarlas como red es del módulo 6.
""")
manos_a_la_obra("su capa sobre Quito", """
Cargue una capa de OpenStreetMap, revise su sistema de coordenadas y póngala sobre Quito urbano.
¿Dónde se concentran los hospitales? ¿Y las UPC?
""", """
CAPA = "hospitales"  # ✏️ "hospitales", "upc" o "colegios"

lugares = go.cargar_osm(CAPA)
print(f"{len(lugares)} {CAPA} · se guardan en EPSG:{lugares.crs.to_epsg()} "
      f"· para medir: EPSG:{lugares.to_crs(32717).crs.to_epsg()}")
quito_urbano = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
mapa = quito_urbano.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05},
                            tiles="OpenStreetMap", tooltip=False)
lugares.explore(m=mapa, color="#c0392b", tooltip=["nombre", "tipo"], marker_kwds={"radius": 4})
""")
agente("¿Cuántos incidentes hay por provincia?",
       'print(herramienta["contar_por_zona"].invoke({"nivel": "provincias", "cantidad": 5}))')

# ============================================================== §11
md("""
## 11. Trabajar con los atributos sin romper el mapa

La mayor parte del trabajo con mapas es **ordenar la tabla** que está detrás. Un `GeoDataFrame`
es una tabla de pandas: la geometría viaja sola con cada fila.

| Quiero… | En R (tidyverse) | En Python (pandas) | ¿Conserva el mapa? |
| --- | --- | --- | --- |
| Quedarme con unas columnas | `select()` | `gdf[["col1", "geometry"]]` | Sí, si incluyo `geometry` |
| Quedarme con unas filas | `filter()` | `gdf.query("poblacion > 10000")` | Sí |
| Crear una columna | `mutate()` | `gdf.assign(tasa=...)` | Sí |
| Ordenar | `arrange()` | `gdf.sort_values("tasa")` | Sí |
| Unir con otra tabla | `left_join()` | `gdf.merge(tabla, on="codigo")` | Sí, **si el mapa va a la izquierda** |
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
> **Gancho:** "Unir tablas es como un matrimonio: si el mapa no entra primero a la iglesia, sale
> soltero… y sin geometría."
""")
py("""
tabla_poblacion = provincias.drop(columns="geometry")[["codigo_provincia", "poblacion"]]
bien = gi.cargar_limites("provincias").merge(tabla_poblacion, on="codigo_provincia")
mal = tabla_poblacion.merge(gi.cargar_limites("provincias"), on="codigo_provincia")
print("Mapa a la izquierda:", type(bien).__name__, "| mapa a la derecha:", type(mal).__name__)
""")
md("**Siempre por código, y como texto.** Si el código se lee como número, Azuay (`01`) se vuelve `1` y la unión falla:")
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
md("El código DPA es **jerárquico**: 2 dígitos la provincia, 4 el cantón y 6 la parroquia.")
py("""
ejemplo = incidentes["codigo_parroquia"].dropna().iloc[0]
print(ejemplo, "→ provincia", ejemplo[:2], "· cantón", ejemplo[:4], "· parroquia", ejemplo[:6])
""")
md("**La tabla de frecuencias.** Antes de mapear, contamos: ¿cuántos delitos de cada tipo hay?")
py("""
frecuencias = incidentes["delito"].value_counts().to_frame("frec_abs")
frecuencias["frec_rel"] = frecuencias["frec_abs"] / frecuencias["frec_abs"].sum() * 100
frecuencias["frec_rel_acum"] = frecuencias["frec_rel"].cumsum()
frecuencias.head(8)
""")
md("La encuesta sociodemográfica del INEC, agregada por cantón como en el script 2.1 (jóvenes de 12 a 26 años):")
py("""
encuesta = go.agregar_encuesta_por_canton()
print("Cantones sin pareja en el mapa:", encuesta.attrs["reporte"]["sin_pareja"])
encuesta.dropna(subset=["encuestados"])[["codigo_canton", "nombre_visible", "encuestados",
                                        "primaria_pct", "secundaria_pct", "universitario_pct"]].head()
""")
saber_mas("""
- **La regla del orden:** el resultado es un `GeoDataFrame` solo si la tabla espacial va a la
  izquierda.
- **Unión por código, no por nombre.** El script 2.2 unía por nombre; los nombres fallan por
  tildes o abreviaturas. Aquí la pertenencia se homologa una vez y todo se une por código DPA.
- **Lo que no cruzó:** `merge(..., indicator=True)`; `go.unir_por_codigo` lo resume en su reporte.
- **Encuesta:** se muestran porcentajes además de conteos, porque los conteos dependen de cuántas
  personas se encuestaron. Nunca se muestran registros individuales.
""")
manos_a_la_obra("la encuesta en el mapa", """
Elija un indicador de la encuesta del INEC y una provincia. La encuesta ya está unida a los
cantones **por código**: solo falta pintarla. ¿Qué cantones tienen más jóvenes universitarios?
""", """
VARIABLE = "universitario_pct"  # ✏️ "primaria_pct", "secundaria_pct" o "universitario_pct"
PROVINCIA = "17"                # ✏️ código de 2 dígitos, como texto ("09" es Guayas)

cantones = encuesta[encuesta["codigo_provincia"] == PROVINCIA]
print(f"{len(cantones)} cantones · sin datos de la encuesta: {cantones[VARIABLE].isna().sum()}")
go.mapa_coropletico(cantones.dropna(subset=[VARIABLE]), VARIABLE, etiquetas="nombre_visible")
""")
agente("¿Qué parroquias de Guayas tienen más hurtos?",
       'print(herramienta["contar_por_zona"].invoke({"nivel": "parroquias", "provincia": "Guayas", "tipo_delito": "HURTO", "cantidad": 5}))')

# ============================================================== §12
md("""
## 12. Relaciones entre geometrías, conteos y tasas

| Pregunta | Nombre | En Python | Ejemplo cotidiano |
| --- | --- | --- | --- |
| ¿Se tocan o se cruzan? | Intersecta | `a.intersects(b)` | ¿La ruta del bus pasa por mi barrio? |
| ¿No tienen nada que ver? | Disjunto | `a.disjoint(b)` | Galápagos y Carchi |
| ¿Está completamente adentro? | Dentro de | `a.within(b)` | La Carolina dentro de Quito |
| ¿Solo se rozan en el borde? | Toca | `a.touches(b)` | Dos casas que comparten pared |
| ¿Está a menos de X metros? | A distancia | `a.dwithin(b, 500)` | Farmacias a 500 m de mi casa |

> **Gancho:** "Las relaciones espaciales son como las de Facebook: 'es complicado' (intersecta),
> 'cada uno por su lado' (disjunto) y 'solo nos rozamos en la puerta' (toca)."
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
**De puntos a zonas.** En el curso contamos cada incidente en la zona a la que **pertenece**
(como `group_by` en R) y unimos el conteo al mapa por código. Con eso pasamos del patrón de puntos
(tipo 3) a datos de área (tipo 2), y calculamos la tasa con la población del INEC 2017.
""")
py("""
conteo_provincias = go.contar_por_zona("provincias")
conteo_provincias.drop(columns="geometry").sort_values("tasa", ascending=False)[
    ["nombre_visible", "incidentes", "poblacion", "tasa", "aviso"]].head(8)
""")
py("go.graficar_conteo_vs_tasa_provincias()")
md("""
También podríamos contar **por ubicación** (unión espacial con las coordenadas reparadas). En
Quito, ¿cuánto coinciden los dos caminos? Las diferencias las estudiamos en el módulo 03.
""")
py("""
comparacion = go.comparar_conteos("1701")
print("Parroquias de Quito con el mismo conteo:", comparacion.attrs["porcentaje_coinciden"], "%")
comparacion.head(8)
""")
md("¿Cuál es la UPC más cercana a cada incidente de Iñaquito? (distancia en metros)")
py("""
inaquito = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)].head(200)
go.mas_cercano(inaquito, go.cargar_osm("upc"))[["delito", "lugar_mas_cercano", "distancia_m"]].head()
""")
saber_mas("""
- **Nueve intersecciones:** las relaciones salen del estándar *Simple Features*; son iguales en R,
  Python, QGIS y PostGIS.
- **El ejemplo del blog** sirve tal cual: el punto 1 está dentro; el punto 2 toca el borde pero no
  está dentro.
- **Trampa al contar por ubicación:** un punto en el borde "intersecta" a dos zonas; por eso se usa
  "dentro de" y se verifican duplicados.
- **Distancias:** en EPSG:4326 serían grados; `dwithin` y `sjoin_nearest` se hacen en EPSG:32717.
""")
manos_a_la_obra("cada incidente con su lugar más cercano", """
Elija un subcircuito de Quito y un tipo de lugar. Cada línea une un incidente con su lugar más
cercano; el color dice la distancia. ¿Hay incidentes lejos de toda UPC?
""", """
SUBCIRCUITO = "IÑAQUITO"  # ✏️ por ejemplo "MARISCAL", "COTOCOLLAO", "CHILLOGALLO"
LUGAR = "upc"             # ✏️ "upc", "hospitales" o "colegios"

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
agente("¿Qué provincia tiene la tasa más alta de robos a personas?",
       'print(herramienta["calcular_tasa"].invoke({"tipo_delito": "ROBO A PERSONAS"}))')

# ============================================================== §13
md("""
## 13. Geoprocesos: buffer, intersección, recorte y disolución

| Geoproceso | Qué hace | En Python | Ejemplo |
| --- | --- | --- | --- |
| **Buffer** | Zona a X metros alrededor | `gdf.buffer(500)` | 500 m alrededor de un colegio |
| **Intersección** | La parte que comparten dos capas | `gpd.overlay(a, b, how="intersection")` | Qué parte de una parroquia cae en ese radio |
| **Recorte** | Corta una capa con la forma de otra | `gpd.clip(vias, parroquia)` | Solo las calles de una zona |
| **Disolución** | Junta polígonos que comparten un valor | `gdf.dissolve(by="canton")` | Parroquias → cantón |

> **Gancho:** "El buffer es la versión geográfica de la distancia social: dibuja la burbuja de
> dos metros… pero de 500."
""")
md("**Siempre en metros.** Un buffer de 300 en grados cubriría el planeta entero:")
py("""
en_grados = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326).buffer(300)
print("Buffer 'de 300' en grados → ancho:", round(en_grados.total_bounds[2] - en_grados.total_bounds[0]), "grados")
en_metros = go.zona_de_influencia(Point(-78.49, -0.21), 300)
gi.medir_area(en_metros)
""")
md("**¿Cuántos incidentes simulados ocurren a menos de 300 m de un colegio en Quito urbano?**")
py("""
cerca = go.contar_cerca_de("colegios", 300)
print(cerca["incidentes_unicos"], "incidentes únicos cerca de", cerca["lugares"], "colegios")
cerca["por_lugar"].head()
""")
py("""
parroquia = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
radios = go.zona_de_influencia(go.cargar_osm("colegios"), 300)
parte = go.interseccion(parroquia[["codigo_parroquia", "geometry"]], radios[["nombre", "geometry"]])
print("Pedazos de Quito urbano a menos de 300 m de un colegio:", len(parte))
vias_cerca = go.recortar(vias, go.zona_de_influencia(Point(-78.488945, -0.208713), 500))
vias_cerca.plot(figsize=(5, 5), color="#555555"); plt.title("Vías a 500 m de la EPN"); plt.show()
""")
md("**Disolver sin promediar:** al juntar provincias en regiones se **suman** incidentes y población, y la tasa se recalcula.")
py("""
con_poblacion = conteo_provincias.dropna(subset=["poblacion"]).copy()
con_poblacion["region"] = con_poblacion["codigo_provincia"].map(go.REGION_POR_PROVINCIA)
regiones = go.disolver_por(con_poblacion, "region", ["incidentes", "poblacion"])
promedio_mal = con_poblacion.groupby("region")["tasa"].mean().round(2).rename("promedio_de_tasas")
regiones.drop(columns="geometry").merge(promedio_mal, on="region")
""")
saber_mas("""
- **El buffer se mide en las unidades del sistema de coordenadas:** siempre en EPSG:32717.
- **Corrección del script 2:** promediaba todas las columnas al agrupar por región. Conteos y
  población se suman; las tasas se recalculan (el promedio de tasas no es la tasa de la región).
- **Intersección vs. relación:** `intersects` dice sí o no; `overlay` devuelve el pedazo.
- Otras opciones de `overlay`: `"union"`, `"difference"`, `"symmetric_difference"`.
""")
manos_a_la_obra("¿cuántos incidentes caen cerca?", """
Elija un tipo de lugar y varias distancias. Los radios se dibujan en metros (EPSG:32717) y se
cuentan los incidentes que caen dentro de cada uno. ¿Cuánto crece el conteo al pasar de 300 a 1 000 m?
""", """
LUGAR = "hospitales"           # ✏️ "hospitales", "upc" o "colegios"
DISTANCIAS = [300, 500, 1000]  # ✏️ en metros, de menor a mayor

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
agente("¿Cuántos delitos hay a menos de 300 m de un colegio en Quito?",
       """mensaje = herramienta["zona_de_influencia"].invoke(
    {"type": "tool_call", "id": "1", "name": "zona_de_influencia",
     "args": {"lugar": "colegios", "metros": 300}})
print(mensaje.content)""")

# ============================================================== §14
md("""
## 14. Mapas coropléticos, de puntos, de grupos y de calor

| Mapa | Qué muestra | Sirve para |
| --- | --- | --- |
| **Coroplético** | Cada zona pintada según su valor | Comparar zonas (con tasas, nunca con conteos) |
| **De puntos** | Cada evento en su lugar exacto | Ver dónde pasó cada delito |
| **De grupos** | Puntos que se juntan en un número | Muchos puntos sin saturar |
| **De calor** | Una mancha donde hay más puntos | Concentraciones a simple vista |

> **Gancho:** "El mapa de calor es el chisme del barrio: te dice dónde hay movimiento, pero no si
> es cierto. Para comprobarlo, esperen al módulo 7."
""")
md("**Un mismo dato, tres cortes, tres historias:**")
py("go.mapa_coropletico(conteo_provincias, 'tasa', corte='quantiles')")
py("go.mapa_coropletico(conteo_provincias, 'tasa', corte='equalinterval')")
py("go.mapa_coropletico(conteo_provincias, 'tasa', corte='naturalbreaks', etiquetas='nombre_visible')")
md("Puntos por tipo de delito en Iñaquito (como en el script 2.1), grupos y calor:")
py("""
inaquito_todos = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)]
go.mapa_de_puntos(inaquito_todos[inaquito_todos["delito"].isin(["ROBO A PERSONAS", "HURTO"])])
""")
py("go.mapa_de_grupos(inaquito_todos)")
py("go.mapa_de_calor(incidentes[incidentes['codigo_canton'] == '1701'])")
saber_mas("""
- **Corrección del script 2.1:** su "mapa de calor" era un coroplético. El de calor se calcula
  desde los **puntos** y no respeta límites de parroquias.
- **Escala logarítmica:** con tasas y cuantiles ya no hace falta.
- **Sin jitter:** mover los puntos al azar cambia la ubicación real.
- **Trampa:** `HeatMap` recibe [latitud, longitud].
- **Mapa base:** Stamen ahora pide registro; usamos OpenStreetMap, sin clave.
- **Etiquetas:** en el punto representativo, que siempre cae dentro del polígono.
""")
manos_a_la_obra("el mismo dato, cuatro mapas", """
Elija una provincia, un tipo de delito y un tipo de mapa. Compare: ¿qué cuenta el mapa de calor que
no cuenta el coroplético?
""", """
PROVINCIA = "Guayas"            # ✏️ nombre o código
TIPO_DELITO = "ROBO A PERSONAS" # ✏️ uno de go.tipos_de_delito(), o None para todos
TIPO_MAPA = "calor"             # ✏️ "coropletico", "puntos", "grupos" o "calor"
CORTE = "quantiles"             # ✏️ "quantiles", "equalinterval" o "naturalbreaks"

go.mapa_incidentes(PROVINCIA, TIPO_DELITO, TIPO_MAPA, CORTE)
""")
agente("Muéstrame el mapa de calor de Pichincha",
       """mensaje = herramienta["mostrar_mapa_incidentes"].invoke(
    {"type": "tool_call", "id": "2", "name": "mostrar_mapa_incidentes",
     "args": {"provincia": "Pichincha", "tipo_mapa": "calor"}})
print(mensaje.content)
mensaje.artifact""")

# ============================================================== Taller final
md("""
## Taller final: ¿están las UPC donde ocurren los incidentes?

Ahora usted junta todo el módulo. Trabaje con **Quito urbano** (parroquia `170150`) y las
**UPC de OpenStreetMap**. Después de cada respuesta, `go.revisar` dice ✔ o ✘, sin revelar el
valor correcto. Si se traba, abra la pista.

Ya tiene cargados `incidentes` (con `codigo_parroquia` y `estado_coordenadas`). Cargue las UPC:
""")
py('upc = go.cargar_osm("upc")\nprint(len(upc), "UPC en Quito urbano")')
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Las celdas de respuesta ya están resueltas.")
pregunta_taller(1, "¿Cuántos incidentes **con coordenadas reparadas** hay en Quito urbano?",
    "Filtre por `codigo_parroquia == '170150'` y por `estado_coordenadas == 'reparada'`. Guarde ese "
    "filtro: lo usará en las siguientes preguntas.", """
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

Haga un mapa con los incidentes lejanos (más de 1 000 m) y todas las UPC encima. Escriba debajo,
en una frase, qué recomendaría a la Policía. Este no tiene revisión automática: se comenta en clase.
""")
if SOLUCIONES:
    py("""
mapa = lejanos.explore(color="#c0392b", marker_kwds={"radius": 3}, tiles="OpenStreetMap",
                       tooltip=["delito", "subcircuito", "distancia_m"])
upc.explore(m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"])
""")
else:
    py("# ✏️ su mapa aquí")
saber_mas("""
- **Valores de referencia** (para el expositor): unos 29 450 incidentes, robo a personas como el
  más frecuente, ≈ 413 m de distancia promedio y unos 840 incidentes a más de 1 km.
- **Cuidado al interpretar:** los incidentes son **simulados** y OpenStreetMap no tiene todas las
  UPC. La conclusión es sobre el método, no una evaluación real de la Policía.
- **Puente:** con esa pregunta empieza el módulo 06 (accesibilidad y redes).
""")

# ============================================================== §15
md("""
## 15. Del material en R al módulo 2 en Python

| Material | Qué aporta | Qué se descarta o se mueve |
| --- | --- | --- |
| Blog "Manipulación y tratamiento de datos" | Tres pisos, atributos, relaciones con el polígono y los cuatro puntos | `sp`, `rgdal`, `rgeos`; Shiny (módulo 4) |
| Script 2 | Uniones por código, filtros, disolución, tasa por 100 000 | El ajuste fino de `ggplot` |
| Script 2.1 | Coroplético, capas, relaciones, agregación por pertenencia | La limpieza de coordenadas (módulo 3) |
| Script 2.2 | Puntos, grupos, puntos por tipo de delito | La limpieza (módulo 3) |

**Pasa al módulo 03:** cómo funciona por dentro la reparación de coordenadas y la comparación entre
la zona declarada y la zona donde cae el punto.
""")
md("### Comprobación con `geoia`\n\nLas funciones escritas en clase deben dar lo mismo que la versión oficial.")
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
## Glosario

| Término | Definición sencilla |
| --- | --- |
| GeoSeries | Lista de geometrías con su sistema de coordenadas |
| Pertenencia declarada | La zona a la que el registro dice que pertenece |
| Código DPA | Código del INEC: 2 dígitos provincia, 4 cantón, 6 parroquia |
| Unión por código | Juntar dos tablas usando el código, con el mapa a la izquierda |
| Unión espacial | Pegar a cada punto los datos de la zona donde cae |
| Relación espacial | Pregunta entre geometrías: intersecta, disjunto, dentro de, toca, a distancia |
| Tasa por 100 000 hab. | Casos divididos para la población, por 100 000 |
| Buffer (zona de influencia) | Zona a X metros alrededor de algo |
| Intersección / recorte | La parte compartida / cortar con la forma de otra capa |
| Disolución | Juntar zonas que comparten un valor, sumando sus datos |
| Coroplético | Mapa con cada zona pintada según su valor |
| Cuantiles / intervalos iguales / cortes naturales | Formas de cortar los colores de un coroplético |
| Mapa de calor | Mancha que se intensifica donde hay más puntos |
| Punto representativo | Punto que siempre cae dentro del polígono (mejor que el centroide para etiquetas) |

## Bibliografía

- Dorman, Graser, Nowosad y Lovelace (2025). *Geocomputation with Python*. CRC Press. py.geocompx.org
- Rey, Arribas-Bel y Wolf (2023). *Geographic Data Science with Python*. CRC Press.
- Cressie, N. (1993). *Statistics for Spatial Data*. Wiley.
- Documentación de GeoPandas: `overlay`, `dissolve`, `sjoin`.

**Datos:** incidentes y conteos de delitos modificados por el autor (**simulados**); población 2017
y encuesta sociodemográfica: INEC; capas: INEC y SEMPLADES; vías y lugares: © colaboradores de
OpenStreetMap.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("02_operaciones_soluciones.ipynb" if SOLUCIONES
                                 else "02_operaciones.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
