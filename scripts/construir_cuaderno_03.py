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
        py(solucion.strip() + f'\ngt.revisar("taller_{numero}", respuesta_{numero});')
    else:
        py(f"respuesta_{numero} = ...  # ✏️ su código aquí\n"
           f'gt.revisar("taller_{numero}", respuesta_{numero});')


# ============================================================== Portada
md("""
# Módulo 03 · Tratamiento de datos

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Este es el **cuaderno de práctica** del módulo 03. Va de la mano con la presentación: cada lámina
dice a qué sección venir (📓 **Cuaderno §N**). Las definiciones, los ejemplos y las fuentes están en
la presentación; aquí está el código.

### El hilo del cuaderno

En el módulo 02 usamos los datos ya arreglados. Hoy la pregunta es otra: **¿cuánto le creemos a cada
punto?** Trabajamos con los cajeros de 2020 y, al final, abrimos la caja negra de los incidentes.

| § | Paso | Qué deja listo | ✏️ Para practicar en casa |
| --- | --- | --- | --- |
| 0 | Preparar el entorno | Las librerías y los datos | — |
| 1 | **Diagnosticar**: cómo llega la base y qué tiene mal | Las cinco preguntas de calidad, con evidencia | ✏️ El diagnóstico de su provincia |
| 2 | **Estandarizar direcciones** con reglas | Una sola forma de escribir cada dirección y cuánto se parecen dos | ✏️ ¿Son la misma esquina? |
| 3 | Estandarizar con **IA** (opcional) | Reglas frente a Claude, medido | ✏️ Reglas contra IA con su dirección |
| 4 | **Geocodificar**: de dirección a punto | Catálogo local, Nominatim y Google (opcional) | ✏️ Su dirección con tres herramientas |
| 5 | **El semáforo**: cuánto le creemos a cada punto | Cada cajero con su color y su subcircuito | ✏️ El semáforo de su provincia |
| 6 | **Abrir la caja negra** del módulo 02 | Cómo se pasaron los nombres a códigos y cómo se repararon las coordenadas | ✏️ La caja negra en su parroquia |
| 7 | 🧩 **Taller**: ¿cuánto le creemos a los cajeros de Guayas? | Junta todo | 🧩 Con revisión automática |
| 8 | Comprobación | Lo hecho a mano da lo mismo que `geoia` | — |

### Cómo leer este cuaderno

- **Cada base, en cuatro pasos:** **① cómo viene** (tal cual), **② qué está mal** (lo vemos con
  números), **③ dónde se corrige** (qué tareas hace la función del curso, en palabras) y **④ el
  resultado**.
- **Primero se ve, después se usa:** los pasos cortos los escribimos en clase (funciones que terminan
  en `_clase`); después usamos la función del curso, que hace lo mismo con más cuidados. En §8 se
  comprueba que dan igual.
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
| `langchain-anthropic` | Conversar con Claude desde Python | `gt.estandarizar_direccion_ia(...)` la usa por dentro (§3, solo con clave) |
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
import re
import time
import unicodedata
import warnings

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from IPython.display import display
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import geoia
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tratamiento as gt

# 2 · Sin avisos técnicos y con números completos
warnings.filterwarnings("ignore")
pd.set_option("display.float_format", lambda x: f"{x:.6f}".rstrip("0").rstrip("."))


# Ver el código de una función del curso, con colores
def ver_codigo(funcion):
    import inspect
    from IPython.display import Markdown
    salto = chr(10)
    return Markdown("```python" + salto + inspect.getsource(funcion) + salto + "```")


# 4 · Los cajeros no son públicos: sin Data Points no se puede seguir
if not (go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
print("Listo: datos del curso encontrados.")
""")

