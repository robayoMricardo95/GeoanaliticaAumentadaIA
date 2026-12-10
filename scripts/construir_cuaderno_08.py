"""Genera notebooks/08_geoestadistica.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_08.py .
    python scripts/construir_cuaderno_08.py . soluciones

- 🔍 Primero con poquitos, 📦 después con todos (constitución, regla 24.1): la semivarianza con un
  par de estaciones, el kriging en un punto, la validación con tres estaciones y el rezago de una
  estación, antes de hacerlo con todas.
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
# Módulo 08 · Geoestadística y machine learning espacial

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 08. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Los datos: estaciones reales del INAMHI | ✏️ Otra variable, otra zona |
| 2 | Antes de interpolar: tendencia y estacionariedad | ✏️ Otro eje |
| 3 | El variograma: hasta dónde llega el chisme | ✏️ Otro modelo, otras clases |
| 4 | Kriging: predicción con incertidumbre | ✏️ Su propio punto |
| 5 | **Convertir el espacio en variables** | ✏️ Las variables de la lluvia |
| 6 | **Random forest, XGBoost y procesos gaussianos** | ✏️ Otro modelo, otra variable |
| 7 | **La gran comparación: kriging frente a machine learning** | ✏️ Bosque o recta |
| 8 | El dato real frente al modelo global (país y Quito) | ✏️ Su estación |
| 9 | Cuándo NO usar kriging | — |
| 10 | El agente gana un especialista | — |
| 11 | La página del tablero | — |
| 12 | Errores frecuentes con el kriging | — |
| 13 | Taller: ¿cuánto llueve donde no hay estación? | 🧩 Taller con revisión automática |

### Cómo leer este cuaderno

- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.
- **🔍 Primero con poquitos, 📦 después con todos.** Antes de cada cálculo con las 312 estaciones, la
  misma cuenta con una o dos (Izobamba y Quito-Iñaquito, la EPN). Cómo leer cada resultado va en los
  comentarios del código (`# …`).

**En clase va la versión corta del kriging (§3 y §4)**; la nube del variograma, los tres modelos de
curva y el detalle de Quito quedan para casa. La segunda mitad del día es machine learning (§5 a §7).

**Los datos son reales:** las estaciones meteorológicas del **INAMHI** (datos abiertos, CC-BY),
resumidas en su **normal climatológica 1981–2010**; la altura del terreno (SRTM, NASA) en una malla
de puntos; y, para comparar, un **modelo global** (NASA POWER) y un **satélite** (CHIRPS). Todo ya
viene en el repositorio: nada se descarga en clase.

**En casa (opcional):** los ✏️ **Manos a la obra** y el 🧩 **taller** son para practicar. Primero
ejecute la celda tal como viene y después cambie **solo los valores en MAYÚSCULAS**.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `scikit-gstat` (`skgstat`) | Calcular y ajustar el variograma | Pepita, meseta y rango (§3) |
| `pykrige` | Kriging ordinario | Predicción e incertidumbre en la malla (§4) |
| `scikit-learn` | Modelos de machine learning | Random forest, procesos gaussianos y la recta (§6–§7) |
| `xgboost` | Árboles en fila que corrigen errores | XGBoost (§6–§7) |
| `scipy` | Vecinos más cercanos (`cKDTree`) | La estación más cercana y el rezago espacial (§4, §5 y §8) |
| `matplotlib` | Gráficos | Tendencia, variograma, medido frente a estimado |
| `geopandas` / `folium` | Tablas con geometría y mapas interactivos | Mapas de predicción e incertidumbre |
| `geoia.geoestadistica` (`gg`) | Las funciones oficiales del módulo | `gg.variograma(...)`, `gg.kriging(...)` |
""")
md("""
**Qué hace la celda de abajo**

1. Trae las librerías de la tabla.
2. Oculta los avisos técnicos y muestra los números con dos decimales (sin `e+`).
3. Prepara `ver_codigo(...)`, que muestra con colores el código de cualquier función del curso.
4. Dice qué estaciones y qué malla hay en el disco.
""")
py("""
import time
import warnings

import pandas as pd
from IPython.display import display
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import agentes as ga
from geoia import geoestadistica as gg
from geoia.tools import HERRAMIENTAS_GEOESTADISTICA

# 2 · Sin avisos técnicos y con dos decimales
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Lo que hay en el disco
print("Estaciones:", gg.CARPETA_INAMHI.name, "· malla:", gg.ARCHIVO_MALLA.name)
""")

