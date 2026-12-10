"""Genera notebooks/02_operaciones.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_02.py .
    python scripts/construir_cuaderno_02.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/02_operaciones.

Reglas del cuaderno (tres niveles de resumen; el resumen va siempre antes del código):
- Nivel 1 · acción corta: una introducción breve, el código mínimo y el resultado.
- Nivel 2 · varios problemas: lista numerada "problema → cómo se resuelve" y el código con cada línea
  marcada con su número.
- Nivel 3 · problema y solución largos: el detalle y la estrategia en texto; el código queda plegado
  (`oculto`), comentado por secciones. Las funciones principales llevan "🔎 Ver la función".
- Primero se ve, después se guarda: antes de usar una tabla se mira; antes de usar una función
  del curso (`go.`) se hace a mano con pandas o geopandas, y se dice qué agrega la del curso.
- Cada función del curso trae una caja plegable "🔧 Por dentro": de dónde salen los datos, qué
  hace paso a paso y qué cambiar para hacerlo en otro país.
- 🔍 Primero con poquitos, 📦 después con todos (constitución, regla 24.1): antes de cada operación
  sobre la base completa (relación, unión, unión espacial, distancia, buffer, intersección, recorte,
  conteo), el mismo paso con 2 a 4 elementos que se ven en un dibujo o una tabla corta.
- Código sencillo (regla 24.2): comparar, contar, filtrar y unir se escribe con pandas o geopandas
  directo; una función solo cuando junta muchos pasos que se repiten. El porqué va en comentarios
  del código, no en tablas de Markdown.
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


def oculto(titulo, codigo):
    """Nivel 3: la celda se ejecuta, pero su código queda plegado; se abre con un clic."""
    celda = nbf.v4.new_code_cell(f"# 🔧 Por dentro: {titulo}\n" + codigo.strip("\n"))
    celda.metadata["jupyter"] = {"source_hidden": True}
    celdas.append(celda)


def ver_funcion(*funciones):
    """Aviso para las funciones principales: quien quiera, ve su código; quien no, sigue."""
    lista = " · ".join(f"`ver_codigo({f})`" for f in funciones)
    md(f"> 🔎 **Ver la función:** escriba {lista} en una celda nueva.")


SOLUCIONES = len(sys.argv) > 2 and sys.argv[2] == "soluciones"


def por_dentro(funcion, texto):
    """Caja plegable: se abre con un clic. Explica una función del curso sin llenar la pantalla."""
    md(f"<details><summary>🔧 <b>Por dentro de <code>{funcion}</code></b> · de dónde salen los "
       f"datos, qué hace y cómo hacerlo en su país (clic para abrir)</summary>\n\n{texto.strip()}\n\n"
       f"🔎 Para ver el código completo, escriba `ver_codigo({funcion})` en una celda nueva.\n\n</details>")


def manos_a_la_obra(titulo, consigna, codigo, ayuda=None):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS.

    ayuda: (título, código) de una función auxiliar que queda plegada antes del ejercicio.
    """
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
    if ayuda:
        oculto(*ayuda)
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
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones y las fuentes están en la
presentación; aquí está el código.

### El hilo del cuaderno

Una pregunta guía todo el cuaderno: **¿están las UPC (Unidades de Policía Comunitaria) donde
ocurren los incidentes?** Cada sección deja lista una pieza para la siguiente:

| § | Paso | Qué deja listo | ✏️ Para practicar en casa |
| --- | --- | --- | --- |
| 0 | Preparar el entorno | Las librerías y el mapa de funciones del módulo | — |
| 1 | **Conseguir las capas** y saber qué tipo de dato es cada una | Subcircuitos, incidentes y lugares de OpenStreetMap | ✏️ Su capa sobre Quito |
| 2 | **Mirar y ordenar la tabla** | Población y encuesta, unidas al mapa por código | ✏️ La encuesta en el mapa |
| 3 | **Contar por zona**: tasas y coropléticos | La tasa por provincia y el mapa que la cuenta | — |
| 4 | **¿Y si los puntos no traen zona?** | Relaciones, conteo por ubicación, **cómo se arma un mapa**, hexágonos y puntos, grupos y calor | ✏️ ¿Cambia la zona más peligrosa? · ✏️ El mismo dato, cuatro mapas |
| 5 | **¿Qué tan lejos está la ayuda?** | La UPC más cercana, radios y un mapa con todas las capas | ✏️ Su lugar más cercano · ✏️ ¿Cuántos incidentes caen cerca? |
| 6 | 🧩 **Taller**: la respuesta | Junta todo lo anterior | 🧩 Con revisión automática |
| 7 | Comprobación | Lo hecho a mano da lo mismo que `geoia` | — |

### Cómo leer este cuaderno

- **Cada dato, en cuatro pasos.** Antes de usar una base: **① cómo viene** (la tabla de origen,
  tal cual), **② qué está mal** (lo vemos en una tabla o un gráfico), **③ dónde se corrige** (la función
  del curso y sus tareas, en una lista) y **④ el resultado** (la capa ya corregida).
- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.
- **Primero se ve, después se usa.** En los cálculos (tasas, distancias, buffers), primero los
  hacemos a mano con pandas o geopandas y vemos qué agrega la función del curso.
- **🔍 Primero con poquitos, 📦 después con todos.** Antes de cada operación con la base completa
  (relaciones, uniones, conteos, distancias, recortes), la misma operación con 2 a 4 elementos que se
  ven en un dibujo o en una tabla corta. Cómo leer cada resultado va en los comentarios del código
  (`# …`).
- **🔧 Por dentro (clic para abrir).** Cada función del curso trae una caja plegable con tres
  respuestas: **de dónde salen los datos**, **qué hace paso a paso** (qué funciones de pandas,
  geopandas u osmnx usa) y **qué cambiar para hacerlo en su país**. En clase la abrimos cuando haga
  falta; en casa sirve de guía para adaptar el código.
- **En clase** ejecutamos las celdas en orden (Mayús + Enter). **En casa (opcional)**, los ✏️
  **Manos a la obra** y el 🧩 **taller**: cada celda funciona tal como viene; primero ejecútela y
  después cambie **solo los valores en MAYÚSCULAS**.

Los incidentes están **modificados con un factor de simulación**: se rotulan *simulado*. La población es del INEC (2017) y la encuesta, del INEC.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

`geopandas`, `shapely`, `folium` y `matplotlib` ya las usamos en el módulo 01. Estas son las nuevas:

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `geoia.operaciones` (`go`) | Las funciones de este módulo: cargar las bases, contar, unir, medir y dibujar | `go.cargar_incidentes()`, `go.contar_por_zona(...)`, `go.mapa_coropletico(...)` |
| `requests` | Conectarse a un servicio de internet y pedirle datos | Consultar OpenStreetMap en vivo (§1.4) |
| `mapclassify` | Decide dónde termina cada color de un mapa coroplético (los "cortes") | `explore(..., scheme="quantiles")` la usa por dentro |
| `folium.plugins` | Extras de los mapas web: grupos de puntos y mapa de calor | `go.mapa_de_grupos(...)` y `go.mapa_de_calor(...)` la usan por dentro |
| `openpyxl` y `rdata` | Leer bases en Excel (`.xlsx`) y en `.RData` | `go.cargar_incidentes()` y `go.agregar_encuesta_por_canton()` las usan por dentro |
""")
md("""
**Qué hace la celda de abajo**

1. Trae las librerías de la tabla.
2. Oculta los avisos técnicos y muestra los números completos (sin `e+`).
3. Prepara `ver_codigo(...)`, que muestra con colores el código de cualquier función del curso.
4. Revisa que esté la carpeta Data Points; si falta, se detiene con un mensaje claro.
""")
py("""
# 1 · Las librerías de la tabla de arriba
import warnings                                  # para apagar avisos técnicos que confunden

import folium                                    # mapas interactivos: capas y selector de capas
import geopandas as gpd                          # tablas con geometría (capas)
import matplotlib.pyplot as plt                  # mapas y gráficos fijos (imágenes)
import numpy as np                               # cálculos con números: raíz, seno, coseno, rangos
import pandas as pd                              # tablas
import requests                                  # pedir datos a internet (OpenStreetMap, §1.4)
from IPython.display import display              # mostrar varias tablas en una misma celda
from shapely import LineString, Point, Polygon   # armar geometrías a mano: línea, punto y polígono

import geoia                                     # el paquete del curso
from geoia import introduccion as gi             # funciones del módulo 01 (límites del INEC)
from geoia import operaciones as go              # funciones de este módulo
from geoia.tools import HERRAMIENTAS             # las herramientas del agente

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))
herramienta = {h.name: h for h in HERRAMIENTAS}   # las herramientas del agente, por su nombre


# 3 · Ver el código de una función del curso
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Los incidentes no son públicos: sin Data Points no se puede seguir
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
print("Listo: datos del curso encontrados.")
""")
md("""
### El mapa de las funciones del módulo

Estas son las funciones de `go` que usaremos, en el orden del hilo. Cada una tiene su caja
**🔧 Por dentro** en la sección indicada. La columna del medio dice qué hay detrás: si un día quiere
hacer lo mismo sin el paquete del curso, esas son las funciones que debe buscar.

| Paso | Función del curso | Para qué sirve | Por dentro usa | § |
| --- | --- | --- | --- | --- |
| Conseguir | `go.cargar_subcircuitos()` | Zonas de policía (SEMPLADES) | `gpd.read_file` | 1.2 |
| Conseguir | `go.cargar_incidentes()` | Delitos con su zona y su punto | `pd.read_excel`, `go.homologar_pertenencia`, `gpd.points_from_xy` | 1.3 |
| Conseguir | `go.cargar_osm("upc")` | Colegios, hospitales, UPC y vías | descarga: `osmnx.features_from_polygon`; lectura: `gpd.read_file` | 1.4 |
| Ordenar | `go.cargar_poblacion_provincias()` | Población 2017 e indicadores | `rdata` (lee `.RData`), sumas por provincia | 2.1 |
| Ordenar | `go.unir_por_codigo(mapa, tabla, columna)` | Unir una tabla al mapa | `mapa.merge(tabla, on=columna)` | 2.2 |
| Ordenar | `go.agregar_encuesta_por_canton()` | La encuesta resumida por cantón | filtro por edad + `pivot_table` | 2.4 |
| Contar por zona | `go.contar_por_zona(nivel)` | Conteo y tasa por zona | `groupby(...).size()` + `merge` | 3.1 |
| Contar por zona | `go.mapa_coropletico(capa, columna, corte)` | El coroplético con su corte | `explore(scheme=...)` | 3.2 |
| Contar por zona | `go.disolver_por(capa, columna, sumar)` | Juntar zonas sumando sus datos | `dissolve(by=..., aggfunc="sum")` | 3.3 |
| Sin zona | (sin función: geopandas directo) | ¿Intersecta, está dentro, toca, a qué distancia? | `a.intersects(b)`, `a.within(b)`, `a.touches(b)`, `a.distance(b)` | 4.1 |
| Sin zona | (sin función: geopandas directo) | En qué zona cae cada punto | `gpd.sjoin(puntos, zonas, predicate="within")` | 4.2 |
| Sin zona | `go.mapa_de_puntos` · `go.mapa_de_grupos` · `go.mapa_de_calor` | Los puntos sin zonas | `folium.CircleMarker` · `MarkerCluster` · `HeatMap` | 4.5 |
| Medir | `go.mas_cercano(puntos, lugares)` | El lugar más cercano y a cuántos metros | `gpd.sjoin_nearest` | 5.1 |
| Fabricar | `go.zona_de_influencia(capa, metros)` | Radio alrededor de algo, en metros | `to_crs(32717).buffer(metros)` | 5.2 |
| Fabricar | `go.contar_cerca_de(lugar, metros)` | Incidentes a menos de X metros | radios + `union_all` + `within` | 5.3 |
""")

# ============================================================== §1
md("""
## 1. Conseguir las capas: de dónde sale cada una

Para responder la pregunta del hilo necesitamos cuatro capas. Antes de usarlas, sepamos de dónde
vienen y **qué tipo de dato** es cada una, con la **ficha de los tres tipos** de la presentación (lámina 5):
① patrón de puntos, ② geoestadístico y ③ datos de área.

| Capa | Geometría | Tipo de dato | Fuente | Función |
| --- | --- | --- | --- | --- |
| Provincias, cantones y parroquias | Polígonos | Las **zonas** donde resumimos: con un valor por zona son ③ **datos de área** (varía el valor de cada zona) | INEC (división político administrativa) | `gi.cargar_limites(...)` |
| Subcircuitos de policía | Polígonos | Zonas, como las anteriores | SEMPLADES | `go.cargar_subcircuitos()` |
| Incidentes | Puntos | ① **Patrón de puntos**: objeto discreto que llega como eventos sueltos; varía *dónde* ocurre cada evento | Base **simulada** (Data Points, no es pública) | `go.cargar_incidentes()` |
| Colegios, hospitales, UPC y vías | Puntos y líneas | Objetos fijos y la **red** de calles: el contexto | OpenStreetMap | `go.cargar_osm(...)` |

El tipo que falta, el ② **geoestadístico** (algo continuo medido en estaciones, como la lluvia), llega
en el módulo 08. Ojo: la **geometría** no decide el tipo; los incidentes y las estaciones de lluvia son
puntos, y solo los incidentes son un patrón de puntos.

### 1.1 Un dato espacial en tres pisos

Toda capa que carguemos hoy es un `GeoDataFrame`. Recordemos cómo se arma, en tres pisos:

1. **La forma sola** (`Point`): sabe su forma, pero no en qué sistema está.
2. **La forma con dirección** (`GeoSeries`): la forma más su sistema de coordenadas (EPSG:4326).
3. **La ficha completa** (`GeoDataFrame`): una tabla con atributos y esa geometría.
""")
py("""
forma = Point(-78.49, -0.21)                                       # 1
con_direccion = gpd.GeoSeries([forma], crs="EPSG:4326")            # 2
ficha = gpd.GeoDataFrame({"lugar": ["Quito"]}, geometry=con_direccion)   # 3
print(type(forma).__name__, "→", type(con_direccion).__name__, "→", type(ficha).__name__)
ficha
""")
md("""
### 1.2 Las zonas de policía: los subcircuitos

Las provincias, cantones y parroquias del INEC ya las conocemos del módulo 01. La capa nueva son los
**subcircuitos**: la unidad más pequeña en la que la Policía organiza su territorio.

**① Cómo viene.** Es un shapefile de SEMPLADES que viene con el curso. Lo leemos tal cual, con
`gpd.read_file` y su ruta:
""")
py("""
sub_crudo = gpd.read_file(go.RUTA_SUBCIRCUITOS)   # leer el shapefile tal cual viene, sin corregir nada
# Cuántas filas (subcircuitos) y columnas trae, y en qué sistema de coordenadas está
print(len(sub_crudo), "filas ·", len(sub_crudo.columns), "columnas · sistema: EPSG", sub_crudo.crs.to_epsg())
sub_crudo.drop(columns="geometry").head(3)        # las 3 primeras filas, sin la geometría (es muy larga para leer)

# 1 871 subcircuitos de todo el país, en EPSG:32717 (metros) y con nombres de columna cortados
""")
md("""
**② Qué está mal** (o no nos sirve así):

| Lo que vemos | Por qué molesta |
| --- | --- |
| Nombres de columna cortados: `COD_SUBCIR`, `SUBCIRCUIT`, `PARROQUIA_` | El shapefile solo admite 10 letras por nombre; cuesta leerlos |
| Columnas que no usamos: `OBJECTID`, `ZONA`, `SUBZONA`, `RANKING_DG`, `Shape_Area`… | Ocupan espacio y distraen |
| Sistema EPSG:32717 (metros) | El curso **guarda** todo en EPSG:4326 (latitud y longitud) y mide en metros solo cuando hace falta |
| Puede traer geometrías inválidas | Darían resultados falsos sin avisar (módulo 01) |

Así se ven las coordenadas en metros: no se parecen a latitud y longitud.
""")
py("""
# bounds = el rectángulo que encierra al polígono: (x mínima, y mínima, x máxima, y máxima)
print("Primer subcircuito, en metros:", [round(v) for v in sub_crudo.geometry.iloc[0].bounds])
# is_valid dice si cada polígono está bien dibujado; ~ lo invierte y .sum() cuenta los mal dibujados
print("Geometrías inválidas:", (~sub_crudo.is_valid).sum())

# 722 709 o 9 678 127 no son latitud ni longitud: son metros (EPSG:32717). Para juntarla con capas
# en grados (EPSG:4326) hay que pasarla con to_crs. Mal dibujados: ninguno.
""")
md("""
**③ Dónde se corrige.** `go.cargar_subcircuitos()` hace cuatro tareas:

1. **Renombra** las columnas en palabras: `COD_SUBCIR` → `codigo_subcircuito`, `SUBCIRCUIT` → `subcircuito`…
2. **Se queda** con las columnas útiles.
3. **Repara** las geometrías inválidas.
4. **Pasa** a EPSG:4326 (latitud y longitud).
""")
ver_funcion("go._subcircuitos")
md("**④ El resultado.** La función del curso entrega la capa ya corregida:")
py("""
subcircuitos = go.cargar_subcircuitos()            # la capa ya corregida por la función del curso
# Ahora en grados (EPSG:4326) y con 10 columnas de nombre completo
print("Sistema: EPSG", subcircuitos.crs.to_epsg(), "·", len(subcircuitos.columns), "columnas")
display(subcircuitos.drop(columns="geometry").head(3))
quito_sub = subcircuitos[subcircuitos["canton"] == "QUITO"]                         # solo los del cantón Quito
quito_sub.plot(figsize=(5, 6), color="#dde8f3", edgecolor="white", linewidth=0.5)   # relleno celeste, borde blanco
plt.title(f"Los {len(quito_sub)} subcircuitos de Quito"); plt.axis("off"); plt.show()   # título, sin ejes, mostrar
""")
md("""
> **En su país:** cualquier capa oficial de zonas se lee igual con `gpd.read_file(ruta)`. Después:
> renombre las columnas, quédese con las útiles, repare las geometrías y guarde en EPSG:4326.

### 1.3 Los incidentes: de un Excel a una capa de puntos

**① Cómo viene.** `Delitos ECU.xlsx`, de la carpeta Data Points (no es pública; está modificada
con un factor de simulación). La leemos tal cual con `pd.read_excel`:
""")
py("""
crudo = pd.read_excel(go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx")   # el Excel tal cual (todavía no es capa)
print(len(crudo), "incidentes ·", len(crudo.columns), "columnas")
crudo.head()                                        # las 5 primeras filas

# Mire latitud y longitud: -78549366624614 no puede ser una longitud (van de -180 a 180)
""")
md("""
**② Qué está mal.** Hay tres problemas, y los vemos uno por uno.

**Problema 1 · Las coordenadas perdieron el punto decimal.** En la primera fila, la longitud dice
`-7.854937e+13`, es decir **−78 549 370 000 000**. Debería ser **−78.54937**: el punto se corrió 12
lugares. Y no siempre se corrió lo mismo: contemos cuántas cifras tiene cada coordenada antes del
punto. En el Ecuador, la longitud tiene **2** (−75 a −92) y la latitud **1** (−5 a 1,5).

El gráfico cuenta, para cada coordenada, cuántas cifras tiene antes del punto, y abajo dice cuántas ya
caen dentro del rango del Ecuador:
""")
oculto("contar las cifras antes del punto y dibujar las barras", """
# ── 1. Cifras antes del punto: log10 de 78 549 370 000 000 es 13,9 → 14 cifras ──
cifras = pd.DataFrame({
    columna: (np.floor(np.log10(crudo[columna].abs())) + 1).clip(lower=1).value_counts().sort_index()
    for columna in ["longitud", "latitud"]
}).fillna(0).astype(int)
cifras.index = cifras.index.astype(int)
# ── 2. Dos gráficos de barras: cuántos incidentes tienen cada número de cifras ──
cifras.plot.bar(subplots=True, layout=(1, 2), figsize=(13, 3.5), legend=False, color="#c0392b",
                title=["Longitud: debería tener 2 cifras", "Latitud: debería tener 1 cifra"],
                xlabel="cifras antes del punto", ylabel="incidentes")
plt.tight_layout(); plt.show()
# ── 3. ¿Cuántos caen dentro del Ecuador tal como vienen? ──
print("Longitudes que ya caen en el Ecuador:", crudo["longitud"].between(-92, -75).sum(), "de", len(crudo))
print("Latitudes que ya caen en el Ecuador :", crudo["latitud"].between(-5.1, 1.7).sum(), "de", len(crudo))
""")
md("""
Casi ninguna longitud se puede usar tal como viene: si dibujáramos estos puntos, caerían fuera del
planeta.

**Problema 2 · Las tildes y las eñes vienen rotas.** El texto se guardó con una codificación y se
leyó con otra: *CAÑAR* aparece como *CAÃ‘AR*:
""")
py("""
rotos = crudo["canton"].str.contains("Ã", na=False)          # "Ã" delata una tilde rota
print(rotos.sum(), "incidentes con el nombre del cantón roto")
crudo.loc[rotos, "canton"].value_counts().head()
""")
md("""
**Problema 3 · La zona viene por nombre, no por código, y a veces sin dato.** Para unir con los
mapas necesitamos el código DPA (`170150`), y el subcircuito muchas veces dice *S/D*:
""")
py("""
# Cuántos incidentes hay por provincia, cantón y parroquia (por NOMBRE): las 3 combinaciones con más
display(crudo[["Provincia", "canton", "parroquia"]].value_counts().head(3).to_frame("incidentes"))
crudo["subcircuito"].value_counts().head(3)        # y por subcircuito: el que más aparece es "S/D"

# La zona viene por nombre ("QUITO"), no por código ("170150"), y S/D (sin dato) es el
# "subcircuito" más frecuente: 32 739 incidentes no dicen en qué subcircuito ocurrieron
""")
md("""
**③ Dónde se corrige.** Tres correcciones, una por problema. Las dos últimas las abrimos con calma
en el **módulo 03**:

| Corrección | Qué problema resuelve | Cómo lo hace, en general |
| --- | --- | --- |
| **Leer y reparar tildes** (`go._leer_delitos_ecu`) | Problema 2: *CAÃ‘AR* | Lee el Excel, pone nombres claros a las columnas y vuelve a leer el texto con la codificación correcta |
| **Nombres → códigos** (`go.homologar_pertenencia`) | Problema 3: la zona viene por nombre | Quita tildes y pasa a mayúsculas; busca cada nombre en la tabla de parroquias del INEC y en la de subcircuitos, y le pone su código |
| **Reparar coordenadas** (`go.reparar_coordenadas`) | Problema 1: el punto decimal se corrió | Mueve el punto decimal (divide para 10, 100, 1 000…) hasta que el punto caiga dentro de la **provincia que declara** el incidente. Ejemplo: −78 549 370 000 000 ÷ 10¹² = −78.54937 |

> 🔎 **Ver la función:** escriba `ver_codigo(go._leer_delitos_ecu)` en una celda nueva.

**④ El resultado.** `go.cargar_incidentes()` hace las tres correcciones y convierte la tabla en una
capa de puntos. Con `reparados=False` hace solo las de texto y códigos (queda una tabla); sin
argumentos, además repara las coordenadas y crea un punto por incidente. Abajo: el problema 1
resuelto (coordenada original → punto) y el problema 3 (nombres → códigos):
""")
py("""
originales = go.cargar_incidentes(reparados=False)   # tildes y códigos ya arreglados; coordenadas sin reparar
incidentes = go.cargar_incidentes()                  # lo mismo, ya como capa de puntos con coordenadas reparadas
# La coordenada como venía, qué se hizo con ella (estado_coordenadas) y el punto ya en grados
display(incidentes[["latitud_original", "longitud_original", "estado_coordenadas", "geometry"]].head(3))
# Además del nombre, los códigos DPA (provincia, cantón y parroquia) y el código del subcircuito
originales[["provincia", "canton", "parroquia", "codigo_provincia", "codigo_canton",
            "codigo_parroquia", "codigo_subcircuito"]].head(3)

# Fila 0: venía -78549366624614 y quedó en -78,54937 → "reparada" (se le devolvió el punto decimal)
""")
md("""
**¿Cuánto mejoró la calidad de los datos?** Una sola tabla, al inicio y al final:

1. **Punto que cae en el Ecuador.** Al inicio: latitud y longitud dentro del rango del país. Al final:
   el punto reparado cae dentro de **su** provincia.
2. **Con código de parroquia y de subcircuito.** Al inicio no había ninguno; al final, los que cruzaron.
3. **Porcentajes** sobre el total de incidentes.
""")
oculto("la tabla de calidad, al inicio y al final", """
total = len(crudo)
# ── 1. Puntos que caen en el Ecuador ──
bien_al_inicio = crudo["latitud"].between(-5.1, 1.7) & crudo["longitud"].between(-92, -75)
bien_al_final = incidentes["estado_coordenadas"] == "reparada"
# ── 2. Conteos, con los códigos que se ganaron ──
calidad = pd.DataFrame({
    "al inicio": [bien_al_inicio.sum(), total - bien_al_inicio.sum(), 0, 0],
    "al final": [bien_al_final.sum(), total - bien_al_final.sum(),
                 originales["codigo_parroquia"].notna().sum(),
                 originales["codigo_subcircuito"].notna().sum()],
}, index=["Punto que cae en el Ecuador", "Punto que no cae (o sin coordenada)",
          "Con código de parroquia", "Con código de subcircuito"])
# ── 3. Porcentajes ──
calidad["% al inicio"] = (calidad["al inicio"] / total * 100).round(1)
calidad["% al final"] = (calidad["al final"] / total * 100).round(1)
calidad[["al inicio", "% al inicio", "al final", "% al final"]]
""")
md("""
Al final, el punto no solo cae en el Ecuador: cae en **su** provincia. Los que no tienen código de
subcircuito son, sobre todo, los que dicen *S/D*: por eso hoy contamos por provincia y parroquia, y
usamos los subcircuitos solo en Quito. La prueba visual:
""")
py("""
# Los bordes de las provincias y, encima, una muestra fija de 5 000 incidentes
eje = gi.cargar_limites("provincias").boundary.plot(figsize=(6, 6), color="#888888", linewidth=0.5)
incidentes.dropna(subset=["geometry"]).sample(5000, random_state=0).plot(
    ax=eje, markersize=1, color="#c0392b")
eje.set_xlim(-81.2, -75); eje.set_ylim(-5.1, 1.6)
plt.title("5 000 incidentes simulados con la coordenada reparada"); plt.axis("off"); plt.show()
""")
md("""
**Qué trae cada columna de `incidentes`** (el diccionario de datos):

| Columna | Qué es |
| --- | --- |
| `fecha`, `hora`, `delito` | Cuándo y qué pasó (29 tipos de delito) |
| `provincia`, `canton`, `parroquia`, `subcircuito` | La zona que **declara** el registro, por nombre (tildes ya reparadas) |
| `codigo_provincia` … `codigo_subcircuito` | Los códigos de esa zona, **como texto** |
| `latitud_original`, `longitud_original` | Las coordenadas tal como venían |
| `estado_coordenadas` | `reparada` o `sin reparar` |
| `geometry` | El punto, en latitud y longitud (EPSG:4326) |
| `origen` | `simulado` |

> **En su país:** si sus registros traen **coordenadas buenas**, basta con
> `gpd.GeoDataFrame(tabla, geometry=gpd.points_from_xy(tabla["longitud"], tabla["latitud"]), crs=4326)`.
> Si traen **nombres de zonas**, arme el diccionario nombre → código con la capa oficial de su país
> y aplíquelo con `tabla["nombre"].map(diccionario)`, después de quitar tildes y pasar a mayúsculas.

### 1.4 Los lugares y las calles: OpenStreetMap

**OpenStreetMap** es un mapa del mundo hecho por voluntarios, libre y gratuito. Cada cosa del mapa
lleva **etiquetas** que dicen qué es:

| Capa | Etiqueta de OpenStreetMap | Geometría |
| --- | --- | --- |
| `colegios` | `amenity=school` | Puntos |
| `hospitales` | `amenity=hospital` o `amenity=clinic` | Puntos |
| `upc` | `amenity=police` | Puntos |
| `vias` | la red de calles para autos | Líneas |

**Conectarse a OpenStreetMap, en vivo.** OpenStreetMap tiene un servicio de consultas gratuito, la
**Overpass API**: una dirección de internet a la que se le manda una pregunta y devuelve los lugares.
La pregunta tiene tres partes:

| Parte | En la consulta | Qué dice |
| --- | --- | --- |
| Qué buscar | `node["amenity"="school"]` | Los puntos con la etiqueta de colegio |
| Dónde | `(-0.215,-78.50,-0.195,-78.48)` | Un rectángulo: sur, oeste, norte, este (aquí, unas 20 cuadras del centro norte de Quito) |
| Cómo responder | `[out:json]` … `out;` | En formato JSON, con su latitud y longitud |

Pidamos los colegios de ese rectángulo. **Cómo lo hacemos:**

1. **Enviamos la consulta** a un servidor de Overpass. Si está ocupado, probamos el siguiente (hay tres).
2. **Convertimos la respuesta en una capa:** cada lugar trae su latitud, su longitud y sus etiquetas;
   el nombre sale de la etiqueta `name` (si no tiene, "sin nombre").
3. **Sin internet,** usamos la copia guardada de los colegios, recortada al mismo rectángulo.
4. **Mostramos** cuántos colegios llegaron y el mapa.
""")
py("""
# La pregunta, en el idioma de Overpass: los puntos (node) marcados como escuela (amenity=school)
# dentro del rectángulo (latitud sur, longitud oeste, latitud norte, longitud este); out = devuélvalos
consulta = '[out:json][timeout:25];node["amenity"="school"](-0.215,-78.50,-0.195,-78.48);out;'
""")
oculto("enviar la consulta a Overpass y armar la capa", """
# ── 1. Probar los servidores en orden, hasta que uno responda ──
# Tres copias del mismo servicio: si una está caída, se prueba la siguiente
servidores = ["https://overpass-api.de/api/interpreter",
              "https://overpass.kumi.systems/api/interpreter",
              "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
elementos = None                                    # todavía no hay respuesta
for servidor in servidores:
    try:                                            # try: si algo falla, no se detiene; salta a except
        respuesta = requests.post(servidor, data={"data": consulta}, timeout=30,   # enviar; esperar 30 s como máximo
                                  headers={"User-Agent": "curso-geoanalitica/1.0"})   # quién pregunta (lo piden)
        elementos = respuesta.json()["elements"]    # la respuesta es un JSON; los colegios vienen en "elements"
        print("Respondió:", servidor)
        break                                       # ya respondió uno: no probar los demás
    except Exception:
        print("No respondió:", servidor)

# ── 2. La respuesta como capa de puntos (3. sin internet: la copia guardada) ──
if elementos is not None:
    colegios_en_vivo = gpd.GeoDataFrame(
        {"nombre": [e.get("tags", {}).get("name", "sin nombre") for e in elementos]},   # el nombre de cada colegio
        geometry=[Point(e["lon"], e["lat"]) for e in elementos], crs=4326)            # su punto: primero longitud
else:
    # .cx recorta por coordenadas (longitud, latitud): el mismo rectángulo de la consulta
    colegios_en_vivo = go.cargar_osm("colegios").cx[-78.50:-78.48, -0.215:-0.195]
    print("Sin conexión: uso la copia guardada")

# ── 4. Cuántos llegaron y el mapa ──
print(len(colegios_en_vivo), "colegios en el rectángulo")
colegios_en_vivo.explore(color="#c0392b", tooltip=["nombre"], marker_kwds={"radius": 5},   # puntos rojos de radio 5
                         tiles="OpenStreetMap")                                             # sobre el mapa de OpenStreetMap
""")
md("""
Para todo Quito urbano se hizo lo mismo, a mayor escala, **una sola vez**, y se guardó en
`datos/publicos/OSM/`: así ustedes pueden usar las capas en cualquier momento, sin esperar ni
depender de internet. Las tareas de esa descarga (`scripts/descargar_osm.py`, unos 7 minutos):

1. **El área:** toma el polígono de Quito urbano (parroquia 170150 del INEC), en vez de un rectángulo.
2. **La consulta:** pide los lugares de cada etiqueta con la librería `osmnx`, que arma la consulta
   de Overpass por nosotros.
3. **Edificios a puntos:** algunos lugares vienen dibujados como edificio (un polígono); se dejan
   como un punto adentro.
4. **Columnas claras:** se queda con el identificador (`osm_id`), el nombre y el tipo.
5. **Las calles:** descarga la red de calles para autos y guarda cada tramo como una línea.
6. **Si el servicio está ocupado:** espera y reintenta, cambiando de servidor.
7. **Guarda** cada capa como GeoPackage.

> **En su país:** cambie el **rectángulo** (o use el nombre del lugar con osmnx:
> `ox.features_from_place("Lima, Peru", {"amenity": "school"})`) y la **etiqueta**: bancos
> `"amenity"="bank"`, farmacias `"amenity"="pharmacy"`, supermercados `"shop"="supermarket"`. La
> lista completa está en la wiki de OpenStreetMap ("Map features"). El servicio es gratuito y
> compartido: descargue una vez y guarde el archivo.

Las capas guardadas de Quito urbano:
""")
py("""
# Las tres capas de OpenStreetMap que ya vienen guardadas con el curso: vías, colegios y UPC
vias, colegios, upc = (go.cargar_osm(nombre) for nombre in ["vias", "colegios", "upc"])
print(len(colegios), "colegios ·", len(upc), "UPC ·", len(vias), "tramos de vía en Quito urbano")
upc.head()

# osm_id → el número del lugar en OpenStreetMap · nombre → "sin nombre" si nadie lo escribió
# tipo → police (así marca OpenStreetMap a la policía) · geometry → el punto
# Un tramo de vía es un pedazo de calle (una línea): una avenida larga son muchos tramos
""")
md("""
**Qué hay que saber.** OpenStreetMap lo llenan voluntarios: muchos lugares **no tienen nombre** (por
eso usamos `osm_id` para identificarlos) y puede **faltar** alguno. No es un registro oficial.
""")
manos_a_la_obra("su capa sobre Quito", """
**Objetivo:** cargar una capa de OpenStreetMap, mirar su tabla y verla sobre Quito urbano.

**Paso a paso**

1. Ejecute la celda tal como está: muestra la tabla y el mapa de los **hospitales** de Quito urbano.
2. Cambie `CAPA` por `"upc"` y vuelva a ejecutar. Después pruebe con `"colegios"`.
3. Pase el ratón sobre los puntos: verá el nombre y el tipo de cada lugar.

**Qué debería ver:** cuántos lugares hay, las primeras filas de la tabla, en qué sistema se guardan
(4326, latitud y longitud) y en cuál se miden (32717, metros), y un mapa con los puntos rojos.

**Para pensar:** ¿dónde se concentran los hospitales? ¿Las UPC siguen el mismo patrón o están más
repartidas? ¿Por qué hay hospitales "sin nombre"? (Pista: OpenStreetMap lo llenan voluntarios.)

**Si sale un error:** revise que el nombre de la capa esté entre comillas y en minúsculas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CAPA = "hospitales"       # "hospitales", "upc" o "colegios"

# --- de aquí para abajo no hace falta cambiar nada ---
# 1 · La tabla y los sistemas: se guarda en grados, se mide en metros
lugares = go.cargar_osm(CAPA)
display(lugares.head())
print(f"{len(lugares)} {CAPA} · se guardan en EPSG:{lugares.crs.to_epsg()} "
      f"· para medir: EPSG:{lugares.to_crs(32717).crs.to_epsg()}")
# 2 · El borde de Quito urbano y los lugares encima
quito_urbano = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
mapa = quito_urbano.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05},
                            tiles="OpenStreetMap", tooltip=False)
