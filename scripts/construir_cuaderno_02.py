"""Genera notebooks/02_operaciones.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_02.py .
    python scripts/construir_cuaderno_02.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/02_operaciones.

Reglas del cuaderno:
- Todo el código va comentado (qué hace cada función y cada argumento).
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


SOLUCIONES = len(sys.argv) > 2 and sys.argv[2] == "soluciones"


def por_dentro(funcion, texto):
    """Caja plegable: se abre con un clic. Explica una función del curso sin llenar la pantalla."""
    md(f"<details><summary>🔧 <b>Por dentro de <code>{funcion}</code></b> · de dónde salen los "
       f"datos, qué hace y cómo hacerlo en su país (clic para abrir)</summary>\n\n{texto.strip()}\n\n"
       f"Para ver el código completo, escriba `{funcion}??` en una celda nueva.\n\n</details>")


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
  tal cual), **② qué está mal** (lo vemos en una tabla o un gráfico), **③ dónde se corrige** (el
  código real del paquete del curso, en `geoia/operaciones.py`, mostrado aquí con `ver_codigo`) y
  **④ el resultado** (la función del curso, ya corregida).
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
| `openpyxl` y `rdata` | Leer bases en Excel (`.xlsx`) y en R (`.RData`) | `go.cargar_incidentes()` y `go.agregar_encuesta_por_canton()` las usan por dentro |
""")
py("""
import warnings                       # para ocultar los avisos técnicos de Python

import folium                         # mapas web (lo usamos para el selector de capas)
import geopandas as gpd               # tablas con geometría (GeoDataFrame)
import matplotlib.pyplot as plt       # dibujos estáticos
import numpy as np                    # cálculos con números (lo usamos para armar los hexágonos)
import pandas as pd                   # tablas sin geometría
import requests                       # conectarse a servicios de internet (OpenStreetMap en vivo)
from IPython.display import display   # mostrar una tabla en medio de una celda, no solo al final
from shapely import LineString, Point, Polygon   # formas sueltas: línea, punto y polígono

import geoia                                     # el paquete del curso
from geoia import introduccion as gi             # funciones del módulo 01 (límites del INEC, medir)
from geoia import operaciones as go              # funciones de este módulo 02
from geoia.tools import HERRAMIENTAS             # las herramientas que usará el agente (módulo 05)

warnings.filterwarnings("ignore")                # "ignore" = no mostrar los avisos
# Números completos, sin notación científica: -7.85e+13 se ve como -78549370000000
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))


def ver_codigo(funcion):
    \"\"\"Muestra, con colores, el código de una función del curso tal como está en geoia/.

    funcion: la función (sin paréntesis), por ejemplo go.cargar_osm
    \"\"\"
    import inspect                               # inspect = leer el código de una función
    from IPython.display import Markdown         # Markdown = texto con formato, que toma los colores del editor
    # Entre ```python y ``` el código se pinta con los colores del tema (claro u oscuro)
    salto = chr(10)                              # chr(10) = un salto de línea
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# Diccionario nombre → herramienta, para llamarlas por su nombre: herramienta["contar_por_zona"]
herramienta = {h.name: h for h in HERRAMIENTAS}
# Los incidentes no son públicos: si falta la carpeta Data Points, paramos con un mensaje claro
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
vienen y **qué tipo de dato** es cada una (la pregunta con la que cerró el módulo 01):

| Capa | Geometría | Tipo de dato | Fuente | Función |
| --- | --- | --- | --- | --- |
| Provincias, cantones y parroquias | Polígonos | Las **zonas** donde resumimos: con un valor por zona son **datos de área** | INEC (división político administrativa) | `gi.cargar_limites(...)` |
| Subcircuitos de policía | Polígonos | Zonas, como las anteriores | SEMPLADES | `go.cargar_subcircuitos()` |
| Incidentes | Puntos | **Patrón de puntos**: varía *dónde* ocurre cada evento | Base **simulada** (Data Points, no es pública) | `go.cargar_incidentes()` |
| Colegios, hospitales, UPC y vías | Puntos y líneas | Objetos fijos y la **red** de calles: el contexto | OpenStreetMap | `go.cargar_osm(...)` |

El tercer tipo, el **geoestadístico** (algo continuo medido en estaciones, como la lluvia), llega en
el módulo 08.

### 1.1 Un dato espacial en tres pisos

Toda capa que carguemos hoy es un `GeoDataFrame`. Recordemos cómo se arma: la forma (`Point`) → la
forma con su sistema de coordenadas (`GeoSeries`) → la ficha completa con atributos (`GeoDataFrame`):
""")
py("""
# Piso 1 · la forma sola: Point(longitud, latitud). Sabe su forma, pero no en qué sistema está
forma = Point(-78.49, -0.21)
# Piso 2 · la forma con dirección: una GeoSeries es una lista de formas + su sistema (crs)
#   [forma] = lista con una sola forma · crs="EPSG:4326" = latitud y longitud en grados
con_direccion = gpd.GeoSeries([forma], crs="EPSG:4326")
# Piso 3 · la ficha completa: una tabla con atributos ("lugar") y la geometría del piso 2
ficha = gpd.GeoDataFrame({"lugar": ["Quito"]}, geometry=con_direccion)
# type(...).__name__ = el nombre del tipo de cada piso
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
# go.RUTA_SUBCIRCUITOS = la ruta del archivo: datos/publicos/Shape File/Semplades/SUBCIRCUITOS.shp
print(go.RUTA_SUBCIRCUITOS)
sub_crudo = gpd.read_file(go.RUTA_SUBCIRCUITOS)  # read_file lee shapefile, GeoPackage o GeoJSON
print(len(sub_crudo), "filas ·", len(sub_crudo.columns), "columnas · sistema: EPSG", sub_crudo.crs.to_epsg())
sub_crudo.drop(columns="geometry").head(3)       # la tabla tal como viene, sin la geometría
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
# bounds = (x mínima, y mínima, x máxima, y máxima) del primer subcircuito: son metros, no grados
print("Primer subcircuito, en metros:", [round(v) for v in sub_crudo.geometry.iloc[0].bounds])
print("Geometrías inválidas:", (~sub_crudo.is_valid).sum())   # ~ = "no": las que NO son válidas
""")
md("**③ Dónde se corrige.** Este es el código del paquete del curso que hace los arreglos: renombra, se queda con las columnas útiles, repara las geometrías y pasa a EPSG:4326.")
py("ver_codigo(go._subcircuitos)                     # el código real, en geoia/operaciones.py")
md("**④ El resultado.** La función del curso entrega la capa ya corregida:")
py("""
subcircuitos = go.cargar_subcircuitos()          # lee y corrige, con el código de arriba
print("Sistema: EPSG", subcircuitos.crs.to_epsg(), "·", len(subcircuitos.columns), "columnas")
display(subcircuitos.drop(columns="geometry").head(3))
# Los de Quito: filtramos por la columna canton y los dibujamos con un borde blanco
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
# CARPETA_DATA_POINTS = datos/publicos/Data Points · read_excel lee la primera hoja del Excel
crudo = pd.read_excel(go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx")
print(len(crudo), "incidentes ·", len(crudo.columns), "columnas")
crudo.head()                                     # así viene: una fila por incidente
""")
md("""
**② Qué está mal.** Hay tres problemas, y los vemos uno por uno.

**Problema 1 · Las coordenadas perdieron el punto decimal.** En la primera fila, la longitud dice
`-7.854937e+13`, es decir **−78 549 370 000 000**. Debería ser **−78.54937**: el punto se corrió 12
lugares. Y no siempre se corrió lo mismo: contemos cuántas cifras tiene cada coordenada antes del
punto. En el Ecuador, la longitud tiene **2** (−75 a −92) y la latitud **1** (−5 a 1,5):
""")
py("""
# Cuántas cifras antes del punto: log10 de 78 549 370 000 000 es 13,9 → floor da 13 → + 1 = 14 cifras
# abs() = sin el signo · clip(lower=1) = un valor como 0,35 cuenta como 1 cifra
cifras = pd.DataFrame({
    columna: (np.floor(np.log10(crudo[columna].abs())) + 1).clip(lower=1).value_counts().sort_index()
    for columna in ["longitud", "latitud"]
}).fillna(0).astype(int)
cifras.index = cifras.index.astype(int)          # 2.0 → 2, para que el eje se lea mejor
# Dos gráficos de barras: cuántos incidentes tienen cada número de cifras
cifras.plot.bar(subplots=True, layout=(1, 2), figsize=(13, 3.5), legend=False, color="#c0392b",
                title=["Longitud: debería tener 2 cifras", "Latitud: debería tener 1 cifra"],
                xlabel="cifras antes del punto", ylabel="incidentes")
plt.tight_layout(); plt.show()
# ¿Cuántos caen dentro del Ecuador tal como vienen? between = entre dos valores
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
# str.contains("Ã") = los nombres que traen el símbolo de una tilde rota · na=False: los vacíos no cuentan
rotos = crudo["canton"].str.contains("Ã", na=False)
print(rotos.sum(), "incidentes con el nombre del cantón roto")
crudo.loc[rotos, "canton"].value_counts().head()
""")
md("""
**Problema 3 · La zona viene por nombre, no por código, y a veces sin dato.** Para unir con los
mapas necesitamos el código DPA (`170150`), y el subcircuito muchas veces dice *S/D*:
""")
py("""
# Las combinaciones de provincia, cantón y parroquia más frecuentes, tal como están escritas
display(crudo[["Provincia", "canton", "parroquia"]].value_counts().head(3).to_frame("incidentes"))
crudo["subcircuito"].value_counts().head(3)      # el valor más frecuente es "S/D" (sin dato)
""")
md("""
**③ Dónde se corrige.** Tres funciones del paquete, una por problema. Primero, la que lee el Excel,
pone nombres claros y **repara las tildes** (problema 2):
""")
py("ver_codigo(go._leer_delitos_ecu)                 # lee el Excel y repara las tildes")
md("""
Las otras dos correcciones son más largas y las abrimos con calma en el **módulo 03**. Por ahora
basta con saber qué problema resuelve cada una:

| Corrección | Qué problema resuelve | Cómo lo hace, en general |
| --- | --- | --- |
| **Nombres → códigos** (`go.homologar_pertenencia`) | Problema 3: la zona viene por nombre | Quita tildes y pasa a mayúsculas; busca cada nombre en la tabla de parroquias del INEC y en la de subcircuitos, y le pone su código |
| **Reparar coordenadas** (`go.reparar_coordenadas`) | Problema 1: el punto decimal se corrió | Mueve el punto decimal (divide para 10, 100, 1 000…) hasta que el punto caiga dentro de la **provincia que declara** el incidente. Ejemplo: −78 549 370 000 000 ÷ 10¹² = −78.54937 |

**④ El resultado.** `go.cargar_incidentes()` hace las tres correcciones y convierte la tabla en una capa de puntos:
""")
py("""
# reparados=False = las correcciones de texto y códigos, pero sin coordenadas (una tabla)
originales = go.cargar_incidentes(reparados=False)
# Sin argumentos = además repara las coordenadas y crea un punto por incidente (un GeoDataFrame)
incidentes = go.cargar_incidentes()
# Problema 1 resuelto: la coordenada original, el estado y el punto que resultó
display(incidentes[["latitud_original", "longitud_original", "estado_coordenadas", "geometry"]].head(3))
# Problema 3 resuelto: los nombres y, al lado, sus códigos
originales[["provincia", "canton", "parroquia", "codigo_provincia", "codigo_canton",
            "codigo_parroquia", "codigo_subcircuito"]].head(3)
""")
md("**¿Cuánto mejoró la calidad de los datos?** Al inicio y al final, en una sola tabla:")
py("""
total = len(crudo)
# Al inicio: latitud Y (&) longitud dentro del rango del Ecuador (between = entre dos valores)
bien_al_inicio = crudo["latitud"].between(-5.1, 1.7) & crudo["longitud"].between(-92, -75)
# Al final: el punto reparado cae dentro de la provincia que declara el incidente
bien_al_final = incidentes["estado_coordenadas"] == "reparada"
calidad = pd.DataFrame({
    "al inicio": [bien_al_inicio.sum(), total - bien_al_inicio.sum(),   # los que no caen = el resto
                  0, 0],                                               # al inicio no había ningún código
    "al final": [bien_al_final.sum(), total - bien_al_final.sum(),
                 originales["codigo_parroquia"].notna().sum(),        # notna = tiene código
                 originales["codigo_subcircuito"].notna().sum()],
}, index=["Punto que cae en el Ecuador", "Punto que no cae (o sin coordenada)",
          "Con código de parroquia", "Con código de subcircuito"])
# Los mismos conteos como porcentaje del total de incidentes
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
# Capa 1 · los bordes de las provincias · Capa 2 · una muestra de 5 000 incidentes (random_state = misma muestra siempre)
eje = gi.cargar_limites("provincias").boundary.plot(figsize=(6, 6), color="#888888", linewidth=0.5)
incidentes.dropna(subset=["geometry"]).sample(5000, random_state=0).plot(
    ax=eje, markersize=1, color="#c0392b")
eje.set_xlim(-81.2, -75); eje.set_ylim(-5.1, 1.6)   # el Ecuador continental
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

Pidamos los colegios de ese rectángulo. Si un servidor está ocupado, probamos el siguiente; si no hay
internet, usamos la copia guardada:
""")
py("""
consulta = '[out:json][timeout:25];node["amenity"="school"](-0.215,-78.50,-0.195,-78.48);out;'
servidores = ["https://overpass-api.de/api/interpreter",               # el principal
              "https://overpass.kumi.systems/api/interpreter",         # dos copias, por si está ocupado
              "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
elementos = None
for servidor in servidores:
    try:
        # post = enviar la consulta · timeout = esperar como máximo 30 s · User-Agent = quién pregunta
        respuesta = requests.post(servidor, data={"data": consulta}, timeout=30,
                                  headers={"User-Agent": "curso-geoanalitica/1.0"})
        elementos = respuesta.json()["elements"]     # la lista de lugares que devolvió
        print("Respondió:", servidor)
        break                                        # ya tenemos respuesta: no probamos más
    except Exception:
        print("No respondió:", servidor)             # ocupado o sin internet: probamos el siguiente

if elementos is not None:
    # Cada elemento trae lat, lon y sus etiquetas ("tags"); el nombre está en tags["name"], si existe
    colegios_en_vivo = gpd.GeoDataFrame(
        {"nombre": [e.get("tags", {}).get("name", "sin nombre") for e in elementos]},
        geometry=[Point(e["lon"], e["lat"]) for e in elementos], crs=4326)
else:
    # Sin internet: los colegios guardados que caen en el mismo rectángulo (cx = recortar por coordenadas)
    colegios_en_vivo = go.cargar_osm("colegios").cx[-78.50:-78.48, -0.215:-0.195]
    print("Sin conexión: uso la copia guardada")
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
# cargar_osm(capa): lee la capa guardada ("vias", "colegios", "hospitales" o "upc")
vias, colegios, upc = (go.cargar_osm(nombre) for nombre in ["vias", "colegios", "upc"])
print(len(colegios), "colegios ·", len(upc), "UPC ·", len(vias), "tramos de vía en Quito urbano")
upc.head()                                       # así es la tabla de las UPC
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
lugares = go.cargar_osm(CAPA)
display(lugares.head())                          # primero se ve: la tabla
# crs.to_epsg() = el número EPSG del sistema · to_crs(32717) = la misma capa pasada a metros
print(f"{len(lugares)} {CAPA} · se guardan en EPSG:{lugares.crs.to_epsg()} "
      f"· para medir: EPSG:{lugares.to_crs(32717).crs.to_epsg()}")
# Quito urbano: las parroquias de Pichincha ("17") y, con query, solo la de código 170150
quito_urbano = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
# Capa 1 · el borde de Quito urbano. fillOpacity = relleno casi transparente · tooltip=False = sin cuadro al pasar el ratón
mapa = quito_urbano.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05},
                            tiles="OpenStreetMap", tooltip=False)
# Capa 2 · los lugares encima (m=mapa). tooltip = columnas que se ven al pasar el ratón · radius = tamaño del punto
lugares.explore(m=mapa, color="#c0392b", tooltip=["nombre", "tipo"], marker_kwds={"radius": 4})
""")

