"""Genera notebooks/07_estadistica.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_07.py .
    python scripts/construir_cuaderno_07.py . soluciones

Rehecho el 13 dic 2026 con el estilo del módulo 05 (y del 06 rehecho):
- Una idea por celda. Cada función nueva se explica la primera vez, con cada argumento.
- Primero se ve cómo vienen los datos (🗂️ con filas reales); después se calcula a mano; recién al
  final, la función del curso y una tabla de qué agrega.
- 🔍 Primero con poquitos (mallas de 3 × 3 y 10 × 10, siete zonas A–G, diez puntos) y 📦 después
  con todos (las 1 021 parroquias, los 1 488 cajeros de Quito, el ECU 911).
- Métodos: autocorrelación y escala, matriz de pesos, I de Moran (con el barajado a mano), LISA,
  Getis-Ord, vecino más cercano, DBSCAN y HDBSCAN. El variograma y el kriging van en el 08.
- Los mapas de las parroquias se dibujan con los bordes simplificados: sin eso, cada mapa pesaba
  80 MB y el cuaderno no se podía subir a GitHub.
- La clase dura 2 h 30: §1 a §6 en clase; los «Manos a la obra», el agente y el taller, en casa.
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
# Módulo 07 · Estadística espacial

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 07. Las definiciones (qué es la autocorrelación, la
matriz de pesos, Moran, LISA, Getis-Ord, el vecino más cercano, DBSCAN y HDBSCAN) están en la
presentación; aquí está **cómo se hace**. Cada lámina dice a qué sección venir (📓 **Cuaderno §N**).

| § | Sección | La pregunta | ✏️ En casa |
| --- | --- | --- | --- |
| 0 | Preparar el entorno | — | — |
| 1 | ¿Patrón o azar? | ¿Lo cercano se parece? | ✏️ Cambie el patrón |
| 2 | ¿Quién es mi vecino? | ¿Con quién comparo cada zona? | — |
| 3 | El I de Moran | **¿Hay** agrupamiento en todo el mapa? | ✏️ Moran de su delito |
| 4 | LISA y Getis-Ord | **¿Dónde** están las zonas calientes? | ✏️ Las zonas calientes de su delito |
| 5 | Grupos de puntos | ¿Los **puntos** se agrupan y en qué grupos? | ✏️ Cambie la distancia |
| 6 | El Ecuador real: ECU 911 | ¿Pasa lo mismo con datos reales? | — |
| 7 | 🧩 Taller | — | 🧩 Con revisión automática |

**Cómo leer este cuaderno:** cada método empieza con un ejemplo pequeño (🔍) que se puede mirar
entero: una malla, **siete zonas de la A a la G** o diez puntos. Después, los datos de verdad (📦).
Antes de cada función del curso, el mismo cálculo se hace a mano. Cada función se explica **la
primera vez** que aparece.

**Los datos:** incidentes **simulados** (módulo 02) con la población del **Censo 2022** por
parroquia, para aprender sin riesgos; y datos **reales**: la densidad de Quito (Censo 2022), los
**cajeros** de Quito (Data Points) y las emergencias del **ECU 911** en 2022 (datos abiertos).
""")

# ══════════════════════════════════════════════════════════════════════════ §0
md("""
## 0. Preparar el entorno

| Librería | Para qué sirve hoy |
| --- | --- |
| `libpysal` | La matriz de pesos: quién es vecino de quién (§2) |
| `esda` | Las pruebas: Moran, LISA y Getis-Ord (§3–§4) |
| `scikit-learn` | El vecino más cercano, DBSCAN y HDBSCAN (§5) |
| `geoia.estadistica` (`ge`) | Las funciones del curso: lo mismo con las 1 021 parroquias |
""")
py(r'''
import warnings

import esda
import geopandas as gpd
import libpysal
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from shapely.geometry import box

from geoia import estadistica as ge
from geoia import operaciones as go
from geoia import tratamiento as gt

warnings.filterwarnings("ignore")                 # sin avisos técnicos


def ver_codigo(funcion):                          # muestra, con colores, el código de una función del curso
    import inspect
    from IPython.display import Markdown
    return Markdown("```python\n" + inspect.getsource(funcion) + "\n```")


# Los incidentes simulados y los cajeros vienen en Data Points (no es pública)
if not (go.CARPETA_DATA_POINTS / "Delitos ECU.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
''')

# ══════════════════════════════════════════════════════════════════════════ §1
md("""
## 1. ¿Patrón o azar?

### 1.1 🔍 Tres patrones en una malla

**Qué queremos:** ver los tres patrones de la presentación y el número que los distingue.

1. **Una malla inventada** de 10 × 10 celdas → `ge.malla_ejemplo` (no es un lugar real).
2. **Dibujar las tres** una al lado de la otra.
3. **Su I de Moran** → `ge.moran_global`. Se explica en el §3; por ahora basta saber que es
   positivo si se agrupan, negativo si alternan y cerca de 0 si es azar.
""")
py(r'''
# 1 · Una malla: así viene
agrupada = ge.malla_ejemplo(
    "agrupado",                                   # "agrupado", "ajedrez" o "azar"
    lado=10,                                      # celdas por lado: 10 × 10 = 100 celdas
)

# 🗂️ MALLA: 100 filas, una por celda (cuadrados de 1 km, en metros: EPSG:32717)
#     fila  columna  valor  geometry
#     0     0        0.11   POLYGON (…)
#   · valor: el dato inventado de cada celda
agrupada.head(3)
''')
py(r'''
# 2 · Las tres mallas, una al lado de la otra
ajedrez = ge.malla_ejemplo("ajedrez")
azar = ge.malla_ejemplo("azar")

figura, ejes = plt.subplots(1, 3, figsize=(12, 4))   # una figura con 3 dibujos en fila
agrupada.plot(column="valor", cmap="RdYlBu_r", ax=ejes[0])   # ax: en cuál de los tres dibujos
ajedrez.plot(column="valor", cmap="RdYlBu_r", ax=ejes[1])
azar.plot(column="valor", cmap="RdYlBu_r", ax=ejes[2])
ejes[0].set_title("agrupado")
ejes[1].set_title("ajedrez")
ejes[2].set_title("azar")
for eje in ejes:
    eje.set_axis_off()                            # sin los números de los ejes
plt.show()
''')
py(r'''
# 3 · Su I de Moran
for nombre, malla in [("agrupado", agrupada), ("ajedrez", ajedrez), ("azar", azar)]:
    prueba = ge.moran_global(
        malla,                                    # la tabla
        "valor",                                  # la columna que se mide
        "torre",                                  # quién es vecino: las que comparten un lado (§2)
    )
    print(f"{nombre:9} → I = {prueba['I']:.2f}")

# agrupado → 0,90: cada celda se parece a sus vecinas
# ajedrez  → −1: cada celda es lo contrario de sus vecinas (el mínimo posible)
# azar     → casi 0: los vecinos no dicen nada
''')

