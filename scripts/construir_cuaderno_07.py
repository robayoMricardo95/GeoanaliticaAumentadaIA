"""Genera notebooks/07_estadistica.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_07.py .
    python scripts/construir_cuaderno_07.py . soluciones

- Sencillez ante todo (constitución v5.0.0, regla 24): las definiciones están en la presentación;
  aquí va el cómo. Lectura del autor: 25 a 30 minutos.
- 🔍 Primero con poquitos (regla 24.6): siete zonas A–G para la matriz de pesos, Moran a mano y
  LISA; diez puntos para HDBSCAN. 📦 Después las 1 021 parroquias con la función del curso.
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
# Módulo 07 · Estadística espacial

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 07. Las definiciones (qué es la autocorrelación, la
matriz de pesos, el I de Moran, LISA, Getis-Ord y HDBSCAN, cuándo se usan, sus límites y cómo se
leen) están en la presentación; aquí está **cómo se hace**. Cada lámina dice a qué sección venir
(📓 **Cuaderno §N**).

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Autocorrelación y escala | ✏️ Cambie el patrón |
| 2 | ¿Quién es mi vecino? La matriz de pesos | — |
| 3 | El I de Moran: ¿los vecinos se parecen? | ✏️ Moran de su delito |
| 4 | Zonas calientes: LISA y Getis-Ord | ✏️ Las zonas calientes de su delito |
| 5 | Grupos de puntos con HDBSCAN | ✏️ Cambie el tamaño mínimo |
| 6 | El Ecuador real: emergencias del ECU 911 | — |
| 7 | El agente y el tablero | — |
| 8 | Taller: ¿se agrupan los delitos de verdad? | 🧩 Taller con revisión automática |

**Cómo leer este cuaderno:** cada método empieza con un ejemplo pequeño (🔍): **siete zonas, de la
A a la G**, que se pueden mirar enteras, o diez puntos. Después, la función del curso con las
1 021 parroquias (📦). Cómo leer cada resultado va en los comentarios del código (`# …`).

**Los datos:** incidentes **simulados** (módulo 02) con la población del **Censo 2022** por
parroquia, para aprender sin riesgos; y datos **reales**: la densidad de Quito y, en el §6, las
emergencias que atendió el **ECU 911** en 2022 (datos abiertos). Nada se descarga en clase.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

| Librería | Para qué sirve hoy |
| --- | --- |
| `libpysal` | La matriz de pesos: quién es vecino de quién (§2) |
| `esda` | Las pruebas: I de Moran, LISA y Getis-Ord (§3–§4) |
| `scikit-learn` (`HDBSCAN`) | Agrupar puntos por densidad (§5) |
| `geoia.estadistica` (`ge`) | Las funciones del curso: lo mismo, con las 1 021 parroquias |
""")
py("""
import warnings
warnings.filterwarnings("ignore")                                   # sin avisos técnicos

import esda
import geopandas as gpd
import libpysal
import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import display
from shapely.geometry import box

from geoia import estadistica as ge
from geoia import operaciones as go
from geoia.tools import HERRAMIENTAS_ESTADISTICA

pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))


def ver_codigo(funcion):
    \"\"\"Muestra, con colores, el código de una función del curso.\"\"\"
    import inspect
    from IPython.display import Markdown
    return Markdown("```python\\n" + inspect.getsource(funcion) + "\\n```")


# Los incidentes simulados vienen en Data Points (no es pública): sin ella no se puede seguir
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
""")

