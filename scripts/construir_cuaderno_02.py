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
| 4 | **¿Y si los puntos no traen zona?** | Relaciones, conteo por ubicación, hexágonos y puntos, grupos y calor | ✏️ ¿Cambia la zona más peligrosa? · ✏️ El mismo dato, cuatro mapas |
| 5 | **¿Qué tan lejos está la ayuda?** | La UPC más cercana, radios, recortes y un mapa con todas las capas | ✏️ Su lugar más cercano · ✏️ ¿Cuántos incidentes caen cerca? |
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
import warnings

import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from IPython.display import display
from shapely import LineString, Point, Polygon

import geoia
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia.tools import HERRAMIENTAS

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
| Sin zona | `go.relaciones_espaciales(a, b)` | ¿Intersecta, está dentro, toca? | `a.intersects(b)`, `a.within(b)`, `a.touches(b)` | 4.1 |
| Sin zona | `go.comparar_conteos(canton)` | Contar por lo que se declara o por dónde cae el punto | `groupby` frente a `gpd.sjoin` | 4.2 |
| Sin zona | `go.mapa_de_puntos` · `go.mapa_de_grupos` · `go.mapa_de_calor` | Los puntos sin zonas | `folium.CircleMarker` · `FastMarkerCluster` · `HeatMap` | 4.4 |
| Medir | `go.mas_cercano(puntos, lugares)` | El lugar más cercano y a cuántos metros | `gpd.sjoin_nearest` | 5.1 |
| Fabricar | `go.zona_de_influencia(capa, metros)` | Radio alrededor de algo, en metros | `to_crs(32717).buffer(metros)` | 5.2 |
| Fabricar | `go.contar_cerca_de(lugar, metros)` | Incidentes a menos de X metros | radios + `union_all` + `within` | 5.3 |
| Fabricar | `go.interseccion(a, b)` · `go.recortar(capa, molde)` | El pedazo compartido · cortar con un molde | `gpd.overlay` · `gpd.clip` | 5.4 |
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
sub_crudo = gpd.read_file(go.RUTA_SUBCIRCUITOS)
print(len(sub_crudo), "filas ·", len(sub_crudo.columns), "columnas · sistema: EPSG", sub_crudo.crs.to_epsg())
sub_crudo.drop(columns="geometry").head(3)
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
print("Primer subcircuito, en metros:", [round(v) for v in sub_crudo.geometry.iloc[0].bounds])
print("Geometrías inválidas:", (~sub_crudo.is_valid).sum())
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
subcircuitos = go.cargar_subcircuitos()
print("Sistema: EPSG", subcircuitos.crs.to_epsg(), "·", len(subcircuitos.columns), "columnas")
display(subcircuitos.drop(columns="geometry").head(3))
quito_sub = subcircuitos[subcircuitos["canton"] == "QUITO"]
quito_sub.plot(figsize=(5, 6), color="#dde8f3", edgecolor="white", linewidth=0.5)
plt.title(f"Los {len(quito_sub)} subcircuitos de Quito"); plt.axis("off"); plt.show()
""")
md("""
> **En su país:** cualquier capa oficial de zonas se lee igual con `gpd.read_file(ruta)`. Después:
> renombre las columnas, quédese con las útiles, repare las geometrías y guarde en EPSG:4326.

### 1.3 Los incidentes: de un Excel a una capa de puntos

