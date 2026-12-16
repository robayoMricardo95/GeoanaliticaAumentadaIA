"""Genera notebooks/05_agentes.ipynb (y con el argumento "soluciones", el cuaderno de soluciones).

Uso, desde la carpeta del curso:

    python scripts/construir_cuaderno_05.py .
    python scripts/construir_cuaderno_05.py . soluciones

El módulo dura 2 h 30: unos 105 minutos con este cuaderno, 15 con el tablero pequeño
(notebooks/05_agente/paso_1_agente.py) y 10 con el prompt que construye el agente grande.

La teoría (qué es un modelo, costos, riesgos, barandas, roles, cómo razona un grafo) está en las
láminas de presentaciones/05_agentes. Aquí se ejecuta.

Reglas de forma (las mismas del módulo 04):
- El ejemplo más pequeño primero («cuéntame un chiste», una calculadora), después los incidentes.
- 🗂️ encima de cada tabla que se carga: sus columnas y filas de verdad.
- 🔧 un parámetro por línea, con su comentario al lado.
- Nada comprimido: una operación por línea; si hace falta, más pasos.
- El cuaderno habla con Claude de verdad: necesita la clave en .env (cuesta menos de un centavo).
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


def manos_a_la_obra(titulo, consigna, codigo, solucion=None):
    """Ejercicio para casa: la celda funciona tal como viene; se cambian los valores en MAYÚSCULAS."""
    md(f"### ✏️ Manos a la obra (en casa): {titulo}\n\n{consigna.strip()}")
    py(codigo)
    if SOLUCIONES and solucion:
        md("**Una solución posible:**")
        py(solucion)


# ══════════════════════════════════════════════════════════════════════════ PORTADA
md("""
# Módulo 05 · Agentes de IA para geoanalítica

**Geoanalítica aumentada con IA** · Sociedad Ecuatoriana de Estadística · Ricardo Robayo Martínez

Cuaderno de práctica. Qué es un modelo, cuánto cuesta, sus riesgos y cómo razona un grafo están en
las láminas (📓 **Cuaderno §N** dice cuándo venir). Aquí se ejecuta.

### El hilo del cuaderno

Vamos de **«cuéntame un chiste»** a un **grafo de cinco nodos** que analiza Quito y cuenta una
historia. Cada paso usa lo del anterior.

| § | Paso | Qué se ve | Min |
| --- | --- | --- | --- |
| 0 | Conectarse y desarmar la respuesta | Crear el modelo, un chiste, las partes de la respuesta, tres formas de preguntar | 10 |
| 1 | Mensajes, system prompt y plantillas | Los tres roles, el mismo chiste con tres estilos, plantillas con huecos | 12 |
| 2 | Preguntarle a los datos | Agrupamos nosotros, le damos la tabla, que escriba el código, que analice | 15 |
| 3 | Que no invente | La misma pregunta sin datos y con datos; ocho reglas | 8 |
| 4 | Herramientas | El modelo pide una función; nosotros la ejecutamos | 12 |
| 5 | **LangGraph** | El estado, la calculadora, mezclar lógicas, cinco nodos sobre Quito, pensar y actuar | 40 |
| 6 | Memoria | Preguntas que siguen a otras | 8 |

### Antes de empezar: la clave

Este cuaderno habla con Claude de verdad. Necesita la clave en el archivo `.env`, igual que el
botón de Claude del módulo 04 (ver `notebooks/04_tablero/LEEME.md`). Todo el cuaderno cuesta
**menos de un centavo de dólar** con el modelo más barato.

Los incidentes son **simulados** (2014): se evalúa el método, no a ninguna institución.
""")

# ══════════════════════════════════════════════════════════════════════════ §0
md("""
## 0. Conectarse y desarmar la respuesta

### 0.1 Crear el modelo

**Qué hace la celda:** lee la clave del `.env` y crea el modelo. `ChatAnthropic` es Claude dentro de
LangChain; desde aquí, todo el cuaderno le habla a `modelo`.
""")
py(r'''
import os                                           # leer variables del sistema (la clave, el modelo)
import warnings                                     # apagar avisos técnicos que confunden

from dotenv import load_dotenv                      # pasar el .env al sistema
from langchain_anthropic import ChatAnthropic       # Claude dentro de LangChain

import geoia                                        # la carpeta del curso (geoia.RAIZ)

warnings.filterwarnings("ignore")
load_dotenv(geoia.RAIZ / ".env")                    # la clave va en el .env, nunca en el código

if os.environ.get("ANTHROPIC_API_KEY"):
    print("✔ Hay clave. Modelo:", os.environ["MODELO_ESPECIALISTA"])
else:
    print("✘ No hay clave en el .env: vea notebooks/04_tablero/LEEME.md, sección 5 «Conectar la IA».")

modelo = ChatAnthropic(
    model=os.environ["MODELO_ESPECIALISTA"],        # model: qué Claude responde; sale del .env (el más barato)
    max_tokens=1000,                                # max_tokens: el largo máximo de la respuesta (1 token ≈ ¾ de palabra)
    thinking={"type": "disabled"},                  # thinking: que responda directo, sin «pensar» antes (ver 0.5)
)
''')
md("""
### 0.2 «Cuéntame un chiste»

`invoke` = preguntar. Se imprime la respuesta **entera**, tal como llega: es más que el texto.
""")
py(r'''
respuesta = modelo.invoke("Cuéntame un chiste corto sobre mapas.")
print(respuesta)
''')
md("""
### 0.3 Las partes de la respuesta

La respuesta es una caja con varias partes. Un `for` las recorre y les pone nombre:

| Parte | Qué es |
| --- | --- |
| `content` | **El texto** que escribió Claude |
| `response_metadata` | Datos del envío: qué modelo respondió y **por qué paró** (`stop_reason`) |
| `usage_metadata` | **Los tokens**: cuántos se mandaron y cuántos escribió (lo que se paga) |
| `tool_calls` | Las herramientas que pidió usar (vacío por ahora; se ve en el §4) |
| `type` | Quién habla: `ai` es el modelo |
| `id` | Un código único de esta respuesta |
""")
py(r'''
for nombre, valor in respuesta:                     # cada parte: su nombre y su valor
    print(f"{nombre:20} → {str(valor)[:90]}")       # [:90]: solo el comienzo, para que quepa en una línea
''')
md("""
Las cuatro partes que más se usan, sacadas una por una:
""")
py(r'''
print("Texto:            ", respuesta.text)
print("Modelo:           ", respuesta.response_metadata["model_name"])
print("Por qué paró:     ", respuesta.response_metadata["stop_reason"])   # end_turn = terminó; max_tokens = se quedó sin espacio
print("Tokens que mandé: ", respuesta.usage_metadata["input_tokens"])
print("Tokens que escribió:", respuesta.usage_metadata["output_tokens"])
''')
md("""
### 0.4 Tres formas de preguntar

1. **Un texto**, como recién.
2. **Una lista de mensajes** (se ve en el §1).
3. **Varias preguntas a la vez** con `batch`: devuelve una respuesta por pregunta, en el mismo orden.
""")
py(r'''
# 1 · Un texto
print(modelo.invoke("¿Capital del Ecuador? Solo la palabra.").text)

# 3 · Varias preguntas a la vez
respuestas = modelo.batch([
    "¿Capital del Ecuador? Solo la palabra.",
    "¿Capital del Perú? Solo la palabra.",
    "¿Capital de Colombia? Solo la palabra.",
])
for una in respuestas:
    print(una.text)
''')
md("""
### 0.5 Cuando responde vacío

Por defecto este modelo **piensa** antes de responder, y pensar también gasta tokens. Con poco
espacio (`max_tokens`), se lo gasta todo pensando y no le queda nada para escribir. Le pasó al botón
del módulo 04. Se descubre leyendo `stop_reason`.
""")
py(r'''
pensador = ChatAnthropic(
    model=os.environ["MODELO_ESPECIALISTA"],        # model: el mismo
    max_tokens=60,                                  # max_tokens: muy poco espacio
)                                                   # sin thinking: piensa (lo que trae por defecto)

vacia = pensador.invoke("Cuéntame un chiste corto sobre mapas.")
print("Texto:        ", repr(vacia.text))           # repr: muestra las comillas, para ver que está vacío
print("Por qué paró: ", vacia.response_metadata["stop_reason"])
print("Tokens:       ", vacia.usage_metadata["output_token_details"])   # reasoning = los que gastó pensando
''')
md("""
**Cómo se arregla:** `thinking={"type": "disabled"}`, como en el `modelo` de 0.1, o más `max_tokens`.
""")

# ══════════════════════════════════════════════════════════════════════════ §1
md("""
## 1. Mensajes, system prompt y plantillas

### 1.1 Los tres roles

| Mensaje | Quién habla | Para qué |
| --- | --- | --- |
| `SystemMessage` | Nosotros, **antes** de la conversación | Quién es el modelo y cómo debe responder |
| `HumanMessage` | La persona | Lo que pregunta |
| `AIMessage` | El modelo | Lo que respondió (es la `respuesta` del §0) |
""")
py(r'''
from langchain_core.messages import HumanMessage, SystemMessage

mensajes = [
    SystemMessage("Eres un comediante quiteño. Respondes en dos líneas."),
    HumanMessage("Cuéntame un chiste sobre el tráfico."),
]
respuesta = modelo.invoke(mensajes)                 # 2 · la segunda forma de preguntar: una lista de mensajes
print(type(respuesta).__name__, "→", respuesta.text)    # AIMessage: el tercer rol
''')
md("""
### 1.2 El system prompt lo cambia todo

La **misma** pregunta con tres system prompts distintos.
""")
py(r'''
estilos = {
    "comediante": "Eres un comediante quiteño. Respondes en dos líneas.",
    "profesor": "Eres un profesor de estadística serio. No haces chistes: explicas en una frase.",
    "telegrama": "Respondes en máximo seis palabras.",
}
pregunta = "Cuéntame un chiste sobre el tráfico de Quito."

for nombre, system in estilos.items():
    mensajes = [
        SystemMessage(system),
        HumanMessage(pregunta),
    ]
    respuesta = modelo.invoke(mensajes)
    print(f"{nombre:11} → {respuesta.text}\n")
''')
md("""
### 1.3 Qué lleva un buen system prompt

Cuatro renglones: **rol** (quién es), **tarea** (qué hace), **formato** (cómo responde) y
**límites** (qué no hace). Este es el que usaremos con los datos:
""")
py(r'''
SYSTEM_ANALISTA = """Eres analista de seguridad ciudadana en Ecuador.
Explicas cifras de incidentes a autoridades locales.
Respondes en máximo tres frases, sin tecnicismos.
Usas solo las cifras que te doy; si falta un dato, dices «no lo sé»."""
#   1 · rol   2 · tarea   3 · formato   4 · límites
''')
md("""
### 1.4 Plantillas con huecos