# ============================================================== §1
md("""
## 1. Autocorrelación y escala

### 1.1 Tres patrones en una malla

Una malla de 10 × 10 celdas (no es un lugar real) con los tres patrones de la presentación. Para
cada uno, su I de Moran (se explica en §3: positivo si se agrupan, negativo si alternan, cerca de 0
si es azar):
""")
py("""
patrones = {patron: ge.malla_ejemplo(patron) for patron in ("agrupado", "ajedrez", "azar")}
pd.DataFrame([{"patrón": nombre, "I de Moran": ge.moran_global(malla, "valor", "torre")["I"]}
              for nombre, malla in patrones.items()])

# agrupado → 0,90: cada celda se parece a sus vecinas
# ajedrez  → −1: cada celda es lo contrario de sus vecinas (el mínimo posible)
# azar     → casi 0: los vecinos no dicen nada
""")
oculto("las tres mallas, una al lado de la otra", """
figura, ejes = plt.subplots(1, 3, figsize=(12, 4))
for eje, (nombre, malla) in zip(ejes, patrones.items()):
    malla.plot(column="valor", cmap="RdYlBu_r", ax=eje)
    eje.set_title(nombre)
    eje.set_axis_off()
""")
md("""
### 1.2 La escala: la densidad de Quito por sector y por zona

El mismo dato real (Censo 2022) con zonas chicas (4 758 sectores) y más grandes (504 zonas):
""")
py("""
pd.DataFrame([{"escala": nivel, "zonas": len(datos := ge.densidad_quito(nivel)),
               "I de Moran": ge.moran_global(datos, "densidad")["I"]}
              for nivel in ("sector", "zona")])

# sector → 0,50 · zona → 0,45: al juntar sectores se promedian vecinos distintos. El número depende
# de la escala: se elige y se dice
""")
py("""
ge.densidad_quito("zona").explore(column="densidad", scheme="quantiles", k=5, cmap="YlOrRd",
                                  tooltip=["codigo_zona", "poblacion", "densidad"])
""")
manos_a_la_obra("cambie el patrón", """
**Objetivo:** ver cómo responde el I de Moran al patrón y al tamaño de la malla.

1. Ejecute la celda tal como está.
2. Cambie `PATRON` y `LADO`.

**Qué debería ver:** "agrupado" siempre positivo, "ajedrez" siempre −1 y "azar" cerca de 0.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PATRON = "agrupado"   # "agrupado", "ajedrez" o "azar"
LADO = 10             # de 2 a 50

# --- de aquí para abajo no hace falta cambiar nada ---
print(ge.moran_global(ge.malla_ejemplo(PATRON, LADO), "valor", "torre")["interpretacion"])
""")

