"""Genera notebooks/09_modelos.ipynb (y con el argumento "soluciones", el de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_09.py .
    python scripts/construir_cuaderno_09.py . soluciones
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
# Módulo 09 · Machine learning, deep learning y cierre

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del último módulo. Va de la mano con la presentación: cada
lámina dice a qué sección venir (📓 **Cuaderno §N**).

| § | Sección | ✏️ Para practicar en casa |
| --- | --- | --- |
| 0 | Preparar el entorno | — |
| 1 | Las parroquias como tabla | ✏️ Otra emergencia |
| 2 | La nota honesta: validación espacial | ✏️ Sus propios competidores |
| 3 | Optuna: afinar a los competidores | ✏️ Otro modelo, más pruebas |
| 4 | SHAP: ¿por qué esta parroquia sale alta? | ✏️ Su parroquia |
| 5 | Red neuronal: un competidor más | ✏️ Más o menos épocas |
| 6 | Red neuronal de grafos | ✏️ Capas y tipo |
| 7 | **Caso de negocio: ¿qué tienda de Iowa vende más y por qué?** | ✏️ Su tienda |
| 8 | El especialista y la demo final | — |
| 9 | La página del tablero | — |
| 10 | Taller: ¿qué modelo gana de verdad? | 🧩 Taller con revisión automática |

### Cómo leer este cuaderno

- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.

**Los datos son reales:** la tasa de emergencias del **ECU 911** por parroquia (2022, datos
abiertos CC-BY) con la población del **Censo 2022**, y las ventas de licor de **2 243 tiendas de
Iowa** (EE. UU., datos abiertos CC BY 4.0). Todo ya viene en el repositorio: nada se descarga en
clase.

**En casa (opcional):** primero ejecute la celda tal como viene y después cambie **solo los
valores en MAYÚSCULAS**.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `scikit-learn` | Modelos y validación cruzada | Random forest, procesos gaussianos, `KFold` y `GroupKFold` (§2) |
| `xgboost` | Árboles en fila que corrigen errores | El competidor más fuerte de los árboles (§2) |
| `optuna` | Buscar los mejores ajustes de forma inteligente | Afinar a los competidores con la nota honesta (§3) |
| `shap` | Explicar cada predicción | ¿Por qué esta parroquia sale alta? (§4) |
| `torch` | Redes neuronales | El perceptrón de §5 y la red de grafos a mano (§6) |
| `torch_geometric` | Redes neuronales de grafos | GraphSAGE y GCN sobre las parroquias (§6) |
| `geoia.modelos` (`gm`) | Las funciones oficiales del módulo | `gm.competencia()`, `gm.explicar_zona(...)` |
""")
md("""
**Qué hace la celda de abajo**

1. Trae las librerías de la tabla.
2. Oculta los avisos técnicos y muestra los números completos (sin `e+`).
3. Prepara `ver_codigo(...)`, que muestra con colores el código de cualquier función del curso.
4. Dice qué modelos compiten hoy.
""")
py("""
import time
import warnings

import pandas as pd
from streamlit.testing.v1 import AppTest

from geoia import RAIZ
from geoia import agentes as ga
from geoia import modelos as gm
from geoia.tools import HERRAMIENTAS_MODELOS

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Los competidores
print("Modelos que compiten:", ", ".join(gm.MODELOS.values()))
""")

