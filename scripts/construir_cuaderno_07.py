"""Genera notebooks/07_estadistica.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_07.py .
    python scripts/construir_cuaderno_07.py . soluciones

Rehecho el 15 dic 2026 con el estilo de los módulos 04, 05 y 06:
- Las librerías (libpysal y esda) se usan ABIERTAS y explicadas antes de cualquier función `ge`.
- El ejemplo pequeño son siete parroquias reales de Quito con su densidad (Censo 2022); después,
  toda Pichincha (61) y, al final, el país (1 021). Se juega con las matrices de pesos (§1.3 y §2.5).
- Una idea por celda. Cada función nueva se explica la primera vez, con cada argumento.
- Primero se ve cómo vienen los datos (🗂️ con filas reales); después se calcula a mano; recién al
  final, la función del curso y una tabla de qué agrega.
- 🔍 Primero con poquitos (mallas de 10 × 10, siete parroquias, diez puntos) y 📦 después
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
| 1 | ¿Patrón o azar? | ¿Lo cercano se parece? | ✏️ Cambie el mapa y los vecinos |
| 2 | ¿Quién es mi vecino? | ¿Con quién comparo cada zona? | — |
| 3 | El I de Moran | **¿Hay** agrupamiento en todo el mapa? | ✏️ Moran de su delito |
| 4 | LISA y Getis-Ord | **¿Dónde** están las zonas calientes? | ✏️ Las zonas calientes de su delito |
| 5 | Grupos de puntos | ¿Los **puntos** se agrupan y en qué grupos? | ✏️ Cambie la distancia |
| 6 | El Ecuador real: ECU 911 | ¿Pasa lo mismo con datos reales? | — |
| 7 | 🧩 Taller | — | 🧩 Con revisión automática |

**Cómo leer este cuaderno:** cada método empieza con un ejemplo pequeño (🔍) que se puede mirar
entero: una cuadrícula, **siete parroquias de Quito** o diez puntos. Después, los datos completos (📦).
Antes de cada función del curso (`ge.…`), lo mismo se hace **abierto**, con las librerías. Cada función se explica **la
primera vez** que aparece.

**Los datos:** incidentes **simulados** (módulo 02) con la población del **Censo 2022** por
parroquia, para aprender sin riesgos; y datos **reales**: la densidad de Quito y Pichincha (Censo 2022), los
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

### 1.1 🔍 Tres mapas inventados

**Qué queremos:** tres mapas de 100 cuadrados donde el patrón se ve a simple vista. Después, el
**I de Moran** tiene que decir lo mismo que el ojo.
""")
py(r'''
# ge.malla_ejemplo solo fabrica el dibujo (10 × 10 cuadrados con valores inventados). No hay que aprenderla
agrupado = ge.malla_ejemplo("agrupado")
azar = ge.malla_ejemplo("azar")
ajedrez = ge.malla_ejemplo("ajedrez")

figura, ejes = plt.subplots(1, 3, figsize=(12, 4))   # una figura con 3 dibujos en fila
agrupado.plot(column="valor", cmap="Reds", edgecolor="white", ax=ejes[0])   # ax: en cuál de los tres
azar.plot(column="valor", cmap="Reds", edgecolor="white", ax=ejes[1])
ajedrez.plot(column="valor", cmap="Reds", edgecolor="white", ax=ejes[2])
ejes[0].set_title("agrupado")
ejes[1].set_title("azar")
ejes[2].set_title("ajedrez")
for eje in ejes:
    eje.set_axis_off()                            # sin los números de los ejes
plt.show()
''')

md("""
### 1.2 🔍 El I de Moran, por primera vez

**Qué queremos:** el número que resume el mapa. Siempre son **dos pasos**:

1. **Decir quién es vecino de quién** → la **matriz de pesos**, con `libpysal.weights`. Hoy: torre
   (♜), los que comparten un lado.
2. **Calcular el I** → `esda.Moran`, con los valores y esa matriz.

| I cerca de… | Se lee |
| --- | --- |
| **+1** | Agrupado: lo alto junto a lo alto, lo bajo junto a lo bajo |
| **0** | Azar: saber el valor de un vecino no me dice nada del mío |
| **−1** | Ajedrez: lo alto junto a lo bajo |
""")
py(r'''
# 1 · ¿Quién es vecino de quién?
vecinos = libpysal.weights.Rook.from_dataframe(   # Rook = torre: vecinos los que comparten un LADO
    agrupado,                                     # la tabla con los polígonos
    use_index=True,                               # cada zona se llama como su fila en la tabla
)
vecinos.transform = "r"                           # "r" = por filas: se PROMEDIA a los vecinos (se ve en el §2.4)

# 2 · El I de Moran
prueba = esda.Moran(
    agrupado["valor"],                            # el valor de cada zona
    vecinos,                                      # la matriz de pesos del paso 1
    permutations=999,                             # cuántas veces baraja el mapa para saber si es azar (§3.2)
)
print("I de Moran:", round(prueba.I, 2))          # .I: el índice
print("p-valor:   ", prueba.p_sim)                # .p_sim: menor que 0,05 → no parece azar

# I = 0,9 → muy agrupado, como se ve en el dibujo.
''')
py(r'''
# Lo mismo con los otros dos mapas. Los cuadrados son los mismos: la matriz de vecinos también sirve
prueba_azar = esda.Moran(azar["valor"], vecinos, permutations=999)
prueba_ajedrez = esda.Moran(ajedrez["valor"], vecinos, permutations=999)
print(f"azar:    I = {prueba_azar.I:.2f}")
print(f"ajedrez: I = {prueba_ajedrez.I:.2f}")

# azar → casi 0 · ajedrez → −1: todos los vecinos de un cuadrado oscuro son claros
''')

md("""
### 1.3 🔍 El mismo mapa, otros vecinos: torre, alfil y reina

**Qué queremos:** ver que **el resultado depende de a quién llamo vecino**. Usamos solo el mapa de
ajedrez y cambiamos la pieza:

| Pieza | Vecinos | Función |
| --- | --- | --- |
| ♜ Torre | Los que comparten un **lado** | `libpysal.weights.Rook` |
| ♛ Reina | Los que comparten un lado **o una esquina** | `libpysal.weights.Queen` |
| ♝ Alfil | Solo los de la **esquina**: los de la reina menos los de la torre | `libpysal.weights.w_difference` |
""")
py(r'''
torre = libpysal.weights.Rook.from_dataframe(ajedrez, use_index=True)
reina = libpysal.weights.Queen.from_dataframe(ajedrez, use_index=True)
alfil = libpysal.weights.w_difference(            # resta dos matrices
    reina,                                        # a los vecinos de la reina…
    torre,                                        # …les quita los de la torre
    constrained=False,                            # no exige nada más a las dos matrices
)

for nombre, matriz in [("torre", torre), ("alfil", alfil), ("reina", reina)]:
    matriz.transform = "r"                        # por filas, como en 1.2
    prueba = esda.Moran(ajedrez["valor"], matriz, permutations=999)
    print(f"{nombre}: I = {prueba.I:.2f}")

# torre → −1,00: por los lados solo hay cuadrados del color CONTRARIO
# alfil → +1,00: en las diagonales solo hay cuadrados del MISMO color (así se mueve el alfil)
# reina → −0,08: mira los dos a la vez, y se cancelan
# Es el mismo mapa. Por eso, junto al I siempre se dice qué vecinos se usaron.
''')