# ============================================================== §2
md("""
## 2. ¿Quién es mi vecino? La matriz de pesos

### 2.1 Torre, alfil y reina en una malla de 3 × 3

Cuántos vecinos tiene la celda del centro (4) y la de una esquina (0) con cada criterio:
""")
py("""
malla = ge.malla_ejemplo(lado=3)
pd.DataFrame([{"criterio": c, "vecinos del centro": w.cardinalities[4],
               "vecinos de la esquina": w.cardinalities[0]}
              for c in ("torre", "alfil", "reina")
              for w, _ in [ge.pesos_espaciales(malla, c, tolerancia_m=0)]])

# torre → comparten un lado: el centro tiene 4, la esquina 2
# alfil → solo una esquina: el centro 4 (las diagonales), la esquina 1
# reina → lado o esquina: torre + alfil = 8 y 3
""")
md("""
### 2.2 🔍 Siete zonas: la matriz de pesos entera

Siete zonas cuadradas, de la A a la G, cada una con su **tasa**. Son tan pocas que la matriz de pesos
se puede ver completa. Las armamos y las dibujamos:
""")
py("""
siete = gpd.GeoDataFrame(
    {"zona": list("ABCDEFG"), "tasa": [10, 12, 30, 8, 26, 28, 35]},
    geometry=[box(0, 1, 1, 2), box(1, 1, 2, 2), box(2, 1, 3, 2),     # arriba: A B C
              box(0, 0, 1, 1), box(1, 0, 2, 1), box(2, 0, 3, 1),     # abajo:  D E F
              box(3, 1, 4, 2)]).set_index("zona")                     # G, a la derecha de C
""")
oculto("el dibujo de las siete zonas con su tasa", """
eje = siete.plot(column="tasa", cmap="YlOrRd", edgecolor="white", linewidth=3, figsize=(6, 3))
for zona, fila in siete.iterrows():
    eje.annotate(f"{zona}\\n{fila['tasa']}", fila.geometry.centroid.coords[0], ha="center", va="center")
eje.set_axis_off()
""")
md("""
**La matriz con unos y ceros** (criterio reina): un 1 si las dos zonas se tocan.
""")
py("""
reina = libpysal.weights.Queen.from_dataframe(siete, use_index=True)
unos, nombres = reina.full()
pd.DataFrame(unos, index=nombres, columns=nombres).astype(int)

# fila B → 1 en A, C, D, E y F: B toca a cinco zonas (por lado o por esquina)
# fila G → solo C y F: G está en la orilla. La matriz es simétrica: si B toca a C, C toca a B
""")
md("""
**La matriz estandarizada por filas:** cada fila suma 1. Así una zona con cinco vecinas no pesa más
que una con dos.
""")
py("""
reina.transform = "r"                   # r = por filas: cada vecina pesa 1 / número de vecinas
pesos, nombres = reina.full()
pd.DataFrame(pesos, index=nombres, columns=nombres).round(2)

# fila B → 0,2 en cada una de sus 5 vecinas · fila G → 0,5 en C y 0,5 en F
""")
md("""
### 2.3 📦 En las parroquias: la tasa y sus vecinas

La **tasa** de incidentes por 100 000 habitantes, por parroquia, como en el módulo 02. Galápagos
queda fuera: no tiene vecinas por contigüidad.
""")
ver_funcion("ge.tasa_por_parroquia")
py("""
zonas = ge.tasa_por_parroquia()
print(f"{len(zonas)} parroquias · sin unir: {zonas.attrs['sin_unir']}")
zonas.sort_values("tasa", ascending=False).head()

# tasa = incidentes ÷ población × 100 000: así se comparan parroquias grandes y chicas
# sin unir → 11 parroquias del censo que no están en la capa del INEC de 2012 (son más nuevas)
""")
md("Las vecinas de una parroquia, Cumbayá: las que **tocan** su borde (`touches`, módulo 02).")
py("""
cumbaya = zonas[zonas["codigo_parroquia"] == "170157"]
vecinas = zonas[zonas.touches(cumbaya.geometry.iloc[0])]
print(vecinas["nombre_visible"].tolist())
cumbaya.explore(m=vecinas.explore(color="#2c5d8a"), color="#c0392b")

# 4 vecinas. La matriz de pesos de las parroquias es esta pregunta para las 1 021 a la vez
""")
md("Cinco criterios de vecindad en las parroquias: cuántas vecinas en promedio y cuántas islas (sin ninguna).")
py("""
ge.comparar_criterios(zonas)[["criterio", "parametro", "vecinos_media", "vecinos_min",
                              "vecinos_max", "islas"]]

# reina estricta → Cuenca urbana y Huaquillas quedan solas: el mapa del INEC tiene rendijas. Con
#                  10 m de tolerancia solo quedan las islas de verdad (Jambelí y Puná)
# knn            → siempre 5 vecinas: nunca hay islas, aunque la quinta esté lejísimos
# distancia      → 10 km entre centros: las parroquias grandes se quedan solas
""")