Una **plantilla** es la pregunta con huecos entre llaves: `{provincia}`, `{delito}`. Se llena con un
diccionario. Primero se ve llena; después se le pasa al modelo con `|` (la **cadena**: plantilla →
modelo).
""")
py(r'''
from langchain_core.prompts import ChatPromptTemplate

plantilla = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_ANALISTA),
    ("human", "¿Qué revisarías primero en {provincia} si preocupa el {delito}?"),   # dos huecos
])

# 1 · Así queda llena (todavía no se le pregunta a nadie)
llena = plantilla.invoke({
    "provincia": "Esmeraldas",                      # llena el hueco {provincia}
    "delito": "robo a personas",                    # llena el hueco {delito}
})
for mensaje in llena.to_messages():
    print(mensaje.type, "→", mensaje.content, "\n")
''')
py(r'''
# 2 · La cadena: la plantilla arma los mensajes y se los pasa al modelo
cadena = plantilla | modelo

# 3 · La misma plantilla, dos provincias
for provincia in ["Esmeraldas", "Azuay"]:
    respuesta = cadena.invoke({
        "provincia": provincia,
        "delito": "robo a personas",
    })
    print(provincia, "→", respuesta.text, "\n")
''')
md("""
### 1.5 La conversación es una lista

El modelo **no recuerda nada** entre una pregunta y otra. Para que «recuerde», se le manda la
conversación completa: la lista crece con cada pregunta y cada respuesta. Es la memoria más simple
(en el §6 la hace LangGraph por nosotros).
""")
py(r'''
conversacion = [
    HumanMessage("Mi provincia favorita es Manabí."),
]
primera = modelo.invoke(conversacion)
conversacion.append(primera)                        # se guarda lo que respondió
conversacion.append(HumanMessage("¿Cuál es mi provincia favorita? Solo el nombre."))

print("Con la lista:  ", modelo.invoke(conversacion).text)
print("Sin la lista:  ", modelo.invoke("¿Cuál es mi provincia favorita? Solo el nombre.").text)
''')

# ══════════════════════════════════════════════════════════════════════════ §2
md("""
## 2. Preguntarle a los datos

### 2.1 Cargar y mirar
""")
py(r'''
import pandas as pd

from geoia import operaciones as go                 # los incidentes y los lugares (módulo 02)

# 🗂️ LA TABLA DE INCIDENTES: 140 479 filas, una por incidente (simulados, 2014). Columnas que se usan:
#     id_incidente  fecha       hora   delito        provincia  canton   parroquia  codigo_provincia  codigo_canton  geometry
#     1             2014-12-07  05:00  ROBO A MOTOS  PICHINCHA  QUITO    QUITO      "17"              "1701"         POINT (-78.549 -0.355)
#     2             2014-02-25  21:00  ROBO A MOTOS  LOS RIOS   QUEVEDO  QUEVEDO    "12"              "1205"         POINT (-79.480 -1.043)
#   · los nombres vienen en MAYÚSCULAS y casi todos sin tildes (MANABI, LOS RIOS; CAÑAR y GALÁPAGOS sí las llevan)
incidentes = go.cargar_incidentes()
incidentes.head(3)
''')
md("""
### 2.2 Nosotros agrupamos

Tres pasos, como en el módulo 04: contar por provincia, ordenar y poner en una tabla.
""")
py(r'''
por_provincia = incidentes.groupby("provincia").size()          # 1 · cuántas filas tiene cada provincia
por_provincia = por_provincia.sort_values(ascending=False)       # 2 · de más a menos
resumen = pd.DataFrame({                                        # 3 · la tabla, columna por columna
    "provincia": por_provincia.index,                           #     .index: los nombres
    "incidentes": por_provincia.values,                         #     .values: los números
})
# 🗂️ EL RESUMEN: 24 filas, una por provincia
#     provincia   incidentes
#     PICHINCHA   38131
#     GUAYAS      35648
resumen.head()
''')
md("""
### 2.3 Le damos la tabla y preguntamos

La tabla va **como texto** dentro de la plantilla (hueco `{tabla}`). Después comparamos con nuestra
propia cuenta.
""")
py(r'''
tabla_en_texto = resumen.to_string(index=False)     # la tabla como texto: así la lee Claude

plantilla_datos = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_ANALISTA),
    ("human", "Incidentes de 2014 por provincia:\n{tabla}\n\nPregunta: {pregunta}"),
])
cadena_datos = plantilla_datos | modelo

respuesta = cadena_datos.invoke({
    "tabla": tabla_en_texto,                        # llena el hueco {tabla}
    "pregunta": "¿Cuáles son las tres provincias con más incidentes y cuántos tienen?",
})
print(respuesta.text)
''')
py(r'''
# Verificamos con nuestra cuenta: ¿coinciden?
resumen.head(3)
''')
md("""
### 2.4 ¿Por qué no le damos la tabla completa?

Porque no cabe. El resumen son 24 filas; la tabla completa, 140 479. Una cuenta rápida (1 token ≈ 4
letras):
""")
py(r'''
mil_filas = incidentes.head(1000).drop(columns="geometry").to_csv()    # 1 000 filas como texto
tokens_mil_filas = len(mil_filas) / 4                                   # 1 token ≈ 4 letras
tokens_todo = tokens_mil_filas * len(incidentes) / 1000                 # regla de tres para las 140 479

print(f"El resumen:         {len(tabla_en_texto) / 4:>12,.0f} tokens")
print(f"La tabla completa:  {tokens_todo:>12,.0f} tokens")
print("Lo máximo que lee Claude de una vez: 1 000 000 de tokens")
''')
md("""
**La regla:** al modelo se le da **un resumen**, nunca la tabla cruda. El resumen lo hacemos nosotros
(o nuestras funciones, §4).

### 2.5 Que escriba el código