# ============================================================== §2
md("""
## 2. Mirar y ordenar la tabla

Ya tenemos las capas. Ahora les sumamos datos que **no son espaciales**: la población y la
encuesta. Viven en tablas sin geometría y se pegan al mapa **por código**.

### 2.1 La población por provincia

**① Cómo viene.** `Base_Delitos.RData`, de la carpeta Data Points: un archivo de R con **dos
tablas**, una para la parte urbana y otra para la rural de cada provincia:
""")
py("""
# _leer_rdata lee un archivo de R (.RData) como tablas de pandas (fíjese en CAÃAR: tildes rotas)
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

1. **Lee** las dos tablas del archivo de R.
2. **Suma** la población urbana y la rural de cada provincia (la columna `2017`).
3. **Pondera** los indicadores: la pobreza de la provincia = la de cada parte, pesada por su población.
4. **Renombra** las columnas en palabras: `prop_pobreza` → `pobreza_pct`, `tasa_desem` → `desempleo_pct`.
5. **Une** la tabla al mapa de provincias del INEC **por código** (§2.2).
6. **Avisa** en la columna `aviso` las provincias sin población en la base.
""")
md("**④ El resultado:**")
py("""
provincias = go.cargar_poblacion_provincias()    # provincias con su población 2017 (INEC)
# Sin la geometría, para leer: código, nombre, población y los indicadores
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
Un `GeoDataFrame` es una tabla de pandas: `query`, `assign` y `sort_values` funcionan igual y la
geometría viaja con cada fila:
""")
py("""
(provincias
 # query = quedarse con las filas que cumplen la condición (1_000_000 = un millón; el _ solo ayuda a leer)
 .query("poblacion > 1_000_000")
 # assign = crear una columna nueva; lambda d: ... = "con la tabla d, calcula esto"
 .assign(pobreza_redondeada=lambda d: d["pobreza_pct"].round())
 # sort_values = ordenar; ascending=False = de mayor a menor
 .sort_values("poblacion", ascending=False)
 # las columnas que queremos ver: la geometría sigue ahí
 [["codigo_provincia", "nombre_visible", "poblacion", "pobreza_redondeada", "geometry"]])
""")
md("""
### 2.2 Unir por código, con el mapa a la izquierda

Si el mapa va a la izquierda, el resultado sigue siendo un mapa; si va a la derecha, se pierde:
""")
py("""
# Una tabla sin geometría: drop(columns="geometry") quita el mapa y dejamos solo código y población
tabla_poblacion = provincias.drop(columns="geometry")[["codigo_provincia", "poblacion"]]
# merge(tabla, on=columna) = unir dos tablas por la columna que comparten
bien = gi.cargar_limites("provincias").merge(tabla_poblacion, on="codigo_provincia")   # mapa a la izquierda
mal = tabla_poblacion.merge(gi.cargar_limites("provincias"), on="codigo_provincia")    # mapa a la derecha
print("Mapa a la izquierda:", type(bien).__name__, "| mapa a la derecha:", type(mal).__name__)
""")
md("Y siempre **por código y como texto**. Si el código se lee como número, Azuay (`01`) se vuelve `1` y la unión falla:")
py("""
# Una tabla de prueba con el código como NÚMERO: Azuay (01) quedó como 1
como_numero = pd.DataFrame({"codigo_provincia": [1, 17], "dato": [10, 20]})
# try / except = intentar; si sale un error, mostrarlo con ✘ en vez de detener el cuaderno
try:
    # unir_por_codigo(capa del mapa, tabla, columna del código): exige que el código sea texto
    go.unir_por_codigo(gi.cargar_limites("provincias"), como_numero, "codigo_provincia")
except geoia.ErrorGeoIA as error:
    print("✘", error)
# Con el código como texto sí funciona. Devuelve dos cosas: la capa unida y un reporte de lo que cruzó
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
md("El código DPA es **jerárquico**: sus primeros dígitos dicen la provincia y el cantón.")
py("""
# dropna() = quitar los vacíos · iloc[0] = el primer código de parroquia que aparezca
ejemplo = incidentes["codigo_parroquia"].dropna().iloc[0]
# [:2] = los 2 primeros caracteres (provincia) · [:4] = cantón · [:6] = parroquia
print(ejemplo, "→ provincia", ejemplo[:2], "· cantón", ejemplo[:4], "· parroquia", ejemplo[:6])
""")
md("""
### 2.3 La tabla de frecuencias

Antes de mapear, contamos: ¿cuántos incidentes hay de cada tipo? (versión de clase)
""")
py("""
# value_counts() = cuántas veces aparece cada tipo de delito, de mayor a menor
# to_frame("frec_abs") = lo vuelve tabla, con esa columna: la frecuencia absoluta
frecuencias = incidentes["delito"].value_counts().to_frame("frec_abs")
# Frecuencia relativa = cada conteo ÷ el total × 100 (un porcentaje)
frecuencias["frec_rel"] = frecuencias["frec_abs"] / frecuencias["frec_abs"].sum() * 100
# Relativa acumulada: cumsum() va sumando fila por fila (la última llega a 100)
frecuencias["frec_rel_acum"] = frecuencias["frec_rel"].cumsum()
frecuencias.head(8)                               # los 8 tipos más frecuentes
""")
md("""
### 2.4 La encuesta del INEC por cantón

**① Cómo viene.** `Data_Sociodemografica.RData`: la encuesta sociodemográfica del INEC, con **una
fila por persona**. Por eso **nunca mostramos sus filas**: solo sus columnas y conteos.
""")
py("""
encuesta_cruda = go._leer_rdata(go.CARPETA_DATA_POINTS / "Data_Sociodemografica.RData")["x"]
print(len(encuesta_cruda), "personas ·", len(encuesta_cruda.columns), "columnas")
# Las columnas y su tipo de dato (sin mostrar ninguna persona)
pd.DataFrame({"tipo de dato": encuesta_cruda.dtypes.astype(str)}).T
""")
md("""
**② Qué está mal** (o no nos sirve así). Miremos el nivel de educación:
""")
py("""
# value_counts(dropna=False) = cuántas personas en cada nivel, incluidos los vacíos
niveles = encuesta_cruda["NivelEducacion"].value_counts(dropna=False)
niveles.index = [f'"{n}"' for n in niveles.index]  # entre comillas, para ver los espacios y los vacíos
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
md("**④ El resultado**, ya unido al mapa de cantones por código:")
py("""
# La encuesta ya resumida por cantón y unida al mapa de cantones por código
encuesta = go.agregar_encuesta_por_canton()
# attrs["reporte"] = el reporte de la unión: qué cantones de la encuesta no encontraron su pareja
print("Cantones de la encuesta sin pareja en el mapa:", encuesta.attrs["reporte"]["sin_pareja"])
print("Cantones sin ningún encuestado:", encuesta["encuestados"].isna().sum(), "de", len(encuesta))
# dropna(subset=[...]) = quitar los cantones sin encuestados · sort_values = los de más encuestados primero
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
# Los cantones de la provincia elegida (el código es texto, por eso "17" y no 17)
cantones = encuesta[encuesta["codigo_provincia"] == PROVINCIA]
print(f"{len(cantones)} cantones · sin datos de la encuesta: {cantones['encuestados'].isna().sum()}")
cantones = cantones.dropna(subset=["encuestados"])       # solo los que tienen encuestados
# Primero se ve: la tabla, de más a menos encuestados
display(cantones[["nombre_visible", "encuestados", *VARIABLES]]
        .sort_values("encuestados", ascending=False))
# Una capa por variable, todas en el mismo mapa (m=mapa)
mapa = None
for variable in VARIABLES:
    mapa = cantones.explore(
        m=mapa, column=variable,                  # la columna que da el color
        name=variable,                            # el nombre en el selector de capas
        show=(variable == VARIABLES[0]),          # al abrir, solo se ve la primera
        cmap="YlGnBu",                            # de amarillo (poco) a azul (mucho)
        legend=True, legend_kwds={"caption": variable},          # barra de colores con su nombre
        tooltip=["nombre_visible", "encuestados", *VARIABLES],   # lo que sale al pasar el ratón
        tiles="OpenStreetMap")
folium.LayerControl(collapsed=False).add_to(mapa)    # el selector de capas, siempre abierto
mapa
""")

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
    \"\"\"Tasa por cada 100 000 habitantes (versión de clase).

    casos: cuántos incidentes hubo · poblacion: cuántas personas viven en la zona
    por: por cada cuántos habitantes se expresa (100 000 es lo usual)
    \"\"\"
    return round(casos / poblacion * por, 2)     # round(..., 2) = con 2 decimales

print("Cantón grande :", calcular_tasa_clase(1_000, 2_000_000))
print("Cantón pequeño:", calcular_tasa_clase(60, 40_000))
""")
md("Ahora con los datos, **a mano**, en tres pasos: contar por el código que declara cada incidente, unir al mapa con la población y dividir.")
py("""
# Paso 1 · contar: groupby agrupa por código de provincia y size() cuenta las filas de cada grupo
conteo = incidentes.groupby("codigo_provincia").size().rename("incidentes").reset_index()
# Paso 2 · unir al mapa (a la izquierda), primero el conteo y después la población
tasa_a_mano = (gi.cargar_limites("provincias")
               .merge(conteo, on="codigo_provincia", how="left")
               .merge(tabla_poblacion, on="codigo_provincia", how="left"))
# Paso 3 · dividir: la tasa por 100 000 habitantes, con la función de clase
tasa_a_mano["tasa"] = calcular_tasa_clase(tasa_a_mano["incidentes"], tasa_a_mano["poblacion"])
tasa_a_mano.drop(columns="geometry").sort_values("tasa", ascending=False).head(5)
""")
md("""
Lo mismo, con la función del curso. Debe dar las mismas tasas (se comprueba en §7):
""")
py("""
# contar_por_zona(nivel): cuenta por pertenencia declarada, une la población y calcula la tasa
conteo_provincias = go.contar_por_zona("provincias")
# Sin la geometría, ordenada por tasa de mayor a menor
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
# explore(column=..., scheme=..., k=...): column = qué pintar · scheme = cómo cortar · k = cuántos colores
conteo_provincias.explore(column="tasa", scheme="quantiles", k=5, cmap="YlOrRd",
                          tooltip=["nombre_visible", "tasa"], tiles="OpenStreetMap")
""")
md("La función del curso hace lo mismo y agrega la leyenda con el corte usado, el rótulo *simulado* y, si se pide, el nombre de cada zona escrito en el mapa:")
py("""
# "equalinterval" = tramos del mismo ancho
go.mapa_coropletico(conteo_provincias, 'tasa', corte='equalinterval')""")
py("""
# "naturalbreaks" = grupos lo más parecidos por dentro · etiquetas = escribe el nombre de cada zona
go.mapa_coropletico(conteo_provincias, 'tasa', corte='naturalbreaks', etiquetas='nombre_visible')""")
md("""
### 3.3 Juntar zonas: sumar, nunca promediar

Otro nivel de agregación: provincias → regiones. Al juntarlas se **suman** incidentes y población, y la tasa se recalcula. La
última columna muestra el error de promediar las tasas:
""")
py("""
# Solo las provincias con población en la base (dropna); copy() = una copia para modificarla
con_poblacion = conteo_provincias.dropna(subset=["poblacion"]).copy()
# map(diccionario) = a cada código de provincia le pone su región (Costa, Sierra, Amazonía o Insular)
con_poblacion["region"] = con_poblacion["codigo_provincia"].map(go.REGION_POR_PROVINCIA)
# ✔ disolver_por(capa, columna que agrupa, columnas a SUMAR): junta las zonas y recalcula la tasa
regiones = go.disolver_por(con_poblacion, "region", ["incidentes", "poblacion"])
# ✘ El error para comparar: el promedio simple de las tasas de cada región
promedio_mal = con_poblacion.groupby("region")["tasa"].mean().round(2).rename("promedio_de_tasas")
regiones.drop(columns="geometry").merge(promedio_mal, on="region")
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
""")
py("""
# El ejemplo de la presentación: un diccionario con "poligono", "linea" y "puntos" (4 Point)
e = go.ejemplo_relaciones()
fig, ax = plt.subplots(figsize=(5, 5))           # un lienzo de 5 × 5 pulgadas
# Capa 1 · el polígono (relleno celeste, borde azul) · Capa 2 · la línea en rojo
gpd.GeoSeries([e["poligono"]]).plot(ax=ax, color="#dde8f3", edgecolor="#2c5d8a")
gpd.GeoSeries([e["linea"]]).plot(ax=ax, color="#c0392b")
# Capa 3 · los 4 puntos, numerados. enumerate(..., start=1) los cuenta desde 1
for i, p in enumerate(e["puntos"], start=1):
    # "ko" = punto (o) negro (k) · annotate escribe el número un poco a la derecha y arriba
    ax.plot(p.x, p.y, "ko"); ax.annotate(str(i), (p.x + 0.05, p.y + 0.05))
plt.show()
# relaciones_espaciales(punto, polígono) responde intersecta, disjunto, dentro_de y toca con True/False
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
""")
py("""
# Las parroquias del cantón Quito (código 1701), con otro nombre para su código
parroquias_quito = gi.cargar_limites("parroquias").query("codigo_canton == '1701'")
molde = parroquias_quito[["codigo_parroquia", "geometry"]].rename(
    columns={"codigo_parroquia": "parroquia_donde_cae"})
# Solo los incidentes con su punto reparado (sin punto no se puede preguntar dónde cae)
con_punto = incidentes[incidentes["estado_coordenadas"] == "reparada"]
# sjoin(puntos, polígonos, predicate="within") = a cada punto le pega el polígono que lo contiene
unidos = gpd.sjoin(con_punto, molde, predicate="within")
# Lado a lado: la parroquia que declara el registro y la parroquia donde cae su punto
unidos[["parroquia", "codigo_parroquia", "parroquia_donde_cae"]].head()
""")
md("La función del curso cuenta de las dos formas en cada parroquia y dice cuántas coinciden:")
py("""
# comparar_conteos(cantón): en cada parroquia del cantón 1701 (Quito) cuenta de dos formas:
#   por la parroquia que declara el registro y por la parroquia donde cae su punto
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
ubicación. Si la unión espacial funciona, los dos mapas deben contar la misma historia:
""")
py("""
# El mapa a la izquierda: las parroquias de Quito con los dos conteos, unidas por código
dos_conteos = parroquias_quito.merge(comparacion, on="codigo_parroquia")
fig, ejes = plt.subplots(1, 2, figsize=(12, 7))  # dos mapas, uno al lado del otro
for eje, columna, titulo in zip(ejes, ["por_pertenencia", "por_ubicacion"],
                                ["Por la parroquia que declara", "Por la parroquia donde cae el punto"]):
    # Los mismos cortes en los dos (cuantiles, 5 colores) para poder compararlos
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

Primero escribimos la función **en clase**. Trabaja en metros (EPSG:32717), como todo lo que mide.
""")
py("""
def malla_hexagonos(zona, lado_m):
    \"\"\"Hexágonos iguales, de lado `lado_m` metros, que cubren la zona (versión de clase).

    zona: capa de polígonos a cubrir · lado_m: el lado de cada hexágono, en metros
    \"\"\"
    zona_m = zona.to_crs(32717)                      # a metros, para que el lado sea en metros
    xmin, ymin, xmax, ymax = zona_m.total_bounds     # el rectángulo que encierra la zona
    alto = np.sqrt(3) * lado_m                       # alto de un hexágono
    angulos = np.radians(range(0, 360, 60))          # sus seis vértices: cada 60 grados
    hexagonos = []
    # Columna por columna, de izquierda a derecha: cada una avanza 1,5 lados
    for columna, x in enumerate(np.arange(xmin, xmax + 2 * lado_m, 1.5 * lado_m)):
        desfase = alto / 2 if columna % 2 else 0     # las columnas impares bajan medio hexágono
        # Fila por fila, de abajo hacia arriba: cada una sube un alto
        for y in np.arange(ymin - alto, ymax + alto, alto):
            # Los 6 vértices alrededor del centro (x, y + desfase): coseno da la x, seno da la y
            hexagonos.append(Polygon([(x + lado_m * np.cos(a), y + desfase + lado_m * np.sin(a))
                                      for a in angulos]))
    malla = gpd.GeoDataFrame(geometry=hexagonos, crs=32717)
    # Solo los hexágonos que tocan la zona; reset_index numera de nuevo desde 0
    return malla[malla.intersects(zona_m.union_all())].reset_index(drop=True)
""")
md("Quito urbano: los subcircuitos cuyo centro cae en la parroquia urbana Quito (INEC 170150) y los incidentes que caen en ellos.")
py("""
# La parroquia urbana de Quito (código 170150), de los límites del INEC
parroquia_urbana = gi.cargar_limites("parroquias").query("codigo_parroquia == '170150'")
# representative_point() = un punto que siempre cae dentro de cada subcircuito (su "centro")
centros = subcircuitos.representative_point()
# Los subcircuitos cuyo centro está dentro de la parroquia urbana; to_crs(32717) = a metros
urbanos = subcircuitos[centros.within(parroquia_urbana.union_all())].to_crs(32717)

# Los incidentes con coordenada reparada, en metros
puntos_quito = incidentes[incidentes["estado_coordenadas"] == "reparada"].to_crs(32717)
# sjoin = unión espacial: a cada punto le pega el subcircuito donde cae (predicate="within" = dentro de)
puntos_quito = gpd.sjoin(puntos_quito, urbanos[["subcircuito", "geometry"]], predicate="within")
print(len(urbanos), "subcircuitos urbanos ·", len(puntos_quito), "incidentes")
""")
md("Contamos los mismos incidentes de tres formas: por subcircuito, en hexágonos de 1 km de lado y en hexágonos de 500 m.")
py("""
def contar_en(zonas, puntos):
    \"\"\"Cuántos puntos caen en cada zona (las zonas sin puntos quedan en 0).

    zonas: capa de polígonos · puntos: capa de puntos, en el mismo sistema que las zonas
    \"\"\"
    # sjoin pega a cada punto el índice de su zona ("index_right"); groupby + size cuenta por zona
    conteo = gpd.sjoin(puntos[["geometry"]], zonas, predicate="within").groupby("index_right").size()
    # reindex: pone el conteo en cada zona; fill_value=0 para las zonas sin ningún punto
    return zonas.assign(incidentes=conteo.reindex(zonas.index, fill_value=0))

# Las tres formas de dividir Quito urbano, con su conteo
formas = {
    "Subcircuitos": contar_en(urbanos[["geometry"]], puntos_quito),
    "Hexágonos de 1 km": contar_en(malla_hexagonos(urbanos, 1000), puntos_quito),
    "Hexágonos de 500 m": contar_en(malla_hexagonos(urbanos, 500), puntos_quito),
}
# Una fila por forma: cuántas zonas, de qué tamaño (área en m² ÷ 1e6 = km²) y el conteo más alto
pd.DataFrame({
    nombre: {"zonas": len(z),
             "área de cada zona (km²)": f"{z.area.min() / 1e6:.2f} a {z.area.max() / 1e6:.2f}",
             "la zona con más incidentes": z["incidentes"].max()}
    for nombre, z in formas.items()
}).T
""")
py("""
fig, ejes = plt.subplots(1, 3, figsize=(15, 6))  # tres mapas en fila
for eje, (nombre, z) in zip(ejes, formas.items()):
    # column = la columna a pintar · cmap="YlOrRd" = de amarillo a rojo
    # scheme="quantiles", k=5 = 5 colores con el mismo número de zonas cada uno
    z.plot(ax=eje, column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5,
           edgecolor="white", linewidth=0.2)
    # idxmax() = la zona con más incidentes; .boundary = solo su borde, en negro y grueso
    z.loc[[z["incidentes"].idxmax()]].boundary.plot(ax=eje, color="black", linewidth=2)
    eje.set_title(nombre)
    eje.set_axis_off()                           # sin ejes de coordenadas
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
puntos = puntos_quito[puntos_quito["delito"] == DELITO]      # solo el tipo de delito elegido
malla = contar_en(malla_hexagonos(urbanos, LADO_M), puntos)  # la malla con su conteo
# (== 0).mean() = proporción de hexágonos vacíos; :.0% = como porcentaje sin decimales
print(f"{len(malla)} hexágonos · {(malla['incidentes'] == 0).mean():.0%} sin incidentes · "
      f"el que más tiene: {malla['incidentes'].max()}")
# Solo los hexágonos con algún incidente, de vuelta a latitud y longitud (4326) para el mapa web
malla[malla["incidentes"] > 0].to_crs(4326).explore(
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5, tiles="CartoDB positron")
""")

md("""
### 4.4 Sin zonas: puntos, grupos y calor

Y si no queremos ninguna zona, los puntos se dibujan tal cual. Tres mapas para el mismo patrón de
puntos, en Iñaquito:
""")
py("""
# Todos los incidentes de Iñaquito
inaquito_todos = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)]
# Mapa de puntos: cada incidente en su lugar, con un color por tipo de delito (solo dos tipos)
go.mapa_de_puntos(inaquito_todos[inaquito_todos["delito"].isin(["ROBO A PERSONAS", "HURTO"])])
""")
py("""
# Mapa de grupos: al alejarse, los puntos cercanos se juntan en un círculo con su número
go.mapa_de_grupos(inaquito_todos)""")
py("""
# Mapa de calor de todo el cantón Quito (código 1701): mancha más intensa donde hay más incidentes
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
print("Tipos de delito:", ", ".join(go.tipos_de_delito()))   # las opciones de TIPO_DELITO
# mapa_incidentes(provincia, tipo de delito, tipo de mapa, corte): la misma función que usa el agente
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