# ============================================================== §3
md("""
## 3. El I de Moran: ¿los vecinos se parecen?

### 3.1 🔍 A mano, con las siete zonas

Tres pasos, como en la presentación:

1. **`z`:** cuánto se aleja la tasa de cada zona del promedio (+ arriba, − abajo).
2. **Sus vecinas:** el promedio de `z` en sus vecinas, con la matriz por filas de §2.2.
3. **El producto:** positivo si la zona se parece a sus vecinas; negativo si es distinta.

El I es la suma de los productos dividida para la suma de los `z²`.
""")
py("""
z = siete["tasa"] - siete["tasa"].mean()                                         # 1
sus_vecinas = pd.Series(libpysal.weights.lag_spatial(reina, z), index=z.index)   # 2
a_mano = pd.DataFrame({"tasa": siete["tasa"], "z": z, "sus vecinas": sus_vecinas,
                       "producto": z * sus_vecinas})                             # 3
display(a_mano.round(1))
print(f"I a mano: {a_mano['producto'].sum() / (z ** 2).sum():.2f}")

# G → alta (13,7) entre vecinas altas: producto grande y positivo. A y D → bajas entre bajas: también
# positivo. E → alta (4,7) entre vecinas bajas (−3,7): producto NEGATIVO, es distinta de su barrio
""")
md("""
**La misma cuenta con `esda`**, y la prueba: se barajan las tasas 999 veces y se cuenta cuántas veces
el azar da un I tan alto.
""")
py("""
prueba = esda.Moran(siete["tasa"], reina, permutations=999)
print(f"I = {prueba.I:.2f} · p-valor = {prueba.p_sim:.3f}")

# I = 0,41, igual que a mano · p ≈ 0,02: solo unas 20 de 1 000 barajadas se agruparon tanto
# (el p cambia un poco en cada corrida: las barajadas son al azar)
""")
md("""
### 3.2 📦 Con las 1 021 parroquias

La función del curso hace lo mismo con todas: arma la matriz (reina con 10 m de tolerancia), calcula
el I, lo prueba y lo explica en una frase.
""")
ver_funcion("ge.moran_global")
py("""
resultado = ge.moran_global()
print(resultado["interpretacion"])
resultado

# I → 0,18: positivo y débil (el máximo es 1) · esperado → lo que daría el azar (casi 0)
# p_valor → 0,001: ninguna de 999 barajadas se agrupó tanto · islas_excluidas → Jambelí y Puná
""")
md("""
### 3.3 Tasa, no conteo

La misma prueba con la tasa y con el conteo de incidentes:
""")
py("""
pd.DataFrame([{"variable": v, "I de Moran": (r := ge.moran_global(variable=v))["I"],
               "p-valor": r["p_valor"]} for v in ("tasa", "incidentes")])

# tasa → 0,18, p = 0,001: se agrupa · incidentes → casi 0: el conteo sigue a la gente (Quito y
# Guayaquil tienen miles; sus vecinas rurales, casi nada). Por eso, siempre tasas
""")
md("""
### 3.4 El diagrama de dispersión de Moran

Las columnas `z` y `sus vecinas` de §3.1, ahora para las 1 021 parroquias: cada punto es una
parroquia. La pendiente de la recta es el I.
""")
py("""
ge.diagrama_moran()
""")
manos_a_la_obra("Moran de su delito", """
**Objetivo:** probar si un tipo de delito se agrupa más que el total.

1. Ejecute la celda tal como está.
2. Cambie `DELITO` (la lista: `go.tipos_de_delito()`) y `CRITERIO`.

**Qué debería ver:** el I, el p-valor y una frase que lo explica.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
DELITO = "ROBO A PERSONAS"
CRITERIO = "reina"        # "reina", "torre", "knn" o "distancia"

# --- de aquí para abajo no hace falta cambiar nada ---
print(ge.moran_global(tipo_delito=DELITO, criterio=CRITERIO)["interpretacion"])
""")

# ============================================================== §4
md("""
## 4. Zonas calientes: LISA y Getis-Ord

### 4.1 🔍 LISA con las siete zonas

El producto de §3.1, zona por zona, con su propia prueba. El **cuadrante** dice cómo es la zona
frente a sus vecinas:
""")
py("""
local = esda.Moran_Local(siete["tasa"], reina, permutations=999, seed=1)
cuadrantes = {1: "Alto-Alto", 2: "Bajo-Alto", 3: "Bajo-Bajo", 4: "Alto-Bajo"}
pd.DataFrame({"tasa": siete["tasa"], "cuadrante": pd.Series(local.q, index=siete.index).map(cuadrantes),
              "p_valor": local.p_sim})

# C y G → Alto-Alto: el foco caliente, a la derecha · A, B y D → Bajo-Bajo: el rincón frío
# E → Alto-Bajo: alta entre vecinas bajas, el producto negativo de §3.1
# p_valor → con p < 0,05 el cuadrante no parece casualidad; F (p ≈ 0,08) quedaría gris en el mapa
""")
md("### 4.2 📦 LISA en las parroquias\n\nCuántas parroquias en cada grupo y, abajo, el mapa:")
ver_funcion("ge.lisa")
py("""
locales = ge.lisa()
locales.attrs["conteo"]

# Alto-Alto → caliente · Bajo-Bajo → fría · Alto-Bajo, Bajo-Alto → atípicas
# No significativa → el parecido (o la diferencia) podría ser casualidad
""")
py("""
ge.mapa_local(locales)
""")
md("""
**Muchas pruebas a la vez.** Se hizo una prueba por parroquia: al 5 %, unas 50 de 1 021 salen
"significativas" por puro azar. La corrección por **tasa de falsos descubrimientos** exige más:
""")
py("""
corregido = ge.lisa(corregir=True)
print(f"Sin corregir: {locales.attrs['significativas_sin_corregir']} · corregido: "
      f"{corregido.attrs['significativas_fdr']}")

# 193 sin corregir; 10 corregido: solo quedan las que resisten la duda del azar
""")
md("""
### 4.3 Getis-Ord Gi*: calientes y frías

Mira la parroquia **junto** con sus vecinas: solo marca calientes y frías, no atípicas.
""")
ver_funcion("ge.getis_ord")
py("""
getis = ge.getis_ord()
display(getis.attrs["conteo"])
ge.mapa_local(getis)
""")
manos_a_la_obra("las zonas calientes de su delito", """
**Objetivo:** encontrar dónde se concentra un tipo de delito.

1. Ejecute la celda tal como está.
2. Cambie `DELITO`, `METODO` y `CORREGIR`.

**Qué debería ver:** cuántas parroquias hay en cada grupo y las 5 calientes con la tasa más alta.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
DELITO = "ROBO A PERSONAS"
METODO = "lisa"      # "lisa" o "getis"
CORREGIR = False     # True para la corrección por falsos descubrimientos

# --- de aquí para abajo no hace falta cambiar nada ---
funcion = ge.lisa if METODO == "lisa" else ge.getis_ord
mio = funcion(tipo_delito=DELITO, corregir=CORREGIR)
print(mio.attrs["conteo"])
mio[mio["grupo"].isin(["Alto-Alto", "Caliente"])].sort_values("tasa", ascending=False).head()[
    ["nombre_visible", "canton", "incidentes", "poblacion", "tasa"]]
""")

