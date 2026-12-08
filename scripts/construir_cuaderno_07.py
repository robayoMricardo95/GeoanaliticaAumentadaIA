"""Genera notebooks/07_estadistica.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_07.py .
    python scripts/construir_cuaderno_07.py . soluciones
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


def manos_a_la_obra(titulo, consigna, codigo):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS."""
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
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
| 9 | Lo que corregimos del script de R | — |
| 10 | Taller: ¿se agrupan los delitos de verdad? | 🧩 Taller con revisión automática |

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
py("""
import time
import warnings

import pandas as pd
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import agentes as ga
from geoia import estadistica as ge
from geoia import operaciones as go
from geoia.tools import HERRAMIENTAS_ESTADISTICA

warnings.filterwarnings("ignore")
# Números completos, sin notación científica: -7.85e+13 se ve como -78549370000000
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))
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
""")
py("""
patrones = {patron: ge.malla_ejemplo(patron) for patron in ("agrupado", "ajedrez", "azar")}
pd.DataFrame([{"patrón": nombre, "I de Moran": ge.moran_global(malla, "valor", "torre")["I"]}
              for nombre, malla in patrones.items()])
""")
py("""
import matplotlib.pyplot as plt

figura, ejes = plt.subplots(1, 3, figsize=(12, 4))
for eje, (nombre, malla) in zip(ejes, patrones.items()):
    malla.plot(column="valor", cmap="RdYlBu_r", ax=eje)
    eje.set_title(nombre)
    eje.set_axis_off()
""")
md("""
### 1.2 Un dato real: la densidad de población de Quito

Mismo fenómeno, dos escalas: por **sector censal** (4 758) y por **zona censal** (504). La escala se
elige y se dice.
""")
py("""
pd.DataFrame([{"escala": nivel, "zonas": len(datos := ge.densidad_quito(nivel)),
               "I de Moran": ge.moran_global(datos, "densidad")["I"]}
              for nivel in ("sector", "zona")])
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

La celda del centro (4) y la de una esquina (0) en una malla de 3 × 3:
""")
py("""
malla = ge.malla_ejemplo(lado=3)
pd.DataFrame([{"criterio": c, "vecinos del centro": w.cardinalities[4],
               "vecinos de la esquina": w.cardinalities[0]}
              for c in ("torre", "alfil", "reina")
              for w, _ in [ge.pesos_espaciales(malla, c, tolerancia_m=0)]])
""")
md("""
### 2.2 En las parroquias: la tasa de incidentes

Primero, la **tasa** por 100 000 habitantes por parroquia (población del Censo 2022). Galápagos
queda fuera: no tiene vecinos por contigüidad.
""")
py("""
inicio = time.perf_counter()
zonas = ge.tasa_por_parroquia()
print(f"{len(zonas)} parroquias en {time.perf_counter() - inicio:.1f} s · sin unir: {zonas.attrs['sin_unir']}")
zonas.sort_values("tasa", ascending=False).head()
""")
md("### 2.3 Cinco criterios, cinco historias")
py("""
ge.comparar_criterios(zonas)
""")
md("""
**Lea las islas.** Con la reina **estricta**, Cuenca urbana y Huaquillas quedan sin vecinos: los
límites del INEC de 2012 tienen **rendijas** que no se ven en el mapa. Con 10 m de tolerancia solo
quedan las islas reales (Jambelí y Puná). Con distancia de 10 km, cientos de parroquias grandes se
quedan solas: sus centros están lejos.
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
""")
py("""
resultado = ge.moran_global()
print(resultado["interpretacion"])
resultado
""")
md("""
### 3.2 Tasa, no conteo

El script de R aplicaba Moran a **conteos**. Con conteos, Moran mide dónde vive la gente:
""")
py("""
pd.DataFrame([{"variable": v, "I de Moran": ge.moran_global(variable=v)["I"],
               "p-valor": ge.moran_global(variable=v)["p_valor"]} for v in ("tasa", "incidentes")])
""")
md("### 3.3 El diagrama de dispersión de Moran")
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
""")
py("""
inicio = time.perf_counter()
locales = ge.lisa()
print(f"Calculado en {time.perf_counter() - inicio:.1f} s con {locales.attrs['permutaciones']} permutaciones")
locales.attrs["conteo"]
""")
py("""
ge.mapa_local(locales)
""")
md("""
### 4.2 Muchas pruebas a la vez: la tasa de falsos descubrimientos

Se hizo **una prueba por parroquia**. Al 5 %, unas 50 de 1 000 salen "significativas" por puro
azar. La corrección por **tasa de falsos descubrimientos** exige más:
""")
py("""
corregido = ge.lisa(corregir=True)
print(f"Sin corregir: {locales.attrs['significativas_sin_corregir']} · corregido: "
      f"{corregido.attrs['significativas_fdr']}")