**A mano**, con `gpd.sjoin_nearest`, siempre **en metros**:
""")
py("""
# Los incidentes del subcircuito Iñaquito (na=False: los vacíos cuentan como "no") con punto reparado
inaquito = incidentes[incidentes["subcircuito"].str.startswith("IÑAQUITO", na=False)
                      & (incidentes["estado_coordenadas"] == "reparada")]
# sjoin_nearest(puntos, lugares): a cada punto le pega su lugar más cercano
#   to_crs(32717) = las dos capas en metros · distance_col = columna nueva con la distancia
cercano_a_mano = gpd.sjoin_nearest(inaquito.to_crs(32717), upc[["nombre", "geometry"]].to_crs(32717),
                                   distance_col="distancia_m")
print(len(cercano_a_mano), "incidentes de Iñaquito · distancia promedio a su UPC:",
      round(cercano_a_mano["distancia_m"].mean()), "m")
cercano_a_mano[["delito", "nombre", "distancia_m"]].head()
""")
md("Con la función del curso:")
py("""
# mas_cercano(puntos, lugares): lo mismo, y devuelve la capa en latitud y longitud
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
# Los incidentes del subcircuito Y (&) con la coordenada reparada
zona = incidentes[incidentes["subcircuito"].str.startswith(SUBCIRCUITO, na=False)
                  & (incidentes["estado_coordenadas"] == "reparada")]
