"""Genera notebooks/03_tratamiento.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_03.py .
    python scripts/construir_cuaderno_03.py . soluciones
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


def saber_mas(texto):
    md(f"<details>\n<summary><b>Para saber más</b> (notas para el expositor)</summary>\n\n"
       f"{texto.strip()}\n\n</details>")


def manos_a_la_obra(titulo, consigna, codigo):
    md(f"### ✏️ Manos a la obra: {titulo}\n\n{consigna.strip()}\n\n"
       "Cambie los valores en MAYÚSCULAS de la primera parte de la celda y vuelva a ejecutarla.")
    py(codigo)


def pregunta_taller(numero, enunciado, pista, solucion):
    md(f"#### Pregunta {numero}\n\n{enunciado.strip()}\n\n"
       f"<details><summary>Pista</summary>\n\n{pista.strip()}\n\n</details>")
    if SOLUCIONES:
        py(solucion.strip() + f'\ngt.revisar("taller_{numero}", respuesta_{numero});')
    else:
        py(f"respuesta_{numero} = ...  # ✏️ su código aquí\n"
           f'gt.revisar("taller_{numero}", respuesta_{numero});')


def agente(pregunta, codigo):
    md(f"### ¿Cómo se lo pedirás al agente?\n\nEn el módulo 05 bastará con escribir: "
       f"*«{pregunta}»*. El agente elige la herramienta y sus parámetros; esto es lo que hará:")
    py(codigo)


# ============================================================== Portada
md("""
# Módulo 03 · Tratamiento de datos

**GeoIA con Python** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

> "Los datos reales llegan como la ropa del fin de semana: arrugados, mezclados y con una media
> sin pareja."

Antes de analizar, se revisa. Al terminar este módulo, cada punto del mapa dirá **de dónde salió
y cuánto se le puede creer**: el *semáforo de calidad*.

### Contenido
16. Diagnóstico de calidad: antes de analizar, revisar
17. Estandarizar direcciones con reglas
18. Estandarizar direcciones con IA (opcional)
19. Geocodificación y semáforo de calidad de coordenadas
- Puente con el módulo 02: abrir la caja negra
- Taller final
20. Del material en R al módulo 3, y comprobación con `geoia`

> La base de cajeros (`Cajeros_2020.xlsx`, enero a abril de 2020) y la de incidentes vienen del
> curso anterior, **modificadas por el autor**: se rotulan *simulado (modificado por el autor)*.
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
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tratamiento as gt