# ============================================================== §1
md("""
## 1. Las parroquias como tabla

Un modelo solo ve columnas. Cada parroquia de Ecuador continental es una fila; lo que se predice es
la **tasa real de emergencias del ECU 911** por 1 000 habitantes. Las columnas existen para todo el
país: población y densidad (censo), coordenadas, si es urbana, altura (módulo 08) y distancia a la
cabecera del cantón. El **rezago** (la tasa de las vecinas) se calcula dentro de cada pliegue, solo
con las parroquias de entrenamiento: así el modelo no hace trampa.

Armamos la tabla para la categoría "seguridad" (lo cronometramos) y vemos las cinco parroquias con la
tasa más alta, con todas sus columnas:
""")
ver_funcion("gm.tabla_parroquias")
py("""
inicio = time.perf_counter()
tabla = gm.tabla_parroquias("seguridad")
print(f"{len(tabla)} parroquias en {time.perf_counter() - inicio:.1f} s · {tabla.attrs['fuente']}")
tabla[["nombre_visible", "provincia", "tasa", *gm.VARIABLES]].sort_values("tasa", ascending=False).head()
""")
manos_a_la_obra("otra emergencia", """
**Objetivo:** ver qué parroquias tienen la tasa más alta en otra categoría.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `CATEGORIA`.

**Qué debería ver:** las 5 parroquias con la tasa más alta. Recuerde: son alertas atendidas, no
delitos, y la población que pasa no es la que vive (piense en Tababela, el aeropuerto).
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CATEGORIA = "transito"     # "seguridad", "robos", "violencia", "transito" o "sanitaria"

# --- de aquí para abajo no hace falta cambiar nada ---
gm.tabla_parroquias(CATEGORIA).sort_values("tasa", ascending=False).head()[["nombre_visible", "canton", "poblacion", "tasa"]]
""")

# ============================================================== §2
md("""
## 2. La nota honesta: validación cruzada espacial

Dos maneras de separar entrenamiento y prueba, con 5 pliegues:

- **Aleatoria:** las parroquias se reparten al azar. La de prueba tiene a su vecina en el
  entrenamiento y el modelo "se copia".
- **Espacial:** se separan **provincias enteras**. El modelo predice provincias que nunca vio.

Compiten siete modelos con la misma partición. Lo cronometramos; como referencia, el error de
predecir siempre el promedio. La tabla: el error de cada modelo con cada nota y cuánto empeora.
""")
ver_funcion("gm.competencia")
py("""
inicio = time.perf_counter()
competencia = gm.competencia("seguridad")
print(f"{time.perf_counter() - inicio:.0f} s · error si se predice el promedio: {competencia.attrs['error_media']:.1f}")
competencia[["nombre", "aleatoria", "espacial", "diferencia", "segundos"]].round(1)
""")
md("""
**Lea la tabla:** todos los modelos empeoran con la nota espacial. La aleatoria es optimista
porque las parroquias vecinas se parecen (es la autocorrelación del módulo 07). Con la nota
honesta, el ganador cambia.
""")
manos_a_la_obra("sus propios competidores", """
**Objetivo:** comparar solo los modelos que le interesan en otra categoría.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `CATEGORIA` y la lista `MODELOS`.

**Qué debería ver:** la tabla con las dos notas de sus modelos.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CATEGORIA = "robos"
MODELOS = ["referencia", "bosque", "xgboost", "grafo_sage"]   # claves de gm.MODELOS

# --- de aquí para abajo no hace falta cambiar nada ---
gm.competencia(CATEGORIA, MODELOS)[["nombre", "aleatoria", "espacial", "diferencia"]].round(1)
""")