lugares.explore(m=mapa, color="#c0392b", tooltip=["nombre", "tipo"], marker_kwds={"radius": 4})
""")

# ============================================================== §2
md("""
## 2. Mirar y ordenar la tabla

Ya tenemos las capas. Ahora les sumamos datos que **no son espaciales**: la población y la
encuesta. Viven en tablas sin geometría y se pegan al mapa **por código**.

### 2.1 La población por provincia

**① Cómo viene.** `Base_Delitos.RData`, de la carpeta Data Points: un archivo `.RData` con **dos
tablas**, una para la parte urbana y otra para la rural de cada provincia:
""")
py("""
bases = go._leer_rdata(go.CARPETA_DATA_POINTS / "Base_Delitos.RData")   # un .RData puede guardar varias tablas
print("Tablas dentro del archivo:", list(bases))                         # sus nombres
columnas = ["cod_provincias", "PROVINCIAS", "2017", "prop_pobreza", "tasa_desem"]   # las que usaremos
print("Urbana:"); display(bases["base_final_urbana"][columnas].head(3))   # la población urbana por provincia
print("Rural:");  display(bases["base_final_rural"][columnas].head(3))    # y la rural, en otra tabla

# Un mismo dato partido en dos tablas, la población en una columna llamada "2017" y otra vez
# CAÃAR en lugar de CAÑAR: hay que sumar urbana + rural, renombrar y reparar las tildes
""")
md("""
**② Qué está mal** (o no nos sirve así):

| Lo que vemos | Por qué molesta |
| --- | --- |
| Dos tablas: urbana y rural | La población de la provincia es la **suma** de las dos |
| La población está en una columna llamada `2017` | No dice qué es |
| `prop_pobreza`, `tasa_desem` son de cada parte | No se pueden sumar; hay que **ponderar** por la población de cada parte |
| No tiene geometría | Hay que pegarla al mapa de provincias **por código** (§2.2) |
| Galápagos no está | Su población queda vacía; hay que avisarlo |

**③ Dónde se corrige.** La función `go.cargar_poblacion_provincias()` hace estas tareas:

1. **Lee** las dos tablas del archivo `.RData`.
2. **Suma** la población urbana y la rural de cada provincia (la columna `2017`).
3. **Pondera** los indicadores: la pobreza de la provincia = la de cada parte, pesada por su población.
4. **Renombra** las columnas en palabras: `prop_pobreza` → `pobreza_pct`, `tasa_desem` → `desempleo_pct`.
5. **Une** la tabla al mapa de provincias del INEC **por código** (§2.2).
6. **Avisa** en la columna `aviso` las provincias sin población en la base.
""")
md("**④ El resultado:**")
ver_funcion("go.cargar_poblacion_provincias")
py("""
provincias = go.cargar_poblacion_provincias()      # junta urbana y rural, y repara los nombres
provincias.drop(columns="geometry")[["codigo_provincia", "nombre_visible", "poblacion_urbana",
                                     "poblacion_rural", "poblacion", "pobreza_pct",
                                     "desempleo_pct", "region", "aviso"]].head()

# poblacion = urbana + rural (Azuay: 458 044 + 380 815 = 838 859)
# pobreza_pct y desempleo_pct → el promedio de urbana y rural, pesado por cuánta gente hay en cada una
# aviso → vacío si la provincia cruzó bien con el mapa
""")
md("""
> **En su país:** busque la tabla de población por zona en su instituto de estadística (suele venir
> en CSV o Excel) y léala con el código **como texto**: `pd.read_csv(ruta, dtype={"codigo": str})`.
> Después, únala al mapa como en §2.2.
""")
md("""
Un `GeoDataFrame` es una tabla de pandas: las mismas operaciones funcionan igual y la geometría
viaja con cada fila. Queremos las provincias de más de un millón de habitantes, ordenadas:

1. **Filtrar** con `query`: más de un millón (`1_000_000`; el `_` solo ayuda a leer).
2. **Crear una columna** con `assign`: la pobreza redondeada.
3. **Ordenar** con `sort_values`, de mayor a menor.
4. **Elegir columnas:** la geometría sigue ahí.
""")
py("""
(provincias
 .query("poblacion > 1_000_000")                                   # 1
 .assign(pobreza_redondeada=lambda d: d["pobreza_pct"].round())    # 2
 .sort_values("poblacion", ascending=False)                        # 3
 [["codigo_provincia", "nombre_visible", "poblacion", "pobreza_redondeada", "geometry"]])   # 4
""")
md("""
### 2.2 Unir por código, con el mapa a la izquierda

Si el mapa va a la izquierda, el resultado sigue siendo un mapa; si va a la derecha, se pierde:
""")
py("""
tabla_poblacion = provincias.drop(columns="geometry")[["codigo_provincia", "poblacion"]]   # sin mapa
bien = gi.cargar_limites("provincias").merge(tabla_poblacion, on="codigo_provincia")   # mapa a la izquierda
mal = tabla_poblacion.merge(gi.cargar_limites("provincias"), on="codigo_provincia")    # mapa a la derecha
print("Mapa a la izquierda:", type(bien).__name__, "| mapa a la derecha:", type(mal).__name__)
""")
md("""
Y siempre **por código y como texto**. Si el código se lee como número, Azuay (`01`) se vuelve `1` y
la unión falla. Lo probamos con `go.unir_por_codigo`: con el código como número avisa el error (✘);
como texto, une y devuelve un reporte de lo que cruzó (✔):
""")
py("""
como_numero = pd.DataFrame({"codigo_provincia": [1, 17], "dato": [10, 20]})   # el código como NÚMERO (mal)
try:                                                 # try/except: si da error, lo mostramos en vez de detenernos
    go.unir_por_codigo(gi.cargar_limites("provincias"), como_numero, "codigo_provincia")
except geoia.ErrorGeoIA as error:
    print("✘", error)                                # el aviso de la función
capa, reporte = go.unir_por_codigo(gi.cargar_limites("provincias"),   # ahora con el código como texto ("01")
                                   tabla_poblacion, "codigo_provincia")
print("✔", reporte)

# filas → cuántas filas tiene la tabla · con_pareja → cuántas encontraron su provincia en el mapa
# sin_pareja → cuáles no (aquí, ninguna)
""")
por_dentro("go.unir_por_codigo", """
**Qué hace, paso a paso:** es un `merge` con tres cuidados.

| Paso | Qué revisa o hace | Por qué |
| --- | --- | --- |
| 1 | Que el código sea **texto** en las dos tablas | Como número, `"01"` se vuelve `1` y no cruza |
| 2 | `mapa.merge(tabla, on=columna, how="left")` | El mapa a la izquierda: el resultado sigue siendo mapa y no se pierde ninguna zona |
| 3 | Reporte: `filas`, `con_pareja` y `sin_pareja` | Dice qué códigos de la tabla no encontraron su zona |

**Para hacerlo en su país:** lo mismo con `merge`. Para saber qué no cruzó, use
`mapa.merge(tabla, on="codigo", how="outer", indicator=True)` y mire la columna `_merge`.
""")
md("El código DPA es **jerárquico**: los 2 primeros dígitos son la provincia, los 4 primeros el cantón y los 6 la parroquia.")
py("""
ejemplo = incidentes["codigo_parroquia"].dropna().iloc[0]   # el código de parroquia del primer incidente que lo tiene
# El código DPA se lee por pedazos: los 2 primeros dígitos = provincia, 4 = cantón, 6 = parroquia
print(ejemplo, "→ provincia", ejemplo[:2], "· cantón", ejemplo[:4], "· parroquia", ejemplo[:6])
""")
md("""
### 2.3 La tabla de frecuencias

Antes de mapear, contamos: ¿cuántos incidentes hay de cada tipo? (versión de clase)

1. **Frecuencia absoluta:** cuántas veces aparece cada tipo, de mayor a menor (`value_counts`).
2. **Frecuencia relativa:** cada conteo ÷ el total × 100.
3. **Relativa acumulada:** se va sumando fila por fila hasta llegar a 100 (`cumsum`).
""")
py("""
frecuencias = incidentes["delito"].value_counts().to_frame("frec_abs")                    # 1
frecuencias["frec_rel"] = frecuencias["frec_abs"] / frecuencias["frec_abs"].sum() * 100   # 2
frecuencias["frec_rel_acum"] = frecuencias["frec_rel"].cumsum()                           # 3
frecuencias.head(8)
""")
md("""
### 2.4 La encuesta del INEC por cantón

**① Cómo viene.** `Data_Sociodemografica.RData`: la encuesta sociodemográfica del INEC, con **una
fila por persona**. Por eso **nunca mostramos sus filas**: solo sus columnas y conteos.
""")
py("""
encuesta_cruda = go._leer_rdata(go.CARPETA_DATA_POINTS / "Data_Sociodemografica.RData")["x"]   # la tabla "x"
print(len(encuesta_cruda), "personas ·", len(encuesta_cruda.columns), "columnas")   # una fila por persona
pd.DataFrame({"tipo de dato": encuesta_cruda.dtypes.astype(str)}).T   # el tipo de cada columna (.T: de lado)

# string = texto · Int32 = número entero · float64 = número con decimales
""")
md("""
**② Qué está mal** (o no nos sirve así). Miremos el nivel de educación:
""")
py("""
niveles = encuesta_cruda["NivelEducacion"].value_counts(dropna=False)   # con los vacíos
niveles.index = [f'"{n}"' for n in niveles.index]   # entre comillas: así se ven los espacios
niveles.sort_values().plot.barh(figsize=(7, 4), color="#5a5fa8")
plt.title("Nivel de educación, tal como viene"); plt.xlabel("personas"); plt.show()
""")
md("""
| Lo que vemos | Por qué molesta |
| --- | --- |
| Dos nombres para lo mismo: *Educación Básica* y *Primaria*; *Educación  Media* (con doble espacio) y *Secundaria* | Partirían a un mismo grupo en dos |
| Valores vacíos (`""`), *Ninguno* y *Centro de alfabetización* | No entran en ninguno de los tres grupos: se cuentan como encuestados, pero sin nivel |
| Una fila por persona | Se resume **por cantón**: nunca se publican personas |
| `Edad` viene como **texto** | Hay que pasarla a número para filtrar de 12 a 26 años |
| Conteos por cantón | Dependen de cuántas personas se encuestaron: hacen falta **porcentajes** |

**③ Dónde se corrige.** La función `go.agregar_encuesta_por_canton()` hace estas tareas:

1. **Filtra** a los jóvenes de 12 a 26 años (antes pasa la edad de texto a número).
2. **Junta** los niveles en tres: *Educación Básica* y *Primaria* → primaria; *Educación Media* y
   *Secundaria* → secundaria; superior, no universitario y posgrado → universitario.
3. **Cuenta** por cantón cuántos hay de cada nivel y de cada género (`pivot_table`).
4. **Calcula** los porcentajes: cada nivel ÷ encuestados × 100.
5. **Une** la tabla al mapa de cantones **por código**.
6. **Guarda** una copia en `datos/generados`, para no repetir el cálculo.
""")
md("**④ El resultado**, ya unido al mapa de cantones por código, con el reporte de la unión:")
ver_funcion("go.agregar_encuesta_por_canton")
py("""
encuesta = go.agregar_encuesta_por_canton()          # de una fila por persona a una fila por cantón
# Códigos de cantón de la encuesta que no están en el mapa del INEC: sus personas no se pueden pintar
print("Cantones de la encuesta sin pareja en el mapa:", encuesta.attrs["reporte"]["sin_pareja"])
# Cantones del mapa a los que la encuesta no llegó: quedan vacíos (no en cero)
print("Cantones sin ningún encuestado:", encuesta["encuestados"].isna().sum(), "de", len(encuesta))
# Los 5 cantones con más encuestados, de mayor a menor:
encuesta.dropna(subset=["encuestados"]).sort_values("encuestados", ascending=False)[
    ["codigo_canton", "nombre_visible", "encuestados", "primaria", "secundaria", "universitario",
     "primaria_pct", "secundaria_pct", "universitario_pct", "hombre", "mujer"]].head()
""")
md("""
**Qué trae cada columna:**

| Columna | Qué es |
| --- | --- |
| `encuestados` | Cuántos jóvenes de 12 a 26 años se encuestaron en el cantón |
| `primaria`, `secundaria`, `universitario` | Cuántos de ellos tienen ese nivel de educación (un conteo) |
| `primaria_pct`, `secundaria_pct`, `universitario_pct` | Ese conteo ÷ encuestados × 100 (un porcentaje) |
| `hombre`, `mujer` | Cuántos encuestados de cada género |