Otra forma: no le damos los datos, le pedimos **el código** para calcularlos. Le decimos las
columnas y cómo lo queremos: una operación por línea.
""")
py(r'''
pedido = f"""Tengo un DataFrame de pandas llamado incidentes con estas columnas: {list(incidentes.columns)}.
Escribe el código para contar los incidentes por cantón de PICHINCHA y mostrar los 5 con más.
Una operación por línea, con un comentario corto en cada una. Responde solo el código."""

print(modelo.invoke(pedido).text)
''')
md("""
**Siempre se lee antes de ejecutar.** Si tiene sentido, se copia en la celda de abajo y se ejecuta.
(Este es el que escribió Claude al preparar el cuaderno; si el suyo es distinto, pegue el suyo.)
""")
py(r'''
incidentes_pichincha = incidentes[incidentes['provincia'].str.upper() == 'PICHINCHA']  # filtra registros de la provincia
conteo_cantones = incidentes_pichincha['canton'].value_counts()  # cuenta incidentes por cantón
top5_cantones = conteo_cantones.head(5)  # toma los 5 cantones con más incidentes
print(top5_cantones)  # muestra el resultado
''')
md("""
### 2.6 Que analice
""")
py(r'''
respuesta = cadena_datos.invoke({
    "tabla": tabla_en_texto,
    "pregunta": "Para el prefecto del Guayas: ¿qué dice esta tabla de su provincia frente a las demás?",
})
print(respuesta.text)
''')

# ══════════════════════════════════════════════════════════════════════════ §3
md("""
## 3. Que no invente

### 3.1 La misma pregunta, tres veces, sin datos

Sin datos, el modelo responde **de memoria**, y cada vez puede salir distinto. Mire las tres
respuestas: ¿coinciden? ¿alguna da un número que nadie le dio? ¿entendió qué es una UPC?
""")
py(r'''
pregunta_sin_datos = "¿Cuántas UPC hay en Quito? Responde en una frase."

tres_respuestas = modelo.batch([
    pregunta_sin_datos,
    pregunta_sin_datos,
    pregunta_sin_datos,
])
for numero, una in enumerate(tres_respuestas, start=1):
    print(f"{numero} → {una.text}\n")
''')
md("""
### 3.2 La misma pregunta, con contexto y con el dato

El system prompt dice **qué significa** la sigla y **de dónde salen** las cifras; el dato lo
calculamos nosotros con `go.cargar_osm`.
""")
py(r'''
upc_de_quito = go.cargar_osm("upc")                 # las UPC de OpenStreetMap (Quito urbano)
cuantas_upc = len(upc_de_quito)

con_contexto = [
    SystemMessage(
        SYSTEM_ANALISTA + "\nUPC significa Unidad de Policía Comunitaria."   # el contexto que faltaba
    ),
    HumanMessage(
        f"Dato: en Quito urbano hay {cuantas_upc} UPC (OpenStreetMap).\n{pregunta_sin_datos}"   # el dato
    ),
]
print(modelo.invoke(con_contexto).text)
''')
md("""
### 3.3 Ocho reglas para que no invente

| # | Regla | Cómo se escribe |
| --- | --- | --- |
| 1 | Darle los datos, no pedirle que los recuerde | La tabla va en el hueco `{tabla}` |
| 2 | Darle el contexto | «UPC significa Unidad de Policía Comunitaria» |
| 3 | Decirle qué hacer si falta un dato | «Si falta un dato, dices *no lo sé*» |
| 4 | Verificar nosotros | Comparar con `resumen.head()` |
| 5 | Decir el formato | «Máximo tres frases», «una operación por línea» |
| 6 | Leer el código antes de ejecutarlo | Nunca ejecutar a ciegas (§2.5) |
| 7 | No mandarle datos personales ni claves | Solo resúmenes |
| 8 | Que los cálculos los hagan funciones | Herramientas (§4): el número sale de Python, no del modelo |
""")
manos_a_la_obra(
    "su propio system prompt",
    "Cambie los cuatro renglones (rol, tarea, formato, límites) y pregunte algo que la tabla no tiene (por ejemplo, un mes).",
    r'''
mi_system = """Eres UN PERIODISTA DE DATOS.
Explicas cifras a LECTORES DE UN DIARIO.
Respondes en UNA FRASE.
Usas solo las cifras que te doy; si falta un dato, dices «no lo sé»."""

mi_plantilla = ChatPromptTemplate.from_messages([
    ("system", mi_system),
    ("human", "Incidentes de 2014 por provincia:\n{tabla}\n\nPregunta: {pregunta}"),
])
mi_cadena = mi_plantilla | modelo
print(mi_cadena.invoke({"tabla": tabla_en_texto, "pregunta": "¿Cuántos incidentes hubo en Pichincha en marzo?"}).text)
''',
    r'''
mi_system = """Eres un periodista de datos.
Explicas cifras a lectores de un diario.
Respondes en una frase.
Usas solo las cifras que te doy; si falta un dato, dices «no lo sé»."""
mi_plantilla = ChatPromptTemplate.from_messages([
    ("system", mi_system),
    ("human", "Incidentes de 2014 por provincia:\n{tabla}\n\nPregunta: {pregunta}"),
])
mi_cadena = mi_plantilla | modelo
print(mi_cadena.invoke({"tabla": tabla_en_texto, "pregunta": "¿Cuántos incidentes hubo en Pichincha en marzo?"}).text)
''')

# ══════════════════════════════════════════════════════════════════════════ §4
md("""
## 4. Herramientas: el modelo pide, nosotros ejecutamos

### 4.1 Una función común