# ============================================================== §1
md("""
## 1. Diagnosticar: cómo llega la base y qué tiene mal

### 1.1 ① Cómo viene

`Cajeros_2020.xlsx`, de la carpeta Data Points: un registro por cajero y por mes. Se lee **todo como
texto** (`dtype=str`) para ver los errores tal como vienen, sin que pandas los "arregle" a su manera:
""")
py("""
crudo = pd.read_excel(go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx", dtype=str)
print(crudo.shape[0], "registros ·", crudo.shape[1], "columnas")
crudo.head()
""")
md("""
### 1.2 ② Qué está mal: las cinco preguntas, con evidencia

Las cinco preguntas de la presentación (completitud, validez, unicidad, consistencia y exactitud),
una por una, mirando la base.

**Validez: coordenadas que no son números.** Espacios invisibles (`\\xa0`), comas y el texto
"NO DEFINIDO" (que además es un problema de **completitud**). Intentamos pasar cada latitud a número;
las que no se dejan, con sus formas más repetidas:
""")
py("""
latitud = crudo["Latitud"]
no_numericas = latitud[pd.to_numeric(latitud, errors="coerce").isna()]
print("Latitudes que no son número:", len(no_numericas))
no_numericas.value_counts().head(8)
""")
md("""
**Convertir sin adivinar (versión de clase).** Queremos pasar la latitud de texto a número **sin
inventar nada**:

1. Trae espacios, también el invisible (`\\xa0`) → se quitan.
2. Trae coma al final o coma decimal → la final se quita y la decimal pasa a punto.
3. Dice "NO DEFINIDO" o está vacía → queda vacía.
4. Sigue sin ser número → queda vacía.

Después contamos cuántas quedaron sin número y cuántas son "enormes": una latitud del Ecuador nunca
pasa de 5; si pasa de 1 000, perdió el punto decimal.
""")
py("""
def convertir_coordenada_clase(serie):
    texto = serie.astype("string")
    texto = texto.str.replace("\\xa0", "", regex=False).str.replace(r"\\s+", "", regex=True)   # 1
    texto = texto.str.replace(r",+$", "", regex=True).str.replace(",", ".", regex=False)       # 2
    texto = texto.mask(texto.str.upper().isin(["NODEFINIDO", ""]))                             # 3
    return pd.to_numeric(texto, errors="coerce")                                               # 4

leida = convertir_coordenada_clase(crudo["Latitud"])
print("Después de convertir quedan sin número:", leida.isna().sum())
print("Y hay latitudes 'enormes' (perdieron el punto decimal):", (leida.abs() > 1000).sum())
""")
md("""
**Consistencia: nombres que deberían ser iguales.** La misma institución escrita de varias formas
(con y sin tilde, con y sin "S.A."). Se unifican con **una tabla visible**
(`gt.REEMPLAZOS_INSTITUCION`) y se informa cuántos registros cambió cada reemplazo. Cargamos la base
ya ordenada (todavía sin el semáforo de §5) y miramos el reporte:
""")
py("""
cajeros = gt.cargar_cajeros(validados=False)
_, reporte = gt.unificar_instituciones(crudo.rename(columns={"Institución": "institucion_escrita"}))
print(crudo["Institución"].nunique(), "formas escritas →", cajeros["institucion"].nunique(),
      "instituciones")
reporte.head(8)
""")
md("""
**Consistencia: provincia y ciudad que no cuadran.** La ciudad se cruza con la tabla oficial de
cantones y parroquias del INEC, **por código DPA**. Fíjese en La Concordia: la base la declara en
Santo Domingo, pero es un cantón de Esmeraldas (`08`).
""")
py("""
gt.revisar_provincia_ciudad(cajeros).head(10)      # una fila por combinación que no cuadra
""")
md("""
**Unicidad: duplicados que no son error.** El mismo cajero aparece **cada mes** y no se borra (sirve
para heredar coordenadas en §5). Lo que importa es la clave: *institución + nombre* se repite dentro
de un mismo mes; *institución + número de cajero*, no.

1. **Repetidos con la clave institución + nombre**, dentro del mismo mes.
2. **Repetidos con la clave institución + número.**
3. **En cuántos meses aparece cada cajero**, y cuántos cajeros hay de cada caso.
""")
py("""
por_nombre = cajeros.duplicated(["institucion", "nombre_cajero", "mes"], keep=False).sum()   # 1
por_numero = cajeros.duplicated(["id_cajero", "mes"]).sum()                                  # 2
meses_por_cajero = cajeros.groupby("id_cajero")["mes"].nunique().value_counts().sort_index()   # 3
print("Repetidos con la clave institución + nombre:", por_nombre)
print("Repetidos con la clave institución + número:", por_numero)
meses_por_cajero.rename("cajeros").rename_axis("meses en la base").to_frame()
""")
md("Y las fechas, como **fechas**: así un filtro por mes no depende de cómo se escribió el texto.")
py("""
primer_bimestre = cajeros[cajeros["mes"] < "2020-03-01"]
print(len(primer_bimestre), "registros de enero y febrero")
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

**En su país:** cambie la tabla de reemplazos por sus nombres y la tabla oficial por la división
administrativa de su país (con sus códigos).

> 🔎 **Ver la función:** escriba `ver_codigo(gt.cargar_cajeros)` en una celda nueva.

### 1.4 ④ El resultado: las cinco preguntas, de una vez

`gt.diagnosticar_calidad` **solo cuenta**: no modifica la base. Así queda el diagnóstico de los
cajeros leídos:
""")
py("""
diagnostico = gt.diagnosticar_calidad(cajeros)
diagnostico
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
mi_provincia = cajeros[cajeros["codigo_provincia"] == gi._resolver_provincia(PROVINCIA)]
print(len(mi_provincia), "registros en", PROVINCIA)
display(gt.diagnosticar_calidad(mi_provincia))
registros_con_problema(mi_provincia, DIMENSION)
""", ayuda=("registros_con_problema: una condición por dimensión", """
def registros_con_problema(tabla, dimension):
    \"\"\"Hasta cinco registros con el problema de la dimensión elegida, con sus columnas principales.\"\"\"
    problemas = {
        "completitud": tabla["latitud_original"].str.upper().eq("NO DEFINIDO"),
        "validez": tabla["latitud_leida"].isna() | (tabla["latitud_leida"].abs() > 1000),
        "unicidad": tabla.duplicated(["institucion", "nombre_cajero", "mes"], keep=False),
        "consistencia": tabla["consistencia"] != "ok",
    }
    return tabla.loc[problemas[dimension], ["institucion", "ciudad_escrita", "nombre_cajero",
                                            "latitud_original", "longitud_original"]].head()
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
def limpiar_direccion_clase(texto):
    texto = str(texto).upper()                                                        # 1
    texto = "".join(c for c in unicodedata.normalize("NFD", texto)                    # 2
                    if unicodedata.category(c) != "Mn" or c == "\\u0303")
    texto = unicodedata.normalize("NFC", texto)
    texto = re.sub(r"\\bS\\s*/\\s*N\\b", " ", texto)                                    # 3
    texto = re.sub(r"[.,;:#\\-/()\\"'`]", " ", texto)                                  # 4
    return re.sub(r"\\s+", " ", texto).strip()                                        # 5

for ejemplo in ["Av. Amazonas N36-152 y NNUU, s/n", "Av. Rumiñahui s/n, sector El Inca",
                "amazonas  y naciones unidas"]:
    print(f"{ejemplo!r:40} → {limpiar_direccion_clase(ejemplo)!r}")
""")
md("""
### 2.2 Pasos 2 y 3: quitar palabras vacías y partir en palabras

Una lista de palabras vacías (`datos/publicos/StopWords`) más una corta propia. Se sacan de la lista
las palabras con dígitos, para **no borrar números de casa**.
""")
py("""
vacias = gt.palabras_vacias()
print(len(vacias), "palabras vacías; algunas:", sorted(vacias)[:12])

def palabras_clase(texto):
    \"\"\"Las palabras útiles de una dirección: limpia, parte en palabras y quita las vacías (versión de clase).\"\"\"
    return [p for p in limpiar_direccion_clase(texto).split() if p not in vacias]

palabras_clase("Av. Amazonas N36-152 y Naciones Unidas, sector Iñaquito")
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
a = "Av. Amazonas y Naciones Unidas"
b = "AMAZONAS N36 Y NNUU"
documentos = [" ".join(palabras_clase(a)), " ".join(palabras_clase(b))]          # 1
vectorizador = CountVectorizer(analyzer=str.split, lowercase=False)              # 2
conteos = vectorizador.fit_transform(documentos)
display(pd.DataFrame(conteos.toarray(), columns=vectorizador.get_feature_names_out(),
                     index=["a", "b"]))
print("Similitud:", round(cosine_similarity(conteos)[0, 1], 3))                  # 3
""")
md("### 2.4 La escala de aprobación (el límite cuenta para el nivel de arriba)")
py("""
def clasificar_clase(valor):
    \"\"\"Pasa una similitud (0 a 1) a una decisión, con la escala de la presentación (versión de clase).\"\"\"
    for limite, decision in [(0.50, "aprueba"), (0.40, "semi aprueba"), (0.30, "revisar"),
                             (0.20, "existen problemas")]:
        if valor >= limite:                      # decide el primer límite que alcanza
            return decision
    return "problemas"

[(v, clasificar_clase(v)) for v in (0.50, 0.45, 0.30, 0.25, 0.20, 0.10)]
""")
md("""
### 2.5 ③ y ④ Con la función del curso: comparar solo dentro del mismo subcircuito

`gt.estandarizar_direcciones` hace estas tareas:

1. **Limpia** cada dirección (paso 1) y **quita** las palabras vacías (pasos 2 y 3).
2. **Agrupa** por subcircuito: la Av. Amazonas de Quito no es la de Lago Agrio.
3. **Busca**, para cada cajero, la dirección más parecida de **otro** cajero de su grupo (paso 4).
4. **Decide** con la escala: aprueba, semi aprueba, revisar…

Para cada cajero de abril (ya con semáforo y subcircuito, §5): cuántos hay en cada decisión y seis
pares de la mitad de la tabla, donde ya hay de todo tipo:
""")
ver_funcion("gt.estandarizar_direcciones")
py("""
validados = gt.cargar_cajeros()
abril = validados[validados["mes"] == "2020-04-01"]
pares = gt.estandarizar_direcciones(abril)
print(pares["decision"].value_counts())
pares.sort_values("similitud", ascending=False).iloc[200:206]
""")
md("""
Otra base, las agencias de la competencia, trae una columna ya "limpia" (`dir_clean`), hecha con otra
herramienta. Compare "BOLÍVAR" en las columnas: esa limpieza borró la letra con tilde; la nuestra la
conserva.
""")
py("""
agencias = pd.read_excel(go.CARPETA_DATA_POINTS / "Agencias_competencia.xlsx", dtype=str)
comparacion = agencias[["dir_man_dep", "dir_clean"]].head(5).copy()
comparacion["limpia_en_python"] = comparacion["dir_man_dep"].map(gt.limpiar_direccion)
comparacion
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
DIRECCION_1 = "Av. 10 de Agosto y Cuero y Caicedo, esquina"
DIRECCION_2 = "10 DE AGOSTO N24-55 Y CUERO Y CAICEDO"
SUBCIRCUITO = "MARISCAL"            # parte del nombre del subcircuito

# --- de aquí para abajo no hace falta cambiar nada ---
similitud = gt.similitud_direcciones(DIRECCION_1, DIRECCION_2)
print(gt.palabras_direccion(DIRECCION_1), "\\n", gt.palabras_direccion(DIRECCION_2))
print(f"Similitud: {similitud:.2f} → {gt.clasificar_similitud(similitud)}")

zona = abril[abril["nombre_subcircuito"].str.contains(SUBCIRCUITO, case=False, na=False)]
gt.estandarizar_direcciones(zona)[["direccion_limpia", "par_mas_parecido", "similitud",
                                    "decision"]].sort_values("similitud", ascending=False).head(10)
""")

# ============================================================== §3
md("""
## 3. Estandarizar direcciones con IA (opcional)

Las reglas resuelven lo previsible; las referencias ("frente al estadio", "la casa del portón verde")
no. Para comparar con justicia hace falta una muestra **con la respuesta conocida**.

### 3.1 Una muestra con la respuesta conocida

Direcciones **simuladas** a partir de cruces reales de calles de Quito (OpenStreetMap),
"desordenadas" como las escribiría una persona. Como sabemos la respuesta, podemos **medir**.
""")
py("""
muestra = gt.muestra_direcciones(30)
muestra[["direccion_desordenada", "calle_principal", "numero", "interseccion", "referencia",
         "canton"]].head(8)
""")
md("### 3.2 Primero, las reglas\n\n`gt.separar_campos` parte cada dirección en calle, número, intersección, referencia y cantón, solo con reglas:")
py("""
reglas = pd.DataFrame([gt.separar_campos(t) for t in muestra["direccion_desordenada"]])
reglas[["calle_principal", "numero", "interseccion", "referencia", "canton"]].head(8)
""")
md("""
### 3.3 Después, la IA (solo si hay clave)

Se valida en Python: si la respuesta trae una palabra que no está en el texto original, la dirección
queda **para revisión**. Sin clave en `.env`, esta parte se salta con un aviso.
""")
py("""
if gt.hay_clave_ia():
    print(gt.estandarizar_direccion_ia(muestra["direccion_desordenada"].iloc[0]))
else:
    print("ℹ️ Sin clave de Claude (.env): se salta la IA. Todo lo demás funciona igual.")
""")
md("### 3.4 Medir, no creer: ¿cuánto acierta cada método?\n\nEl porcentaje de campos bien separados por las reglas y, con clave, por la IA:")
py("""
aciertos = gt.comparar_metodos(muestra)
print("Segundos por método:", aciertos.attrs["segundos"])
aciertos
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
DIRECCION = "Av. Shyris esq. Naciones Unidas, frente al estadio, Quito"

# --- de aquí para abajo no hace falta cambiar nada ---
lado_a_lado = {"reglas": gt.separar_campos(DIRECCION)}
if gt.hay_clave_ia():
    lado_a_lado["IA"] = gt.estandarizar_direccion_ia(DIRECCION)
else:
    print("ℹ️ Sin clave de Claude: solo reglas.")
pd.DataFrame(lado_a_lado).loc[["calle_principal", "numero", "interseccion", "referencia",
                               "canton", "estado"]]
""")

# ============================================================== §4
md("""
## 4. Geocodificar: de dirección a punto

Con la dirección limpia, el paso siguiente es ponerla en el mapa. Tres herramientas, de la más
controlada a la más potente.

### 4.1 El catálogo local: los cajeros de calidad alta

`gt.geocodificar` hace estas tareas:

1. **Arma** un catálogo con las direcciones de los cajeros en verde (punto confiable).
2. **Busca** la dirección más parecida **del mismo cantón** (la similitud de §2).
3. **Decide:** si la similitud llega a 0,50, usa ese punto; si no, **"sin resultado"** con el
   motivo. Nunca el centro del cantón.
""")
ver_funcion("gt.geocodificar")
py("""
catalogo = gt.catalogo_geocodificacion(validados)
print(len(catalogo), "direcciones con punto confiable en el catálogo")
gt.geocodificar(["Av. 10 de Agosto y Cuero y Caicedo", "Amazonas y Naciones Unidas",
                 "la casa de mi tía"], "Quito", catalogo=catalogo)[
    ["direccion", "resultado", "similitud", "direccion_encontrada", "motivo"]]
""")
md("""
### 4.2 Nominatim, el geocodificador de OpenStreetMap (resultados guardados)

Se consultó una sola vez (15 cruces, una consulta por segundo, como pide su política) y se guardó,
para que en clase no haga falta internet. Primero se pidió el **cruce**; después, **solo la calle**.
""")
md("Cuántos encontró y cuántos no, en cada intento:")
py("""
nominatim = gt.geocodificar_nominatim()
nominatim.groupby("intento")["resultado"].value_counts().unstack(fill_value=0)
""")
md("Con **solo la calle**: qué encontró y a cuántos metros quedó de la esquina real.")
py("""
nominatim[nominatim["intento"] == "solo la calle"][
    ["direccion", "direccion_encontrada", "distancia_al_real_m"]].sort_values("distancia_al_real_m")
""")
md("En el mapa: el cruce real (verde) y lo que respondió Nominatim (rojo).")
py("""
encontrados = nominatim[nominatim["intento"] == "solo la calle"].copy()
reales = muestra.head(len(encontrados)).set_geometry("punto_real")
mapa = reales.explore(color="#1a9850", marker_kwds={"radius": 7}, tiles="OpenStreetMap",
                      tooltip=["consulta"], name="cruce real")
encontrados.explore(m=mapa, color="#d73027", marker_kwds={"radius": 5},
                    tooltip=["direccion", "distancia_al_real_m"], name="Nominatim")
""")
md("""
### 4.3 Google, con su propia clave (opcional)

Para ver el beneficio de un servicio pagado: los **mismos 15 cruces**, ahora con la API de
geocodificación de Google. Necesita una clave propia en el archivo `.env`, en la variable
`GOOGLE_MAPS_API_KEY`. Google da **10 000 consultas gratis al mes**, y esta celda usa 15. Sin clave,
la celda se salta con un aviso. Los resultados solo se muestran; no se guardan, como piden los
términos de Google.

**Cómo lo hacemos:**

1. **Leemos la clave** del archivo `.env`. Si no hay, avisamos y seguimos.
2. **Preguntamos a Google** por cada uno de los 15 cruces, prefiriendo resultados del Ecuador.
3. **Medimos en metros** cuánto quedó cada respuesta del cruce real.
4. **Comparamos** la mediana de Google con la de Nominatim (solo la calle).
""")
oculto("Google con su clave: 15 cruces y su distancia al real", """
import os

from dotenv import load_dotenv

# ── 1. La clave, del archivo .env ──
load_dotenv(geoia.RAIZ / ".env")
clave_google = os.getenv("GOOGLE_MAPS_API_KEY")
if not clave_google:
    print("ℹ️ Sin GOOGLE_MAPS_API_KEY en .env: se salta Google. Todo lo demás funciona igual.")
else:
    from geopy.geocoders import GoogleV3

    # ── 2 y 3. Cada cruce a Google, y su distancia al real en metros ──
    google = GoogleV3(api_key=clave_google, timeout=10)
    cruces = muestra.head(15)
    filas = []
    for consulta, real in zip(cruces["consulta"], cruces["punto_real"]):
        lugar = google.geocode(consulta, region="ec")
        if lugar is None:
            filas.append({"consulta": consulta, "distancia_al_real_m": None})
            continue
        par = gpd.GeoSeries([real, shapely.Point(lugar.longitude, lugar.latitude)], crs=4326).to_crs(32717)
        filas.append({"consulta": consulta, "distancia_al_real_m": round(par.iloc[0].distance(par.iloc[1]))})
    # ── 4. Google frente a Nominatim ──
    resultado_google = pd.DataFrame(filas)
    mediana_nominatim = encontrados["distancia_al_real_m"].median()
    print(f"Google encontró {resultado_google['distancia_al_real_m'].notna().sum()} de 15 cruces · "
          f"mediana {resultado_google['distancia_al_real_m'].median():.0f} m "
          f"(Nominatim, solo la calle: {mediana_nominatim:.0f} m)")
    display(resultado_google)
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
DIRECCION = "Av. 9 de Octubre y Malecón"
CANTON = "Guayaquil"            # el nombre del cantón

# --- de aquí para abajo no hace falta cambiar nada ---
comparar_tres_herramientas(DIRECCION, CANTON)
""", ayuda=("comparar_tres_herramientas: catálogo local, Nominatim y Google", """
def comparar_tres_herramientas(DIRECCION, CANTON):
    \"\"\"Busca la dirección con las tres herramientas, mide la distancia entre ellas y las pone en un mapa.\"\"\"
    import os

    from dotenv import load_dotenv
    from geopy.geocoders import GoogleV3, Nominatim

    load_dotenv(geoia.RAIZ / ".env")
    texto = f"{DIRECCION}, {CANTON}, Ecuador"
    puntos = []

    # ── 1. Catálogo local: los cajeros en verde ──
    del_catalogo = gt.geocodificar(DIRECCION, CANTON, catalogo=catalogo).iloc[0]
    if del_catalogo["resultado"] == "encontrado":
        puntos.append({"herramienta": "catálogo local", "encontro": del_catalogo["direccion_encontrada"],
                       "geometry": del_catalogo.geometry})
    else:
        print("Catálogo local: sin resultado ·", del_catalogo["motivo"])

    # ── 2. Nominatim en vivo; si no entiende la esquina, solo la primera calle (1 consulta por segundo) ──
    try:
        nominatim_vivo = Nominatim(user_agent="curso-geoanalitica", timeout=10)
        lugar = nominatim_vivo.geocode(texto, country_codes="ec")
        if lugar is None and re.search(r"\\s+(y|esq\\.?|esquina)\\s+", DIRECCION, flags=re.I):
            solo_calle = re.split(r"\\s+(?:y|esq\\.?|esquina)\\s+", DIRECCION, flags=re.I)[0]
            print(f"Nominatim no entiende la esquina: se busca solo «{solo_calle}» (un punto cualquiera de la calle).")
            time.sleep(1)
            lugar = nominatim_vivo.geocode(f"{solo_calle}, {CANTON}, Ecuador", country_codes="ec")
        if lugar:
            puntos.append({"herramienta": "Nominatim", "encontro": lugar.address,
                           "geometry": shapely.Point(lugar.longitude, lugar.latitude)})
        else:
            print("Nominatim: sin resultado")
    except Exception as error:
        print("Nominatim no respondió (¿sin internet?):", type(error).__name__)

    # ── 3. Google, solo con clave ──
    clave_google = os.getenv("GOOGLE_MAPS_API_KEY")
    if clave_google:
        lugar = GoogleV3(api_key=clave_google, timeout=10).geocode(texto, region="ec")
        if lugar:
            puntos.append({"herramienta": "Google", "encontro": lugar.address,
                           "geometry": shapely.Point(lugar.longitude, lugar.latitude)})
        else:
            print("Google: sin resultado")
    else:
        print("ℹ️ Sin GOOGLE_MAPS_API_KEY en .env: se salta Google.")

    # ── 4. Distancia entre cada par de herramientas, la tabla y el mapa ──
    if puntos:
        resultados = gpd.GeoDataFrame(puntos, crs=4326)
        en_metros = resultados.to_crs(32717).geometry
        for i in range(len(resultados)):
            for j in range(i + 1, len(resultados)):
                print(f"Distancia {resultados['herramienta'][i]} ↔ {resultados['herramienta'][j]}: "
                      f"{en_metros.iloc[i].distance(en_metros.iloc[j]):,.0f} m".replace(",", " "))
        display(resultados.drop(columns="geometry"))
        display(resultados.explore(column="herramienta",
                                   cmap=["#1a9850", "#d73027", "#2c5d8a"][:len(resultados)],
                                   marker_kwds={"radius": 9}, tiles="OpenStreetMap",
                                   tooltip=["herramienta", "encontro"]))
"""))

# ============================================================== §5
md("""
## 5. El semáforo: cuánto le creemos a cada punto

**② Qué está mal:** después de convertir, quedan coordenadas que caen fuera del país, fuera de su
provincia o sin punto decimal. Los peldaños de la escalera de la presentación, en código.

### 5.1 Peldaño 1: ¿en Ecuador continental y en su provincia? Todos a la vez

1. **¿En el rango continental?** Latitud y longitud entre los límites del continente.
2. **A cada cajero, el polígono de la provincia que declara**, buscado por código.
3. **Todos los puntos de una vez.**
4. **¿Cada punto está en su polígono?** Todos a la vez, sin bucles.
""")
py("""
print(gt.RANGO_CONTINENTAL)
lat, lon = cajeros["latitud_leida"], cajeros["longitud_leida"]
en_rango = lat.between(-5.016, 1.682) & lon.between(-81.084, -75.187)                 # 1
provincias = go._poligonos_provincias()
poligono_declarado = provincias.reindex(cajeros["codigo_provincia"]).to_numpy()       # 2
puntos = shapely.points(lon.to_numpy(), lat.to_numpy())                               # 3
en_su_provincia = shapely.contains(poligono_declarado, puntos)                        # 4
print(f"En rango: {en_rango.mean():.1%} · en su provincia declarada: {en_su_provincia.mean():.1%}")
""")
md("### 5.2 Peldaño 2: heredar de otro mes con la mediana, no con el promedio\n\nTres meses bien y uno muy mal: el promedio se va hacia el valor malo; la mediana (el del medio), no.")
py("""
coordenadas = pd.Series([-0.2001, -0.2003, -0.2002, -2.19])   # tres meses bien y uno muy mal
print("Promedio:", round(coordenadas.mean(), 4), " · Mediana:", round(coordenadas.median(), 4))
""")
md("""
### 5.3 Peldaño 3: distancia al borde, en metros

`shapely` mide en el plano: antes de medir se pasa a EPSG:32717.

1. **Los que están en el país, pero no en su provincia.**
2. **A metros:** sus puntos y el polígono de la provincia que declara cada uno.
3. **La distancia** de cada punto a su provincia.
4. **Cuántos caen en cada tramo** de distancia (100, 150, 200 m…).
""")
py("""
afuera = cajeros[(en_rango & ~en_su_provincia).to_numpy()].copy()                         # 1
puntos_m = gpd.GeoSeries(gpd.points_from_xy(afuera["longitud_leida"], afuera["latitud_leida"]),
                         crs=4326).to_crs(32717).to_numpy()                               # 2
provincias_m = gpd.GeoSeries(provincias, crs=4326).to_crs(32717)
bordes_m = provincias_m.reindex(afuera["codigo_provincia"]).to_numpy()
afuera["distancia_m"] = shapely.distance(bordes_m, puntos_m)                              # 3
print(len(afuera), "puntos dentro del país pero fuera de su provincia declarada")
pd.cut(afuera["distancia_m"], [0, 100, 150, 200, 1_000, 10_000, np.inf]).value_counts().sort_index()   # 4
""")
md("""
### 5.4 Peldaño 4: todas las versiones a la vez

Una latitud que perdió el punto decimal puede leerse de varias formas; se generan todas de una vez.
La regla de la longitud (−7X / −8X) **no sirve para Galápagos**.
""")
py("""
gt.corregir_latitud(["-1226826", "-0.87346"])          # cada fila: sus versiones posibles
""")
py("""
gt.corregir_longitud(["-7.989504", "78.492602", "-90.31"])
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
inicio = time.perf_counter()
semaforo = gt.validar_coordenadas(cajeros)
print(f"{len(semaforo)} puntos validados en {time.perf_counter() - inicio:.1f} s")
gt.resumen_semaforo(semaforo)
""")
md("El detalle: qué peldaño le dio su color a cada punto.")
py("""
semaforo["calidad"].value_counts()
""")
md("Dos ejemplos de cada peldaño:")
py("""
columnas = ["provincia_escrita", "latitud_original", "longitud_original", "calidad",
            "version_elegida", "distancia_borde_m", "nota"]
pd.concat([semaforo[semaforo["calidad"] == c].head(2) for c in
           ["baja", "media (herencia)", "media (distancia 100)", "ambigua", "sin corregir"]]
          )[columnas]
""")
md("### 5.6 Imputar al centroide: con marca, y fuera del análisis de puntos\n\nCon `imputar=True`, los que no se pudieron reparar van al centroide, marcados como *imputada*. `gt.puntos_para_analisis` deja solo los que se pueden usar: los imputados nunca entran.")
py("""
con_imputados = gt.validar_coordenadas(cajeros, imputar=True)
print("Imputados:", (con_imputados["calidad"] == "imputada").sum(),
      "· entran al análisis de puntos:", (gt.puntos_para_analisis(con_imputados)["calidad"]
                                          == "imputada").sum())
""")
md("""
### 5.7 Asignar el subcircuito con una sola unión espacial

La misma unión espacial del módulo 02 (§4.2): a cada punto confiable, el subcircuito donde **cae**.
""")
ver_funcion("gt.asignar_subcircuito")
py("""
validados = gt.asignar_subcircuito(semaforo)
confiables = gt.puntos_para_analisis(validados)
print(f"{confiables['codigo_subcircuito'].notna().mean():.1%} de los puntos confiables tienen subcircuito")
""")
md("### 5.8 ④ El resultado: el semáforo en el mapa, Guayas en abril")
py("""
gt.mapa_semaforo(validados, "Guayas", mes="2020-04-01")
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
display(gt.resumen_semaforo(validados, PROVINCIA, INSTITUCION))
gt.mapa_semaforo(validados, PROVINCIA, INSTITUCION, MES)
""")

# ============================================================== §6
md("""
## 6. Abrir la caja negra del módulo 02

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

El reporte, con los datos tal como vienen (el Excel leído con las tildes reparadas, todavía sin
códigos), una fila por nivel:
""")
ver_funcion("go.homologar_pertenencia")
py("""
tabla_leida = go._leer_delitos_ecu()
_, reporte = go.homologar_pertenencia(tabla_leida)
pd.DataFrame(reporte).T[["total", "sin_codigo", "sin_dato", "porcentaje_con_codigo"]]
""")
md("Los nombres de parroquia que **no** cruzaron con la tabla del INEC, y cuántos incidentes tienen:")
py("""
pd.Series(reporte["parroquias"]["no_cruzaron"], name="incidentes").to_frame()
""")
md("""
**En su país:** cambie la tabla de parroquias del INEC por la división administrativa oficial de su
país. Lo importante es que los dos lados se normalicen igual y que cada nivel se busque dentro del
nivel de arriba.

### 6.2 Reparar coordenadas: `go.reparar_coordenadas`

Es el **peldaño 4** del semáforo (§5.4), con menos cuidados: para cada coordenada se probó dividir
entre 1, 10, 100… (20 versiones) y se quedó con la **primera** longitud dentro del país y la
**primera** latitud que cae en la provincia declarada.

`gt.explicar_reparacion()` repite la misma reparación, paso a paso, y guarda el divisor que se usó en
cada coordenada:
""")
ver_funcion("go.reparar_coordenadas", "gt.explicar_reparacion")
py("""
caja = gt.explicar_reparacion()
print(f"Reparadas: {(caja['estado_coordenadas'] == 'reparada').mean():.2%} "
      "(el mismo resultado del módulo 02)")
caja[["provincia", "latitud_original", "longitud_original", "divisor_longitud",
      "divisor_latitud", "versiones_en_provincia", "latitud", "longitud"]].head()
""")
md("¿Entre cuánto se dividió? Cada divisor es un \"tipo\" de error de digitación:")
py("""
caja["divisor_latitud"].value_counts().head(6).rename("incidentes").to_frame()
""")
md("""
¿Pudo equivocarse? La caja negra tomó la primera versión **sin avisar**. El semáforo, en cambio,
avisa cuando hay **más de una** versión en la provincia:
""")
py("""
ambiguos = caja[caja["seria_ambiguo"]]
print(len(ambiguos), "incidentes reparados tenían más de una versión en su provincia")
ambiguos["provincia"].value_counts().head()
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
incidentes = go.cargar_incidentes()
quito = incidentes[incidentes["codigo_canton"] == "1701"]
sin_sub = quito["codigo_subcircuito"].isna()
motivo = np.where(quito["subcircuito"].str.upper().eq("S/D"), "S/D en la base", "nombre que no cruza")   # 1
pd.Series(motivo[sin_sub.to_numpy()]).value_counts().rename("incidentes de Quito").to_frame()
""")
oculto("los subcircuitos de Quito y los incidentes sin subcircuito con punto reparado", """
distritos_quito = [f"17D0{i}" for i in range(1, 10)]
subcircuitos_quito = go.cargar_subcircuitos().query("codigo_distrito in @distritos_quito")
sin_dato = quito[sin_sub & (quito["estado_coordenadas"] == "reparada")]
""")
py("""
recuperados = gpd.sjoin(sin_dato[["delito", "geometry"]],
                        subcircuitos_quito[["codigo_subcircuito", "subcircuito", "geometry"]],
                        predicate="within")                                                  # 2
print(f"De {len(sin_dato)} incidentes sin subcircuito, {len(recuperados)} caen dentro de uno.")
recuperados["subcircuito"].value_counts().head()
""")
md("""
### 6.4 Las parroquias donde la pertenencia y la ubicación no coinciden

En el módulo 02 (§4.2) vimos que los dos coropléticos se parecen. Aquí miramos solo las parroquias
donde **no** coinciden (de la mayor diferencia a la menor): ahí están los puntos mal reparados o los
nombres mal escritos.
""")
py("""
conteos = go.comparar_conteos("1701")
conteos["diferencia"] = conteos["por_ubicacion"] - conteos["por_pertenencia"]
print(f"Parroquias de Quito donde los dos conteos coinciden: {conteos.attrs['porcentaje_coinciden']} %")
conteos[~conteos["coinciden"]].sort_values("diferencia", key=abs, ascending=False).head(8)
""")
manos_a_la_obra("la caja negra en su parroquia", """
**Objetivo:** ver qué divisores se usaron para reparar los incidentes de una parroquia de Quito y si
los puntos caen dentro de la parroquia que declaran.

**Paso a paso**

1. Ejecute la celda tal como está: parroquia Iñaquito.
2. Cambie `PARROQUIA` por otra de Quito, **en mayúsculas y con Ñ si la lleva**: `"CHILLOGALLO"`,
   `"COTOCOLLAO"` o `"LA MAGDALENA"`.
3. En el mapa, cada color es un divisor. Haga clic en un punto para ver el delito y su divisor.

**Qué debería ver:** una tabla con cuántos incidentes usó cada divisor y un mapa de la parroquia con
hasta 2 000 puntos.

**Para pensar:** ¿hay puntos fuera del borde azul? Esos son incidentes cuya ubicación no coincide con
la parroquia que declaran.

**Si sale vacío:** revise la ortografía; los nombres van como en la base, en mayúsculas.
""", """
# ✏️ Cambie los valores en MAYÚSCULAS
PARROQUIA = "IÑAQUITO"   # por ejemplo "CHILLOGALLO", "COTOCOLLAO", "LA MAGDALENA"

# --- de aquí para abajo no hace falta cambiar nada ---
# 1 · Cuántos incidentes usó cada divisor · 2 · el mapa de la parroquia con sus puntos
zona = caja[caja["parroquia"].str.upper().eq(PARROQUIA) & caja["latitud"].notna()]
display(zona["divisor_latitud"].value_counts().rename("incidentes").to_frame())
mapa_de_divisores(zona)
""", ayuda=("mapa_de_divisores: el borde de la parroquia y los puntos por divisor", """
def mapa_de_divisores(zona):
    \"\"\"El borde de la parroquia en azul y encima hasta 2 000 puntos, un color por divisor.\"\"\"
    puntos = gpd.GeoDataFrame(zona, geometry=gpd.points_from_xy(zona["longitud"], zona["latitud"]),
                              crs=4326)
    limite = gi.cargar_limites("parroquias").query("codigo_parroquia in @zona.codigo_parroquia")
    mapa = limite.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05}, tiles="OpenStreetMap")
    return puntos.head(2000).explore(m=mapa, column="divisor_latitud", categorical=True,
                                     marker_kwds={"radius": 3}, tooltip=["delito", "divisor_latitud"])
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
guayas_crudo = cajeros[cajeros["codigo_provincia"] == "09"]
diagnostico_guayas = gt.diagnosticar_calidad(guayas_crudo).set_index("dimension")
respuesta_1 = diagnostico_guayas.loc["validez", "registros"]
""")
pregunta_taller(2, "¿Cuántos cajeros de Guayas quedan en **verde** en **abril de 2020**?", """
Filtre `validados` por provincia y por `mes == "2020-04-01"` (así cada cajero cuenta una sola vez).
Guárdelo como `guayas_abril` y cuente los `semaforo == "verde"`.
""", """
guayas_abril = validados[(validados["codigo_provincia"] == "09")
                         & (validados["mes"] == "2020-04-01")]
respuesta_2 = (guayas_abril["semaforo"] == "verde").sum()
""")
pregunta_taller(3, """
Con **todos los meses**, ¿qué **porcentaje** de los registros de Guayas queda en amarillo **o**
naranja? (Use dos decimales.)
""", """
`gt.resumen_semaforo(validados, "Guayas")` da el porcentaje de cada color. Sume dos de ellos.
""", """
resumen = gt.resumen_semaforo(validados, "Guayas").set_index("semaforo")
respuesta_3 = resumen.loc["amarillo", "porcentaje"] + resumen.loc["naranja", "porcentaje"]
""")
pregunta_taller(4, "¿Qué **institución** tiene más registros en **rojo** en Guayas?", """
Filtre los rojos de Guayas y use `value_counts()` sobre `institucion`, luego `idxmax()`.
""", """
guayas = validados[validados["codigo_provincia"] == "09"]
respuesta_4 = guayas.loc[guayas["semaforo"] == "rojo", "institucion"].value_counts().idxmax()
""")
pregunta_taller(5, """
En abril, ¿cuántos cajeros de Guayas tienen un par **"aprueba"** dentro de su subcircuito (una
dirección muy parecida de **otro** cajero)?
""", """
`gt.estandarizar_direcciones(guayas_abril)` agrega la columna `decision`. Cuente los "aprueba".
""", """
pares_guayas = gt.estandarizar_direcciones(guayas_abril)
respuesta_5 = (pares_guayas["decision"] == "aprueba").sum()
""")
md("""
#### Pregunta 6: el mapa que lo cuenta

Haga el mapa del semáforo de Guayas en abril y mire dónde están los naranjas y los rojos. Escriba
debajo, en una frase, qué le diría al equipo de datos de la institución con más rojos. Esta pregunta
no se revisa sola: se comenta en la próxima clase. Recuerde que la base está **modificada con un
factor de simulación**: se evalúa el método, no a ninguna institución.
""")
if SOLUCIONES:
    py('gt.mapa_semaforo(validados, "Guayas", mes="2020-04-01")')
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
direcciones = ["Av. Amazonas N36-152 y NNUU, s/n", "Rumiñahui S/N", "amazonas  y colón"]
comprobaciones = {
    "convertir coordenadas": np.array_equal(
        convertir_coordenada_clase(crudo["Latitud"]).to_numpy(dtype=float),
        gt.convertir_coordenada(crudo["Latitud"]).to_numpy(dtype=float), equal_nan=True),
    "limpiar direcciones": [limpiar_direccion_clase(d) for d in direcciones]
        == [gt.limpiar_direccion(d) for d in direcciones],
    "palabras útiles": palabras_clase(direcciones[0]) == gt.palabras_direccion(direcciones[0]),
    "escala de similitud": [clasificar_clase(v) for v in (0.5, 0.45, 0.3, 0.25, 0.2, 0.1)]
        == gt.clasificar_similitud([0.5, 0.45, 0.3, 0.25, 0.2, 0.1]).tolist(),
    "punto en su provincia": (en_su_provincia & en_rango.to_numpy()).sum()
        == (semaforo["paso"] == 2).sum(),
}
for nombre, igual in comprobaciones.items():
    assert igual, nombre
    print(f"✔ {nombre}: igual a la versión oficial")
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