Para comparar cantones usamos los **porcentajes**, no los conteos (la misma idea de "tasas, no
conteos").

> **En su país:** con cualquier encuesta que traiga el código de la zona: filtre, agrupe con
> `pivot_table` o `groupby`, calcule porcentajes y una por código. Nunca publique registros
> individuales: solo resúmenes por zona.
""")
manos_a_la_obra("la encuesta en el mapa", """
**Objetivo:** ver en un mapa los tres indicadores de educación de la encuesta para los cantones de
una provincia, y pasar de uno a otro con un **selector de capas**.

**Paso a paso**

1. Ejecute la celda tal como está: muestra la tabla de los cantones de Pichincha (`"17"`) y un mapa
   con tres capas: primaria, secundaria y universitario.
2. En el mapa, use el **selector de capas** (arriba a la derecha) para prender y apagar cada
   indicador. Pase el ratón sobre un cantón: verá sus tres porcentajes.
3. Cambie `PROVINCIA` por el código de **su** provincia, **entre comillas y con 2 dígitos**
   (`"09"` es Guayas, `"01"` es Azuay). La lista de códigos está en el cuaderno del módulo 01.
4. Cambie el orden de `VARIABLES` para que la capa que se ve al abrir sea otra (la primera de la
   lista), o quite alguna.

**Qué debería ver:** la tabla ordenada por encuestados, cuántos cantones no tienen datos y el mapa
con el selector. Cada capa tiene su propia barra de colores, con su nombre.

**Para pensar:** ¿los cantones con más universitarios son los de la capital provincial? ¿Dónde hay
pocos encuestados? (Ojo: con pocos encuestados, el porcentaje salta mucho.)

**Si no sale ningún cantón:** seguramente escribió el código sin comillas (`17` en vez de `"17"`).
Es el error de la sección 2.2: los códigos van como texto.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PROVINCIA = "17"                # código de 2 dígitos, como texto ("09" es Guayas)
VARIABLES = ["primaria_pct", "secundaria_pct", "universitario_pct"]   # la primera es la que se ve al abrir

# --- de aquí para abajo no hace falta cambiar nada ---
# 1 · Los cantones de la provincia (el código es texto: "17", no 17)
cantones = encuesta[encuesta["codigo_provincia"] == PROVINCIA]
print(f"{len(cantones)} cantones · sin datos de la encuesta: {cantones['encuestados'].isna().sum()}")
cantones = cantones.dropna(subset=["encuestados"])
# 2 · Primero se ve la tabla; después, el mapa con una capa por variable
display(cantones[["nombre_visible", "encuestados", *VARIABLES]]
        .sort_values("encuestados", ascending=False))
mapa_con_selector(cantones, VARIABLES)
""", ayuda=("mapa_con_selector: una capa por variable y el selector de capas", """
def mapa_con_selector(capa, variables):
    \"\"\"Un mapa con una capa por variable; al abrir se ve la primera. Cada capa, su barra de colores.\"\"\"
    mapa = None
    for variable in variables:
        mapa = capa.explore(m=mapa, column=variable, name=variable, show=(variable == variables[0]),
                            cmap="YlGnBu", legend=True, legend_kwds={"caption": variable},
                            tooltip=["nombre_visible", "encuestados", *variables],
                            tiles="OpenStreetMap")
    folium.LayerControl(collapsed=False).add_to(mapa)
    return mapa
"""))

# ============================================================== §3
md("""
## 3. Contar por zona: tasas y mapas coropléticos

Lo más común primero: cada incidente **declara** su zona (su código), así que contar por zona es un
`groupby`, sin geometría. Con el conteo y la población sale la **tasa**; con la tasa, el **mapa
coroplético**. Es el paso del patrón de puntos a los **datos de área**.
""")
md("""
### 3.1 De puntos a zonas: conteo y tasa

Primero la tasa por 100 000 habitantes **en clase**, con el ejemplo de la presentación:
""")
py("""
def calcular_tasa_clase(casos, poblacion, por=100_000):
    \"\"\"Tasa = casos ÷ población × 100 000, con 2 decimales (versión de clase).\"\"\"
    return round(casos / poblacion * por, 2)        # casos por persona × 100 000 = casos por cada 100 000

print("Cantón grande :", calcular_tasa_clase(1_000, 2_000_000))   # 1 000 casos en 2 millones → 50
print("Cantón pequeño:", calcular_tasa_clase(60, 40_000))         # 60 casos en 40 000 → 150
# El pequeño tiene muchos menos casos, pero el triple de riesgo para quien vive ahí
""")
md("""
Ahora con los datos, **a mano**, en tres pasos:

1. **Contar** por el código de provincia que declara cada incidente (`groupby(...).size()`).
2. **Unir** al mapa (a la izquierda) el conteo y la población.
3. **Dividir** con la función de clase.
""")
py("""
conteo = incidentes.groupby("codigo_provincia").size().rename("incidentes").reset_index()   # 1
tasa_a_mano = (gi.cargar_limites("provincias")                                              # 2
               .merge(conteo, on="codigo_provincia", how="left")
               .merge(tabla_poblacion, on="codigo_provincia", how="left"))
tasa_a_mano["tasa"] = calcular_tasa_clase(tasa_a_mano["incidentes"], tasa_a_mano["poblacion"])   # 3
tasa_a_mano.drop(columns="geometry").sort_values("tasa", ascending=False).head(5)
""")
md("""
Lo mismo, con la función del curso. Debe dar las mismas tasas (se comprueba en §7):
""")
ver_funcion("go.contar_por_zona")
py("""
conteo_provincias = go.contar_por_zona("provincias")   # cuenta los incidentes por provincia y calcula la tasa
conteo_provincias.drop(columns="geometry").sort_values("tasa", ascending=False)[   # de mayor a menor tasa
    ["nombre_visible", "incidentes", "poblacion", "tasa", "aviso"]].head(5)        # las 5 primeras

# incidentes → cuántos declaran esa provincia · poblacion → INEC 2017 · tasa → por 100 000 habitantes
# Guayas, segunda en incidentes, no entra entre las cinco: tiene mucha más gente
""")
md("""
| | A mano | `go.contar_por_zona` |
| --- | --- | --- |
| Contar por código | ✔ `groupby(...).size()` | ✔ |
| Unir al mapa y calcular la tasa | ✔ dos `merge` | ✔ |
| Pone **0** en las zonas sin incidentes | ✘ quedan vacías | ✔ |
| Sirve para cantones, parroquias y subcircuitos | cambiando las columnas | ✔ `nivel="parroquias"` |
| Filtra por provincia y tipo de delito | escribiendo el filtro | ✔ `provincia=`, `tipo_delito=` |
| Avisa las zonas sin población | ✘ | ✔ columna `aviso` |
""")
md("""
### 3.2 Un mismo dato, tres cortes de color

El coroplético pinta cada zona según su tasa; el **corte** decide dónde termina cada color. La tasa
por provincia con cuantiles, intervalos iguales y cortes naturales. **A mano** es un `explore` con
`scheme` (los cortes) y `k` (cuántos colores):
""")
py("""
conteo_provincias.explore(column="tasa",                        # pintar la tasa
                          scheme="quantiles", k=5, cmap="YlOrRd",   # 5 colores, cada uno con la misma cantidad de provincias
                          tooltip=["nombre_visible", "tasa"],       # al pasar el ratón: nombre y tasa
                          tiles="OpenStreetMap")                    # el mapa de fondo
""")
md("La función del curso hace lo mismo y agrega la leyenda con el corte usado, el rótulo *simulado* y, si se pide, el nombre de cada zona escrito en el mapa:")
ver_funcion("go.mapa_coropletico")
py("""
# "equalinterval" = tramos del mismo ancho
go.mapa_coropletico(conteo_provincias, 'tasa', corte='equalinterval')""")
py("""
# "naturalbreaks" = grupos lo más parecidos por dentro · etiquetas = escribe el nombre de cada zona
go.mapa_coropletico(conteo_provincias, 'tasa', corte='naturalbreaks', etiquetas='nombre_visible')""")
md("""
### 3.3 Juntar zonas: sumar, nunca promediar

Otro nivel de agregación: provincias → regiones.

1. **A cada provincia, su región** (Costa, Sierra, Amazonía o Insular).
2. ✔ **Juntar** las provincias de cada región **sumando** incidentes y población, y recalcular la tasa.
3. ✘ **El error, para comparar:** promediar las tasas. Sale en la última columna.
""")
py("""
con_poblacion = conteo_provincias.dropna(subset=["poblacion"]).copy()
con_poblacion["region"] = con_poblacion["codigo_provincia"].map(go.REGION_POR_PROVINCIA)    # 1
regiones = go.disolver_por(con_poblacion, "region", ["incidentes", "poblacion"])          # 2
promedio_mal = con_poblacion.groupby("region")["tasa"].mean().round(2).rename("promedio_de_tasas")
regiones.drop(columns="geometry").merge(promedio_mal, on="region")   # 3
""")
por_dentro("go.disolver_por", """
**Qué hace, paso a paso:**

| Paso | Función | Qué hace |
| --- | --- | --- |
| 1 | `capa.dissolve(by="region", aggfunc="sum")` | Junta los polígonos de cada región (borra los bordes internos) y **suma** las columnas |
| 2 | `incidentes ÷ poblacion × 100 000` | Recalcula la tasa con los totales: nunca la promedia |

**Para hacerlo en su país:** con cualquier columna que agrupe (región, distrito, zona de ventas).
""")

# ============================================================== §4
md("""
## 4. ¿Y si los puntos no traen su zona? Relaciones, ubicación y hexágonos

Muchas bases solo traen **coordenadas**: hay que preguntarle al mapa **en qué zona cae cada punto**.
En cada operación de aquí en adelante, **🔍 primero con poquitos** (un punto, un polígono: se ve en un
dibujo y se repasan las definiciones) y **📦 después con todos**.

### 4.1 Las relaciones: el triángulo, la línea y los cuatro puntos

Cada figura tiene tres partes: el **interior** (lo de adentro), el **borde** (la orilla; en una línea,
sus dos extremos) y el **exterior** (todo lo demás). Cada relación pregunta qué partes comparten dos
figuras. El ejemplo de la presentación:
""")
oculto("dibujar el triángulo, la línea y los cuatro puntos numerados", """
e = go.ejemplo_relaciones()
fig, ax = plt.subplots(figsize=(5, 5))
gpd.GeoSeries([e["poligono"]]).plot(ax=ax, color="#dde8f3", edgecolor="#2c5d8a")
gpd.GeoSeries([e["linea"]]).plot(ax=ax, color="#c0392b")
for i, p in enumerate(e["puntos"], start=1):
    ax.plot(p.x, p.y, "ko"); ax.annotate(str(i), (p.x + 0.05, p.y + 0.05))
plt.show()
""")
md("**🔍 Primero, un solo punto:** el 2, que está en la esquina del triángulo. Es el caso que más confunde.")
py("""
triangulo, linea = e["poligono"], e["linea"]
punto_1, punto_2, punto_3, punto_4 = e["puntos"]

print(punto_2.intersects(triangulo))  # True  → comparte al menos un punto con el triángulo: la esquina
print(punto_2.disjoint(triangulo))    # False → lo contrario de intersects: sí tienen algo en común
print(punto_2.within(triangulo))      # False → "dentro" exige estar en el interior; la esquina es borde
print(punto_2.touches(triangulo))     # True  → comparte borde, pero nada del interior
print(punto_2.distance(triangulo))    # 0.0   → si se intersectan, la distancia es cero
""")
md("**📦 Después, los cuatro puntos**, frente al triángulo y frente a la línea:")
py("""
filas = []
for numero, punto in enumerate(e["puntos"], start=1):
    for nombre, figura in [("triángulo", triangulo), ("línea", linea)]:
        filas.append({"punto": numero, "frente a": nombre,
                      "intersecta": punto.intersects(figura),
                      "dentro": punto.within(figura),
                      "toca": punto.touches(figura),
                      "distancia": round(punto.distance(figura), 2)})

# Cómo leer la tabla:
# punto 1 · en el interior del triángulo → intersecta y está dentro; no "toca" porque no está en el borde
# punto 2 · en la esquina (borde)        → intersecta y toca, pero NO está dentro
# punto 3 · fuera del triángulo (a 1,06) → pero cae en medio de la línea: está DENTRO de la línea
# punto 4 · fuera de las dos figuras     → solo tiene distancia: 0,71 al triángulo y 1 a la línea
# Dos reglas: si intersecta, la distancia es 0; un punto que intersecta está dentro O toca, nunca las dos
pd.DataFrame(filas)
""")
md("""
**¿Por qué el punto 3 está *dentro* de la línea?** Está bien, y es el caso que más sorprende. Una línea
no tiene área, pero también tiene **interior** y **borde**: su borde son solo sus **dos extremos**, y su
interior es todo el resto de la línea. El punto 3 está **sobre** la línea y en el medio, no en una
punta: está en su interior, así que `within` da True. Si estuviera justo en una punta, estaría en el
borde: `touches` daría True y `within`, False (como el punto 2 con la esquina del triángulo).

**🔍 Compruébelo con tres puntos:** uno en el medio de la línea, uno en su punta y uno casi encima.
""")
py("""
# La línea roja del dibujo es vertical: va de (-1, -0.5) a (-1, 1)
print("La línea:", linea)
print("Su borde (solo las dos puntas):", linea.boundary)

en_el_medio = punto_3                  # (-1, 0.5): sobre la línea, entre las dos puntas
en_la_punta = Point(-1, 1)             # justo en la punta de arriba
casi_encima = Point(-0.999, 0.5)       # una milésima a la derecha de la línea

for nombre, punto in [("en el medio (punto 3)", en_el_medio), ("en la punta", en_la_punta),
                      ("casi encima", casi_encima)]:
    print(f"{nombre:22} → dentro: {punto.within(linea)!s:5} · toca: {punto.touches(linea)!s:5} "
          f"· distancia: {punto.distance(linea):.3f}")

# en el medio → dentro True y toca False: está en el INTERIOR de la línea
# en la punta → dentro False y toca True: las puntas son el BORDE de la línea
# casi encima → ni dentro ni toca: le falta 0.001 para llegar. Con datos reales, un punto casi nunca cae
#   EXACTO sobre una línea. Para preguntar "¿qué incidentes están sobre esta calle?" no se usa within con
#   la línea: se dibuja un buffer de unos metros alrededor de la calle (§5.2) y se pregunta within con él
""")
md("""
Dónde las usamos: **`within`** en §4.2 (en qué parroquia cae un incidente), **`distance`** en §5 (qué
tan lejos está la UPC), **`intersects`** en §4.4 (los hexágonos que tocan Quito) y **`touches`** en el
módulo 07 (las parroquias vecinas son las que comparten borde).

### 4.2 ¿En qué parroquia cae cada incidente?

Cada incidente trae la parroquia que **declara**. Si no la trajera, la sacaríamos de dónde **cae** su
punto, con la pregunta `within` de §4.1.

**🔍 Primero, 3 incidentes y 2 parroquias vecinas:** Quito urbano (170150) y Calderón (170155).
""")
py("""
parroquias_quito = gi.cargar_limites("parroquias").query("codigo_canton == '1701'")   # las del cantón Quito
dos = parroquias_quito[parroquias_quito["codigo_parroquia"].isin(["170150", "170155"])]   # Quito urbano y Calderón
tres = incidentes.loc[[0, 22857, 116], ["parroquia", "codigo_parroquia", "delito", "geometry"]]   # 3 incidentes, por su fila

# El dibujo: las dos parroquias y los tres puntos con su número de fila
ax = dos.plot(column="codigo_parroquia", cmap="Pastel1", edgecolor="grey", figsize=(5, 6))   # un color por parroquia
tres.plot(ax=ax, color="black")                    # los 3 puntos encima, en el mismo lienzo
for fila, punto in tres.geometry.items():          # a cada punto, su número de fila escrito al lado
    ax.annotate(str(fila), (punto.x, punto.y), xytext=(4, 4), textcoords="offset points")
ax.set_title("Rosa: Quito urbano (170150) · azul: Calderón (170155)", fontsize=9)
ax.set_axis_off()
plt.show()
""")
py("""
quito_urbano = dos.loc[dos["codigo_parroquia"] == "170150", "geometry"].iloc[0]
calderon = dos.loc[dos["codigo_parroquia"] == "170155", "geometry"].iloc[0]

# La pregunta within de §4.1, para cada punto y cada parroquia
tres["dentro_de_quito_urbano"] = tres.within(quito_urbano)
tres["dentro_de_calderon"] = tres.within(calderon)
# La fila 22857 declara QUITO, pero su punto está dentro de Calderón: declarar y caer no siempre coinciden
tres
""")
md("`gpd.sjoin` hace lo mismo de una vez: a cada punto le pega las columnas de la parroquia que lo contiene.")
py("""
molde = dos[["codigo_parroquia", "geometry"]].rename(columns={"codigo_parroquia": "parroquia_donde_cae"})
# parroquia y codigo_parroquia: lo que DECLARA el registro · parroquia_donde_cae: dónde CAE su punto
# predicate="within" es la misma pregunta de §4.1; un punto que no cae en ninguna parroquia no aparece
gpd.sjoin(tres, molde, predicate="within")[["parroquia", "codigo_parroquia", "parroquia_donde_cae"]]
""")
md("**📦 Después, todos los incidentes con punto y las parroquias del cantón Quito:**")
py("""
molde = parroquias_quito[["codigo_parroquia", "geometry"]].rename(
    columns={"codigo_parroquia": "parroquia_donde_cae"})
con_punto = incidentes[incidentes["estado_coordenadas"] == "reparada"]   # sin punto no se puede preguntar
unidos = gpd.sjoin(con_punto, molde, predicate="within")                 # la misma línea de arriba

# Los que declaran una parroquia y caen en otra
distintos = unidos[unidos["codigo_parroquia"] != unidos["parroquia_donde_cae"]]
print(len(unidos), "incidentes caen en el cantón ·", len(distintos), "caen en una parroquia distinta de la que declaran")
distintos[["parroquia", "codigo_parroquia", "parroquia_donde_cae", "delito"]]
""")
md("Contamos por parroquia de las dos formas y vemos dónde no coinciden:")
py("""
declarados = incidentes[incidentes["codigo_canton"] == "1701"]
conteos = pd.DataFrame({
    "por_pertenencia": declarados.groupby("codigo_parroquia").size(),   # lo que dice el registro
    "por_ubicacion": unidos.groupby("parroquia_donde_cae").size(),       # dónde cae el punto
}).fillna(0).astype(int)
conteos["diferencia"] = conteos["por_ubicacion"] - conteos["por_pertenencia"]
print((conteos["diferencia"] == 0).sum(), "de", len(conteos), "parroquias dan el mismo conteo")

# Por qué cambia una parroquia:
#   se van    → declaran esta parroquia, pero su punto cae en otra (la tabla de arriba)
#   llegan    → su punto cae aquí, pero declaran otra
#   sin punto → declaran esta parroquia, pero su coordenada no se pudo reparar
# Quito urbano (170150) pierde 7: 4 que se van a otras parroquias y 3 sin punto
conteos[conteos["diferencia"] != 0]
""")
md("""
Ahora el mismo **coroplético** de §3, dos veces, con el mismo tipo de cortes (cuantiles, 5 colores). Si
la unión espacial funciona, los dos mapas cuentan la misma historia:
""")
oculto("dos coropléticos lado a lado, con el mismo tipo de cortes", """
# 1 · Pegar los dos conteos de arriba a los polígonos de las parroquias, por código
#     (conteos tiene el código de parroquia como índice: por eso right_index=True)
dos_conteos = parroquias_quito.merge(conteos, left_on="codigo_parroquia", right_index=True)

# 2 · Un lienzo con dos espacios para dibujar, lado a lado: 1 fila y 2 columnas
#     fig = el lienzo completo · ejes = los dos espacios (izquierdo y derecho)
fig, ejes = plt.subplots(1, 2, figsize=(12, 7))

# 3 · El mismo mapa en cada espacio. zip junta las tres listas: en la 1.ª vuelta toma el espacio
#     izquierdo, la columna "por_pertenencia" y su título; en la 2.ª, el derecho y "por_ubicacion"
for eje, columna, titulo in zip(ejes, ["por_pertenencia", "por_ubicacion"],
                                ["Por la parroquia que declara", "Por la parroquia donde cae el punto"]):
    dos_conteos.plot(ax=eje,                        # en qué espacio dibujar
                     column=columna,                # qué conteo pinta cada parroquia
                     cmap="YlOrRd",                 # de amarillo (pocos) a rojo (muchos)
                     scheme="quantiles", k=5,       # 5 colores, cada uno con la misma cantidad de parroquias (§3.2)
                     edgecolor="white", linewidth=0.3)   # borde blanco y fino entre parroquias
    eje.set_title(titulo)                           # el título de cada mapa
    eje.set_axis_off()                              # sin los ejes de longitud y latitud

# 4 · Un título para los dos mapas, y mostrar
fig.suptitle("Incidentes simulados por parroquia del cantón Quito: dos caminos, un mismo mapa")
plt.show()
""")
md("""
Iguales a la vista: las diferencias son de unos pocos incidentes. Por qué esos puntos caen en otra
parroquia (¿un error de borde o una coordenada mal reparada?) se mide en el módulo 03 (§6.4, para casa).

### 4.3 Cómo se arma un mapa, paso a paso

Antes de seguir con mapas más elaborados, armemos uno desde cero, con lo **mínimo**. Un mapa necesita
tres cosas:

1. **Geometría:** dónde está cada cosa (puntos, líneas o polígonos).
2. **Sistema de coordenadas:** cómo leer esos números (4326 = latitud y longitud, en grados).
3. **Una forma de dibujar:** `.plot()` da una imagen fija; `.explore()`, un mapa interactivo sobre
   OpenStreetMap.

Todo lo demás (colores, cortes, leyenda, varias capas) es **personalizar**.

**Paso 1 · Una tabla con tres lugares de Quito.** Todavía no es un mapa: son números en columnas.
""")
py("""
# Una tabla común de pandas: una fila por lugar, con nombre, tipo y coordenadas en dos columnas
lugares = pd.DataFrame({
    "nombre": ["Plaza Grande", "EPN", "Parque La Carolina"],
    "tipo": ["plaza", "universidad", "parque"],
    "latitud": [-0.2201, -0.2087, -0.1826],      # norte-sur: negativa = al sur de la línea equinoccial
    "longitud": [-78.5123, -78.4889, -78.4847],  # este-oeste: negativa = al oeste de Greenwich
})
lugares
""")
md("**Paso 2 · De tabla a capa (`GeoDataFrame`).** Le damos lo que le falta: la geometría y el sistema.")
py("""
capa_lugares = gpd.GeoDataFrame(
    lugares,
    geometry=gpd.points_from_xy(lugares["longitud"], lugares["latitud"]),   # primero x (longitud), luego y (latitud)
    crs=4326,                                                               # sin esto no sabe dónde está en la Tierra
)
capa_lugares   # la misma tabla, con una columna nueva: geometry
""")
md("**Paso 3 · El mapa más simple: una línea.**")
py("""
capa_lugares.plot()   # tres puntos azules; los ejes son longitud y latitud; sin fondo ni nombres
plt.show()            # muestra el dibujo (sin esto, Jupyter imprime además una línea "<Axes: ...>")
""")
md("**Paso 4 · Lo mismo con polígonos:** las parroquias del cantón Quito ya son una capa (traen geometría y sistema).")
py("""
parroquias_quito.plot(color="white", edgecolor="grey")   # color = el relleno · edgecolor = el borde
plt.show()
""")
md("""
**Paso 5 · Dos capas juntas.** Se dibuja la de abajo, se guarda su lienzo (`ax`) y la otra va encima.
Las dos deben estar en el **mismo sistema** (si no, primero `to_crs`).
""")
py("""
ax = parroquias_quito.plot(color="white", edgecolor="grey", figsize=(5, 7))   # 1 · la capa de abajo
capa_lugares.plot(ax=ax, color="red", markersize=30)                          # 2 · encima, en el mismo lienzo
ax.set_axis_off()                                                              # 3 · sin los ejes en grados
plt.show()
""")
md("""
**Paso 6 · Pintar según una columna.** `column=` decide el color de cada fila. Con polígonos y un
número, eso es un **coroplético** (§3): aquí, el conteo por ubicación de §4.2.
""")
py("""
conteo_parroquias = parroquias_quito.merge(conteos, left_on="codigo_parroquia", right_index=True)
conteo_parroquias.plot(column="por_ubicacion", cmap="Reds", legend=True, edgecolor="grey", figsize=(5, 7))
# column = qué pintar · cmap = la escala de colores · legend = la barra que explica los colores
plt.show()

# Cómo leerlo: casi todo sale pálido y una sola parroquia, Quito urbano (170150), sale oscura.
# Tiene 29 447 incidentes y la que le sigue, Calderón, 1 359: la escala va de 0 a 29 447,
# así que las demás quedan en el tono más claro.
# No es un error del mapa: es un conteo (más gente → más incidentes) y un color continuo.
# Se arregla con lo de §3: tasas en lugar de conteos y cortes (scheme=), como en el último mapa.
""")
md("Con puntos, `column=` con un texto da un color por categoría:")
py("""
capa_lugares.plot(column="tipo", legend=True, markersize=60)   # un color por tipo de lugar
plt.show()
""")
md("""
**Paso 7 · El mismo mapa, interactivo.** `.explore()` pone el mapa base de OpenStreetMap, zoom y una
ventanita al pasar el ratón. Para poner una capa encima de otra se usa `m=`. Primero, la tabla que
vamos a dibujar:
""")
py("""
parroquias_quito.head()   # las 5 primeras filas de la capa de parroquias del cantón Quito

# Una fila por parroquia: su código y su nombre, el cantón y la provincia a los que pertenece, y en
# geometry su polígono. nombre_visible es el nombre con mayúsculas y minúsculas: el que sale al pasar
# el ratón. origen dice de dónde viene la capa (INEC 2012)
""")
py("""
mapa = parroquias_quito.explore(color="white", tooltip=["nombre_visible"])        # 1 · la capa de abajo crea el mapa
capa_lugares.explore(m=mapa, color="red", marker_kwds={"radius": 8}, tooltip=["nombre"])   # 2 · m=mapa: encima
mapa

# .explore() centra y acerca el mapa solo, para que se vea toda la capa. Con folium.Map (§4.5) el
# centro y el acercamiento se eligen a mano, con location y zoom_start
""")
md("""
**Paso 8 · Varias capas y un selector.** De aquí en adelante, cada mapa es este mapa sencillo con
algunos ajustes. Aquí van todos los que usaremos, cada uno comentado, y además **capas**:

- cada `.explore(m=mapa, ...)` agrega una capa al **mismo** mapa, con su nombre (`name=`);
- `folium.TileLayer` agrega otro **mapa de fondo** para elegir;
- `folium.LayerControl` pone en la esquina el **selector**: arriba se elige el fondo (uno a la vez) y
  abajo se prenden y apagan las capas.

**Los mapas de fondo.** OpenStreetMap es una **base de datos** de calles, edificios y lugares; con
esos mismos datos, varios proveedores dibujan fondos con estilos distintos (claro, oscuro, relieve…).
Hay cientos: `folium` conoce más de 900 a través de la librería `xyzservices`, que usa por dentro.
Aquí van siete, todos gratis y sin clave, para elegir en el selector:

- **Esri gris claro** (`Esri.WorldGrayCanvas`): sin distracciones; el que usamos casi siempre.
- **OpenStreetMap** (calles): el clásico, con calles, nombres y negocios.
- **OpenStreetMap HOT** (humanitario): resalta edificios, hospitales y escuelas; lo usan en emergencias.
- **Esri calles** (`Esri.WorldStreetMap`): calles y nombres, con otro estilo.
- **Esri gris oscuro**: fondo oscuro, donde los colores fuertes resaltan.
- **OpenTopoMap** (relieve): curvas de nivel; se ven las laderas del Pichincha y las quebradas.
- **Esri World Imagery** (satélite): fotos de satélite.

Los de Esri no salen de OpenStreetMap: son de la empresa Esri, gratis para uso no comercial. Los fondos
de CARTO (`CartoDB positron`, muy usados en ejemplos de internet) ahora piden una clave: sin ella, el
mapa sale tapado con el letrero «API KEY REQUIRED». Todos necesitan internet para verse. La capa con los datos es la misma; solo cambia el papel de abajo.

Primero, la tabla que pinta la primera capa:
""")
py("""
conteo_parroquias.head()   # la capa del paso 6: las parroquias del cantón Quito con sus conteos

# Las mismas columnas de parroquias_quito y tres nuevas, que vienen de §4.2:
# por_pertenencia → los incidentes que DICEN ser de esa parroquia (la columna parroquia del Excel)
# por_ubicacion   → los incidentes cuyo punto CAE dentro de su polígono (within): es la que pintamos
# diferencia      → por_ubicacion − por_pertenencia. Amaguaña: 174 − 175 = −1 (uno de los suyos cae en
#                   otra parroquia); Calderón: 1 359 − 1 356 = 3 (le caen tres de otras)
""")
py("""
# 1 · La primera capa crea el mapa: el coroplético por ubicación, con todos los ajustes
mapa = conteo_parroquias.explore(
    column="por_ubicacion",                           # qué columna pinta cada zona
    cmap="YlOrRd",                                    # la escala de colores
    scheme="quantiles", k=5,                          # dónde termina cada color: los cortes de §3.2
    tooltip=["nombre_visible", "por_ubicacion"],      # qué sale al pasar el ratón
    tiles="Esri.WorldGrayCanvas",                     # el mapa de fondo: gris claro, sin distracciones
    style_kwds={"fillOpacity": 0.6, "weight": 0.5},   # transparencia del relleno y grosor del borde
    name="Incidentes por parroquia",                  # el nombre de esta capa en el selector
)

# 2 · Encima, en el MISMO mapa (m=mapa): los 7 incidentes que caen en otra parroquia (§4.2)
distintos.explore(
    m=mapa,                                           # sin m=, se crearía un mapa nuevo
    color="#c0392b", marker_kwds={"radius": 6},       # puntos rojos de radio 6
    tooltip=["parroquia", "parroquia_donde_cae", "delito"],   # la que declara, donde cae y el delito
    name="Incidentes que caen en otra parroquia",
)

# 3 · Otra capa más: los tres lugares del paso 1, en negro
capa_lugares.explore(m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"],
                     name="Lugares de referencia")

# 4 · Más mapas de fondo para elegir, uno a la vez. El primero (Esri gris claro) ya vino con tiles=
fondos = {                                                   # el nombre que entiende folium → el del selector
    "OpenStreetMap": "Calles (OpenStreetMap)",               # calles, nombres y negocios
    "OpenStreetMap.HOT": "Humanitario (OpenStreetMap HOT)",  # resalta edificios y servicios
    "Esri.WorldStreetMap": "Calles (Esri)",                  # calles y nombres, con otro estilo
    "OpenTopoMap": "Relieve (OpenTopoMap)",                  # curvas de nivel: montañas y quebradas
    "Esri.WorldImagery": "Satélite (Esri)",                  # fotos de satélite
}
for fondo, nombre in fondos.items():
    folium.TileLayer(fondo, name=nombre).add_to(mapa)        # cada fondo entra al mismo mapa, con su nombre
# El gris oscuro de Esri no tiene nombre corto en folium: se le da la dirección de sus mosaicos.
# {z} = el zoom, {y} y {x} = la fila y la columna de cada cuadrito del mapa; attr = el crédito de abajo
folium.TileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    attr="Esri", name="Oscuro (Esri)").add_to(mapa)