# ============================================================== §3
md("""
## 3. Optuna: afinar a los competidores

Optuna prueba combinaciones de ajustes y aprende de las pruebas anteriores. La nota que optimiza es
la **espacial**: si se afinara con la aleatoria, se afinaría para hacer trampa. La primera prueba es
la configuración por defecto, así que nunca empeora. Afinamos XGBoost con 20 pruebas: la nota antes
y después, los mejores ajustes y la historia de las pruebas.
""")
ver_funcion("gm.afinar")
py("""
afinado = gm.afinar("xgboost", "seguridad", pruebas=20)
print(f"XGBoost: {afinado['nota_defecto']:.2f} → {afinado['nota_afinada']:.2f} en {afinado['segundos']:.0f} s")
print("Mejores ajustes:", afinado["mejores_ajustes"])
gm.grafico_optuna(afinado)
""")
md("""
**Lea los ajustes:** Optuna suele preferir árboles **poco profundos** y hojas grandes. Con la nota
honesta, lo simple generaliza mejor a provincias que el modelo no vio. Tres competidores, con su
nota espacial por defecto y afinada:
""")
py("""
gm.competencia("seguridad", ["xgboost", "bosque", "red_neuronal"], afinados=True)[["nombre", "espacial", "afinado"]].round(2)
""")
manos_a_la_obra("otro modelo, más pruebas", """
**Objetivo:** afinar otro competidor y ver cuánto mejora.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `MODELO` y `PRUEBAS`.

**Qué debería ver:** la nota antes y después y la historia de las pruebas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
MODELO = "bosque"      # "bosque", "xgboost" o "red_neuronal"
PRUEBAS = 10           # de 2 a 100 (más pruebas, más tiempo)

# --- de aquí para abajo no hace falta cambiar nada ---
mio = gm.afinar(MODELO, pruebas=PRUEBAS)
print(f"{mio['nota_defecto']:.2f} → {mio['nota_afinada']:.2f}")
gm.grafico_optuna(mio)
""")

# ============================================================== §4
md("""
## 4. SHAP: ¿por qué esta parroquia sale alta?

SHAP reparte cada predicción entre las variables: cuánto la subió o la bajó cada una. La suma de
los aportes más el valor base da exactamente la predicción.

### 4.1 Lo que más pesa, en general

Cuánto aporta cada variable, en promedio, a las predicciones de XGBoost:
""")
ver_funcion("gm.explicar", "gm.explicar_zona")
py("""
gm.explicar("xgboost").round(2)
""")
md("### 4.2 Una parroquia: Tababela, el aeropuerto de Quito\n\nLa explicación en español, la comprobación (valor base + aportes = predicción) y la cascada de aportes:")
py("""
explicacion = gm.explicar_zona("Tababela")
print(explicacion["interpretacion"])
print(f"Comprobación: {explicacion['valor_base']:.2f} + {explicacion['aportes']['aporte'].sum():.2f} = {explicacion['prediccion']:.2f}")
gm.grafico_explicacion(explicacion)
""")
md("### 4.3 El mapa del aporte de una variable\n\nCuánto sube o baja el rezago la predicción de cada parroquia:")
py("""
gm.mapa_shap("rezago")
""")
md("### 4.4 ¿Random forest y XGBoost explican lo mismo?\n\nLa importancia de cada variable según los dos modelos, lado a lado:")
py("""
gm.comparar_shap().round(2)
""")
md("""
**SHAP explica el modelo, no la realidad.** Que la densidad pese mucho no prueba que la densidad
cause emergencias: dice cómo decide el modelo.
""")
manos_a_la_obra("su parroquia", """
**Objetivo:** explicar la predicción de la parroquia donde usted vive o trabaja.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `PARROQUIA` (nombre o código de 6 dígitos) y `CATEGORIA`.

**Qué debería ver:** la explicación en español y la cascada de aportes.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PARROQUIA = "Cumbayá"
CATEGORIA = "seguridad"

# --- de aquí para abajo no hace falta cambiar nada ---
mia = gm.explicar_zona(PARROQUIA, categoria=CATEGORIA)
print(mia["interpretacion"])
gm.grafico_explicacion(mia)
""")