Cuenta incidentes de una provincia y, si se dice, de un delito. Nada nuevo: es pandas.
""")
py(r'''
def contar_incidentes(provincia: str, delito: str = "TODOS") -> int:
    """Cuenta los incidentes de 2014 de una provincia del Ecuador.

    provincia: cualquiera de las 24 provincias, en MAYÚSCULAS como en la tabla (ejemplos: PICHINCHA, MANABI, LOS RIOS, CAÑAR).
    delito: TODOS, o uno como HURTO, ROBO A PERSONAS, ROBO A MOTOS, ROBO DOMICILIOS.
    """
    filas = incidentes[incidentes["provincia"] == provincia]
    if delito != "TODOS":
        filas = filas[filas["delito"] == delito]
    return len(filas)


def hora_pico(provincia: str) -> str:
    """Dice a qué hora pasan más incidentes en una provincia del Ecuador.

    provincia: cualquiera de las 24 provincias, en MAYÚSCULAS como en la tabla (ejemplos: PICHINCHA, MANABI, LOS RIOS, CAÑAR).
    """
    filas = incidentes[incidentes["provincia"] == provincia]
    por_hora = filas["hora"].str[:2].value_counts()     # "19:30" → "19"; cuántos en cada hora
    hora = por_hora.index[0]                             # la primera: la que más tiene
    cuantos = por_hora.iloc[0]
    return f"{hora}:00, con {cuantos} incidentes"


print(contar_incidentes("MANABI"))
print(contar_incidentes("MANABI", "HURTO"))
print(hora_pico("MANABI"))
''')
md("""
### 4.2 De función a herramienta

`tool(...)` la envuelve. El modelo **no ve el código**: ve el **nombre**, la **descripción** (el
docstring) y los **parámetros**. Por eso el docstring se escribe pensando en el modelo.
""")
py(r'''
from langchain_core.tools import tool

herramienta_contar = tool(contar_incidentes)
herramienta_hora = tool(hora_pico)
herramientas = [herramienta_contar, herramienta_hora]

print("Nombre:      ", herramienta_contar.name)
print("Descripción: ", herramienta_contar.description)
print("Parámetros:  ", herramienta_contar.args)
''')
md("""
### 4.3 El modelo elige, pero no ejecuta

`bind_tools` le muestra las herramientas. Ante una pregunta, el modelo **no responde con texto**:
responde **qué herramienta quiere y con qué valores** (`tool_calls`, la parte vacía del §0.3).
""")
py(r'''
modelo_con_herramientas = modelo.bind_tools(herramientas)

pregunta = "¿Cuántos hurtos hubo en Manabí?"
pedido = modelo_con_herramientas.invoke(pregunta)

print("Texto:", repr(pedido.text))
for llamada in pedido.tool_calls:
    print("Herramienta:", llamada["name"])
    print("Valores:    ", llamada["args"])
    print("Código:     ", llamada["id"])            # para emparejar la respuesta con este pedido
''')
md("""
### 4.4 Una vuelta a mano: pensar · actuar · observar

1. **Pensar:** el modelo pidió la herramienta (celda anterior).
2. **Actuar:** nosotros la ejecutamos. Devuelve un `ToolMessage`, el cuarto tipo de mensaje.
3. **Observar:** le mandamos todo y ahora sí responde con texto.
""")
py(r'''
llamada = pedido.tool_calls[0]
resultado = herramienta_contar.invoke(llamada)      # 2 · actuar: ejecuta la función con esos valores
print("Resultado:", resultado.content)

conversacion = [
    HumanMessage(pregunta),                         # lo que preguntó la persona
    pedido,                                         # lo que pidió el modelo
    resultado,                                      # lo que devolvió la herramienta
]
final = modelo_con_herramientas.invoke(conversacion)    # 3 · observar y responder
print("Respuesta:", final.text)
''')
md("""
Si la pregunta necesita **dos** herramientas, habría que dar varias vueltas. Hacerlo a mano es
largo: para eso está LangGraph.
""")

# ══════════════════════════════════════════════════════════════════════════ §5
md("""
## 5. LangGraph: ordenar el trabajo en nodos

Un **grafo** es un proceso dibujado: **nodos** (tareas) unidos por **flechas** (el orden). Entre
nodo y nodo viaja el **estado**: un diccionario con todo lo que se sabe hasta ese momento.

**Por qué sirve** (ver la lámina):
- cada nodo hace **una sola cosa**: se entiende, se prueba y se cambia sin romper los demás;
- se ve **el estado** después de cada nodo: qué cambió y quién lo cambió;
- se **mezclan** cosas distintas: un nodo de Python, uno que llama a Claude, uno con herramientas;
- las flechas pueden ir **en orden**, **a la vez** o **decidir** a dónde seguir.

### 5.1 El estado

Se escribe qué campos tiene. Cada nodo **lee** los que necesita y **devuelve solo los que cambia**.
""")
py(r'''
from typing import TypedDict

from IPython.display import Image, display
from langgraph.graph import END, START, StateGraph


class EstadoCalculadora(TypedDict):
    a: float                                        # el primer número (lo damos nosotros)
    b: float                                        # el segundo número (lo damos nosotros)
    suma: float                                     # lo llena el nodo «sumar»
    division: float                                 # lo llena el nodo «dividir»
    texto: str                                      # lo llena el nodo «redactar»


def dibujar(grafo):
    """Dibuja un grafo (usa internet; si no hay, lo escribe como texto)."""
    try:
        display(Image(grafo.get_graph().draw_mermaid_png()))
    except Exception:
        print(grafo.get_graph().draw_mermaid())
''')
md("""
### 5.2 La calculadora: tres nodos en fila

