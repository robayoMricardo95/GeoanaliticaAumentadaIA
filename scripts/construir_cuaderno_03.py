"""Genera notebooks/03_tratamiento.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_03.py .
    python scripts/construir_cuaderno_03.py . soluciones

Reparto con la presentación (notebooks/COMO_EDITAR.md): aquí va el código y la práctica; las
definiciones, los ejemplos y las notas del expositor están en presentaciones/03_tratamiento.

§0 a §2.5 quedan como se dieron en clase: NO modificarlas. De §2.6 en adelante, la versión corta del
14 dic 2026: cada herramienta en 3 o 4 celdas, sin el detalle que se quitó (está en git).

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


def py(codigo, clave=False):
    """clave=True: la celda necesita una clave del .env; si falla, "ejecutar todo" sigue de largo."""
    celda = nbf.v4.new_code_cell(codigo.strip("\n"))
    if clave:
        celda.metadata["tags"] = ["raises-exception"]
    celdas.append(celda)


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
| 2 | **Estandarizar direcciones** | Una sola forma de escribir cada dirección y cuánto se parecen dos: contando palabras y con embeddings (§2.6) | ✏️ ¿Son la misma esquina? |
| 3 | **Pedirle a Claude** que escriba bien una dirección | La conexión con la IA, en cuatro líneas | — |
| 4 | **Geocodificar**: de dirección a punto | Nominatim y Google, medidos en metros | — |
| 5 | **El semáforo**: cuánto le creemos a cada punto | Cada cajero con su color | — |
| 6 | 🧩 **Taller** (en casa): ¿cuánto le creemos a los cajeros de Guayas? | Junta todo | 🧩 Con revisión automática |

Las celdas de Claude (§3) y de Google (§4.2) necesitan una clave en `.env`. Sin ella dan error: siga con
la §5, que no depende de ellas.

### Cómo leer este cuaderno

- **Cada base, en cuatro pasos:** **① cómo viene** (tal cual), **② qué está mal** (lo vemos con
  números), **③ dónde se corrige** (qué tareas hace la función del curso, en palabras) y **④ el
  resultado**.
- **Primero se ve, después se usa:** los pasos cortos los escribimos en clase (funciones que terminan
  en `_clase`); después usamos la función del curso, que hace lo mismo con más cuidados.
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
# porque no sabemos dónde iba el punto (¿-2.109168 o -21.09168?). Lo decide el semáforo (§5):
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
### 2.6 Embeddings: comparar por significado

Contar palabras tiene un límite: «hospital» y «clínica» no se escriben igual, así que para §2.3 no se
parecen en nada. Un **embedding** convierte un texto en una lista de números, y **los textos que
significan algo parecido quedan con números parecidos**.

**¿Quién hace esa conversión?** Un modelo ya entrenado, que bajamos de **Hugging Face**: una página donde
se publican modelos de IA, muchos gratuitos. Es como una biblioteca: se busca un modelo, se baja y se usa.

| El modelo que usamos | |
|---|---|
| Nombre | `paraphrase-multilingual-mpnet-base-v2` |
| Su página | [huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) |
| Qué tipo es | De **similitud de frases**: recibe una frase y devuelve 768 números. No conversa ni escribe |
| Idiomas | 50, con el español |
| Costo | Gratis (licencia Apache 2.0). Pesa 1,1 GB, se baja una vez y corre en su computadora |

**1 · Traer el modelo.** `sentence_transformers` es la librería que baja y usa este tipo de modelos.
""")
py("""
from sentence_transformers import SentenceTransformer

modelo = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",   # el nombre del modelo, tal como está en su página
)
""")
md("""
**2 · 🔍 Seis frases fáciles.** Antes de ver el resultado, piense: ¿cuáles deberían quedar juntas?

- `modelo.encode(textos)` convierte cada texto en su lista de números.
- `modelo.similarity(a, b)` compara esas listas con el coseno de §2.3: cerca de **1**, casi lo mismo;
  cerca de **0**, nada que ver.
""")
py("""
frases = ["El perro duerme", "El gato duerme",
          "La cama es cómoda", "El sofá es cómodo",
          "El rey gobierna", "La reina gobierna"]

numeros = modelo.encode(frases)                     # 6 frases → 6 listas de 768 números
print("Los 5 primeros números de la primera frase:", numeros[0][:5])

parecido = modelo.similarity(numeros, numeros)      # todas contra todas
tabla = pd.DataFrame(
    parecido.numpy(),                               # los resultados, como tabla de números
    index=frases,                                   # el nombre de cada fila
    columns=frases,                                 # el nombre de cada columna
)
tabla.style.format("{:.2f}").background_gradient(cmap="Greens")   # 2 decimales; más verde = más parecido

# Se forman tres grupos: animales, muebles y realeza. Nadie se los dijo: el modelo lo aprendió leyendo.
# La diagonal es 1: cada frase comparada consigo misma
""")
md("**3 · Ahora, con direcciones.** Los mismos dos pasos:")
py("""
direcciones = ["Frente al hospital", "Al lado de la clínica", "Frente al estadio"]

numeros = modelo.encode(direcciones)
parecido = modelo.similarity(numeros, numeros)
pd.DataFrame(parecido.numpy(), index=direcciones, columns=direcciones).round(2)

# hospital y clínica: 0,75 → casi lo mismo, aunque no comparten ninguna palabra útil
# hospital y estadio: 0,44 → las dos dicen "Frente al", pero son lugares distintos
""")

