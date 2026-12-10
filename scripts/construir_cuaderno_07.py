"""Genera notebooks/07_estadistica.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_07.py .
    python scripts/construir_cuaderno_07.py . soluciones

- 🔍 Primero con poquitos, 📦 después con todos (constitución, regla 24.1): la tasa, los vecinos,
  el I de Moran, LISA y HDBSCAN se ven primero con una parroquia, tres parroquias o diez puntos.
- Código sencillo (regla 24.2): pandas y geopandas directo; el porqué en comentarios del código.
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

Este es el **cuaderno de práctica** del módulo 07. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Escala y autocorrelación | ✏️ Cambie el patrón |
| 2 | ¿Quién es mi vecino? | ✏️ Otro criterio, otros vecinos |
| 3 | El I de Moran | ✏️ Moran de su delito |
| 4 | Zonas calientes: LISA y Getis-Ord | ✏️ Las zonas calientes de su delito |
| 5 | Grupos de puntos con HDBSCAN | ✏️ Cambie el tamaño mínimo |
| 6 | **El Ecuador real: emergencias del ECU 911** | ✏️ Su propia categoría real |
| 7 | El agente gana un especialista | — |
| 8 | La página del tablero | — |
| 9 | Errores frecuentes con la autocorrelación | — |
| 10 | Taller: ¿se agrupan los delitos de verdad? | 🧩 Taller con revisión automática |

### Cómo leer este cuaderno

- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.
- **🔍 Primero con poquitos, 📦 después con todos.** Antes de cada prueba sobre las 1 023 parroquias,
  la misma cuenta con una o tres parroquias (Cumbayá, Calderón, Riobamba). Cómo leer cada resultado
  va en los comentarios del código (`# …`).

**Los datos:** incidentes **simulados** (módulo 02), con la población del **Censo 2022** del INEC por
parroquia, para aprender el método sin riesgos. Y datos **reales**: la densidad de población de
Quito (módulo 06) y, en el §6, las **3,6 millones de emergencias que atendió el ECU 911 en 2022**
(datos abiertos). Ahí se ve cómo se comportan las pruebas con el país de verdad. Nada se
descarga en clase.

**En casa (opcional):** los ✏️ **Manos a la obra** y el 🧩 **taller** son para practicar. Primero
ejecute la celda tal como viene y después cambie **solo los valores en MAYÚSCULAS**.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `libpysal` | Armar la matriz de pesos: quién es vecino de quién | Torre, reina, k vecinos y distancia (§2) |
| `esda` | Pruebas de autocorrelación espacial | I de Moran, LISA y Getis-Ord (§3–§4) |
| `scikit-learn` (`HDBSCAN`) | Agrupar puntos por densidad | Grupos de incidentes en Quito (§5) |
| `matplotlib` | Gráficos | El diagrama de Moran (§3) |
| `geopandas` / `folium` | Tablas con geometría y mapas interactivos | Todos los mapas |
| `geoia.estadistica` (`ge`) | Las funciones oficiales del módulo | `ge.moran_global(...)`, `ge.lisa(...)` |
""")
md("""
**Qué hace la celda de abajo**

1. Trae las librerías de la tabla.
2. Oculta los avisos técnicos y muestra los números completos (sin `e+`).
3. Prepara `ver_codigo(...)`, que muestra con colores el código de cualquier función del curso.
4. Revisa que esté la carpeta Data Points; si falta, se detiene con un mensaje claro.
""")
py("""
import time
import warnings

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import display
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import agentes as ga
from geoia import estadistica as ge
from geoia import operaciones as go
from geoia.tools import HERRAMIENTAS_ESTADISTICA

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Los incidentes no son públicos: sin Data Points no se puede seguir
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
print("Población por parroquia:", ge.ARCHIVO_PARROQUIAS.name)
""")