md("""
### 1.2 La escala: el mismo dato con zonas chicas y grandes

**Qué queremos:** ver que el resultado depende del tamaño de las zonas. Un dato **real**: la
densidad de población de Quito urbano (Censo 2022) por **sector** (4 758, chicos) y por **zona**
(504, grandes).
""")
py(r'''
por_sector = ge.densidad_quito("sector")          # "sector" o "zona"
por_zona = ge.densidad_quito("zona")

# 🗂️ DENSIDAD POR ZONA: 504 filas, una por zona censal
#     codigo_zona  poblacion  area_km2  densidad  geometry
#   · densidad = poblacion ÷ area_km2 (personas por km²)
por_zona.head(3)
''')
py(r'''
for nivel, tabla in [("sector", por_sector), ("zona", por_zona)]:
    prueba = ge.moran_global(tabla, "densidad")   # sin criterio: usa la reina (§2)
    print(f"{nivel:6} → {len(tabla):5} áreas · I = {prueba['I']:.2f}")

# sector → 0,50 · zona → 0,45: al juntar sectores se promedian vecinos distintos.
# El número depende de la escala: se elige y se dice.
''')
py(r'''
por_zona.explore(
    column="densidad",
    scheme="quantiles",                           # 5 grupos con la misma cantidad de zonas (módulo 02)
    k=5,
    cmap="YlOrRd",                                # amarillo = poca gente, rojo = mucha
    tooltip=["codigo_zona", "poblacion", "densidad"],
)
''')
manos_a_la_obra("cambie el patrón", """
**Objetivo:** ver cómo responde el I de Moran al patrón y al tamaño de la malla.

1. Ejecute la celda tal como está.
2. Cambie `PATRON` y `LADO`.

**Qué debería ver:** "agrupado" siempre positivo, "ajedrez" siempre −1 y "azar" cerca de 0.
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
PATRON = "agrupado"   # "agrupado", "ajedrez" o "azar"
LADO = 10             # de 2 a 50

# --- de aquí para abajo no hace falta cambiar nada ---
mia = ge.malla_ejemplo(PATRON, LADO)
print(ge.moran_global(mia, "valor", "torre")["interpretacion"])
''')

# ══════════════════════════════════════════════════════════════════════════ §2
md("""
## 2. ¿Quién es mi vecino? La matriz de pesos

### 2.1 🔍 Torre, alfil y reina en una malla de 3 × 3

**Qué queremos:** contar los vecinos de la celda del centro (la 4) y de una esquina (la 0) con cada
criterio. Las celdas se numeran así:

```
6 7 8
3 4 5
0 1 2
```

1. **Torre** → `libpysal.weights.Rook`: vecinas las que comparten un **lado**.
2. **Reina** → `libpysal.weights.Queen`: lado **o** esquina.
3. **Alfil** → solo esquina: las de la reina que no son de la torre.
""")
py(r'''
malla = ge.malla_ejemplo(lado=3)                  # 3 × 3 = 9 celdas

# 1 · Torre
torre = libpysal.weights.Rook.from_dataframe(
    malla,                                        # la tabla con los polígonos
)
print("Torre · vecinas del centro:  ", torre.neighbors[4])   # .neighbors[i]: la lista de vecinas de la celda i
print("Torre · vecinas de la esquina:", torre.neighbors[0])

# 2 · Reina
reina_malla = libpysal.weights.Queen.from_dataframe(malla)
print("Reina · vecinas del centro:  ", reina_malla.neighbors[4])
print("Reina · vecinas de la esquina:", reina_malla.neighbors[0])
''')
py(r'''
# 3 · Alfil: las de la reina que no están en la torre
alfil_centro = set(reina_malla.neighbors[4]) - set(torre.neighbors[4])   # set: conjunto; − : quitar
alfil_esquina = set(reina_malla.neighbors[0]) - set(torre.neighbors[0])
print("Alfil · vecinas del centro:  ", sorted(alfil_centro))
print("Alfil · vecinas de la esquina:", sorted(alfil_esquina))

# centro → torre 4, alfil 4, reina 8 · esquina → torre 2, alfil 1, reina 3
''')

md("""
### 2.2 🔍 Siete zonas: la matriz de pesos entera

**Qué queremos:** siete zonas cuadradas, de la A a la G, cada una con su **tasa**. Son tan pocas que
la matriz de pesos se ve completa.

1. **Armar las zonas** → `box(oeste, sur, este, norte)` dibuja un cuadrado.
2. **Dibujarlas** con su tasa.
3. **La matriz con unos y ceros** → un 1 si las dos zonas se tocan.
4. **Estandarizarla por filas** → cada fila suma 1, para que una zona con cinco vecinas no pese más
   que una con dos.
""")
py(r'''
# 1 · Las siete zonas
siete = gpd.GeoDataFrame(
    {
        "zona": ["A", "B", "C", "D", "E", "F", "G"],
        "tasa": [10.0, 12.0, 30.0, 8.0, 26.0, 28.0, 35.0],   # con decimales: esda los pide así
    },
    geometry=[
        box(0, 1, 1, 2),                          # A: box(oeste, sur, este, norte), arriba a la izquierda
        box(1, 1, 2, 2),                          # B
        box(2, 1, 3, 2),                          # C
        box(0, 0, 1, 1),                          # D: abajo
        box(1, 0, 2, 1),                          # E
        box(2, 0, 3, 1),                          # F
        box(3, 1, 4, 2),                          # G: a la derecha de C
    ],
).set_index("zona")                               # la letra como nombre de cada fila
siete
''')
py(r'''
# 2 · El dibujo: cada zona con su letra y su tasa
eje = siete.plot(column="tasa", cmap="YlOrRd", edgecolor="white", linewidth=3, figsize=(6, 3))
for zona, fila in siete.iterrows():               # iterrows: recorre la tabla fila por fila
    centro = fila.geometry.centroid               # el centro del cuadrado, para escribir ahí
    eje.annotate(f"{zona}\n{fila['tasa']:.0f}", (centro.x, centro.y), ha="center", va="center")
eje.set_axis_off()
plt.show()

# Arriba: A B C G · abajo: D E F. Las altas (C, E, F, G) están a la derecha.
''')
py(r'''
# 3 · La matriz con unos y ceros (criterio reina)
reina = libpysal.weights.Queen.from_dataframe(
    siete,
    use_index=True,                               # que use las letras como nombres
)
unos, nombres = reina.full()                      # full(): la matriz completa y los nombres de filas y columnas
pd.DataFrame(unos, index=nombres, columns=nombres).astype(int)

# fila B → 1 en A, C, D, E y F: B toca a cinco zonas (por lado o por esquina)
# fila G → solo C y F: G está en la orilla. La matriz es simétrica: si B toca a C, C toca a B
''')
py(r'''
# 4 · Estandarizada por filas
reina.transform = "r"                             # "r" = por filas: cada vecina pesa 1 ÷ número de vecinas
pesos, nombres = reina.full()
pd.DataFrame(pesos, index=nombres, columns=nombres).round(2)

# fila B → 0,2 en cada una de sus 5 vecinas · fila G → 0,5 en C y 0,5 en F
''')

md("""
### 2.3 📦 Las parroquias: cómo viene la tasa

**Qué queremos:** la **tasa** de incidentes por 100 000 habitantes de cada parroquia de Ecuador
continental. Junta dos tablas:

1. **Los incidentes** (simulados, módulo 02), contados por parroquia.
2. **La población** del Censo 2022 por parroquia.
3. **La tasa** = incidentes ÷ población × 100 000, para comparar parroquias grandes y chicas.

Galápagos queda fuera: no tiene vecinas.
""")
ver_funcion("ge.tasa_por_parroquia")
py(r'''
zonas = ge.tasa_por_parroquia()                   # sin argumentos: todos los delitos

# 🗂️ TASA POR PARROQUIA: una fila por parroquia de Ecuador continental
#     codigo_parroquia  nombre_visible  canton    provincia  incidentes  poblacion  tasa    geometry
#     "020150"          Guaranda        GUARANDA  BOLIVAR    402         62611      642.06  POLYGON (…)
print("Parroquias:", len(zonas))
print("Sin unir:  ", zonas.attrs["sin_unir"])     # parroquias del censo que no están en el mapa del INEC de 2012
zonas.head(3)
''')
py(r'''
# La tasa de Cumbayá, a mano
cumbaya = zonas[zonas["codigo_parroquia"] == "170157"]   # el código de Cumbayá
incidentes = cumbaya["incidentes"].iloc[0]
poblacion = cumbaya["poblacion"].iloc[0]
print(f"{incidentes} ÷ {poblacion} × 100 000 = {incidentes / poblacion * 100_000:.0f}")
print(f"La tabla dice: {cumbaya['tasa'].iloc[0]:.0f}")
''')
py(r'''
# Sus vecinas: las parroquias que tocan su borde (touches, módulo 02)
vecinas = zonas[zonas.touches(cumbaya.geometry.iloc[0])]
print(vecinas["nombre_visible"].tolist())

mapa = vecinas.explore(color="#2c5d8a")           # azul: las vecinas
cumbaya.explore(m=mapa, color="#c0392b")          # rojo: Cumbayá, encima

# La matriz de pesos de las parroquias es esta misma pregunta, para las 1 021 a la vez.
''')
md("""
**Cinco criterios de vecindad en las parroquias.** `ge.comparar_criterios` arma la matriz con cada
uno y cuenta cuántas vecinas tiene cada parroquia.
""")
py(r'''
criterios = ge.comparar_criterios(zonas)
criterios[["criterio", "parametro", "vecinos_media", "vecinos_min", "vecinos_max", "islas"]]

# vecinos_media → cuántas vecinas tiene una parroquia, en promedio
# islas         → parroquias sin ninguna vecina: no se pueden comparar con nadie
# reina estricta → Cuenca urbana y Huaquillas quedan solas: el mapa del INEC tiene rendijas. Con
#                  10 m de tolerancia («reina») solo quedan las islas de verdad: Jambelí y Puná
# knn            → siempre las 5 más cercanas: nunca hay islas, aunque la quinta esté lejísimos
# distancia      → todas a menos de 10 km: las parroquias grandes se quedan solas (381 islas)
''')

# ══════════════════════════════════════════════════════════════════════════ §3
md("""
## 3. El I de Moran: ¿los vecinos se parecen?

### 3.1 🔍 A mano, con las siete zonas

**Qué queremos:** el I de Moran de las siete zonas, paso a paso.

1. **`z`:** cuánto se aleja la tasa de cada zona del promedio (+ arriba, − abajo).
2. **Sus vecinas:** el promedio de `z` en sus vecinas → `libpysal.weights.lag_spatial`, con la
   matriz por filas de 2.2.
3. **El producto** `z × sus vecinas`: positivo si la zona se parece a sus vecinas; negativo si es
   distinta.
4. **El I** = la suma de los productos ÷ la suma de los `z²`.
""")
py(r'''
# 1 · z: la distancia al promedio
promedio = siete["tasa"].mean()
z = siete["tasa"] - promedio
print(f"Promedio: {promedio:.1f}")

# 2 · El promedio de z en las vecinas
sus_vecinas = libpysal.weights.lag_spatial(
    reina,                                        # la matriz por filas
    z,                                            # el valor que se promedia
)
sus_vecinas = pd.Series(sus_vecinas, index=z.index)   # con las letras, para leerlo

# 3 · El producto
a_mano = pd.DataFrame({
    "tasa": siete["tasa"],
    "z": z,
    "sus vecinas": sus_vecinas,
    "producto": z * sus_vecinas,
})
a_mano.round(1)

# G → alta (13,7) entre vecinas altas: producto grande y positivo. A y D → bajas entre bajas:
# también positivo. E → alta (4,7) entre vecinas bajas (−3,7): producto NEGATIVO, es distinta
''')
py(r'''
# 4 · El I
I_a_mano = a_mano["producto"].sum() / (z ** 2).sum()
print(f"I a mano: {I_a_mano:.2f}")

# 0,41: positivo. En general, las zonas se parecen a sus vecinas.
''')

md("""
### 3.2 🔍 ¿Puede ser casualidad? Barajar

**Qué queremos:** saber si 0,41 es mucho. La idea: **barajar** las tasas (ponerlas en otras zonas al
azar) y volver a calcular el I. Si casi nunca sale tan alto, no es casualidad.

1. **Una barajada** → `np.random.default_rng(1).permutation` reordena las tasas al azar.
2. **999 barajadas** → contar cuántas dan un I igual o mayor que 0,41.
3. **El p-valor** = (esas veces + 1) ÷ 1 000.
4. **Lo mismo con `esda.Moran`**, la librería.
""")
py(r'''
# 1 · Una barajada
generador = np.random.default_rng(1)              # el generador de azar; el 1 hace que siempre salga igual
barajado = generador.permutation(z.values)        # las mismas 7 tasas, en otro orden
print("Barajado:", barajado.round(1))

vecinas_b = libpysal.weights.lag_spatial(reina, barajado)
I_barajado = (barajado * vecinas_b).sum() / (barajado ** 2).sum()
print(f"I con las tasas barajadas: {I_barajado:.2f}")
''')
py(r'''
# 2 · 999 barajadas
veces_igual_o_mayor = 0
for vuelta in range(999):
    barajado = generador.permutation(z.values)
    vecinas_b = libpysal.weights.lag_spatial(reina, barajado)
    I_barajado = (barajado * vecinas_b).sum() / (barajado ** 2).sum()
    if I_barajado >= I_a_mano:
        veces_igual_o_mayor = veces_igual_o_mayor + 1

# 3 · El p-valor
p_valor = (veces_igual_o_mayor + 1) / 1000
print(f"Veces que el azar igualó o superó 0,41: {veces_igual_o_mayor} de 999")
print(f"p-valor: {p_valor:.3f}")

# p ≈ 0,02: solo unas 20 de 1 000 barajadas se agruparon tanto. Es poco probable que sea casualidad.
''')
py(r'''
# 4 · Lo mismo con esda
prueba = esda.Moran(
    siete["tasa"],                                # el valor
    reina,                                        # la matriz de pesos
    permutations=999,                             # cuántas barajadas
)
print(f"I = {prueba.I:.2f} · p-valor = {prueba.p_sim:.3f}")   # p_sim: el p-valor de las barajadas

# El mismo I. El p cambia un poco en cada corrida: las barajadas son al azar.
''')

md("""
### 3.3 📦 Con las 1 021 parroquias

`ge.moran_global` hace lo de 3.1 y 3.2 con todas las parroquias. Además:

| Qué agrega | Para qué |
| --- | --- |
| Arma la matriz con la reina y 10 m de tolerancia | Tapa las rendijas del mapa del INEC (2.3) |
| Deja fuera las islas (Jambelí y Puná) | Una zona sin vecinas no se puede comparar |
| `tipo_delito=` y `variable=` | Probar otro delito, o el conteo en vez de la tasa |
| `interpretacion` | Explica el resultado en una frase |
""")
ver_funcion("ge.moran_global")
py(r'''
resultado = ge.moran_global()                     # sin argumentos: la tasa de todas las parroquias, con la reina
print(resultado["interpretacion"])
pd.Series(resultado)

# I → 0,18: positivo y débil (el máximo es 1) · esperado → lo que daría el azar (casi 0)
# p_valor → 0,001: ninguna de 999 barajadas se agrupó tanto · islas_excluidas → Jambelí y Puná
''')
md("""
### 3.4 Tasa, no conteo

**Qué queremos:** ver por qué siempre se usa la **tasa**. La misma prueba con la tasa y con el
número de incidentes.
""")
py(r'''
for variable in ["tasa", "incidentes"]:
    prueba = ge.moran_global(variable=variable)
    print(f"{variable:10} → I = {prueba['I']:.2f} · p = {prueba['p_valor']:.3f}")

# tasa       → 0,18: se agrupa
# incidentes → casi 0: el conteo sigue a la gente (Quito y Guayaquil tienen miles; sus vecinas
#              rurales, casi nada). Por eso, siempre tasas.
''')
md("""
### 3.5 El diagrama de dispersión de Moran

Las columnas `z` y `sus vecinas` de 3.1, ahora para las 1 021 parroquias: cada punto es una
parroquia. La pendiente de la recta es el I. Los cuatro cuadrantes son los de LISA (§4).
""")
py(r'''
ge.diagrama_moran()
''')
manos_a_la_obra("Moran de su delito", """
**Objetivo:** probar si un tipo de delito se agrupa más que el total.

1. Ejecute la celda tal como está.
2. Cambie `DELITO` (la lista: `go.tipos_de_delito()`) y `CRITERIO`.

**Qué debería ver:** el I, el p-valor y una frase que lo explica.
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
DELITO = "ROBO A PERSONAS"
CRITERIO = "reina"        # "reina", "torre", "knn" o "distancia"

# --- de aquí para abajo no hace falta cambiar nada ---
print(ge.moran_global(tipo_delito=DELITO, criterio=CRITERIO)["interpretacion"])
''')

# ══════════════════════════════════════════════════════════════════════════ §4
md("""
## 4. ¿Dónde? LISA y Getis-Ord

### 4.1 🔍 LISA a mano, con las siete zonas

**Qué queremos:** Moran dio **un** número para todo el mapa. LISA da uno **por zona** y la pone en
un cuadrante según su `z` y el de sus vecinas (las columnas de 3.1).

1. **El cuadrante** → con los signos de `z` y de `sus vecinas`.
2. **Su prueba** → `esda.Moran_Local` baraja zona por zona y da un p-valor para cada una.
""")
py(r'''
# 1 · El cuadrante, con los signos
cuadrantes = []
for zona in siete.index:
    propia = z[zona]
    vecindario = sus_vecinas[zona]
    if propia > 0 and vecindario > 0:
        cuadrantes.append("Alto-Alto")            # alta entre altas: zona caliente
    elif propia < 0 and vecindario < 0:
        cuadrantes.append("Bajo-Bajo")            # baja entre bajas: zona fría
    elif propia > 0 and vecindario < 0:
        cuadrantes.append("Alto-Bajo")            # alta entre bajas: atípica
    else:
        cuadrantes.append("Bajo-Alto")            # baja entre altas: atípica
a_mano["cuadrante"] = cuadrantes
a_mano[["tasa", "z", "sus vecinas", "cuadrante"]].round(1)
''')
py(r'''
# 2 · La prueba de cada zona
local = esda.Moran_Local(
    siete["tasa"],
    reina,
    permutations=999,
    seed=1,                                       # la semilla: que salga igual cada vez
)
a_mano["p_valor"] = local.p_sim                   # un p-valor por zona
a_mano[["tasa", "cuadrante", "p_valor"]]

# C y G → Alto-Alto: el foco caliente, a la derecha · A, B y D → Bajo-Bajo: el rincón frío
# E → Alto-Bajo: alta entre vecinas bajas (el producto negativo de 3.1)
# p_valor < 0,05 → el cuadrante no parece casualidad; las demás quedan grises en el mapa
''')

md("""
### 4.2 📦 LISA en las parroquias

`ge.lisa` hace lo de 4.1 con todas las parroquias (con la matriz de 3.3) y les pone el grupo
«No significativa» a las de p ≥ 0,05.
""")
ver_funcion("ge.lisa")
py(r'''
locales = ge.lisa()

# 🗂️ LISA: la tabla de 2.3 con dos columnas más
#   · grupo   = Alto-Alto, Bajo-Bajo, Alto-Bajo, Bajo-Alto o No significativa
#   · p_valor = la prueba de cada parroquia
locales.attrs["conteo"]                           # cuántas parroquias en cada grupo

# Alto-Alto → caliente · Bajo-Bajo → fría · Alto-Bajo, Bajo-Alto → atípicas
# No significativa → el parecido (o la diferencia) podría ser casualidad
''')
py(r'''
# El mapa. Los bordes de 1 021 parroquias pesan mucho: se simplifican para dibujar
livianas = locales.copy()
livianas["geometry"] = locales.simplify(0.003)    # simplify: menos puntos en cada borde (0,003° ≈ 300 m)
ge.mapa_local(livianas)                           # los colores fijos del curso y la leyenda
''')
md("""
### 4.3 Cuidado: muchas pruebas a la vez

Se hizo **una prueba por parroquia**. Al 5 %, unas 50 de 1 021 salen «significativas» por puro
azar. La corrección por **tasa de falsos descubrimientos** (FDR) exige más a cada una.
""")
py(r'''
corregido = ge.lisa(
    corregir=True,                                # True: aplica la corrección por falsos descubrimientos
)
print("Significativas sin corregir:", locales.attrs["significativas_sin_corregir"])
print("Significativas corregidas:  ", corregido.attrs["significativas_fdr"])

# 193 sin corregir; 10 corregidas: solo quedan las que resisten la duda del azar.
''')

md("""
### 4.4 🔍 Getis-Ord Gi*, con las siete zonas

**Qué queremos:** Getis-Ord mira la zona **junto** con sus vecinas: si ese grupo suma mucho más que
el promedio, es **caliente**; si suma mucho menos, **fría**. No marca atípicas.
""")
py(r'''
gi = esda.G_Local(
    siete["tasa"],
    reina,
    star=True,                                    # star=True: la zona cuenta junto a sus vecinas (Gi*)
    permutations=999,
    seed=1,
)
a_mano["Gi*"] = gi.Zs                             # + caliente, − fría
a_mano["p_Gi*"] = gi.p_sim
a_mano[["tasa", "cuadrante", "Gi*", "p_Gi*"]].round(3)

# C y F → calientes (Gi* positivo, p = 0,001) · A y D → frías (negativo, p = 0,001)
# G, con solo dos vecinas, no alcanza (p ≈ 0,07). E → LISA la marca atípica; Gi* no.
''')
md("""
### 4.5 📦 Getis-Ord en las parroquias
""")
ver_funcion("ge.getis_ord")
py(r'''
getis = ge.getis_ord()
print(getis.attrs["conteo"])

livianas = getis.copy()
livianas["geometry"] = getis.simplify(0.003)
ge.mapa_local(livianas)
''')
manos_a_la_obra("las zonas calientes de su delito", """
**Objetivo:** encontrar dónde se concentra un tipo de delito.

1. Ejecute la celda tal como está.
2. Cambie `DELITO`, `METODO` y `CORREGIR`.

**Qué debería ver:** cuántas parroquias hay en cada grupo y las 5 calientes con la tasa más alta.
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
DELITO = "ROBO A PERSONAS"
METODO = "lisa"      # "lisa" o "getis"
CORREGIR = False     # True para la corrección por falsos descubrimientos

# --- de aquí para abajo no hace falta cambiar nada ---
if METODO == "lisa":
    mio = ge.lisa(tipo_delito=DELITO, corregir=CORREGIR)
else:
    mio = ge.getis_ord(tipo_delito=DELITO, corregir=CORREGIR)
print(mio.attrs["conteo"])
calientes = mio[mio["grupo"].isin(["Alto-Alto", "Caliente"])]
calientes = calientes.sort_values("tasa", ascending=False).head()
calientes[["nombre_visible", "canton", "incidentes", "poblacion", "tasa"]]
''')