lugares = go.cargar_osm(LUGAR)
# Tercer argumento: la columna que identifica cada lugar (osm_id, porque muchos no tienen nombre)
cerca = go.mas_cercano(zona, lugares, "osm_id")
# :.0f = sin decimales
print(f"{len(cerca)} incidentes · distancia promedio a {LUGAR}: {cerca['distancia_m'].mean():.0f} m "
      f"· la más lejana: {cerca['distancia_m'].max():.0f} m")
# Para dibujar: osm_id → punto de cada lugar
destino = lugares.set_index("osm_id").geometry
# Una línea por incidente: desde su punto hasta su lugar más cercano (zip recorre las dos columnas a la vez)
lineas = gpd.GeoDataFrame(
    {"distancia_m": cerca["distancia_m"].to_numpy()},
    geometry=[LineString([punto, destino[lugar]])
              for punto, lugar in zip(cerca.geometry, cerca["lugar_mas_cercano"])],
    crs=4326,
)
# Capa 1 · las líneas, coloreadas por distancia. cmap="viridis_r" = amarillo (cerca) a morado (lejos)
mapa = lineas.explore(column="distancia_m", cmap="viridis_r", tiles="OpenStreetMap")
# Capa 2 · solo los lugares que fueron "el más cercano" de algún incidente (isin = está en la lista)
lugares[lugares["osm_id"].isin(cerca["lugar_mas_cercano"])].explore(
    m=mapa, color="black", marker_kwds={"radius": 6}, tooltip=["nombre"])