# ============================================================== §1
md("""
## 1. Los datos: estaciones reales del INAMHI

El INAMHI publica la lluvia y la temperatura de **cada mes** en cientos de estaciones, de 1960 a
2019. Un script reutilizable (`scripts/descargar_inamhi.py`) las bajó y calculó la **normal
1981–2010**: el promedio de los años con los 12 meses completos, solo en estaciones con al menos 10
de esos años. Cargamos la lluvia y la temperatura, vemos cuántas estaciones hay, de dónde salen y
las cinco más lluviosas; abajo, el mapa:
""")
ver_funcion("gg.cargar_estaciones")
py("""
lluvia = gg.cargar_estaciones("lluvia")
temperatura = gg.cargar_estaciones("temperatura")
print(f"Lluvia: {len(lluvia)} estaciones · temperatura: {len(temperatura)} estaciones")
print(lluvia.attrs["fuente"])
lluvia.sort_values("valor", ascending=False).head()[["codigo_estacion", "nombre", "altitud", "valor", "anios"]]
""")
md("""
**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** los puntos se pintan según su lluvia
(`column="valor"`, escala `YlGnBu`: más azul, más lluvia), más grandes (`radius`) y con su ficha al
pasar el ratón.
""")
py("""
lluvia.explore(column="valor", cmap="YlGnBu", tooltip=["nombre", "altitud", "valor", "anios"],
               marker_kwds={"radius": 6}, tiles="OpenStreetMap")
""")
md("""
**Lea el mapa:** de unos 200 mm al año en la costa seca del sur a casi 5 000 mm en la Amazonía.
Entre estación y estación **no sabemos** cuánto llueve. Eso es lo que resuelve este módulo.
""")
manos_a_la_obra("otra variable, otra zona", """
**Objetivo:** mirar las estaciones de temperatura o solo las de Quito.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `VARIABLE` y `ZONA`.
3. Para otro periodo, en la terminal: `python scripts/descargar_inamhi.py --help`.

**Qué debería ver:** cuántas estaciones hay y su mapa. En Quito aparece una advertencia: son pocas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
VARIABLE = "temperatura"   # "lluvia" o "temperatura"
ZONA = "pais"              # "pais" o "quito"

# --- de aquí para abajo no hace falta cambiar nada ---
mias = gg.cargar_estaciones(VARIABLE, ZONA)
print(len(mias), "estaciones.", mias.attrs.get("advertencia", ""))
mias.explore(column="valor", cmap="RdYlBu_r" if VARIABLE == "temperatura" else "YlGnBu",
             tooltip=["nombre", "altitud", "valor"], marker_kwds={"radius": 6})
""")

# ============================================================== §2
md("""
## 2. Antes de interpolar: tendencia y estacionariedad

Si la variable cambia de forma ordenada con la altura o la ubicación, hay **tendencia** y el
promedio no es el mismo en toda la zona (no hay **estacionariedad**). La temperatura frente a la
altura: una frase que la explica y el gráfico.
""")
ver_funcion("gg.tendencia")
py("""
resultado = gg.tendencia("temperatura", "altura")
print(resultado["interpretacion"])
resultado["figura"]
""")
md("""
**Lea el gráfico:** cada estación es un punto. La temperatura baja casi en línea recta con la
altura: de unos 26 °C en la costa a unos 10 °C a 3 500 m. Es la tendencia más clara de la
geografía del Ecuador, y la usaremos en el §5 a §7.
""")
manos_a_la_obra("otro eje", """
**Objetivo:** buscar tendencia en la lluvia.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `VARIABLE` y `EJE`.

**Qué debería ver:** con la lluvia, la altura sola explica poco; con la longitud aparece el
contraste entre Costa, Sierra y Amazonía.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
VARIABLE = "lluvia"     # "lluvia" o "temperatura"
EJE = "longitud"        # "altura", "latitud" o "longitud"

# --- de aquí para abajo no hace falta cambiar nada ---
mio = gg.tendencia(VARIABLE, EJE)
print(mio["interpretacion"])
mio["figura"]
""")