Cada nodo es una función común: recibe el estado y devuelve un diccionario **solo con lo que
cambia**.
""")
py(r'''
def sumar(estado):
    return {"suma": estado["a"] + estado["b"]}


def dividir(estado):
    return {"division": estado["a"] / estado["b"]}


def redactar(estado):
    texto = f"{estado['a']} + {estado['b']} = {estado['suma']}; {estado['a']} ÷ {estado['b']} = {estado['division']:.2f}"
    return {"texto": texto}


grafo = StateGraph(EstadoCalculadora)               # 1 · un grafo con ese estado
grafo.add_node("sumar", sumar)                      # 2 · los nodos: nombre y función
grafo.add_node("dividir", dividir)
grafo.add_node("redactar", redactar)
grafo.add_edge(START, "sumar")                      # 3 · las flechas: el orden
grafo.add_edge("sumar", "dividir")
grafo.add_edge("dividir", "redactar")
grafo.add_edge("redactar", END)
calculadora = grafo.compile()                       # 4 · listo para usar

dibujar(calculadora)
''')
md("""
**Así viaja el estado.** `stream` muestra qué devolvió cada nodo, en orden. `invoke` da el estado
final.
""")
py(r'''
for paso in calculadora.stream({"a": 10, "b": 4}, stream_mode="updates"):
    print(paso)                                     # {nombre del nodo: lo que cambió}

print("\nEstado final:", calculadora.invoke({"a": 10, "b": 4}))
''')
md("""
### 5.3 Mezclar lógicas

Tres cosas que un programa en fila no hace tan fácil:

1. **Una flecha que decide:** si `b` es 0, no se divide; va al nodo «avisar».
2. **Dos nodos a la vez:** sumar y multiplicar no dependen uno del otro.
3. **Un nodo que es Claude**, al lado de nodos de Python.

**1 · Una flecha que decide.** La función `revisar` mira el estado y devuelve el **nombre** del
próximo nodo.
""")
py(r'''
def avisar(estado):
    return {"texto": "No se puede dividir entre 0."}


def revisar(estado):
    if estado["b"] == 0:
        return "avisar"
    return "dividir"


grafo = StateGraph(EstadoCalculadora)
grafo.add_node("sumar", sumar)
grafo.add_node("dividir", dividir)
grafo.add_node("avisar", avisar)
grafo.add_node("redactar", redactar)
grafo.add_edge(START, "sumar")
grafo.add_conditional_edges(
    "sumar",                                        # al terminar este nodo…
    revisar,                                        # …esta función decide a cuál seguir
    ["dividir", "avisar"],                          # los destinos posibles: sin esta lista funciona igual, pero el dibujo sale suelto
)
grafo.add_edge("dividir", "redactar")
grafo.add_edge("avisar", END)
grafo.add_edge("redactar", END)
calculadora_que_decide = grafo.compile()

dibujar(calculadora_que_decide)
print(calculadora_que_decide.invoke({"a": 10, "b": 4})["texto"])
print(calculadora_que_decide.invoke({"a": 10, "b": 0})["texto"])
''')
md("""
**2 y 3 · Dos nodos a la vez y un nodo que es Claude.** Desde `START` salen **dos** flechas: sumar y
multiplicar corren en el mismo paso. Después, Claude explica el resultado.
""")
py(r'''
class EstadoMezcla(TypedDict):
    a: float
    b: float
    suma: float
    producto: float
    explicacion: str


def multiplicar(estado):
    return {"producto": estado["a"] * estado["b"]}


def explicar_con_claude(estado):                    # un nodo que llama al modelo
    pedido = f"Explica a un niño de 8 años, en una frase: {estado['a']} + {estado['b']} = {estado['suma']} y {estado['a']} × {estado['b']} = {estado['producto']}."
    respuesta = modelo.invoke(pedido)
    return {"explicacion": respuesta.text}


grafo = StateGraph(EstadoMezcla)
grafo.add_node("sumar", sumar)
grafo.add_node("multiplicar", multiplicar)
grafo.add_node("explicar", explicar_con_claude)
grafo.add_edge(START, "sumar")                      # dos flechas desde START:
grafo.add_edge(START, "multiplicar")                # los dos nodos corren a la vez
grafo.add_edge("sumar", "explicar")                 # «explicar» espera a los dos
grafo.add_edge("multiplicar", "explicar")
grafo.add_edge("explicar", END)
mezcla = grafo.compile()

dibujar(mezcla)
for paso in mezcla.stream({"a": 3, "b": 5}, stream_mode="updates"):
    print(paso)
''')
md("""
### 5.4 El caso del curso: cinco nodos sobre Quito

La pregunta: **¿los incidentes de Quito urbano pasan cerca de colegios, de UPC y de hospitales?**
Cada nodo hace una sola tarea con las funciones del módulo 02 y suma su parte al estado; al final,
Claude cuenta la historia con todo lo que se juntó.

| Nodo | Qué hace | Qué agrega al estado |
| --- | --- | --- |
| `contar_quito` | Cuenta los incidentes del cantón Quito | `incidentes_quito` |
| `colegios` | Incidentes a menos de 300 m de un colegio (`go.contar_cerca_de`) | `cerca_colegios` |
| `upc` | Incidentes a menos de 300 m de una UPC y la distancia típica a la más cercana (`go.mas_cercano`) | `cerca_upc`, `distancia_upc` |
| `hospitales` | Incidentes a menos de 300 m de un hospital | `cerca_hospitales` |
| `historia` | Claude cuenta el resultado en cuatro frases | `historia` |