md("""
### 1.4 📦 Datos de verdad: la población de Quito por zona censal

**Qué queremos:** conocer los datos nuevos antes de calcular nada.

1. **De dónde salen** → el INEC, Censo 2022 (celda comentada, solo para leer).
2. **Abrirlos** y ver la tabla.
3. **El mapa vacío**, con una sola zona marcada.
4. **El mapa con la densidad.**
""")
py(r'''
# ¿DE DÓNDE SALIERON? (celda comentada, solo para leer: los datos ya están descargados)
#
#   · La población: https://www.censoecuador.gob.ec/data-censo-ecuador/  (base por sector, CSV)
#   · Los polígonos: https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/MapServer/7
#
# El archivo del INEC pesa 595 MB. Este programa del curso lo descarga, suma las personas de cada
# sector y le une su polígono. Sirve para cualquier lugar: se cambia el código (0901 = Guayaquil).
# En la terminal, desde la carpeta del curso:

# python scripts/preparar_censo.py --codigo 0901
''')
py(r'''
# 2 · Abrirlos
quito = ge.densidad_quito("zona")                 # "zona" (504, grandes) o "sector" (4 758, chicas)
quito = quito.to_crs(32717)                       # a metros, para medir (módulo 02)

# 🗂️ QUITO URBANO: 504 filas, una por zona censal
#   · codigo_zona = provincia, cantón, parroquia y zona (texto)
#   · poblacion   = personas censadas en 2022
#   · area_km2    = tamaño de la zona
#   · densidad    = poblacion ÷ area_km2: personas por km²
#   · geometry    = el polígono
quito.head(3)
''')
py(r'''
# 3 · El mapa vacío: las 504 zonas, y en rojo la del parque La Carolina
carolina = quito[quito["codigo_zona"] == "170150156"]

eje = quito.plot(color="#e9edf3", edgecolor="gray", linewidth=0.3, figsize=(5, 9))
carolina.plot(ax=eje, color="#c0392b")
eje.set_axis_off()
plt.show()

personas = carolina["poblacion"].iloc[0]
km2 = carolina["area_km2"].iloc[0]
print(f"La Carolina: {personas} personas ÷ {km2} km² = {personas / km2:,.0f} personas por km²")

# La zona típica de Quito tiene unas 10 700: aquí casi todo es parque.
''')
py(r'''
# 4 · La densidad de las 504 zonas
quito[["codigo_zona", "poblacion", "densidad", "geometry"]].explore(
    column="densidad",                            # la columna que da el color
    scheme="quantiles",                           # 5 grupos con la misma cantidad de zonas (módulo 02)
    k=5,
    cmap="YlOrRd",                                # amarillo = poca gente, rojo = mucha
)

# A ojo: ¿las rojas están juntas? Parece que sí, sobre todo en el sur. El I lo confirma o lo niega.
''')

md("""
### 1.5 📦 El I de Moran de Quito, y cómo cambia con los vecinos

Los mismos dos pasos de 1.2. Primero con la reina:
""")
py(r'''
# 1 · Los vecinos
reina_quito = libpysal.weights.Queen.from_dataframe(quito, use_index=True)
reina_quito.transform = "r"
print("Vecinas en promedio:", round(reina_quito.mean_neighbors, 1))   # mean_neighbors: promedio por zona

# 2 · El I
prueba = esda.Moran(quito["densidad"], reina_quito, permutations=999)
print(f"I = {prueba.I:.2f} · p-valor = {prueba.p_sim}")

# I = 0,49 → las zonas densas están junto a zonas densas · p = 0,001 → no parece azar
''')
py(r'''
# Ahora con otros vecinos: torre y las 5 zonas más cercanas
torre_quito = libpysal.weights.Rook.from_dataframe(
    quito,
    use_index=True,
    silence_warnings=True,                        # no avisar por cada zona que se queda sin vecinas
)
cercanas_quito = libpysal.weights.KNN.from_dataframe(   # KNN: los k vecinos más cercanos
    quito,
    k=5,                                          # cuántos vecinos para cada zona
    use_index=True,
)

for nombre, matriz in [("torre", torre_quito), ("reina", reina_quito), ("5 más cercanas", cercanas_quito)]:
    matriz.transform = "r"
    prueba = esda.Moran(quito["densidad"], matriz, permutations=999)
    print(f"{nombre:15} → {matriz.mean_neighbors:.1f} vecinas · {len(matriz.islands)} sin vecinas · I = {prueba.I:.2f}")

# torre 0,53 · reina 0,49 · 5 más cercanas 0,42: el número cambia, la conclusión no.
# .islands: las zonas que se quedaron sin vecinas (solo tocan a otras en una esquina)
''')
md("""
**También cambia con el tamaño de las zonas** (la escala): el mismo dato, partido en zonas chicas.
""")
py(r'''
sectores = ge.densidad_quito("sector").to_crs(32717)   # 4 758 sectores en lugar de 504 zonas
reina_sectores = libpysal.weights.Queen.from_dataframe(sectores, use_index=True)
reina_sectores.transform = "r"
prueba = esda.Moran(sectores["densidad"], reina_sectores, permutations=999)
print(f"{len(sectores)} sectores: I = {prueba.I:.2f}")

# 0,56 con sectores, 0,49 con zonas: también se dice el tamaño de la zona.
''')
manos_a_la_obra("cambie el mapa y los vecinos", """
**Objetivo:** ver cómo responde el I al patrón y a la pieza.

1. Ejecute la celda tal como está.
2. Cambie `PATRON` y `PIEZA`.

**Qué debería ver:** "agrupado" sale alto con cualquier pieza; "azar", cerca de 0 con todas; el
"ajedrez" cambia de signo.
""", r'''
# ✏️ Cambie los valores en MAYÚSCULAS
PATRON = "agrupado"   # "agrupado", "ajedrez" o "azar"
PIEZA = "reina"       # "torre", "alfil" o "reina"

# --- de aquí para abajo no hace falta cambiar nada ---
mapa = ge.malla_ejemplo(PATRON)
piezas = {"torre": torre, "alfil": alfil, "reina": reina}   # las matrices de 1.3
print(f"{PATRON} con {PIEZA}: I = {esda.Moran(mapa['valor'], piezas[PIEZA]).I:.2f}")
''')

# ══════════════════════════════════════════════════════════════════════════ §2
md("""
## 2. ¿Quién es mi vecino? La matriz de pesos

### 2.1 🔍 Siete parroquias que conocemos

**Qué queremos:** un ejemplo tan pequeño que se pueda hacer a mano: Quito, Calderón, Conocoto,
Cumbayá, Nayón, Tumbaco y Pifo, con su densidad real (**personas por hectárea**; una hectárea es
una manzana).

1. **Las parroquias de Pichincha**, con su población (Censo 2022).
2. **Su densidad** = población ÷ hectáreas.
3. **Quedarse con siete** y dibujarlas.
""")
py(r'''
# 1 · Las parroquias de Pichincha
parroquias = ge.tasa_por_parroquia()              # las 1 021 del país (se ve completa en el §3.4)
pichincha = parroquias[parroquias["provincia"] == "PICHINCHA"]
pichincha = pichincha.to_crs(32717)               # a metros
print("Parroquias de Pichincha:", len(pichincha))

# 2 · La densidad
hectareas = pichincha.area / 10_000               # .area da m²; una hectárea son 10 000 m²
pichincha["densidad"] = pichincha["poblacion"] / hectareas

# El nombre como índice, para leer todo por nombre. Algunos traen un segundo nombre: "Calderon (carapungo)"
pichincha["nombre"] = pichincha["nombre_visible"].str.split(" (", regex=False).str[0]   # lo que va antes del paréntesis
pichincha = pichincha.set_index("nombre")
pichincha[["canton", "poblacion", "densidad"]].head(3).round(1)
''')
py(r'''
# 3 · Siete parroquias
siete = pichincha.loc[["Quito", "Calderon", "Conocoto", "Cumbaya", "Nayon", "Tumbaco", "Pifo"]]
siete = siete[["poblacion", "densidad", "geometry"]]
siete["densidad"] = siete["densidad"].round(0)    # sin decimales, para seguir la cuenta a mano

eje = siete.plot(column="densidad", cmap="OrRd", vmax=70, edgecolor="white", linewidth=2, figsize=(12, 10))
for nombre, fila in siete.iterrows():             # iterrows: recorre la tabla fila por fila
    punto = fila.geometry.representative_point()  # un punto dentro de la parroquia, para escribir ahí
    eje.annotate(f"{nombre}\n{fila['densidad']:.0f}", (punto.x, punto.y), ha="center", va="center")
eje.set_axis_off()
plt.show()

# Quito: 48 personas por hectárea. Pifo: 1. Nayón (14) está pegada a Quito, pero tiene poca gente.
''')