# ============================================================== §3
md("""
## 3. El variograma: hasta dónde llega el chisme

### 3.1 La nube: un punto por cada par de estaciones

Para cada par: qué tan lejos están (km) y qué tan distinta fue su lluvia (la semivarianza, la mitad
de la diferencia al cuadrado).

**🔍 Primero con un par:** Izobamba y Quito-Iñaquito.
""")
py("""
dos = lluvia[lluvia["nombre"].isin(["IZOBAMBA", "QUITO INAMHI-IÑAQUITO"])].to_crs(32717)   # en metros
distancia_km = dos.geometry.iloc[0].distance(dos.geometry.iloc[1]) / 1000
diferencia = dos["valor"].iloc[0] - dos["valor"].iloc[1]
print(f"{distancia_km:.0f} km · diferencia {diferencia:.0f} mm · semivarianza = diferencia² ÷ 2 = "
      f"{diferencia ** 2 / 2:,.0f} mm²".replace(",", " "))

# A 22 km, Izobamba llueve 387 mm más al año que Iñaquito. Elevar al cuadrado quita el signo (da
# igual cuál va primero) y castiga las diferencias grandes. La nube es esto para miles de pares.
""")
md("**📦 Después con todos los pares:**")
py("""
nube = gg.nube_variograma("lluvia")
print(f"{len(nube):,} pares (muestra)".replace(",", " "))
nube.head()

# Cada fila es un par de estaciones: a cuántos km están y su semivarianza, como el de arriba.
# Con 312 estaciones hay 48 516 pares; para el gráfico basta una muestra.
""")
md("""
### 3.2 El variograma empírico y la curva ajustada

Se agrupan los pares por distancia, como las barras de un histograma, y se promedian. A esos
puntos se les ajusta una curva. Cronometramos, leemos la frase que lo explica y el gráfico; abajo,
los tres números de la curva: pepita, meseta y rango.
""")
ver_funcion("gg.variograma")
py("""
inicio = time.perf_counter()
ajuste = gg.variograma("lluvia", "esferico")
print(f"{time.perf_counter() - inicio:.1f} s")
print(ajuste["interpretacion"])
gg.grafico_variograma(ajuste, nube)
""")
py("""
pd.Series({"pepita (mm²)": ajuste["pepita"], "meseta parcial (mm²)": ajuste["meseta_parcial"],
           "meseta total = parcial + pepita (mm²)": ajuste["meseta_total"],
           "rango (km)": ajuste["rango_km"]}).round(1)

# pepita → la diferencia entre dos puntos pegados: casi 0, porque las estaciones están separadas por
#          kilómetros y no hay pares tan cerca como para ver el error de medición
# meseta → hasta dónde sube la curva: la diferencia típica entre dos estaciones que no se conocen
# rango  → 140 km: hasta esa distancia, más cerca = más parecidas. El par de arriba (22 km) está
#          bien adentro del rango
""")
md("""

### 3.3 Tres modelos de curva

Pepita, meseta y rango con el modelo esférico, el exponencial y el gaussiano:
""")
py("""
gg.comparar_modelos("lluvia")

# Esférico y gaussiano dan un rango parecido (unos 140 km); el exponencial, más largo (190 km), porque
# su curva se acerca a la meseta más despacio. error_ajuste: qué tan lejos queda la curva de los
# puntos del variograma; el esférico es el que mejor ajusta.
""")
manos_a_la_obra("otro modelo, otras clases", """
**Objetivo:** ver qué tanto depende el rango del modelo y del número de clases de distancia.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `MODELO`, `CLASES` y `VARIABLE`.

**Qué debería ver:** el rango cambia algo, pero la historia es la misma: unos 140 km para la lluvia.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
VARIABLE = "lluvia"        # "lluvia" o "temperatura"
MODELO = "exponencial"     # "esferico", "exponencial" o "gaussiano"
CLASES = 10                # de 5 a 30

# --- de aquí para abajo no hace falta cambiar nada ---
mio = gg.variograma(VARIABLE, MODELO, CLASES)
print(mio["interpretacion"])
gg.grafico_variograma(mio)
""")