Colegios, UPC y hospitales son de OpenStreetMap (Quito urbano). Los tres corren **a la vez**: no
dependen uno del otro.
""")
py(r'''
class EstadoQuito(TypedDict):
    incidentes_quito: int
    cerca_colegios: int
    cerca_upc: int
    distancia_upc: float
    cerca_hospitales: int
    historia: str


def contar_quito(estado):
    quito = incidentes[incidentes["codigo_canton"] == "1701"]   # 1701 = Quito (código como texto)
    return {"incidentes_quito": len(quito)}


def colegios(estado):
    resultado = go.contar_cerca_de("colegios", 300)              # lugar, metros
    return {"cerca_colegios": resultado["incidentes_unicos"]}   # incidentes_unicos: cada uno cuenta una vez


def upc(estado):
    resultado = go.contar_cerca_de("upc", 300)
    quito = incidentes[incidentes["codigo_canton"] == "1701"]
    cercanas = go.mas_cercano(quito, go.cargar_osm("upc"))      # la UPC más cercana a cada incidente
    distancia = cercanas["distancia_m"].median()                # la distancia típica (la del medio)
    return {
        "cerca_upc": resultado["incidentes_unicos"],
        "distancia_upc": distancia,
    }


def hospitales(estado):
    resultado = go.contar_cerca_de("hospitales", 300)
    return {"cerca_hospitales": resultado["incidentes_unicos"]}


def historia(estado):
    cifras = (
        f"Incidentes en Quito: {estado['incidentes_quito']}. "
        f"A menos de 300 m de un colegio: {estado['cerca_colegios']}. "
        f"A menos de 300 m de una UPC: {estado['cerca_upc']}; la UPC más cercana queda, típicamente, a {estado['distancia_upc']:.0f} m. "
        f"A menos de 300 m de un hospital: {estado['cerca_hospitales']}."
    )
    respuesta = cadena_datos.invoke({                           # la cadena del §2: SYSTEM_ANALISTA + datos
        "tabla": cifras,
        "pregunta": "Cuenta en cuatro frases qué dicen estas cifras de Quito, con porcentajes, para el alcalde.",
    })
    return {"historia": respuesta.text}


grafo = StateGraph(EstadoQuito)
grafo.add_node("contar_quito", contar_quito)
grafo.add_node("colegios", colegios)
grafo.add_node("upc", upc)
grafo.add_node("hospitales", hospitales)
grafo.add_node("historia", historia)
grafo.add_edge(START, "contar_quito")
grafo.add_edge("contar_quito", "colegios")          # tres flechas: los tres corren a la vez
grafo.add_edge("contar_quito", "upc")
grafo.add_edge("contar_quito", "hospitales")
grafo.add_edge("colegios", "historia")              # «historia» espera a los tres
grafo.add_edge("upc", "historia")
grafo.add_edge("hospitales", "historia")
grafo.add_edge("historia", END)
analisis_quito = grafo.compile()

dibujar(analisis_quito)
''')
py(r'''
for paso in analisis_quito.stream({}, stream_mode="updates"):   # {}: el estado empieza vacío
    for nodo, cambio in paso.items():
        if nodo != "historia":
            print(f"{nodo:13} → {cambio}")

final = analisis_quito.invoke({})
print("\n📖", final["historia"])
''')
md("""
### 5.5 Pensar, actuar, volver a pensar

El ciclo del §4.4, ahora como grafo. Cambia el estado:

| Estado | Qué guarda | Qué pasa cuando un nodo devuelve algo |
| --- | --- | --- |
| **Propio** (`EstadoCalculadora`) | Las casillas que usted define: `a`, `b`, `suma`… | **Reemplaza** el valor de la casilla |
| **`MessagesState`** (ya viene hecho) | Una sola casilla, `messages`: la conversación | **Agrega** el mensaje al final de la lista |

Un agente usa `MessagesState` porque necesita recordar la pregunta, lo que pidió y lo que le respondieron.

- **pensar:** el modelo lee los mensajes y pide herramientas o responde;
- **actuar:** ejecuta las herramientas pedidas (`ToolNode`);
- **la flecha que decide** (`tools_condition`): si pidió herramientas, va a actuar; si no, termina;
- de **actuar** se vuelve a **pensar**: así da las vueltas que necesite.

**¿Quién decide terminar? El modelo, en «pensar».** Cada vez que lee la conversación, hace una de dos cosas:

- le falta un dato → pide una herramienta → `tools_condition` lo manda a `tools`;
- ya tiene todo → escribe la respuesta, sin pedir nada → `tools_condition` lo manda a `END`.