md("""
### 2.2 🔍 Dibujar los vecinos

**Qué queremos:** **ver** la matriz. Se une con una línea a cada parroquia con sus vecinas. Lo
haremos muchas veces, así que va en una función corta: `dibujar_vecinos`.
""")
py(r'''
def dibujar_vecinos(zonas, matriz, titulo, eje):
    zonas.plot(ax=eje, color="#e9edf3", edgecolor="gray", linewidth=0.5)   # el mapa, en gris
    centros = zonas.centroid                      # el centro de cada zona
    for zona, sus_vecinas in matriz.neighbors.items():   # .neighbors: {zona: [sus vecinas]}
        for vecina in sus_vecinas:
            equis = [centros[zona].x, centros[vecina].x]
            yes = [centros[zona].y, centros[vecina].y]
            eje.plot(equis, yes, color="#2c5d8a", linewidth=1.2)           # la línea que las une
    solas = centros[centros.index.isin(matriz.islands)]
    if len(solas) > 0:
        solas.plot(ax=eje, color="#c0392b", markersize=25)                 # rojo: sin vecinas
    eje.set_title(titulo)
    eje.set_axis_off()
''')
py(r'''
# Tres maneras de decir quién es vecina
reina_7 = libpysal.weights.Queen.from_dataframe(siete, use_index=True)          # las que se tocan
cercanas_7 = libpysal.weights.KNN.from_dataframe(siete, k=2, use_index=True)    # las 2 más cercanas
distancia_7 = libpysal.weights.DistanceBand.from_dataframe(
    siete,
    threshold=10_000,                             # las que tienen su centro a menos de 10 000 metros
    use_index=True,
    silence_warnings=True,
)

figura, ejes = plt.subplots(1, 3, figsize=(15, 5))
dibujar_vecinos(siete, reina_7, "Se tocan (reina)", ejes[0])
dibujar_vecinos(siete, cercanas_7, "Las 2 más cercanas", ejes[1])
dibujar_vecinos(siete, distancia_7, "A menos de 10 km", ejes[2])
plt.show()

print("Vecinas de Quito (reina):", reina_7.neighbors["Quito"])
print("Vecinas de Pifo  (reina):", reina_7.neighbors["Pifo"])

# A menos de 10 km, Pifo (el punto rojo) se queda SOLA: su centro está más lejos que eso de todos.
''')

md("""
### 2.3 🔍 La matriz es ese dibujo, escrito como tabla

**Qué queremos:** perderle el miedo a la palabra «matriz». Es una tabla con un **1** donde hay
línea y un **0** donde no la hay.
""")
py(r'''
tabla, nombres = reina_7.full()                   # full(): la tabla completa y el nombre de sus filas
tabla = pd.DataFrame(tabla, index=nombres, columns=nombres).astype(int)
tabla["vecinas"] = tabla.sum(axis=1)              # sumar la fila = contar sus vecinas
tabla

# Se lee por FILAS. Quito: 1 en Calderón, Conocoto, Cumbayá y Nayón → 4 vecinas.
# Pifo: un solo 1, en Tumbaco → 1 vecina.
''')

md("""
### 2.4 🔍 ¿Sumar o promediar a las vecinas? Normalizar

**Qué queremos:** saber si una parroquia está rodeada de **mucha** o de **poca** gente. «Mucha» es
más que el promedio de las siete.

**Problema:** si **sumo** a las vecinas, gana la que tiene más vecinas.
**Solución:** **promediar**. Eso es normalizar la matriz por filas: `transform = "r"`.
""")
py(r'''
promedio = siete["densidad"].mean()
print(f"Promedio de las siete: {promedio:.1f}")

for parroquia in ["Quito", "Calderon", "Tumbaco"]:
    sus_vecinas = siete["densidad"][reina_7.neighbors[parroquia]]   # la densidad de las que la tocan
    print(f"Alrededor de {parroquia}: {sus_vecinas.to_dict()}")
    print(f"   suma: {sus_vecinas.sum():.0f} · promedio: {sus_vecinas.mean():.1f}")

# Si SUMO     → las tres pasan de 22,9: las tres «parecen» rodeadas de gente
# Si PROMEDIO → Calderón: 48, mucha gente (su única vecina es Quito)
#               Quito: 24,8, apenas más que el promedio
#               Tumbaco: 11,7, poca gente. La suma (35) engañaba: son tres vecinas con 20, 14 y 1
''')
py(r'''
# La matriz normalizada: cada 1 se divide para el número de vecinas de su fila
reina_7.transform = "r"                           # "r" = por filas (promediar) · "b" = unos y ceros (sumar)
tabla, nombres = reina_7.full()
tabla = pd.DataFrame(tabla, index=nombres, columns=nombres).round(2)
tabla["suma"] = tabla.sum(axis=1)
tabla

# Quito: 0,25 para cada una de sus 4 vecinas → 0,25×32 + 0,25×33 + 0,25×20 + 0,25×14 = 24,8: su promedio
# ¿Para qué? Ese promedio es el número «mis vecinas», con el que se calculan el I de Moran y LISA (§3 y §4)
''')

md("""
### 2.5 📦 Toda Pichincha: cambio los vecinos y cambia el I

**Qué queremos:** las 61 parroquias, seis maneras de elegir vecinas y el I de Moran de la densidad
con cada una.
""")
py(r'''
matrices = {
    "Torre": libpysal.weights.Rook.from_dataframe(pichincha, use_index=True),
    "Reina": libpysal.weights.Queen.from_dataframe(pichincha, use_index=True),
    "5 más cercanas": libpysal.weights.KNN.from_dataframe(pichincha, k=5, use_index=True),
    "10 km": libpysal.weights.DistanceBand.from_dataframe(pichincha, 10_000, use_index=True, silence_warnings=True),
    "20 km": libpysal.weights.DistanceBand.from_dataframe(pichincha, 20_000, use_index=True, silence_warnings=True),
    "40 km": libpysal.weights.DistanceBand.from_dataframe(pichincha, 40_000, use_index=True, silence_warnings=True),
}

figura, ejes = plt.subplots(2, 3, figsize=(16, 9))
ejes = ejes.flatten()                             # los 6 dibujos en una sola lista
filas = []
for numero, (nombre, matriz) in enumerate(matrices.items()):   # enumerate: 0, 1, 2… para saber el dibujo
    matriz.transform = "r"
    prueba = esda.Moran(pichincha["densidad"], matriz, permutations=999)
    dibujar_vecinos(pichincha, matriz, f"{nombre} · I = {prueba.I:.2f}", ejes[numero])
    filas.append({
        "vecinos": nombre,
        "vecinas en promedio": round(matriz.mean_neighbors, 1),
        "sin vecinas": len(matriz.islands),
        "I": round(prueba.I, 2),
        "p-valor": prueba.p_sim,
    })
plt.show()
''')
py(r'''
pd.DataFrame(filas)

# Torre y reina → iguales: entre parroquias casi nunca hay un contacto de una sola esquina.
#                 La diferencia entre torre, alfil y reina se nota en cuadrículas (1.3) y manzanas (1.5)
# 5 más cercanas → nadie queda sola; casi el mismo I que la reina
# 10 km → I = 0,70, el más alto… pero 20 parroquias quedan fuera de la cuenta. ¡Cuidado!
# 40 km → I = 0,02: cada una tiene 31 vecinas, la mitad de la provincia. Si todas son vecinas, nadie lo es
''')
md("""
**¿Cuál uso?**

| Vecinos | Cuándo | Cuidado |
| --- | --- | --- |
| **Reina** | Zonas que se tocan: parroquias, cantones, provincias. **La de siempre** | Las islas se quedan sin vecinas |
| **Torre** | Cuadrículas y manzanas, si una esquina no basta para ser vecinas | En mapas irregulares da casi lo mismo que la reina |
| **Alfil** | Casi nunca: sirve para entender la idea | Ignora a las vecinas de al lado |
| **k más cercanas** | Puntos, islas o zonas de tamaños muy distintos: nadie queda solo | En el Oriente, la quinta puede estar a más de 100 km |
| **Distancia** | Cuando los metros significan algo: «a 500 m de una UPC» | Muy corta deja islas; muy larga borra el patrón |

Regla práctica: empiece con la **reina**, repita con **k más cercanas**; si la conclusión es la
misma, es firme.
""")