# ============================================================== §4
md("""
## 4. Kriging: predicción con incertidumbre

### 4.1 La malla: puntos, no una imagen

**🔍 Primero en un solo punto: la EPN.** El kriging junta las estaciones cercanas, pesadas según el
variograma, y dice cuánto se puede equivocar:
""")
py("""
en_la_epn = gg.predecir_en_punto("lluvia", *gg.EPN)
print(en_la_epn["interpretacion"])

# prediccion → 1 165 mm al año · desviacion → ± 196 mm: el "más o menos"
# minimo y maximo → la predicción ± 1,96 desviaciones: el rango con 95 % de confianza
# La estación más cercana (Iñaquito, a 3,6 km) midió 1 099: la predicción no la copia, la combina
# con las demás estaciones cercanas
""")
md("""
**📦 Después en toda la malla.** El kriging estima la lluvia en **cada punto** de una malla cada 10 km sobre Ecuador continental. No
es un raster: es una tabla de puntos (regla 10 del curso). Cronometramos y vemos las primeras filas:
la predicción, su más o menos (`desviacion`), el mínimo y el máximo probables, y la distancia a la
estación más cercana.
""")
ver_funcion("gg.kriging")
py("""
inicio = time.perf_counter()
malla = gg.kriging("lluvia")
print(f"{len(malla)} puntos en {time.perf_counter() - inicio:.1f} s")
malla[["latitud", "longitud", "prediccion", "desviacion", "minimo", "maximo", "distancia_estacion_km"]].head()

# Cada fila es un punto de la malla, con lo mismo que la EPN de arriba, más a cuántos km está la
# estación más cercana (la clave para leer la incertidumbre en §4.3)
""")
md("""
### 4.2 El mapa de la predicción

**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** cada punto de la malla se pinta según su
predicción (`column=`), las estaciones van encima en negro con `m=mapa` y hay selector de capas.
""")
py("""
gg.mapa_kriging(malla, "prediccion")
""")
md("""
### 4.3 El mapa de la incertidumbre: el mensaje central

El kriging dice qué tan seguro está: poco error cerca de las estaciones y mucho lejos de ellas.
""")
py("""
gg.mapa_kriging(malla, "incertidumbre")
""")
md("En números: el más o menos promedio cerca de una estación (menos de 5 km) y lejos de toda estación (más de 40 km).")
py("""
cerca = malla.loc[malla["distancia_estacion_km"] < 5, "desviacion"].mean()
lejos = malla.loc[malla["distancia_estacion_km"] > 40, "desviacion"].mean()
print(f"Cerca de una estación (< 5 km): ± {cerca:.0f} mm · lejos (> 40 km): ± {lejos:.0f} mm")
""")
md("""
### 4.4 ¿Funciona? Validación cruzada dejando una estación fuera

Se quita cada estación, se predice con las demás y se compara con lo medido. Se compara con el
método ingenuo: copiar el valor de la estación más cercana. El resultado: el error de cada método.
""")
ver_funcion("gg.validacion_cruzada")
py("""
inicio = time.perf_counter()
validacion = gg.validacion_cruzada("lluvia")
print(f"{time.perf_counter() - inicio:.1f} s")
validacion[validacion["nombre"].isin(["IZOBAMBA", "LA TOLA", "INGUINCHO"])]

# 🔍 Primero tres estaciones de los alrededores de Quito:
# metodo   → kriging o estacion_cercana (copiar la más cercana): dos filas por estación
# medido   → lo que midió la estación · predicho → lo que dijo el método SIN esa estación
# error    → predicho − medido: positivo si el método se pasó, negativo si se quedó corto
# Con kriging, Izobamba (+24) y La Tola (+34) fallan por decenas de mm; Inguincho se pasa por 312.
# Copiando la más cercana, Izobamba se queda corta por 245 mm: el kriging la acierta mucho mejor.
""")
md("**📦 Después todas:** el error promedio de cada método.")
py("""
validacion.attrs["resumen"]

# error_medio_absoluto  → cuánto se equivoca en promedio, en mm al año, sin importar el signo
#                         (pasarse por 300 y quedarse corto por 300 cuentan igual)
# raiz_error_cuadratico → igual, pero castiga más los errores grandes
# El kriging se equivoca unos 340 mm; copiar la estación más cercana, unos 390: el kriging gana
""")
md("Y el método más ingenuo de todos: decir el promedio del país en todas partes.")
py("""
medido = validacion.loc[validacion["metodo"] == "kriging", "medido"]   # lo medido, una vez por estación
print(f"Con el promedio del país ({medido.mean():.0f} mm) se equivocaría en promedio "
      f"{(medido - medido.mean()).abs().mean():.0f} mm")

# Ganarle al promedio es fácil (617 mm); lo que vale es ganarle a copiar la más cercana (390 mm).
""")
md("### 4.5 Un punto cualquiera\n\nEn §4.1 estimamos la EPN con `gg.predecir_en_punto`. La misma función sirve para cualquier punto del país: pruébela con el suyo en el ✏️ de abajo.")
manos_a_la_obra("su propio punto", """
**Objetivo:** estimar la lluvia o la temperatura donde usted vive o trabaja.

**Paso a paso:**
1. Busque su latitud y longitud (clic derecho en un mapa web).
2. Cambie `LATITUD`, `LONGITUD` y `VARIABLE`.

**Qué debería ver:** el valor, el más o menos y la estación más cercana. Si está lejos de toda
estación, una advertencia.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
LATITUD = -2.1700        # Guayaquil
LONGITUD = -79.9224
VARIABLE = "lluvia"      # "lluvia" o "temperatura"

# --- de aquí para abajo no hace falta cambiar nada ---
print(gg.predecir_en_punto(VARIABLE, LATITUD, LONGITUD)["interpretacion"])
""")