**① Cómo viene.** `Delitos ECU.xlsx`, de la carpeta Data Points (no es pública; está modificada
con un factor de simulación). La leemos tal cual con `pd.read_excel`:
""")
py("""
crudo = pd.read_excel(go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx")
print(len(crudo), "incidentes ·", len(crudo.columns), "columnas")
crudo.head()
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
display(crudo[["Provincia", "canton", "parroquia"]].value_counts().head(3).to_frame("incidentes"))
crudo["subcircuito"].value_counts().head(3)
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
originales = go.cargar_incidentes(reparados=False)
incidentes = go.cargar_incidentes()
display(incidentes[["latitud_original", "longitud_original", "estado_coordenadas", "geometry"]].head(3))
originales[["provincia", "canton", "parroquia", "codigo_provincia", "codigo_canton",
            "codigo_parroquia", "codigo_subcircuito"]].head(3)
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
consulta = '[out:json][timeout:25];node["amenity"="school"](-0.215,-78.50,-0.195,-78.48);out;'
""")
oculto("enviar la consulta a Overpass y armar la capa", """
# ── 1. Probar los servidores en orden, hasta que uno responda ──
servidores = ["https://overpass-api.de/api/interpreter",
              "https://overpass.kumi.systems/api/interpreter",
              "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
elementos = None
for servidor in servidores:
    try:
        respuesta = requests.post(servidor, data={"data": consulta}, timeout=30,
                                  headers={"User-Agent": "curso-geoanalitica/1.0"})
        elementos = respuesta.json()["elements"]
        print("Respondió:", servidor)
        break
    except Exception:
        print("No respondió:", servidor)

# ── 2. La respuesta como capa de puntos (3. sin internet: la copia guardada) ──
if elementos is not None:
    colegios_en_vivo = gpd.GeoDataFrame(
        {"nombre": [e.get("tags", {}).get("name", "sin nombre") for e in elementos]},
        geometry=[Point(e["lon"], e["lat"]) for e in elementos], crs=4326)
else:
    colegios_en_vivo = go.cargar_osm("colegios").cx[-78.50:-78.48, -0.215:-0.195]
    print("Sin conexión: uso la copia guardada")

# ── 4. Cuántos llegaron y el mapa ──
print(len(colegios_en_vivo), "colegios en el rectángulo")
colegios_en_vivo.explore(color="#c0392b", tooltip=["nombre"], marker_kwds={"radius": 5},
                         tiles="OpenStreetMap")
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
vias, colegios, upc = (go.cargar_osm(nombre) for nombre in ["vias", "colegios", "upc"])
print(len(colegios), "colegios ·", len(upc), "UPC ·", len(vias), "tramos de vía en Quito urbano")
upc.head()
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
bases = go._leer_rdata(go.CARPETA_DATA_POINTS / "Base_Delitos.RData")
print("Tablas dentro del archivo:", list(bases))
columnas = ["cod_provincias", "PROVINCIAS", "2017", "prop_pobreza", "tasa_desem"]
print("Urbana:"); display(bases["base_final_urbana"][columnas].head(3))
print("Rural:");  display(bases["base_final_rural"][columnas].head(3))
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
provincias = go.cargar_poblacion_provincias()
provincias.drop(columns="geometry")[["codigo_provincia", "nombre_visible", "poblacion_urbana",
                                     "poblacion_rural", "poblacion", "pobreza_pct",
                                     "desempleo_pct", "region", "aviso"]].head()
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
como_numero = pd.DataFrame({"codigo_provincia": [1, 17], "dato": [10, 20]})
try:
    go.unir_por_codigo(gi.cargar_limites("provincias"), como_numero, "codigo_provincia")
except geoia.ErrorGeoIA as error:
    print("✘", error)
capa, reporte = go.unir_por_codigo(gi.cargar_limites("provincias"),
                                   tabla_poblacion, "codigo_provincia")
print("✔", reporte)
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
ejemplo = incidentes["codigo_parroquia"].dropna().iloc[0]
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
encuesta_cruda = go._leer_rdata(go.CARPETA_DATA_POINTS / "Data_Sociodemografica.RData")["x"]
print(len(encuesta_cruda), "personas ·", len(encuesta_cruda.columns), "columnas")
pd.DataFrame({"tipo de dato": encuesta_cruda.dtypes.astype(str)}).T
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
encuesta = go.agregar_encuesta_por_canton()
print("Cantones de la encuesta sin pareja en el mapa:", encuesta.attrs["reporte"]["sin_pareja"])
print("Cantones sin ningún encuestado:", encuesta["encuestados"].isna().sum(), "de", len(encuesta))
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
    return round(casos / poblacion * por, 2)

print("Cantón grande :", calcular_tasa_clase(1_000, 2_000_000))
print("Cantón pequeño:", calcular_tasa_clase(60, 40_000))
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
conteo_provincias = go.contar_por_zona("provincias")
conteo_provincias.drop(columns="geometry").sort_values("tasa", ascending=False)[
    ["nombre_visible", "incidentes", "poblacion", "tasa", "aviso"]].head(5)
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
conteo_provincias.explore(column="tasa", scheme="quantiles", k=5, cmap="YlOrRd",
                          tooltip=["nombre_visible", "tasa"], tiles="OpenStreetMap")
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

Hasta aquí cada incidente decía a qué zona pertenece. Muchas bases solo traen **coordenadas** (un
GPS, una aplicación, un formulario): hay que preguntarle al mapa **en qué zona cae cada punto**. Para
eso son las relaciones espaciales. Con ellas rehacemos el conteo, lo llevamos a zonas fabricadas por
nosotros (hexágonos) y, al final, miramos los puntos sin ninguna zona.

### 4.1 Las relaciones: el polígono, la línea y los cuatro puntos

El ejemplo de la presentación: un polígono, una línea y cuatro puntos numerados. Para cada punto
preguntamos cuatro cosas frente al polígono: ¿lo intersecta?, ¿nada que ver (disjunto)?, ¿está
dentro?, ¿solo lo toca en el borde?
""")
oculto("dibujar el polígono, la línea y los cuatro puntos numerados", """
e = go.ejemplo_relaciones()
fig, ax = plt.subplots(figsize=(5, 5))
gpd.GeoSeries([e["poligono"]]).plot(ax=ax, color="#dde8f3", edgecolor="#2c5d8a")
gpd.GeoSeries([e["linea"]]).plot(ax=ax, color="#c0392b")
for i, p in enumerate(e["puntos"], start=1):
    ax.plot(p.x, p.y, "ko"); ax.annotate(str(i), (p.x + 0.05, p.y + 0.05))
plt.show()
""")
py("""
pd.DataFrame([go.relaciones_espaciales(p, e["poligono"]) for p in e["puntos"]],
             index=["punto 1", "punto 2", "punto 3", "punto 4"])
""")
por_dentro("go.relaciones_espaciales", """
**Qué hace:** llama a los métodos de `shapely`, que existen en cualquier geometría:

| Pregunta | Método | Ejemplo |
| --- | --- | --- |
| ¿Se tocan o se cruzan? | `a.intersects(b)` | `punto.intersects(poligono)` |
| ¿Nada que ver? | `a.disjoint(b)` | |
| ¿Completamente adentro? | `a.within(b)` | `punto.within(poligono)` |
| ¿Solo se rozan en el borde? | `a.touches(b)` | |

Con capas enteras (`GeoDataFrame`), los mismos métodos responden fila por fila:
`incidentes.within(parroquia)` da un True/False por incidente. Son iguales en cualquier país: solo
cuidado con medir distancias en metros (EPSG de su país), no en grados.
""")
md("""
### 4.2 Rehacer el conteo por ubicación: ¿da el mismo mapa?

Supongamos que los incidentes **no** trajeran su parroquia. Con la relación *dentro de*, a cada
punto le pegamos la parroquia donde **cae**: eso es una **unión espacial** (`gpd.sjoin`). **A mano**,
en las parroquias del cantón Quito:

1. **El molde:** las parroquias del cantón Quito (código 1701), con su código renombrado.
2. **Solo los incidentes con punto reparado:** sin punto no se puede preguntar dónde cae.
3. **La unión espacial:** a cada punto, la parroquia que lo contiene.
4. **Lado a lado:** la parroquia que declara el registro y la parroquia donde cae su punto.
""")
py("""
parroquias_quito = gi.cargar_limites("parroquias").query("codigo_canton == '1701'")      # 1
molde = parroquias_quito[["codigo_parroquia", "geometry"]].rename(
    columns={"codigo_parroquia": "parroquia_donde_cae"})
con_punto = incidentes[incidentes["estado_coordenadas"] == "reparada"]                    # 2
unidos = gpd.sjoin(con_punto, molde, predicate="within")                                  # 3
unidos[["parroquia", "codigo_parroquia", "parroquia_donde_cae"]].head()                  # 4
""")
md("La función del curso cuenta de las dos formas en cada parroquia del cantón y dice cuántas coinciden:")
py("""
comparacion = go.comparar_conteos("1701")
print("Parroquias de Quito con el mismo conteo:", comparacion.attrs["porcentaje_coinciden"], "%")
comparacion.head(8)
""")
por_dentro("go.comparar_conteos", """
**Qué hace:** cuenta dos veces y compara.

| Camino | Función | Qué cuenta |
| --- | --- | --- |
| Por pertenencia | `incidentes.groupby("codigo_parroquia").size()` | La parroquia que **dice** el registro |
| Por ubicación | `gpd.sjoin(incidentes, parroquias, predicate="within")` y luego `groupby` | La parroquia donde **cae** el punto |

`gpd.sjoin` es la **unión espacial**: a cada punto le pega los datos del polígono que lo contiene.
Es el camino cuando sus datos solo traen coordenadas. Por qué no coinciden siempre (errores de
digitación, puntos mal reparados) se estudia en el módulo 03.
""")
md("""
Ahora el mismo **coroplético** de §3, dos veces: con el conteo declarado y con el conteo por
ubicación, con los mismos cortes (cuantiles, 5 colores) para poder compararlos. Si la unión espacial
funciona, los dos mapas deben contar la misma historia:
""")
oculto("dos coropléticos lado a lado, con los mismos cortes", """
dos_conteos = parroquias_quito.merge(comparacion, on="codigo_parroquia")
fig, ejes = plt.subplots(1, 2, figsize=(12, 7))
for eje, columna, titulo in zip(ejes, ["por_pertenencia", "por_ubicacion"],
                                ["Por la parroquia que declara", "Por la parroquia donde cae el punto"]):
    dos_conteos.plot(ax=eje, column=columna, cmap="YlOrRd", scheme="quantiles", k=5,
                     edgecolor="white", linewidth=0.3)
    eje.set_title(titulo)
    eje.set_axis_off()
fig.suptitle("Incidentes simulados por parroquia del cantón Quito: dos caminos, un mismo mapa")
plt.show()
""")
md("""
Casi idénticos: la unión espacial reemplaza a la zona declarada cuando no la tenemos. Las pocas
diferencias (puntos mal ubicados, nombres mal escritos) son materia del módulo 03.
""")
md("""
### 4.3 Zonas fabricadas: contar en hexágonos

Ya sabemos asignar un punto a la zona donde cae. Entonces las zonas pueden ser **las que
nosotros queramos**. Los subcircuitos tienen tamaños muy distintos, así que comparar sus conteos es injusto. Una **malla de
hexágonos** reparte la ciudad en celdas **iguales**: así, el conteo de cada celda ya se puede comparar.
Además, permite ver el cuidado de la presentación: si cambian las zonas, cambia el resultado.

**La malla, en clase: `malla_hexagonos(zona, lado_m)`.** Queremos cubrir una zona con hexágonos
iguales de un lado dado, en metros. Cómo lo hacemos:

1. **A metros** (EPSG:32717), para que el lado sea en metros.
2. **El rectángulo** que encierra la zona.
3. **Columnas de hexágonos**, de izquierda a derecha, cada 1,5 lados; las impares bajan medio
   hexágono para encajar como un panal.
4. **Cada hexágono** son 6 vértices alrededor de su centro, cada 60 grados.
5. **Solo los que tocan la zona.**
""")
oculto("malla_hexagonos (versión de clase)", """
def malla_hexagonos(zona, lado_m):
    # ── 1 y 2. A metros y el rectángulo que encierra la zona ──
    zona_m = zona.to_crs(32717)
    xmin, ymin, xmax, ymax = zona_m.total_bounds
    alto = np.sqrt(3) * lado_m
    angulos = np.radians(range(0, 360, 60))
    # ── 3 y 4. Columnas de hexágonos, cada uno con sus 6 vértices ──
    hexagonos = []
    for columna, x in enumerate(np.arange(xmin, xmax + 2 * lado_m, 1.5 * lado_m)):
        desfase = alto / 2 if columna % 2 else 0
        for y in np.arange(ymin - alto, ymax + alto, alto):
            hexagonos.append(Polygon([(x + lado_m * np.cos(a), y + desfase + lado_m * np.sin(a))
                                      for a in angulos]))
    # ── 5. Solo los que tocan la zona ──
    malla = gpd.GeoDataFrame(geometry=hexagonos, crs=32717)
    return malla[malla.intersects(zona_m.union_all())].reset_index(drop=True)
""")
md("""
**Quito urbano**, en metros:

1. **La parroquia urbana** Quito (INEC 170150).
2. **Sus subcircuitos:** los que tienen su centro dentro de esa parroquia.
3. **Sus incidentes:** los de coordenada reparada que caen dentro de esos subcircuitos (unión espacial).
""")
py("""
parroquia_urbana = gi.cargar_limites("parroquias").query("codigo_parroquia == '170150'")   # 1
centros = subcircuitos.representative_point()                                              # 2
urbanos = subcircuitos[centros.within(parroquia_urbana.union_all())].to_crs(32717)
puntos_quito = incidentes[incidentes["estado_coordenadas"] == "reparada"].to_crs(32717)    # 3
puntos_quito = gpd.sjoin(puntos_quito, urbanos[["subcircuito", "geometry"]], predicate="within")
print(len(urbanos), "subcircuitos urbanos ·", len(puntos_quito), "incidentes")
""")
md("""
Contamos los mismos incidentes de tres formas: por subcircuito, en hexágonos de 1 km de lado y en
hexágonos de 500 m. Para contar usamos `contar_en(zonas, puntos)`: una unión espacial que dice cuántos
puntos caen en cada zona, y pone 0 en las zonas vacías. La tabla resume cada forma: cuántas zonas, de
qué tamaño y el conteo más alto.
""")
oculto("contar_en: cuántos puntos caen en cada zona", """
def contar_en(zonas, puntos):
    conteo = gpd.sjoin(puntos[["geometry"]], zonas, predicate="within").groupby("index_right").size()
    return zonas.assign(incidentes=conteo.reindex(zonas.index, fill_value=0))
""")
py("""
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
md("Los tres mapas, con los mismos cortes de color; el borde negro marca la zona con más incidentes:")
oculto("tres mapas en fila, con la zona de más incidentes resaltada", """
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
# 1 · La malla con el conteo del delito elegido · 2 · el mapa de los hexágonos con algún incidente
puntos = puntos_quito[puntos_quito["delito"] == DELITO]
malla = contar_en(malla_hexagonos(urbanos, LADO_M), puntos)
print(f"{len(malla)} hexágonos · {(malla['incidentes'] == 0).mean():.0%} sin incidentes · "
      f"el que más tiene: {malla['incidentes'].max()}")
malla[malla["incidentes"] > 0].to_crs(4326).explore(
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5, tiles="CartoDB positron")
""")

md("""
### 4.4 Sin zonas: puntos, grupos y calor

Y si no queremos ninguna zona, los puntos se dibujan tal cual. Tres mapas para el mismo patrón de
puntos, en Iñaquito:

1. **De puntos:** cada incidente en su lugar, un color por tipo de delito (aquí, dos tipos).
2. **De grupos:** al alejarse, los puntos cercanos se juntan en un círculo con su número.
3. **De calor:** una mancha más intensa donde hay más incidentes (todo el cantón Quito).
""")
py("""
inaquito_todos = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)]
go.mapa_de_puntos(inaquito_todos[inaquito_todos["delito"].isin(["ROBO A PERSONAS", "HURTO"])])
""")
py("go.mapa_de_grupos(inaquito_todos)")
py("""
go.mapa_de_calor(incidentes[incidentes['codigo_canton'] == '1701'])""")
por_dentro("go.mapa_de_puntos, go.mapa_de_grupos y go.mapa_de_calor", """
Los tres arman un mapa de `folium` y le agregan una capa distinta. Ojo: `folium` recibe
**[latitud, longitud]**, al revés de shapely (el error del marcador en la Antártida del módulo 01).

| Mapa | Por dentro | Qué dibuja |
| --- | --- | --- |
| De puntos | `folium.CircleMarker([lat, lon])`, uno por incidente | Cada punto en su lugar; un color y una capa por tipo de delito. Con más de 5 000 puntos, dibuja una muestra fija y lo avisa |
| De grupos | `folium.plugins.FastMarkerCluster([[lat, lon], ...])` | Al alejarse, los puntos se juntan en un número |
| De calor | `folium.plugins.HeatMap([[lat, lon], ...], radius=12, blur=15)` | Una mancha que se intensifica donde hay más puntos; `radius` y `blur` dicen qué tan grande y suave es |

**Para hacerlo en su país:** sirven con cualquier capa de puntos en latitud y longitud.
""")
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
también **medimos** distancias y **fabricamos** geometrías nuevas (radios, pedazos, recortes),
siempre en metros.
""")
md("""
### 5.1 El lugar más cercano: la UPC de cada incidente de Iñaquito

**A mano**, con `gpd.sjoin_nearest`:

1. **Los incidentes de Iñaquito** con punto reparado.
2. **A cada uno, su UPC más cercana,** con las dos capas **en metros** y la distancia en una columna nueva.
""")
py("""
inaquito = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)        # 1
                      & (incidentes["estado_coordenadas"] == "reparada")]