# ══════════════════════════════════════════════════════════════════════════ §3
md("""
## 3. El I de Moran por dentro

### 3.1 🔍 A mano, con las siete parroquias

**Qué queremos:** entender qué hace `esda.Moran`. Son tres pasos:

1. **Yo:** mi densidad menos el promedio. `+` tengo más gente; `−` tengo menos.
2. **Mis vecinas:** el promedio de ellas (2.4), menos el mismo promedio general.
3. **Yo × mis vecinas:** positivo si nos parecemos; negativo si somos distintas. Se suma todo y se
   divide para la suma de **yo × yo**.
""")
py(r'''
# 1 · Yo
print(f"Promedio: {siete['densidad'].sum():.0f} ÷ {len(siete)} = {promedio:.1f} personas por hectárea")
yo = siete["densidad"] - promedio

# 2 · Mis vecinas
promedio_vecinas = libpysal.weights.lag_spatial(  # para cada zona, promedia el valor de sus vecinas
    reina_7,                                      # la matriz normalizada de 2.4
    siete["densidad"],                            # el valor que se promedia
)
mis_vecinas = promedio_vecinas - promedio

# 3 · Las multiplicaciones
a_mano = pd.DataFrame({
    "densidad": siete["densidad"],
    "yo": yo,
    "promedio_vecinas": promedio_vecinas,
    "mis_vecinas": mis_vecinas,
    "yo_x_vecinas": yo * mis_vecinas,
    "yo_x_yo": yo * yo,
})
a_mano.loc["SUMA"] = a_mano.sum()                 # una fila más, con la suma de cada columna
a_mano.round(1)

# Calderón → 32 − 22,9 = 9,1 · su vecina: 48 − 22,9 = 25,1 · 9,1 × 25,1 = 230. Se parecen: SUMA
# Tumbaco  → −10,9 × −11,2 = 122. También se parecen (poca gente las dos): menos por menos es más
# Nayón    → −8,9 × 3,8 = −34. Poca gente, junto a Quito: es distinta, RESTA
# «yo» suma 0: lo que le sobra a unas les falta a otras. Por eso abajo se usa yo × yo
''')
py(r'''
# 4 · El I: una suma dividida para la otra
arriba = a_mano.loc["SUMA", "yo_x_vecinas"]
abajo = a_mano.loc["SUMA", "yo_x_yo"]
I_a_mano = arriba / abajo
print(f"I a mano: {arriba:.0f} ÷ {abajo:.0f} = {I_a_mano:.2f}")

# Lo mismo con la librería
print(f"I de esda: {esda.Moran(siete['densidad'], reina_7).I:.2f}")
''')
py(r'''
# Las columnas «yo» y «mis_vecinas», dibujadas: cada parroquia es un punto
plt.figure(figsize=(6, 6))
plt.scatter(yo, mis_vecinas, color="#2c5d8a", s=60)
for nombre in siete.index:
    lado = "right" if nombre == "Calderon" else "left"   # Calderón a la izquierda: está pegada a Conocoto
    fila = siete.index.get_loc(nombre)            # en qué fila está esa parroquia
    plt.annotate(nombre, (yo[nombre], mis_vecinas[fila]), ha=lado)
plt.axhline(0, color="gray")                      # arriba: mis vecinas tienen más que el promedio
plt.axvline(0, color="gray")                      # derecha: yo tengo más que el promedio
plt.plot([-30, 30], [-30 * I_a_mano, 30 * I_a_mano], "--", color="#c0392b")   # la recta: su inclinación es el I
plt.xlabel("yo")
plt.ylabel("mis vecinas")
plt.show()

# Calderón: 9,1 a la derecha y 25,1 hacia arriba → Alto-Alto
# Tumbaco: 10,9 a la izquierda y 11,2 hacia abajo → Bajo-Bajo
# Nayón: a la izquierda, pero arriba              → Bajo-Alto: distinta de sus vecinas
''')

md("""
### 3.2 🔍 ¿Y si fue casualidad? Barajar: el p-valor

**Qué queremos:** saber si 0,57 pudo salir por pura suerte.

**La idea:** fabricar mapas donde **sabemos** que no hay patrón. Se toman los mismos siete números y
se reparten al azar entre las parroquias, como cartas. Se llama **permutación**. El I verdadero no
cambia; lo que se averigua es qué valores da la casualidad.

> No es un *bootstrap*. El *bootstrap* saca muestras **repitiendo** datos, para saber qué tan exacto
> es un resultado. Aquí nada se repite: solo cambia de lugar.
""")
py(r'''
# 🔍 Primero, tres mapas barajados
generador = np.random.default_rng(1)              # el generador de azar; el 1 hace que siempre salga igual

figura, ejes = plt.subplots(1, 4, figsize=(16, 4))
siete.plot(ax=ejes[0], column="densidad", cmap="Reds", edgecolor="gray")
ejes[0].set_title(f"El verdadero · I = {I_a_mano:.2f}")
for numero in [1, 2, 3]:
    barajada = siete.copy()
    barajada["densidad"] = generador.permutation(siete["densidad"])   # los mismos 7 números, en otro orden
    I_falso = esda.Moran(barajada["densidad"], reina_7).I
    barajada.plot(ax=ejes[numero], column="densidad", cmap="Reds", edgecolor="gray")
    ejes[numero].set_title(f"Barajado {numero} · I = {I_falso:.2f}")
for eje in ejes:
    eje.set_axis_off()
plt.show()

# Al barajar, Quito y sus vecinas dejan de parecerse: el I baja.
''')

py(r'''
# 📦 Ahora, 999 veces
generador = np.random.default_rng(1)

I_barajados = []
for vuelta in range(999):
    barajado = generador.permutation(yo.values)   # los mismos 7 números, en otro orden
    vecinas_b = libpysal.weights.lag_spatial(reina_7, barajado)
    I_falso = (barajado * vecinas_b).sum() / (barajado ** 2).sum()   # los pasos 3 y 4 de antes
    I_barajados.append(I_falso)

plt.hist(I_barajados, bins=30, color="#b8c2d0")
plt.axvline(I_a_mano, color="#c0392b", linewidth=3)   # la línea roja: nuestro mapa
plt.title("El I de 999 mapas barajados y, en rojo, el nuestro")
plt.xlabel("I de Moran")
plt.show()
''')
py(r'''
iguales_o_mayores = 0
for I_falso in I_barajados:
    if I_falso >= I_a_mano:
        iguales_o_mayores = iguales_o_mayores + 1

p_valor = (iguales_o_mayores + 1) / 1000          # + 1: el mapa verdadero también cuenta
print(f"{iguales_o_mayores} de 999 mapas barajados igualaron al nuestro → p-valor = {p_valor:.3f}")

# p = 0,005 → el azar da algo así 5 de cada 1 000 veces. Es menos que 0,05: hay patrón.
# Esto es lo que hace permutations=999 dentro de esda.Moran.
''')