# ══════════════════════════════════════════════════════════════════════════ §5
md("""
## 5. Grupos de puntos: vecino más cercano, DBSCAN y HDBSCAN

Hasta aquí, **zonas** con un valor. Ahora, **puntos** sueltos: no hay tasa ni vecinas por borde;
solo distancias. Tres preguntas:

| Pregunta | Método |
| --- | --- |
| ¿Los puntos se agrupan, o están repartidos al azar? | **Vecino más cercano** (índice R) |
| ¿Qué grupos hay, si digo qué tan cerca es «juntos»? | **DBSCAN** |
| ¿Y si no sé qué distancia poner? | **HDBSCAN** |

### 5.1 🔍 Diez puntos inventados
""")
py(r'''
diez = np.array([
    [0, 0], [0, 1], [1, 0], [1, 1],               # un montón de 4
    [10, 10], [10, 11], [11, 10], [11, 11],       # otro montón de 4
    [50, 0], [0, 50],                             # dos sueltos
])

plt.scatter(diez[:, 0], diez[:, 1], s=80)         # [:, 0] = la columna x · [:, 1] = la columna y
plt.title("Diez puntos")
plt.show()
''')
md("""
### 5.2 🔍 El vecino más cercano, con los diez puntos

**Qué queremos:** para cada punto, la distancia a su vecino más cercano →
`NearestNeighbors(n_neighbors=2)`. Se piden **2** porque el más cercano de cada punto es él mismo
(a distancia 0); el segundo es el vecino de verdad.
""")
py(r'''
from sklearn.neighbors import NearestNeighbors

buscador = NearestNeighbors(
    n_neighbors=2,                                # él mismo + su vecino más cercano
).fit(diez)                                       # fit: aprende dónde está cada punto
distancias, _ = buscador.kneighbors(diez)         # para cada punto: las 2 distancias (y quiénes son: _)
al_vecino = distancias[:, 1]                      # la segunda columna: la distancia al vecino de verdad
print(al_vecino.round(1))

# Los 8 de los montones tienen su vecino a 1; los 2 sueltos, a 40 o más.
''')

