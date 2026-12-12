"""Genera notebooks/03_tratamiento.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_03.py .
    python scripts/construir_cuaderno_03.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/03_tratamiento.

Patrón de cada base (igual que en el módulo 02): ① cómo viene → ② qué está mal (a la vista) →
③ dónde se corrige (las tareas de la función del curso, en palabras) → ④ el resultado.

Tres niveles de resumen (el resumen va siempre antes del código): 1 · acción corta; 2 · problemas
numerados con su solución y el código marcado `# 1`, `# 2`…; 3 · problema y solución largos, con el
código plegado (`oculto`). Las funciones principales llevan "🔎 Ver la función".

- 🔍 Primero con poquitos, 📦 después con todos (constitución, regla 24.1): antes de cada operación
  sobre la base completa, el mismo paso con 2 a 4 cajeros o incidentes que se ven en una tabla corta.
- Código sencillo (regla 24.2): geopandas y pandas directo (unión espacial, distancia, groupby); una
  función solo cuando junta muchos pasos que se repiten. El porqué va en comentarios del código, no
  en tablas de Markdown.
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


def pregunta_taller(numero, enunciado, pista, solucion):
    md(f"#### Pregunta {numero}\n\n{enunciado.strip()}\n\n"
       f"<details><summary>Pista</summary>\n\n{pista.strip()}\n\n</details>")
    if SOLUCIONES:
        py(solucion.strip() + f'\ngt.revisar("taller_{numero}", respuesta_{numero});   # revisa la respuesta: ✔ bien, ✘ mal o pendiente')
    else:
        py(f"respuesta_{numero} = ...  # ✏️ su código aquí\n"
           f'gt.revisar("taller_{numero}", respuesta_{numero});   # revisa la respuesta: ✔ bien, ✘ mal o pendiente')


# ============================================================== Portada
md("""
# Módulo 03 · Tratamiento de datos

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 03. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

### El hilo del cuaderno

En el módulo 02 usamos los datos ya arreglados. Hoy la pregunta es otra: **¿cuánto le creemos a cada
punto?** Trabajamos con los cajeros de 2020.

| § | Paso | Qué deja listo | ✏️ Para practicar en casa |
| --- | --- | --- | --- |
| 0 | Preparar el entorno | Las librerías y los datos | — |
| 1 | **Diagnosticar**: cómo llega la base y qué tiene mal | Las cinco preguntas de calidad, con evidencia | ✏️ El diagnóstico de su provincia |
| 2 | **Estandarizar direcciones** con reglas | Una sola forma de escribir cada dirección y cuánto se parecen dos; y con embeddings de un modelo gratuito de Hugging Face (§2.6) | ✏️ ¿Son la misma esquina? |
| 3 | 🏠 **En casa:** estandarizar con IA (opcional) | El pedido a Claude paso a paso y reglas frente a IA, medido | ✏️ Reglas contra IA con su dirección |
| 4 | **Geocodificar**: de dirección a punto | Catálogo local, Nominatim y Google, medidos en metros | ✏️ Su dirección con tres herramientas |
| 5 | **El semáforo**: cuánto le creemos a cada punto | Cada cajero con su color y su subcircuito | ✏️ El semáforo de su provincia |
| 6 | 🏠 **En casa:** abrir la caja negra del módulo 02 | Cómo se pasaron los nombres a códigos y cómo se repararon las coordenadas | ✏️ La caja negra en su parroquia |
| 7 | 🧩 **Taller**: ¿cuánto le creemos a los cajeros de Guayas? | Junta todo | 🧩 Con revisión automática |
| 8 | Comprobación | Lo hecho a mano da lo mismo que `geoia` | — |

**La clase dura 2 horas:** en clase vemos §0, §1, §2, §4 y §5, y cerramos con la comprobación del §8. Las secciones marcadas con 🏠
(§3 y §6) y el taller (§7) son para casa. §2.6 baja una sola vez un modelo gratuito de 1,1 GB (hágalo en casa, ver `INSTALACION.md`) y §4.3 usa la clave de Google: sin ellos, avisan y siguen. Nada de lo que se ve en clase depende de ellas: se
pueden saltar sin que falle ninguna celda.

### Cómo leer este cuaderno

- **Cada base, en cuatro pasos:** **① cómo viene** (tal cual), **② qué está mal** (lo vemos con
  números), **③ dónde se corrige** (qué tareas hace la función del curso, en palabras) y **④ el
  resultado**.
- **Primero se ve, después se usa:** los pasos cortos los escribimos en clase (funciones que terminan
  en `_clase`); después usamos la función del curso, que hace lo mismo con más cuidados. En §8 se
  comprueba que dan igual.
- **🔍 Primero con poquitos, 📦 después con todos.** Antes de revisar todos los cajeros, los mismos
  pasos con cuatro cajeros reales, cada uno con un resultado distinto. Cómo leer cada resultado va en
  los comentarios del código (`# …`).
- **Primero el resumen, después el código.** Antes de cada celda se dice qué queremos lograr. Si hay
  varios problemas, van numerados y cada línea del código lleva su número (`# 1`, `# 2`…).
- **🔧 Celdas plegadas.** Cuando el código es largo (gráficos, mapas con varias capas), la celda se
  ejecuta igual, pero el código queda escondido: se abre con un clic en la barra de la celda.
- **🔎 Ver la función.** Las funciones principales del curso traen el aviso; `ver_codigo(...)` muestra
  su código, con colores, para quien quiera adentrarse.
- **En clase** ejecutamos las celdas en orden (Mayús + Enter). **En casa (opcional)**, los ✏️
  **Manos a la obra** y el 🧩 **taller**: cada celda funciona tal como viene; primero ejecútela y
  después cambie **solo los valores en MAYÚSCULAS**.

La base de cajeros (`Cajeros_2020.xlsx`, enero a abril de 2020) y la de incidentes están
**modificadas con un factor de simulación**: se rotulan *simulado*. Se evalúa el método, no a
ninguna institución.
""")

# ============================================================== §0
md("""
## 0. Preparar el entorno

### Las librerías de hoy: para qué sirve cada una

`geopandas`, `pandas`, `numpy` y `shapely` ya las conocemos. Estas son las nuevas o las que usamos
de otra forma:

| Librería | Para qué sirve | Cómo la usamos hoy |
| --- | --- | --- |
| `geoia.tratamiento` (`gt`) | Las funciones de este módulo: diagnosticar, limpiar direcciones, geocodificar y validar coordenadas | `gt.diagnosticar_calidad(...)`, `gt.validar_coordenadas(...)` |
| `re` | Buscar y reemplazar patrones de texto (expresiones regulares) | Quitar "S/N", signos y espacios dobles de una dirección |
| `unicodedata` | Separar las letras de sus tildes | Quitar tildes sin perder la Ñ |
| `scikit-learn` (`CountVectorizer`, `cosine_similarity`) | Convertir textos en conteos de palabras y medir cuánto se parecen | La similitud entre dos direcciones (§2) |
| `shapely` (funciones vectorizadas) | Hacer la misma operación geométrica con miles de puntos a la vez | ¿Cada cajero cae en su provincia? (§5) |
| `sentence-transformers` | Bajar de Hugging Face un modelo de embeddings y usarlo en su computadora, gratis | Comparar direcciones por significado (§2.6) |
| `anthropic` | Hablar con Claude desde Python (la librería oficial) | El pedido paso a paso (§3.3, solo con clave) |
| `langchain-anthropic` | Otra forma de hablar con Claude | `gt.estandarizar_direccion_ia(...)` la usa por dentro (§3, solo con clave) |
| `time` | Medir cuánto tarda una operación | Cronometrar el semáforo |
| `geopy` y `python-dotenv` | Consultar geocodificadores (Nominatim, Google) y leer claves del archivo `.env` | §4 |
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
import re                                        # buscar y reemplazar patrones en textos
import time                                      # cronometrar
import unicodedata                               # separar las letras de sus tildes (§2.1)
import warnings                                  # para apagar avisos técnicos que confunden

import geopandas as gpd                          # tablas con geometría (capas)
import numpy as np                               # cálculos con números
import pandas as pd                              # tablas
import shapely                                   # geometrías sueltas: puntos y polígonos
from IPython.display import display              # mostrar varias tablas en una misma celda
from sklearn.feature_extraction.text import CountVectorizer   # contar palabras (§2.3)
from sklearn.metrics.pairwise import cosine_similarity        # la similitud del coseno (§2.3)

import geoia                                     # el paquete del curso
from geoia import introduccion as gi             # funciones del módulo 01
from geoia import operaciones as go              # funciones del módulo 02
from geoia import tratamiento as gt              # funciones de este módulo

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")   # apagar los avisos técnicos (no son errores)
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))   # números con hasta 6 decimales y sin ceros de más (nada de 1.2e+06)


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):   # 3 · recibe una función del curso y muestra su código
    import inspect   # inspect: leer el código de una función
    from IPython.display import Markdown   # Markdown: mostrar texto con formato (el código, con colores)
    salto = chr(10)   # chr(10) = un salto de línea
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")   # el código entre las marcas de Python, para que salga con colores


# 4 · Los cajeros no son públicos: sin Data Points no se puede seguir
if not (go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx").exists():   # ¿está el Excel de cajeros en su carpeta?
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "   # si no está: detiene el cuaderno con este mensaje…
                     "datos/publicos/Data Points/")   # …que sigue en esta línea
print("Listo: datos del curso encontrados.")   # si llegó aquí, todo está en su lugar
""")

# ============================================================== §1
md("""
## 1. Diagnosticar: cómo llega la base y qué tiene mal

**Adelanto:** al final de esta sección, todo el arreglo lo hace **una sola función del curso,
`gt.cargar_cajeros()`**: lee el Excel y corrige los cinco problemas de una vez. Es la que **automatiza
la limpieza**, y la usaremos desde el problema 3. **No la abrimos por dentro**: primero vemos, paso a
paso y con poquitos registros, qué está mal y cómo se arregla cada cosa; en §1.3 decimos en palabras
qué hace la función, tarea por tarea.

### 1.1 ① Cómo viene