cercano_a_mano = gpd.sjoin_nearest(inaquito.to_crs(32717), upc[["nombre", "geometry"]].to_crs(32717),
                                   distance_col="distancia_m")                               # 2
print(len(cercano_a_mano), "incidentes de Iñaquito · distancia promedio a su UPC:",
      round(cercano_a_mano["distancia_m"].mean()), "m")
cercano_a_mano[["delito", "nombre", "distancia_m"]].head()
""")
md("Con la función del curso, que además devuelve la capa en latitud y longitud:")
ver_funcion("go.mas_cercano")
py("""
go.mas_cercano(inaquito, upc)[["delito", "lugar_mas_cercano", "distancia_m"]].head()
""")
md("""
| | A mano (`gpd.sjoin_nearest`) | `go.mas_cercano` |
| --- | --- | --- |
| El lugar más cercano y la distancia | ✔ | ✔ |
| Pasa a metros y vuelve a latitud y longitud | lo escribe usted | ✔ |
| Quita los puntos sin coordenadas | lo filtra usted | ✔ |
| Una sola fila por incidente si hay dos lugares a la misma distancia | ✘ puede repetir | ✔ |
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

Con latitud y longitud, un buffer "de 300" mide 300 *grados*: casi el planeta entero.

1. ✘ **El error:** `buffer(300)` sobre latitud y longitud. Su ancho sale en grados: ¡el planeta!
2. ✔ **A mano:** pasar a metros (32717) → dibujar el radio de 300 m → volver a latitud y longitud.
3. ✔ **Con la función del curso:** `go.zona_de_influencia(geometría, metros)` hace esos tres pasos. Su
   área debe ser unos 0,28 km² (π × 300²).