md("""
### 5.3 📦 Un caso real: los cajeros de Quito urbano

**Qué queremos:** saber si los cajeros automáticos de Quito se agrupan.

1. **Cómo vienen** → `gt.cargar_cajeros()` (módulo 03): un registro por cajero **y por mes**.
2. **Un punto por cajero** → quitar los meses repetidos.
3. **Solo Quito urbano** y **en metros** (EPSG:32717), para medir distancias.
4. **La distancia al vecino más cercano**, como en 5.2.
5. **El índice R** = la distancia promedio observada ÷ la que habría si estuvieran al azar.
   **R < 1**: agrupados · **R ≈ 1**: azar · **R > 1**: repartidos parejo.
""")
py(r'''
# 1 · Cómo vienen
registros = gt.cargar_cajeros()

# 🗂️ CAJEROS: 25 028 filas, una por cajero y mes (4 meses de 2020). Columnas que se usan:
#     id_cajero              institucion      nombre_cajero   direccion                         geometry
#     "BANCO GUAYAQUIL-7851" BANCO GUAYAQUIL  10 DE AGOSTO    AV. 10 DE AGOSTO Y CUERO Y CAICEDO  POINT (-78.494 -0.192)
print("Registros:", len(registros))
registros[["id_cajero", "institucion", "nombre_cajero", "direccion", "geometry"]].head(3)
''')
py(r'''
# 2 · Un punto por cajero
cajeros = registros.drop_duplicates(subset="id_cajero")   # se queda con la primera fila de cada cajero

# 3 · Solo Quito urbano, en metros
quito = ge.densidad_quito("zona").union_all()     # el contorno de Quito urbano: todas sus zonas juntas
cajeros = cajeros[cajeros.within(quito)]          # within: los que caen adentro (módulo 02)
cajeros = cajeros.to_crs(32717)
print("Cajeros en Quito urbano:", len(cajeros))
print(cajeros["institucion"].value_counts().head())
''')
py(r'''
# 4 · La distancia al vecino más cercano
xy = np.column_stack([cajeros.geometry.x, cajeros.geometry.y])   # una tabla de dos columnas: x, y en metros
distancias, _ = NearestNeighbors(n_neighbors=2).fit(xy).kneighbors(xy)
observada = distancias[:, 1].mean()

# 5 · La que habría al azar: 0,5 ÷ raíz(puntos por m²)  (Clark y Evans, 1954)
area_m2 = gpd.GeoSeries([quito], crs=4326).to_crs(32717).area.iloc[0]
al_azar = 0.5 / np.sqrt(len(xy) / area_m2)
R = observada / al_azar
print(f"Distancia promedio al vecino: {observada:.0f} m")
print(f"La que habría al azar:        {al_azar:.0f} m")
print(f"R = {observada:.0f} ÷ {al_azar:.0f} = {R:.2f}")

# R = 0,16: muy agrupados. Un cajero tiene a otro a 40 m en promedio; al azar estaría a unos 250 m.
''')