`Cajeros_2020.xlsx`, de la carpeta Data Points: un registro por cajero y por mes. Se lee **todo como
texto** (`dtype=str`) para ver los errores tal como vienen, sin que pandas los "arregle" a su manera:
""")
py("""
crudo = pd.read_excel(go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx", dtype=str)   # dtype=str: todo como texto
print(crudo.shape[0], "registros ·", crudo.shape[1], "columnas")   # shape = (filas, columnas)
crudo.head()                                        # las 5 primeras filas, tal como vienen

# Un registro por cajero y por mes: el mismo cajero aparece una vez en cada mes de la base
""")
md("""
**La ficha de la tabla.** `info()` dice, para cada columna, cuántas filas tienen dato y de qué tipo
es. Es lo primero que se mira para saber qué hay que arreglar:
""")
py("""
crudo.info()   # la ficha: cada columna, cuántos datos tiene y de qué tipo es

# Cómo leerla:
# RangeIndex: 25028 entries → 25 028 filas (registros), numeradas de 0 a 25 027
# Column                    → el nombre de cada columna, tal como viene en el Excel (con tildes y espacios)
# Non-Null Count            → cuántas filas tienen algo escrito en esa columna; 25 028 = ninguna vacía.
#                             "Nombre de identificación de ATM" y "Dirección" tienen 25 024: les faltan 4
# Dtype                     → el tipo de dato. Todas dicen str (texto) porque las leímos con dtype=str.
#                             Pero MES debería ser una fecha, y Latitud y Longitud, números: hay que convertirlas
# Ojo: Latitud dice 25 028 con dato, pero "NO DEFINIDO" también cuenta como dato. info() no ve ese
# problema: hay que mirar los valores (abajo)
""")
md("""
### 1.2 ② Qué está mal: las cinco preguntas y los problemas que encontramos

Para revisar una base se hacen siempre **las mismas cinco preguntas** (lámina 4). Cada una se llama
con una palabra, la **dimensión** de calidad:

| Dimensión | La pregunta | Ejemplo con cajeros |
|---|---|---|
| **Completitud** | ¿Falta algo? | La latitud dice "NO DEFINIDO" |
| **Validez** | ¿Tiene un formato posible? | La latitud dice "-2,17," (no es un número) |
| **Unicidad** | ¿Hay repetidos? | El mismo cajero aparece dos veces |
| **Consistencia** | ¿Se contradice con otro dato? | Dice Quito, pero provincia Guayas |
| **Exactitud** | ¿Coincide con la realidad? | El número es válido, pero el punto cae en otra provincia |

**🔍 Primero, con una tabla de juguete de 6 cajeros**, uno con cada problema. Así se ve qué pregunta
hace cada dimensión y cómo se responde con una línea de código:
""")
py("""
# Una tabla inventada: el cajero A está bien y cada uno de los otros tiene UN problema
juguete = pd.DataFrame({
    "cajero":    ["A", "B", "C", "D", "D", "E"],                 # el nombre de cada cajero; D aparece dos veces
    "provincia": ["PICHINCHA", "PICHINCHA", "GUAYAS", "GUAYAS", "GUAYAS", "PICHINCHA"],   # la provincia que dice el registro
    "ciudad":    ["QUITO", "QUITO", "GUAYAQUIL", "GUAYAQUIL", "QUITO", "QUITO"],   # el 2.º D dice Quito… en Guayas
    "latitud":   ["-0.19", "NO DEFINIDO", "-2,17,", "-2.17", "-2.17", "-2.17"],    # como texto; E: -2.17 es Guayaquil, no Quito
})   # fin de la tabla
latitud_numero = pd.to_numeric(juguete["latitud"], errors="coerce")   # la latitud como número; vacío si no se puede
provincia_oficial = {"QUITO": "PICHINCHA", "GUAYAQUIL": "GUAYAS"}     # la "tabla oficial": de qué provincia es cada ciudad
latitud_esperada = {"PICHINCHA": -0.2, "GUAYAS": -2.2}                # más o menos dónde queda cada provincia

# Las cinco preguntas: cada una es una columna de True (tiene el problema) o False (no lo tiene)
juguete["completitud"] = juguete["latitud"] == "NO DEFINIDO"                         # ¿falta la coordenada?
juguete["validez"] = latitud_numero.isna() & ~juguete["completitud"]                  # ¿hay algo escrito, pero no es un número? (~ = no)
juguete["unicidad"] = juguete.duplicated("cajero", keep=False)                       # ¿el cajero se repite?
juguete["consistencia"] = juguete["ciudad"].map(provincia_oficial) != juguete["provincia"]   # ¿la ciudad es de otra provincia?
juguete["exactitud"] = (latitud_numero - juguete["provincia"].map(latitud_esperada)).abs() > 0.5   # ¿el punto cae lejos de su provincia?
juguete   # la tabla, con sus cinco columnas nuevas

# A: todo False, está bien · B: completitud (no hay coordenada) · C: validez ("-2,17," no es número)
# D: unicidad (sale dos veces); el 2.º D además dice Quito en Guayas: consistencia
# E: exactitud. Su latitud es un número válido (-2.17), pero es la de Guayaquil y el cajero dice Pichincha.
#    Ojo: E no tiene ningún otro problema; solo se descubre mirando DÓNDE cae el punto. En §5 se hace
#    con el polígono de verdad, no con una latitud aproximada
""")
md("""
**Con la base real** pasa lo mismo. Mirando la tabla y su ficha aparecen **cinco problemas**; cada
uno es una de esas dimensiones:

| Problema | Dimensión | Qué se ve |
|---|---|---|
| **1** · Coordenadas escritas como texto sucio | Completitud y validez | "NO DEFINIDO", un espacio invisible, una coma al final o el punto decimal perdido (-2109168) |
| **2** · La misma institución escrita de dos formas | Consistencia | CACEZCH y CACECH |
| **3** · Ciudades que no son de la provincia que dice el registro | Consistencia | La Concordia, en Santo Domingo de los Tsáchilas |
| **4** · Nombres de cajero repetidos | Unicidad | La Cooperativa Tulcán, el mismo nombre en todos sus cajeros |
| **5** · El mes viene como texto | Validez | "2020-01-01 00:00:00" |
| — · El punto cae fuera de su provincia | Exactitud | Se responde con el semáforo (§5) |

Vamos uno por uno: **🔍 primero con poquitos**, para ver qué pasa y cómo se arregla; **📦 después con
todos**. Al final (§1.4), una sola tabla cuenta cuántos registros tienen cada problema.

#### Problema 1 · Completitud y validez: coordenadas escritas como texto sucio

**🔍 Primero, cuáles son.** Intentamos pasar cada latitud a número y miramos las que no se dejan:
""")
py("""
latitud = crudo["Latitud"]                              # la columna Latitud, tal como vino (texto)
como_numero = pd.to_numeric(latitud, errors="coerce")   # intentar pasar cada valor a número;
                                                        # errors="coerce": si no se puede, queda vacío (NaN)
no_numericas = latitud[como_numero.isna()]              # isna() = True donde quedó vacío: las que NO se dejaron
print("Latitudes que no son número:", len(no_numericas))   # len = cuántas son
no_numericas.value_counts().head(8)                     # cuántas veces sale cada forma; head(8) = las 8 más repetidas

# NO DEFINIDO (92 veces) → no hay coordenada, solo un texto que lo dice (completitud)
# " -0.304209"           → parece número, pero lleva delante un espacio invisible: el "espacio duro" de
#                          Excel (se escribe \\xa0). En la tabla no se ve, pero pandas no lo acepta
# "-0.250764 "           → el mismo espacio invisible, pero al final
# "-1.797585,"           → una coma de más al final
# Son 92 + 12 con espacio invisible + 2 con coma = 106
""")
md("""
**🔍 Cómo se arregla, con tres de ellas y una inventada, paso a paso.** Cuatro pasos, **sin inventar nada**:

1. Quitar todo espacio, también el invisible.
2. Quitar las comas del final, y si hay coma decimal ("-0,19"), cambiarla por punto.
3. "NO DEFINIDO" → vacío: no hay dato y no se inventa uno.
4. Ahora sí, pasar a número.
""")
py("""
ejemplos = pd.Series(["\\xa0-0.304209", "-1.797585,", "NO DEFINIDO", "-1,797585"], dtype="string")   # tres reales, una de cada problema, y una inventada con coma decimal

paso_1 = ejemplos.str.replace(r"\\s", "", regex=True)      # 1 · \\s = cualquier espacio (el normal, el invisible, el tabulador) → nada
paso_2 = paso_1.str.rstrip(",")                            # 2 · rstrip = recortar por la derecha: fuera las comas del final
paso_2 = paso_2.str.replace(",", ".")                      #     y una coma decimal que quede ("-0,19") → punto ("-0.19")
paso_3 = paso_2.mask(paso_2.str.upper() == "NODEFINIDO")   # 3 · mask = "donde se cumple, dejar vacío": NODEFINIDO → vacío
paso_4 = pd.to_numeric(paso_3, errors="coerce")            # 4 · a número; lo que todavía no sea número queda vacío

# Una tabla para ver cómo cambia cada una: una columna por paso
pd.DataFrame({"como viene": ejemplos, "1 · sin espacios": paso_1, "2 · sin comas": paso_2,
              "3 · sin NO DEFINIDO": paso_3, "4 · número": paso_4})   # …y la tabla se muestra

# Fila 0 → el espacio invisible se va en el paso 1, y en el paso 4 ya es el número -0.304209
# Fila 1 → la coma del final se va en el paso 2
# Fila 2 → "NO DEFINIDO" pierde su espacio en el paso 1 ("NODEFINIDO") y en el paso 3 queda vacío
#          (<NA>): no se inventa una coordenada; se deja vacía y se sabe que falta
# Fila 3 → la coma decimal (así escriben los números Excel en español) pasa a punto en el paso 2.
#          En esta base no hay ninguna, pero la función queda lista por si llega otro archivo
""")
md("""
**📦 Después, con todas:** los mismos cuatro pasos en una función, para usarla con la latitud y con
la longitud de los 25 028 registros.
""")
py("""
def convertir_coordenada_clase(serie):
    \"\"\"Pasa una columna de coordenadas escritas como texto a números, sin inventar nada (versión de clase).\"\"\"
    texto = serie.astype("string")                          # 0 · todo como texto, para poder usar las funciones .str
    texto = texto.str.replace(r"\\s", "", regex=True)       # 1 · fuera todo espacio, también el invisible
    texto = texto.str.rstrip(",")                           # 2 · fuera las comas del final: "-1.797585," → "-1.797585"
    texto = texto.str.replace(",", ".")                     #     y la coma decimal pasa a punto: "-0,19" → "-0.19"
    texto = texto.mask(texto.str.upper() == "NODEFINIDO")   # 3 · NO DEFINIDO → vacío (upper: también si vino en minúsculas)
    return pd.to_numeric(texto, errors="coerce")            # 4 · a número; si aún no se puede, vacío, nunca un número inventado

leida = convertir_coordenada_clase(crudo["Latitud"])        # la función, con las 25 028 latitudes
print("Después de convertir quedan sin número:", leida.isna().sum())   # isna().sum() = cuántas quedaron vacías
# abs() = el valor sin signo. Una latitud del Ecuador continental va de -5 a 2: si pasa de 1 000, perdió el punto
print("Y hay latitudes 'enormes' (perdieron el punto decimal):", (leida.abs() > 1000).sum())

# Quedan sin número solo las 92 NO DEFINIDO: las 14 con espacio invisible o con coma ya son números.
# Las 20 "enormes" son la otra mitad del problema 1: -2109168 en lugar de -2.109168. Aquí NO se tocan,
# porque no sabemos dónde iba el punto (¿-2.109168 o -21.09168?). Lo decide el semáforo (§5.4):
# prueba cada versión y se queda con la que cae en su provincia.
""")
md("""
#### Problema 2 · Consistencia: la misma institución, escrita de dos formas

Si una institución aparece con dos nombres, al contar cajeros por institución sale partida en dos.

**🔍 Primero, el caso:**
""")
py("""
instituciones = crudo["Institución"]                     # la columna tal como viene
print("Instituciones distintas, tal como vienen:", instituciones.nunique())   # nunique = cuántos valores distintos hay
# isin = "es uno de estos"; value_counts = cuántos registros tiene cada uno
instituciones[instituciones.isin(["CACEZCH", "CACECH"])].value_counts()

# CACEZCH y CACECH son la misma cooperativa, con 3 registros cada una: al contar instituciones,
# saldría dos veces. CACECH es la forma correcta
""")
md("""
No se corrige a mano, fila por fila: se usa una **tabla de reemplazos visible**, un diccionario de
Python que dice *"esta forma escrita → esta forma correcta"*. Cualquiera puede leerla y agregarle una
fila:
""")
py("""
gt.REEMPLAZOS_INSTITUCION   # la tabla de reemplazos del curso: {"forma escrita": "forma correcta"}

# Dos reemplazos: CACEZCH → CACECH (junta las dos formas) y COOPROGRESO → COOP. COOPROGRESO
# (no junta nada: solo la escribe como se escriben las demás cooperativas)
""")
md("**📦 Después, en todos los registros**, con `replace`:")
py("""
unificadas = instituciones.replace(gt.REEMPLAZOS_INSTITUCION)   # replace con un diccionario: donde encuentra
                                                                # una forma escrita, pone la correcta
print("Antes:", instituciones.nunique(), "instituciones · después:", unificadas.nunique())   # cuántas distintas
print("Registros de CACECH ahora:", (unificadas == "CACECH").sum())   # == da True/False; sum() cuenta los True

# 100 → 99: CACEZCH desapareció porque se juntó con CACECH, que ahora tiene sus 6 registros.
# La función del curso (gt.unificar_instituciones) hace esto mismo y dos cosas más, por si llega otro
# archivo: quita tildes y espacios de más (BANCO DEL PACÍFICO → BANCO DEL PACIFICO) y cambia BCO por BANCO
""")
md("""
#### Problema 3 · Consistencia: ciudades que no son de la provincia que dice el registro

**Para qué importa.** En §5, el semáforo pregunta *"¿el punto cae dentro de **su** provincia?"*. Si la
provincia del registro está mal, un punto bien ubicado saldría rojo. Y al contar cajeros por
provincia, se sumarían en la equivocada.

**Cómo se revisa.** Cada ciudad (cantón) pertenece a una sola provincia según la **tabla oficial del
INEC**. Se compara lo que dice el registro con lo que dice esa tabla.

**🔍 Primero, un caso: La Concordia.** Lo que dice el Excel:
""")
py("""
# loc[filas, columnas]: las filas donde Ciudad es LA CONCORDIA, y solo las columnas Provincia y Ciudad
la_concordia = crudo.loc[crudo["Ciudad"] == "LA CONCORDIA", ["Provincia", "Ciudad"]]
la_concordia.value_counts()                              # cuántos registros tiene cada combinación

# Los 52 registros de La Concordia dicen Santo Domingo de los Tsáchilas
""")
md("Lo que dice la tabla oficial del INEC (la misma capa con la que el semáforo dibuja las provincias):")
py("""
cantones = gi.cargar_limites("cantones")                 # la tabla oficial: un cantón por fila, con su provincia
cantones.loc[cantones["canton"] == "LA CONCORDIA",       # la fila de La Concordia…
             ["codigo_canton", "canton", "codigo_provincia", "provincia"]]   # …con su código y su provincia

# Para la capa del INEC que usa el curso, La Concordia es el cantón 0808: los dos primeros dígitos del
# código (08) son la provincia, Esmeraldas. El Excel dice Santo Domingo (23): no cuadran.
# Se usa la provincia del INEC porque es la misma capa contra la que el semáforo compara el punto: así
# el registro y el polígono dicen lo mismo. Y se corrige POR CÓDIGO (23 → 08), no escribiendo nombres
""")
md("""
**📦 Después, con todas las combinaciones de provincia y ciudad** (son 239). La función del curso
hace esa misma búsqueda para cada una: busca la ciudad entre los cantones y las parroquias **de su
provincia**; si no la encuentra, la busca en todo el país; si es un cantón de **otra** provincia,
corrige la provincia por código y lo anota.

**Aquí entra `gt.cargar_cajeros()`, la función que automatiza toda la limpieza** (el adelanto del
inicio): lee el Excel y arregla los cinco problemas de una vez, incluido este. La usamos sin abrirla
por dentro: en §1.3 decimos qué hace, tarea por tarea. Con la base ya ordenada, miramos las
combinaciones que no cuadraron:
""")
py("""
cajeros = gt.cargar_cajeros(validados=False)        # la función que automatiza la limpieza; validados=False: todavía sin semáforo (§5)
print(cajeros["consistencia"].value_counts())       # cuántos registros quedaron en cada caso
gt.revisar_provincia_ciudad(cajeros).head(8)       # las combinaciones que no cuadraron, de la más repetida a la menos

# La columna consistencia dice qué pasó con cada registro:
# ok                               → la ciudad está en su provincia: nada que corregir (24 902)
# provincia corregida (de 23 a 08) → la ciudad es un cantón de OTRA provincia: se cambió la provincia por
#                                    código. Son 58: La Concordia (52), Colimes de Los Ríos a Guayas (4) y uno más (2)
# ciudad sin cruzar                → la ciudad no está en la tabla del INEC (68). Montañita es un pueblo, no
#                                    un cantón ni una parroquia; GALAPAGOS es la provincia, no la ciudad. Se
#                                    queda con la provincia escrita y queda anotado
# En la tabla de abajo: provincia_escrita y ciudad_escrita → lo que dice el Excel ·
# codigo_provincia → la provincia que se usa desde ahora · registros → cuántos tienen esa combinación
""")
md("""
#### Problema 4 · Unicidad: nombres de cajero repetidos

**🔍 Primero, un caso:** los cajeros que se llaman igual en enero.
""")
py("""
enero = cajeros[cajeros["mes"] == "2020-01-01"]          # solo enero, para no ver el mismo cajero cuatro veces
nombre = "COOPERATIVA DE AHORRO Y CREDITO TULCAN LTDA"   # el nombre que más se repite
tulcan = enero[enero["nombre_cajero"] == nombre]         # todos los cajeros de enero con ese nombre
print(len(tulcan), "cajeros de enero se llaman", nombre)   # cuántos son
tulcan[["numero_cajero", "nombre_cajero", "ciudad_escrita", "direccion"]].head()   # los 5 primeros

# Mismo nombre, pero distinto número y distinta ciudad (El Ángel, Huaca, Quito…): son cajeros DISTINTOS.
# El "nombre" es el de la cooperativa, no el del cajero: no hay que borrar nada.
# Lo que sí distingue a cada cajero es su número. La clave buena es institución + número
""")
md("""
**📦 Después, con todos:**

1. Cuántos registros repiten **institución + nombre** en el mismo mes.
2. Cuántos repiten **institución + número** en el mismo mes.
3. En cuántos meses aparece cada cajero.
""")
py("""
# 1 · duplicated = True en cada fila que repite esa combinación; keep=False marca TODAS las que se repiten
por_nombre = cajeros.duplicated(["institucion", "nombre_cajero", "mes"], keep=False).sum()
# 2 · lo mismo con institución + número (id_cajero junta las dos: "BANCO GUAYAQUIL-1234")
por_numero = cajeros.duplicated(["id_cajero", "mes"]).sum()
# 3 · para cada cajero, cuántos meses distintos tiene; y después, cuántos cajeros hay con 1, 2, 3 o 4 meses
meses_por_cajero = cajeros.groupby("id_cajero")["mes"].nunique().value_counts().sort_index()
print("Repetidos con la clave institución + nombre:", por_nombre)   # resultado de 1
print("Repetidos con la clave institución + número:", por_numero)   # resultado de 2
meses_por_cajero.rename("cajeros").rename_axis("meses en la base").to_frame()   # como tabla: meses → cuántos cajeros

# Con el nombre se repiten 1 534 registros; con el número, ninguno: el número es la clave buena.
# La tabla: 4 176 cajeros aparecen en los 4 meses y 489 en uno solo. Que un cajero se repita cada mes no
# es un error: es un registro por mes, y en §5 sirve para tomar su punto de otro mes si este vino mal
""")
md("""
#### Problema 5 · Validez: el mes viene como texto

**🔍 Cómo viene y cómo queda:**
""")
py("""
print("En el Excel:", repr(crudo["MES"].iloc[0]))        # repr muestra las comillas: es un TEXTO
print("En la base ordenada:", cajeros["mes"].dtype)      # datetime64 = una fecha de verdad

# 📦 Con fechas, "antes de marzo" funciona para todos los registros: enero y febrero
primer_bimestre = cajeros[cajeros["mes"] < "2020-03-01"]
print(len(primer_bimestre), "registros de enero y febrero")   # cuántos quedaron

# Con texto, "menor que" compara letra por letra: "2020-1-15" < "2020-03-01" da False, porque el "1"
# va después del "0". Con fechas, se comparan fechas
""")
md("""
### 1.3 ③ Dónde se corrige

La función `gt.cargar_cajeros()` hace estas tareas, en este orden:

1. **Lee** el Excel como texto, sin que pandas adivine los tipos.
2. **Unifica** los nombres de institución con la tabla visible de reemplazos.
3. **Convierte** las coordenadas a número sin adivinar (lo de arriba).
4. **Resuelve** provincia y cantón contra la tabla oficial del INEC, por código; si la ciudad es un
   cantón de otra provincia, corrige la provincia y lo avisa en la columna `consistencia`.
5. **Arma** la clave del cajero (institución + número) y pasa el mes a fecha.
6. Con `validados=True` (la opción por defecto) además aplica el **semáforo** de §5 y asigna el
   **subcircuito**, y guarda una copia en `datos/generados` para no recalcular.

Cada columna que vino mal se conserva con su nombre original (`_escrita`, `_original`) y al lado
queda la arreglada. Un registro de La Concordia, lado a lado:
""")
py("""
ejemplo = cajeros[cajeros["ciudad_escrita"] == "LA CONCORDIA"].head(1)   # el primer registro de La Concordia
ejemplo[["institucion_escrita", "institucion", "provincia_escrita", "codigo_provincia", "consistencia",   # las columnas, en parejas:
         "latitud_original", "latitud_leida", "mes"]]          # cómo venía → cómo quedó, columna junto a columna

# institucion_escrita → institucion           : el nombre unificado (problema 2)
# provincia_escrita   → codigo_provincia      : 08, Esmeraldas; consistencia dice por qué (problema 3)
# latitud_original    → latitud_leida         : el texto pasado a número (problema 1)
# mes                                         : ya es una fecha (problema 5)
""")
md("""
**En su país:** cambie la tabla de reemplazos por sus nombres y la tabla oficial por la división
administrativa de su país (con sus códigos).

> 🔎 **Ver la función:** escriba `ver_codigo(gt.cargar_cajeros)` en una celda nueva.

### 1.4 ④ El resultado: las cinco preguntas, de una vez

`gt.diagnosticar_calidad` **solo cuenta**: no modifica la base. Así queda el diagnóstico de los
cajeros leídos:
""")
py("""
diagnostico = gt.diagnosticar_calidad(cajeros)     # solo cuenta: no cambia nada en la base
diagnostico   # la tabla, para verla

# Una fila por dimensión (las cinco preguntas de §1.2). registros → cuántos tienen ese problema ·
# porcentaje → sobre los 25 028 · ejemplo → uno de esos registros, para mirarlo. Fila por fila:
# completitud  (92)    → problema 1: las coordenadas "NO DEFINIDO"
# validez      (148)   → problema 1: coordenadas que no se pudieron leer o que perdieron el punto decimal
# unicidad     (1 534) → problema 4: mismo nombre e institución en el mismo mes. No es error: son cajeros
#                        distintos; con la clave institución + número no se repite ninguno
# consistencia (126)   → problema 3: 58 con la provincia corregida + 68 ciudades sin cruzar
# exactitud    (604)   → el punto cae fuera de su provincia: es la que daña el mapa; la resuelve el semáforo (§5)
# Los problemas 2 (institución) y 5 (mes) no salen aquí: la función ya los dejó corregidos.
""")
ver_funcion("gt.diagnosticar_calidad")
manos_a_la_obra("el diagnóstico de su provincia", """
**Objetivo:** revisar qué tan limpia viene la base de cajeros en una provincia y mirar los registros
con problemas de una dimensión.

**Paso a paso**

1. Ejecute la celda tal como está: diagnostica Manabí y muestra los registros con problemas de
   **validez** (coordenadas con formato imposible).
2. Cambie `PROVINCIA` por la suya: nombre con o sin tildes (`"Azuay"`) o código entre comillas
   (`"17"`).
3. Cambie `DIMENSION` por `"completitud"`, `"unicidad"` o `"consistencia"` y compare.

**Qué debería ver:** cuántos registros tiene la provincia, la tabla de las cinco dimensiones y hasta
cinco registros con el problema elegido.

**Para pensar:** ¿qué dimensión tiene más problemas en su provincia? ¿Alguno se podría corregir con
una regla?

**Si no aparece ningún registro:** esa provincia no tiene problemas de esa dimensión. Pruebe otra.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PROVINCIA = "Manabí"      # nombre o código entre comillas
DIMENSION = "validez"     # "completitud", "validez", "unicidad" o "consistencia"

# --- de aquí para abajo no hace falta cambiar nada ---
# 1 · Los registros de la provincia y su diagnóstico · 2 · los que tienen el problema elegido
mi_provincia = cajeros[cajeros["codigo_provincia"] == gi._resolver_provincia(PROVINCIA)]   # los registros de esa provincia; _resolver_provincia pasa el nombre a su código
print(len(mi_provincia), "registros en", PROVINCIA)   # cuántos registros tiene
display(gt.diagnosticar_calidad(mi_provincia))   # las cinco preguntas, solo para esa provincia
registros_con_problema(mi_provincia, DIMENSION)   # los registros con el problema elegido
""", ayuda=("registros_con_problema: una condición por dimensión", """
def registros_con_problema(tabla, dimension):   # recibe la tabla y el nombre de una dimensión
    \"\"\"Hasta cinco registros con el problema de la dimensión elegida, con sus columnas principales.\"\"\"
    problemas = {   # un diccionario: dimensión → condición (True = el registro tiene ese problema)
        "completitud": tabla["latitud_original"].str.upper().eq("NO DEFINIDO"),   # falta la coordenada: dice NO DEFINIDO
        "validez": tabla["latitud_leida"].isna() | (tabla["latitud_leida"].abs() > 1000),   # no se pudo leer como número, o perdió el punto decimal (| = o)
        "unicidad": tabla.duplicated(["institucion", "nombre_cajero", "mes"], keep=False),   # mismo nombre e institución en el mismo mes
        "consistencia": tabla["consistencia"] != "ok",   # la ciudad no cuadró con su provincia
    }
    return tabla.loc[problemas[dimension], ["institucion", "ciudad_escrita", "nombre_cajero",   # las filas con el problema elegido y 5 columnas para mirarlas…
                                            "latitud_original", "longitud_original"]].head()   # …head() = las 5 primeras
"""))

# ============================================================== §2
md("""
## 2. Estandarizar direcciones con reglas

**② Qué está mal:** la misma esquina está escrita de mil formas ("Av. Amazonas y NNUU", "AMAZONAS
N36 Y NACIONES UNIDAS"…), así que la computadora no sabe que es el mismo lugar. Los cuatro pasos de
la presentación, primero en clase.

### 2.1 Paso 1: limpiar el formato, conservando la Ñ (versión de clase)

Queremos una sola forma de escribir cada dirección:

1. Minúsculas y mayúsculas mezcladas → todo en **mayúsculas**.
2. Tildes → se quitan, **salvo la de la Ñ** (se separa cada letra de su tilde y se vuelve a juntar la Ñ).
3. "S/N" (sin número) → se borra.
4. Signos sueltos (puntos, comas, guiones…) → espacio.
5. Espacios dobles → uno.
""")
py("""
def limpiar_direccion_clase(texto):   # recibe una dirección y la devuelve limpia
    texto = str(texto).upper()   # 1 · todo a MAYÚSCULAS: av. y AV. pasan a ser lo mismo
    texto = "".join(c for c in unicodedata.normalize("NFD", texto)   # 2 · NFD separa cada letra de su tilde (Á → A + tilde)…
                    if unicodedata.category(c) != "Mn" or c == "\\u0303")   # …se botan las tildes sueltas (Mn), salvo la de la Ñ…
    texto = unicodedata.normalize("NFC", texto)   # …y NFC vuelve a pegar la N con su tilde: Ñ
    texto = re.sub(r"\\bS\\s*/\\s*N\\b", " ", texto)   # 3 · borrar S/N (sin número), también escrito S / N
    texto = re.sub(r"[.,;:#\\-/()\\"'`]", " ", texto)   # 4 · cada signo suelto (. , ; : # - / paréntesis y comillas) → un espacio
    return re.sub(r"\\s+", " ", texto).strip()   # 5 · varios espacios seguidos → uno; strip quita los de las puntas

for ejemplo in ["Av. Amazonas N36-152 y NNUU, s/n", "Av. Rumiñahui s/n, sector El Inca",   # tres direcciones de prueba, escritas de formas distintas
                "amazonas  y naciones unidas"]:   # (esta, con dos espacios seguidos)
    print(f"{ejemplo!r:40} → {limpiar_direccion_clase(ejemplo)!r}")   # cada una: cómo viene → cómo queda (!r muestra las comillas)
""")
md("""
### 2.2 Pasos 2 y 3: quitar palabras vacías y partir en palabras

Una lista de palabras vacías (`datos/publicos/StopWords`) más una corta propia. Se sacan de la lista
las palabras con dígitos, para **no borrar números de casa**.
""")
py("""
vacias = gt.palabras_vacias()                        # palabras que no ayudan a ubicar: Y, DE, AL, SECTOR…
print(len(vacias), "palabras vacías; algunas:", sorted(vacias)[:12])   # cuántas son; sorted(...)[:12] = las 12 primeras en orden alfabético

def palabras_clase(texto):   # recibe una dirección y devuelve la lista de sus palabras útiles
    \"\"\"Las palabras útiles de una dirección: limpia, parte en palabras y quita las vacías (versión de clase).\"\"\"
    # limpiar (paso 1), partir en palabras con split() y quedarse con las que no son vacías
    return [p for p in limpiar_direccion_clase(texto).split() if p not in vacias]   # cada palabra p de la dirección limpia (split la parte en palabras), solo si NO es vacía

palabras_clase("Av. Amazonas N36-152 y Naciones Unidas, sector Iñaquito")   # la probamos con una dirección
# Se fueron AV, Y y SECTOR; quedan la calle, el número (N36 y 152) y el barrio, con su Ñ
""")
md("""
### 2.3 Paso 4: ¿cuánto se parecen? La similitud del coseno

Cada dirección se vuelve un **vector de conteos** de palabras; la similitud va de 0 (nada en común)
a 1 (iguales).

1. **Las palabras útiles** de cada dirección (pasos 1 a 3).
2. **Contar** cuántas veces aparece cada palabra en cada dirección: una tabla, una fila por dirección.
3. **La similitud del coseno** entre las dos filas.
""")
py("""
a = "Av. Amazonas y Naciones Unidas"   # dos formas de escribir la misma esquina: la primera…
b = "AMAZONAS N36 Y NNUU"   # …y la segunda (NNUU = Naciones Unidas)
documentos = [" ".join(palabras_clase(a)), " ".join(palabras_clase(b))]   # 1 · pasos 1 a 3 a cada una; join vuelve a juntar sus palabras con espacios
vectorizador = CountVectorizer(analyzer=str.split, lowercase=False)   # 2 · el contador de palabras: parte por espacios (str.split) y no toca mayúsculas
conteos = vectorizador.fit_transform(documentos)   # arma la lista de palabras y cuenta cuántas veces sale cada una en cada dirección
display(pd.DataFrame(conteos.toarray(), columns=vectorizador.get_feature_names_out(),   # la tabla de conteos: una fila por dirección, una columna por palabra
                     index=["a", "b"]))   # las filas se llaman a y b
print("Similitud:", round(cosine_similarity(conteos)[0, 1], 3))   # 3 · el coseno entre la fila 0 (a) y la 1 (b): 0 = nada en común, 1 = las mismas palabras
""")
md("### 2.4 La escala de aprobación (el límite cuenta para el nivel de arriba)")
py("""
def clasificar_clase(valor):   # recibe una similitud (de 0 a 1) y devuelve una decisión
    \"\"\"Pasa una similitud (0 a 1) a una decisión, con la escala de la presentación (versión de clase).\"\"\"
    for limite, decision in [(0.50, "aprueba"), (0.40, "semi aprueba"), (0.30, "revisar"),   # cada límite con su decisión, de mayor a menor…
                             (0.20, "existen problemas")]:   # …(el último)
        if valor >= limite:                      # decide el primer límite que alcanza
            return decision   # devuelve la decisión de ese límite y termina
    return "problemas"   # si no alcanzó ningún límite (menos de 0.20)

# Cada par: (similitud, decisión). 0.50 justo en el límite ya "aprueba": el límite cuenta para arriba
[(v, clasificar_clase(v)) for v in (0.50, 0.45, 0.30, 0.25, 0.20, 0.10)]   # la probamos con seis valores, incluidos los límites
""")
md("""
### 2.5 ③ y ④ Con la función del curso: comparar solo dentro del mismo subcircuito

`gt.estandarizar_direcciones` hace estas tareas:

1. **Limpia** cada dirección (paso 1) y **quita** las palabras vacías (pasos 2 y 3).
2. **Agrupa** por subcircuito: la Av. Amazonas de Quito no es la de Lago Agrio.
3. **Busca**, para cada cajero, la dirección más parecida de **otro** cajero de su grupo (paso 4).
4. **Decide** con la escala: aprueba, semi aprueba, revisar…

**🔍 Primero con los tres cajeros** de un subcircuito de Loja (ALAMOR 1), en abril, con los pasos de
§2.1 a §2.3: cada dirección contra las otras dos.
""")
py("""
validados = gt.cargar_cajeros()                             # los cajeros ya con semáforo y subcircuito (§5)
abril = validados[validados["mes"] == "2020-04-01"]   # solo abril: cada cajero una vez
tres = abril[abril["nombre_subcircuito"] == "ALAMOR 1"]   # 🔍 los cajeros de un subcircuito pequeño: son tres
for numero, direccion in enumerate(tres["direccion"], start=1):   # cada dirección con su número: 1, 2 y 3
    print(numero, direccion)   # tal como viene

documentos = [" ".join(palabras_clase(d)) for d in tres["direccion"]]   # pasos 1 a 3 para cada una
conteos = vectorizador.fit_transform(documentos)                       # paso 4: la tabla de conteos
pd.DataFrame(cosine_similarity(conteos), index=[1, 2, 3], columns=[1, 2, 3]).round(2)   # la similitud de cada par, en una tabla de 3 × 3, con 2 decimales

# Cada celda: cuánto se parecen la dirección de la fila y la de la columna (0 = nada, 1 = iguales).
# La diagonal es 1 (cada una consigo misma) y no cuenta. El par más parecido de cada fila es el
# número más alto fuera de la diagonal: las tres hablan de la 10 de Agosto y Juan Montalvo.
""")
md("""
**📦 Después con todos** los cajeros de abril, con la función del curso: cuántos quedan en cada
decisión y un ejemplo de cada una.
""")
ver_funcion("gt.estandarizar_direcciones")
py("""
pares = gt.estandarizar_direcciones(abril)   # 📦 la función del curso: los cuatro pasos y el par más parecido de cada cajero, en su subcircuito
print(pares["decision"].value_counts())   # cuántos cajeros quedaron en cada decisión
display(pares.loc[tres.index, ["par_mas_parecido", "similitud", "decision"]])   # los tres de arriba, con la función
pares.groupby("decision").head(1)[["direccion_limpia", "par_mas_parecido", "similitud", "decision"]]   # un ejemplo de cada decisión: la primera fila de cada grupo

# direccion_limpia → la dirección después de los pasos 1 a 3
# par_mas_parecido → la dirección más parecida de OTRO cajero de su mismo subcircuito
# similitud        → el coseno entre las dos (paso 4) · decision → la escala de §2.4
# "sin par"        → es el único cajero de su subcircuito: no hay con quién comparar
# "sin dirección"  → la dirección vino vacía
# Similitud 1 no siempre es un error: varios cajeros en el mismo edificio tienen la misma dirección.
""")
md("""
Otra base, las agencias de la competencia, trae una columna ya "limpia" (`dir_clean`), hecha con otra
herramienta. Compare "BOLÍVAR" en las columnas: esa limpieza borró la letra con tilde; la nuestra la
conserva.
""")
py("""
agencias = pd.read_excel(go.CARPETA_DATA_POINTS / "Agencias_competencia.xlsx", dtype=str)   # otra base de Data Points: agencias, con una dirección limpiada por otro proceso
comparacion = agencias[["dir_man_dep", "dir_clean"]].head(5).copy()   # la dirección original y la "limpia" que trajo
comparacion["limpia_en_python"] = comparacion["dir_man_dep"].map(gt.limpiar_direccion)   # map: la limpieza a cada fila
comparacion   # las tres versiones lado a lado: la original, la que trajo y la nuestra
""")
manos_a_la_obra("¿son la misma esquina?", """
**Objetivo:** medir cuánto se parecen dos formas de escribir la misma esquina y ver qué cajeros de
un subcircuito tienen direcciones casi iguales.

**Paso a paso**

1. Ejecute la celda tal como está: compara dos formas de escribir 10 de Agosto y Cuero y Caicedo.
2. Cambie `DIRECCION_1` y `DIRECCION_2` por dos formas de una esquina que usted conozca: una
   "bonita" y otra como la escribiría alguien apurado (abreviaturas, sin tildes, con número).
3. Cambie `SUBCIRCUITO` por parte del nombre de otro subcircuito: `"IÑAQUITO"` o `"CAROLINA"`.

**Qué debería ver:** las palabras útiles de cada dirección, la similitud con su decisión
("aprueba", "revisar"…) y una tabla con los cajeros del subcircuito y su par más parecido.

**Para pensar:** ¿qué cambia más la similitud, una abreviatura ("AV") o un número de casa? ¿Por qué
dos cajeros distintos pueden tener similitud 1?

**Si la tabla sale vacía:** no hay cajeros en abril en ese subcircuito. Pruebe otro nombre.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
DIRECCION_1 = "Av. 10 de Agosto y Cuero y Caicedo, esquina"   # la primera forma de escribir la esquina
DIRECCION_2 = "10 DE AGOSTO N24-55 Y CUERO Y CAICEDO"   # la segunda forma
SUBCIRCUITO = "MARISCAL"            # parte del nombre del subcircuito

# --- de aquí para abajo no hace falta cambiar nada ---
similitud = gt.similitud_direcciones(DIRECCION_1, DIRECCION_2)   # los cuatro pasos y el coseno, de una vez
print(gt.palabras_direccion(DIRECCION_1), "\\n", gt.palabras_direccion(DIRECCION_2))   # las palabras útiles de cada una, una en cada renglón
print(f"Similitud: {similitud:.2f} → {gt.clasificar_similitud(similitud)}")   # la similitud con 2 decimales y su decisión (§2.4)

zona = abril[abril["nombre_subcircuito"].str.contains(SUBCIRCUITO, case=False, na=False)]   # los cajeros de abril cuyo subcircuito contiene ese texto (case=False: sin importar mayúsculas)
gt.estandarizar_direcciones(zona)[["direccion_limpia", "par_mas_parecido", "similitud",   # la función de §2.5 solo con esos cajeros…
                                    "decision"]].sort_values("similitud", ascending=False).head(10)   # …del más parecido al menos; los 10 primeros
""")

md("""
### 2.6 Más allá de contar palabras: embeddings con un modelo gratuito de Hugging Face

**El límite del coseno de §2.3:** cuenta **palabras iguales**. Para él, "AV" y "AVENIDA", "10" y "DIEZ"
o "NNUU" y "NACIONES UNIDAS" son palabras distintas, aunque digan lo mismo.

**Un embedding** es una lista de números que un modelo de IA le asigna a un texto para representar su
**significado**. Dos textos que dicen lo mismo con otras palabras reciben números parecidos, y se
comparan **con el mismo coseno** de §2.3: lo único que cambia es de dónde salen los números.

Qué vamos a hacer:

1. **🔍 Un juguete:** embeddings de 2 números inventados, para ver la idea.
2. **El modelo de verdad:** qué es, de dónde se baja y qué hace con un texto.
3. **🔍 Palabra contra palabra:** ¿sabe que AV = AVENIDA y DIEZ = 10?
4. **📦 Ocho pares de direcciones:** ¿le gana a contar palabras? Con la dirección entera y calle por calle.
5. **Qué aprendimos:** cuándo sirve y cuándo no.

#### 2.6.1 🔍 El juguete: embeddings de solo 2 números

Los inventamos nosotros; un modelo real da cientos.
""")
py("""
# Tres palabras, cada una con 2 números inventados: el 1.º = "cuánto habla de una vía", el 2.º = "de un parque"
avenida = np.array([0.90, 0.20])                     # habla mucho de una vía y casi nada de un parque
av = np.array([0.85, 0.25])                          # casi los mismos números que avenida: significa lo mismo
parque = np.array([0.10, 0.95])                      # números muy distintos: habla de otra cosa

def coseno(a, b):
    \"\"\"La similitud del coseno de §2.3, escrita a mano: 1 = apuntan igual, 0 = nada en común.\"\"\"
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))   # @ = multiplicar y sumar; norm = el largo de la flecha

print("avenida vs av:    ", round(coseno(avenida, av), 2))       # casi 1: significan lo mismo
print("avenida vs parque:", round(coseno(avenida, parque), 2))   # bajo: significan cosas distintas

# Contando palabras (§2.3), "AVENIDA" y "AV" darían 0: son palabras distintas. Con embeddings, casi 1
""")
md("""
**El mismo problema, con el método de §2.3:** dos formas de escribir la misma esquina.
""")
py("""
a = "Avenida Diez de Agosto esquina Colon"       # la misma esquina…
b = "Av. 10 de Agosto y Colón"                   # …escrita de otra forma
print(palabras_clase(a), palabras_clase(b))      # las palabras útiles de cada una (§2.2)
print("Similitud contando palabras:", round(gt.similitud_direcciones(a, b), 2))   # los pasos 1 a 4 de una vez (§2.5)

# AVENIDA, AV, ESQUINA, DE e Y ya se fueron como palabras vacías (§2.2). Quedan DIEZ, AGOSTO, COLON
# frente a 10, AGOSTO, COLON: comparten 2 de 3 → 0,67. Es la misma esquina, pero "DIEZ" y "10" no
# suman, porque se escriben distinto
""")
md("""
#### 2.6.2 El modelo de verdad: qué es y de dónde sale

**Hugging Face** ([huggingface.co](https://huggingface.co)) es un sitio público donde
universidades y empresas publican modelos de IA ya entrenados: es "el GitHub de los modelos". Cada
modelo tiene una **ficha** (*model card*) que dice quién lo hizo, con qué se entrenó, en qué idiomas
funciona y con qué licencia se puede usar.

Usamos [`paraphrase-multilingual-mpnet-base-v2`](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2):

| Pregunta | Respuesta |
| --- | --- |
| ¿Para qué se entrenó? | Para reconocer **paráfrasis**: frases que dicen lo mismo con otras palabras |
| ¿En qué idiomas? | Más de 50, incluido el español |
| ¿Qué tan grande es? | 278 millones de números aprendidos (*parámetros*): 1,1 GB en disco |
| ¿Qué devuelve? | **768 números** por texto, sea una palabra o una frase |
| ¿Cuánto cuesta? | **Nada.** Licencia Apache 2.0: libre, también para uso comercial |
| ¿Dónde corre? | **En su computadora.** Sin clave, sin internet después de bajarlo, y las direcciones de los cajeros **no salen de su máquina** |

**Cómo se usa, en tres pasos:**

1. **Bajarlo, una sola vez.** La librería `sentence-transformers` lo descarga de Hugging Face y lo
   guarda en una carpeta de su usuario (`.cache/huggingface`). Las siguientes veces lo lee de ahí.
2. **Pedirle los números:** `modelo.encode(texto)`.
3. **Compararlos** con el coseno, igual que en el juguete.

> ⏳ **La primera vez tarda:** baja 1,1 GB. Hágalo en casa antes de la clase (está en
> `INSTALACION.md`). Si no hay internet ni el modelo bajado, las celdas avisan y siguen.

**🔍 Primero, cargarlo y ver qué hace con una sola dirección:**
""")
py("""
import os                                                     # variables del sistema
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"           # Windows: apaga un aviso técnico de la descarga
from sentence_transformers import SentenceTransformer         # la librería para usar modelos de embeddings
from transformers.utils import logging as registro_hf        # para apagar la barra "Loading weights"…
registro_hf.disable_progress_bar()                            # …(la de la descarga, la primera vez, sí se ve)

NOMBRE_MODELO = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"   # el nombre del modelo en Hugging Face
inicio = time.perf_counter()                                  # cronómetro
try:
    modelo = SentenceTransformer(NOMBRE_MODELO)               # 1 · bajarlo (solo la primera vez) y cargarlo en memoria
    print(f"Modelo listo en {time.perf_counter() - inicio:.0f} s.",
          "Números por texto:", modelo.get_sentence_embedding_dimension())
except OSError:                                               # sin internet y sin el modelo bajado
    modelo = None
    print("ℹ️ No se pudo bajar el modelo (¿sin internet?). Las celdas de embeddings se saltan.")

if modelo is not None:
    numeros = modelo.encode("Av. 10 de Agosto y Colón")       # 2 · el embedding de una dirección
    print(len(numeros), "números. Los 5 primeros:", np.round(numeros[:5], 3))   # cuántos son y los 5 primeros
    # ¿Cómo "lee" el modelo? No por letras ni por palabras: por trozos que aprendió (tokens)
    for texto in ["Avenida Diez de Agosto", "AMAZONAS N36 Y NNUU"]:
        print(f"{texto!r:26} → {modelo.tokenizer.tokenize(texto)}")   # los trozos; ▁ marca dónde empieza una palabra

# - 768 números: uno por uno no dicen nada; sirven para compararlos con los de otra dirección
# - "Avenida", "de", "Agosto" son trozos que el modelo conoce: los vio millones de veces
# - "NNUU" se parte en NN + UU: trozos sin significado. El modelo no tiene cómo saber que es
#   NACIONES UNIDAS (es una sigla de Quito). Lo vamos a ver en los resultados
""")
md("""
#### 2.6.3 🔍 Palabra contra palabra

Las mismas parejas que contando palabras darían 0 (son palabras distintas). ¿El modelo sabe que
significan lo mismo?
""")
py("""
parejas = [("AVENIDA", "AV"), ("DIEZ", "10"), ("COLÓN", "COLON"),   # tres que significan lo mismo
           ("NNUU", "NACIONES UNIDAS"),                             # una sigla local
           ("AVENIDA", "PARQUE")]                                   # y una que significa otra cosa
if modelo is not None:
    filas = []                                                      # una fila por pareja
    for uno, otro in parejas:
        e1, e2 = modelo.encode([uno, otro])                         # los dos embeddings de una vez
        filas.append({"palabra 1": uno, "palabra 2": otro, "con embeddings": round(coseno(e1, e2), 2)})
    display(pd.DataFrame(filas))

# - AV = AVENIDA (0,68), DIEZ = 10 (0,81), COLÓN = COLON (0,93): el modelo sabe que son lo mismo
# - AVENIDA y PARQUE: 0,41. Ojo: con un modelo real nada da 0, porque dos palabras en español
#   siempre comparten algo. La escala es relativa: lo que importa es que lo igual quede arriba
# - NNUU y NACIONES UNIDAS: 0,48, casi como AVENIDA y PARQUE. La sigla no la conoce (los trozos NN + UU)
""")
md("""
#### 2.6.4 📦 Ocho pares de direcciones: ¿los embeddings le ganan a contar palabras?

Cuatro pares son **la misma esquina** escrita distinto; cuatro son **esquinas distintas**. Un buen
método da **alto** a las primeras y **bajo** a las segundas, con un límite que las separe.

Probamos tres formas:

| Columna | Qué compara |
| --- | --- |
| `contando palabras` | El método de §2.3 |
| `embeddings, dirección entera` | Un embedding para toda la dirección |
| `embeddings, calle por calle` | Una esquina **son dos calles**: se parte cada dirección en sus dos calles y se compara calle con calle |

**🔍 Primero, cómo funciona "calle por calle" con un solo par.** Dos pasos:

1. **Partir en dos calles**, con reglas: limpiar (§2.1), cortar en la primera "Y", "ESQ" o "ESQUINA",
   y quitar el tipo de vía (AV, CALLE) y el número de casa (N32-45).
2. **Emparejar:** cada calle busca su pareja más parecida en la otra dirección. La esquina vale lo que
   vale **la peor pareja**: si una de las dos calles no tiene pareja, no es la misma esquina.
""")
py("""
def dos_calles(texto):
    \"\"\"Parte una esquina en sus calles, solo con reglas (versión de clase).\"\"\"
    limpio = limpiar_direccion_clase(texto)                            # paso 1 de §2.1: "6 DE DICIEMBRE N32 45 Y E ALFARO"
    limpio = re.sub(r"\\b[NSEO]\\d+(?: \\d+)?\\b", " ", limpio)           # fuera el número de casa: N32 45, E9 12, N36
    calles = re.split(r"\\b(?:Y|ESQ|ESQUINA)\\b", limpio, maxsplit=1)    # cortar en la primera Y, ESQ o ESQUINA
    calles = [re.sub(r"\\b(?:AV|AVENIDA|CALLE)\\b", " ", c) for c in calles]   # fuera el tipo de vía
    return [" ".join(c.split()) for c in calles if c.strip()]           # sin espacios de más y sin pedazos vacíos

def parecido_esquina(a, b):
    \"\"\"Coseno calle por calle: la esquina vale lo que vale su peor pareja de calles.\"\"\"
    tabla = np.array([[coseno(x, y) for y in modelo.encode(dos_calles(b))]   # una fila por calle de a,
                      for x in modelo.encode(dos_calles(a))])                # una columna por calle de b
    return float(min(tabla.max(axis=1).min(), tabla.max(axis=0).min()))      # la mejor pareja de cada calle; de esas, la peor

a, b = "Av. 6 de Diciembre y Eloy Alfaro", "6 DE DICIEMBRE N32-45 Y E. ALFARO"   # la misma esquina
print(dos_calles(a), dos_calles(b))                                  # 1 · las calles de cada una
if modelo is not None:
    tabla = pd.DataFrame([[round(coseno(x, y), 2) for y in modelo.encode(dos_calles(b))]
                          for x in modelo.encode(dos_calles(a))],
                         index=dos_calles(a), columns=dos_calles(b))  # 2 · cada calle de a contra cada calle de b
    display(tabla)
    print("Parecido de la esquina:", round(parecido_esquina(a, b), 2))

# La tabla: 6 DE DICIEMBRE con 6 DE DICIEMBRE da 1; ELOY ALFARO con E ALFARO da alto (el modelo
# entiende la inicial). Cada calle encontró su pareja → la esquina vale lo que vale la pareja más baja
""")
md("""
**📦 Después, los ocho pares con los tres métodos:**
""")
py("""
ocho_pares = [                                                  # (dirección 1, dirección 2, ¿es el mismo lugar?)
    ("Av. 10 de Agosto y Colón", "Avenida Diez de Agosto esquina Colon", "mismo lugar"),   # DIEZ = 10
    ("Amazonas y Naciones Unidas", "AMAZONAS N36 Y NNUU", "mismo lugar"),                  # NNUU = NACIONES UNIDAS
    ("Av. 6 de Diciembre y Eloy Alfaro", "6 DE DICIEMBRE N32-45 Y E. ALFARO", "mismo lugar"),   # E. = ELOY
    ("Av. Shyris y Portugal", "SHYRIS E9-12 ESQ. PORTUGAL", "mismo lugar"),                # ESQ. en lugar de Y
    ("Av. Amazonas y Naciones Unidas", "Av. Amazonas y Colón", "distinto"),     # comparten la calle, no la esquina
    ("Av. Shyris y Portugal", "Calle García Moreno y Sucre", "distinto"),       # nada en común
    ("Av. 6 de Diciembre y Eloy Alfaro", "Av. 10 de Agosto y Eloy Alfaro", "distinto"),   # comparten la segunda calle
    ("Av. 10 de Agosto y Colón", "Av. 10 de Agosto y Orellana", "distinto"),    # comparten la primera calle
]
if modelo is not None:
    filas = []                                                  # una fila por par
    for uno, otro, verdad in ocho_pares:
        e1, e2 = modelo.encode([uno, otro])                     # embeddings de las direcciones enteras
        filas.append({"dirección 1": uno, "dirección 2": otro, "en verdad": verdad,
                      "contando palabras": round(gt.similitud_direcciones(uno, otro), 2),   # §2.3
                      "embeddings, dirección entera": round(coseno(e1, e2), 2),
                      "embeddings, calle por calle": round(parecido_esquina(uno, otro), 2)})
    comparacion_emb = pd.DataFrame(filas)
    display(comparacion_emb)
    # El resumen: en cada método, el más bajo de los "mismo lugar" y el más alto de los "distinto"
    display(comparacion_emb.groupby("en verdad")[["contando palabras", "embeddings, dirección entera",
                                                  "embeddings, calle por calle"]].agg(["min", "max"]))
""")
md("""
**Cómo leer las dos tablas.** En la primera, cada fila es un par; en la segunda, para cada método, el
valor más bajo (`min`) y el más alto (`max`) de cada grupo. **Un método sirve si el más bajo de "mismo
lugar" queda por encima del más alto de "distinto"**: entonces existe un límite que los separa.

#### 2.6.5 Qué aprendimos

1. **Contando palabras no separa.** "Amazonas y NNUU" (la misma esquina) saca 0,33 y dos esquinas
   distintas de la 10 de Agosto sacan 0,67. Ningún límite funciona.
2. **Con embeddings de la dirección entera, peor.** Las direcciones distintas que comparten una calle
   salen **más** parecidas (6 de Diciembre y Eloy Alfaro frente a 10 de Agosto y Eloy Alfaro: 0,93) que
   la misma esquina escrita distinto. El modelo mide **de qué habla** el texto (calles de Quito), no
   **qué esquina** es.
3. **Calle por calle, sí ganan.** Al comparar calle con calle, el modelo entiende que DIEZ = 10,
   E. ALFARO = ELOY ALFARO y COLÓN = COLON. Con un límite de **0,70**, separa siete de los ocho pares.
4. **El que falla es NNUU.** Es una sigla local; el modelo la parte en NN + UU y no sabe qué es. Eso se
   arregla con una **regla**: un diccionario de abreviaturas (NNUU → NACIONES UNIDAS) antes del modelo.
   **Reglas y modelo se complementan**: las reglas para lo local, el modelo para las variantes.
5. **La escala cambia.** Con embeddings nada da 0, así que la escala de §2.4 (0,50 = aprueba) no sirve:
   el límite propio (0,70) sale de mirar ejemplos como estos.
6. **Costo cero.** Corre en su computadora: unos segundos para cargarlo (la primera vez, lo que tarde
   la descarga) y después milisegundos por dirección, sin clave y sin mandar datos a nadie.
""")
manos_a_la_obra("¿el modelo reconoce su esquina?", """
**Objetivo:** ver si el modelo reconoce dos formas de escribir una esquina que usted conoce.

**Paso a paso**

1. Ejecute la celda tal como está: compara dos formas de escribir América y Mariana de Jesús.
2. Cambie `DIRECCION_1` y `DIRECCION_2` por una esquina suya: una forma "bonita" y otra con
   abreviaturas, números en letras o sin tildes.
3. Pruebe después dos esquinas **distintas** que compartan una calle.

**Qué debería ver:** las calles que encontró la regla y los tres números: contando palabras, dirección
entera y calle por calle.

**Para pensar:** ¿con cuál de los tres métodos su esquina pasa el límite de 0,70? ¿Y las dos esquinas
distintas?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
DIRECCION_1 = "Av. América y Mariana de Jesús"        # la primera forma de escribir la esquina
DIRECCION_2 = "AMERICA N31-120 ESQ. MARIANA DE JESUS"  # la segunda forma

# --- de aquí para abajo no hace falta cambiar nada ---
print("Calles:", dos_calles(DIRECCION_1), dos_calles(DIRECCION_2))   # lo que encontró la regla
print("Contando palabras:           ", round(gt.similitud_direcciones(DIRECCION_1, DIRECCION_2), 2))
if modelo is not None:
    e1, e2 = modelo.encode([DIRECCION_1, DIRECCION_2])                # las dos direcciones enteras
    print("Embeddings, dirección entera:", round(coseno(e1, e2), 2))
    print("Embeddings, calle por calle: ", round(parecido_esquina(DIRECCION_1, DIRECCION_2), 2))
""")

# ============================================================== §3
md("""
## 3. 🏠 En casa: estandarizar direcciones con IA (opcional)

> **En clase saltamos esta sección** (necesita la clave de Claude). Nada de lo que viene después la
> usa: se puede saltar sin que falle ninguna celda.

Las reglas resuelven lo previsible; las referencias ("frente al estadio", "la casa del portón verde")
no. Para comparar con justicia hace falta una muestra **con la respuesta conocida**.

### 3.1 Una muestra con la respuesta conocida

Para saber cuánto acierta un método hace falta conocer la respuesta correcta. La idea es simple:
se parte de una esquina **real** de Quito, se escribe bien, campo por campo (esa es la respuesta), y
después se **desordena** como la escribiría una persona apurada.

**🔍 Primero, una sola, a mano:**
""")
py("""
# La respuesta correcta: la dirección bien escrita, campo por campo
correcta = {"calle_principal": "AMAZONAS", "numero": "N36 152", "interseccion": "NACIONES UNIDAS",
            "referencia": "frente al parque", "canton": "QUITO"}   # (sigue el diccionario)
# La misma dirección, desordenada: minúsculas, "av.", guion en el número, "esq." y la referencia al final
desordenada = "av. amazonas N36-152 esq. naciones unidas, frente al parque - QUITO"

print("Como la escribe una persona:", desordenada)   # el texto que recibiría el método
for campo, valor in correcta.items():                    # cada campo de la respuesta, con su valor
    print(f"  {campo:16} → {valor}")   # el campo y su valor; :16 = ocupa 16 espacios, para alinear

# Si un método separa "AMAZONAS" como calle principal, acertó ese campo; si pone "av amazonas n36",
# falló. Con 30 direcciones así se puede medir el porcentaje de aciertos de cada método
""")
md("""
**📦 Después, 30 de una vez:** `gt.muestra_direcciones(30)` hace eso mismo 30 veces. Elige 30 cruces
reales de calles de Quito (de OpenStreetMap), les inventa un número y una referencia, y los desordena
al azar (minúsculas, "Av.", "s/n", "esq."…). La semilla fija hace que siempre salgan las mismas 30.
""")
py("""
muestra = gt.muestra_direcciones(30)   # 30 direcciones simuladas, siempre las mismas
# direccion_desordenada → como la escribiría una persona; las demás columnas → la respuesta correcta
muestra[["direccion_desordenada", "calle_principal", "numero", "interseccion", "referencia",   # la desordenada y la respuesta correcta, campo por campo…
         "canton"]].head(8)   # …las 8 primeras
""")
md("### 3.2 Primero, las reglas\n\n`gt.separar_campos` parte cada dirección en calle, número, intersección, referencia y cantón, solo con reglas:")
py("""
# separar_campos a cada dirección desordenada; cada resultado es una fila de la tabla
reglas = pd.DataFrame([gt.separar_campos(t) for t in muestra["direccion_desordenada"]])   # una fila por dirección: lo que separaron las reglas
reglas[["calle_principal", "numero", "interseccion", "referencia", "canton"]].head(8)   # las mismas 8 de arriba, para compararlas con la respuesta correcta
""")
md("""
### 3.3 Después, la IA: el pedido a Claude, paso a paso

**Dos modelos de IA distintos.** En §2.6 usamos un modelo que convierte texto en números. Aquí usamos
otro tipo: un **modelo de lenguaje**, que lee una instrucción y **escribe** una respuesta.

| | Modelo de embeddings (§2.6) | Claude (aquí) |
| --- | --- | --- |
| Qué hace | Convierte un texto en 768 números | Lee una instrucción y escribe una respuesta |
| Dónde corre | En su computadora | En los servidores de Anthropic, por internet |
| Tamaño | 1,1 GB: se baja una vez | Demasiado grande para bajarlo |
| Qué devuelve | Números, para comparar | Texto; aquí, un formulario con 5 campos |
| Clave y costo | Sin clave, gratis | `ANTHROPIC_API_KEY`; se paga por **tokens** (los trozos de texto que entran y salen) |
| Sus datos | No salen de su máquina | Viajan a Anthropic |

**El pedido tiene cuatro partes,** y las vamos a ver una por una antes de usar la función del curso:

1. **La instrucción:** qué queremos y qué **no** puede hacer (inventar).
2. **El formulario:** los 5 campos exactos que tiene que devolver, para que la respuesta se pueda
   leer con Python y no sea un párrafo libre.
3. **El envío:** la dirección va por internet a Claude; vuelve el formulario lleno y cuántos tokens
   usó.
4. **La revisión, en Python:** si un campo trae una palabra que **no está** en la dirección original,
   no se acepta: queda **para revisión**.

**🔍 Pasos 1 y 2: la instrucción y el formulario** (no necesitan clave; solo se arman):
""")
py("""
import json                                       # leer el formulario que vuelve (viene como texto JSON)

# 1 · La instrucción: qué hacer y, sobre todo, qué NO hacer
INSTRUCCION = (
    "Eres un asistente que separa direcciones de Ecuador en partes. "
    "Devuelve SOLO lo que está escrito en el texto. Si una parte no aparece, déjala vacía. "   # la regla clave
    "No completes números, intersecciones ni cantones que no estén escritos. "                # nada de adivinar
    "Campos: calle_principal, numero (por ejemplo N36-152), interseccion (la calle que cruza), "
    "referencia (frente a…, junto a…, donde era…) y canton.")

# 2 · El formulario: 5 campos de texto, todos obligatorios y ninguno más (JSON Schema)
CAMPOS = ["calle_principal", "numero", "interseccion", "referencia", "canton"]
FORMULARIO = {
    "type": "object",                                             # un formulario (campo → valor)…
    "properties": {campo: {"type": "string"} for campo in CAMPOS},   # …cada campo es texto…
    "required": CAMPOS,                                           # …todos tienen que venir…
    "additionalProperties": False,                                # …y ninguno más
}
print(INSTRUCCION, "\\n")
print(json.dumps(FORMULARIO, indent=2))                           # el formulario, como lo recibe Claude

# ¿Por qué "no completes"? Si Claude ve "av amazonas y nnuu" sabe que NNUU es Naciones Unidas y que
# está en Quito, y podría escribirlo. Parece útil, pero ya no sabríamos qué venía en el dato y qué
# puso la IA. En calidad de datos, lo que no está escrito no se rellena: se marca
""")
md("""
**🔍 Paso 3: el envío** (solo con clave de Claude en `.env`; sin clave, avisa y sigue). Se usa la
librería oficial `anthropic`. Lo que se manda:

- `model`: qué modelo de Claude usar (el de `MODELO_ESPECIALISTA` en `.env`).
- `max_tokens`: el tope de lo que puede escribir; si lo alcanza, la respuesta queda cortada.
- `system`: la instrucción del paso 1.
- `messages`: la dirección, como mensaje del usuario.
- `output_config`: el formulario del paso 2. La API **garantiza** que la respuesta lo cumpla.
""")
py("""
import anthropic                                  # la librería oficial para hablar con Claude

DIRECCION = "av. amazonas N36-152 esq. naciones unidas, frente al parque - QUITO"   # la del ejemplo de §3.1

if gt.hay_clave_ia():                             # ¿hay clave de Claude y modelo en .env?
    cliente = anthropic.Anthropic()               # lee ANTHROPIC_API_KEY (la clave nunca va en el código)
    respuesta = cliente.messages.create(          # 3 · el envío:
        model=os.environ["MODELO_ESPECIALISTA"],  #     qué modelo
        max_tokens=2000,                          #     tope de lo que puede escribir
        system=INSTRUCCION,                       #     la instrucción (paso 1)
        messages=[{"role": "user", "content": DIRECCION}],                    # la dirección
        output_config={"format": {"type": "json_schema", "schema": FORMULARIO}},   # el formulario (paso 2)
    )
    texto = next(b.text for b in respuesta.content if b.type == "text")   # la parte de texto de la respuesta
    print("Lo que vuelve (texto JSON):", texto)
    campos_ia = json.loads(texto)                 # de texto a diccionario de Python
    for campo, valor in campos_ia.items():
        print(f"  {campo:16} → {valor!r}")
    print(f"Tokens: {respuesta.usage.input_tokens} de entrada (instrucción + formulario + dirección), "
          f"{respuesta.usage.output_tokens} de salida")
else:
    print("ℹ️ Sin clave de Claude (.env): se salta el envío. El paso 4 funciona igual.")

# Los tokens son lo que se cobra: el precio por millón de tokens está en la página de precios de
# Anthropic. Una dirección usa unos cientos de tokens: miles de direcciones cuestan centavos o pocos
# dólares, según el modelo. Por eso primero las reglas y la IA solo para lo que las reglas no resuelven
""")
md("""
**🔍 Paso 4: la revisión, en Python** (no necesita clave). Una IA puede escribir cosas que no estaban
en el texto. Para verlo, simulamos una respuesta "demasiado servicial" para `"av amazonas y nnuu,
frente al parque"`: Claude sabe que NNUU es Naciones Unidas, conoce el número de esa esquina y sabe
que es Quito… pero nada de eso está escrito.

La regla: **cada palabra de cada campo tiene que estar en la dirección original** (después de limpiar,
§2.1). Si no, el campo trae algo inventado.
""")
py("""
texto_original = "av amazonas y nnuu, frente al parque"           # lo que venía en el dato
respuesta_servicial = {"calle_principal": "AMAZONAS", "numero": "N36-152",   # una respuesta simulada que completa de más
                       "interseccion": "NACIONES UNIDAS", "referencia": "FRENTE AL PARQUE", "canton": "QUITO"}

palabras_originales = set(limpiar_direccion_clase(texto_original).split())   # las palabras que sí venían
inventados = {}                                                    # campo → palabras que no venían
for campo, valor in respuesta_servicial.items():
    ajenas = set(limpiar_direccion_clase(valor).split()) - palabras_originales   # las del campo que NO están en el original
    print(f"{campo:16} {valor!r:20} → {'✔ todo está en el texto' if not ajenas else '✘ no venía: ' + ', '.join(sorted(ajenas))}")
    if ajenas:
        inventados[campo] = ajenas
print("\\nEstado:", "para revisión" if inventados else "aceptada")

# numero, interseccion y canton traen palabras que no venían (N36, 152, NACIONES, UNIDAS, QUITO):
# la dirección queda "para revisión". NNUU → NACIONES UNIDAS es correcto, pero no estaba escrito: la
# regla no acepta ni lo correcto si no se puede comprobar en el dato
""")
md("""
**📦 Después, la función del curso:** `gt.estandarizar_direccion_ia` hace los cuatro pasos de una vez.

| Qué hace | Igual que arriba | Lo que agrega |
| --- | --- | --- |
| Instrucción | La misma | — |
| Formulario | Los mismos 5 campos | Lo arma con `langchain-anthropic` (otra forma de pedir lo mismo) |
| Envío | Con el modelo de `MODELO_ESPECIALISTA` | Espera hasta 30 s y reintenta 1 vez |
| Revisión | Palabra por palabra contra el original | Acepta abreviaturas (AV = AVENIDA) y anota en `nota` qué palabra no venía |
| Si algo falla | — | No se detiene: la dirección queda "para revisión" con la razón en `nota` |
""")
ver_funcion("gt.estandarizar_direccion_ia")
py("""
if gt.hay_clave_ia():                                # ¿hay clave de Claude en .env?
    print(gt.estandarizar_direccion_ia(muestra["direccion_desordenada"].iloc[0]))   # la primera dirección de la muestra, con IA
else:   # sin clave:
    print("ℹ️ Sin clave de Claude (.env): se salta la IA. Todo lo demás funciona igual.")   # avisa y sigue

# estado → "aceptada" (todo lo que escribió está en el texto) o "para revisión"; nota → por qué
""")
md("### 3.4 Medir, no creer: ¿cuánto acierta cada método?\n\nEl porcentaje de campos bien separados por las reglas y, con clave, por la IA:")
py("""
aciertos = gt.comparar_metodos(muestra)   # separa las 30 con cada método y cuenta los campos acertados, contra la respuesta conocida
print("Segundos por método:", aciertos.attrs["segundos"])   # cuánto tardó cada método (attrs guarda datos extra de la tabla)
aciertos   # la tabla de aciertos, en porcentaje

# Una fila por método y una columna por campo. Cada número: en qué porcentaje de las 30 direcciones
# el método separó bien ese campo (comparado con la respuesta conocida de §3.1). total = el promedio.
# Las reglas aciertan siempre el número y el cantón (tienen forma fija) y fallan más en la calle y la
# intersección, que es donde la gente abrevia o cambia el orden.
""")
manos_a_la_obra("reglas contra IA con su dirección", """
**Objetivo:** ver qué campos de una dirección separa bien cada método.

**Paso a paso**

1. Ejecute la celda tal como está: separa "Av. Shyris esq. Naciones Unidas, frente al estadio".
2. Cambie `DIRECCION` por una dirección como la diría alguien en la calle, con referencias:
   "donde era el Supermaxi viejo, dos cuadras arriba", "la casa del portón verde"…
3. Compare las columnas: ¿qué campos deja vacíos cada método? ¿Alguno inventa algo?

**Qué debería ver:** una tabla con los campos (calle principal, número, intersección, referencia,
cantón y estado) para las reglas y, si tiene clave de Claude, también para la IA.

**Sin clave de Claude:** solo aparecen las reglas. Sirve igual para ver dónde fallan.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
DIRECCION = "Av. Shyris esq. Naciones Unidas, frente al estadio, Quito"   # la dirección a separar

# --- de aquí para abajo no hace falta cambiar nada ---
lado_a_lado = {"reglas": gt.separar_campos(DIRECCION)}   # un diccionario: método → lo que separó
if gt.hay_clave_ia():   # ¿hay clave de Claude en .env?
    lado_a_lado["IA"] = gt.estandarizar_direccion_ia(DIRECCION)   # con clave: también lo que separa la IA
else:   # sin clave:
    print("ℹ️ Sin clave de Claude: solo reglas.")   # avisa
pd.DataFrame(lado_a_lado).loc[["calle_principal", "numero", "interseccion", "referencia",   # una columna por método y una fila por campo…
                               "canton", "estado"]]   # …estado: aceptada o para revisión
""")

# ============================================================== §4
md("""
## 4. Geocodificar: de dirección a punto

Con la dirección limpia, el paso siguiente es ponerla en el mapa. En clase, dos herramientas: el
catálogo local (la más controlada), Nominatim (gratis) y Google (de pago), cara a cara con cinco
esquinas (§4.3).

### 4.1 El catálogo local: los cajeros de calidad alta

`gt.geocodificar` hace estas tareas:

1. **Arma** un catálogo con las direcciones de los cajeros en verde (punto confiable).
2. **Busca** la dirección más parecida **del mismo cantón** (la similitud de §2).
3. **Decide:** si la similitud llega a 0,50, usa ese punto; si no, **"sin resultado"** con el
   motivo. Nunca el centro del cantón.
""")
ver_funcion("gt.geocodificar")
py("""
catalogo = gt.catalogo_geocodificacion(validados)    # las direcciones de los cajeros en verde, con su punto
print(len(catalogo), "direcciones con punto confiable en el catálogo")   # cuántas direcciones tiene el catálogo
# Tres direcciones para buscar en Quito: dos esquinas y una que no sirve para ubicar
gt.geocodificar(["Av. 10 de Agosto y Cuero y Caicedo", "Amazonas y Naciones Unidas",   # busca cada una en el catálogo, solo entre las del cantón…
                 "la casa de mi tía"], "Quito", catalogo=catalogo)[   # …la tercera no sirve para ubicar; el cantón es Quito
    ["direccion", "resultado", "similitud", "direccion_encontrada", "motivo"]]   # solo estas columnas

# similitud            → cuánto se parece a la dirección más parecida del catálogo, en Quito (§2.3)
# direccion_encontrada → esa dirección del catálogo; su punto es el resultado
# Las dos esquinas llegan a 1: están en el catálogo con otras palabras ("C C N U", "ESQUINA").
# "la casa de mi tía" llega a 0.35, menos de 0.50: "sin resultado", y el motivo lo dice. No se le
# inventa un punto (por ejemplo, el centro del cantón).
""")
md("""
### 4.2 Nominatim, el geocodificador de OpenStreetMap (resultados guardados)

Se consultó una sola vez (15 cruces, una consulta por segundo, como pide su política) y se guardó,
para que en clase no haga falta internet. Primero se pidió el **cruce**; después, **solo la calle**.
""")
md("Cuántos encontró y cuántos no, en cada intento:")
py("""
nominatim = gt.geocodificar_nominatim()               # las respuestas guardadas de Nominatim
# Por intento (el cruce o solo la calle), cuántos "encontrado" y cuántos "sin resultado"
nominatim.groupby("intento")["resultado"].value_counts().unstack(fill_value=0)   # una fila por intento y una columna por resultado (unstack); 0 donde no hay

# Con el cruce ("Avenida Moraspungo y Avenida Pedro Vicente Maldonado") no encontró ninguno de los 15: Nominatim busca lugares con
# nombre, y una esquina no lo tiene. Con solo la calle encontró los 15, pero da un punto cualquiera
# de esa calle, no la esquina. ¿Qué tan lejos? La tabla de abajo.
""")
md("Con **solo la calle**: qué encontró y a cuántos metros quedó de la esquina real.")
py("""
nominatim[nominatim["intento"] == "solo la calle"][   # solo el intento con la calle…
    ["direccion", "direccion_encontrada", "distancia_al_real_m"]].sort_values("distancia_al_real_m")   # …tres columnas, de la más cerca a la más lejos

# distancia_al_real_m → metros entre el punto que dio Nominatim y la esquina real
# De 15 m a unos 5 km: en la Moraspungo casi acierta; en una avenida larga como la 6 de Diciembre,
# que cruza buena parte de Quito, el punto queda a 5 km de la esquina.
""")
md("""
En el mapa: el cruce real (verde) y lo que respondió Nominatim (rojo). **Frente al mapa sencillo del
módulo 02 (§4.3) cambia:** dos capas de puntos, cada una con su color fijo; la segunda va encima con
`m=mapa` y cada una lleva `name=` para reconocerla.
""")
py("""
encontrados = nominatim[nominatim["intento"] == "solo la calle"].copy()   # lo que dio Nominatim con solo la calle
muestra = gt.muestra_direcciones(30)                 # los cruces simulados, con su punto real (los de §3.1)
reales = muestra.head(len(encontrados)).set_geometry("punto_real")       # los 15 consultados, en su esquina real
mapa = reales.explore(color="#1a9850", marker_kwds={"radius": 7}, tiles="OpenStreetMap",   # capa 1: verde
                      tooltip=["consulta"], name="cruce real")   # al pasar el ratón: la esquina; name = el nombre de la capa
encontrados.explore(m=mapa, color="#d73027", marker_kwds={"radius": 5},  # capa 2, encima (m=mapa): rojo
                    tooltip=["direccion", "distancia_al_real_m"], name="Nominatim")   # al pasar el ratón: lo que encontró y a cuántos metros
""")
md("""
### 4.3 Nominatim y Google, cara a cara: cinco esquinas

¿Vale la pena pagar? Se prueba con **5 esquinas de Quito cuya ubicación real conocemos** (los cruces
de §3.1, tomados de OpenStreetMap), se le pregunta a cada geocodificador y se mide **en metros**
cuánto se equivocó.

**La clave de Google.** Se crea en [console.cloud.google.com](https://console.cloud.google.com)
(proyecto → activar *Geocoding API* → *Credenciales* → *Crear clave*; pide una tarjeta) y se pega en el
archivo `.env` así: `GOOGLE_MAPS_API_KEY=su-clave`. **Nunca en el código.** Google da miles de
consultas gratis al mes; esta sección usa 6. Sin clave, las celdas avisan y siguen. Google pide no
guardar sus resultados: aquí solo se muestran.

**🔍 Primero, una sola esquina, paso a paso:**
""")
py("""
import os                                            # leer variables del sistema, como la clave
from dotenv import load_dotenv                       # leer el archivo .env
from geopy.distance import distance                  # la distancia entre dos puntos (latitud, longitud), en metros
from geopy.geocoders import GoogleV3, Nominatim      # los geocodificadores de Google y de OpenStreetMap

load_dotenv(geoia.RAIZ / ".env")                     # cargar las claves del .env del curso
clave_google = os.getenv("GOOGLE_MAPS_API_KEY")      # la clave de Google; None si no está
print("¿Hay clave de Google?", clave_google is not None)   # nunca imprima la clave misma

cinco = gt.muestra_direcciones(30).loc[[9, 10, 13, 14, 5]]   # 5 esquinas conocidas de Quito, con su punto real
una = cinco.iloc[0]                                  # 🔍 la primera: Amazonas e Isaac Albéniz
real = (una["punto_real"].y, una["punto_real"].x)    # su punto real como (latitud, longitud): así lo pide geopy
print("Buscamos:", una["consulta"])

# ── Nominatim (gratis, sin clave): primero la esquina ──
nominatim_vivo = Nominatim(user_agent="curso-geoanalitica", timeout=10)   # nombre de cliente genérico; espera hasta 10 s
lugar = nominatim_vivo.geocode(una["consulta"], country_codes="ec")       # buscar la esquina, solo en Ecuador
print("Nominatim, la esquina:", lugar)               # None = no la encontró
time.sleep(1)                                        # Nominatim pide máximo una consulta por segundo
lugar = nominatim_vivo.geocode(una["consulta_calle"], country_codes="ec")   # entonces, solo la primera calle
print("Nominatim, solo la calle:", lugar.address)    # lo que encontró
print("   → a", round(distance(real, (lugar.latitude, lugar.longitude)).m), "m de la esquina real")   # .m = en metros

# ── Google (de pago, con clave): la esquina ──
if clave_google:                                     # solo con clave:
    google = GoogleV3(api_key=clave_google, timeout=10)        # el geocodificador de Google, con la clave
    lugar = google.geocode(una["consulta"], region="ec")       # buscar la esquina, prefiriendo Ecuador
    print("Google:", lugar.address)                  # lo que encontró
    print("   → a", round(distance(real, (lugar.latitude, lugar.longitude)).m), "m de la esquina real")
else:                                                # sin clave: avisa y sigue
    print("ℹ️ Sin GOOGLE_MAPS_API_KEY en .env: se salta Google.")

# Nominatim no entiende "calle X y calle Y" (devuelve None) y, con solo la calle, da un punto
# cualquiera de la Amazonas, que cruza medio Quito: en las pruebas, de 900 m a más de 4 km, según el
# día. Google entiende la esquina: a unos 2 m
""")
md("""
**📦 Después, las cinco, con el tiempo de cada uno.** Lo mismo, en un `for`: para cada esquina,
Nominatim (la esquina y, si no la encuentra, solo la calle) y Google, con los metros al punto real y
los segundos que tardó.
""")
py("""
import folium                                        # para el selector de capas del mapa

filas = []                                           # aquí, una fila por esquina
for _, esquina in cinco.iterrows():                  # cada esquina (iterrows: fila por fila; _ = el índice, no se usa)
    real = (esquina["punto_real"].y, esquina["punto_real"].x)   # (latitud, longitud) del punto real
    fila = {"esquina": esquina["consulta"].replace(", Quito, Ecuador", "")}   # el nombre corto, para la tabla

    # ── Nominatim: la esquina; si no la encuentra, solo la calle ──
    inicio = time.perf_counter()                     # arrancar el cronómetro
    lugar = nominatim_vivo.geocode(esquina["consulta"], country_codes="ec")   # buscar la esquina
    fila["nominatim_buscó"] = "la esquina"           # por ahora, encontró la esquina…
    if lugar is None:                                # no entendió la esquina:
        time.sleep(1)                                #   1 consulta por segundo
        lugar = nominatim_vivo.geocode(esquina["consulta_calle"], country_codes="ec")   #   solo la calle
        fila["nominatim_buscó"] = "solo la calle"     #   …y queda anotado
    fila["nominatim_s"] = round(time.perf_counter() - inicio, 1)   # segundos que tardó (incluye la espera)
    fila["nominatim_m"] = round(distance(real, (lugar.latitude, lugar.longitude)).m)   # metros al punto real
    fila["punto_nominatim"] = shapely.Point(lugar.longitude, lugar.latitude)   # su punto, para el mapa
    time.sleep(1)                                    # antes de la siguiente consulta a Nominatim

    # ── Google: la esquina, solo con clave ──
    if clave_google:
        inicio = time.perf_counter()                 # cronómetro
        lugar = google.geocode(esquina["consulta"], region="ec")   # la esquina completa: Google sí la entiende
        fila["google_s"] = round(time.perf_counter() - inicio, 1)  # segundos
        fila["google_m"] = round(distance(real, (lugar.latitude, lugar.longitude)).m)   # metros al punto real
        fila["punto_google"] = shapely.Point(lugar.longitude, lugar.latitude)   # su punto, para el mapa
    filas.append(fila)                               # guardar la fila de esta esquina

cara_a_cara = pd.DataFrame(filas)                    # de lista de filas a tabla
columnas = [c for c in cara_a_cara.columns if not c.startswith("punto")]   # la tabla, sin los puntos
display(cara_a_cara[columnas])                       # mostrar la tabla
print("Mediana Nominatim:", cara_a_cara["nominatim_m"].median(), "m")   # el valor del medio de las cinco
if clave_google:                                     # y la de Google, si hay clave
    print("Mediana Google:   ", cara_a_cara["google_m"].median(), "m")

# Cómo leerla: nominatim_buscó → si entendió la esquina o tuvo que buscar solo la calle ·
# nominatim_m y google_m → metros entre su respuesta y la esquina real · _s → segundos que tardó.
# En las pruebas del 9 y 10 de diciembre de 2026, Nominatim no entendió ninguna esquina y, con solo la
# calle, quedó de unos 200 m a 6 km (el punto cambia de un día a otro: es uno cualquiera de la calle);
# Google, de 2 a 11 m, en menos de un segundo cada una. Nominatim tarda unos 2 s: espera 1 s entre consultas.
# Por eso se paga: para direcciones escritas como esquinas, Google acierta y Nominatim no
""")
md("En el mapa: verde = la esquina real, rojo = Nominatim, azul = Google. Use el selector para prender y apagar.")
py("""
reales = gpd.GeoDataFrame(cara_a_cara[["esquina"]], geometry=list(cinco["punto_real"]), crs=4326)   # capa 1: las esquinas reales
mapa = reales.explore(color="#1a9850", marker_kwds={"radius": 9}, tooltip=["esquina"],
                      name="Esquina real", tiles="OpenStreetMap")    # verde, grande, para que se vea debajo
gpd.GeoDataFrame(cara_a_cara[["esquina", "nominatim_m"]], geometry=list(cara_a_cara["punto_nominatim"]),
                 crs=4326).explore(m=mapa, color="#d73027", marker_kwds={"radius": 6},
                                   tooltip=["esquina", "nominatim_m"], name="Nominatim")   # capa 2: rojo
if clave_google:                                     # capa 3, solo con clave: azul
    gpd.GeoDataFrame(cara_a_cara[["esquina", "google_m"]], geometry=list(cara_a_cara["punto_google"]),
                     crs=4326).explore(m=mapa, color="#2c5d8a", marker_kwds={"radius": 4},
                                       tooltip=["esquina", "google_m"], name="Google")
folium.LayerControl(collapsed=False).add_to(mapa)    # el selector de capas, abierto
mapa

# Los puntos azules quedan encima de los verdes (a pocos metros); los rojos, a lo largo de cada calle
""")
manos_a_la_obra("geocodifique su dirección con tres herramientas", """
**Objetivo:** escribir una dirección que usted conozca y ver dónde la ubica cada herramienta: el
catálogo local, Nominatim y Google. Así se ve, con su propio ejemplo, cuánto cambia el resultado.

**Paso a paso**

1. Ejecute la celda tal como está: busca "Av. 9 de Octubre y Malecón" en Guayaquil.
2. Cambie `DIRECCION` por una dirección de su ciudad: su oficina, un centro comercial, una esquina
   conocida. Escríbala como la diría a un taxista.
3. Cambie `CANTON` por el **nombre** de su cantón (por ejemplo `"Cuenca"`).
4. Ejecute y compare: la tabla dice qué encontró cada herramienta y el mapa pone un punto de color por
   herramienta.

**Qué necesita:**
- **Catálogo local:** nada; funciona sin internet, pero solo conoce las direcciones de los cajeros.
- **Nominatim:** internet. Es gratis, pero no repita la celda muchas veces seguidas: su política
  permite como máximo una consulta por segundo.
- **Google:** una clave propia en `.env` (`GOOGLE_MAPS_API_KEY`); sin ella, se salta con un aviso.

**Qué debería ver:** una tabla con lo que encontró cada herramienta, la distancia entre sus puntos en
metros y un mapa.

**Para pensar:** si dos herramientas ponen su dirección a 500 m de distancia, ¿a cuál le cree? ¿Cómo
lo comprobaría?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
DIRECCION = "Av. 9 de Octubre y Malecón"   # la dirección a buscar
CANTON = "Guayaquil"            # el nombre del cantón

# --- de aquí para abajo no hace falta cambiar nada ---
comparar_tres_herramientas(DIRECCION, CANTON)   # las tres herramientas, la tabla y el mapa
""", ayuda=("comparar_tres_herramientas: catálogo local, Nominatim y Google", """
def comparar_tres_herramientas(DIRECCION, CANTON):   # recibe la dirección y el cantón; muestra la tabla y el mapa
    \"\"\"Busca la dirección con las tres herramientas, mide la distancia entre ellas y las pone en un mapa.\"\"\"
    import os   # para leer la clave

    from dotenv import load_dotenv   # para leer el archivo .env
    from geopy.geocoders import GoogleV3, Nominatim   # los geocodificadores de Google y de OpenStreetMap

    load_dotenv(geoia.RAIZ / ".env")   # carga las claves
    texto = f"{DIRECCION}, {CANTON}, Ecuador"   # el texto completo para los geocodificadores
    puntos = []   # aquí se guarda lo que encuentre cada herramienta

    # ── 1. Catálogo local: los cajeros en verde ──
    del_catalogo = gt.geocodificar(DIRECCION, CANTON, catalogo=catalogo).iloc[0]   # buscar en el catálogo de §4.1; iloc[0] = su única fila
    if del_catalogo["resultado"] == "encontrado":   # si la encontró…
        puntos.append({"herramienta": "catálogo local", "encontro": del_catalogo["direccion_encontrada"],   # …guarda qué dirección encontró…
                       "geometry": del_catalogo.geometry})   # …y su punto
    else:   # si no:
        print("Catálogo local: sin resultado ·", del_catalogo["motivo"])   # avisa y dice por qué

    # ── 2. Nominatim en vivo; si no entiende la esquina, solo la primera calle (1 consulta por segundo) ──
    try:   # si algo falla aquí (por ejemplo, sin internet), salta al except y el cuaderno sigue
        nominatim_vivo = Nominatim(user_agent="curso-geoanalitica", timeout=10)   # el geocodificador de OpenStreetMap, con un nombre de cliente genérico; espera hasta 10 s
        lugar = nominatim_vivo.geocode(texto, country_codes="ec")   # busca la dirección completa, solo en Ecuador (ec)
        if lugar is None and re.search(r"\\s+(y|esq\\.?|esquina)\\s+", DIRECCION, flags=re.I):   # si no encontró nada y es una esquina (lleva y, esq. o esquina)…
            solo_calle = re.split(r"\\s+(?:y|esq\\.?|esquina)\\s+", DIRECCION, flags=re.I)[0]   # …se queda con lo que va antes del y: la primera calle
            print(f"Nominatim no entiende la esquina: se busca solo «{solo_calle}» (un punto cualquiera de la calle).")   # avisa
            time.sleep(1)   # espera 1 segundo: Nominatim pide máximo una consulta por segundo
            lugar = nominatim_vivo.geocode(f"{solo_calle}, {CANTON}, Ecuador", country_codes="ec")   # busca solo esa calle
        if lugar:   # si encontró algo…
            puntos.append({"herramienta": "Nominatim", "encontro": lugar.address,   # …guarda la dirección que devolvió…
                           "geometry": shapely.Point(lugar.longitude, lugar.latitude)})   # …y su punto (longitud, latitud)
        else:   # si no:
            print("Nominatim: sin resultado")   # avisa
    except Exception as error:   # si algo falló en el try…
        print("Nominatim no respondió (¿sin internet?):", type(error).__name__)   # …avisa con el tipo de error y sigue

    # ── 3. Google, solo con clave ──
    clave_google = os.getenv("GOOGLE_MAPS_API_KEY")   # la clave de Google; None si no está
    if clave_google:   # solo con clave:
        lugar = GoogleV3(api_key=clave_google, timeout=10).geocode(texto, region="ec")   # busca en Google, prefiriendo Ecuador
        if lugar:   # si encontró algo…
            puntos.append({"herramienta": "Google", "encontro": lugar.address,   # …guarda la dirección…
                           "geometry": shapely.Point(lugar.longitude, lugar.latitude)})   # …y su punto
        else:   # si no:
            print("Google: sin resultado")   # avisa
    else:   # sin clave:
        print("ℹ️ Sin GOOGLE_MAPS_API_KEY en .env: se salta Google.")   # avisa y sigue sin Google

    # ── 4. Distancia entre cada par de herramientas, la tabla y el mapa ──
    if puntos:   # si al menos una herramienta encontró algo:
        resultados = gpd.GeoDataFrame(puntos, crs=4326)   # una capa: una fila por herramienta
        en_metros = resultados.to_crs(32717).geometry   # los mismos puntos, en metros
        for i in range(len(resultados)):   # cada herramienta i…
            for j in range(i + 1, len(resultados)):   # …con cada una de las que siguen (j), para no repetir pares
                print(f"Distancia {resultados['herramienta'][i]} ↔ {resultados['herramienta'][j]}: "   # la distancia del par…
                      f"{en_metros.iloc[i].distance(en_metros.iloc[j]):,.0f} m".replace(",", " "))   # …en metros, con espacio entre los miles
        display(resultados.drop(columns="geometry"))   # la tabla, sin la columna de geometría
        display(resultados.explore(column="herramienta",   # el mapa: un color por herramienta…
                                   cmap=["#1a9850", "#d73027", "#2c5d8a"][:len(resultados)],   # …verde, rojo y azul (tantos como herramientas)…
                                   marker_kwds={"radius": 9}, tiles="OpenStreetMap",   # …puntos grandes y fondo de calles…
                                   tooltip=["herramienta", "encontro"]))   # …y al pasar el ratón, quién encontró qué
"""))

# ============================================================== §5
md("""
## 5. El semáforo: cuánto le creemos a cada punto

**② Qué está mal:** después de convertir, quedan coordenadas que caen fuera del país, fuera de su
provincia o sin punto decimal. Los peldaños de la escalera de la presentación, en código. Cada
peldaño usa algo del módulo 02: **dentro** (§4.1), la **unión espacial** (§4.2) y la **distancia
en metros** (§5.1).

### 5.1 Peldaño 1: ¿en Ecuador continental y en su provincia?

**🔍 Primero con cuatro cajeros** de abril, elegidos para que salga un caso de cada tipo. Para
cada uno, dos preguntas: ¿está en el rectángulo del continente? y ¿está **dentro** del polígono de
la provincia que declara?
""")
py("""
provincias = gi.cargar_limites("provincias")       # los polígonos del INEC, con su código de provincia
cuatro = cajeros.loc[[18752, 20169, 19518, 19119],   # 🔍 cuatro cajeros reales, por su número de fila, elegidos para que cada uno termine distinto…
                     ["nombre_cajero", "provincia_escrita", "codigo_provincia", "latitud_leida", "longitud_leida"]]   # …solo estas columnas
cuatro   # la tabla de los cuatro
""")
py("""
for _, cajero in cuatro.iterrows():   # uno por uno (iterrows: cada fila; _ = su índice, que no usamos)
    punto = shapely.Point(cajero["longitud_leida"], cajero["latitud_leida"])          # primero longitud, luego latitud
    su_provincia = provincias[provincias["codigo_provincia"] == cajero["codigo_provincia"]].geometry.iloc[0]   # el polígono de la provincia que declara
    en_el_continente = (-5.016 <= cajero["latitud_leida"] <= 1.682) and (-81.084 <= cajero["longitud_leida"] <= -75.187)   # ¿dentro del rectángulo del Ecuador continental? (latitud y longitud entre sus extremos)
    print(f"{cajero['nombre_cajero']:20} ¿en el continente? {en_el_continente!s:5}  "   # el nombre y la respuesta 1…
          f"¿dentro de {cajero['provincia_escrita']}? {punto.within(su_provincia)}")   # …y la respuesta 2: within, ¿el punto está dentro del polígono?

# OF. URDESA 1        → True y True: verde, no hay nada que corregir
# MALECON 3           → True y False: está en Guayaquil, pero cae justo afuera del polígono (el malecón
#                       está en la orilla del río). ¿A cuántos metros del borde? Lo mide el peldaño 3
# PHARMACYS EL BOSQUE → False: la longitud vino sin el signo menos (78.49 en lugar de −78.49), y eso es
#                       Asia. Ya no hace falta preguntar por la provincia; lo arregla el peldaño 4
# AGENCIA LA LIBERTAD → True y False: declara Santa Elena, pero su punto está en Guayaquil
""")
md("""
**📦 Después con todos** (unos 25 000 registros): las mismas dos preguntas. La segunda, con la unión
espacial del módulo 02 (§4.2): a cada punto, la provincia donde **cae**; después se compara con la
que **declara**.
""")
py("""
lat, lon = cajeros["latitud_leida"], cajeros["longitud_leida"]   # 📦 las dos columnas de todos, con nombres cortos
en_rango = lat.between(-5.016, 1.682) & lon.between(-81.084, -75.187)        # ¿en el rectángulo del continente?

capa = gpd.GeoDataFrame(cajeros[["codigo_provincia"]], geometry=gpd.points_from_xy(lon, lat), crs=4326)   # una capa de puntos: cada cajero con su provincia declarada
donde_cae = gpd.sjoin(   # unión espacial (módulo 02): a cada punto, la provincia donde cae…
    capa,   # …los puntos…
    provincias[["codigo_provincia", "geometry"]].rename(columns={"codigo_provincia": "provincia_donde_cae"}),   # …y los polígonos; rename: para no confundir su código con el declarado
    predicate="within",   # la pregunta: ¿el punto está dentro del polígono?
    how="left",                     # el punto que no cae en ninguna provincia se queda, con la columna vacía
)
# ¿La provincia donde cae es la que declara? Vacío (no cae en ninguna) cuenta como "no"
en_su_provincia = (donde_cae["provincia_donde_cae"] == donde_cae["codigo_provincia"]).fillna(False).astype(bool)   # True si coinciden; fillna(False): vacío (no cae en ninguna) cuenta como no
print(f"En el continente: {en_rango.mean():.1%} · en su provincia declarada: {en_su_provincia.mean():.1%}")   # mean() de True/False = la proporción de True, como porcentaje

donde_cae.loc[cuatro.index, ["codigo_provincia", "provincia_donde_cae"]]   # los cuatro de arriba, dentro de la tabla de todos
# codigo_provincia    → la provincia que declara · provincia_donde_cae → donde cae su punto
# MALECON 3 y PHARMACYS EL BOSQUE salen vacíos: no caen dentro de ninguna provincia
# AGENCIA LA LIBERTAD sale 09: declara Santa Elena (24), pero cae en Guayas
""")
md("### 5.2 Peldaño 2: heredar de otro mes con la mediana, no con el promedio\n\nTres meses bien y uno muy mal: el promedio se va hacia el valor malo; la mediana (el del medio), no.")
py("""
coordenadas = pd.Series([-0.2001, -0.2003, -0.2002, -2.19])   # tres meses bien y uno muy mal
print("Promedio:", round(coordenadas.mean(), 4), " · Mediana:", round(coordenadas.median(), 4))   # el promedio se va hacia el valor malo; la mediana, no
""")
md("""
### 5.3 Peldaño 3: distancia al borde, en metros

Para los que están en el continente pero **fuera** de su provincia: ¿a cuántos metros del borde?
Es la distancia del módulo 02 (§5.1), así que primero todo pasa a metros (EPSG:32717).

**🔍 Primero con dos** de §5.1: MALECON 3 y AGENCIA LA LIBERTAD.
""")
py("""
provincias_m = provincias.set_index("codigo_provincia").to_crs(32717).geometry   # cada provincia, en metros, buscada por su código
dos = capa.loc[[20169, 19119]].to_crs(32717)                                      # los dos puntos, en metros
for indice, cajero in dos.iterrows():   # cada uno de los dos
    metros = cajero.geometry.distance(provincias_m[cajero["codigo_provincia"]])    # del punto al borde de la provincia que declara
    print(f"{cuatro.loc[indice, 'nombre_cajero']:20} a {metros:.1f} m de {cuatro.loc[indice, 'provincia_escrita']}")   # su nombre y los metros, con un decimal

# MALECON 3           → a menos de 1 m: es el borde del polígono (la orilla del río), no un error del cajero
# AGENCIA LA LIBERTAD → a unos 35 km: eso ya no es un borde; el punto es de otro lugar
""")
md("**📦 Después con todos** los que están en el continente pero fuera de su provincia: la misma distancia, uno por uno, y cuántos caen en cada tramo.")
py("""
afuera = capa[en_rango & ~en_su_provincia].to_crs(32717)                          # en el continente, fuera de su provincia
afuera["distancia_m"] = [punto.distance(provincias_m[codigo])                     # lo mismo de arriba, para cada uno
                         for punto, codigo in zip(afuera.geometry, afuera["codigo_provincia"])]   # cada punto con el código de la provincia que declara
print(len(afuera), "puntos dentro del país pero fuera de su provincia declarada")   # cuántos son
pd.cut(afuera["distancia_m"], [0, 100, 150, 200, 1_000, 10_000, np.inf]).value_counts().sort_index()   # pd.cut los reparte en tramos de distancia; value_counts cuenta cuántos hay en cada tramo

# Cómo leer: cada fila es un tramo de distancia al borde de la provincia que declara (en metros).
#   (0, 100], (100, 150] y (150, 200] → casi en el borde: el polígono del INEC está simplificado y
#                                       el GPS tiene error → amarillo, como MALECON 3
#   más de 200                         → ya no es el borde: pasa al peldaño 4, a probar versiones
#                                       de la coordenada, como AGENCIA LA LIBERTAD
""")
md("""
### 5.4 Peldaño 4: todas las versiones a la vez

Una latitud que perdió el punto decimal puede leerse de varias formas; se generan todas de una vez.
La regla de la longitud (−7X / −8X) **no sirve para Galápagos**.
""")
py("""
gt.corregir_latitud(["-1226826", "-0.87346"])          # cada fila: sus versiones posibles

# Cada columna es un lugar donde poner el punto decimal: d.ddd = un dígito antes del punto
# (1.226826), 0.d = cero y el punto antes del primer dígito (0.1226826), y así; las que empiezan
# con − son las mismas con el signo menos. Cuál es la buena lo decide el mapa: la que cae en su provincia.
""")
py("""
gt.corregir_longitud(["-7.989504", "78.492602", "-90.31"])   # tres longitudes mal escritas y sus versiones corregidas

# original  → el número tal como vino, si ya está en el continente (ninguno de los tres lo está)
# -dd.resto → signo menos y dos dígitos antes del punto: −7.98… pasa a −79.89… y 78.49… (el de
#             PHARMACYS EL BOSQUE, §5.1) pasa a −78.49…, en Quito
# −90.31 es Galápagos: la regla −7X / −8X no aplica y queda vacía
""")
md("""
### 5.5 ③ Dónde se corrige: el semáforo completo

`gt.validar_coordenadas` hace estas tareas, cada una solo con lo que las anteriores no resolvieron:

1. **Galápagos** aparte: se valida contra su provincia, sin correcciones.
2. ¿Dentro del continente **y** en su provincia? → **verde**.
3. ¿El mismo cajero tiene puntos buenos en otros meses? → la **mediana** → **amarillo** (herencia).
4. ¿A 100, 150 o 200 m del borde de su provincia? → **amarillo** (distancia).
5. ¿Se arregla moviendo el punto decimal o el signo? Una sola versión cae en la provincia →
   **naranja**; dos o más → **morado** (revisión).
6. Nada funcionó → **rojo**.

Todo para todos los puntos a la vez, sin bucles. Lo cronometramos y vemos cuántos y qué porcentaje
quedan de cada color:
""")
ver_funcion("gt.validar_coordenadas")
py("""
inicio = time.perf_counter()                         # cronómetro
semaforo = gt.validar_coordenadas(cajeros)           # los seis peldaños, para todos los cajeros a la vez
print(f"{len(semaforo)} puntos validados en {time.perf_counter() - inicio:.1f} s")   # cuántos, y cuántos segundos tardó
gt.resumen_semaforo(semaforo)   # cuántos registros quedaron de cada color

# Una fila por color: cuántos registros y qué porcentaje. Casi todos (97 %) quedan en verde;
# el rojo (1,7 %) son los que ninguna corrección pudo poner en su provincia.
""")
md("**🔍 Los cuatro cajeros de §5.1, con el color que les dio la función:**")
py("""
semaforo.loc[cuatro.index, ["nombre_cajero", "calidad", "semaforo", "version_elegida", "distancia_borde_m"]]   # los cuatro cajeros de §5.1, con lo que les hizo el semáforo

# calidad = el peldaño que le dio el color · version_elegida = cómo se corrigió (solo los naranjas)
# distancia_borde_m = metros hasta el borde de su provincia (solo si se midió)
# OF. URDESA 1        → alta, verde: dentro de Guayas, no se tocó
# MALECON 3           → media (distancia 100), amarillo: a 0.9 m del borde (§5.3)
# PHARMACYS EL BOSQUE → baja, naranja: "lon: -dd.resto" = se le puso el signo menos (§5.4); una sola
#                       versión cae en Pichincha
# AGENCIA LA LIBERTAD → sin corregir, rojo: a 35 km de Santa Elena y ninguna versión cae en ella
""")
md("**📦 Todos:** qué peldaño le dio su color a cada punto.")
py("""
semaforo["calidad"].value_counts()   # cuántos registros hay de cada calidad

# alta                         → verde: en el continente y dentro de su provincia, sin tocar nada
# media (herencia)             → amarillo: este mes cae mal, pero el mismo cajero cae bien en otros
#                                meses; se usa la mediana de esos meses (§5.2)
# media (distancia 100/150/200) → amarillo: fuera de su provincia, pero a menos de esos metros del borde (§5.3)
# baja                         → naranja: una sola versión corregida cae en su provincia (§5.4)
# ambigua                      → morado: dos o más versiones caen en su provincia; se revisa a mano
# sin corregir                 → rojo: ninguna versión cae en su provincia
""")
md("Los dos peldaños que no salieron en los cuatro de §5.1, dos ejemplos de cada uno:")
py("""
columnas = ["provincia_escrita", "latitud_original", "longitud_original", "calidad", "distancia_borde_m", "nota"]   # las columnas que vamos a mirar
semaforo[semaforo["calidad"].isin(["media (herencia)", "ambigua"])].groupby("calidad").head(2)[columnas]   # dos ejemplos de cada una de estas dos calidades

# media (herencia) → sin nota ni corrección: este mes cae fuera de Guayas, pero el mismo cajero cae
#                    bien en otros meses, y se toma la mediana de esos puntos
# ambigua          → la nota dice cuántas versiones caen en Pichincha (7 u 8): con tantas opciones no
#                    hay cómo elegir sin mirar el mapa; está a unos 100 km del borde
""")
md("### 5.6 Imputar al centroide: con marca, y fuera del análisis de puntos\n\nCon `imputar=True`, los que no se pudieron reparar van al centroide, marcados como *imputada*. `gt.puntos_para_analisis` deja solo los que se pueden usar: los imputados nunca entran.")
py("""
con_imputados = gt.validar_coordenadas(cajeros, imputar=True)   # igual, pero los irreparables van al centroide
# Cuántos se imputaron y cuántos de esos deja pasar puntos_para_analisis (debe ser 0)
print("Imputados:", (con_imputados["calidad"] == "imputada").sum(),   # cuántos se mandaron al centroide…
      "· entran al análisis de puntos:", (gt.puntos_para_analisis(con_imputados)["calidad"]   # …y cuántos de ellos deja pasar puntos_para_analisis…
                                          == "imputada").sum())   # …(debe ser 0)
""")
md("""
### 5.7 Asignar el subcircuito con una sola unión espacial

La misma unión espacial del módulo 02 (§4.2): a cada punto confiable, el subcircuito donde **cae**.

**🔍 Primero con tres de §5.1** que tienen punto confiable (el rojo no tiene punto y no entra):
""")
py("""
subcircuitos = go.cargar_subcircuitos()   # los polígonos de los subcircuitos de la Policía (módulo 02)
tres = semaforo.loc[[18752, 20169, 19518], ["nombre_cajero", "semaforo", "geometry"]]   # geometry = el punto ya corregido
gpd.sjoin(tres, subcircuitos[["codigo_subcircuito", "subcircuito", "geometry"]], predicate="within", how="left")   # a cada uno, el subcircuito donde cae; how=left: si no cae en ninguno, queda vacío

# OF. URDESA 1        → cae en el subcircuito URDESA 1, en Guayaquil
# PHARMACYS EL BOSQUE → con la longitud corregida cae en EL BOSQUE 2, en Quito: la corrección tenía sentido
# MALECON 3           → vacío: cae en el hueco entre la capa y el río, igual que en §5.1. Abajo vemos cuántos hay así
""")
md("**📦 Después con todos**, con la función del curso (hace la misma unión y guarda el código en cada cajero):")
ver_funcion("gt.asignar_subcircuito")
py("""
validados = gt.asignar_subcircuito(semaforo)         # a cada punto confiable, el subcircuito donde cae
confiables = gt.puntos_para_analisis(validados)      # solo los que se pueden usar (sin rojos ni imputados)
# notna().mean() = la proporción que sí tiene código de subcircuito
print(f"{confiables['codigo_subcircuito'].notna().mean():.1%} de los puntos confiables tienen subcircuito")   # como porcentaje, con un decimal
""")
md("""
**¿Y los que quedan sin subcircuito, como MALECON 3?** `within` solo responde si el punto está
**dentro** de algún polígono. Medimos a cuántos metros está el subcircuito más cercano de cada uno
(el "más cercano" del módulo 02, §5.1):
""")
py("""
sin_subcircuito = confiables[confiables["codigo_subcircuito"].isna()]   # los confiables que no cayeron en ningún subcircuito
cercano = gpd.sjoin_nearest(sin_subcircuito[["provincia_escrita", "geometry"]].to_crs(32717),   # en metros
                            subcircuitos[["codigo_subcircuito", "geometry"]].to_crs(32717),   # y los subcircuitos, también en metros
                            distance_col="distancia_m")       # distance_col = guarda los metros en esa columna
cercano = cercano[~cercano.index.duplicated()]                # si dos quedan a la misma distancia, uno solo
cercano.groupby("provincia_escrita")["distancia_m"].agg(["count", "min", "max"]).round(1)   # por provincia: cuántos, el más cerca y el más lejos

# count = cuántos cajeros sin subcircuito hay en esa provincia · min y max = el más cerca y el más
# lejos de un subcircuito, en metros. Todos están a pocos metros (el más lejano, a unos 10 m): caen
# en los huecos entre los polígonos de la capa (la costa de Guayas, la frontera de Carchi), no en
# otro lugar. Si hace falta darles uno, el más cercano sirve, marcado como "asignado por cercanía".
""")
md("""
### 5.8 ④ El resultado: el semáforo en el mapa, Guayas en abril

**Frente al mapa sencillo del módulo 02 (§4.3) cambia:** un color fijo por semáforo (no una escala),
una capa por color que se prende y apaga (como §5.5 del 02) y borde punteado para los rojos y los de
revisión, que se dibujan donde dice su coordenada leída para que se vea el problema.
""")
py("""
gt.mapa_semaforo(validados, "Guayas", mes="2020-04-01")   # los cajeros de Guayas en abril, cada uno con su color
""")
manos_a_la_obra("el semáforo de su provincia", """
**Objetivo:** ver el semáforo de calidad de los cajeros de una provincia y entender qué le pasó a
cada punto naranja o rojo.

**Paso a paso**

1. Ejecute la celda tal como está: Pichincha, todas las instituciones, abril de 2020.
2. Cambie `PROVINCIA` por la suya.
3. Cambie `INSTITUCION` por una entre comillas (por ejemplo `"PRODUBANCO"` o
   `"BANCO DEL PACIFICO"`), o déjela en `None`, **sin comillas**, para ver todas.
4. Cambie `MES` por otro de `"2020-01-01"` a `"2020-04-01"`.
5. En el mapa, haga clic en un punto naranja o rojo: la ventana dice qué le pasó.

**Qué debería ver:** una tabla con el porcentaje de cada color y un mapa con cada cajero pintado
según su semáforo.

**Para pensar:** ¿los naranjas y rojos están cerca del borde de la provincia, o en cualquier parte?
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PROVINCIA = "Pichincha"   # nombre o código
INSTITUCION = None        # por ejemplo "PRODUBANCO", o None para todas
MES = "2020-04-01"        # "2020-01-01" a "2020-04-01"

# --- de aquí para abajo no hace falta cambiar nada ---
display(gt.resumen_semaforo(validados, PROVINCIA, INSTITUCION))   # los colores de esa provincia (y esa institución)
gt.mapa_semaforo(validados, PROVINCIA, INSTITUCION, MES)   # el mapa: un punto por cajero, con su color
""")

# ============================================================== §6
md("""
## 6. 🏠 En casa: abrir la caja negra del módulo 02

> **En clase saltamos esta sección.** Explica cómo se corrigieron los incidentes que usamos en el
> módulo 02. Nada de lo que viene después la usa.

En el módulo 02 cargamos los incidentes ya corregidos y solo dijimos, en general, qué hizo cada
corrección. Hoy, con las herramientas de este módulo, vemos cómo lo hicieron.

### 6.1 De nombres a códigos: `go.homologar_pertenencia`

**El problema:** cada incidente dice su provincia, cantón, parroquia y subcircuito **por nombre**.
Para unir por código hay que traducir cada nombre al código oficial. La función hace estas tareas:

1. **Arma diccionarios** nombre → código con la tabla de parroquias del INEC (provincia, provincia +
   cantón, provincia + cantón + parroquia) y con la capa de subcircuitos.
2. **Normaliza** los nombres de los dos lados igual: mayúsculas y sin tildes (§2.1).
3. **Busca** cada combinación en su diccionario. La parroquia se busca **dentro de su cantón** (hay
   muchas "San José"); el subcircuito, dentro de su cantón y, si no, dentro de su provincia.
4. **Informa** por nivel cuántos quedaron sin código, cuántos decían "S/D" y qué nombres no cruzaron.

**🔍 Primero con tres parroquias, a mano.** Cada incidente dice provincia, cantón y parroquia por
nombre. Buscamos esos tres nombres en la tabla del INEC:
""")
py("""
parroquias = gi.cargar_limites("parroquias")    # la tabla del INEC: código y nombres de parroquia, cantón y provincia
parroquias.loc[parroquias["parroquia"].isin(["QUITO", "QUEVEDO", "LA CONCORDIA"]),   # las filas de esas tres parroquias…
               ["codigo_parroquia", "parroquia", "canton", "provincia"]]   # …con su código y sus nombres

# Lo que dicen tres incidentes:              Lo que dice el INEC:
#   PICHINCHA · QUITO · QUITO                  → 170150, PICHINCHA · QUITO: coincide, cruza
#   LOS RIOS · QUEVEDO · QUEVEDO               → 120550, LOS RIOS · QUEVEDO: coincide, cruza
#   SANTO DOMINGO · LA CONCORDIA · LA CONCORDIA → 080850, pero en ESMERALDAS (08): al buscarla dentro de
#                                                Santo Domingo no aparece, y queda sin código
# Es lo mismo que pasó con los cajeros (§1.2): La Concordia es un cantón de Esmeraldas para el INEC.
""")
md("""
**📦 Después con todos**, con la función del curso. El reporte sale con los datos tal como vienen (el
Excel leído con las tildes reparadas, todavía sin códigos), una fila por nivel:
""")
ver_funcion("go.homologar_pertenencia")
py("""
tabla_leida = go._leer_delitos_ecu()   # la base de incidentes, leída tal como viene
_, reporte = go.homologar_pertenencia(tabla_leida)   # nombres → códigos; devuelve la tabla (no la usamos: _) y un reporte
pd.DataFrame(reporte).T[["total", "sin_codigo", "sin_dato", "porcentaje_con_codigo"]]   # el reporte como tabla; .T la gira: una fila por nivel

# total                 → los incidentes de la base
# sin_codigo            → los que no encontraron su código, por "S/D" o por un nombre que no cruza
# sin_dato              → cuántos de esos decían "S/D" (solo pasa en los subcircuitos)
# porcentaje_con_codigo → la parte que sí quedó con código
# Lo que queda sin código se recupera por ubicación (§6.3): ahí entra la unión espacial.
""")
md("Los nombres de parroquia que **no** cruzaron con la tabla del INEC, y cuántos incidentes tienen:")
py("""
pd.Series(reporte["parroquias"]["no_cruzaron"], name="incidentes").to_frame()   # los nombres de parroquia que no cruzaron y cuántos incidentes tiene cada uno

# LA CONCORDIA, MONTERREY, LA VILLEGAS y PLAN PILOTO son las cuatro parroquias del cantón La
# Concordia: el mismo caso de arriba, Santo Domingo en la base y Esmeraldas en el INEC.
# La fila sin nombre son incidentes con la parroquia vacía.
""")
md("""
**En su país:** cambie la tabla de parroquias del INEC por la división administrativa oficial de su
país. Lo importante es que los dos lados se normalicen igual y que cada nivel se busque dentro del
nivel de arriba.

### 6.2 Reparar coordenadas: `go.reparar_coordenadas`

Es el **peldaño 4** del semáforo (§5.4), con menos cuidados: para cada coordenada se probó dividir
entre 1, 10, 100… (20 versiones) y se quedó con la **primera** longitud dentro del país y la
**primera** latitud que cae en la provincia declarada.

**🔍 Primero con un incidente, a mano.** Llegó de Guayas con latitud `-2109168` y longitud
`-79971692`. La longitud ya se arregló dividiendo entre 1 000 000 (−79.97, la primera que cae en el
país); probamos la latitud con cada divisor:
""")
py("""
guayas = provincias[provincias["codigo_provincia"] == "09"].geometry.iloc[0]   # el polígono de Guayas
longitud = -79971692 / 1_000_000   # una longitud que perdió el punto, ya corregida: -79.971692
for divisor in [1, 10, 100, 1_000, 10_000, 100_000, 1_000_000, 10_000_000]:   # probar a dividir la latitud entre 1, 10, 100…
    latitud = -2109168 / divisor   # la latitud que vino sin punto, dividida
    punto = shapely.Point(longitud, latitud)   # el punto con esa versión
    print(f"÷ {divisor:>10}: latitud {latitud:>16.6f} → ¿cae en Guayas? {punto.within(guayas)}")   # ¿esa versión cae en Guayas?

# Solo ÷ 1 000 000 deja el punto en Guayas (latitud −2.109, al norte de Guayaquil): esa es la reparación.
# Con menos ceros el punto se sale del planeta; con más, cae en otra provincia. Por eso se pregunta
# por la provincia que declara, y no solo por el país.
""")
md("""
**📦 Después con todos:** `gt.explicar_reparacion()` repite la misma reparación para cada incidente y
guarda el divisor que se usó en cada coordenada:
""")
ver_funcion("go.reparar_coordenadas", "gt.explicar_reparacion")
py("""
caja = gt.explicar_reparacion()   # la reparación del módulo 02, con una columna por decisión
print(f"Reparadas: {(caja['estado_coordenadas'] == 'reparada').mean():.2%} "   # qué parte quedó reparada…
      "(el mismo resultado del módulo 02)")   # …(sigue el mensaje)
caja[["provincia", "latitud_original", "longitud_original", "divisor_longitud",   # las columnas que explican la reparación…
      "divisor_latitud", "versiones_en_provincia", "latitud", "longitud"]].head()   # …las 5 primeras filas

# latitud_original, longitud_original → como vinieron en la base
# divisor_longitud, divisor_latitud   → entre cuánto se dividió cada una (1 = estaba bien;
#                                       1 000 000 = le faltaba el punto y tenía seis dígitos de más)
# versiones_en_provincia              → cuántas de las 20 versiones de la latitud caían en la
#                                       provincia; si es más de 1, la caja negra pudo elegir mal
# latitud, longitud                   → las que quedaron
# Fila 3 (Guayas): como el ejemplo de arriba, con más dígitos de más (÷ 10 000 000 000 000).
# Filas 0 y 2 (Pichincha y Sucumbíos): venían bien (÷ 1) y marcan 20 versiones en la provincia porque
# su latitud está cerca de 0: al dividirla sigue cayendo en la misma provincia. Como ya venía bien
# escrita, no cuenta como ambigua.
""")
md("¿Entre cuánto se dividió? Cada divisor es un \"tipo\" de error de digitación:")
py("""
caja["divisor_latitud"].value_counts().head(6).rename("incidentes").to_frame()   # los 6 divisores más usados

# 1 → la latitud ya venía bien. Los demás → cuántas posiciones hubo que correr el punto decimal:
# con ÷ 10 000 000 000 000, trece
""")
md("""
¿Pudo equivocarse? La caja negra tomó la primera versión **sin avisar**. El semáforo, en cambio,
avisa cuando hay **más de una** versión en la provincia:
""")
py("""
ambiguos = caja[caja["seria_ambiguo"]]                # los que tenían más de una versión posible
print(len(ambiguos), "incidentes reparados tenían más de una versión en su provincia")   # cuántos
ambiguos["provincia"].value_counts().head()           # en qué provincias pasa más
""")
md("""
### 6.3 Incidentes sin subcircuito: se recuperan por ubicación

**Cómo viene:** en Quito, miles de incidentes declaran el subcircuito como **"S/D"** (sin dato).
**Qué queremos:** asignarles el subcircuito donde cae su punto.

1. **Contamos por qué** no tienen subcircuito: "S/D" en la base o un nombre que no cruza.
2. **A los que tienen la coordenada reparada,** el subcircuito donde cae su punto: la unión espacial
   del módulo 02 (§4.2), con los subcircuitos de los distritos de Quito (por código, no por nombre).
""")
py("""
incidentes = go.cargar_incidentes()   # los incidentes ya reparados (módulo 02)
quito = incidentes[incidentes["codigo_canton"] == "1701"]   # solo el cantón Quito (1701)
sin_sub = quito["codigo_subcircuito"].isna()   # True = no tiene código de subcircuito
motivo = np.where(quito["subcircuito"].str.upper().eq("S/D"), "S/D en la base", "nombre que no cruza")   # 1 · por qué no tiene: la base dice S/D (sin dato) o el nombre no cruzó
pd.Series(motivo[sin_sub.to_numpy()]).value_counts().rename("incidentes de Quito").to_frame()   # los motivos de los que no tienen, contados
""")
oculto("los subcircuitos de Quito y los incidentes sin subcircuito con punto reparado", """
distritos_quito = [f"17D0{i}" for i in range(1, 10)]   # los códigos de los 9 distritos de Quito: 17D01 a 17D09
subcircuitos_quito = go.cargar_subcircuitos().query("codigo_distrito in @distritos_quito")   # solo los subcircuitos de esos distritos (@ = usar la lista de Python)
sin_dato = quito[sin_sub & (quito["estado_coordenadas"] == "reparada")]   # sin subcircuito, pero con punto reparado
""")
md("**🔍 Primero con tres** de esos incidentes con \"S/D\":")
py("""
tres = sin_dato.loc[[6, 30, 75], ["delito", "parroquia", "subcircuito", "geometry"]]   # 🔍 tres de ellos, por su número de fila
gpd.sjoin(tres, subcircuitos_quito[["codigo_subcircuito", "subcircuito", "geometry"]], predicate="within")   # a cada uno, el subcircuito donde cae su punto

# subcircuito_left  → lo que dice la base: "S/D"
# subcircuito_right → el subcircuito donde cae su punto: TUMBACO 1, TURUBAMBA 3 y LA BOTA 1
# (sjoin agrega _left y _right cuando las dos tablas tienen una columna con el mismo nombre)
""")
md("**📦 Después con todos** los que tienen la coordenada reparada:")
py("""
recuperados = gpd.sjoin(sin_dato[["delito", "geometry"]],   # 📦 lo mismo con todos…
                        subcircuitos_quito[["codigo_subcircuito", "subcircuito", "geometry"]],   # …y los subcircuitos de Quito…
                        predicate="within")   # …con la pregunta ¿dentro de?
print(f"De {len(sin_dato)} incidentes sin subcircuito, {len(recuperados)} caen dentro de uno.")   # cuántos se recuperaron
recuperados["subcircuito"].value_counts().head()   # los 5 subcircuitos que más recibieron

# Todos los que tienen punto reparado caen dentro de un subcircuito de Quito: se recuperan todos.
# Si la primera tabla de §6.3 cuenta uno más, ese incidente no tiene coordenada reparada: sin punto
# no se le puede preguntar dónde cae. La tabla dice a qué subcircuitos fueron a parar los más.
""")
md("""
### 6.4 Las parroquias donde la pertenencia y la ubicación no coinciden

En el módulo 02 (§4.2) contamos los incidentes de Quito por parroquia de dos formas (la que declaran
y la que dice su punto): 26 de 34 parroquias dieron lo mismo, y la diferencia se explicó con tres
movimientos: **sin punto**, **se van** y **llegan**. Aquí medimos el porqué de los que se van o
llegan: **¿a cuántos metros de la parroquia que declaran cae su punto?** Hasta 200 m sería un error
de borde (como en el semáforo, §5.3); más lejos, la coordenada se reparó mal o la parroquia está mal
escrita.

**🔍 Primero con uno:** el incidente 40264 declara Machachi (170350), pero su punto cae en San José de
Minas.
""")
py("""
parroquias_m = parroquias.set_index("codigo_parroquia").to_crs(32717).geometry   # cada parroquia, en metros, por su código
uno = incidentes.loc[40264]   # un incidente que declara Machachi pero cae en San José de Minas
punto_m = gpd.GeoSeries([uno.geometry], crs=4326).to_crs(32717).iloc[0]          # su punto, en metros
print(uno["parroquia"], uno["codigo_parroquia"], "→", f"{punto_m.distance(parroquias_m['170350']):.0f} m hasta Machachi")   # metros de su punto a la parroquia que declara (170350, Machachi)

# Unos 67 km: Machachi está al sur de Quito y San José de Minas, al norte. Eso no es un borde: la
# coordenada se reparó mal (o el registro trae la parroquia equivocada).
""")
md("**📦 Después con todos:** la unión espacial del módulo 02 (§4.2), los que caen en otra parroquia y la misma distancia para cada uno.")
py("""
quito_m = parroquias.query("codigo_canton == '1701'")[["codigo_parroquia", "geometry"]].rename(   # las parroquias del cantón Quito…
    columns={"codigo_parroquia": "parroquia_donde_cae"})   # …con el código renombrado, para no confundirlo con el declarado
con_punto = incidentes[incidentes["estado_coordenadas"] == "reparada"]   # solo los que tienen punto
unidos = gpd.sjoin(con_punto, quito_m, predicate="within")                  # a cada incidente, la parroquia donde cae
distintos = unidos[unidos["codigo_parroquia"] != unidos["parroquia_donde_cae"]].to_crs(32717)   # los que caen en otra
distintos["distancia_m"] = [punto.distance(parroquias_m[codigo]) for punto, codigo   # a cuántos metros está cada uno de la parroquia que declara
                            in zip(distintos.geometry, distintos["codigo_parroquia"])]         # metros, como el de arriba
distintos["motivo"] = np.where(distintos["distancia_m"] <= 200, "borde", "lejos: mal reparada o mal escrita")   # hasta 200 m: borde
distintos[["parroquia", "codigo_parroquia", "parroquia_donde_cae", "distancia_m", "motivo"]].round(0)   # la tabla, sin decimales

# parroquia, codigo_parroquia → lo que declara el registro
# parroquia_donde_cae        → dónde está su punto (170155 Calderón, 170156 Conocoto, 170157 Cumbayá,
#                              170180 San Antonio, 170181 San José de Minas)
# distancia_m                → cuánto le falta al punto para llegar a la parroquia que declara
# Todos están a kilómetros (de 2 a 67): ninguno es un error de borde. Son coordenadas mal reparadas
# o registros con la parroquia equivocada, y van al semáforo como "revisión".
""")
manos_a_la_obra("la caja negra en su parroquia", """
**Objetivo:** ver qué divisores se usaron para reparar los incidentes de una parroquia y si los
puntos caen dentro de la parroquia que declara cada incidente.

**Paso a paso**

1. Ejecute la celda tal como está: parroquia La Libertad (Santa Elena), con 1 010 incidentes.
2. Cambie `PARROQUIA` por otra, **en mayúsculas y como viene en la base**: `"DAULE"` (Guayas),
   `"AZOGUES"` (Cañar) o `"TENA"` (Napo). Las parroquias de Quito casi no sirven aquí: sus
   coordenadas llegaron bien y casi todas usan el divisor 1.
3. En el mapa, cada color es un divisor. Haga clic en un punto para ver el delito y su divisor.

**Qué debería ver:** una tabla con cuántos incidentes usó cada divisor y un mapa de la parroquia con
hasta 2 000 puntos.

**Para pensar:** ¿hay puntos fuera del borde azul? Esos son incidentes cuya ubicación no coincide con
la parroquia que declaran.

**Si sale vacío:** revise la ortografía; los nombres van como en la base, en mayúsculas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PARROQUIA = "LA LIBERTAD"   # por ejemplo "DAULE", "AZOGUES", "TENA"

# --- de aquí para abajo no hace falta cambiar nada ---
# 1 · Cuántos incidentes usó cada divisor · 2 · el mapa de la parroquia con sus puntos
zona = caja[caja["parroquia"].str.upper().eq(PARROQUIA) & caja["latitud"].notna()]   # los incidentes de esa parroquia que tienen latitud
display(zona["divisor_latitud"].value_counts().rename("incidentes").to_frame())   # cuántos incidentes usó cada divisor
# En La Libertad, el divisor más usado es 10 000 000 000 000 (630 de 1 010): a esas latitudes les
# sobraban trece dígitos. Ninguna venía bien: el divisor 1 no aparece
mapa_de_divisores(zona)   # el mapa
""", ayuda=("mapa_de_divisores: el borde de la parroquia y los puntos por divisor", """
def mapa_de_divisores(zona):   # recibe los incidentes de una parroquia
    \"\"\"El borde de la parroquia en azul y encima hasta 2 000 puntos, un color por divisor.\"\"\"
    puntos = gpd.GeoDataFrame(zona, geometry=gpd.points_from_xy(zona["longitud"], zona["latitud"]),   # de tabla a capa de puntos…
                              crs=4326)   # …en latitud y longitud
    limite = gi.cargar_limites("parroquias").query("codigo_parroquia in @zona.codigo_parroquia")   # el polígono de esa parroquia
    mapa = limite.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05}, tiles="OpenStreetMap")   # el borde en azul, casi sin relleno
    return puntos.head(2000).explore(m=mapa, column="divisor_latitud", categorical=True,   # hasta 2 000 puntos encima, un color por divisor (categorical: cada valor es una categoría)…
                                     marker_kwds={"radius": 3}, tooltip=["delito", "divisor_latitud"])   # …puntos chicos; al pasar el ratón, el delito y el divisor
"""))

# ============================================================== §7 · Taller
md("""
## 7. 🧩 Taller (en casa): ¿cuánto le creemos a los cajeros de Guayas?

Ahora usted junta todo el módulo. Trabaje con los cajeros de **Guayas** (código `09`).

**Cómo funciona:** cada pregunta tiene una celda con `respuesta_N = ...`. Reemplace los `...` por su
código y ejecute. `gt.revisar` dice ✔ si acertó, ✘ si no, o "pendiente" si aún no responde, **sin
revelar la respuesta correcta**. Si se traba, abra la pista. Las preguntas van en orden: algunas usan
lo que guardó en la anterior.

Ya tiene cargados `cajeros` (sin validar) y `validados` (con semáforo y subcircuito).
""")
if SOLUCIONES:
    md("> **Cuaderno de soluciones.** Las celdas de respuesta ya están resueltas.")
pregunta_taller(1, """
¿Cuántos registros de Guayas tienen una coordenada con **formato inválido** (la dimensión de
validez)?
""", """
Filtre `cajeros` por `codigo_provincia == "09"` y use `gt.diagnosticar_calidad`. Guarde el filtro
como `guayas_crudo`.
""", """
guayas_crudo = cajeros[cajeros["codigo_provincia"] == "09"]                       # 09 = Guayas
diagnostico_guayas = gt.diagnosticar_calidad(guayas_crudo).set_index("dimension")  # la dimensión como índice
respuesta_1 = diagnostico_guayas.loc["validez", "registros"]                      # fila validez, columna registros
""")
pregunta_taller(2, "¿Cuántos cajeros de Guayas quedan en **verde** en **abril de 2020**?", """
Filtre `validados` por provincia y por `mes == "2020-04-01"` (así cada cajero cuenta una sola vez).
Guárdelo como `guayas_abril` y cuente los `semaforo == "verde"`.
""", """
# Dos condiciones a la vez (&): Guayas y abril, para contar cada cajero una sola vez
guayas_abril = validados[(validados["codigo_provincia"] == "09")   # Guayas…
                         & (validados["mes"] == "2020-04-01")]   # …y abril
respuesta_2 = (guayas_abril["semaforo"] == "verde").sum()   # True cuenta 1: sum() = cuántos verdes
""")
pregunta_taller(3, """
Con **todos los meses**, ¿qué **porcentaje** de los registros de Guayas queda en amarillo **o**
naranja? (Use dos decimales.)
""", """
`gt.resumen_semaforo(validados, "Guayas")` da el porcentaje de cada color. Sume dos de ellos.
""", """
resumen = gt.resumen_semaforo(validados, "Guayas").set_index("semaforo")   # una fila por color
respuesta_3 = resumen.loc["amarillo", "porcentaje"] + resumen.loc["naranja", "porcentaje"]   # sumar los dos
""")
pregunta_taller(4, "¿Qué **institución** tiene más registros en **rojo** en Guayas?", """
Filtre los rojos de Guayas y use `value_counts()` sobre `institucion`, luego `idxmax()`.
""", """
guayas = validados[validados["codigo_provincia"] == "09"]   # todos los meses
# Los rojos, cuántos por institución, y la que más tiene (idxmax)
respuesta_4 = guayas.loc[guayas["semaforo"] == "rojo", "institucion"].value_counts().idxmax()   # la institución con más rojos
""")
pregunta_taller(5, """
En abril, ¿cuántos cajeros de Guayas tienen un par **"aprueba"** dentro de su subcircuito (una
dirección muy parecida de **otro** cajero)?
""", """
`gt.estandarizar_direcciones(guayas_abril)` agrega la columna `decision`. Cuente los "aprueba".
""", """
pares_guayas = gt.estandarizar_direcciones(guayas_abril)   # la función de §2.5 con los cajeros de la pregunta 2
respuesta_5 = (pares_guayas["decision"] == "aprueba").sum()   # cuántos "aprueba"
""")
md("""
#### Pregunta 6: el mapa que lo cuenta

Haga el mapa del semáforo de Guayas en abril y mire dónde están los naranjas y los rojos. Escriba
debajo, en una frase, qué le diría al equipo de datos de la institución con más rojos. Esta pregunta
no se revisa sola: se comenta en la próxima clase. Recuerde que la base está **modificada con un
factor de simulación**: se evalúa el método, no a ninguna institución.
""")
if SOLUCIONES:
    py('gt.mapa_semaforo(validados, "Guayas", mes="2020-04-01")   # el semáforo de Guayas en abril')
else:
    py("# ✏️ su mapa aquí")

# ============================================================== §8
md("""
## 8. Comprobación con `geoia`

Las funciones escritas en clase deben dar lo mismo que la versión oficial del paquete. Se comparan
cinco: convertir coordenadas (§1.2), limpiar direcciones (§2.1), las palabras útiles (§2.2), la escala
de similitud (§2.4) y el punto en su provincia (§5.1). Si alguna no coincide, el cuaderno se detiene
y dice cuál.
""")
oculto("comparar lo de clase con lo oficial", """
direcciones = ["Av. Amazonas N36-152 y NNUU, s/n", "Rumiñahui S/N", "amazonas  y colón"]   # tres de prueba
# Cada comprobación es True si lo escrito en clase y la función del curso dan lo mismo
comprobaciones = {   # un diccionario: nombre de la comprobación → True o False
    # §1.2: la columna Latitud convertida con la función de clase y con la oficial (los vacíos cuentan como iguales)
    "convertir coordenadas": np.array_equal(   # array_equal: ¿las dos listas de números son iguales?
        convertir_coordenada_clase(crudo["Latitud"]).to_numpy(dtype=float),   # la latitud, con la función de clase…
        gt.convertir_coordenada(crudo["Latitud"]).to_numpy(dtype=float), equal_nan=True),   # …y con la oficial; equal_nan: dos vacíos cuentan como iguales
    # §2.1: las tres direcciones de prueba, limpiadas de las dos maneras
    "limpiar direcciones": [limpiar_direccion_clase(d) for d in direcciones]   # las tres, limpiadas en clase…
        == [gt.limpiar_direccion(d) for d in direcciones],   # …¿iguales a las oficiales?
    # §2.2: las palabras útiles de la primera dirección
    "palabras útiles": palabras_clase(direcciones[0]) == gt.palabras_direccion(direcciones[0]),   # la primera dirección, de las dos maneras
    # §2.4: seis valores de similitud, incluidos los límites de la escala
    "escala de similitud": [clasificar_clase(v) for v in (0.5, 0.45, 0.3, 0.25, 0.2, 0.1)]   # seis valores con la escala de clase…
        == gt.clasificar_similitud([0.5, 0.45, 0.3, 0.25, 0.2, 0.1]).tolist(),   # …y con la oficial
    # §5.1: cuántos pasan las dos preguntas a mano, frente a los que el semáforo acepta en su paso 2 (continente y provincia)
    "punto en su provincia": (en_su_provincia & en_rango.to_numpy()).sum()   # cuántos pasan las dos preguntas a mano…
        == (semaforo["paso"] == 2).sum(),   # …y cuántos acepta el semáforo en su paso 2
}
for nombre, igual in comprobaciones.items():   # cada comprobación: su nombre y si dio igual
    assert igual, nombre   # si alguna no coincide, el cuaderno se detiene aquí y dice cuál
    print(f"✔ {nombre}: igual a la versión oficial")   # si llegó aquí, coincidió
""")
md("""
---
**Datos:** cajeros e incidentes modificados con un factor de simulación (**simulados**); capas:
INEC y SEMPLADES; palabras vacías: stopwords-iso y countwordsfree; Nominatim: © colaboradores de
OpenStreetMap. El glosario y la bibliografía están al final de la presentación.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("03_tratamiento_soluciones.ipynb" if SOLUCIONES
                                 else "03_tratamiento.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