# ============================================================== §5
md("""
## 5. Red neuronal: un competidor más

Un perceptrón de dos capas (32 y 16 neuronas) con las mismas columnas y la misma validación. Sus
perillas: capas y neuronas, tasa de aprendizaje, épocas (vueltas a los datos) y *dropout* (apagar
neuronas al azar para que no memorice). La curva: el error de entrenamiento y el de prueba, época por
época.
""")
ver_funcion("gm.curva_aprendizaje")
py("""
gm.curva_aprendizaje()
""")
md("""
**Lea la curva:** el error de entrenamiento baja siempre; el de prueba (provincias que no vio) se
estanca. Si siguiera entrenando, memorizaría. En datos de tabla, los árboles suelen ganarle a la
red neuronal (Grinsztajn, 2022): no es un fracaso, es lo esperable.
""")
manos_a_la_obra("más o menos épocas", """
**Objetivo:** ver cómo cambia la curva con más vueltas a los datos.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `EPOCAS`.

**Qué debería ver:** con muchas épocas, la línea de prueba deja de bajar o sube: sobreajuste.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
EPOCAS = 800

# --- de aquí para abajo no hace falta cambiar nada ---
gm.curva_aprendizaje(epocas=EPOCAS)
""")

# ============================================================== §6
md("""
## 6. Red neuronal de grafos: las parroquias conversan

Cada parroquia es un nodo; cada frontera compartida, una conexión (la matriz reina del módulo 07).
En cada capa, cada parroquia escucha a sus vecinas.

- **GCN** promedia a la parroquia con sus vecinas: diluye sus propios datos.
- **GraphSAGE** guarda aparte "yo" y "mis vecinas".

Para cada tipo (GCN y GraphSAGE) y cada número de capas (1 y 2): 1. entrenamos la red y 2. anotamos
su error espacial.
""")
ver_funcion("gm.red_de_grafos")
py("""
filas = []
for tipo in ("gcn", "sage"):
    for capas in (1, 2):
        red = gm.red_de_grafos(capas, tipo)                                              # 1
        filas.append({"red": f"{tipo.upper()} · {capas} capa(s)",
                      "error espacial": red.attrs["error_espacial"]})                    # 2
pd.DataFrame(filas).round(1)
""")
md("El mapa de GraphSAGE: la predicción honesta de cada parroquia (la que se hizo sin verla).")
py("""
sage = gm.red_de_grafos()
gm.mapa_prediccion(sage, "prediccion_honesta")
""")
md("""
**El arco del curso:** pesos espaciales (módulo 07) → I de Moran → rezago espacial (módulo 08) →
red de grafos. Cada capa de GraphSAGE es un rezago espacial con una transformación aprendida.

**Sin la librería de grafos** (si no instala), la misma red escrita a mano en `torch` da el mismo
resultado. Abajo, su error y, con ella, cómo está Tababela frente a sus vecinas:
""")
py("""
manual = gm.red_de_grafos(manual=True)
print(f"GraphSAGE a mano: {manual.attrs['error_espacial']:.1f} en {manual.attrs['segundos']:.1f} s")
print(gm.riesgo_por_vecindad("Tababela")["interpretacion"])
""")
manos_a_la_obra("capas y tipo", """
**Objetivo:** encontrar cuántas capas convienen.

**Paso a paso:**
1. Ejecute la celda tal como está.
2. Cambie `CAPAS` y `TIPO`.

**Qué debería ver:** el error espacial; con más capas, cada parroquia escucha más lejos, y no
siempre mejora.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
CAPAS = 3          # 1, 2 o 3
TIPO = "sage"      # "sage" o "gcn"

# --- de aquí para abajo no hace falta cambiar nada ---
print(f"Error espacial: {gm.red_de_grafos(CAPAS, TIPO).attrs['error_espacial']:.1f}")
""")