# ============================================================== §5
md("""
## 5. Convertir el espacio en variables

Un modelo de machine learning no "ve" el mapa: solo ve columnas. Traducimos la ubicación de cada
estación a columnas que el modelo entienda: dónde está, a qué altura y cómo están sus vecinas (el
**rezago**, la idea del módulo 07).

**🔍 Primero el rezago de una estación, Izobamba:** el promedio de la temperatura de sus 5 vecinas
más cercanas, **sin contarse a sí misma**.
""")
py("""
en_metros = temperatura.to_crs(32717)
izobamba = en_metros[en_metros["nombre"] == "IZOBAMBA"].geometry.iloc[0]
otras = en_metros[en_metros["nombre"] != "IZOBAMBA"].copy()          # sin ella: si no, se copiaría a sí misma
otras["distancia_km"] = otras.distance(izobamba) / 1000
cinco = otras.nsmallest(5, "distancia_km")[["nombre", "distancia_km", "valor"]]
display(cinco)
print(f"Rezago de Izobamba = promedio de las 5 = {cinco['valor'].mean():.2f} °C")

# Izobamba mide 11,9 °C; sus vecinas promedian 14,6 °C: está más alta que casi todas.
# Si el rezago incluyera su propio valor, el modelo vería la respuesta: eso es "fuga de información".
""")
md("**📦 Después todas las estaciones**, con la función del curso; abajo, cuánto se relaciona cada columna con la temperatura:")
ver_funcion("gg.variables_espaciales")
py("""
variables = gg.variables_espaciales("temperatura")
variables.head()

# este_km, norte_km → dónde está, en km (EPSG:32717) · altura → metros sobre el nivel del mar
# rezago → como el de Izobamba de arriba (fila 2: 14,608). Al validar, se calcula solo con las
#          estaciones de entrenamiento, para que el modelo no haga trampa
""")
py("""
variables[["valor", "este_km", "norte_km", "altura", "rezago"]].corr()["valor"].round(2).to_frame("correlación con la temperatura")

# De −1 a 1: cerca de −1 o 1, la columna dice mucho; cerca de 0, casi nada.
# altura → −0,98: a más altura, menos temperatura, casi en línea recta · rezago → 0,77
# norte_km → casi 0: ir al norte o al sur no cambia la temperatura. Con la lluvia, la altura casi no
# ayuda (pruébelo en el ✏️ de abajo)
""")
manos_a_la_obra("las variables de la lluvia", """
**Objetivo:** ver qué columnas se relacionan con la lluvia.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `VARIABLE`.

**Qué debería ver:** con la lluvia, el rezago (los vecinos) importa mucho más que la altura.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
VARIABLE = "lluvia"     # "lluvia" o "temperatura"

# --- de aquí para abajo no hace falta cambiar nada ---
mias = gg.variables_espaciales(VARIABLE)
mias[["valor", "este_km", "norte_km", "altura", "rezago"]].corr()["valor"].round(2).to_frame("correlación")
""")

# ============================================================== §6
md("""
## 6. Tres modelos: random forest, XGBoost y procesos gaussianos

| Modelo | Cómo piensa | En una frase |
| --- | --- | --- |
| Random forest | Muchos árboles que votan | Una asamblea barrial: gana la mayoría |
| XGBoost | Árboles en fila; cada uno corrige al anterior | La directiva: cada uno arregla lo que el anterior dejó mal |
| Procesos gaussianos | El kriging con más variables | El kriging que fue a la universidad: también dice qué tan seguro está |

1. **Entrenamos** cada modelo con todas las estaciones de temperatura y **predecimos** en la malla,
   con la altura real de cada punto.
2. **Una tabla** con la temperatura mínima y máxima que predijo cada uno.
""")
ver_funcion("gg.predecir_malla_ml")
py("""
inicio = time.perf_counter()
mallas = {}
for modelo in gg.MODELOS_ML:
    mallas[modelo] = gg.predecir_malla_ml("temperatura", modelo)                         # 1
print(f"Tres modelos en {time.perf_counter() - inicio:.1f} s")
pd.DataFrame({gg.NOMBRES_METODOS[m]: {"mínimo (°C)": r["prediccion"].min(),
                                      "máximo (°C)": r["prediccion"].max()}
              for m, r in mallas.items()}).round(1)                                        # 2

# Los tres llegan a unos 26 °C en lo caliente (la costa). En lo frío, el random forest se queda en
# 9,6 °C y XGBoost en 8,3: no bajan de lo más frío que vieron en una estación. Los procesos
# gaussianos bajan a 4,8 °C siguiendo la altura (ver abajo)
""")
md("""
**Los árboles no extrapolan:** la estación más alta está a 3 510 m, pero la malla llega a 4 672 m.
El random forest y XGBoost repiten lo más frío que vieron; los procesos gaussianos siguen la
tendencia y bajan más. Los dos mapas de los procesos gaussianos: la predicción y la incertidumbre.
""")
py("""
gg.mapa_kriging(mallas["procesos_gaussianos"], "prediccion")
""")
py("""
gg.mapa_kriging(mallas["procesos_gaussianos"], "incertidumbre")
""")
md("""
Los procesos gaussianos, como el kriging, dan un **mapa de incertidumbre**. Los árboles dan un
solo número por punto.
""")
manos_a_la_obra("otro modelo, otra variable", """
**Objetivo:** ver el mapa de cada modelo con la lluvia o la temperatura.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `MODELO` y `VARIABLE`.

**Qué debería ver:** el mapa de la predicción. Con `MOSTRAR = "incertidumbre"`, solo los procesos
gaussianos responden; los árboles avisan que no tienen incertidumbre.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
MODELO = "xgboost"            # "bosque", "xgboost" o "procesos_gaussianos"
VARIABLE = "lluvia"           # "lluvia" o "temperatura"
MOSTRAR = "prediccion"        # "prediccion" o "incertidumbre"

# --- de aquí para abajo no hace falta cambiar nada ---
gg.mapa_kriging(gg.predecir_malla_ml(VARIABLE, MODELO), MOSTRAR)
""")