# ============================================================== §5
md("""
## 5. Grupos de puntos con HDBSCAN

### 5.1 🔍 Diez puntos inventados

Dos montones de cuatro y dos puntos sueltos, lejos:
""")
py("""
import numpy as np
from sklearn.cluster import HDBSCAN

diez = np.array([[0, 0], [0, 1], [1, 0], [1, 1],          # un montón de 4
                 [10, 10], [10, 11], [11, 10], [11, 11],  # otro montón de 4
                 [50, 0], [0, 50]])                       # dos sueltos
print(HDBSCAN(min_cluster_size=3, copy=True).fit_predict(diez))

# [0 0 0 0 1 1 1 1 -1 -1] → grupo 0, grupo 1 y dos puntos de ruido (−1)
# min_cluster_size=3: un grupo necesita al menos 3 puntos juntos
""")
md("""
### 5.2 📦 Los incidentes de Quito urbano

Sin agregar por zonas, en metros (EPSG:32717). Los cinco grupos más grandes y, abajo, el mapa:
""")
ver_funcion("ge.clusters_puntos")
py("""
puntos = ge.clusters_puntos(tamano_minimo=100)
print(puntos.attrs)
ge.resumen_clusters(puntos).head().drop(columns="geometry")

# grupos → 38 · ruido → dos de cada tres incidentes no quedan en ningún grupo
""")
py("""
ge.mapa_clusters(puntos)
""")
manos_a_la_obra("cambie el tamaño mínimo", """
**Objetivo:** ver cómo el parámetro decide cuántos grupos hay.

1. Ejecute la celda tal como está.
2. Cambie `TAMANO_MINIMO` y `DELITO` (o `None` para todos).

**Qué debería ver:** con un tamaño mínimo menor, más grupos y menos ruido.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
TAMANO_MINIMO = 50     # de 2 a 500
DELITO = None          # o, por ejemplo, "ROBO A PERSONAS"

# --- de aquí para abajo no hace falta cambiar nada ---
mios = ge.clusters_puntos(DELITO, TAMANO_MINIMO)
print(mios.attrs)
ge.mapa_clusters(mios)
""")