""")
md("""
### 5.2 El buffer, siempre en metros

Con latitud y longitud, un buffer "de 300" mide 300 *grados*: casi el planeta entero. **A mano**,
el arreglo es pasar a metros, dibujar el radio y volver:
""")
py("""
# ✘ El error: buffer(300) sobre latitud y longitud dibuja 300 GRADOS alrededor del punto
con_lat_lon = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326).buffer(300)
# total_bounds = [xmin, ymin, xmax, ymax]; xmax − xmin = el ancho del "buffer"
print("Buffer 'de 300' con latitud y longitud → ancho:",
      round(con_lat_lon.total_bounds[2] - con_lat_lon.total_bounds[0]), "unidades: ¡el planeta!")
# ✔ A mano: a metros (32717) → buffer de 300 m → de vuelta a latitud y longitud (4326)
a_mano = gpd.GeoSeries([Point(-78.49, -0.21)], crs=4326).to_crs(32717).buffer(300).to_crs(4326)
# ✔ Con la función del curso: zona_de_influencia(geometría, metros) hace esos tres pasos
en_metros = go.zona_de_influencia(Point(-78.49, -0.21), 300)
gi.medir_area(en_metros)                         # el área del módulo 01: unos 0,28 km² (π × 300²)
""")
md("### 5.3 ¿Cuántos incidentes simulados ocurren a menos de 300 m de un colegio en Quito urbano?")
py("""
# contar_cerca_de(lugar, metros): dibuja los radios y cuenta los incidentes que caen dentro
# Devuelve un diccionario: "incidentes_unicos", "lugares", "por_lugar" (tabla) y "zona" (los radios)
cerca = go.contar_cerca_de("colegios", 300)
print(cerca["incidentes_unicos"], "incidentes únicos cerca de", cerca["lugares"], "colegios")
cerca["por_lugar"].head()                        # los colegios con más incidentes cerca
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
md("### 5.4 Intersección y recorte")
py("""
# Quito urbano (parroquia 170150) y un radio de 300 m alrededor de cada colegio
parroquia = gi.filtrar_provincias("17", "parroquias").query("codigo_parroquia == '170150'")
radios = go.zona_de_influencia(colegios, 300)
# interseccion(capa a, capa b) = los pedazos que comparten: la parroquia dentro de cada radio
parte = go.interseccion(parroquia[["codigo_parroquia", "geometry"]], radios[["nombre", "geometry"]])
print("Pedazos de Quito urbano a menos de 300 m de un colegio:", len(parte))
# recortar(capa, molde) = cortar las vías con la forma de un radio de 500 m alrededor de la EPN
vias_cerca = go.recortar(vias, go.zona_de_influencia(Point(-78.488945, -0.208713), 500))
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
# Un conteo por cada distancia
resultados = [go.contar_cerca_de(LUGAR, metros) for metros in DISTANCIAS]
tabla = pd.DataFrame({"metros": DISTANCIAS,
                      "incidentes": [r["incidentes_unicos"] for r in resultados]})
print(tabla.to_string(index=False))              # la tabla sin el número de fila
mapa = None                                      # el primer explore crea el mapa
# reversed = del radio más grande al más pequeño, para que el pequeño quede encima
for resultado, color in zip(reversed(resultados), ["#fde725", "#21918c", "#440154"]):
    mapa = resultado["zona"].explore(m=mapa, color=color, style_kwds={"fillOpacity": 0.35},
                                     tiles="OpenStreetMap", tooltip=False)
mapa
""")