# ============================================================== §7
md("""
## 7. La gran comparación: kriging frente a machine learning

Misma nota para todos: validación cruzada de 10 grupos. Compiten el kriging, la estación más
cercana, la **regresión kriging** (la regresión hace lo grueso con la altura; el kriging, los
acabados con lo que sobra) y los tres modelos. Se calcula para las dos variables (lo cronometramos);
primero la tabla de la lluvia y abajo la de la temperatura.
""")
ver_funcion("gg.comparar_modelos_ml")
py("""
inicio = time.perf_counter()
comparacion = {v: gg.comparar_modelos_ml(v) for v in ("lluvia", "temperatura")}
print(f"{time.perf_counter() - inicio:.0f} s")
comparacion["lluvia"][["nombre", "error_medio_absoluto"]]

# error_medio_absoluto → cuánto se equivoca cada método en promedio (mm al año), cada estación
# predicha sin verla. Más bajo = mejor
""")
py("""
comparacion["temperatura"][["nombre", "error_medio_absoluto"]]

# Lo mismo en °C. Aquí la altura cambia el orden: ganan los que la usan
""")
md("""
**La lección del día:**

- **Lluvia:** gana el **kriging**. La lluvia depende de la vertiente, no de la altura: con solo
  saber dónde está cada estación, el kriging basta.
- **Temperatura:** ganan los modelos que usan la **altura**, con menos de la mitad del error del
  kriging solo. La regresión kriging, la más simple que respeta la física, queda primera.
- La nota es de una validación **al azar**. En el módulo 09, la validación **espacial** (la nota
  honesta) pondrá a competir a todos de nuevo, Optuna los afinará y SHAP explicará a los árboles.
""")
manos_a_la_obra("bosque o recta en la regresión kriging", """
**Objetivo:** ver por qué la recta le gana al bosque cuando hay una sola variable.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `REGRESOR`.

**Qué debería ver:** la tabla de 5 métodos (solo temperatura) y la temperatura que cada regresor
predice en el punto más alto de la malla.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
REGRESOR = "recta"     # "bosque" o "recta"

# --- de aquí para abajo no hace falta cambiar nada ---
tabla = gg.comparar_metodos_temperatura()
display(tabla)
cima = tabla.attrs["punto_mas_alto"]
print(f"Cumbre de la malla ({cima['altura']:.0f} m): bosque {cima['bosque']:.1f} °C · recta {cima['recta']:.1f} °C")
gg.mapa_kriging(gg.regresion_kriging(REGRESOR), "prediccion")
""")

# ============================================================== §8
md("""
## 8. El dato real frente al modelo global

¿Para qué medir e interpolar estaciones si un modelo global da lluvia en todo el planeta? Se
compara, estación por estación.

### 8.1 Todo el país: NASA POWER

NASA POWER es un **modelo** (reanálisis MERRA-2) con celdas de unos 50 km
(`scripts/descargar_nasa_power.py`). El kriging se evalúa en validación cruzada, para que la
comparación sea justa. El error de cada fuente y el gráfico de lo medido frente a lo estimado; abajo,
cinco estaciones conocidas:
""")
ver_funcion("gg.comparar_modelo_global")
py("""
global_ = gg.comparar_modelo_global()
print({k: round(v) for k, v in global_.attrs["errores"].items()})
# El error promedio de cada fuente, en mm al año: kriging unos 340, la estación más cercana unos 390
# y el modelo global unos 580. El punto de una estación vale más que la celda de 50 km del modelo
gg.grafico_medido_estimado(global_, ["modelo_global", "kriging"], "Ecuador: medido frente a estimado")
""")
py("""
ejemplos = ["IZOBAMBA", "PUYO", "GUAYAQUIL AEROPUERTO", "ESMERALDAS-TACHINA", "CUENCA AEROPUERTO"]
global_[global_["nombre"].isin(ejemplos)][["nombre", "altitud", "medido", "modelo_global", "kriging"]].round(0)

# medido → lo que midió la estación (mm al año) · modelo_global → NASA POWER en esa celda de 50 km
# kriging → la predicción sin esa estación (validación cruzada)
# En la Amazonía el modelo se queda corto por más de la mitad (Puyo) y en la costa norte se pasa
# (Esmeraldas). Otro modelo global, ERA5, cuenta la misma historia: Izobamba 2 795 mm frente a 1 486
""")
md("""

### 8.2 Zoom a Quito: pocas estaciones y microclimas

En Quito la lluvia va del valle seco (El Quinche, unos 340 mm) a la ladera occidental (Chiriboga,
unos 3 650 mm) en pocos kilómetros. Comparamos con **CHIRPS**, un satélite corregido con estaciones,
con celdas de unos 5 km (`scripts/descargar_chirps.py`). Cuántas estaciones hay, quién gana y la
tabla de errores; abajo, lo medido frente a lo estimado, estación por estación:
""")
py("""
quito = gg.comparar_quito()
print(f"{quito.attrs['estaciones']} estaciones · gana: {quito.attrs['ganador']}")
quito

# estacion_cercana → copiar la estación más cercana: gana, con unos 240 mm de error
# kriging          → unos 280 · kriging_satelite → el kriging ayudado por CHIRPS, unos 295
# satelite         → CHIRPS solo, unos 390 · promedio → poner a todos el promedio de Quito, unos 500
""")
py("""
detalle = quito.attrs["por_estacion"]
gg.grafico_medido_estimado(detalle, ["satelite", "kriging", "estacion_cercana"],
                           "Quito: medido frente a estimado")
""")
md("""
**La lección honesta:** con tan pocas estaciones y microclimas tan fuertes, el kriging **no le
gana** a la estación más cercana. El variograma no llega a aplanarse dentro de Quito. Y CHIRPS
suaviza: se pasa en el norte seco y se queda corto en la ladera húmeda. **Hay que validar antes de
creerle al mapa.** La incertidumbre del kriging en Quito lo muestra:
""")
py("""
gg.mapa_kriging(gg.kriging("lluvia", zona="quito"), "incertidumbre")
""")
manos_a_la_obra("su estación", """
**Objetivo:** ver qué tan bien estima cada fuente una estación que usted conoce.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `NOMBRE` por parte del nombre de una estación (en mayúsculas, sin tildes).

**Qué debería ver:** lo medido, el modelo global y el kriging en esa estación.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
NOMBRE = "LOJA"

# --- de aquí para abajo no hace falta cambiar nada ---
global_[global_["nombre"].str.contains(NOMBRE)][["nombre", "altitud", "medido", "modelo_global", "kriging"]].round(0)
""")