# ============================================================== §1
md("""
## 1. Escala y autocorrelación

### 1.1 Tres patrones en una malla

Una malla de 10 × 10 celdas (no es un lugar real) con tres patrones simulados. El I de Moran (§3)
dice si los vecinos se parecen: positivo si se agrupan, negativo si alternan, cerca de 0 si es azar.
Una fila por patrón con su I y, abajo, los tres dibujos:
""")
py("""
patrones = {patron: ge.malla_ejemplo(patron) for patron in ("agrupado", "ajedrez", "azar")}
pd.DataFrame([{"patrón": nombre, "I de Moran": ge.moran_global(malla, "valor", "torre")["I"]}
              for nombre, malla in patrones.items()])

# agrupado → 0,90: casi 1, cada celda se parece a sus vecinas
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
### 1.2 Un dato real: la densidad de población de Quito

Mismo fenómeno, dos escalas: por **sector censal** (4 758) y por **zona censal** (504). La escala se
elige y se dice. Para cada escala: cuántas zonas hay y su I de Moran; abajo, el mapa por zona.
""")
py("""
pd.DataFrame([{"escala": nivel, "zonas": len(datos := ge.densidad_quito(nivel)),
               "I de Moran": ge.moran_global(datos, "densidad")["I"]}
              for nivel in ("sector", "zona")])

# Con sectores (4 758, chicos) el I es 0,50; con zonas (504, más grandes) baja a 0,45. Al juntar
# sectores en zonas se promedian vecinos distintos: el número depende de la escala, y se dice.
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** `column="densidad"` con cortes por cuantiles
(`scheme`, `k=5`, como en el 02 §3.2), la escala `YlOrRd` y lo que sale al pasar el ratón (`tooltip`).
""")
py("""
ge.densidad_quito("zona").explore(column="densidad", scheme="quantiles", k=5, cmap="YlOrRd",
                                  tooltip=["codigo_zona", "poblacion", "densidad"])
""")
manos_a_la_obra("cambie el patrón", """
**Objetivo:** ver cómo responde el I de Moran al tamaño de la malla y al patrón.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `PATRON` y `LADO`.

**Qué debería ver:** "agrupado" siempre positivo, "ajedrez" siempre -1 con torre y "azar" cerca de 0.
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

### 2.1 En la malla: torre, alfil y reina

La celda del centro (4) y la de una esquina (0) en una malla de 3 × 3: para cada criterio, cuántos
vecinos tiene cada una.
""")
py("""
malla = ge.malla_ejemplo(lado=3)
pd.DataFrame([{"criterio": c, "vecinos del centro": w.cardinalities[4],
               "vecinos de la esquina": w.cardinalities[0]}
              for c in ("torre", "alfil", "reina")
              for w, _ in [ge.pesos_espaciales(malla, c, tolerancia_m=0)]])

# torre → comparten un lado: el centro tiene 4 (arriba, abajo, izquierda, derecha), la esquina 2
# alfil → solo una esquina: el centro 4 (las diagonales), la esquina 1
# reina → lado o esquina: torre + alfil = 8 y 3
""")
md("""
### 2.2 En las parroquias: la tasa de incidentes

Primero, la **tasa** por 100 000 habitantes por parroquia (población del Censo 2022), como en el
módulo 02 (§3.1). Galápagos queda fuera: no tiene vecinos por contigüidad.

**🔍 Primero con una parroquia, Cumbayá:** 529 incidentes simulados y 41 819 habitantes.
""")
py("""
print(f"Tasa de Cumbayá: {529 / 41_819 * 100_000:.0f} incidentes por cada 100 000 habitantes")
# incidentes ÷ población × 100 000: así se comparan parroquias grandes y chicas
""")
md("**📦 Después con todas**, con la función del curso. La cronometramos y vemos las cinco con la tasa más alta:")
ver_funcion("ge.tasa_por_parroquia")
py("""
inicio = time.perf_counter()
zonas = ge.tasa_por_parroquia()
print(f"{len(zonas)} parroquias en {time.perf_counter() - inicio:.1f} s · sin unir: {zonas.attrs['sin_unir']}")
zonas.sort_values("tasa", ascending=False).head()

# incidentes, poblacion, tasa → la misma cuenta de arriba, para cada parroquia
# sin unir → 11 parroquias del censo que no están en la capa del INEC de 2012 (son más nuevas)
# Tababela sale primera: tiene el aeropuerto y poca gente que vive ahí (lo retomamos en §6.5)
""")
md("""
**¿Quién es vecino de Cumbayá?** Las parroquias que **tocan** su borde: la relación `touches` del
módulo 02 (§4.1).
""")
py("""
cumbaya = zonas[zonas["codigo_parroquia"] == "170157"].geometry.iloc[0]
vecinas = zonas[zonas.touches(cumbaya)]                # comparten borde, no interior
print(vecinas["nombre_visible"].tolist())
mapa = vecinas.explore(color="#2c5d8a", tooltip=["nombre_visible"])
zonas[zonas["codigo_parroquia"] == "170157"].explore(m=mapa, color="#c0392b")

# Guangopolo, Nayón, Tumbaco y Quito (la parroquia urbana): 4 vecinas. La matriz de pesos de §2.3
# es esta misma pregunta para las 1 023 parroquias a la vez.
""")
md("### 2.3 Cinco criterios, cinco historias\n\nPara cada criterio: cuántos vecinos tiene una parroquia en promedio, el mínimo, el máximo y cuántas quedan sin vecinos (islas).")
py("""
ge.comparar_criterios(zonas)

# vecinos_media, _min, _max → cuántos vecinos tiene una parroquia · pct_no_nulos → qué parte de la
# matriz tiene un vecino (casi todo es "no son vecinos") · islas → parroquias sin ningún vecino
# reina estricta → Cuenca urbana y Huaquillas quedan solas: los límites del INEC de 2012 tienen
#                  rendijas que no se ven en el mapa. Con 10 m de tolerancia solo quedan las islas
#                  reales (Jambelí y Puná)
# knn            → siempre 5 vecinos: nunca hay islas, aunque el quinto esté lejísimos
# distancia      → 10 km entre centros: las parroquias grandes se quedan solas
""")
manos_a_la_obra("otro criterio, otros vecinos", """
**Objetivo:** ver cómo cambian los vecinos con `k` y con la distancia.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `K` y `METROS`.

**Qué debería ver:** con más metros, menos islas; con `k`, nunca hay islas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
K = 8
METROS = 20_000

# --- de aquí para abajo no hace falta cambiar nada ---
ge.comparar_criterios(zonas, k=K, metros=METROS)
""")