# 5 · El selector de capas; collapsed=False lo deja abierto
folium.LayerControl(collapsed=False).add_to(mapa)
mapa

# Pruebe: cambie el fondo a "Satélite" y acérquese a La Carolina; después, a "Relieve". Apague
# "Incidentes por parroquia" y quedan solo los puntos
""")
md("""
### 4.4 Zonas fabricadas: contar en hexágonos

**Para qué.** Los subcircuitos tienen tamaños muy distintos (unos miden menos de 1 km² y otros más de
10), así que comparar sus conteos es injusto: el grande junta más incidentes solo por ser grande. La
solución es **fabricar zonas iguales**: cubrir la ciudad con hexágonos del mismo tamaño, como un panal,
y contar los incidentes en cada uno.

**Por qué hexágonos y no cuadrados:** sus seis vecinos están todos a la misma distancia del centro y
se parecen más a un círculo; en un cuadrado, el vecino de la esquina queda más lejos que el de al
lado.

Lo armamos en tres pasos: **un hexágono**, **cómo encajan varios** y **la malla sobre Quito**.

**🔍 Paso 1 · Un solo hexágono.** Un hexágono regular son **6 vértices alrededor de un centro**, todos a
la misma distancia del centro y separados por 60° (360° ÷ 6). En un hexágono regular, esa distancia
del centro a cada vértice es igual al **lado**: 500 m.

**Ojo: aquí no hay latitud, ni longitud, ni incidentes.** Dibujamos en un papel cuadriculado en
**metros**, con el centro en (0, 0). Los grados de este paso son **ángulos de giro**, como las agujas
de un reloj, no grados de latitud. Y no es un mapa de calor: el hexágono es una **caja vacía**; los
incidentes se cuentan después, cuando la malla ya esté armada.

**Para qué el seno y el coseno.** Para llegar a un vértice se caminan 500 m desde el centro, en
diagonal. Esa diagonal se parte en dos tramos rectos: cuánto se avanza **a la derecha** (500 ×
coseno del ángulo) y cuánto se **sube** (500 × seno del ángulo). El vértice 2 está a 60°:

- a la derecha: 500 × cos 60° = 500 × 0,5 = **250 m**;
- hacia arriba: 500 × sen 60° = 500 × 0,866 = **433 m**.

Por eso el vértice 2 está en (250, 433). El dibujo marca ese camino.
""")
py("""
lado = 500                                           # el lado del hexágono, en metros
angulos = np.radians([0, 60, 120, 180, 240, 300])    # los 6 vértices, uno cada 60° (numpy pide radianes)
# Cada vértice: lado × coseno a la derecha y lado × seno hacia arriba, desde el centro (0, 0)
vertices = [(lado * np.cos(a), lado * np.sin(a)) for a in angulos]
for numero, (x, y) in enumerate(vertices, start=1):
    print(f"vértice {numero}: x = {x:5.0f} m · y = {y:5.0f} m")
hexagono = Polygon(vertices)                         # los 6 vértices unidos en orden = el hexágono

# El dibujo: el hexágono, su centro (+) y el número de cada vértice
ax = gpd.GeoSeries([hexagono]).plot(color="#f7f0e5", edgecolor="#b9802f", figsize=(5, 5))
ax.plot(0, 0, "k+")                                  # el centro
for numero, (x, y) in enumerate(vertices, start=1):
    ax.annotate(str(numero), (x, y), xytext=(4, 4), textcoords="offset points")
# El camino del centro al vértice 2: 500 m en diagonal = 250 m a la derecha + 433 m hacia arriba
x2, y2 = vertices[1]
ax.plot([0, x2], [0, y2], "k--")                     # la diagonal: 500 m a 60°
ax.plot([0, x2], [0, 0], color="#2c5d8a", linewidth=2)     # el tramo a la derecha (coseno): 250 m
ax.plot([x2, x2], [0, y2], color="#c0392b", linewidth=2)   # el tramo hacia arriba (seno): 433 m
ax.annotate("250 m", (x2 / 2, 0), xytext=(-15, -14), textcoords="offset points", color="#2c5d8a")
ax.annotate("433 m", (x2, y2 / 2), xytext=(5, 0), textcoords="offset points", color="#c0392b")
ax.set_aspect("equal")                               # que un metro mida lo mismo a lo ancho y a lo alto
plt.show()

# Ancho: el vértice 1 está 500 m a la derecha del centro y el 4, 500 m a la izquierda → 1 000 m.
# Alto: el 2 y el 3 suben 433 m; el 5 y el 6 bajan 433 m → 433 + 433 = 866 m.
# Esa cuenta (2 × 500 × sen 60°) se escribe más corto √3 × 500, porque 2 × sen 60° = √3 ≈ 1,732:
# 1,732 × 500 = 866. De ahí sale el "√3 × lado" del paso 2: es solo el alto del hexágono.
""")
md("""
**¿Para qué sirven el alto (866 m) y el 1,5?** Para cubrir Quito no se dibujan hexágonos nuevos: se
**copia** este y se **mueve**. Como en una pared de baldosas, solo hay dos movimientos, y cada número
dice cuánto mover:

| Movimiento | Cuánto se mueve la copia | Para qué |
|---|---|---|
| **A · Apilar** (uno encima del otro) | **866 m hacia arriba** (un alto) | Llenar una columna, de abajo hacia arriba |
| **B · Columna de al lado** | **750 m a la derecha** (1,5 lados) y **433 m hacia arriba** (medio alto) | Empezar la columna siguiente |