warnings.filterwarnings("ignore")
if not (go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx").exists():
    raise SystemExit("Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
                     "datos/publicos/Data Points/")
print("Listo: datos del curso encontrados.")
""")

# ============================================================== §16
md("""
## 16. Diagnóstico de calidad: antes de analizar, revisar

Cinco preguntas bastan:

| Pregunta | Nombre técnico | Ejemplo en los cajeros |
| --- | --- | --- |
| ¿Falta información? | **Completitud** | Cajeros con "NO DEFINIDO" en vez de coordenadas |
| ¿El dato tiene un formato posible? | **Validez** | Latitud con coma, con espacios invisibles o sin punto decimal |
| ¿Hay registros repetidos? | **Unicidad** | El mismo cajero cada mes; dos cajeros con el mismo nombre |
| ¿Los datos se contradicen? | **Consistencia** | Una ciudad registrada en la provincia equivocada |
| ¿El dato coincide con la realidad? | **Exactitud** | Un cajero de Manta que cae en el mar |

> **Gancho:** "Un cajero en medio del Pacífico no es un error de datos: es un banco muy optimista."
""")
md("Así llega la base. Se lee **todo como texto**, para ver los errores tal como vienen:")
py("""
crudo = pd.read_excel(go.CARPETA_DATA_POINTS / "Cajeros_2020.xlsx", dtype=str)
print(crudo.shape)
crudo.head()
""")
md("""
En Python el diagnóstico inicial cabe en pocas líneas. Fíjese en las coordenadas que **no son
números**: hay espacios invisibles (`\\xa0`), comas y el texto "NO DEFINIDO".
""")
py("""
latitud = crudo["Latitud"]
no_numericas = latitud[pd.to_numeric(latitud, errors="coerce").isna()]
print("Latitudes que no son número:", len(no_numericas))
no_numericas.value_counts().head(8)
""")
md("""
### Convertir sin adivinar

Primero se quitan los espacios (también el invisible), la coma final y la coma decimal. Lo que
siga sin ser número se marca como vacío: **no se inventa nada**.
""")
py("""
def convertir_coordenada_clase(serie):
    texto = serie.astype("string")
    texto = texto.str.replace("\\xa0", "", regex=False).str.replace(r"\\s+", "", regex=True)
    texto = texto.str.replace(r",+$", "", regex=True).str.replace(",", ".", regex=False)
    texto = texto.mask(texto.str.upper().isin(["NODEFINIDO", ""]))
    return pd.to_numeric(texto, errors="coerce")

leida = convertir_coordenada_clase(crudo["Latitud"])
print("Después de convertir quedan sin número:", leida.isna().sum())
print("Y hay latitudes 'enormes' (perdieron el punto decimal):", (leida.abs() > 1000).sum())
""")
md("""
### Nombres que deberían ser iguales

La institución está escrita de varias formas ("BANCO DEL PACÍFICO" y "BANCO DEL PACIFICO",
"CACEZCH" y "CACECH"). Se unifica con **una tabla visible**, no a mano fila por fila, y se informa
cuántos registros cambió cada reemplazo:
""")
py("""
cajeros = gt.cargar_cajeros(validados=False)
_, reporte = gt.unificar_instituciones(crudo.rename(columns={"Institución": "institucion_escrita"}))
print(crudo["Institución"].nunique(), "formas escritas →", cajeros["institucion"].nunique(),
      "instituciones")
reporte.head(8)
""")
md("""
### Provincia y ciudad que no cuadran

El script 3.2 corregía siete casos **a mano**… y en el último escribió **"EMESRALDAS"**. Un error
tipográfico dentro de una corrección crea un error nuevo. La versión robusta es cruzar la ciudad
con la **tabla oficial de cantones y parroquias del INEC**, por código DPA:
""")
py("""
gt.revisar_provincia_ciudad(cajeros).head(10)
""")
md("""
La Concordia aparece declarada en Santo Domingo, pero en la tabla oficial del INEC (2012) es un
cantón de **Esmeraldas (08)**: el mismo caso que el script quiso corregir a mano.
""")
md("""
### Duplicados que no son error

El mismo cajero aparece **cada mes**: eso no se borra, porque después sirve para corregir
coordenadas (sección 19). Pero cuidado con la clave: el script en R identificaba al cajero por
*institución + nombre*, y ese par **se repite dentro de un mismo mes**. La clave buena es
*institución + número de cajero*.
""")
py("""
por_nombre = cajeros.duplicated(["institucion", "nombre_cajero", "mes"], keep=False).sum()
por_numero = cajeros.duplicated(["id_cajero", "mes"]).sum()
meses_por_cajero = cajeros.groupby("id_cajero")["mes"].nunique().value_counts().sort_index()
print("Repetidos con la clave institución + nombre:", por_nombre)
print("Repetidos con la clave institución + número:", por_numero)
meses_por_cajero.rename("cajeros").rename_axis("meses en la base").to_frame()
""")
md("**Fechas como fechas, no como texto.** El script filtraba los meses convirtiendo la fecha a texto; aquí se compara con fechas:")
py("""
primer_bimestre = cajeros[cajeros["mes"] < "2020-03-01"]
print(len(primer_bimestre), "registros de enero y febrero")
""")
md("### Las cinco preguntas, de una vez")
py("""
diagnostico = gt.diagnosticar_calidad(cajeros)
diagnostico
""")
saber_mas("""
- **Las cinco dimensiones** son las clásicas de calidad de datos del marco **DAMA** (completitud,
  validez, unicidad, consistencia, exactitud). Conviene nombrarlas así porque el público las va a
  reencontrar en cualquier empresa.
- `diagnosticar_calidad` **no modifica** la base: solo cuenta. Corregir es otro paso.
- **Unificación:** el script 3.2 usaba `fct_recode`; en Python es un diccionario con `.replace()`
  (`gt.REEMPLAZOS_INSTITUCION`). Para detectar variantes automáticamente sirve la similitud de
  texto de la sección 17.
- **Consistencia:** `gt.resolver_pertenencia` busca la ciudad entre los cantones y parroquias de
  su provincia; si es un **cantón** de otra provincia, corrige por código y lo avisa. Las
  ciudades que no son cantón ni parroquia del INEC 2012 (Pascuales, Montañita…) quedan como
  "ciudad sin cruzar": se informan, no se inventan.
- **Fechas:** `pd.to_datetime` y comparaciones de fechas, nunca texto.
""")
manos_a_la_obra("el diagnóstico de su provincia", """
Elija una provincia y una dimensión. ¿Qué tan limpia viene la base allí? ¿Cómo se ven los
registros con problemas?
""", """
PROVINCIA = "Manabí"      # ✏️ nombre o código
DIMENSION = "validez"     # ✏️ "completitud", "validez", "unicidad", "consistencia"

codigo = gi._resolver_provincia(PROVINCIA)
mi_provincia = cajeros[cajeros["codigo_provincia"] == codigo]
print(len(mi_provincia), "registros en", PROVINCIA)
display(gt.diagnosticar_calidad(mi_provincia))

problemas = {
    "completitud": mi_provincia["latitud_original"].str.upper().eq("NO DEFINIDO"),
    "validez": mi_provincia["latitud_leida"].isna() | (mi_provincia["latitud_leida"].abs() > 1000),
    "unicidad": mi_provincia.duplicated(["institucion", "nombre_cajero", "mes"], keep=False),
    "consistencia": mi_provincia["consistencia"] != "ok",
}
mi_provincia.loc[problemas[DIMENSION], ["institucion", "ciudad_escrita", "nombre_cajero",
                                        "latitud_original", "longitud_original"]].head()
""")

# ============================================================== §17
md("""
## 17. Estandarizar direcciones con reglas

En Ecuador una misma esquina se escribe de mil formas: "Av. Amazonas y Naciones Unidas",
"AMAZONAS N36 Y NNUU", "amazonas s/n, frente al CC". Para una computadora son tres lugares
distintos. **Estandarizar** es llevarlas a una misma forma, en cuatro pasos:

1. **Limpiar el formato:** mayúsculas, quitar tildes, espacios dobles, signos sueltos, "S/N".
2. **Quitar palabras vacías:** las que no ayudan a ubicar ("de", "la", "sector", "frente").
3. **Partir en palabras:** "AMAZONAS NACIONES UNIDAS" → [AMAZONAS, NACIONES, UNIDAS].
4. **Comparar:** medir cuánto se parecen dos direcciones contando palabras en común.

> **Gancho:** "En Quito nadie da direcciones: da referencias. *Donde era el Supermaxi viejo, dos
> cuadras arriba, la casa del portón verde.* Y luego queremos que la computadora lo entienda."
""")
md("### Paso 1: limpiar el formato (conservando la Ñ)")
py("""
def limpiar_direccion_clase(texto):
    texto = str(texto).upper()
    texto = "".join(c for c in unicodedata.normalize("NFD", texto)
                    if unicodedata.category(c) != "Mn" or c == "\\u0303")  # quita tildes, conserva la Ñ
    texto = unicodedata.normalize("NFC", texto)
    texto = re.sub(r"\\bS\\s*/\\s*N\\b", " ", texto)      # sin número
    texto = re.sub(r"[.,;:#\\-/()\\"'`]", " ", texto)    # signos sueltos
    return re.sub(r"\\s+", " ", texto).strip()          # espacios dobles

for ejemplo in ["Av. Amazonas N36-152 y NNUU, s/n", "Av. Rumiñahui s/n, sector El Inca",
                "amazonas  y naciones unidas"]:
    print(f"{ejemplo!r:40} → {limpiar_direccion_clase(ejemplo)!r}")
""")
md("""
### Pasos 2 y 3: quitar palabras vacías y partir en palabras

La lista del curso (`datos/publicos/StopWords`) más una lista corta propia ("SECTOR", "FRENTE",
"MZ", "AV"…). Se sacan de la lista las palabras con dígitos, para **no borrar números de casa**.
""")
py("""
vacias = gt.palabras_vacias()
print(len(vacias), "palabras vacías; algunas:", sorted(vacias)[:12])

def palabras_clase(texto):
    return [p for p in limpiar_direccion_clase(texto).split() if p not in vacias]

palabras_clase("Av. Amazonas N36-152 y Naciones Unidas, sector Iñaquito")
""")
md("""
### Paso 4: ¿cuánto se parecen? La similitud del coseno

Cada dirección se convierte en un **vector de conteos**: cuántas veces aparece cada palabra. La
similitud es el coseno del ángulo entre los dos vectores: **1 si son iguales, 0 si no comparten
nada**.
""")
py("""
a = "Av. Amazonas y Naciones Unidas"
b = "AMAZONAS N36 Y NNUU"
documentos = [" ".join(palabras_clase(a)), " ".join(palabras_clase(b))]
vectorizador = CountVectorizer(analyzer=str.split, lowercase=False)
conteos = vectorizador.fit_transform(documentos)
display(pd.DataFrame(conteos.toarray(), columns=vectorizador.get_feature_names_out(),
                     index=["a", "b"]))
print("Similitud:", round(cosine_similarity(conteos)[0, 1], 3))
""")
md("""
### La escala de aprobación del script 3.3

| Similitud | Decisión |
| --- | --- |
| 0,50 o más | Aprueba |
| 0,40 a 0,49 | Semi aprueba |
| 0,30 a 0,39 | Revisar |
| 0,20 a 0,29 | Existen problemas |
| Menos de 0,20 | Problemas |

El límite se incluye en el nivel de arriba: 0,20 es "existen problemas".
""")
py("""
def clasificar_clase(valor):
    for limite, decision in [(0.50, "aprueba"), (0.40, "semi aprueba"), (0.30, "revisar"),
                             (0.20, "existen problemas")]:
        if valor >= limite:
            return decision
    return "problemas"

[(v, clasificar_clase(v)) for v in (0.50, 0.45, 0.30, 0.25, 0.20, 0.10)]
""")
md("""
### Comparar solo dentro de la misma zona

El script 3.3 compara direcciones **solo dentro del mismo subcircuito**: reduce comparaciones y
evita que "AV. AMAZONAS" de Quito se confunda con la de Lago Agrio. Para cada cajero buscamos la
dirección más parecida de **otro** cajero de su subcircuito:
""")
py("""
validados = gt.cargar_cajeros()            # con semáforo y subcircuito (sección 19)
abril = validados[validados["mes"] == "2020-04-01"]
pares = gt.estandarizar_direcciones(abril)
print(pares["decision"].value_counts())
pares.sort_values("similitud", ascending=False).iloc[200:206]
""")
md("""
Con similitud 1 hay **dos cajeros distintos en la misma dirección** (dos instituciones en el mismo
centro comercial, por ejemplo). Con similitud baja, la dirección es única en su subcircuito… o
está escrita de una forma que nadie más usa.

Así lo hacía R: la base de agencias trae su `dir_clean`, la dirección ya limpiada con el script 3.1.
""")
py("""
agencias = pd.read_excel(go.CARPETA_DATA_POINTS / "Agencias_competencia.xlsx", dtype=str)
comparacion = agencias[["dir_man_dep", "dir_clean"]].head(5).copy()
comparacion["limpia_en_python"] = comparacion["dir_man_dep"].map(gt.limpiar_direccion)
comparacion
""")
md("""
Fíjese en `dir_clean`: "BOLÍVAR" quedó como "BOLVAR". El script de R borró la letra con tilde en
lugar de quitarle solo la tilde. En Python, "BOLIVAR".
""")
saber_mas("""
- **La medida del script 3.3** es la similitud del coseno sobre conteos de palabras
  (`pairwise_similarity` de `widyr`). En Python: `CountVectorizer` y `cosine_similarity` de
  scikit-learn, que ya está en la constitución. Alternativa más tolerante a errores de tipeo:
  `rapidfuzz` (librería nueva; se descartó).
- **Palabras vacías:** el script juntaba tres listas (`CustomStopWords.xlsx`, `tm` y Snowball)
  más una propia ("hipotecaria", "sector", "mz"…) y sacaba los dígitos de la lista.
- **La Ñ importa:** para comparar da igual, pero para mostrar no.
- **Correcciones al script 3.3 (errores que conviene no repetir):**
  - las líneas 145 y 146 aplican `chartr` dos veces sobre la dirección original; la segunda pisa
    a la primera y las tildes ÁÉÍÓÚ nunca se quitan;
  - dentro de los bucles quedaron valores fijos de prueba (`i = 122`, `j = 1`, `k = 2`, `w = 1`):
    se compara siempre el mismo par;
  - `for(j in 2:nrow(...)-1)` se lee `(2:n) - 1`, no `2:(n-1)`;
  - `which(valor < 0.30, valor >= 0.20)` no combina las dos condiciones: "existen problemas" sale
    mal.
- **Fuente:** *Text Mining with R* (Silge y Robinson), capítulo de palabras vacías y similitud.
""")
manos_a_la_obra("¿cuánto se parecen estas dos direcciones?", """
Escriba dos formas de la misma esquina y mire la similitud. Luego elija un subcircuito y vea qué
cajeros tienen direcciones casi iguales.
""", """
DIRECCION_1 = "Av. 10 de Agosto y Cuero y Caicedo, esquina"   # ✏️
DIRECCION_2 = "10 DE AGOSTO N24-55 Y CUERO Y CAICEDO"          # ✏️
SUBCIRCUITO = "MARISCAL"                                       # ✏️ parte del nombre del subcircuito

similitud = gt.similitud_direcciones(DIRECCION_1, DIRECCION_2)
print(gt.palabras_direccion(DIRECCION_1), "\\n", gt.palabras_direccion(DIRECCION_2))
print(f"Similitud: {similitud:.2f} → {gt.clasificar_similitud(similitud)}")

zona = abril[abril["nombre_subcircuito"].str.contains(SUBCIRCUITO, case=False, na=False)]
gt.estandarizar_direcciones(zona)[["direccion_limpia", "par_mas_parecido", "similitud",
                                    "decision"]].sort_values("similitud", ascending=False).head(10)
""")

# ============================================================== §18
md("""
## 18. Estandarizar direcciones con IA (opcional)

Las reglas funcionan con lo previsible. Pero "donde era el Supermaxi viejo" o "esquina con…" no
los arregla ninguna expresión regular. Ahí entra un modelo de lenguaje: se le da la dirección
desordenada y se le pide que la devuelva **en partes**:

| Campo | Ejemplo de salida |
| --- | --- |
| Calle principal | Av. Amazonas |
| Número | N36-152 |
| Intersección | Naciones Unidas |
| Referencia | Frente al centro comercial |
| Cantón | Quito |

Lo importante es el orden: **primero reglas, después IA**, y solo para lo que las reglas no
resolvieron. Es más barato, más rápido y más fácil de revisar.

> **Gancho:** "La IA es como ese pana que sabe llegar a todos lados en Quito: increíble, pero de
> vez en cuando te jura que la calle existe… y no existe. Por eso se le revisa."
""")
md("""
### Una muestra con la respuesta conocida

Para **medir** (no creer) hace falta saber la respuesta correcta. Por eso usamos direcciones
**simuladas**: se parte de cruces reales de calles de Quito (OpenStreetMap) y se "desordenan"
como las escribiría una persona.
""")
py("""
muestra = gt.muestra_direcciones(30)
muestra[["direccion_desordenada", "calle_principal", "numero", "interseccion", "referencia",
         "canton"]].head(8)
""")
md("### Primero, las reglas")
py("""
reglas = pd.DataFrame([gt.separar_campos(t) for t in muestra["direccion_desordenada"]])
reglas[["calle_principal", "numero", "interseccion", "referencia", "canton"]].head(8)
""")
md("""
### Después, la IA (solo si hay clave)

Se le pide al modelo un **formato cerrado** (campos con nombre) y se valida en Python antes de
aceptar la respuesta: cada palabra de cada campo tiene que estar en el texto original. Si el
modelo "completa" un número o una intersección que suena lógica pero no está escrita, la
dirección queda **para revisión** y no se rellena.

Sin clave configurada, esta parte se salta con un aviso y todo lo demás funciona.
""")
py("""
if gt.hay_clave_ia():
    print(gt.estandarizar_direccion_ia(muestra["direccion_desordenada"].iloc[0]))
else:
    print("ℹ️ Sin clave de Claude (.env): se salta la IA. Todo lo demás funciona igual.")
""")
md("### Medir, no creer: ¿cuánto acierta cada método?")
py("""
aciertos = gt.comparar_metodos(muestra)
print("Segundos por método:", aciertos.attrs["segundos"])
aciertos
""")
md("""
Las reglas aciertan casi siempre el número y el cantón, pero se pierden con "esq.",
"intersección con" o una referencia sin palabra clave ("casa del portón verde"). Ahí es donde la
IA aporta, **siempre revisada**.
""")
saber_mas("""
- **Salida con estructura fija:** `with_structured_output` y un modelo de pydantic con los cinco
  campos. Se valida en Python antes de aceptar la respuesta.
- **No inventar:** la instrucción dice que deje vacío lo que no está en el texto. El riesgo típico
  es que "complete" un número o una intersección que suena lógica.
- **Proveedor:** Claude, con el modelo de `MODELO_ESPECIALISTA` en `.env` (regla 17). El insumo
  mencionaba OpenAI; la constitución v4 lo quitó.
- **Costo y tiempo:** 30 direcciones, menos de 2 minutos (regla 16).
- **Conexión con el producto:** la misma función será la herramienta "estandariza esta
  dirección" del agente (módulo 05).
""")
manos_a_la_obra("reglas contra IA con su propia dirección", """
Escriba una dirección como la diría alguien en la calle. ¿Qué separa bien cada método?
""", """
DIRECCION = "Av. Shyris esq. Naciones Unidas, frente al estadio, Quito"   # ✏️

lado_a_lado = {"reglas": gt.separar_campos(DIRECCION)}
if gt.hay_clave_ia():
    lado_a_lado["IA"] = gt.estandarizar_direccion_ia(DIRECCION)
else:
    print("ℹ️ Sin clave de Claude: solo reglas.")
pd.DataFrame(lado_a_lado).loc[["calle_principal", "numero", "interseccion", "referencia",
                               "canton", "estado"]]
""")

# ============================================================== §19a
md("""
## 19. Geocodificación y validación de coordenadas

**Geocodificar** es convertir una dirección en un punto del mapa: de "Av. Amazonas y Naciones
Unidas, Quito" a (−78,48; −0,18). Es lo que hace Google Maps cada vez que escribimos a dónde vamos.

| Opción | Ventaja | Problema |
| --- | --- | --- |
| **Google** (script 3.1) | Preciso | De pago, pide clave y sus términos limitan guardar los resultados |
| **Nominatim** (OpenStreetMap) | Gratis | Máximo **una consulta por segundo**; no es para cargas masivas |
| **Catálogo local** | Sin internet, siempre igual | Solo conoce lo que ya tenemos |

El curso usa el **catálogo local** en el cuaderno, el tablero y el agente, y una **demo corta**
con Nominatim. Google queda descartado, y la clave que estaba escrita en el script 3.1 **nunca se
copia**: cualquier clave va en `.env`.
""")
md("""
### El catálogo local: los cajeros de calidad alta

Cada cajero "verde" tiene una dirección y un punto confiable. Para geocodificar una dirección se
busca la más parecida **del mismo cantón**; si la similitud llega a 0,50 ("aprueba"), se usa ese
punto. Si no, **"sin resultado"**: nunca se pone en el centro del cantón.
""")
py("""
catalogo = gt.catalogo_geocodificacion(validados)
print(len(catalogo), "direcciones con punto confiable en el catálogo")
gt.geocodificar(["Av. 10 de Agosto y Cuero y Caicedo", "Amazonas y Naciones Unidas",
                 "la casa de mi tía"], "Quito", catalogo=catalogo)[
    ["direccion", "resultado", "similitud", "direccion_encontrada", "motivo"]]
""")
md("""
### La demo con Nominatim

El autor consultó Nominatim **una sola vez** (15 cruces simulados, una consulta por segundo) y
guardó los resultados: en clase no hace falta internet. Primero se pidió el **cruce** ("calle X y
calle Y"); después, **solo la calle**.
""")
py("""
nominatim = gt.geocodificar_nominatim()
nominatim.groupby("intento")["resultado"].value_counts().unstack(fill_value=0)
""")
py("""
nominatim[nominatim["intento"] == "solo la calle"][
    ["direccion", "direccion_encontrada", "distancia_al_real_m"]].sort_values("distancia_al_real_m")
""")
md("""
**Nominatim no entiende los cruces.** Con solo la calle, la encuentra… pero devuelve **un punto
cualquiera de la calle**: la mediana queda a cientos de metros de la esquina real, y en avenidas
largas, a kilómetros. Moraleja: un geocodificador siempre responde algo; **hay que medir qué tan
lejos está**.
""")
py("""
encontrados = nominatim[nominatim["intento"] == "solo la calle"].copy()
reales = muestra.head(len(encontrados)).set_geometry("punto_real")
mapa = reales.explore(color="#1a9850", marker_kwds={"radius": 7}, tiles="OpenStreetMap",
                      tooltip=["consulta"], name="cruce real")
encontrados.explore(m=mapa, color="#d73027", marker_kwds={"radius": 5},
                    tooltip=["direccion", "distancia_al_real_m"], name="Nominatim")
""")
saber_mas("""
- **Política de Nominatim:** máximo 1 consulta por segundo, un nombre de cliente que identifique
  la aplicación (aquí, genérico: `curso-geoia-python`), y nada de cargas masivas. Por eso: 20
  direcciones como máximo y resultados guardados en `datos/publicos/Nominatim/`.
- **Google:** pago, clave y términos que limitan guardar resultados y mostrarlos en mapas que no
  sean de Google. Las columnas `lon` y `lat` de `Agencias_competencia.xlsx` salieron de Google:
  no se usan como verdad.
- **Catálogo:** es el mismo que usarán el tablero y el agente; no depende de internet.
""")
manos_a_la_obra("geocodifique su dirección", """
Escriba una dirección y su cantón. Si el catálogo la encuentra, se dibuja el punto y el cajero
del que salió.
""", """
DIRECCION = "Av. 9 de Octubre y Malecón"   # ✏️
CANTON = "Guayaquil"                       # ✏️ nombre o código de 4 dígitos

resultado = gt.geocodificar(DIRECCION, CANTON, catalogo=catalogo)
display(resultado[["resultado", "similitud", "direccion_encontrada", "motivo"]])
if resultado["resultado"].iloc[0] == "encontrado":
    display(resultado.explore(color="#1a9850", marker_kwds={"radius": 8}, tiles="OpenStreetMap",
                              tooltip=["direccion", "direccion_encontrada", "similitud"]))
""")

# ============================================================== §19b
md("""
## 19 (continuación). El semáforo de calidad de coordenadas

Tener coordenadas no significa tener **buenas** coordenadas. Cada punto pasa por filtros, en
orden, y recibe una etiqueta según cómo se ganó su lugar en el mapa:

1. **¿Está dentro de Ecuador continental?** Si cae en el mar o en Perú, sigue al paso 3.
2. **¿Cae en la provincia que dice el registro?** Si sí: calidad **alta**.
3. **¿El mismo cajero tiene un punto bueno en otro mes?** Se usa la mediana: **media por herencia**.
4. **¿Queda a menos de 100, 150 o 200 m del borde de su provincia?** Probablemente es el borde mal
   dibujado: **media por distancia**.
5. **¿Se arregla moviendo el punto decimal o poniendo el signo menos?** Se prueban todas las
   versiones a la vez: calidad **baja**. Si dos versiones igual de sencillas caen en la provincia,
   el punto es **ambiguo** y va a revisión.
6. **Nada funcionó:** queda **sin corregir** y no entra al análisis.

| Semáforo | Calidad | ¿Se usa? |
| --- | --- | --- |
| 🟢 Verde | Alta | Sí, en todo |
| 🟡 Amarillo | Media (herencia o distancia) | Sí, avisando |
| 🟠 Naranja | Baja (corregida por formato) | Con cuidado |
| 🟣 Revisión | Ambigua | No, hasta revisarla a mano |
| 🔴 Rojo | Sin corregir | No |

> **Gancho:** "Las coordenadas son como los chismes: hay que preguntar de dónde salieron antes de
> creerlas."
""")
md("""
### Pasos 1 y 2: el rango y la provincia, para todos a la vez

El rango de Ecuador continental de los scripts: latitud de −5,016 a 1,682 y longitud de −81,084 a
−75,187. **Galápagos queda fuera a propósito**. El script recorría provincia por provincia; aquí
es una sola operación: cada punto contra el polígono de **su** provincia declarada.
""")
py("""
print(gt.RANGO_CONTINENTAL)
lat, lon = cajeros["latitud_leida"], cajeros["longitud_leida"]
en_rango = lat.between(-5.016, 1.682) & lon.between(-81.084, -75.187)

provincias = go._poligonos_provincias()                          # código → polígono
poligono_declarado = provincias.reindex(cajeros["codigo_provincia"]).to_numpy()
puntos = shapely.points(lon.to_numpy(), lat.to_numpy())
en_su_provincia = shapely.contains(poligono_declarado, puntos)   # todos a la vez, sin bucles
print(f"En rango: {en_rango.mean():.1%} · en su provincia declarada: {en_su_provincia.mean():.1%}")
""")
md("""
### Paso 3: herencia entre meses, con la **mediana**

Si el mismo cajero tiene puntos buenos en otros meses, se hereda uno. El script **promediaba**;
la mediana es mejor porque no se mueve con un punto raro:
""")
py("""
coordenadas = pd.Series([-0.2001, -0.2003, -0.2002, -2.19])   # tres meses bien y uno muy mal
print("Promedio:", round(coordenadas.mean(), 4), " · Mediana:", round(coordenadas.median(), 4))
""")
md("""
### Paso 4: distancia al borde, **en metros**

En R, `sf` medía en metros porque usa geometría esférica con coordenadas en grados. En Python,
`shapely` mide en el plano: **hay que pasar a EPSG:32717** antes de medir. Un punto a 120 m de su
provincia probablemente está bien: el borde del mapa es el que no es tan preciso.
""")
py("""
afuera = cajeros[(en_rango & ~en_su_provincia).to_numpy()].copy()
puntos_m = gpd.GeoSeries(gpd.points_from_xy(afuera["longitud_leida"], afuera["latitud_leida"]),
                         crs=4326).to_crs(32717).to_numpy()
provincias_m = gpd.GeoSeries(provincias, crs=4326).to_crs(32717)
bordes_m = provincias_m.reindex(afuera["codigo_provincia"]).to_numpy()
afuera["distancia_m"] = shapely.distance(bordes_m, puntos_m)       # en metros
print(len(afuera), "puntos dentro del país pero fuera de su provincia declarada")
pd.cut(afuera["distancia_m"], [0, 100, 150, 200, 1_000, 10_000, np.inf]).value_counts().sort_index()
""")
md("""
### Paso 5: todas las versiones a la vez

Una latitud que perdió el punto decimal (`-1226826`) puede leerse de varias formas. El script 3.2
probaba **diez versiones en diez bloques repetidos**; aquí se generan todas de una vez:
""")
py("""
gt.corregir_latitud(["-1226826", "-0.87346"])
""")
md("""
Con la longitud, la regla del script es: quitar signos y puntos, poner el punto después de los
dos primeros dígitos y agregar el signo menos. Funciona porque toda la longitud continental
empieza con −7X o −8X. **No sirve para Galápagos** (−89 a −92): hay que decirlo.
""")
py("""
gt.corregir_longitud(["-7.989504", "78.492602", "-90.31"])
""")
md("""
Se prueban **todas las combinaciones** latitud × longitud y se queda la que cae en la provincia
declarada, prefiriendo la **corrección más pequeña** (primero cambiar un signo, después mover el
punto). Si dos versiones igual de sencillas caen en la provincia, no se elige en silencio: el
punto es **ambiguo**. Es lo que el script verificaba al final con su aviso *"PELIGRO: existen
cruces"*.
""")
md("### El semáforo completo")
py("""
inicio = time.perf_counter()
semaforo = gt.validar_coordenadas(cajeros)
print(f"{len(semaforo)} puntos validados en {time.perf_counter() - inicio:.1f} s")
gt.resumen_semaforo(semaforo)
""")
py("""
semaforo["calidad"].value_counts()
""")
md("Algunos ejemplos de cada paso:")
py("""
columnas = ["provincia_escrita", "latitud_original", "longitud_original", "calidad",
            "version_elegida", "distancia_borde_m", "nota"]
pd.concat([semaforo[semaforo["calidad"] == c].head(2) for c in
           ["baja", "media (herencia)", "media (distancia 100)", "ambigua", "sin corregir"]]
          )[columnas]
""")
md("""
### Imputar al centroide: con marca, o no imputar

Al final, el script 3.2 ponía a los cajeros sin coordenadas **en el centro de su provincia**. Eso
crea **puntos falsos amontonados** que después parecen grupos reales (módulo 7). Si se imputa, se
marca como **imputado** (gris) y se excluye de cualquier análisis de puntos:
""")
py("""
con_imputados = gt.validar_coordenadas(cajeros, imputar=True)
print("Imputados:", (con_imputados["calidad"] == "imputada").sum(),
      "· entran al análisis de puntos:", (gt.puntos_para_analisis(con_imputados)["calidad"]
                                          == "imputada").sum())
""")
md("""
### Asignar el subcircuito: una sola unión espacial

El script 3.3 recorría subcircuito por subcircuito con `st_intersects`. En Python es **una sola**
unión espacial con `predicate="within"`, solo para los puntos confiables:
""")
py("""
validados = gt.asignar_subcircuito(semaforo)
confiables = gt.puntos_para_analisis(validados)
print(f"{confiables['codigo_subcircuito'].notna().mean():.1%} de los puntos confiables tienen subcircuito")
""")
md("""
### ¿Da lo mismo que R?

El script 3.2 dejó su calidad en `capa_competencia_1.csv` (enero y febrero). La comparamos,
registro por registro, con el semáforo de Python:
""")
py("""
comparacion = gt.comparar_con_r(validados)
print(f"Registros emparejados: {comparacion['filas_cruzadas']} de {comparacion['filas_r']} · "
      f"coincidencia: {comparacion['coincidencia']:.1%}")
comparacion["matriz"]
""")
md("""
**¿Por qué no coincide todo?**

- R corregía la longitud **antes** de validar, así que esos puntos quedaban como "alta". Python los
  marca "baja": la coordenada **sí** se corrigió y eso tiene que quedar registrado.
- Python hereda con los **cuatro meses**; R solo tenía enero y febrero. Por eso Python recupera
  puntos que en R quedaron "No.corregida".
- Python separa los **ambiguos**, que R resolvía en silencio, y usa la mediana en vez del promedio.
- Unos pocos registros de R no se pueden emparejar porque su institución se recodificó a mano.
""")
py("""
gt.mapa_semaforo(validados, "Guayas", mes="2020-04-01")
""")
saber_mas("""
- **Galápagos:** la regla de la longitud "−7X / −8X" no le sirve; por eso se valida contra su
  provincia sin correcciones y queda con una nota. El script 3.2 descartaba Galápagos.
- **La dispersión como calidad:** el propio script sugiere usar la varianza de los puntos del
  mismo cajero. Está en `dispersion_m` (desvío en metros, EPSG:32717).
- **"Corrección más pequeña":** cambiar un signo es más creíble que mover un punto decimal. Por
  eso se compara la ambigüedad solo entre versiones del mismo nivel.
- **Fuente:** el semáforo coincide con la dimensión de exactitud de DAMA y con la idea de
  registrar el **linaje** (de dónde salió cada dato).
""")
manos_a_la_obra("el semáforo de su provincia", """
Elija una provincia, una institución (o `None` para todas) y un mes. ¿Dónde están los puntos
naranjas y rojos? Haga clic en ellos para ver qué les pasó.
""", """
PROVINCIA = "Pichincha"   # ✏️ nombre o código
INSTITUCION = None        # ✏️ por ejemplo "PRODUBANCO", o None para todas
MES = "2020-04-01"        # ✏️ "2020-01-01" a "2020-04-01"

display(gt.resumen_semaforo(validados, PROVINCIA, INSTITUCION))
gt.mapa_semaforo(validados, PROVINCIA, INSTITUCION, MES)
""")

# ============================================================== Puente 02
md("""
## Puente con el módulo 02: abrir la caja negra

En el módulo 02 los incidentes llegaron con las coordenadas **sin punto decimal**
(`-2.19e12`) y una *caja negra* las reparó. Ahora la abrimos: para cada coordenada se prueba
dividir entre 1, 10, 100… (20 versiones) y se queda con la **primera** longitud dentro del país y
la **primera** latitud que cae en la provincia declarada.
""")
py("""
caja = gt.explicar_reparacion()
print(f"Reparadas: {(caja['estado_coordenadas'] == 'reparada').mean():.2%} "
      "(el mismo resultado del módulo 02)")
caja[["provincia", "latitud_original", "longitud_original", "divisor_longitud",
      "divisor_latitud", "versiones_en_provincia", "latitud", "longitud"]].head()
""")
md("**¿Entre cuánto se dividió?** Cada divisor es un \"tipo\" de error de digitación:")
py("""
caja["divisor_latitud"].value_counts().head(6).rename("incidentes").to_frame()
""")
md("""
**¿Habría ambigüedad?** La caja negra toma la *primera* versión que cae en la provincia. El
semáforo, en cambio, avisaría cuando hay **más de una**:
""")
py("""
ambiguos = caja[caja["seria_ambiguo"]]
print(len(ambiguos), "incidentes reparados tenían más de una versión en su provincia")
ambiguos["provincia"].value_counts().head()
""")
md("""
### ¿Por qué hay incidentes sin subcircuito?

Dos razones: la base dice **"S/D"** (sin dato), o el nombre escrito no coincide con ninguno de la
capa de subcircuitos. No es un problema de coordenadas: es de la **pertenencia declarada**.
""")
py("""
incidentes = go.cargar_incidentes()
quito = incidentes[incidentes["codigo_canton"] == "1701"]
sin_sub = quito["codigo_subcircuito"].isna()
motivo = np.where(quito["subcircuito"].str.upper().eq("S/D"), "S/D en la base", "nombre que no cruza")
pd.Series(motivo[sin_sub.to_numpy()]).value_counts().rename("incidentes de Quito").to_frame()
""")
md("""
### Pertenencia frente a ubicación

En el módulo 02 contamos por **pertenencia declarada**. Si contamos por **dónde cae el punto**,
algunas parroquias coinciden y otras no: el registro dice una parroquia, pero la coordenada cae en
la de al lado (o el punto se reparó con una versión equivocada).
""")
py("""
conteos = go.comparar_conteos("1701")
print(f"Parroquias de Quito donde los dos conteos coinciden: {conteos.attrs['porcentaje_coinciden']} %")
conteos.head(8)
""")
manos_a_la_obra("la caja negra en su parroquia", """
Elija una parroquia de Quito. ¿Qué divisores se usaron para reparar sus incidentes? ¿Los puntos
caen dentro de la parroquia que declaran?
""", """
PARROQUIA = "IÑAQUITO"   # ✏️ por ejemplo "CHILLOGALLO", "COTOCOLLAO", "LA MAGDALENA"

zona = caja[caja["parroquia"].str.upper().eq(PARROQUIA) & caja["latitud"].notna()]
display(zona["divisor_latitud"].value_counts().rename("incidentes").to_frame())
puntos = gpd.GeoDataFrame(zona, geometry=gpd.points_from_xy(zona["longitud"], zona["latitud"]),
                          crs=4326)
limite = gi.cargar_limites("parroquias").query("codigo_parroquia in @zona.codigo_parroquia")
mapa = limite.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.05}, tiles="OpenStreetMap")
puntos.head(2000).explore(m=mapa, column="divisor_latitud", categorical=True,
                          marker_kwds={"radius": 3}, tooltip=["delito", "divisor_latitud"])
""")

# ============================================================== Taller final
md("""
## Taller final: ¿cuánto le creemos a los cajeros de Guayas?

Ahora usted junta todo el módulo. Trabaje con los cajeros de **Guayas** (código `09`). Después de
cada respuesta, `gt.revisar` dice ✔ o ✘, sin revelar el valor correcto. Si se traba, abra la
pista.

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
debajo, en una frase, qué le diría al equipo de datos de la institución con más rojos. Esta
pregunta no se revisa sola: se comenta en clase.
""")
if SOLUCIONES:
    py('gt.mapa_semaforo(validados, "Guayas", mes="2020-04-01")')
else:
    py("# ✏️ su mapa aquí")
saber_mas("""
- **Valores de referencia** (para el expositor): unos 40 registros con formato inválido, unos
  1 520 verdes en abril, alrededor de 1,3 % entre amarillo y naranja, Banco del Pacífico con más
  rojos y unos 1 090 cajeros con par "aprueba".
- **Cuidado al interpretar:** la base fue **modificada por el autor**. La conclusión es sobre el
  método (cómo se revisa una base), no una evaluación real de ninguna institución.
- **Puente:** muchos pares "aprueba" son cajeros distintos en la misma dirección (un centro
  comercial). En el módulo 07 eso es justamente un grupo real de puntos.
""")

# ============================================================== §20
md("""
## 20. Del material en R al módulo 3 en Python

| Script | Qué aporta | Qué se descarta o se corrige |
| --- | --- | --- |
| 3.1 Consulta de direcciones | Limpieza de direcciones; geocodificación | **La clave de Google escrita en el código**; la dependencia de Google |
| 3.2 Limpieza de coordenadas | Diagnóstico, unificación, provincia vs. ciudad, corrección de longitud y latitud, herencia, distancia al borde, semáforo | Los diez bloques repetidos; el promedio (mediana); la imputación al centroide sin marca; "EMESRALDAS"; las fechas como texto; "RUMIÑAHUI" → "RUMINAHUI" |
| 3.3 Corrección final | Subcircuito; palabras vacías; similitud dentro del subcircuito; escala | Los valores fijos en los bucles; el doble `chartr`; `2:n-1`; el `which` mal combinado; el bucle por subcircuito |
| 2.1 y 2.2 (validación) | Punto dentro de su provincia; corrección de latitud | Se unifica con el semáforo |
""")
md("### Comprobación con `geoia`\n\nLas funciones escritas en clase deben dar lo mismo que la versión oficial.")
py("""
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
## Cierre

Ahora cada punto dice de dónde salió y cuánto se le puede creer. En el **módulo 04** estos datos
limpios pasan a un tablero; en el **07** los puntos verdes y amarillos se usan para buscar grupos
reales, sin los grupos falsos que crearía imputar al centroide.

## Glosario

| Término | Definición sencilla |
| --- | --- |
| Calidad de datos (DAMA) | Completitud, validez, unicidad, consistencia y exactitud |
| Unificar | Llevar las formas distintas de escribir un nombre a una sola, con una tabla |
| Palabras vacías | Palabras que no ayudan a ubicar una dirección ("de", "sector") |
| Similitud del coseno | Cuánto se parecen dos textos según sus palabras: de 0 a 1 |
| Geocodificar | Convertir una dirección en un punto del mapa |
| Semáforo de calidad | Etiqueta que dice cómo se ganó un punto su lugar en el mapa |
| Herencia | Usar el punto bueno del mismo cajero en otro mes (con la mediana) |
| Ambiguo | Punto con más de una corrección posible: se revisa a mano |
| Imputar | Rellenar un dato que falta; si se hace, se marca y se excluye |
| Linaje | El registro de dónde salió cada dato |

## Bibliografía

- DAMA International (2017). *DAMA-DMBOK: Data Management Body of Knowledge*, 2.ª ed.
- Silge y Robinson (2017). *Text Mining with R*. O'Reilly. tidytextmining.com
- Dorman, Graser, Nowosad y Lovelace (2025). *Geocomputation with Python*. CRC Press.
- Documentación de scikit-learn: `CountVectorizer`, `cosine_similarity`.

**Datos:** cajeros e incidentes del curso anterior, modificados por el autor (**simulados**);
capas: INEC y SEMPLADES; palabras vacías: stopwords-iso y countwordsfree.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("03_tratamiento_soluciones.ipynb" if SOLUCIONES
                                 else "03_tratamiento.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