# ============================================================== §3
md("""
## 3. El I de Moran: ¿los vecinos se parecen?

### 3.1 La tasa de todos los incidentes

**🔍 Primero con tres parroquias.** Para cada una, dos números: cuánto se aleja su tasa del promedio
(`z`, en desviaciones) y cuánto se alejan, en promedio, sus vecinas. Si los dos tienen el mismo signo,
la parroquia se parece a sus vecinas.
""")
py("""
w, _ = ge.pesos_espaciales(zonas, "reina")                          # los vecinos de §2.3 (con 10 m de tolerancia)
z = (zonas["tasa"] - zonas["tasa"].mean()) / zonas["tasa"].std()    # + sobre el promedio, − bajo el promedio
for codigo in ["170157", "170155", "060150"]:
    i = zonas.index[zonas["codigo_parroquia"] == codigo][0]
    z_vecinas = z.loc[w.neighbors[i]].mean()                         # el promedio de sus vecinas
    print(f"{zonas.loc[i, 'nombre_visible']:22} z = {z[i]:5.2f} · sus vecinas: {z_vecinas:5.2f} · "
          f"producto: {z[i] * z_vecinas:5.2f}")

# Cumbayá  → alta (2,6) entre vecinas altas (1,3): producto positivo, se parece a sus vecinas
# Calderón → un poco sobre el promedio (0,6) entre vecinas altas (2,0): también positivo
# Riobamba → alta (3,2) entre vecinas bajas (−0,2): producto negativo, es distinta de sus vecinas
# El I de Moran es, más o menos, el promedio de ese producto en todas las parroquias:
productos = [z[i] * z.loc[w.neighbors[i]].mean() for i in zonas.index if w.neighbors[i]]
print(f"Promedio de los productos: {sum(productos) / len(productos):.2f}")
""")
md("""
**📦 Después con todas**, con la prueba formal: el I (0,18, cerca del 0,16 de arriba; la prueba ajusta
los pesos para que los de cada parroquia sumen 1), su p-valor y una frase que lo explica.
""")
ver_funcion("ge.moran_global")
py("""
resultado = ge.moran_global()
print(resultado["interpretacion"])
resultado

# I              → 0,18: positivo, las vecinas se parecen (débil: el máximo es 1)
# esperado       → lo que daría el azar (casi 0)
# p_valor        → 0,001: en 999 mapas con las tasas barajadas al azar, ninguno se agrupó tanto
# zonas, islas_excluidas → 1 021 parroquias; Jambelí y Puná no tienen vecinas y quedan fuera
# zonas_con_valor → cuántas tienen al menos un incidente
""")
md("""
### 3.2 Tasa, no conteo

Un error frecuente es aplicar Moran a **conteos**. Con conteos, Moran mide dónde vive la gente. La misma
prueba, con la tasa y con el conteo:
""")
py("""
pd.DataFrame([{"variable": v, "I de Moran": ge.moran_global(variable=v)["I"],
               "p-valor": ge.moran_global(variable=v)["p_valor"]} for v in ("tasa", "incidentes")])

# tasa       → 0,18 y p = 0,001: se agrupa
# incidentes → casi 0 y p = 0,10: el conteo sigue a la gente (Quito y Guayaquil tienen miles), y sus
#              vecinas rurales casi nada; Moran no ve nada. Por eso, siempre tasas
""")
md("""
### 3.3 El diagrama de dispersión de Moran

Es el 🔍 de §3.1 para todas: cada punto es una parroquia, en el eje horizontal su `z` y en el vertical
el promedio de sus vecinas. Cumbayá y Calderón están arriba a la derecha (altas entre altas);
Riobamba, abajo a la derecha (alta entre bajas). La pendiente de la recta es el I de Moran.
""")
py("""
ge.diagrama_moran()
""")
manos_a_la_obra("Moran de su delito", """
**Objetivo:** probar si un tipo de delito se agrupa más que el total.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `DELITO` (vea la lista con `go.tipos_de_delito()`) y `CRITERIO`.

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

### 4.1 LISA: los cuatro grupos

Una prueba por parroquia. La cronometramos, vemos cuántas parroquias caen en cada grupo y, abajo, el
mapa:
""")
ver_funcion("ge.lisa")
py("""
inicio = time.perf_counter()
locales = ge.lisa()
print(f"Calculado en {time.perf_counter() - inicio:.1f} s con {locales.attrs['permutaciones']} permutaciones")
locales.attrs["conteo"]

# Alto-Alto → caliente: tasa alta entre vecinas altas · Bajo-Bajo → fría: baja entre bajas
# Alto-Bajo, Bajo-Alto → atípicas: distinta de sus vecinas
# No significativa → el parecido (o la diferencia) podría ser casualidad
""")
md("**🔍 Los tres de §3.1, con su grupo:**")
py("""
locales[locales["codigo_parroquia"].isin(["170157", "170155", "060150"])][
    ["nombre_visible", "tasa", "grupo", "p_valor"]]

# Cumbayá y Calderón → Alto-Alto: su producto era positivo y la prueba dice que no es casualidad
# Riobamba → No significativa: es alta entre bajas, pero la prueba dice que esa diferencia podría ser
#            casualidad (p = 0,23, más que 0,05)
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** `column="grupo"` con un color fijo por grupo
(rojo caliente, azul frío, claros los atípicos y gris los no significativos), en lugar de una escala.
""")
py("""
ge.mapa_local(locales)
""")
md("""
### 4.2 Muchas pruebas a la vez: la tasa de falsos descubrimientos

Se hizo **una prueba por parroquia**. Al 5 %, unas 50 de 1 000 salen "significativas" por puro
azar. La corrección por **tasa de falsos descubrimientos** exige más. Cuántas son significativas sin
corregir y corregidas, y los grupos que quedan:
""")
py("""
corregido = ge.lisa(corregir=True)
print(f"Sin corregir: {locales.attrs['significativas_sin_corregir']} · corregido: "
      f"{corregido.attrs['significativas_fdr']}")
corregido.attrs["conteo"]

# Sin corregir, 193 parroquias significativas; corregido, 10. Al 5 %, de 1 021 pruebas unas 50
# saldrían por azar: la corrección solo deja las que resisten esa duda.
""")
md("""
Por eso usamos **9 999 permutaciones**: con 999, el p más chico posible es 0,001 y la corrección no
deja ninguna parroquia.

### 4.3 Getis-Ord Gi*: calientes y frías

Cuántas parroquias calientes y frías, y el mapa:
""")
ver_funcion("ge.getis_ord")
py("""
getis = ge.getis_ord()
display(getis.attrs["conteo"])
# Caliente → la parroquia y sus vecinas, juntas, suman una tasa alta · Fría → juntas, baja
# Sin atípicas: Getis-Ord mira el grupo, no si la parroquia es distinta de sus vecinas
ge.mapa_local(getis)
""")
manos_a_la_obra("las zonas calientes de su delito", """
**Objetivo:** encontrar dónde se concentra un tipo de delito.

**Paso a paso:**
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

Sin agregar por zonas: los incidentes de **Quito urbano**, en metros (EPSG:32717). HDBSCAN decide
cuántos grupos hay y deja fuera el **ruido** (grupo -1).

**🔍 Primero con diez puntos inventados:** dos montones de cuatro y dos puntos sueltos, lejos.
""")
py("""
import numpy as np
from sklearn.cluster import HDBSCAN

diez = np.array([[0, 0], [0, 1], [1, 0], [1, 1],          # un montón de 4
                 [10, 10], [10, 11], [11, 10], [11, 11],  # otro montón de 4
                 [50, 0], [0, 50]])                       # dos sueltos
print(HDBSCAN(min_cluster_size=3, copy=True).fit_predict(diez))

# [0 0 0 0 1 1 1 1 -1 -1] → los 4 primeros son el grupo 0, los 4 siguientes el grupo 1 y los dos
# sueltos son ruido (−1). min_cluster_size=3: un grupo necesita al menos 3 puntos juntos.
""")
md("**📦 Después con los incidentes de Quito urbano**, con la función del curso. Cronometramos, vemos los grupos más grandes y, abajo, el mapa:")
ver_funcion("ge.clusters_puntos")
py("""
inicio = time.perf_counter()
puntos = ge.clusters_puntos(tamano_minimo=100)
print(f"{time.perf_counter() - inicio:.1f} s · {puntos.attrs}")
ge.resumen_clusters(puntos).head().drop(columns="geometry")

# grupos → 38 · ruido → incidentes que no quedan en ningún grupo (dos de cada tres)
# La tabla: los cinco grupos con más incidentes; el número de grupo es solo una etiqueta
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** cada grupo es un polígono que envuelve sus
puntos, pintado según cuántos incidentes tiene (`column="puntos"`); debajo, una muestra del ruido en
gris. Son dos capas con `m=mapa` y selector.
""")
py("""
ge.mapa_clusters(puntos)
""")
md("""
**Un grupo no es una prueba:** HDBSCAN siempre encuentra algo, incluso en puntos al azar. Para
decir que el patrón es real se usan Moran y LISA. Es el cierre del "chisme" del mapa de calor del
módulo 02.
""")
manos_a_la_obra("cambie el tamaño mínimo", """
**Objetivo:** ver cómo el parámetro decide cuántos grupos hay.

**Paso a paso:**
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

Hasta aquí, los incidentes eran **simulados**: sirven para aprender sin riesgo, pero no dicen nada
del país. Ahora usamos datos **reales y abiertos**: las emergencias que coordinó el ECU 911 en 2022
(licencia CC-BY), contadas por parroquia. Mismas parroquias, misma población del Censo 2022, mismas
funciones.

**Antes de mirar, la pregunta clave:** ¿qué mide este dato? Son alertas **atendidas** en la
parroquia donde se generaron, no delitos denunciados. Dependen de quién llama, de la cobertura y de
dónde pasa la gente (no solo de dónde vive).

### 6.1 Lo que trae la base

Cuántas emergencias hubo en 2022 y cuántas de cada servicio; abajo, qué incluye cada categoría que
usaremos:
""")
ver_funcion("ge.cargar_emergencias_ecu911")
py("""
emergencias = ge.cargar_emergencias_ecu911()
print(f"{emergencias['emergencias'].sum():,} emergencias en 2022".replace(",", " "))
emergencias.groupby("servicio")["emergencias"].sum().sort_values(ascending=False).to_frame()

# Siete de cada diez son de Seguridad Ciudadana; las categorías de abajo salen de estos servicios
""")
py("""
pd.DataFrame([{"categoría": c, "qué incluye": d} for c, d in ge.CATEGORIAS_ECU911.items()])
""")
md("""
### 6.2 ¿Se agrupan? Moran con datos reales

La tasa es por **1 000 habitantes** (las emergencias son muchas más que los incidentes simulados).
Para cada categoría:

1. **La tasa por parroquia.**
2. **El I de Moran** y su p-valor.
3. **Una tabla,** de la categoría más agrupada a la menos.
""")
py("""
inicio = time.perf_counter()
filas = []
for categoria in ge.CATEGORIAS_ECU911:
    tasas = ge.tasa_ecu911(categoria)                                              # 1
    prueba = ge.moran_global(tasas, "tasa")                                        # 2
    filas.append({"categoría": categoria, "emergencias": int(tasas["emergencias"].sum()),
                  "I": prueba["I"], "p_valor": prueba["p_valor"]})
print(f"{time.perf_counter() - inicio:.0f} s")
reales = pd.DataFrame(filas).sort_values("I", ascending=False)                     # 3
reales

# Todas se agrupan (p = 0,001), pero no por igual. La violencia intrafamiliar y contra la mujer es la
# más agrupada (0,40): no está repartida al azar en el territorio. La sanitaria, la que menos (0,12).
""")
md("""

### 6.3 ¿Dónde? Las zonas calientes de la violencia reportada

LISA sobre la tasa de violencia: cuántas parroquias en cada grupo, en qué provincias están las
calientes (Alto-Alto) y el mapa.
""")
py("""
violencia = ge.lisa(ge.tasa_ecu911("violencia"), "tasa")
print(violencia.attrs["conteo"])
print("Calientes por provincia:",
      violencia[violencia["grupo"] == "Alto-Alto"]["provincia"].value_counts().head(5).to_dict())
ge.mapa_local(violencia)
""")
md("""
### 6.4 Simulado frente a real

Con el mismo método, ¿el robo simulado del curso se parece al robo real? La tabla pone lado a lado
el resultado con los dos datos:
""")
py("""
ge.comparar_simulado_real("robos")

# El robo simulado del curso (0,26) y el real del ECU 911 (0,28) se agrupan casi igual: el método
# aprendido con datos simulados se sostiene con el dato real.
""")
md("""
### 6.5 Lo que enseñan los datos reales (y los simulados no)

- **El denominador engaña:** Tababela sale "caliente" en seguridad y tránsito porque ahí está el
  aeropuerto de Quito: muchas alertas y poca gente que **vive** allí. La población residente no es
  la población que **pasa**.
- **Las vías se ven:** las parroquias calientes de tránsito (Papallacta, Tandapi, Alóag) están sobre
  las carreteras Quito–Baeza y Alóag–Santo Domingo.
- **Lo frío puede ser silencio:** una zona fría puede tener menos emergencias **o** menos llamadas
  (menos cobertura, menos confianza). El dato real tiene sesgos que hay que decir en voz alta.
- **Parroquias chicas, tasas extremas:** con pocos habitantes, un puñado de alertas dispara la tasa.
""")
manos_a_la_obra("su propia categoría real", """
**Objetivo:** encontrar dónde se concentra un tipo de emergencia real.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `CATEGORIA` ("seguridad", "robos", "violencia", "transito" o "sanitaria") y `METODO`.
3. Para otro año, prepare los datos en la terminal con
   `python scripts/descargar_ecu911.py --anio 2024` y cambie `ANIO`.

**Qué debería ver:** el I de Moran real, cuántas parroquias hay en cada grupo y el mapa.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CATEGORIA = "transito"
METODO = "getis"     # "lisa" o "getis"
ANIO = 2022

# --- de aquí para abajo no hace falta cambiar nada ---
zonas_reales = ge.tasa_ecu911(CATEGORIA, ANIO)
print(ge.moran_global(zonas_reales, "tasa")["interpretacion"])
local_real = (ge.lisa if METODO == "lisa" else ge.getis_ord)(zonas_reales, "tasa")
print(local_real.attrs["conteo"])
ge.mapa_local(local_real)
""")