""")
py("""
con_lat_lon = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326).buffer(300)                     # 1
print("Buffer 'de 300' con latitud y longitud → ancho:",
      round(con_lat_lon.total_bounds[2] - con_lat_lon.total_bounds[0]), "unidades: ¡el planeta!")
a_mano = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326).to_crs(32717).buffer(300).to_crs(4326)   # 2
en_metros = go.zona_de_influencia(Point(-78.49, -0.21), 300)                                 # 3
gi.medir_area(en_metros)
""")
md("""
### 5.3 ¿Cuántos incidentes simulados ocurren a menos de 300 m de un colegio en Quito urbano?

`go.contar_cerca_de(lugar, metros)` dibuja los radios, cuenta los incidentes que caen dentro (cada uno
una sola vez) y dice cuántos tiene cada colegio:
""")
py("""
cerca = go.contar_cerca_de("colegios", 300)
print(cerca["incidentes_unicos"], "incidentes únicos cerca de", cerca["lugares"], "colegios")
cerca["por_lugar"].head()
""")
por_dentro("go.contar_cerca_de", """
**Qué hace, paso a paso:**

| Paso | Función | Qué hace |
| --- | --- | --- |
| 1 | `go.cargar_osm(lugar)` | Los colegios, hospitales o UPC |
| 2 | `go.zona_de_influencia(lugares, metros)` | Un radio en metros alrededor de cada uno (§5.2) |
| 3 | `radios.union_all()` | Junta todos los radios en una sola zona: un incidente cerca de dos colegios cuenta **una** vez |
| 4 | `incidentes.within(zona)` | ¿Qué incidentes caen dentro? |
| 5 | `gpd.sjoin(incidentes, radios)` + `groupby("nombre")` | Cuántos tiene cada lugar (aquí sí se repiten) |