corregido.attrs["conteo"]
""")
md("""
Por eso usamos **9 999 permutaciones**: con 999, el p más chico posible es 0,001 y la corrección no
deja ninguna parroquia.

### 4.3 Getis-Ord Gi*: calientes y frías
""")
py("""
getis = ge.getis_ord()
display(getis.attrs["conteo"])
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
""")
py("""
inicio = time.perf_counter()
puntos = ge.clusters_puntos(tamano_minimo=100)
print(f"{time.perf_counter() - inicio:.1f} s · {puntos.attrs}")
ge.resumen_clusters(puntos).head().drop(columns="geometry")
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
""")
py("""
emergencias = ge.cargar_emergencias_ecu911()
print(f"{emergencias['emergencias'].sum():,} emergencias en 2022".replace(",", " "))
emergencias.groupby("servicio")["emergencias"].sum().sort_values(ascending=False).to_frame()
""")
py("""
pd.DataFrame([{"categoría": c, "qué incluye": d} for c, d in ge.CATEGORIAS_ECU911.items()])
""")
md("""
### 6.2 ¿Se agrupan? Moran con datos reales

La tasa es por **1 000 habitantes** (las emergencias son muchas más que los incidentes simulados).
""")
py("""
inicio = time.perf_counter()
reales = pd.DataFrame([{"categoría": c, "emergencias": int(z["emergencias"].sum()),
                        **{k: v for k, v in ge.moran_global(z, "tasa").items() if k in ("I", "p_valor")}}
                       for c in ge.CATEGORIAS_ECU911 for z in [ge.tasa_ecu911(c)]])
print(f"{time.perf_counter() - inicio:.0f} s")
reales.sort_values("I", ascending=False)
""")
md("""
**Lea la tabla:** todas las categorías se agrupan (p = 0,001), pero no por igual. La **violencia
intrafamiliar y contra la mujer** es la más agrupada: no está repartida al azar en el territorio.

### 6.3 ¿Dónde? Las zonas calientes de la violencia reportada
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

Con el mismo método, ¿el robo simulado del curso se parece al robo real?
""")
py("""
ge.comparar_simulado_real("robos")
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
lectura. El coordinador no se reescribe.
""")
py("""
for nombre in ga.ESPECIALISTAS:
    print("•", nombre)
for herramienta in HERRAMIENTAS_ESTADISTICA:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")
md("Sin clave, un modelo de ensayo deja ver la delegación:")
py("""
pregunta = "¿Los robos a personas se agrupan en parroquias vecinas?"
equipo = ga.crear_coordinador(
    ga.ModeloEnsayo.con_guion([("herramienta", "estadistica_espacial", {"pregunta": pregunta}),
                               ("responder", "Sí: se agrupan, de forma moderada.")]),
    modelo_especialista=ga.ModeloEnsayo.con_guion([
        ("herramienta", "moran_global", {"tipo_delito": "ROBO A PERSONAS"}),
        ("responder", "Listo.")]))
respuesta = ga.preguntar(equipo, pregunta, ga.nueva_conversacion(), registrar=False)
for llamada in respuesta.llamadas:
    print(f"{llamada.especialista} → {llamada.herramienta}:\\n{llamada.resumen}")
""")

# ============================================================== §8
md("""
## 8. La página del tablero

La página **07 · Estadística espacial** (sección Análisis) tiene tres pestañas: Moran, LISA y
Getis-Ord, y HDBSCAN. Aquí la abrimos con AppTest:
""")
py("""
pagina = AppTest.from_file(str(RAIZ / "app" / "pages" / "07_estadistica.py"), default_timeout=300).run()
[(m.label, m.value) for m in pagina.metric]
""")
md("Para usarla de verdad: `streamlit run app/main.py` → **Análisis** → **07 · Estadística espacial**.")

# ============================================================== §9
md("""
## 9. Lo que corregimos del script de R

| Tema | El script `Estadistica espacial.R` | En el curso |
| --- | --- | --- |
| Torre y reina | Las armaba con k vecinos (`knearneigh`) | Por fronteras compartidas (`pesos_espaciales(..., "torre")`); con k = 4 solo sale la torre en una malla perfecta |
| Distancia | `dnearneigh(..., 0.0007)` comentado como km | Estaba en **grados**; aquí todo en metros (EPSG:32717) |
| Prueba de Moran | `alternative = "greater"` comentado como "dos colas" | Es de **una cola**: solo busca agrupamiento |
| Variable | Conteos de delitos | **Tasas** por 100 000 habitantes (§3.2) |
| Paquetes | `sp`, `rgdal`, `+init=epsg` | Obsoletos; aquí `libpysal` y `esda` |

La diferencia de k vecinos frente a la torre, en una malla y en las parroquias:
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