# ============================================================== §7
md("""
## 7. Caso de negocio: ¿qué tienda de Iowa vende más y por qué?

El mismo método con **ventas reales**: las compras de licor de 2 243 tiendas al estado de Iowa en
2025 (datos abiertos, CC BY 4.0), ubicadas con Nominatim como en el módulo 03. Variables:
población del condado, competidores a menos de 5 km, si es de una cadena y cuántas tiendas hay en la
ciudad. La validación espacial es por **condado**.

Cuántas tiendas y cuánto venden en total, y las ocho cadenas que más venden; abajo, el mapa:
""")
ver_funcion("gm.tabla_tiendas")
py("""
tiendas = gm.tabla_tiendas()
print(f"{len(tiendas)} tiendas · {tiendas['ventas_usd'].sum() / 1e6:,.1f} millones de dólares")
gm.ventas_por_cadena().head(8).round(0)
""")
py("""
gm.mapa_tiendas()
""")
md("La competencia de modelos con las tiendas, con las dos notas:")
py("""
gm.competencia_tiendas()[["nombre", "aleatoria", "espacial", "diferencia"]].round(3)
""")
md("La tienda que más vende: por qué el modelo cree que vende lo que vende, sus ventas reales frente a las predichas y la cascada de aportes.")
py("""
mayor = tiendas.sort_values("ventas_usd").iloc[-1]["numero_tienda"]
explicacion_tienda = gm.explicar_tienda(mayor)
print(explicacion_tienda["interpretacion"])
print(f"Ventas reales: {explicacion_tienda['ventas_usd']:,.0f} USD · predichas: {explicacion_tienda['ventas_predichas_usd']:,.0f} USD")
gm.grafico_explicacion(explicacion_tienda)
""")
manos_a_la_obra("su tienda", """
**Objetivo:** explicar las ventas de otra tienda.

**Paso a paso:**
1. Busque una tienda en `tiendas` (por ejemplo, `tiendas[tiendas.ciudad == "AMES"]`).
2. Cambie `NUMERO_TIENDA`.

**Qué debería ver:** por qué el modelo cree que vende lo que vende.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
NUMERO_TIENDA = tiendas.sort_values("ventas_usd").iloc[len(tiendas) // 2]["numero_tienda"]   # una tienda mediana

# --- de aquí para abajo no hace falta cambiar nada ---
print(gm.explicar_tienda(NUMERO_TIENDA)["interpretacion"])
""")

# ============================================================== §8
md("""
## 8. El especialista y la demo final

El equipo suma su quinto especialista, **modelos predictivos**. En la demo final, el coordinador
encadena especialistas para responder preguntas que recorren el curso. Primero, los especialistas
del registro y las herramientas nuevas:
""")
py("""
for nombre in ga.ESPECIALISTAS:
    print("•", nombre)
for herramienta in HERRAMIENTAS_MODELOS:
    print(f"🧰 {herramienta.name}: {herramienta.description.splitlines()[0]}")
""")
md("""
Sin clave, un modelo de ensayo deja ver la delegación, ahora con **dos** consultas encadenadas:

1. **Quién pregunta:** la persona hace una pregunta con dos partes (qué modelo gana y cómo está
   Tababela).
2. **A quién se la pasa:** el coordinador consulta **dos veces** al especialista **modelos
   predictivos**, una por parte.
3. **Qué herramientas usa:** `competencia_modelos` y después `riesgo_por_vecindad`.
4. **Qué devuelve:** los dos resúmenes, que el coordinador junta en una respuesta.
""")
oculto("el equipo con los dos guiones del modelo de ensayo", """
pregunta = "¿Qué modelo predice mejor la tasa de seguridad y cómo está Tababela frente a sus vecinas?"
equipo = ga.crear_coordinador(
    ga.ModeloEnsayo.con_guion([
        ("herramienta", "modelos_predictivos", {"pregunta": "¿Qué modelo gana con la nota honesta?"}),
        ("herramienta", "modelos_predictivos", {"pregunta": "¿Cómo está Tababela frente a sus vecinas?"}),
        ("responder", "Listo.")]),
    modelo_especialista=ga.ModeloEnsayo.con_guion([
        ("herramienta", "competencia_modelos", {"categoria": "seguridad"}), ("responder", "Listo."),
        ("herramienta", "riesgo_por_vecindad", {"parroquia": "Tababela"}), ("responder", "Listo.")]))
""")
py("""
respuesta = ga.preguntar(equipo, pregunta, ga.nueva_conversacion(), registrar=False)
for llamada in respuesta.llamadas:
    print(f"{llamada.especialista} → {llamada.herramienta}:\\n{llamada.resumen}\\n")
""")
md("""
**Con su clave de Claude**, en el tablero (Asistente), pruebe la demo de verdad:

1. "¿Dónde se concentran las emergencias de violencia?" (módulos 02 y 07).
2. "¿Qué zonas de Quito quedan a más de 15 minutos a pie de una UPC?" (módulo 06).
3. "¿Qué modelo predice mejor la tasa de seguridad y por qué Tababela sale alta?" (módulos 08 y 09).
4. "Arma un resumen para el jefe con mapa" (módulos 04 y 05).
""")