**Para hacerlo en su país:** los mismos pasos con sus lugares y su sistema en metros.
""")
md("""
### 5.4 Intersección y recorte

1. **Intersección:** los pedazos que comparten Quito urbano y los radios de 300 m de cada colegio.
2. **Recorte:** las vías cortadas con la forma de un radio de 500 m alrededor de la EPN.
""")
py("""
parroquia = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
radios = go.zona_de_influencia(colegios, 300)
parte = go.interseccion(parroquia[["codigo_parroquia", "geometry"]], radios[["nombre", "geometry"]])   # 1
print("Pedazos de Quito urbano a menos de 300 m de un colegio:", len(parte))
vias_cerca = go.recortar(vias, go.zona_de_influencia(Point(-78.488945, -0.208713), 500))      # 2
vias_cerca.plot(figsize=(5, 5), color="#555555"); plt.title("Vías a 500 m de la EPN"); plt.axis("off"); plt.show()
""")
por_dentro("go.interseccion y go.recortar", """
Las dos son una línea de geopandas, con un cuidado: poner las dos capas en el **mismo sistema**.

| Función del curso | Por dentro | Qué devuelve |
| --- | --- | --- |
| `go.interseccion(a, b)` | `gpd.overlay(a, b.to_crs(a.crs), how="intersection")` | Los pedazos que comparten, con las columnas de las dos capas |
| `go.recortar(capa, molde)` | `gpd.clip(capa, molde.to_crs(capa.crs))` | La capa cortada con la forma del molde, solo con sus columnas |