# ============================================================== §3
md("""
## 3. Pedirle a Claude que escriba bien una dirección

El modelo de §2.6 solo **compara**. Claude, en cambio, **escribe**: le damos una dirección desordenada y
nos la devuelve bien escrita.

**1 · Leer las claves.** Una clave es como una contraseña: le dice al servicio quién lo usa. Van en el
archivo `.env`, nunca en el código: `ANTHROPIC_API_KEY` para Claude y `GOOGLE_MAPS_API_KEY` para Google (§4.2).
""")
py("""
from dotenv import load_dotenv

load_dotenv(geoia.RAIZ / ".env")                    # la ruta del archivo .env, en la carpeta del curso. True = lo encontró
""")
md("""
**2 · Conectarse y pedir.** `ChatAnthropic` es la conexión con Claude:

- `model`: cuál Claude responde. Haiku es el más rápido y barato.
- `.invoke(texto)`: manda el pedido y espera la respuesta.
- `.text`: el texto de esa respuesta.
""")
py("""
from langchain_anthropic import ChatAnthropic

claude = ChatAnthropic(model="claude-haiku-5-5")
respuesta = claude.invoke("Escribe bien esta dirección de Quito, sin inventar nada. Responde solo la dirección: av amasonas y nnuu frnte al kisentro")
print(respuesta.text)
""", clave=True)