# ============================================================== §6 · Ecuador real
md("""
## 6. El Ecuador real: emergencias del ECU 911

Las mismas funciones con datos **reales y abiertos**: las emergencias que coordinó el ECU 911 en
2022, contadas por parroquia (qué mide este dato y sus sesgos: en la presentación).

### 6.1 Lo que trae la base
""")
ver_funcion("ge.cargar_emergencias_ecu911")
py("""
emergencias = ge.cargar_emergencias_ecu911()
print(f"{emergencias['emergencias'].sum():,} emergencias en 2022".replace(",", " "))
pd.DataFrame([{"categoría": c, "qué incluye": d} for c, d in ge.CATEGORIAS_ECU911.items()])
""")
md("""
### 6.2 ¿Se agrupan? Moran con datos reales

Para cada categoría: la tasa por 1 000 habitantes, su I de Moran y su p-valor.
""")
py("""
filas = []
for categoria in ge.CATEGORIAS_ECU911:
    tasas = ge.tasa_ecu911(categoria)
    prueba_real = ge.moran_global(tasas, "tasa")
    filas.append({"categoría": categoria, "I": prueba_real["I"], "p_valor": prueba_real["p_valor"]})
pd.DataFrame(filas).sort_values("I", ascending=False)

# Todas se agrupan (p = 0,001), pero no por igual: la violencia intrafamiliar y contra la mujer es
# la más agrupada (0,40); la sanitaria, la que menos (0,12)
""")
md("### 6.3 ¿Dónde? Las zonas calientes de la violencia reportada")
py("""
violencia = ge.lisa(ge.tasa_ecu911("violencia"), "tasa")
print(violencia.attrs["conteo"])
ge.mapa_local(violencia)
""")

# ============================================================== §7
md("""
## 7. El agente y el tablero

Las funciones de hoy ya son **herramientas** del agente (especialista **estadística espacial**): en
el chat del tablero se puede preguntar «¿los robos a personas se agrupan?». La página **07 ·
Estadística espacial** (`streamlit run app/main.py` → Análisis) tiene las pestañas Moran, LISA y
Getis-Ord, y HDBSCAN. Las herramientas nuevas:
""")
py("""
for herramienta in HERRAMIENTAS_ESTADISTICA:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")

# ============================================================== §8 · Taller
md("""
## 8. 🧩 Taller (en casa): ¿se agrupan los delitos de verdad?

Responda con lo que aprendió. La revisión dice ✔ / ✘ sin revelar el valor:
""")
py("""
for clave, pregunta in ge.PREGUNTAS_TALLER.items():
    print(f"{clave}: {pregunta}")
""")
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Cada respuesta sale de una función del curso.")
    py("""
_, estricta = ge.pesos_espaciales(ge.tasa_por_parroquia(), "reina", tolerancia_m=0)
RESPUESTAS = {
    "taller_1": ge.moran_global(tipo_delito="ROBO A PERSONAS")["I"],
    "taller_2": ge.lisa().attrs["conteo"]["Alto-Alto"],
    "taller_3": len(estricta["islas"]),
    "taller_4": ge.clusters_puntos(tamano_minimo=50).attrs["grupos"],
    "taller_5": ge.moran_global(ge.tasa_ecu911("violencia"), "tasa")["I"],
}
""")
else:
    py("""
RESPUESTAS = {
    "taller_1": ...,   # ✏️ I de Moran (con 2 decimales basta)
    "taller_2": ...,   # ✏️ número de parroquias Alto-Alto
    "taller_3": ...,   # ✏️ número de islas con la reina estricta
    "taller_4": ...,   # ✏️ número de grupos de HDBSCAN
    "taller_5": ...,   # ✏️ I de Moran real de la violencia (ECU 911, 2022)
}
""")
py("""
for ejercicio, respuesta in RESPUESTAS.items():
    ge.revisar(ejercicio, respuesta)
""")

md("""
## Para ir más lejos (en casa)

- **Otros vecinos:** `ge.comparar_criterios(zonas, k=8, metros=20_000)`: con más metros, menos
  islas; con `k`, nunca hay islas.
- **Simulado frente a real:** `ge.comparar_simulado_real("robos")` pone lado a lado el robo simulado
  del curso (I = 0,26) y el real del ECU 911 (0,28).
- **Otra categoría u otro año del ECU 911:** `ge.getis_ord(ge.tasa_ecu911("transito"), "tasa")`;
  para 2024, en la terminal, `python scripts/descargar_ecu911.py --anio 2024` y después
  `ge.tasa_ecu911("transito", 2024)`.

## Cierre

El mapa sugiere; la estadística espacial prueba. Moran dice **si** hay patrón; LISA y Getis-Ord,
**dónde**; HDBSCAN encuentra grupos, pero no prueba nada por sí solo. **Fuera de alcance:** los
modelos de regresión espacial (rezago y error espacial).
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
nombre = "07_estadistica_soluciones.ipynb" if SOLUCIONES else "07_estadistica.ipynb"
destino = RAIZ / "notebooks" / nombre
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