`gpd.overlay` también hace `how="union"`, `"difference"` y `"symmetric_difference"`.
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
# 1 · Un conteo por cada distancia · 2 · los radios en un mapa
resultados = [go.contar_cerca_de(LUGAR, metros) for metros in DISTANCIAS]
tabla = pd.DataFrame({"metros": DISTANCIAS,
                      "incidentes": [r["incidentes_unicos"] for r in resultados]})
print(tabla.to_string(index=False))
mapa_de_radios(resultados)
""", ayuda=("mapa_de_radios: los radios, del más grande al más pequeño", """
def mapa_de_radios(resultados):
    \"\"\"Dibuja primero el radio más grande (amarillo) para que el más pequeño (morado) quede encima.\"\"\"
    mapa = None
    for resultado, color in zip(reversed(resultados), ["#fde725", "#21918c", "#440154"]):
        mapa = resultado["zona"].explore(m=mapa, color=color, style_kwds={"fillOpacity": 0.35},
                                         tiles="OpenStreetMap", tooltip=False)
    return mapa
"""))

md("""
### 5.5 Todo junto: un mapa con capas que se prenden y apagan

Cada operación dejó una capa. Juntas responden el hilo. El mapa tiene cuatro capas:

1. **Dónde se concentran los incidentes:** los hexágonos de 500 m con su conteo (§4.3).
2. **Qué cubren las UPC:** un radio de 500 m por UPC (buffer), juntados en una sola mancha (disolver).
3. **Las UPC.**
4. **Qué queda fuera:** los incidentes que no están *dentro de* esa mancha (una muestra fija de 2 000,
   para que el mapa no se ponga lento). Arriba del mapa sale cuántos son.