md("""
### 5.4 🔍 DBSCAN con los diez puntos

**Qué queremos:** **qué** grupos hay. DBSCAN necesita dos números:

- `eps`: qué tan cerca es «juntos» (la distancia).
- `min_samples`: cuántos puntos juntos hacen falta para empezar un grupo.

Los puntos que no quedan en ningún grupo son **ruido** (grupo −1).
""")
py(r'''
from sklearn.cluster import DBSCAN

grupos = DBSCAN(
    eps=2,                                        # juntos = a 2 o menos
    min_samples=3,                                # al menos 3 puntos para formar un grupo
).fit_predict(diez)                               # fit_predict: busca los grupos y devuelve el de cada punto
print("eps = 2: ", grupos)

grupos = DBSCAN(eps=15, min_samples=3).fit_predict(diez)
print("eps = 15:", grupos)

# eps = 2  → [0 0 0 0 1 1 1 1 -1 -1]: dos grupos y dos puntos de ruido
# eps = 15 → los dos montones se juntan en uno: la distancia decide cuántos grupos hay
''')

md("""
### 5.5 🔍 HDBSCAN con los diez puntos

**Qué queremos:** lo mismo **sin** decir la distancia. HDBSCAN prueba todas las distancias y se
queda con los grupos que duran más. Solo pide `min_cluster_size`: el tamaño mínimo de un grupo.
""")
py(r'''
from sklearn.cluster import HDBSCAN

grupos = HDBSCAN(
    min_cluster_size=3,                           # un grupo necesita al menos 3 puntos
    copy=True,                                    # no tocar la tabla original
).fit_predict(diez)
print(grupos)

# [0 0 0 0 1 1 1 1 -1 -1]: encuentra los dos montones sin que le digamos la distancia.
''')