# ============================================================== §4
md("""
## 4. Geocodificar: de una dirección a un punto

**Geocodificar** es preguntarle a un servicio de mapas: «¿dónde queda esta dirección?». Usamos dos, Nominatim
y Google, con la misma librería:

> **GeoPy** es una librería de Python que se conecta con muchos servicios de mapas y los usa a todos de la
> misma forma. De ella ocupamos dos partes:
> - `geopy.geocoders`: los servicios. Adentro está uno por cada proveedor: `Nominatim`, `GoogleV3`…
> - `geopy.distance`: mide la distancia entre dos puntos.

**🔍 Cinco cajeros de nuestra base.** Ya sabemos dónde están: así podremos medir cuánto se equivoca cada servicio.
""")
py("""
cinco = validados.loc[
    [20098, 24637, 22140, 19175, 18857],            # cinco filas: cajeros en esquinas conocidas de Quito
    ["direccion", "geometry"],                      # dos columnas: la dirección y el punto real
]
cinco["buscar"] = cinco["direccion"] + ", Quito, Ecuador"   # sin la ciudad, buscaría en todo el mundo
cinco
""")
md("""
### 4.1 Nominatim: gratis y sin clave

Es el buscador de OpenStreetMap. Primero se crea la conexión, con dos argumentos:

- `user_agent`: el nombre con que nos presentamos. Es obligatorio; puede ser cualquiera que identifique su proyecto.
- `timeout`: cuántos segundos esperamos la respuesta antes de rendirnos. Si no se dice, es 1, muy poco.

Después, `.geocode(direccion)` hace la pregunta y devuelve un **lugar**, que trae la dirección completa y las coordenadas.
""")
py("""
from geopy.geocoders import Nominatim

nominatim = Nominatim(user_agent="curso-geoanalitica", timeout=10)

lugar = nominatim.geocode("Av. Amazonas y Colón, Quito, Ecuador")
print(lugar.address)                                # la dirección completa: calle, barrio, ciudad, código postal y país
print(lugar.latitude)                               # la latitud
print(lugar.longitude)                              # la longitud
""")
md("""
**Las cinco direcciones.** Lo mismo, una por una, con un `for`.

**¿Por qué esperar un segundo?** Nominatim es gratis y lo usa todo el mundo. Para no saturar su servidor, su
regla es **máximo una pregunta por segundo**; a quien no la cumple, lo bloquea. `time.sleep(1)` detiene el
programa un segundo.
""")
py("""
import time                                         # para poder esperar

respuestas = []                                     # aquí guardamos cada respuesta
for direccion in cinco["buscar"]:                   # una dirección a la vez
    lugar = nominatim.geocode(direccion)            # preguntar
    respuestas.append(lugar)                        # guardar lo que respondió
    time.sleep(1)                                   # esperar 1 segundo antes de la siguiente

cinco["nominatim"] = respuestas                     # las cinco respuestas, como una columna nueva
cinco[["direccion", "nominatim"]]

# None = no la encontró. Nominatim casi nunca entiende «calle X y calle Y»
""")
md("""
### 4.2 Google: de pago, con clave

Se usa igual; solo cambia la conexión. `GoogleV3` pide un argumento:

- `api_key`: su clave. Se crea en [console.cloud.google.com](https://console.cloud.google.com) (*Geocoding API*)
  y se guarda en `.env`. `os.getenv("NOMBRE")` la lee de ahí, sin escribirla en el código.
""")
py("""
import os                                           # para leer la clave
from geopy.geocoders import GoogleV3

google = GoogleV3(api_key=os.getenv("GOOGLE_MAPS_API_KEY"))

lugar = google.geocode("Av. Amazonas y Colón, Quito, Ecuador")
print(lugar.address)                                # devuelve lo mismo que Nominatim: dirección y coordenadas
print(lugar.latitude)
print(lugar.longitude)
""", clave=True)
md("**Las mismas cinco.** Sin la espera: Google cobra por pregunta y aguanta muchas por segundo.")
py("""
respuestas = []
for direccion in cinco["buscar"]:
    lugar = google.geocode(direccion)
    respuestas.append(lugar)

cinco["google"] = respuestas
cinco[["direccion", "google"]]
""", clave=True)
md("""
### 4.3 ¿Quién ganó?

**1 · 🔍 Medir una.** `distance(punto_1, punto_2)` mide la distancia entre dos puntos y `.meters` la da en metros.
Cada punto va como **(latitud, longitud)**.
""")
py("""
from geopy.distance import distance

cajero = cinco.loc[22140, "geometry"]               # AV AMAZONAS Y COLÓN: el punto real, según la base
respuesta = cinco.loc[22140, "google"]              # lo que respondió Google

punto_real = (cajero.y, cajero.x)                   # y = latitud, x = longitud
punto_google = (respuesta.latitude, respuesta.longitude)
print("Google quedó a", round(distance(punto_real, punto_google).meters), "metros del cajero")
""", clave=True)
md("""
**2 · Medir las cinco.** Los mismos pasos, en una función que recibe dos cosas:

- `cajero`: el punto real.
- `respuesta`: lo que contestó el servicio. Si no encontró nada, no hay qué medir y queda vacío (`NaN`).
""")
py("""
def metros(cajero, respuesta):
    if respuesta is None:                           # no la encontró
        return np.nan                               # vacío
    punto_real = (cajero.y, cajero.x)
    punto_respuesta = (respuesta.latitude, respuesta.longitude)
    return round(distance(punto_real, punto_respuesta).meters)

for fila in cinco.index:                            # cada uno de los cinco cajeros
    cajero = cinco.loc[fila, "geometry"]
    cinco.loc[fila, "nominatim_m"] = metros(cajero, cinco.loc[fila, "nominatim"])
    cinco.loc[fila, "google_m"] = metros(cajero, cinco.loc[fila, "google"])

cinco["ganó"] = "Google"                            # empezamos con Google…
cinco.loc[cinco["nominatim_m"] < cinco["google_m"], "ganó"] = "Nominatim"   # …y cambiamos donde Nominatim quedó más cerca
cinco["por cuántos metros"] = cinco["nominatim_m"] - cinco["google_m"]

cinco[["direccion", "nominatim_m", "google_m", "ganó", "por cuántos metros"]]

# NaN = Nominatim no la encontró: Google gana sin rival y no hay diferencia que medir
""", clave=True)
md("**3 · El marcador:**")
py("""
pd.DataFrame({
    "encontradas": [cinco["nominatim_m"].count(), cinco["google_m"].count()],   # count: cuántas no están vacías
    "ganadas": [(cinco["ganó"] == "Nominatim").sum(), (cinco["ganó"] == "Google").sum()],
    "error típico (m)": [cinco["nominatim_m"].median(), cinco["google_m"].median()],   # median: el valor del medio
}, index=["Nominatim", "Google"])

# Google encontró las cinco y ganó las cinco. Nominatim encontró una.
# Ojo: son solo cinco, y en esquinas conocidas. Con otras, Google también se equivoca: siempre se mide
""", clave=True)
md("""
### 4.4 📦 Para muchas direcciones

`gt.geocodificar_google(direcciones)` es la función del curso: hace el `for` por usted y devuelve una tabla.
Recibe una lista de **hasta 20** direcciones, para no gastar de más.
""")
py("""
resultado = gt.geocodificar_google(cinco["buscar"])
resultado[["direccion", "direccion_encontrada", "latitud", "longitud"]]
""", clave=True)