# ============================================================== §9
md("""
## 9. Cuándo NO usar kriging

El kriging pide una variable **continua**, que existe en todo el territorio y se mide en puntos
fijos.
""")
py("""
gg.CUANDO_USAR_KRIGING
""")
md("""
Krigear delitos o ventas es un error de método: entre dos tiendas no hay una "venta intermedia".
""")

# ============================================================== §10
md("""
## 10. El agente gana un especialista

El equipo suma un cuarto especialista, **geoestadística**, con 4 herramientas de solo lectura. El
coordinador no se reescribe. Los especialistas del registro y las herramientas nuevas:
""")
py("""
for nombre in ga.ESPECIALISTAS:
    print("•", nombre)
for herramienta in HERRAMIENTAS_GEOESTADISTICA:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")
md("""
Sin clave, un modelo de ensayo deja ver la delegación:

1. **Quién pregunta:** la persona le pregunta al coordinador cuánta lluvia se estima en la EPN.
2. **A quién se la pasa:** al especialista **geoestadística**.
3. **Qué herramienta usa:** `predecir_en_punto`, con la variable, la latitud y la longitud.
4. **Qué devuelve:** la estimación con su más o menos, que el coordinador convierte en respuesta.
""")
oculto("el equipo con los dos guiones del modelo de ensayo", """
pregunta = "¿Cuánta lluvia anual se estima en la EPN y qué tan segura es la estimación?"
equipo = ga.crear_coordinador(
    ga.ModeloEnsayo.con_guion([("herramienta", "geoestadistica", {"pregunta": pregunta}),
                               ("responder", "Listo.")]),
    modelo_especialista=ga.ModeloEnsayo.con_guion([
        ("herramienta", "predecir_en_punto",
         {"variable": "lluvia", "latitud": -0.2105, "longitud": -78.4889}),
        ("responder", "Listo.")]))
""")
py("""
respuesta = ga.preguntar(equipo, pregunta, ga.nueva_conversacion(), registrar=False)
for llamada in respuesta.llamadas:
    print(f"{llamada.especialista} → {llamada.herramienta}:\\n{llamada.resumen}")
""")

# ============================================================== §11
md("""
## 11. La página del tablero

La página **08 · Geoestadística** (sección Análisis) tiene cinco pestañas: variograma, kriging e
incertidumbre, un punto, machine learning y el dato real. Aquí la abrimos con AppTest y vemos los
indicadores que dibuja:
""")
py("""
pagina = AppTest.from_file(str(RAIZ / "app" / "pages" / "08_geoestadistica.py"), default_timeout=300).run()
[(m.label, m.value) for m in pagina.metric]
""")
md("Para usarla de verdad: `streamlit run app/main.py` → **Análisis** → **08 · Geoestadística**.")

# ============================================================== §12
md("""
## 12. Errores frecuentes con el kriging

| Tema | El error frecuente | Lo correcto |
| --- | --- | --- |
| Pepita (*nugget*) | Describirla como lo que pasa **después del rango** (puntos independientes) | La pepita es la variación a distancia **casi cero**; lo de después del rango es la meseta |
| Tipo de kriging | Llamar "ordinario" a un kriging con tendencia en las coordenadas | Con tendencia en x e y es **kriging universal**; el ordinario no tiene tendencia |
| Variables como `dist` (ejemplo *meuse*) | Leerla como la distancia entre puntos | Es la **distancia al río**, una variable explicativa: esa idea es la regresión kriging (§7) |
| Modelo ajustado | Ajustar un modelo y reportar el resultado de otro | Se ajustan y comparan los tres modelos (§3.3) |
| Validación cruzada | Dejarla para después | Hecha: dejando una estación fuera (§4.4) |
| Sistema de coordenadas | Copiar el EPSG de un ejemplo de otro país | Usar el de la zona; aquí, EPSG:32717 |

La regresión kriging del §7 se ve en los variogramas: si se compara el variograma con y sin una
variable explicativa, cuando una variable explica parte de la variación, el variograma de los residuos baja.

**Cómo lo comprobamos:**

1. **Las estaciones de temperatura:** su ubicación, su valor y su altura.
2. **Los residuos:** lo que queda de la temperatura después de quitarle lo que explica la altura (una
   recta).
3. **Dos variogramas** (esférico): el de la temperatura y el de los residuos, con su meseta y su
   rango. Si la altura explica, la meseta de los residuos es mucho menor.
""")
oculto("el variograma de la temperatura y el de sus residuos", """
from geoia.geoestadistica import _ajustar, _xy_z, _regresor

# ── 1. Ubicación, valor y altura de las estaciones ──
xy, z = _xy_z("temperatura", "pais")
altura = gg.cargar_estaciones("temperatura")[["altitud"]].to_numpy()
# ── 2. Los residuos: la temperatura menos lo que explica la altura ──
residuos = z - _regresor("recta").fit(altura, z).predict(altura)
# ── 3. Los dos variogramas, lado a lado ──
pd.DataFrame([{"variograma de": "la temperatura", **{k: _ajustar(xy, z, "esferico", 10)[k] for k in ("meseta_total", "rango_km")}},
              {"variograma de": "los residuos (sin la altura)", **{k: _ajustar(xy, residuos, "esferico", 10)[k] for k in ("meseta_total", "rango_km")}}]).round(2)
""")

# ============================================================== §13 · Taller
md("""
## 13. 🧩 Taller (en casa): ¿cuánto llueve donde no hay estación?

Responda con lo que aprendió. La revisión dice ✔ / ✘ sin revelar el valor:
""")
py("""
for clave, pregunta in gg.PREGUNTAS_TALLER.items():
    print(f"{clave}: {pregunta}")
""")
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Cada respuesta sale de una función del curso.")
    py("""
RESPUESTAS = {
    "taller_1": gg.variograma("lluvia")["rango_km"],
    "taller_2": -gg.tendencia("temperatura", "altura")["pendiente"],
    "taller_3": gg.validacion_cruzada("lluvia").attrs["resumen"].set_index("metodo").loc["kriging", "error_medio_absoluto"],
    "taller_4": "estacion mas cercana" if gg.comparar_quito().attrs["ganador"] == "estacion_cercana" else gg.comparar_quito().attrs["ganador"].replace("_", " "),
    "taller_5": gg.predecir_en_punto("lluvia", *gg.EPN)["prediccion"],
    "taller_6": gg.comparar_modelos_ml("temperatura").attrs["ganador"].replace("_", " "),
}
""")
else:
    py("""
RESPUESTAS = {
    "taller_1": ...,   # ✏️ rango en km
    "taller_2": ...,   # ✏️ °C que baja por cada 1 000 m (positivo)
    "taller_3": ...,   # ✏️ error medio absoluto del kriging, en mm
    "taller_4": ...,   # ✏️ "kriging", "estacion mas cercana", "kriging satelite", "satelite" o "promedio"
    "taller_5": ...,   # ✏️ lluvia anual estimada en la EPN, en mm
    "taller_6": ...,   # ✏️ "kriging", "regresion kriging", "bosque", "xgboost" o "procesos gaussianos"
}
""")
py("""
for ejercicio, respuesta in RESPUESTAS.items():
    gg.revisar(ejercicio, respuesta)
""")

md("""
## Cierre

El kriging estima donde no se midió **y dice qué tan seguro está**: ese mapa de incertidumbre es
el mensaje central. Con la ubicación como columnas, el machine learning entra en escena: cuando
solo importa **dónde** (la lluvia), gana el kriging; cuando hay una variable que explica (la
altura), ganan los modelos que la usan. Los árboles no extrapolan; los procesos gaussianos sí, y
además dan incertidumbre. Con datos reales vimos que el modelo global y el satélite no reemplazan
a la estación. **Mañana (módulo 09):** la validación espacial, Optuna y SHAP ponen a competir a
todos con la nota honesta. **Fuera de alcance:** kriging de bloques, cokriging y simulación.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
nombre = "08_geoestadistica_soluciones.ipynb" if SOLUCIONES else "08_geoestadistica.ipynb"
destino = RAIZ / "notebooks" / nombre
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