Use el selector de la esquina para prender y apagar cada capa.
""")
oculto("el mapa con las cuatro capas y el selector", """
# ── 1. Hexágonos de 500 m con su conteo ──
hexagonos = formas["Hexágonos de 500 m"].to_crs(4326)
mapa = hexagonos[hexagonos["incidentes"] > 0].explore(
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5, name="Incidentes por hexágono",
    tiles="CartoDB positron", style_kwds={"fillOpacity": 0.6})
# ── 2. Lo que cubren las UPC: radios de 500 m juntados en una mancha ──
cobertura = go.zona_de_influencia(upc, 500)[["geometry"]].dissolve()
cobertura.explore(m=mapa, color="#2c5d8a", style_kwds={"fillOpacity": 0.15},
                  name="A 500 m de una UPC")
# ── 3. Las UPC ──
upc.explore(m=mapa, color="black", marker_kwds={"radius": 4}, tooltip=["nombre"], name="UPC")
# ── 4. Los incidentes que quedan fuera, y el selector de capas ──
en_grados = puntos_quito[["delito", "geometry"]].to_crs(4326)
fuera = en_grados[~en_grados.within(cobertura.union_all())]
print(f"{len(fuera)} de {len(en_grados)} incidentes ({len(fuera) / len(en_grados):.0%}) "
      "quedan a más de 500 m de una UPC")