Los dos salen de los vértices del dibujo de arriba. El paso 2 lo muestra con los números.
""")
md("""
**🔍 Paso 2 · Dos hexágonos vecinos: cuánto moverlo.** No se dibuja cada hexágono desde cero: se
**copia el del paso 1 y se mueve**. `translate(figura, xoff, yoff)` corre una figura `xoff` metros a la
derecha y `yoff` metros hacia arriba, sin girarla ni cambiarle el tamaño. La pregunta es cuánto
moverla para que quede pegada al primero, **sin huecos y sin encimarse**.

**A · Apilar: 866 m hacia arriba.** El lado de arriba del hexágono es plano: va del vértice 3
(−250, 433) al vértice 2 (250, 433). El de abajo también: del vértice 5 (−250, −433) al 6 (250, −433).
Si la copia sube 866 m, su lado de abajo sube de −433 a −433 + 866 = 433: queda **justo encima** del
lado de arriba del primero. Ni hueco ni encimado.
""")
py("""
from shapely.affinity import translate               # mover una figura sin girarla ni cambiarle el tamaño

alto = np.sqrt(3) * lado                             # 866 m: el alto del hexágono (paso 1)
encima = translate(hexagono, xoff=0, yoff=alto)      # la copia: 0 m a la derecha y 866 m hacia arriba

# Los vértices del lado de ABAJO de la copia (el 5 y el 6) caen sobre los del lado de ARRIBA del primero (el 3 y el 2)
abajo_copia = list(encima.exterior.coords)[4:6]      # vértices 5 y 6 de la copia (las posiciones 4 y 5 de la lista)
arriba_primero = [vertices[2], vertices[1]]          # vértices 3 y 2 del primero
for (xc, yc), (xp, yp) in zip(abajo_copia, arriba_primero):
    print(f"copia: ({xc:4.0f}, {yc:4.0f})  =  primero: ({xp:4.0f}, {yp:4.0f})")   # los mismos puntos
print("Se enciman:", round(hexagono.intersection(encima).area), "m²")   # 0: comparten el lado, nada más

ax = gpd.GeoSeries([hexagono, encima]).plot(color=["#f7f0e5", "#dde8f3"], edgecolor="#b9802f", figsize=(3, 5))
ax.set_aspect("equal")                               # un metro igual a lo ancho y a lo alto
plt.show()

# Con 866 m (un alto) encajan. Con menos (700 m) se enciman; con más (1 000 m) queda un hueco.
# Por eso se calcula el alto: es el paso exacto para apilar hexágonos en una columna
""")
md("""
**B · La columna de al lado: 750 m a la derecha y 433 m hacia arriba.** A los lados, el hexágono no es
plano: termina en punta (vértices 1 y 4). Por eso la copia no puede ir solo hacia la derecha. Tres
intentos:

1. **1 000 m a la derecha** (un ancho entero): solo se tocan en una punta; quedan huecos arriba y abajo.
2. **750 m a la derecha** (1,5 lados): ahora se enciman, porque los dos quedan a la misma altura.
3. **750 m a la derecha y 433 m hacia arriba** (medio alto): el lado inclinado del primero queda pegado
   al del segundo. **Encaja.**
""")
py("""
intentos = [                                         # (título, cuánto a la derecha, cuánto hacia arriba)
    ("1 · 1 000 m a la derecha", 2 * lado, 0),
    ("2 · 750 m a la derecha", 1.5 * lado, 0),
    ("3 · 750 m a la derecha y 433 m arriba", 1.5 * lado, alto / 2),
]
fig, ejes = plt.subplots(1, 3, figsize=(13, 4))      # tres dibujos lado a lado, uno por intento
for eje, (titulo, derecha, arriba) in zip(ejes, intentos):
    vecino = translate(hexagono, xoff=derecha, yoff=arriba)   # el MISMO hexágono del paso 1, movido
    gpd.GeoSeries([hexagono]).plot(ax=eje, color="#f7f0e5", edgecolor="#b9802f")            # el primero
    gpd.GeoSeries([vecino]).plot(ax=eje, color="#dde8f3", edgecolor="#2c5d8a", alpha=0.8)    # el vecino
    encimado = hexagono.intersection(vecino).area    # el pedazo que comparten, en m² (0 = no se enciman)
    eje.set_title(f"{titulo}\\nse enciman {encimado:,.0f} m²".replace(",", " "), fontsize=10)   # miles con espacio
    eje.set_aspect("equal")
plt.show()

# Intento 1: no se enciman, pero quedan huecos (el blanco entre los dos, arriba y abajo).
# Intento 2: se enciman (el área compartida no es 0).
# Intento 3: 0 m² encimados y sin huecos: comparten un lado entero. Esa es la regla del panal:
#   la columna de al lado va 1,5 lados a la derecha y medio alto más arriba (o más abajo)
""")
md("""
**¿De dónde sale 1,5 lados?** De los vértices. En el intento 3, el lado inclinado de **abajo a la
izquierda** de la copia (vértices 4 y 5) se apoya sobre el lado inclinado de **arriba a la derecha** del
primero (vértices 1 y 2). El vértice 4 de la copia empieza en (−500, 0) y tiene que llegar al vértice 2
del primero, en (250, 433):

- a la derecha: de −500 a 250 son **750 m** = 500 (volver al centro) + 250 (del centro al vértice 2) =
  **1,5 lados**;
- hacia arriba: de 0 a 433 son **433 m** = **medio alto**.

La celda lo comprueba:
""")
py("""
vecino = translate(hexagono, xoff=1.5 * lado, yoff=alto / 2)   # el intento 3: 750 m a la derecha y 433 m arriba
copia = list(vecino.exterior.coords)                 # los vértices de la copia, en orden (1 a 6)

# Vértice 4 de la copia sobre el 2 del primero, y vértice 5 de la copia sobre el 1 del primero
for de_la_copia, del_primero in [(4, 2), (5, 1)]:
    xc, yc = copia[de_la_copia - 1]                  # la lista empieza en 0: el vértice 4 está en la posición 3
    xp, yp = vertices[del_primero - 1]
    print(f"vértice {de_la_copia} de la copia ({xc:4.0f}, {yc:4.0f})  =  "
          f"vértice {del_primero} del primero ({xp:4.0f}, {yp:4.0f})")

# Las dos puntas coinciden: los dos hexágonos comparten el lado 1–2 entero, sin huecos ni encimados
""")
md("""
**🔍 Con esa regla, un panal de 3 × 3.** Los hexágonos se ponen en **columnas**:

- **dentro de una columna**, uno encima del otro, cada **alto** (866 m): el movimiento A;
- **cada columna nueva**, 1,5 lados (750 m) a la derecha de la anterior: el movimiento B;
- **las columnas se alternan:** la 1 sube medio alto (433 m) respecto de la 0, como en el intento 3, y
  la 2 vuelve a la altura de la 0. Por eso solo las columnas **impares** (1, 3, 5…) llevan el desfase.
""")
py("""
panal = []
for columna in range(3):                             # 3 columnas: 0, 1 y 2
    x = columna * 1.5 * lado                         # cada columna, 750 m a la derecha de la anterior
    desfase = alto / 2 if columna % 2 else 0         # la impar (1) sube medio alto: 433 m; las pares, 0
    for fila in range(3):                            # 3 hexágonos por columna
        y = fila * alto + desfase                    # uno encima del otro, cada 866 m
        panal.append(translate(hexagono, xoff=x, yoff=y))   # el hexágono del paso 1, movido a (x, y)

panal = gpd.GeoDataFrame({"columna": [0, 0, 0, 1, 1, 1, 2, 2, 2]}, geometry=panal)
ax = panal.plot(column="columna", cmap="Pastel1", edgecolor="#b9802f", figsize=(5, 5))   # un color por columna
ax.set_aspect("equal")
plt.show()

# Nueve copias del mismo hexágono, sin huecos ni encimados. La columna del medio está medio
# hexágono más arriba. La malla de Quito (paso 3) es esto mismo, con muchas más columnas y filas.
""")
md("""
**📦 Paso 3 · La malla sobre Quito: la función `malla_hexagonos`.** Hace lo del paso 2 con todas las
columnas y filas que hagan falta para cubrir una zona, y se queda solo con los hexágonos que la tocan.
La guardamos en una función porque la usamos cuatro veces (500 m, 1 km y el ✏️ con el lado que usted
quiera).

**Lo que recibe (argumentos):**

- `zona`: la capa que queremos cubrir. Aquí, los subcircuitos de Quito urbano.
- `lado_m`: el lado de cada hexágono, en metros. Con 500 m, cada celda mide unos 0,65 km².

**Lo que devuelve:** una capa con un polígono por hexágono, en metros (EPSG:32717).

**Lo que hace, en cinco partes:**

1. **Pasa la zona a metros**, porque el lado está en metros.
2. **Saca el rectángulo que encierra la zona** (`total_bounds`): de dónde a dónde hay que poner
   hexágonos.
3. **Arma el hexágono del paso 1** (centro en 0, 0) y calcula su alto.
4. **Lo copia y lo mueve columna por columna**, de izquierda a derecha, con el desfase de las
   impares (paso 2).
5. **Se queda con los que tocan la zona** (`intersects`, §4.1): el rectángulo es más grande que Quito
   y sobran hexágonos en las esquinas.
""")
py("""
def malla_hexagonos(zona, lado_m):
    \"\"\"Cubre la zona con hexágonos iguales de lado_m metros (versión de clase).\"\"\"
    # 1 · A metros: el lado se mide en metros, así que la zona también
    zona_m = zona.to_crs(32717)
    # 2 · El rectángulo que encierra la zona: x (este) e y (norte), mínimos y máximos
    xmin, ymin, xmax, ymax = zona_m.total_bounds
    # 3 · El hexágono del paso 1, con su centro en (0, 0), y su alto
    angulos = np.radians([0, 60, 120, 180, 240, 300])                  # sus 6 vértices, cada 60°
    base = Polygon([(lado_m * np.cos(a), lado_m * np.sin(a)) for a in angulos])
    alto = np.sqrt(3) * lado_m                                         # el alto de un hexágono
    # 4 · Copiarlo y moverlo, columna por columna (paso 2)
    hexagonos = []                                   # aquí se van guardando
    # x = el centro de cada columna: desde el borde izquierdo, cada 1,5 lados, hasta pasar el derecho
    for columna, x in enumerate(np.arange(xmin, xmax + 2 * lado_m, 1.5 * lado_m)):
        desfase = alto / 2 if columna % 2 else 0     # las columnas impares suben medio alto
        # y = el centro de cada hexágono de la columna: de abajo hacia arriba, cada 'alto'
        # (empieza un alto más abajo y termina uno más arriba, para no dejar huecos en las orillas)
        for y in np.arange(ymin - alto, ymax + alto, alto):
            hexagonos.append(translate(base, xoff=x, yoff=y + desfase))   # la copia, con su centro en (x, y)
    # 5 · De lista a capa, y solo los hexágonos que tocan la zona
    malla = gpd.GeoDataFrame(geometry=hexagonos, crs=32717)
    return malla[malla.intersects(zona_m.union_all())].reset_index(drop=True)   # reset_index: numerar de 0
""")
md("La zona que vamos a cubrir: los subcircuitos de Quito urbano y sus incidentes, en metros:")
py("""
parroquia_urbana = gi.cargar_limites("parroquias").query("codigo_parroquia == '170150'")
# Un subcircuito es urbano si su punto de adentro cae dentro de la parroquia urbana (within, §4.1)
# Ojo: representative_point NO es el centroide. El centroide (.centroid) es el centro de gravedad y, en
# una forma de U o de media luna, puede caer FUERA del polígono. representative_point da un punto que
# siempre cae DENTRO del polígono; para preguntar "¿dentro de?" es el seguro
centros = subcircuitos.representative_point()
urbanos = subcircuitos[centros.within(parroquia_urbana.union_all())].to_crs(32717)
# Los incidentes con punto que caen en esos subcircuitos (sjoin, §4.2)
puntos_quito = incidentes[incidentes["estado_coordenadas"] == "reparada"].to_crs(32717)
puntos_quito = gpd.sjoin(puntos_quito, urbanos[["subcircuito", "geometry"]], predicate="within")
print(len(urbanos), "subcircuitos urbanos ·", len(puntos_quito), "incidentes")
""")
md("La malla de 500 m sobre Quito urbano: cada hexágono es una zona nueva, todas del mismo tamaño.")
py("""
malla_500 = malla_hexagonos(urbanos, 500)            # zona = Quito urbano · lado_m = 500 m
print(len(malla_500), "hexágonos de", round(malla_500.area.iloc[0] / 1e6, 2), "km² cada uno")   # m² ÷ 1 000 000 = km²

ax = urbanos.plot(color="#dde8f3", edgecolor="white", figsize=(6, 8))   # los subcircuitos, de fondo
malla_500.boundary.plot(ax=ax, color="#b9802f", linewidth=0.5)          # encima, solo el borde de cada hexágono
ax.set_axis_off()
plt.show()
""")
md("""
**Para qué la malla:** para contar cuántos incidentes caen en cada hexágono y pintarlo. **🔍 Primero en
uno solo**, para ver qué significa "contar en un hexágono". Elegimos el hexágono donde cae un
incidente cualquiera (el primero de la tabla) y buscamos todos los incidentes que están dentro de él:
""")
py("""
primer_punto = puntos_quito.geometry.iloc[0]         # un incidente cualquiera: solo sirve para elegir un hexágono
# El hexágono que CONTIENE ese punto. contains es within al revés:
# "el hexágono contiene al punto" = "el punto está dentro del hexágono"
un_hexagono = malla_500[malla_500.contains(primer_punto)]
# Todos los incidentes que están DENTRO de ese hexágono.
# ¿Por qué union_all()? un_hexagono es una TABLA de una fila, no una figura. Si a within se le pasa una
# tabla, compara fila con fila (el incidente de la fila 0 con el hexágono de la fila 0, el de la 1 con
# el de la 1…) y casi todo sale False. union_all() junta todas las filas de la tabla en UNA sola figura
# (aquí hay una sola fila: el hexágono), y within compara cada incidente contra esa figura.
# Daría lo mismo un_hexagono.geometry.iloc[0]: "la figura de la primera fila"
adentro = puntos_quito[puntos_quito.within(un_hexagono.union_all())]
print(len(adentro), "incidentes caen en este hexágono")

# El dibujo: el hexágono y, encima, sus incidentes
ax = un_hexagono.plot(color="#f7f0e5", edgecolor="#b9802f", figsize=(4, 4))
adentro.plot(ax=ax, color="black", markersize=3)
ax.set_axis_off()
plt.show()

# Ese número es lo que el mapa de hexágonos pinta en esta celda. Abajo se hace lo mismo
# para todos los hexágonos a la vez.
""")
md("""
**📦 Después, todos los hexágonos a la vez.** `contar_en` recibe las **zonas** (la malla, los
subcircuitos o lo que sea) y los **puntos**, y devuelve las mismas zonas con una columna nueva,
`incidentes`. Por dentro es el `sjoin` de §4.2 más un conteo:
""")
py("""
def contar_en(zonas, puntos):
    unidos = gpd.sjoin(puntos[["geometry"]], zonas, predicate="within")   # a cada punto, la zona donde cae
    # sjoin anota la fila de la zona en la columna index_right: contar cuántos puntos hay por zona
    conteo = unidos.groupby("index_right").size()
    # pegar el conteo a cada zona; las que no tienen ningún punto no aparecen en conteo: van con 0
    return zonas.assign(incidentes=conteo.reindex(zonas.index, fill_value=0))

# Comprobación: el hexágono de arriba da el mismo número
print(contar_en(un_hexagono, puntos_quito)["incidentes"].iloc[0])
""")
md("Contamos los mismos incidentes de tres formas: por subcircuito y en hexágonos de 1 km y de 500 m.")
py("""
# Los mismos incidentes, contados con contar_en en tres tipos de zona
formas = {
    "Subcircuitos": contar_en(urbanos[["geometry"]], puntos_quito),                 # zonas de la Policía, de tamaños distintos
    "Hexágonos de 1 km": contar_en(malla_hexagonos(urbanos, 1000), puntos_quito),   # celdas iguales y grandes
    "Hexágonos de 500 m": contar_en(malla_500, puntos_quito),                       # celdas iguales y más chicas
}
for nombre, zonas in formas.items():   # para cada forma: cuántas zonas, la más chica, la más grande y el máximo
    # z.area está en m² (EPSG:32717); ÷ 1 000 000 = km²
    print(f"{nombre}: {len(zonas)} zonas · de {zonas.area.min() / 1e6:.2f} a {zonas.area.max() / 1e6:.2f} km² "
          f"· la que más tiene: {zonas['incidentes'].max()} incidentes")