# ============================================================== §9
md("""
## 9. La página del tablero

La página **09 · Modelos predictivos** (sección Análisis) tiene cinco pestañas: la nota honesta,
Optuna, SHAP, redes neuronales e Iowa. Aquí la abrimos con AppTest y vemos los indicadores que dibuja:
""")
py("""
pagina = AppTest.from_file(str(RAIZ / "app" / "pages" / "09_modelos.py"), default_timeout=600).run()
[(m.label, m.value) for m in pagina.metric]
""")

# ============================================================== §10 · Taller
md("""
## 10. 🧩 Taller (en casa): ¿qué modelo gana de verdad?

Responda con lo que aprendió. La revisión dice ✔ / ✘ sin revelar el valor:
""")
py("""
for clave, pregunta in gm.PREGUNTAS_TALLER.items():
    print(f"{clave}: {pregunta}")
""")
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Cada respuesta sale de una función del curso.")
    py("""
cadenas = gm.ventas_por_cadena()
errores_capas = {k: gm.red_de_grafos(capas=k).attrs["error_espacial"] for k in (1, 2, 3)}
RESPUESTAS = {
    "taller_1": gm.competencia().attrs["ganador_espacial"],
    "taller_2": gm.competencia().set_index("modelo").loc["xgboost", "diferencia"],
    "taller_3": gm.explicar().iloc[0]["variable"],
    "taller_4": min(errores_capas, key=errores_capas.get),
    "taller_5": cadenas[cadenas["cadena"] != "independiente"].iloc[0]["cadena"],
}
""")
else:
    py("""
RESPUESTAS = {
    "taller_1": ...,   # ✏️ clave del modelo ganador con la nota espacial
    "taller_2": ...,   # ✏️ puntos que empeora XGBoost (espacial - aleatoria)
    "taller_3": ...,   # ✏️ variable más importante según SHAP
    "taller_4": ...,   # ✏️ capas de GraphSAGE con menor error (1, 2 o 3)
    "taller_5": ...,   # ✏️ cadena de Iowa con más ventas
}
""")
py("""
for ejercicio, respuesta in RESPUESTAS.items():
    gm.revisar(ejercicio, respuesta)
""")

md("""
## Cierre del curso: de la pregunta al producto

En nueve días fuimos de contar puntos en un mapa a un analista que no duerme:

| Día | Lo que aprendimos |
| --- | --- |
| 01–03 | Leer, operar y limpiar datos espaciales; geocodificar |
| 04–05 | Tableros y agentes de IA |
| 06 | Distancias reales por las calles |
| 07 | Probar si un patrón es real (Moran, LISA) |
| 08 | Estimar donde no se midió (kriging) y los primeros modelos |
| 09 | La nota honesta, afinar, explicar y las redes de grafos |

**El mensaje final:** el agente no reemplaza el criterio. Cada herramienta que usa la construyeron
ustedes y saben cómo validarla. El que decide sigue siendo usted.

**Fuera de alcance:** modelos bayesianos espaciales y visión por computadora sobre imágenes.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
nombre = "09_modelos_soluciones.ipynb" if SOLUCIONES else "09_modelos.ipynb"
destino = RAIZ / "notebooks" / nombre
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