md("""
### 3.3 📦 Toda Pichincha, y el diagrama de Moran

**Qué queremos:** los mismos pasos 1 y 2 con las 61 parroquias, y dibujar «yo» contra «mis
vecinas». Cada punto es una parroquia y cae en una de **cuatro esquinas**.
""")
py(r'''
reina_p = matrices["Reina"]                       # la matriz de 2.5
prueba = esda.Moran(pichincha["densidad"], reina_p, permutations=999)
print(f"I = {prueba.I:.2f} · p-valor = {prueba.p_sim}")

pichincha["yo"] = pichincha["densidad"] - pichincha["densidad"].mean()
pichincha["mis_vecinas"] = libpysal.weights.lag_spatial(reina_p, pichincha["yo"])

plt.scatter(pichincha["yo"], pichincha["mis_vecinas"], color="#2c5d8a")
plt.axhline(0, color="gray")                      # arriba: vecinas densas · abajo: vecinas vacías
plt.axvline(0, color="gray")                      # derecha: yo densa · izquierda: yo vacía
for nombre in ["Quito", "Calderon", "Conocoto", "Guangopolo", "Uyumbicho"]:
    plt.annotate(nombre, (pichincha["yo"][nombre], pichincha["mis_vecinas"][nombre]))
plt.xlabel("yo (distancia al promedio)")
plt.ylabel("mis vecinas")
plt.show()

# Arriba a la derecha  → Alto-Alto: yo densa, mis vecinas también (Calderón, Conocoto)
# Abajo a la izquierda → Bajo-Bajo: yo vacía, mis vecinas también
# Arriba a la izquierda → Bajo-Alto: yo vacía entre densas (Guangopolo, Uyumbicho)
# Abajo a la derecha   → Alto-Bajo: yo densa entre vacías (aquí no hay ninguna)
''')