`ToolNode` no decide nada: ejecuta lo que le piden y devuelve el resultado. Por eso después de `tools` **no va
`END`**: el grafo pararía con el dato crudo, sin que el modelo lo lea ni redacte la respuesta.
""")
py(r'''
from langgraph.graph import MessagesState
from langgraph.prebuilt import ToolNode, tools_condition


def pensar(estado):
    respuesta = modelo_con_herramientas.invoke(estado["messages"])
    return {"messages": [respuesta]}                # se AGREGA a la lista de mensajes


grafo = StateGraph(MessagesState)
grafo.add_node("pensar", pensar)
grafo.add_node("tools", ToolNode(herramientas))     # el nodo que actúa: ejecuta las herramientas pedidas
                                                    # (se llama "tools" porque así lo busca tools_condition)
grafo.add_edge(START, "pensar")
grafo.add_conditional_edges("pensar", tools_condition)   # ¿pidió herramientas? → "tools"; si no → END
grafo.add_edge("tools", "pensar")                   # después de actuar, vuelve a pensar
agente = grafo.compile()

dibujar(agente)
''')
py(r'''
pregunta = "¿Cuántos hurtos hubo en Manabí y a qué hora pasan más incidentes allí?"

for paso in agente.stream({"messages": [HumanMessage(pregunta)]}, stream_mode="updates"):
    for nodo, cambio in paso.items():               # nodo: "pensar" o "tools"; cambio: los mensajes que agregó
        for mensaje in cambio["messages"]:
            if nodo == "tools":                     # 🔧 actuar: el resultado de una herramienta
                print(f"🔧 actuar   → {mensaje.name} devolvió {mensaje.content}")
            elif mensaje.tool_calls:                # 🧠 pensar: pidió herramientas
                for llamada in mensaje.tool_calls:
                    print(f"🧠 pensar   → pide {llamada['name']} con {llamada['args']}")
            else:                                   # 💬 pensar: ya respondió
                print(f"💬 responde → {mensaje.text}")
''')
md("""
**El atajo:** `create_agent` arma **este mismo grafo** (pensar ⇄ herramientas) en una línea, y le
suma el system prompt. Ya sabemos qué hace por dentro.
""")
py(r'''
from langchain.agents import create_agent

agente_rapido = create_agent(
    modelo,                                         # quién piensa
    herramientas,                                   # qué puede usar
    system_prompt=SYSTEM_ANALISTA,                  # cómo responde
)
resultado = agente_rapido.invoke({"messages": [HumanMessage(pregunta)]})
print(resultado["messages"][-1].text)
''')
manos_a_la_obra(
    "un nodo más en el análisis de Quito",
    "Copie el nodo `colegios` con otra distancia (por ejemplo, 500 m), agréguelo al grafo y mire cómo "
    "cambia la historia. Cambie solo lo que está en MAYÚSCULAS.",
    r'''
def colegios_lejos(estado):
    resultado = go.contar_cerca_de("colegios", 500)              # CAMBIE LOS METROS
    return {"historia": f"A menos de 500 m de un colegio: {resultado['incidentes_unicos']} incidentes."}


grafo = StateGraph(EstadoQuito)
grafo.add_node("contar_quito", contar_quito)
grafo.add_node("colegios_lejos", colegios_lejos)
grafo.add_edge(START, "contar_quito")
grafo.add_edge("contar_quito", "colegios_lejos")
grafo.add_edge("colegios_lejos", END)
print(grafo.compile().invoke({})["historia"])
''')

# ══════════════════════════════════════════════════════════════════════════ §6
md("""
## 6. Memoria: preguntas que siguen a otras

### 6.1 Un hilo

`InMemorySaver` guarda el estado (la lista de mensajes) entre preguntas. Cada conversación es un
**hilo** con su propio nombre (`thread_id`). Así, «¿y en Guayas?» se entiende.

`recursion_limit` es una **baranda**: si el agente da más de 10 vueltas, se detiene.
""")
py(r'''
from langgraph.checkpoint.memory import InMemorySaver

agente_con_memoria = create_agent(
    modelo,                                         # quién piensa
    herramientas,                                   # qué puede usar
    system_prompt=SYSTEM_ANALISTA,                  # cómo responde
    checkpointer=InMemorySaver(),                   # checkpointer: dónde guarda la conversación (aquí, en la RAM)
)

hilo_1 = {
    "configurable": {"thread_id": "conversacion-1"},    # el nombre del hilo
    "recursion_limit": 10,                              # baranda: máximo 10 vueltas por pregunta
}

for pregunta in [
    "¿Cuántos incidentes hubo en Manabí?",
    "¿Y en Guayas?",
    "¿Y solo hurtos?",
]:
    resultado = agente_con_memoria.invoke({"messages": [HumanMessage(pregunta)]}, hilo_1)
    print(f"🙋 {pregunta}\n🤖 {resultado['messages'][-1].text}\n")
''')
md("""
### 6.2 Dos hilos, dos memorias

Otro hilo empieza vacío: «¿y solo hurtos?» ya no sabe de qué provincia se habla.
""")
py(r'''
hilo_2 = {
    "configurable": {"thread_id": "conversacion-2"},
    "recursion_limit": 10,
}
resultado = agente_con_memoria.invoke({"messages": [HumanMessage("¿Y solo hurtos?")]}, hilo_2)
print("🤖", resultado["messages"][-1].text)
''')
md("""
**Para que sobreviva al cerrar:** en vez de `InMemorySaver`, una memoria en archivo (`SqliteSaver`).
El agente grande del tablero la usa (`notebooks/05_agente/extras/`).

## 7. Del cuaderno al tablero

| Pieza | Min | Qué es |
| --- | --- | --- |
| `notebooks/05_agente/paso_1_agente.py` | 15 | Este cuaderno en un `.py` pequeño: herramientas, grafo pensar ⇄ actuar y memoria, con un chat |
| `notebooks/05_agente/prompt_paso_2.md` | 10 | El prompt para que la IA construya el agente grande |

| Pieza del cuaderno | Dónde está en `paso_1_agente.py` |
| --- | --- |
| El modelo (§0) y el system prompt (§1) | ① y ② |
| Las herramientas (§4) | ③ |
| El grafo pensar ⇄ actuar (§5.5) | ④ |
| La memoria (§6) | ⑤ |
""")
md("""
---
**Datos:** incidentes modificados con un factor de simulación (**simulados**, 2014); colegios, UPC y
hospitales: © colaboradores de OpenStreetMap (Quito urbano).
""")

nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"}, "language_info": {"name": "python"}}
destino = RAIZ / "notebooks" / ("05_agentes_soluciones.ipynb" if SOLUCIONES else "05_agentes.ipynb")
nbf.write(nb, destino)
print("Cuaderno escrito:", destino, "con", len(celdas), "celdas")