# ============================================================== §7
md("""
## 7. El agente gana un especialista

El equipo suma un tercer especialista, **estadística espacial**, con 3 herramientas de solo
lectura. El coordinador no se reescribe. Los especialistas del registro y las herramientas nuevas:
""")
py("""
for nombre in ga.ESPECIALISTAS:
    print("•", nombre)
for herramienta in HERRAMIENTAS_ESTADISTICA:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")
md("""
Sin clave, un modelo de ensayo deja ver la delegación:

1. **Quién pregunta:** la persona le pregunta al coordinador si los robos se agrupan.
2. **A quién se la pasa:** al especialista **estadística espacial**.
3. **Qué herramienta usa:** `moran_global`, con el tipo de delito.
4. **Qué devuelve:** el resumen de la prueba, que el coordinador convierte en respuesta.
""")
oculto("el equipo con los dos guiones del modelo de ensayo", """
pregunta = "¿Los robos a personas se agrupan en parroquias vecinas?"
equipo = ga.crear_coordinador(
    ga.ModeloEnsayo.con_guion([("herramienta", "estadistica_espacial", {"pregunta": pregunta}),
                               ("responder", "Sí: se agrupan, de forma moderada.")]),
    modelo_especialista=ga.ModeloEnsayo.con_guion([
        ("herramienta", "moran_global", {"tipo_delito": "ROBO A PERSONAS"}),
        ("responder", "Listo.")]))
""")
py("""
respuesta = ga.preguntar(equipo, pregunta, ga.nueva_conversacion(), registrar=False)
for llamada in respuesta.llamadas:
    print(f"{llamada.especialista} → {llamada.herramienta}:\\n{llamada.resumen}")
""")

# ============================================================== §8
md("""
## 8. La página del tablero

La página **07 · Estadística espacial** (sección Análisis) tiene tres pestañas: Moran, LISA y
Getis-Ord, y HDBSCAN. Aquí la abrimos con AppTest y vemos los indicadores que dibuja:
""")
py("""
pagina = AppTest.from_file(str(RAIZ / "app" / "pages" / "07_estadistica.py"), default_timeout=300).run()
[(m.label, m.value) for m in pagina.metric]
""")
md("Para usarla de verdad: `streamlit run app/main.py` → **Análisis** → **07 · Estadística espacial**.")

# ============================================================== §9
md("""
## 9. Errores frecuentes con la autocorrelación

| Tema | El error frecuente | Lo correcto |
| --- | --- | --- |
| Torre y reina | Armarlas con k vecinos | Por fronteras compartidas (`pesos_espaciales(..., "torre")`); con k = 4 solo sale la torre en una malla perfecta |
| Distancia | Dar la distancia en grados creyendo que son kilómetros | Todo en metros (EPSG:32717) |
| Prueba de Moran | Llamar "de dos colas" a la prueba que solo busca agrupamiento | Es de **una cola** |
| Variable | Conteos de delitos | **Tasas** por 100 000 habitantes (§3.2) |

La diferencia de k vecinos frente a la torre, en las parroquias: cuántos vecinos en promedio, el
mínimo y el máximo con cada criterio.
""")
py("""
_, torre = ge.pesos_espaciales(zonas, "torre")
_, knn4 = ge.pesos_espaciales(zonas, "knn", k=4)
pd.DataFrame([torre, knn4])[["criterio", "parametro", "vecinos_media", "vecinos_min", "vecinos_max"]]
""")

# ============================================================== §10 · Taller
md("""
## 10. 🧩 Taller (en casa): ¿se agrupan los delitos de verdad?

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
## Cierre

El mapa sugiere; la estadística espacial prueba. Moran dice **si** hay patrón; LISA y Getis-Ord,
**dónde**; HDBSCAN encuentra grupos, pero no prueba nada por sí solo. Con datos **reales** del ECU
911, el método muestra el país: la violencia reportada se agrupa más que cualquier otra emergencia,
y el dato real trae sus propios sesgos. **Fuera de alcance:** los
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