md("""
### 3.4 📦 Todo el país: los incidentes por parroquia

Ahora las 1 021 parroquias del Ecuador continental y la pregunta del curso: **¿los incidentes se
agrupan?** La tabla junta los incidentes (simulados, módulo 02) con la población del Censo 2022.
""")
py(r'''
# 🗂️ PARROQUIAS: 1 021 filas. Las columnas que importan:
#   · incidentes = cuántos hubo en la parroquia
#   · tasa       = incidentes por cada 100 000 habitantes, para comparar grandes con chicas
parroquias[["nombre_visible", "canton", "incidentes", "poblacion", "tasa"]].head(3)
''')
py(r'''
# La tasa de Cumbayá, a mano
cumbaya = parroquias[parroquias["nombre_visible"] == "Cumbaya"].iloc[0]
tasa = cumbaya["incidentes"] / cumbaya["poblacion"] * 100_000
print(f"{cumbaya['incidentes']} ÷ {cumbaya['poblacion']} × 100 000 = {tasa:.0f}   (la tabla dice {cumbaya['tasa']:.0f})")
''')
md("""
`ge.moran_global` hace los dos pasos de siempre (matriz reina + `esda.Moran`) con las parroquias.

| Qué agrega | Para qué |
| --- | --- |
| 10 m de tolerancia en la reina | El mapa del INEC tiene rendijas: sin ella, Cuenca y Huaquillas quedan solas |
| Deja fuera las islas (Jambelí y Puná) | Una zona sin vecinas no se puede comparar |
| `criterio=`, `tipo_delito=`, `variable=` | Cambiar los vecinos, el delito o la columna |
""")
ver_funcion("ge.moran_global")
py(r'''
resultado = ge.moran_global(
    criterio="reina",                             # "reina", "torre", "knn" o "distancia"
)
print(resultado["interpretacion"])                # la explicación en una frase

# I = 0,18: positivo, pero débil. Los incidentes se agrupan bastante menos que la población.
''')
py(r'''
# ¿Por qué la tasa y no el número de incidentes?
for variable in ["tasa", "incidentes"]:
    prueba = ge.moran_global(variable=variable)
    print(f"{variable:10} → I = {prueba['I']:.2f} · p = {prueba['p_valor']:.3f}")

# incidentes → casi 0: el conteo solo dice dónde vive más gente (Quito tiene miles; su vecina Lloa, 11).
# La tasa quita ese efecto y deja ver el patrón. Siempre tasas.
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

Moran dice **si** hay patrón, con un solo número. Para saber **dónde**, hay dos métodos:

| | LISA | Getis-Ord (Gi*) |
| --- | --- | --- |
| **Pregunta** | ¿Me parezco a mis vecinas? | ¿Mi grupo (yo **con** mis vecinas) suma mucho o poco? |
| **Responde** | Alto-Alto, Bajo-Bajo, Alto-Bajo, Bajo-Alto | Caliente o fría |
| **Sirve para** | Encontrar focos **y zonas raras** | Encontrar focos, sin distraerse con las raras |

### 4.1 🔍 LISA: el I de Moran, parroquia por parroquia

**Qué queremos:** la esquina del diagrama de 3.3 en la que cae cada parroquia, y si puede ser azar →
`esda.Moran_Local`. Recibe **lo mismo** que `esda.Moran`, pero devuelve un resultado **por zona**.
""")
py(r'''
lisa = esda.Moran_Local(
    pichincha["densidad"],                        # el valor de cada parroquia
    reina_p,                                      # la matriz por filas
    permutations=999,                             # baraja 999 veces, parroquia por parroquia
    seed=1,                                       # la semilla del azar: que siempre salga igual
)
print("Esquina de las 5 primeras:", lisa.q[:5])   # .q: 1 = Alto-Alto, 2 = Bajo-Alto, 3 = Bajo-Bajo, 4 = Alto-Bajo
print("p-valor de las 5 primeras:", lisa.p_sim[:5])   # .p_sim: un p-valor por parroquia
''')
py(r'''
# Los números, en palabras. Si el p-valor no es menor que 0,05, no se afirma nada
nombres_esquina = {1: "Alto-Alto", 2: "Bajo-Alto", 3: "Bajo-Bajo", 4: "Alto-Bajo"}

grupos = []
for esquina, p in zip(lisa.q, lisa.p_sim):        # zip: recorre las dos listas a la vez
    if p < 0.05:
        grupos.append(nombres_esquina[esquina])
    else:
        grupos.append("No significativa")
pichincha["lisa"] = grupos
print(pichincha["lisa"].value_counts())
''')
py(r'''
colores = {"Alto-Alto": "#d7191c", "Bajo-Bajo": "#2c7bb6", "Alto-Bajo": "#fdae61", "Bajo-Alto": "#abd9e9",
           "Caliente": "#d7191c", "Fria": "#2c7bb6", "No significativa": "#e3e7ec"}

eje = pichincha.plot(color=pichincha["lisa"].map(colores), edgecolor="white", figsize=(10, 7))
for nombre in ["Quito", "Pifo", "Mindo", "Machachi"]:   # unos nombres, para ubicarse
    punto = pichincha.geometry[nombre].representative_point()
    eje.annotate(nombre, (punto.x, punto.y), ha="center", fontsize=9)
eje.set_title("LISA: densidad de población de Pichincha")
eje.set_axis_off()
plt.show()

# 🔴 Alto-Alto: Quito y sus valles · 🔵 Bajo-Bajo: el noroccidente (Mindo, Pacto, Los Bancos)
# 🩵 Bajo-Alto: Guangopolo y Uyumbicho, con poca gente entre parroquias llenas: las raras (se ven
#    de cerca en el §4.4)
# ⬜ No significativa: el parecido podría ser casualidad
''')

md("""
### 4.2 📦 LISA en las 1 021 parroquias

`ge.lisa` hace los mismos tres pasos con la tasa de incidentes de todo el país.
""")
ver_funcion("ge.lisa")
py(r'''
locales = ge.lisa()
print(locales.attrs["conteo"])                    # cuántas parroquias en cada grupo

livianas = locales.copy()
livianas["geometry"] = locales.simplify(0.003)    # menos puntos en cada borde, para que el mapa no pese
ge.mapa_local(livianas)
''')
py(r'''
# ¿En qué provincias están las Alto-Alto?
altas = locales[locales["grupo"] == "Alto-Alto"]  # solo las rojas
altas["provincia"].value_counts().head(5)

# 🔴 76 Alto-Alto: 29 están en Pichincha. Tienen muchos incidentes por habitante, y sus vecinas también
# 🔵 70 Bajo-Bajo: 24 están en Loja
# 🩵 36 Bajo-Alto: tranquilas, junto a parroquias con tasas altas · 🟠 11 Alto-Bajo: al revés
# ⬜ 828 No significativa: 8 de cada 10. No se afirma nada de ellas
# Ojo: estos incidentes son SIMULADOS. Los reales se ven en el §6.
''')
md("""
### 4.3 Cuidado: con muchas pruebas, algunas salen por suerte

**La prueba:** barajar las tasas de todo el país (3.2) y aplicar LISA. En ese mapa **no hay ningún
patrón**: todo lo que salga de color es falso.

**Solución:** pedirle más a cada parroquia. La corrección se llama **FDR** (tasa de falsos
descubrimientos).
""")
py(r'''
falso = ge.tasa_por_parroquia()
falso["tasa"] = np.random.default_rng(1).permutation(falso["tasa"])   # las mismas tasas, en otras parroquias

mapa_falso = ge.lisa(falso, "tasa")
corregido = ge.lisa(corregir=True)                # True: aplica la corrección FDR

print("Mapa barajado:              ", mapa_falso.attrs["significativas_sin_corregir"], "de color, todas falsas")
print("Mapa barajado, corregido:   ", mapa_falso.attrs["significativas_fdr"])
print("Mapa verdadero:             ", locales.attrs["significativas_sin_corregir"], "de color")
print("Mapa verdadero, corregido:  ", corregido.attrs["significativas_fdr"])

# Es como la lotería: con un boleto es difícil ganar; con 1 019, alguno sale. Aquí hay una prueba por parroquia
# Sin corregir → para EXPLORAR: dónde conviene mirar. Muchas podrían ser suerte
# Corregidas   → para AFIRMAR: FDR no dejó pasar ninguna del mapa falso
''')

md("""
### 4.4 🔍 Getis-Ord: yo y mis vecinas, juntas

**Qué es:** un buscador de focos. Suma el valor de una zona **y** el de sus vecinas, y compara esa
suma con la que **le tocaría** a un grupo de ese tamaño. Mucho más → **caliente**; mucho menos →
**fría**. Se llama así por sus autores, Getis y Ord.

A mano, con Guangopolo; después, con `esda.G_Local`.
""")
py(r'''
# A mano: Guangopolo y sus vecinas
grupo = ["Guangopolo"] + reina_p.neighbors["Guangopolo"]   # ella + sus 5 vecinas
print(pichincha["densidad"][grupo].round(1))

suma = pichincha["densidad"][grupo].sum()
le_tocaria = len(grupo) * pichincha["densidad"].mean()     # 6 parroquias × el promedio de Pichincha
print(f"El grupo suma:  {suma:.0f}")
print(f"Le tocaría:     {len(grupo)} × {pichincha['densidad'].mean():.1f} = {le_tocaria:.0f}")

# 129 contra 31: cuatro veces más. El grupo es CALIENTE, aunque Guangopolo sola tenga 4.
# LISA la COMPARA con sus vecinas: «es distinta» (Bajo-Alto). Getis-Ord la JUNTA: «está en un foco».
''')

py(r'''
reina_p.transform = "b"                           # "b" = unos y ceros: Getis-Ord SUMA al grupo (2.4)
getis = esda.G_Local(
    pichincha["densidad"],
    reina_p,
    star=True,                                    # True: la zona cuenta junto a sus vecinas (el * de Gi*)
    permutations=999,
    seed=1,
)
reina_p.transform = "r"                           # se deja como estaba

# .Zs: positivo si el grupo suma más de lo normal, negativo si suma menos · .p_sim: el p-valor
grupos = []
for puntaje, p in zip(getis.Zs, getis.p_sim):
    if p >= 0.05:
        grupos.append("No significativa")
    elif puntaje > 0:
        grupos.append("Caliente")
    else:
        grupos.append("Fria")
pichincha["getis"] = grupos
print(pichincha["getis"].value_counts())
''')
py(r'''
# Los dos mapas, de cerca: Quito y sus valles
figura, ejes = plt.subplots(1, 2, figsize=(14, 8))
for eje, metodo in zip(ejes, ["lisa", "getis"]):
    pichincha.plot(color=pichincha[metodo].map(colores), edgecolor="white", ax=eje)
    for nombre in ["Guangopolo", "Uyumbicho"]:
        punto = pichincha.geometry[nombre].representative_point()
        eje.annotate(nombre, (punto.x, punto.y), xytext=(punto.x + 9000, punto.y - 6000),   # el nombre, a un lado
                     arrowprops={"arrowstyle": "->"})
    eje.set_xlim(760_000, 810_000)                # el pedazo del mapa que se ve, en metros
    eje.set_ylim(9_945_000, 10_005_000)
    eje.set_title(metodo)
    eje.set_axis_off()
plt.show()

pichincha.loc[["Quito", "Guangopolo", "Uyumbicho", "Mindo"], ["densidad", "lisa", "getis"]].round(1)

# Coinciden en casi todo. Cambian Guangopolo y Uyumbicho: raras para LISA, calientes para Getis-Ord.
''')
md("""
### 4.5 📦 Getis-Ord en las 1 021 parroquias
""")
ver_funcion("ge.getis_ord")
py(r'''
calientes = ge.getis_ord()                        # lo mismo, con la tasa de incidentes de todo el país
print(calientes.attrs["conteo"])

livianas = calientes.copy()
livianas["geometry"] = calientes.simplify(0.003)
ge.mapa_local(livianas)
''')
py(r'''
# ¿En qué se diferencia de LISA? Cada fila, un grupo de LISA; cada columna, uno de Getis-Ord
pd.crosstab(locales["grupo"], calientes["grupo"], rownames=["LISA"], colnames=["Getis-Ord"])

# 113 calientes = 76 Alto-Alto + 36 Bajo-Alto + 1 Alto-Bajo
# 80 frías      = 70 Bajo-Bajo + 10 Alto-Bajo
# Son las MISMAS 193 parroquias: Getis-Ord dice si el grupo es caliente o frío; LISA, además, cuáles son raras.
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
CORREGIR = False     # True para la corrección FDR

# --- de aquí para abajo no hace falta cambiar nada ---
if METODO == "lisa":
    mio = ge.lisa(tipo_delito=DELITO, corregir=CORREGIR)
else:
    mio = ge.getis_ord(tipo_delito=DELITO, corregir=CORREGIR)
print(mio.attrs["conteo"])
focos = mio[mio["grupo"].isin(["Alto-Alto", "Caliente"])]
focos = focos.sort_values("tasa", ascending=False).head()
focos[["nombre_visible", "canton", "incidentes", "poblacion", "tasa"]]
''')

# ══════════════════════════════════════════════════════════════════════════ §5
md("""
## 5. Grupos de puntos: vecino más cercano, DBSCAN y HDBSCAN

Hasta aquí, **zonas** con un valor. Ahora, **puntos** sueltos: solo hay distancias. Tres preguntas:

| Pregunta | Método |
| --- | --- |
| ¿Los puntos se agrupan, o están repartidos al azar? | **Vecino más cercano** (índice R) |
| ¿Qué grupos hay, si digo qué tan cerca es «juntos»? | **DBSCAN** |
| ¿Y si no sé qué distancia poner? | **HDBSCAN** |

### 5.1 🔍 Diez puntos y su vecino más cercano

**Qué queremos:** para cada punto, la distancia al que tiene más cerca → `NearestNeighbors`.
""")
py(r'''
diez = np.array([
    [0, 0], [0, 1], [1, 0], [1, 1],               # un montón de 4
    [10, 10], [10, 11], [11, 10], [11, 11],       # otro montón de 4
    [25, 0], [0, 25],                             # dos sueltos
])

plt.scatter(diez[:, 0], diez[:, 1], s=40)         # [:, 0] = la columna x · [:, 1] = la columna y
plt.title("Diez puntos")
plt.show()
''')
py(r'''
from sklearn.neighbors import NearestNeighbors

buscador = NearestNeighbors(
    n_neighbors=2,                                # 2, porque el más cercano a cada punto es él mismo (a 0)
).fit(diez)                                       # fit: aprende dónde está cada punto
distancias, _ = buscador.kneighbors(diez)         # para cada punto: las 2 distancias (y quiénes son: _)
al_vecino = distancias[:, 1]                      # la segunda columna: la distancia al vecino de verdad
print(al_vecino.round(1))

# Los 8 de los montones tienen su vecino a 1; los 2 sueltos, a 17.
''')

md("""
### 5.2 📦 Los cajeros de Quito: cómo vienen

1. **Abrirlos** → `gt.cargar_cajeros()` (módulo 03): un registro por cajero **y por mes**.
2. **Un punto por cajero** → quitar los meses repetidos.
3. **Solo Quito urbano** y **en metros**, para medir distancias.
""")
py(r'''
# 1 · Cómo vienen
registros = gt.cargar_cajeros()

# 🗂️ CAJEROS: 25 028 filas, una por cajero y mes (4 meses de 2020)
print("Registros:", len(registros))
registros[["id_cajero", "institucion", "nombre_cajero", "direccion", "geometry"]].head(3)
''')
py(r'''
# 2 · Un punto por cajero
cajeros = registros.drop_duplicates(subset="id_cajero")   # se queda con la primera fila de cada cajero
cajeros = cajeros.to_crs(32717)                   # 3 · a metros

# 3 · Solo Quito urbano
contorno = quito.union_all()                      # todas las zonas de 1.4, juntas en una sola figura
cajeros = cajeros[cajeros.within(contorno)]       # within: los que caen adentro (módulo 02)
print("Cajeros en Quito urbano:", len(cajeros))

eje = quito.plot(color="#e9edf3", figsize=(5, 9))
cajeros.plot(ax=eje, color="#c0392b", markersize=3)
eje.set_axis_off()
plt.show()
''')

md("""
### 5.3 📦 El índice R: ¿40 metros es poco?

**Qué queremos:** decidir si los cajeros se agrupan. Un cajero de Quito tiene a otro a **40 m** en
promedio. ¿Es poco? Solo se sabe **comparando** con un Quito donde los cajeros se ponen al azar.

1. **Lo observado** → la distancia promedio al vecino, con los cajeros de verdad.
2. **Lo que habría al azar** → lanzar la misma cantidad de puntos sobre Quito y medir igual.
3. **R = observado ÷ azar.**

| R | Se lee |
| --- | --- |
| **Menor que 1** | Agrupados: el vecino está más cerca de lo que pondría el azar |
| **Cerca de 1** | Al azar |
| **Mayor que 1** | Repartidos parejo, como árboles en un huerto (máximo: 2,15) |
""")
py(r'''
# 1 · Lo observado: como en 5.1, con los 1 488 cajeros
xy = np.column_stack([cajeros.geometry.x, cajeros.geometry.y])   # una tabla de dos columnas: x, y en metros
distancias, _ = NearestNeighbors(n_neighbors=2).fit(xy).kneighbors(xy)
observada = distancias[:, 1].mean()
print(f"Observada: {observada:.0f} m")
''')
py(r'''
# 2 · Lo que habría al azar: lanzar puntos sobre el rectángulo de Quito y quedarse con los que caen adentro
generador = np.random.default_rng(1)
oeste, sur, este, norte = contorno.bounds         # los bordes de Quito, en metros
equis = generador.uniform(oeste, este, 10_000)    # 10 000 números al azar entre el oeste y el este
yes = generador.uniform(sur, norte, 10_000)
lanzados = gpd.GeoSeries(gpd.points_from_xy(equis, yes), crs=32717)
lanzados = lanzados[lanzados.within(contorno)].head(len(cajeros))   # los mismos 1 488

xy_azar = np.column_stack([lanzados.x, lanzados.y])
distancias, _ = NearestNeighbors(n_neighbors=2).fit(xy_azar).kneighbors(xy_azar)
simulada = distancias[:, 1].mean()
print(f"Al azar: {simulada:.0f} m")
''')
py(r'''
figura, ejes = plt.subplots(1, 2, figsize=(9, 8))
for eje, puntos, titulo in [(ejes[0], cajeros.geometry, f"De verdad: {observada:.0f} m"),
                            (ejes[1], lanzados, f"Al azar: {simulada:.0f} m")]:
    quito.plot(ax=eje, color="#e9edf3")
    puntos.plot(ax=eje, color="#c0392b", markersize=3)
    eje.set_title(titulo)
    eje.set_axis_off()
plt.show()
''')
py(r'''
# 3 · ¿Y sin lanzar puntos? Se reparte el terreno: un lote igual para cada cajero
lote = contorno.area / len(cajeros)               # metros cuadrados que le tocan a cada uno
lado = np.sqrt(lote)                              # el lado de ese lote, si fuera un cuadrado
al_azar = lado / 2                                # Clark y Evans (1954): el azar deja al vecino a medio lado
print(f"Terreno: {contorno.area / 1e6:.0f} km² ÷ {len(cajeros)} cajeros = {lote:,.0f} m² por cajero")
print(f"Lado del lote: {lado:.0f} m → la mitad: {al_azar:.0f} m")

# Casi lo mismo que lanzando los puntos. No es un número fijo: con más cajeros, o menos terreno, baja
''')
py(r'''
# 4 · R
R = observada / al_azar
print(f"R = {observada:.0f} ÷ {al_azar:.0f} = {R:.2f}")

# Cerca de 0 → casi todos encima · cerca de 1 → al azar · más de 1 → separados, hasta 2,15
# R = 0,16: el vecino está a solo el 16 % de la distancia que pondría el azar. Muy agrupados.
# Ojo: Quito urbano incluye laderas del Pichincha donde nadie pondría un cajero. Eso baja el R:
# con solo la parte habitada seguirían agrupados, pero algo menos.
''')

md("""
### 5.4 🔍 DBSCAN: cómo crece un grupo

**Qué queremos:** saber **qué** grupos hay. DBSCAN funciona como una mancha que se extiende:

1. Empieza en un punto y traza un círculo de radio **`eps`**.
2. Si adentro hay al menos **`min_samples`** puntos (contándose él), nace un grupo.
3. Cada punto que entró traza su propio círculo y mete a los suyos.
4. Cuando nadie más entra, el grupo está completo. Los que no entraron en ninguno son **ruido**.
""")
py(r'''
# A mano, con los diez puntos: ¿quién entra en el grupo del punto 0, ronda por ronda? (eps = 1)
adentro = {0}                                     # empieza solo el punto 0, el de (0, 0)
for ronda in [1, 2, 3]:
    nuevos = set()
    for punto in adentro:
        distancia = np.sqrt(((diez - diez[punto]) ** 2).sum(axis=1))   # de ese punto a los diez
        cercanos = np.where(distancia <= 1)[0]    # los que caen en su círculo
        nuevos.update(cercanos.tolist())
    adentro = adentro | nuevos                    # | : juntar los dos conjuntos
    print(f"Ronda {ronda}: {sorted(adentro)}")

# Ronda 1: entran el 1 y el 2. Ronda 2: ellos traen al 3, que estaba lejos del 0. Ronda 3: nadie más.
''')
py(r'''
from sklearn.cluster import DBSCAN

figura, ejes = plt.subplots(1, 3, figsize=(14, 4.5))
for eje, distancia in zip(ejes, [0.5, 2, 15]):
    grupos = DBSCAN(
        eps=distancia,                            # el radio del círculo: qué tan cerca es «juntos»
        min_samples=3,                            # al menos 3 puntos para formar un grupo
    ).fit_predict(diez)                           # fit_predict: el grupo de cada punto; −1 = ruido
    colores_puntos = pd.Series(grupos).map({-1: "#b8c2d0", 0: "#c0392b", 1: "#2c5d8a"})   # gris: ruido
    eje.scatter(diez[:, 0], diez[:, 1], c=colores_puntos, s=40)
    eje.set_title(f"eps = {distancia}: {grupos.max() + 1} grupos, {(grupos == -1).sum()} de ruido")
plt.show()

# 0,5 → muy chico: nadie alcanza a nadie, todo es ruido
# 2   → los dos montones
# 15  → muy grande: los dos montones se juntan en uno. La distancia decide cuántos grupos hay
''')

md("""
### 5.5 🔍 HDBSCAN: sin decirle la distancia

**Qué queremos:** lo mismo, sin elegir `eps`. HDBSCAN prueba **todas** las distancias, de chica a
grande, y se queda con los grupos que **duran más** sin romperse ni juntarse. Solo pide el tamaño
mínimo de un grupo.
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
### 5.6 📦 Los grupos de cajeros de Quito

**Qué queremos:** las zonas bancarias de Quito. Para DBSCAN hay que traducir los dos números a la
calle:

- `eps=300` → **300 metros**: 4 minutos a pie (a 75 m por minuto, módulo 06). «Juntos» = los
  alcanzo caminando.
- `min_samples=5` → **5 cajeros**: menos que eso es una agencia suelta, no una zona bancaria.
""")
py(r'''
# ¿Y si cambio los 300 metros?
for distancia in [200, 300, 500]:
    grupos = DBSCAN(eps=distancia, min_samples=5).fit_predict(xy)
    tamanos = pd.Series(grupos[grupos >= 0]).value_counts()   # cuántos cajeros tiene cada grupo
    print(f"{distancia} m → {len(tamanos)} grupos · el más grande: {tamanos.max()} cajeros · ruido: {(grupos == -1).sum()}")

# Con más distancia, los grupos se tocan y se juntan: hay menos, pero uno se traga a los demás.
# Con 500 m, la mitad de los cajeros de Quito queda en un solo grupo: ya no dice nada.
''')
py(r'''
# DBSCAN con 300 m y HDBSCAN, lado a lado
cajeros["dbscan"] = DBSCAN(eps=300, min_samples=5).fit_predict(xy)
cajeros["hdbscan"] = HDBSCAN(min_cluster_size=10, copy=True).fit_predict(xy)   # al menos 10 cajeros por grupo

filas = []
for metodo in ["dbscan", "hdbscan"]:
    en_grupo = cajeros[cajeros[metodo] >= 0]      # sin el ruido
    filas.append({
        "método": metodo,
        "grupos": en_grupo[metodo].nunique(),     # nunique: cuántos valores distintos
        "cajeros en algún grupo": len(en_grupo),
        "cajeros sueltos (ruido)": len(cajeros) - len(en_grupo),
        "el grupo más grande": en_grupo[metodo].value_counts().max(),
    })
pd.DataFrame(filas)

# DBSCAN → con la misma distancia en todas partes, el centro norte se junta en dos grupos enormes
# HDBSCAN → parte esa zona en grupos más chicos; a cambio, deja más cajeros sueltos
''')
py(r'''
dibujo = cajeros.to_crs(4326)                     # a grados, para el mapa
dibujo["grupo"] = dibujo["hdbscan"].astype(str)   # como texto: cada grupo, un color
mapa = dibujo[dibujo["hdbscan"] == -1].explore(color="#9e9e9e", marker_kwds={"radius": 2})   # gris: ruido
dibujo[dibujo["hdbscan"] >= 0].explore(
    m=mapa,
    column="grupo",
    cmap="tab20",                                 # 20 colores; con 51 grupos se repiten
    legend=False,
    marker_kwds={"radius": 4},
    tooltip=["institucion", "nombre_cajero", "grupo"],
)

# Los más grandes: el Centro Histórico, el Condado, Quitumbe, el Mall El Jardín y la Villaflora.
# Ojo: DBSCAN y HDBSCAN siempre encuentran algo. La prueba de que hay agrupación es el R (5.3).
''')
md("""
### 5.7 📦 La función del curso: los incidentes de Quito

`ge.clusters_puntos` hace lo de 5.6 (HDBSCAN) con los incidentes de Quito urbano. Es la que usa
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
2022. Vienen **contadas por parroquia**, sin la ubicación de cada una: por eso aquí sirven Moran,
LISA y Getis-Ord, y no DBSCAN.

### 6.1 Cómo viene la base
""")
py(r'''
# ¿DE DÓNDE SALIÓ? (solo para leer: ya está descargada)
#   https://www.datosabiertos.gob.ec  → buscar «ECU 911, Base de Emergencias» (licencia libre, CC-BY)
# Para otro año, en la terminal:

# python scripts/descargar_ecu911.py --anio 2024
''')
py(r'''
emergencias = ge.cargar_emergencias_ecu911()      # 2022

# 🗂️ ECU 911: una fila por parroquia, servicio y subtipo de emergencia
#   · codigo_parroquia = el código del INEC: con él se une al mapa y a la población
#   · servicio         = quién respondió (Seguridad Ciudadana, Gestión Sanitaria…)
#   · subtipo          = qué pasó
#   · emergencias      = cuántas en el año
print("Emergencias en 2022:", emergencias["emergencias"].sum())
emergencias.head(3)
''')
py(r'''
# Las cinco categorías del curso: cada una junta varios subtipos
for categoria, descripcion in ge.CATEGORIAS_ECU911.items():
    print(f"{categoria:10} → {descripcion}")

# La tasa de una categoría, por parroquia: emergencias ÷ población × 1 000
violencia = ge.tasa_ecu911("violencia")
violencia.drop(columns="geometry").head(3)
''')
md("""
### 6.2 ¿Se agrupan?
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
### 6.3 ¿Dónde? El mapa y la tabla, juntos

**Qué queremos:** entender por qué una parroquia sale roja. Se mira su tasa **y la de sus vecinas**.
""")
py(r'''
violencia_lisa = ge.lisa(violencia, "tasa")
print(violencia_lisa.attrs["conteo"])

livianas = violencia_lisa.copy()
livianas["geometry"] = violencia_lisa.simplify(0.003)
ge.mapa_local(livianas)
''')
py(r'''
# La tasa de las vecinas, con los pasos del §2 y el §3
en_metros = violencia_lisa.to_crs(32717)
reina_pais = libpysal.weights.Queen.from_dataframe(en_metros, use_index=True, silence_warnings=True)
reina_pais.transform = "r"
violencia_lisa["tasa_vecinas"] = libpysal.weights.lag_spatial(reina_pais, violencia_lisa["tasa"])

print(f"Promedio del país: {violencia_lisa['tasa'].mean():.1f} por cada 1 000 habitantes")
rojas = violencia_lisa[violencia_lisa["grupo"] == "Alto-Alto"]
rojas = rojas.sort_values("tasa", ascending=False)
rojas[["nombre_visible", "canton", "poblacion", "emergencias", "tasa", "tasa_vecinas"]].head().round(1)

# Roja = su tasa Y la de sus vecinas pasan el promedio del país.
# Ojo con las de poca población: pocas emergencias bastan para una tasa enorme.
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