""")
md("""
Los tres mapas. **Frente al mapa sencillo de §4.3 cambia:** `plt.subplots(1, 3)` arma tres lienzos lado
a lado; `column="incidentes"`, `cmap="YlOrRd"` y `scheme="quantiles", k=5` pintan el conteo con los
mismos cortes; y un borde negro marca la zona con más incidentes.
""")
oculto("tres mapas en fila, con la zona de más incidentes resaltada", """
fig, ejes = plt.subplots(1, 3, figsize=(15, 6))      # un lienzo con 3 espacios en fila
for eje, (nombre, z) in zip(ejes, formas.items()):  # en cada espacio, una de las tres formas de contar
    z.plot(ax=eje, column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5,   # el conteo, en 5 colores
           edgecolor="white", linewidth=0.2)
    # idxmax = la fila de la zona con más incidentes; .boundary = solo su borde, en negro y grueso
    z.loc[[z["incidentes"].idxmax()]].boundary.plot(ax=eje, color="black", linewidth=2)
    eje.set_title(nombre)                            # el nombre de la forma, arriba
    eje.set_axis_off()                               # sin ejes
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
# 1 · La malla con el conteo del delito elegido · 2 · el mapa de los hexágonos con algún incidente
puntos = puntos_quito[puntos_quito["delito"] == DELITO]
malla = contar_en(malla_hexagonos(urbanos, LADO_M), puntos)
print(f"{len(malla)} hexágonos · {(malla['incidentes'] == 0).mean():.0%} sin incidentes · "
      f"el que más tiene: {malla['incidentes'].max()}")
malla[malla["incidentes"] > 0].to_crs(4326).explore(
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5, tiles="Esri.WorldGrayCanvas")
""")

md("""
### 4.5 Sin zonas: puntos, grupos y calor

Y si no queremos ninguna zona, los puntos se dibujan tal cual. Tres mapas para los incidentes de
Iñaquito, cada uno con lo que **cambia frente al mapa sencillo de §4.3**.

**1 · De puntos:** el mapa sencillo con `column=` = el tipo de delito (aquí, dos tipos).
""")
py("""
inaquito_todos = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)
                            & (incidentes["estado_coordenadas"] == "reparada")]   # solo los que tienen punto
dos_delitos = inaquito_todos[inaquito_todos["delito"].isin(["ROBO A PERSONAS", "HURTO"])]
dos_delitos.explore(column="delito", marker_kwds={"radius": 3}, tiles="Esri.WorldGrayCanvas")   # un color por delito
""")
md("""
**2 · De grupos:** al alejarse, los puntos cercanos se juntan en un círculo con su número; al
acercarse, se separan. `.explore()` no lo trae: se arma con `folium` (la librería que `.explore()`
usa por dentro) y su complemento de grupos, `MarkerCluster`.

**`folium.Map` empieza con un mapa vacío**, sin datos, así que no sabe dónde mirar. Hay que decirle dos
cosas:

- `location=[latitud, longitud]`: el **centro** del mapa cuando se abre. Aquí, Iñaquito.
- `zoom_start`: **qué tan cerca** se abre: 1 = el mundo entero · 7 = Ecuador · 11 = una ciudad ·
  14 = un barrio · 18 = una cuadra. Después, cada quien se acerca o se aleja con la rueda del ratón.

Cada incidente entra como un **círculo rojo** (`CircleMarker`) dentro del grupo. Sin eso, al acercarse
al máximo cada incidente sale como el marcador azul con forma de gota de Leaflet, que con miles de
puntos tapa el mapa.

**Para qué sirve.** Iñaquito tiene 3 823 incidentes. Como puntos sueltos, a zoom de ciudad son una
mancha roja: no se sabe cuántos hay en cada sitio. Agrupados, cada círculo dice **cuántos hay ahí**, y
al acercarse se abre en grupos más chicos, hasta llegar al incidente.

**El `for` no cuenta nada.** Solo mete los incidentes, uno por uno, en la capa `grupos`, como quien
echa fichas en una caja. **El que cuenta es el navegador**, cada vez que usted acerca o aleja el mapa:
junta los círculos que en la pantalla quedan a menos de 80 píxeles uno del otro y escribe cuántos son.
Por eso el número cambia con el zoom: los incidentes son los mismos, pero a cada zoom se agrupan
distinto. Colores: verde = menos de 10, amarillo = de 10 a 99, naranja = 100 o más.
""")
py("""
from folium.plugins import HeatMap, MarkerCluster

mapa = folium.Map(location=[-0.18, -78.485], zoom_start=14,   # 1 · mapa vacío: centro en Iñaquito, zoom de barrio
                  tiles="Esri.WorldGrayCanvas")                #     con el fondo gris claro de §4.3
grupos = MarkerCluster(name="Incidentes agrupados").add_to(mapa)   # 2 · la capa que junta los puntos cercanos
for punto in inaquito_todos.geometry:                          # 3 · cada incidente, un círculo en esa capa
                                                               #     (aquí no se cuenta: cuenta el navegador al hacer zoom)
    folium.CircleMarker(
        location=[punto.y, punto.x],                           # folium pide [latitud, longitud]: al revés de shapely
        radius=4, color="#c0392b", fill=True, fill_opacity=0.8,    # tamaño (en píxeles) y color del círculo
    ).add_to(grupos)                                           # al grupo, no al mapa: así se juntan al alejarse
mapa

# Cada círculo grande lleva un número: cuántos incidentes hay ahí. Haga clic en uno o acérquese:
# se separan hasta verse uno por uno, como círculos rojos
""")
md("**3 · De calor:** el mismo mapa vacío, con el complemento `HeatMap`. Aquí, todo el cantón Quito.")
py("""
canton_quito = incidentes[(incidentes["codigo_canton"] == "1701") & (incidentes["estado_coordenadas"] == "reparada")]
mapa = folium.Map(location=[-0.2, -78.5], zoom_start=11)       # centro en Quito, zoom de ciudad
HeatMap([[punto.y, punto.x] for punto in canton_quito.geometry],   # [latitud, longitud] de cada incidente
        radius=12, blur=15).add_to(mapa)   # radius y blur: qué tan grande y qué tan suave es cada mancha
mapa

# Por qué el calor "se rompe" al acercarse: radius=12 son 12 PÍXELES de pantalla, no metros.
# - A zoom de ciudad (11), 12 píxeles son casi un kilómetro: las manchas de incidentes vecinos se
#   tocan y se suman, y aparece el calor.
# - Al acercarse (15 o más), 12 píxeles son unas pocas casas: las manchas dejan de tocarse y el calor
#   se deshace en puntitos. Además, el color se vuelve a calcular con lo que se ve en la pantalla.
# No es un error: el mapa de calor sirve para mirar la ciudad entera. Para mirar un barrio, use el de
# grupos (arriba) o los hexágonos (§4.4), que cuentan en metros. Si quiere manchas más grandes,
# suba radius (por ejemplo, 25)
""")
md("""
Las funciones del curso `go.mapa_de_puntos`, `go.mapa_de_grupos` y `go.mapa_de_calor` hacen estos
mismos mapas y agregan una capa con su color por cada tipo de delito y una muestra fija cuando hay más
de 5 000 puntos. Las usa el ejercicio de abajo:
""")
ver_funcion("go.mapa_de_puntos", "go.mapa_de_grupos", "go.mapa_de_calor")
manos_a_la_obra("el mismo dato, cuatro mapas", """
**Objetivo:** ver un mismo conjunto de incidentes con los cuatro tipos de mapa y comparar qué cuenta
cada uno.

**Paso a paso**

1. Ejecute la celda tal como está: el mapa de calor de robos a personas en Guayas.
2. Cambie `TIPO_MAPA` por `"coropletico"`, `"puntos"` y `"grupos"`, uno a la vez.
3. Cambie `PROVINCIA` por la suya (nombre con o sin tildes, o código entre comillas).
4. Cambie `TIPO_DELITO` por otro tipo (por ejemplo `"HURTO"`) o por `None`, **sin comillas**, para
   ver todos. La lista de tipos sale arriba del mapa.
5. Con `"coropletico"`, cambie `CORTE` y vea cómo cambia la historia.

**Qué debería ver:** un mapa interactivo distinto en cada caso.

**Para pensar:** ¿qué cuenta el mapa de calor que no cuenta el coroplético? ¿Con cuál
recomendaría dónde patrullar?

**Si sale un error de tipo de delito:** el mensaje lista los tipos válidos; copie uno exactamente.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PROVINCIA = "Guayas"             # nombre o código entre comillas
TIPO_DELITO = "ROBO A PERSONAS"  # un tipo de la lista de abajo, o None para todos
TIPO_MAPA = "calor"              # "coropletico", "puntos", "grupos" o "calor"
CORTE = "quantiles"              # "quantiles", "equalinterval" o "naturalbreaks"

# --- de aquí para abajo no hace falta cambiar nada ---
print("Tipos de delito:", ", ".join(go.tipos_de_delito()))
go.mapa_incidentes(PROVINCIA, TIPO_DELITO, TIPO_MAPA, CORTE)
""")

# ============================================================== §5
md("""
## 5. ¿Qué tan lejos está la ayuda? Distancias y geoprocesos

Ya sabemos dónde se concentran los incidentes. Falta la otra mitad del hilo: ¿qué tan lejos queda
cada incidente de una UPC y qué parte de la ciudad cubren? Las relaciones **preguntan**; ahora
también **medimos** distancias y **fabricamos** geometrías nuevas (radios y manchas), siempre en
metros.
""")
md("""
### 5.1 El lugar más cercano: la UPC de cada incidente de Iñaquito

**🔍 Primero, un solo incidente** y la distancia a **todas** las UPC, en metros:
""")
py("""
inaquito = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)
                      & (incidentes["estado_coordenadas"] == "reparada")]
uno = inaquito.iloc[[0]].to_crs(32717)                    # en metros, para que la distancia sea en metros
upc_m = upc[["nombre", "geometry"]].to_crs(32717)
upc_m["distancia_m"] = upc_m.distance(uno.geometry.iloc[0]).round()   # la pregunta distance de §4.1
# Ordenadas de la más cerca a la más lejos: la primera es la UPC más cercana de este incidente
upc_m.sort_values("distancia_m").head(3)
""")
md("**📦 Después, cada incidente de Iñaquito con su UPC más cercana**, con `gpd.sjoin_nearest`:")
py("""
cercano_a_mano = gpd.sjoin_nearest(inaquito.to_crs(32717), upc[["nombre", "geometry"]].to_crs(32717),
                                   distance_col="distancia_m")   # hace lo de arriba para cada incidente
print(len(cercano_a_mano), "incidentes de Iñaquito · distancia promedio a su UPC:",
      round(cercano_a_mano["distancia_m"].mean()), "m")
# La primera fila es el incidente de arriba: misma UPC y misma distancia
cercano_a_mano[["delito", "nombre", "distancia_m"]].head()
""")
md("""
La función del curso hace lo mismo y además vuelve a latitud y longitud, quita los puntos sin
coordenadas y deja una sola fila por incidente si hay dos UPC a la misma distancia. La usaremos en el
taller:
""")
ver_funcion("go.mas_cercano")
py("""
# A cada incidente de Iñaquito, su UPC más cercana: lo mismo que el sjoin_nearest de arriba
go.mas_cercano(inaquito, upc)[["delito", "lugar_mas_cercano", "distancia_m"]].head()

# lugar_mas_cercano → el nombre de la UPC ("sin nombre" si OpenStreetMap no lo trae)
# distancia_m → a cuántos metros, en línea recta
""")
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
# 1 · Los incidentes del subcircuito, con su lugar más cercano (por osm_id: muchos no tienen nombre)
zona = incidentes[incidentes["subcircuito"].str.startswith(SUBCIRCUITO, na=False)
                  & (incidentes["estado_coordenadas"] == "reparada")]
lugares = go.cargar_osm(LUGAR)
cerca = go.mas_cercano(zona, lugares, "osm_id")
print(f"{len(cerca)} incidentes · distancia promedio a {LUGAR}: {cerca['distancia_m'].mean():.0f} m "
      f"· la más lejana: {cerca['distancia_m'].max():.0f} m")
# 2 · El mapa: una línea por incidente hasta su lugar más cercano
mapa_de_lineas(cerca, lugares)
""", ayuda=("mapa_de_lineas: una línea de cada incidente a su lugar más cercano", """
def mapa_de_lineas(cerca, lugares):
    \"\"\"Líneas coloreadas por distancia (amarillo cerca, morado lejos) y los lugares usados, en negro.\"\"\"
    destino = lugares.set_index("osm_id").geometry
    lineas = gpd.GeoDataFrame(
        {"distancia_m": cerca["distancia_m"].to_numpy()},
        geometry=[LineString([punto, destino[lugar]])
                  for punto, lugar in zip(cerca.geometry, cerca["lugar_mas_cercano"])],
        crs=4326)
    mapa = lineas.explore(column="distancia_m", cmap="viridis_r", tiles="OpenStreetMap")
    return lugares[lugares["osm_id"].isin(cerca["lugar_mas_cercano"])].explore(
        m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"])
"""))
md("""
### 5.2 El buffer, siempre en metros

Un **buffer** es la zona que queda a menos de X de algo; alrededor de un punto, un círculo de **radio**
X. Ese X se mide en la **unidad del sistema de coordenadas** de la capa:

- en **4326** (latitud y longitud) la unidad es el **grado**: `buffer(300)` dibuja un círculo de radio
  **300 grados**. Toda la Tierra mide 360 grados de ancho: ese círculo la tapa entera. Es un error;
- en **32717** (UTM) la unidad es el **metro**: `buffer(300)` dibuja un círculo de radio **300 metros**.
  Es lo que queremos.

Por eso: primero a metros, después el buffer y, para el mapa web, de vuelta a latitud y longitud.

**🔍 El mismo `buffer(300)` alrededor de un solo punto, de las dos formas:**
""")
py("""
punto = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326)          # un punto en Quito, en latitud y longitud

# ✘ 1 · buffer(300) en latitud y longitud: un círculo de RADIO 300 GRADOS
con_lat_lon = punto.buffer(300)
ancho = con_lat_lon.total_bounds[2] - con_lat_lon.total_bounds[0]   # de su borde izquierdo al derecho
print(f"✘ En grados: el círculo mide {ancho:.0f} grados de ancho, y la Tierra entera mide 360. ¡Tapa el planeta!")

# ✔ 2 · A mano: a metros (32717) → buffer de 300 METROS → de vuelta a latitud y longitud
circulo_m = punto.to_crs(32717).buffer(300)                      # el círculo, todavía en metros
ancho_m = circulo_m.total_bounds[2] - circulo_m.total_bounds[0]
area = f"{circulo_m.area.iloc[0]:,.0f}".replace(",", " ")       # el área en m², con espacio entre los miles
print(f"✔ En metros: el círculo mide {ancho_m:.0f} m de ancho (2 × 300 m de radio) y {area} m² de área")
a_mano = circulo_m.to_crs(4326)                                  # listo para dibujarlo en un mapa web

# El área: π × 300² = 282 743 m². Sale un poco menos porque el "círculo" se dibuja con muchos
# lados rectos, como una moneda de muchos lados
""")
md("""
**📦 Con la función del curso:** `go.zona_de_influencia(geometría, metros)` hace esos tres pasos en
una línea, para un punto o para una capa entera. `gi.medir_area` (módulo 01) mide el círculo:
""")
py("""
en_metros = go.zona_de_influencia(Point(-78.49, -0.21), 300)     # 3 · el radio, siempre en METROS
gi.medir_area(en_metros)

# Cómo leer la tabla (aquí no hay grados: todo está en metros):
# metros   → el RADIO que se pidió: 300 m
# area_m2  → el área de ese círculo, en metros cuadrados: ≈ π × 300² = 282 743 m²
# area_km2 → la misma área en km² (÷ 1 000 000): 0,28 km² = 28 hectáreas, unas 40 canchas de fútbol
""")
md("""
### 5.3 ¿Cuántos incidentes ocurren a menos de 300 m de un colegio en Quito urbano?

**🔍 Primero, dos colegios vecinos** con su radio de 300 m:
""")
py("""
colegios_m = colegios.to_crs(32717)
primero = colegios_m.geometry.iloc[0]
vecino = colegios_m[colegios_m.distance(primero).between(100, 300)].index[0]   # otro a 100-300 m
dos_colegios = colegios_m.loc[[colegios_m.index[0], vecino]]
radios_2 = dos_colegios.buffer(300)                      # un círculo de 300 m por colegio (§5.2)

en_cada = [int(puntos_quito.within(radio).sum()) for radio in radios_2]   # within: dentro de cada círculo
en_alguno = int(puntos_quito.within(radios_2.union_all()).sum())          # dentro de los dos juntos
print("En el radio de cada colegio:", en_cada, "· suma:", sum(en_cada))
print("En al menos uno (únicos):", en_alguno)
# La suma es mayor: los incidentes de la parte donde los círculos se cruzan cuentan para los dos colegios

ax = gpd.GeoSeries(radios_2).plot(color="#2c5d8a", alpha=0.25, edgecolor="#2c5d8a", figsize=(5, 4))
puntos_quito[puntos_quito.within(radios_2.union_all())].plot(ax=ax, color="black", markersize=2)
ax.set_axis_off()
plt.show()
""")
md("""
**📦 Después, todos los colegios:** `go.contar_cerca_de` dibuja los radios, los junta en una mancha
para contar cada incidente una sola vez y dice cuántos tiene cada colegio.
""")
ver_funcion("go.contar_cerca_de")
py("""
cerca = go.contar_cerca_de("colegios", 300)
# incidentes_unicos: dentro de al menos un radio (cada uno una vez) · por_lugar: cuántos tiene cada colegio
# La suma de por_lugar es mayor que los únicos, como con los dos colegios de arriba.
# Ojo: la fila "sin nombre" junta todos los colegios que en OpenStreetMap no tienen nombre
print(cerca["incidentes_unicos"], "incidentes únicos cerca de", cerca["lugares"], "colegios ·",
      "suma por colegio:", cerca["por_lugar"]["incidentes"].sum())
cerca["por_lugar"].head()
""")
manos_a_la_obra("¿cuántos incidentes caen cerca?", """
**Objetivo:** dibujar radios de varias distancias alrededor de un tipo de lugar y contar cuántos
incidentes caen dentro de cada uno.

**Paso a paso**

1. Ejecute la celda tal como está: radios de 300, 500 y 1 000 m alrededor de los hospitales de Quito
   urbano.
2. Cambie `LUGAR` por `"upc"` o `"colegios"`.
3. Cambie `DISTANCIAS` por otras tres, **en metros y de menor a mayor**, por ejemplo
   `[100, 250, 500]`.

**Qué debería ver:** una tabla con los incidentes de cada distancia y un mapa con tres manchas, una
dentro de otra, y los lugares en negro.

**Cómo leer el mapa:** cada mancha es la unión de los círculos de **todos** los lugares (por eso no se
ven círculos sueltos: los que se enciman se juntaron, como en §5.3).

- **Morado:** a menos de 300 m de algún hospital.
- **Verde azulado:** entre 300 y 500 m.
- **Amarillo:** entre 500 y 1 000 m.
- **Fuera de las manchas:** a más de 1 000 m de todo hospital.

En el selector de la esquina se prende y apaga cada distancia. La tabla dice cuántos incidentes caen
dentro de cada mancha; el número de cada distancia **incluye** a los de las más chicas.

**Para qué sirve:** para ver qué parte de la ciudad y cuántos incidentes quedan cerca de un servicio.
Por ejemplo, ¿qué incidentes quedan a más de 1 km de un hospital?

**Para pensar:** ¿cuánto crece el conteo al pasar de 300 a 1 000 m? ¿Por qué el radio más grande
casi cubre Quito urbano?

**Si se demora:** con 1 000 m o más hay muchos radios que se superponen; espere unos segundos.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
LUGAR = "hospitales"           # "hospitales", "upc" o "colegios"
DISTANCIAS = [300, 500, 1000]  # en metros, de menor a mayor (tres valores)

# --- de aquí para abajo no hace falta cambiar nada ---
# 1 · Un conteo por cada distancia · 2 · los radios en un mapa
resultados = [go.contar_cerca_de(LUGAR, metros) for metros in DISTANCIAS]
tabla = pd.DataFrame({"metros": DISTANCIAS,
                      "incidentes": [r["incidentes_unicos"] for r in resultados]})
print(tabla.to_string(index=False))
mapa_de_radios(resultados)
""", ayuda=("mapa_de_radios: los radios, del más grande al más pequeño", """
def mapa_de_radios(resultados):
    \"\"\"Las manchas de cada distancia, del radio más grande (amarillo) al más pequeño (morado, encima),
    los lugares en negro y un selector para prender y apagar cada una.\"\"\"
    mapa = None                                      # todavía no hay mapa: lo crea la primera mancha
    # reversed: primero la distancia más grande, para que las más chicas queden encima y se vean
    for resultado, color in zip(reversed(resultados), ["#fde725", "#21918c", "#440154"]):
        mapa = resultado["zona"].explore(            # zona = los círculos de todos los lugares, juntados
            m=mapa, color=color, style_kwds={"fillOpacity": 0.35}, tiles="OpenStreetMap", tooltip=False,
            name=f"A menos de {resultado['metros']} m")   # el nombre en el selector
    # Los lugares, en negro: el centro de cada círculo
    go.cargar_osm(resultados[0]["lugar"]).explore(m=mapa, color="black", marker_kwds={"radius": 4},
                                                  tooltip=["nombre"], name="Lugares")
    folium.LayerControl(collapsed=False).add_to(mapa)    # el selector, abierto
    return mapa
"""))