fuera.sample(min(2000, len(fuera)), random_state=0).explore(
    m=mapa, color="#c0392b", marker_kwds={"radius": 2}, tooltip=["delito"],
    name="Incidentes fuera (muestra)")
folium.LayerControl(collapsed=False).add_to(mapa)
mapa
""")
agente("Muéstrame el mapa de calor de Pichincha",
       """# Devuelve dos cosas: un texto para el agente y el mapa para el tablero
mensaje = herramienta["mostrar_mapa_incidentes"].invoke(
    {"type": "tool_call", "id": "2", "name": "mostrar_mapa_incidentes",
     "args": {"provincia": "Pichincha", "tipo_mapa": "calor"}})
print(mensaje.content)
mensaje.artifact""")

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
py('upc = go.cargar_osm("upc")\n'
   'print(len(upc), "UPC en Quito urbano")')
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
tasas = pd.concat([tasa_a_mano.set_index("codigo_provincia")["tasa"].rename("a_mano"),
                   conteo_provincias.set_index("codigo_provincia")["tasa"].rename("oficial")],
                  axis=1).dropna()
distancias_oficiales = go.mas_cercano(inaquito, upc)["distancia_m"]
comprobaciones = {
    "tasa del ejemplo": calcular_tasa_clase(60, 40_000) == go.calcular_tasa(60, 40_000),
    "tasas por provincia": bool(np.allclose(tasas["a_mano"], tasas["oficial"])),
    "frecuencias": frecuencias["frec_abs"].tolist()
        == go.tabla_frecuencias(incidentes, "delito")["frecuencia_absoluta"].tolist(),
    "unión por código": bien["poblacion"].sum() == go.unir_por_codigo(
        gi.cargar_limites("provincias"), tabla_poblacion, "codigo_provincia")[0]["poblacion"].sum(),
    "UPC más cercana": abs(cercano_a_mano["distancia_m"].mean() - distancias_oficiales.mean()) < 0.5,
    "buffer de 300 m": abs(a_mano.to_crs(32717).area.iloc[0] / en_metros.to_crs(32717).area.iloc[0]
                           - 1) < 0.005,
}
for nombre, igual in comprobaciones.items():
    assert igual, nombre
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