md("""
### 5.6 📦 DBSCAN y HDBSCAN con los cajeros

**Qué queremos:** los grupos de cajeros de Quito: dónde se juntan los bancos.

1. **DBSCAN** con `eps=300` m y `min_samples=5`.
2. **HDBSCAN** con `min_cluster_size=10`.
3. **Los grupos más grandes** y **el mapa**.
""")
py(r'''
# 1 · DBSCAN: juntos = a 300 m o menos; un grupo, al menos 5 cajeros
cajeros["dbscan"] = DBSCAN(eps=300, min_samples=5).fit_predict(xy)

# 2 · HDBSCAN: sin distancia; un grupo, al menos 10 cajeros
cajeros["hdbscan"] = HDBSCAN(min_cluster_size=10, copy=True).fit_predict(xy)

for metodo in ["dbscan", "hdbscan"]:
    cantidad = cajeros[metodo].max() + 1          # los grupos se numeran desde 0
    ruido = (cajeros[metodo] == -1).sum()
    print(f"{metodo:8} → {cantidad} grupos · {ruido} cajeros sueltos (ruido)")

# DBSCAN: 53 grupos y 213 sueltos. HDBSCAN: 51 grupos, pero 564 sueltos: es más exigente
# con lo que llama «grupo» (tiene que durar al cambiar la distancia).
''')
py(r'''
# 3 · Los grupos más grandes de HDBSCAN
en_grupo = cajeros[cajeros["hdbscan"] >= 0]       # sin el ruido
tamanos = en_grupo["hdbscan"].value_counts()      # cuántos cajeros tiene cada grupo
print(tamanos.head())

# Un ejemplo de nombre por grupo, para saber dónde queda
for grupo in tamanos.head().index:
    nombres = en_grupo[en_grupo["hdbscan"] == grupo]["nombre_cajero"]
    print(f"Grupo {grupo}: {nombres.iloc[0]}, {nombres.iloc[1]}, {nombres.iloc[2]}")
''')
py(r'''
dibujo = cajeros.to_crs(4326)                     # a grados, para el mapa
dibujo["grupo"] = dibujo["hdbscan"].astype(str)   # como texto: cada grupo, un color
mapa = dibujo[dibujo["hdbscan"] == -1].explore(color="#9e9e9e", marker_kwds={"radius": 2})   # gris: ruido
dibujo[dibujo["hdbscan"] >= 0].explore(
    m=mapa,
    column="grupo",
    cmap="tab20",                                 # 20 colores distintos
    legend=False,
    marker_kwds={"radius": 4},
    tooltip=["institucion", "nombre_cajero", "grupo"],
)

# Los grupos más grandes caen donde hay comercio: el Centro Histórico, el Condado, la terminal
# Quitumbe, el Mall El Jardín, la Villaflora…
# Ojo: un grupo NO es una prueba. DBSCAN y HDBSCAN siempre encuentran algo; la prueba de que
# los puntos se agrupan es el índice R (5.3).
''')
md("""
### 5.7 📦 La función del curso: los incidentes de Quito

`ge.clusters_puntos` hace lo de 5.6 con los incidentes (simulados) de Quito urbano. Es la que usa
el agente.
""")
ver_funcion("ge.clusters_puntos")
py(r'''
puntos = ge.clusters_puntos(
    tamano_minimo=100,                            # el min_cluster_size de HDBSCAN
)
print(puntos.attrs)                               # grupos, ruido, puntos y excluidos
ge.mapa_clusters(puntos)

# 38 grupos; dos de cada tres incidentes quedan como ruido.
''')
manos_a_la_obra("cambie la distancia", """
**Objetivo:** ver cómo `eps` decide cuántos grupos de cajeros hay.

1. Ejecute la celda tal como está.
2. Cambie `EPS` y `MINIMO`.

**Qué debería ver:** con un `EPS` más chico, más grupos pequeños y más ruido; con uno más grande,
pocos grupos enormes.
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
EPS = 300       # metros: de 50 a 2000
MINIMO = 5      # cajeros para formar un grupo

# --- de aquí para abajo no hace falta cambiar nada ---
mios = DBSCAN(eps=EPS, min_samples=MINIMO).fit_predict(xy)
print(f"{mios.max() + 1} grupos · {(mios == -1).sum()} cajeros sueltos")
''')

# ══════════════════════════════════════════════════════════════════════════ §6
md("""
## 6. El Ecuador real: emergencias del ECU 911

Las mismas funciones con datos **reales y abiertos**: las emergencias que coordinó el ECU 911 en
2022, contadas por parroquia (qué mide este dato y sus sesgos: en la presentación).

### 6.1 Cómo viene la base
""")
ver_funcion("ge.cargar_emergencias_ecu911")
py(r'''
emergencias = ge.cargar_emergencias_ecu911()

# 🗂️ ECU 911: una fila por parroquia, servicio y subtipo de emergencia (2022)
#     codigo_parroquia  servicio           subtipo                emergencias
#     "010150"          Gestión Sanitaria  Accidente de tránsito  65
#     "010150"          Gestión Sanitaria  Agresión sexual        13
print("Filas:", len(emergencias))
print("Emergencias en 2022:", emergencias["emergencias"].sum())
emergencias.head(3)
''')
py(r'''
# Las cinco categorías del curso: cada una junta varios subtipos
for categoria, descripcion in ge.CATEGORIAS_ECU911.items():
    print(f"{categoria:10} → {descripcion}")
''')
py(r'''
# La tasa de una categoría, por parroquia: emergencias ÷ población × 1 000
violencia = ge.tasa_ecu911("violencia")
violencia.drop(columns="geometry").head(3)
''')
md("""
### 6.2 ¿Se agrupan? Moran con datos reales
""")
py(r'''
for categoria in ge.CATEGORIAS_ECU911:
    tasas = ge.tasa_ecu911(categoria)
    prueba = ge.moran_global(tasas, "tasa")
    print(f"{categoria:10} → I = {prueba['I']:.2f} · p = {prueba['p_valor']:.3f}")

# Todas se agrupan (p = 0,001), pero no por igual: la violencia intrafamiliar y contra la mujer es
# la más agrupada (0,40); la sanitaria, la que menos (0,12).
''')
md("""
### 6.3 ¿Dónde? Las zonas calientes de la violencia reportada
""")
py(r'''
violencia_lisa = ge.lisa(violencia, "tasa")
print(violencia_lisa.attrs["conteo"])

livianas = violencia_lisa.copy()
livianas["geometry"] = violencia_lisa.simplify(0.003)
ge.mapa_local(livianas)
''')

# ══════════════════════════════════════════════════════════════════════════ §7 · Taller
md("""
## 7. 🧩 Taller (en casa): ¿se agrupan los delitos de verdad?

Responda con lo que aprendió. La revisión dice ✔ / ✘ sin revelar el valor:
""")
py(r'''
for clave, pregunta in ge.PREGUNTAS_TALLER.items():
    print(f"{clave}: {pregunta}")
''')
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Cada respuesta sale de una función del curso.")
    py(r'''
_, estricta = ge.pesos_espaciales(ge.tasa_por_parroquia(), "reina", tolerancia_m=0)
RESPUESTAS = {
    "taller_1": ge.moran_global(tipo_delito="ROBO A PERSONAS")["I"],
    "taller_2": ge.lisa().attrs["conteo"]["Alto-Alto"],
    "taller_3": len(estricta["islas"]),
    "taller_4": ge.clusters_puntos(tamano_minimo=50).attrs["grupos"],
    "taller_5": ge.moran_global(ge.tasa_ecu911("violencia"), "tasa")["I"],
}
''')
else:
    py(r'''
RESPUESTAS = {
    "taller_1": ...,   # ✏️ I de Moran (con 2 decimales basta)
    "taller_2": ...,   # ✏️ número de parroquias Alto-Alto
    "taller_3": ...,   # ✏️ número de islas con la reina estricta
    "taller_4": ...,   # ✏️ número de grupos de HDBSCAN
    "taller_5": ...,   # ✏️ I de Moran real de la violencia (ECU 911, 2022)
}
''')
py(r'''
for ejercicio, respuesta in RESPUESTAS.items():
    ge.revisar(ejercicio, respuesta)
''')

md("""
## Para ir más lejos (en casa)

- **El agente:** las funciones de hoy ya son herramientas del agente (especialista **estadística
  espacial**). En el chat del tablero (`streamlit run app/main.py`) se puede preguntar «¿los robos a
  personas se agrupan?». La página **07 · Estadística espacial** tiene las pestañas Moran, LISA y
  Getis-Ord, y HDBSCAN.
- **Otros vecinos:** `ge.comparar_criterios(zonas, k=8, metros=20_000)`: con más metros, menos
  islas; con `k`, nunca hay islas.
- **Simulado frente a real:** `ge.comparar_simulado_real("robos")` pone lado a lado el robo simulado
  del curso y el real del ECU 911.
- **Otra categoría u otro año del ECU 911:** `ge.getis_ord(ge.tasa_ecu911("transito"), "tasa")`;
  para 2024, en la terminal, `python scripts/descargar_ecu911.py --anio 2024` y después
  `ge.tasa_ecu911("transito", 2024)`.

## Cierre

El mapa sugiere; la estadística espacial prueba. Moran dice **si** hay patrón; LISA y Getis-Ord,
**dónde**. Con puntos, el vecino más cercano dice **si** se agrupan; DBSCAN y HDBSCAN dicen **en
qué grupos**, pero no prueban nada por sí solos. **Fuera de alcance:** los modelos de regresión
espacial (rezago y error espacial). El variograma y el kriging vienen en el módulo 08.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
nombre = "07_estadistica_soluciones.ipynb" if SOLUCIONES else "07_estadistica.ipynb"
destino = RAIZ / "notebooks" / nombre
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