md("""
### 5.5 Todo junto: un mapa con capas que se prenden y apagan

Cada operación dejó una capa. Juntas responden el hilo: dónde se concentran los incidentes
(hexágonos, §4.3), dónde están las UPC, qué cubren a 500 m (buffer + disolver) y qué queda fuera
(relación *dentro de*). Use el selector de la esquina para prender y apagar cada capa.
""")
py("""
# Capa 1 · los hexágonos de 500 m con su conteo (§4.3), de vuelta a latitud y longitud
hexagonos = formas["Hexágonos de 500 m"].to_crs(4326)
mapa = hexagonos[hexagonos["incidentes"] > 0].explore(
    column="incidentes", cmap="YlOrRd", scheme="quantiles", k=5, name="Incidentes por hexágono",
    tiles="CartoDB positron", style_kwds={"fillOpacity": 0.6})
# Capa 2 · lo que cubren las UPC: un radio de 500 m por UPC, juntados en una sola mancha (dissolve)
cobertura = go.zona_de_influencia(upc, 500)[["geometry"]].dissolve()
cobertura.explore(m=mapa, color="#2c5d8a", style_kwds={"fillOpacity": 0.15},
                  name="A 500 m de una UPC")
# Capa 3 · las UPC
upc.explore(m=mapa, color="black", marker_kwds={"radius": 4}, tooltip=["nombre"], name="UPC")
# Capa 4 · los incidentes de Quito urbano que quedan FUERA de los 500 m (~ = "no")
en_grados = puntos_quito[["delito", "geometry"]].to_crs(4326)
fuera = en_grados[~en_grados.within(cobertura.union_all())]
print(f"{len(fuera)} de {len(en_grados)} incidentes ({len(fuera) / len(en_grados):.0%}) "
      "quedan a más de 500 m de una UPC")
# Una muestra fija de 2 000, para que el mapa no se ponga lento
fuera.sample(min(2000, len(fuera)), random_state=0).explore(
    m=mapa, color="#c0392b", marker_kwds={"radius": 2}, tooltip=["delito"],
    name="Incidentes fuera (muestra)")
folium.LayerControl(collapsed=False).add_to(mapa)   # el selector de capas
mapa
""")
agente("Muéstrame el mapa de calor de Pichincha",
       """# Esta herramienta devuelve dos cosas: un texto para el agente y el mapa para el tablero.
# Argumentos que elige el agente: la provincia y el tipo de mapa
mensaje = herramienta["mostrar_mapa_incidentes"].invoke(
    {"type": "tool_call", "id": "2", "name": "mostrar_mapa_incidentes",
     "args": {"provincia": "Pichincha", "tipo_mapa": "calor"}})
print(mensaje.content)                           # el texto que lee el agente
mensaje.artifact                                 # el mapa que va al tablero""")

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
py('upc = go.cargar_osm("upc")                      # las UPC de Quito urbano (OpenStreetMap)\n'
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

Todo lo que hicimos a mano en clase debe dar lo mismo que la función del curso.
""")
py("""
# Las tasas por provincia: a mano (§3.1) y con la función del curso, una al lado de la otra por código
tasas = pd.concat([tasa_a_mano.set_index("codigo_provincia")["tasa"].rename("a_mano"),
                   conteo_provincias.set_index("codigo_provincia")["tasa"].rename("oficial")],
                  axis=1).dropna()
# El UPC más cercano de Iñaquito: a mano (§5.1) y con la función del curso
distancias_oficiales = go.mas_cercano(inaquito, upc)["distancia_m"]
# Cada línea compara lo de clase con lo oficial: True = dan lo mismo
comprobaciones = {
    "tasa del ejemplo": calcular_tasa_clase(60, 40_000) == go.calcular_tasa(60, 40_000),
    "tasas por provincia": bool(np.allclose(tasas["a_mano"], tasas["oficial"])),
    # tolist() = la columna como lista, para comparar valor por valor
    "frecuencias": frecuencias["frec_abs"].tolist()
        == go.tabla_frecuencias(incidentes, "delito")["frecuencia_absoluta"].tolist(),
    # unir_por_codigo devuelve (capa, reporte): [0] = la capa
    "unión por código": bien["poblacion"].sum() == go.unir_por_codigo(
        gi.cargar_limites("provincias"), tabla_poblacion, "codigo_provincia")[0]["poblacion"].sum(),
    # Distancia promedio: menos de medio metro de diferencia (la oficial redondea cada distancia a 0,1 m)
    "UPC más cercana": abs(cercano_a_mano["distancia_m"].mean() - distancias_oficiales.mean()) < 0.5,
    # El círculo es un polígono de muchos lados; la oficial usa más lados: diferencia menor al 0,5 %
    "buffer de 300 m": abs(a_mano.to_crs(32717).area.iloc[0] / en_metros.to_crs(32717).area.iloc[0]
                           - 1) < 0.005,
}
for nombre, igual in comprobaciones.items():
    assert igual, nombre                         # si alguna da False, el cuaderno se detiene aquí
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