# ============================================================== §5
md("""
## 5. El semáforo: ¿cuánto le creemos a cada punto?

**La pregunta:** ¿el punto cae en la provincia que dice el registro?

### 5.1 🔍 Cuatro cajeros

1. **Convertir las coordenadas en puntos** → `gpd.points_from_xy(longitud, latitud)`, en ese orden.
2. **Ver en qué provincia cae cada punto** → la unión espacial del módulo 02, `sjoin`.
""")
py("""
cuatro = cajeros.loc[
    [18752, 20169, 19518, 19119],                   # cuatro filas, una por cada caso
    ["nombre_cajero", "provincia_escrita", "latitud_leida", "longitud_leida"],
]

# 1 · De coordenadas a puntos
puntos = gpd.GeoDataFrame(
    cuatro,                                         # la tabla
    geometry=gpd.points_from_xy(cuatro["longitud_leida"], cuatro["latitud_leida"]),   # sus puntos
    crs=4326,                                       # en grados: latitud y longitud
)

# 2 · ¿En qué provincia cae cada uno?
provincias = gi.cargar_limites("provincias")[["provincia", "geometry"]]
donde_cae = puntos.sjoin(
    provincias,                                     # contra qué se compara
    how="left",                                     # conservar también los puntos que no caen en ninguna
    predicate="within",                             # la pregunta: ¿el punto está dentro?
)
donde_cae[["nombre_cajero", "provincia_escrita", "longitud_leida", "provincia"]]

# provincia_escrita = lo que dice el registro · provincia = donde cae el punto
# OF. URDESA 1        → coinciden: se le cree
# MALECON 3           → cae justo en la orilla del río, a menos de 1 m del borde
# PHARMACYS EL BOSQUE → a la longitud le falta el signo menos: cae en Asia
# AGENCIA LA LIBERTAD → dice Santa Elena y cae en Guayas
""")
md("""
### 5.2 📦 Todos los cajeros, con su color

`gt.validar_coordenadas(tabla)` hace esa pregunta en toda la base, corrige lo que se puede (el signo menos, el
punto decimal perdido, el punto bueno de otro mes) y agrega la columna `semaforo`.
""")
py("""
semaforo = gt.validar_coordenadas(cajeros)
semaforo.loc[cuatro.index, ["nombre_cajero", "semaforo"]]   # los mismos cuatro, con su color
""")
md("`gt.resumen_semaforo(tabla)` cuenta cuántos registros hay de cada color:")
py("""
gt.resumen_semaforo(semaforo)

# verde → se usa · amarillo y naranja → corregido, se usa con cuidado
# revisión → dos arreglos posibles: se mira a mano · rojo → no entra al análisis
""")
md("### 5.3 El mapa")
py("""
gt.mapa_semaforo(
    validados,                                      # los cajeros con su color
    "Guayas",                                       # la provincia. ✏️ En casa: cambie por la suya
    mes="2020-04-01",                               # un solo mes, para no repetir cajeros
)
""")

# ============================================================== §6 · Taller
md("""
## 6. 🧩 Taller (en casa): ¿cuánto le creemos a los cajeros de Guayas?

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

md("""
---
**Datos:** cajeros e incidentes modificados con un factor de simulación (**simulados**); capas:
INEC y SEMPLADES; Nominatim: © colaboradores de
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