md("""
### 5.4 Todo junto: ¿qué incidentes quedan lejos de una UPC?

**Para qué sirve este mapa.** Responde la pregunta del hilo: **¿dónde están los incidentes que quedan
lejos de la ayuda?** Si la Policía quisiera poner una UPC nueva o reforzar el patrullaje, este mapa
dice dónde mirar primero: donde hay **muchos incidentes** y **ninguna UPC cerca**.

**La idea, en tres pasos:**

1. Alrededor de cada UPC, un **círculo de 500 m** (buffer, §5.2): la zona que esa UPC "cubre". 500 m
   son unos 6 minutos a pie, en línea recta.
2. Los círculos de todas las UPC se **juntan en una sola mancha** (`dissolve`, como en §3.3): donde dos
   se enciman, la zona no se cuenta dos veces.
3. Los incidentes que **no** están dentro de la mancha (`within`, §4.1) son los que quedan **lejos**.

**🔍 Primero, con una sola UPC:** la más cercana al incidente de §5.1.
""")
py("""
una_upc = upc_m.sort_values("distancia_m").iloc[[0]]          # la UPC más cercana al incidente de §5.1 (en metros)
circulo = una_upc.buffer(500).union_all()                     # 1 · su círculo de 500 m, como UNA sola figura (§4.4)
# Para el dibujo, solo los incidentes hasta 1 km del círculo (los demás quedarían fuera del cuadro)
alrededor = puntos_quito[puntos_quito.distance(circulo) < 1000]
dentro = alrededor.within(circulo)                            # 3 · True = dentro del círculo: "cubierto"
print(f"UPC {una_upc['nombre'].iloc[0]}: {dentro.sum()} incidentes dentro de sus 500 m · "
      f"{(~dentro).sum()} fuera, hasta 1 km más allá")         # ~ = "no": los que NO están dentro

ax = gpd.GeoSeries([circulo]).plot(color="#2c5d8a", alpha=0.15, edgecolor="#2c5d8a", figsize=(5, 5))
alrededor[dentro].plot(ax=ax, color="black", markersize=2)         # dentro del círculo: negro
alrededor[~dentro].plot(ax=ax, color="#c0392b", markersize=2)      # fuera: rojo
una_upc.plot(ax=ax, color="#2c5d8a", marker="^", markersize=80)    # la UPC: triángulo azul
ax.set_axis_off()
plt.show()

# Los rojos están lejos de ESTA UPC, pero quizá cerca de otra. Por eso, abajo, se juntan los círculos
# de TODAS las UPC en una mancha: queda rojo solo lo que está lejos de todas
""")
md("""
**📦 Después, todas las UPC, en un mapa con capas.** Frente al mapa sencillo de §4.3 cambia: cuatro
capas, una encima de otra con `m=mapa`, cada una con su `name=`, y `folium.LayerControl` para
prenderlas y apagarlas:

1. **Incidentes por hexágono:** los hexágonos de 500 m de §4.4; más oscuro = más incidentes.
2. **A 500 m de una UPC:** la mancha azul, con los círculos de todas las UPC juntos.
3. **UPC:** un punto negro por UPC.
4. **Incidentes fuera (muestra):** en rojo, los que quedan a más de 500 m de **toda** UPC. Son una
   muestra fija de 2 000, para que el mapa no se ponga lento; arriba del mapa sale cuántos son en total.

**Cómo se usa:**

1. Apague todo menos **Incidentes por hexágono**: ¿dónde se concentran?
2. Prenda **A 500 m de una UPC**: lo azul queda cerca de una UPC; lo que no es azul, no.
3. Prenda **Incidentes fuera (muestra)**: cada punto rojo es un incidente lejos de toda UPC.
4. Busque **hexágonos oscuros, sin azul y con muchos puntos rojos**: ahí convendría una UPC nueva o
   más patrullaje. Pase el ratón por un hexágono para ver cuántos incidentes tiene.

**Cuidado:** es distancia en **línea recta**. Una quebrada o una avenida sin paso alargan el camino de
verdad; en el módulo 06 se mide por las calles.
""")
oculto("el mapa con las cuatro capas y el selector", """
# ── 1. Hexágonos de 500 m con su conteo (§4.4): la primera capa crea el mapa ──
hexagonos = formas["Hexágonos de 500 m"].to_crs(4326)             # el mapa web pide latitud y longitud
mapa = hexagonos[hexagonos["incidentes"] > 0].explore(             # solo los hexágonos con algún incidente
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5,   # más oscuro = más incidentes (5 cortes)
    name="Incidentes por hexágono",                                 # el nombre en el selector
    tiles="Esri.WorldGrayCanvas", style_kwds={"fillOpacity": 0.6})  # fondo gris claro y relleno semitransparente
# ── 2. Lo que cubren las UPC: un círculo de 500 m por UPC, juntados en una mancha ──
cobertura = go.zona_de_influencia(upc, 500)[["geometry"]].dissolve()   # buffer en metros (§5.2) + juntar
cobertura.explore(m=mapa, color="#2c5d8a", style_kwds={"fillOpacity": 0.15},   # azul clarito: se ve debajo
                  name="A 500 m de una UPC")
# ── 3. Las UPC, en negro ──
upc.explore(m=mapa, color="black", marker_kwds={"radius": 4}, tooltip=["nombre"], name="UPC")
# ── 4. Los incidentes que quedan fuera de la mancha ──
en_grados = puntos_quito[["delito", "geometry"]].to_crs(4326)      # el mismo sistema que la mancha
fuera = en_grados[~en_grados.within(cobertura.union_all())]        # ~ = "no": los que NO están dentro
print(f"{len(fuera)} de {len(en_grados)} incidentes ({len(fuera) / len(en_grados):.0%}) "
      "quedan a más de 500 m de una UPC")
fuera.sample(min(2000, len(fuera)), random_state=0).explore(        # 2 000 al azar, siempre los mismos
    m=mapa, color="#c0392b", marker_kwds={"radius": 2}, tooltip=["delito"],
    name="Incidentes fuera (muestra)")
# ── 5. El selector de capas, abierto ──
folium.LayerControl(collapsed=False).add_to(mapa)
mapa
""")

# ============================================================== §6 · Taller
md("""
## 6. 🧩 Taller (en casa): ¿están las UPC donde ocurren los incidentes?

Ahora usted responde la pregunta del hilo. Trabaje con **Quito urbano** (parroquia `170150`) y las
**UPC de OpenStreetMap**.

**Cómo funciona:** cada pregunta tiene una celda con `respuesta_N = ...`. Reemplace los `...` por su
código y ejecute. `go.revisar` dice ✔ si acertó, ✘ si no, o "pendiente" si aún no responde, **sin
revelar la respuesta correcta**. Si se traba, abra la pista. Las preguntas van en orden: cada una usa
lo que guardó en la anterior.

Ya tiene cargados `incidentes` (con `codigo_parroquia` y `estado_coordenadas`). Cargue las UPC:
""")
py('upc = go.cargar_osm("upc")                 # las UPC de OpenStreetMap, otra vez desde el archivo\n'
   'print(len(upc), "UPC en Quito urbano")      # cuántas hay')
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Las celdas de respuesta ya están resueltas.")
pregunta_taller(1, "¿Cuántos incidentes **con coordenadas reparadas** hay en Quito urbano?",
    "Filtre por `codigo_parroquia == '170150'` y por `estado_coordenadas == 'reparada'`. Guarde ese "
    "filtro como `quito_urbano`: lo usará en las siguientes preguntas.", """
# Dos condiciones a la vez (&): la parroquia urbana de Quito y la coordenada reparada
quito_urbano = incidentes[(incidentes["codigo_parroquia"] == "170150")
                          & (incidentes["estado_coordenadas"] == "reparada")]
respuesta_1 = len(quito_urbano)                  # cuántas filas quedaron
""")
pregunta_taller(2, "¿Cuál es el **tipo de delito más frecuente** en Quito urbano?",
    "`value_counts()` sobre la columna `delito`, y luego `idxmax()`; o la tabla de frecuencias.", """
# value_counts() cuenta cada tipo; idxmax() = el nombre del que más tiene
respuesta_2 = quito_urbano["delito"].value_counts().idxmax()
""")
pregunta_taller(3, "¿A qué **distancia promedio** (en metros) está un incidente de su UPC más cercana?",
    "`go.mas_cercano(quito_urbano, upc, \"osm_id\")` agrega `lugar_mas_cercano` y `distancia_m`. "
    "Guarde el resultado como `cerca`.", """
# A cada incidente, su UPC más cercana (identificada por osm_id) y la distancia en metros
cerca = go.mas_cercano(quito_urbano, upc, "osm_id")
respuesta_3 = cerca["distancia_m"].mean()        # el promedio de las distancias
""")
pregunta_taller(4, "¿Cuál es el `osm_id` de la UPC que tiene **más incidentes** para los que es la más cercana?",
    "Agrupe `cerca` por `lugar_mas_cercano`, cuente con `size()` y busque el máximo con `idxmax()`. "
    "Muchas UPC no tienen nombre en OpenStreetMap; por eso se usa el `osm_id`.", """
# groupby + size = cuántos incidentes tiene cada UPC como la más cercana; idxmax = la que más
respuesta_4 = cerca.groupby("lugar_mas_cercano").size().idxmax()
# Su nombre: la fila de upc con ese osm_id
print(upc.loc[upc["osm_id"] == respuesta_4, "nombre"].iloc[0])
""")
pregunta_taller(5, "¿Cuántos incidentes quedan a **más de 1 000 m** de cualquier UPC? ¿En qué subcircuitos se concentran?",
    "Compare `distancia_m > 1000` y súmelo. Para los subcircuitos: `value_counts()` sobre `subcircuito`.", """
lejanos = cerca[cerca["distancia_m"] > 1000]     # los incidentes a más de 1 km de toda UPC
respuesta_5 = len(lejanos)
# Los subcircuitos con más incidentes lejanos ("S/D" = sin dato, se deja fuera)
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
# Capa 1 · los incidentes lejanos en rojo, con su tipo, subcircuito y distancia al pasar el ratón
mapa = lejanos.explore(color="#c0392b", marker_kwds={"radius": 3}, tiles="OpenStreetMap",
                       tooltip=["delito", "subcircuito", "distancia_m"])
# Capa 2 · todas las UPC encima, en negro
upc.explore(m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"])
""")
else:
    py("# ✏️ su mapa aquí")

# ============================================================== §7
md("""
## 7. Comprobación: lo hecho a mano da lo mismo que `geoia`

Todo lo que hicimos a mano en clase debe dar lo mismo que la función del curso. Se comparan seis
cosas: la tasa del ejemplo, las tasas por provincia (§3.1), la tabla de frecuencias (§2.3), la unión
por código (§2.2), la UPC más cercana de Iñaquito (§5.1, con menos de medio metro de diferencia) y el
buffer de 300 m (§5.2, con menos del 0,5 % de diferencia en el área: el círculo oficial tiene más
lados). Si alguna no coincide, el cuaderno se detiene y dice cuál.
""")
oculto("comparar lo de clase con lo oficial", """
# Las tasas por provincia, a mano (§3.1) y de la función del curso, una al lado de la otra
tasas = pd.concat([tasa_a_mano.set_index("codigo_provincia")["tasa"].rename("a_mano"),
                   conteo_provincias.set_index("codigo_provincia")["tasa"].rename("oficial")],
                  axis=1).dropna()
distancias_oficiales = go.mas_cercano(inaquito, upc)["distancia_m"]   # la UPC más cercana, versión oficial
# Cada comprobación es True si lo de clase y lo oficial coinciden
comprobaciones = {
    # §3.1: 60 incidentes en 40 000 habitantes, con la función de clase y con la oficial
    "tasa del ejemplo": calcular_tasa_clase(60, 40_000) == go.calcular_tasa(60, 40_000),
    # §3.1: todas las provincias; allclose = iguales salvo decimales muy pequeños
    "tasas por provincia": bool(np.allclose(tasas["a_mano"], tasas["oficial"])),
    # §2.3: los conteos por tipo de delito, en el mismo orden
    "frecuencias": frecuencias["frec_abs"].tolist()
        == go.tabla_frecuencias(incidentes, "delito")["frecuencia_absoluta"].tolist(),
    # §2.2: la población total que queda unida al mapa, a mano y con la función
    "unión por código": bien["poblacion"].sum() == go.unir_por_codigo(
        gi.cargar_limites("provincias"), tabla_poblacion, "codigo_provincia")[0]["poblacion"].sum(),
    # §5.1: la distancia promedio a la UPC más cercana; se acepta menos de medio metro de diferencia
    "UPC más cercana": abs(cercano_a_mano["distancia_m"].mean() - distancias_oficiales.mean()) < 0.5,
    # §5.2: el área del círculo de 300 m a mano entre la oficial: debe dar casi 1 (menos de 0,5 % de diferencia)
    "buffer de 300 m": abs(a_mano.to_crs(32717).area.iloc[0] / en_metros.to_crs(32717).area.iloc[0]
                           - 1) < 0.005,
}
for nombre, igual in comprobaciones.items():
    assert igual, nombre                              # si alguna no coincide, se detiene y dice cuál
    print(f"✔ {nombre}: igual a la versión oficial")
""")
md("""
---
**Datos:** incidentes y conteos de delitos modificados con un factor de simulación (**simulados**); población 2017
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
