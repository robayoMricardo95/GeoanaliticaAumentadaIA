"""Paso 2 · Mi primer tablero: los incidentes con filtros, cifras, gráficos, mapa e IA.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_2_datos.py

Qué es: las piezas del paso 1, ahora conectadas con los incidentes del módulo 02. Todo depende
de los filtros de la barra lateral: las cifras, los gráficos, la tabla y el mapa se recalculan
con lo que quedó.

CÓMO LEER ESTE ARCHIVO
    Cada BLOQUE es una parte de la página. Su encabezado dice qué es cada función (📖), qué mirar
    en la página (👀) y qué probar (✏️).
    🗂️ Cada tabla que se carga trae, encima, sus columnas y dos filas de ejemplo.
    🔧 Cada función va con UN parámetro por línea y, al lado, para qué sirve. No hace falta
       saberse los parámetros de memoria: están escritos ahí.

LA IDEA QUE SE LLEVA
    No hace falta saberse Streamlit de memoria. Con estas piezas ya puede LEER lo que arma la IA
    en el paso 3 y pedirle cambios con sus propias palabras.

¿Quiere más? extras/ trae versiones completas: datos_completos.py (más filtros y descargas),
mapas_avanzados.py (mapas que filtran con un clic), tres_trajes.py (estilos) e ia_completa.py.

Revisión con la lista de chequeo del curso:
    python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_2_datos.py
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LA PÁGINA Y LOS DATOS (leídos una sola vez)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.set_page_config   el título de la PESTAÑA del navegador, su ícono y el ancho de la página
#   st.title             el título grande DENTRO de la página (son dos títulos distintos)
#   @st.cache_data       «guarde lo que devuelve esta función». La primera vez lee 140 000 filas
#                        (unos segundos); después, por la regla de oro, lo saca de la memoria
#   go.cargar_incidentes la función del curso (módulo 02): la página no lee archivos por su cuenta
# 👀 Qué mirar: la primera carga muestra «Leyendo…»; al tocar cualquier cosa ya no.
# ══════════════════════════════════════════════════════════════════════════════════════════════

import os                                                      # leer la clave de Claude del sistema
import time                                                    # pausas cortas mientras Claude «trabaja» (bloque 5)

import pandas as pd                                            # tablas
import streamlit as st                                         # el tablero
from dotenv import load_dotenv                                 # pasar las claves del .env al sistema
from langchain_anthropic import ChatAnthropic                  # Claude dentro de LangChain (bloque 5)
from langchain_core.prompts import ChatPromptTemplate          # la plantilla de la pregunta, con huecos (bloque 5)
from streamlit_folium import st_folium                         # poner un mapa de folium en la página

import geoia                                                   # la carpeta del curso (geoia.RAIZ)
from geoia import introduccion as gi                           # la lista de provincias (módulo 01)
from geoia import operaciones as go                            # los incidentes y sus mapas (módulo 02)
from geoia import tablero as gb                                # los cantones de cada provincia

load_dotenv(geoia.RAIZ / ".env")                               # la clave va en el .env, nunca en el código
COLOR = "#ff6b35"                                              # el color que resalta

# Va antes de cualquier otro st que dibuje algo
st.set_page_config(
    page_title="Paso 2 · Mi tablero",                          # page_title: el texto de la pestaña del navegador
    page_icon="🔗",                                            # page_icon: el ícono de la pestaña
    layout="wide",                                             # layout: "wide" usa todo el ancho; "centered", una columna al centro
)
st.title("🔗 Paso 2 · Mi primer tablero")                       # el título grande de la página
st.caption("Incidentes simulados de 2014 (módulo 02). Todo lo que se ve depende de los filtros.")   # texto chico, gris


@st.cache_data(
    show_spinner="Leyendo 140 000 incidentes (solo la primera vez)…",   # show_spinner: el aviso mientras lee
)
def leer_incidentes():
    return go.cargar_incidentes()                              # la función del curso (módulo 02)


# # 🗂️ LA TABLA DE INCIDENTES: 140 479 filas, una por incidente (simulados, 2014). Columnas que se usan:
# #     id_incidente  fecha       hora   delito        provincia  canton   parroquia  codigo_provincia  codigo_canton  geometry
# #     1             2014-12-07  05:00  ROBO A MOTOS  PICHINCHA  QUITO    QUITO      "17"              "1701"         POINT (-78.549 -0.355)
# #     2             2014-02-25  21:00  ROBO A MOTOS  LOS RIOS   QUEVEDO  QUEVEDO    "12"              "1205"         POINT (-79.480 -1.043)
# #   · los nombres vienen en MAYÚSCULAS y sin tildes; los códigos son TEXTO ("17", no 17)
# #   · geometry: el punto del incidente en el mapa (longitud, latitud; EPSG:4326)
# #   · trae otras columnas (subcircuito, origen, estado_coordenadas…) que aquí no se usan
incidentes = leer_incidentes()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · LOS FILTROS EN LA BARRA LATERAL: provincia → cantón → delito
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   filtro en cadena   las opciones del cantón DEPENDEN de la provincia elegida
#   "Todos"            la primera opción: no filtrar ese nivel
#   seleccion          la tabla que queda después de los filtros; TODO lo de abajo usa esta tabla
#   el código          se filtra por CÓDIGO y no por nombre, porque las dos tablas escriben los
#                      nombres distinto: la lista dice «Bolívar» y los incidentes «BOLIVAR».
#                      El código («02») es igual en las dos.
# 👀 Qué mirar: cambie a Azuay: los cantones ya no son los de Pichincha y los delitos cambian de orden.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# ── 1.1 La provincia ─────────────────────────────────────────────────────────────────────────
# 🗂️ LA TABLA DE PROVINCIAS (módulo 01): 24 filas, dos columnas
#     codigo_provincia   provincia
#     "01"               Azuay
#     "02"               Bolívar
provincias = gi.listar_provincias()

# Ordenar por nombre
provincias = provincias.sort_values(
    "provincia",                                               # la columna por la que se ordena
    key=lambda s: s.str.normalize("NFKD"),                     # key: compara sin tildes ni ñ («Cañar» como «Canar»);
)                                                              #      sin esto, Carchi saldría antes que Cañar

nombres_provincias = provincias["provincia"].tolist()          # solo los nombres: ["Azuay", "Bolívar", …]
lugar_pichincha = nombres_provincias.index("Pichincha")        # en qué lugar de la lista está (se cuenta desde 0)

with st.sidebar:                                               # todo lo de adentro va a la barra de la izquierda
    st.markdown("## 🧭 Filtros")
    # st.selectbox: una lista desplegable. Devuelve lo elegido, por ejemplo "Pichincha"
    provincia = st.selectbox(
        "Provincia",                                           # etiqueta: el texto que se ve encima
        nombres_provincias,                                    # opciones: lo que se puede elegir
        index=lugar_pichincha,                                 # index: cuál viene elegida al abrir (su lugar en la lista).
    )                                                          #        Sin index abriría en Azuay, la primera (lugar 0)

# La fila de la provincia elegida, y de ella su código
fila_provincia = provincias[provincias["provincia"] == provincia]   # una tabla de UNA fila
codigo_provincia = fila_provincia["codigo_provincia"].iloc[0]       # .iloc[0]: el valor de esa fila → "17"

# Los incidentes de esa provincia: las filas cuyo codigo_provincia es "17" (en Pichincha, 38 131)
seleccion = incidentes[incidentes["codigo_provincia"] == codigo_provincia]

# ── 1.2 El cantón ────────────────────────────────────────────────────────────────────────────
# 🗂️ LA TABLA DE CANTONES de la provincia ELEGIDA (en Pichincha, 8 filas), ya en orden. Dos columnas:
#     codigo   nombre
#     "1702"   Cayambe
#     "1703"   Mejia
cantones = gb.opciones_cantones(provincia)

with st.sidebar:
    canton = st.selectbox(
        "Cantón",                                              # etiqueta
        ["Todos"] + cantones["nombre"].tolist(),               # opciones: "Todos" primero, después los cantones.
    )                                                          # Sin index: abre en la primera, "Todos"

if canton != "Todos":                                          # si eligió un cantón, se filtra otra vez
    fila_canton = cantones[cantones["nombre"] == canton]       # la fila del cantón elegido
    codigo_canton = fila_canton["codigo"].iloc[0]              # Quito → "1701"
    seleccion = seleccion[seleccion["codigo_canton"] == codigo_canton]

# El nombre del lugar para los títulos de abajo: el cantón, si eligió uno; si no, la provincia
if canton == "Todos":
    zona = provincia
else:
    zona = canton

# ── 1.3 El delito ────────────────────────────────────────────────────────────────────────────
# value_counts(): cada delito y cuántas veces aparece, del más frecuente al menos. En Pichincha:
#     ROBO A PERSONAS   8 573
#     HURTO             6 661
frecuencia = seleccion["delito"].value_counts()
delitos_en_orden = frecuencia.index.tolist()                   # solo los nombres, en ese orden

with st.sidebar:
    delito = st.selectbox(
        "Delito",                                              # etiqueta
        ["Todos"] + delitos_en_orden,                          # opciones: "Todos" y los delitos, del más frecuente al menos
        format_func=str.capitalize,                            # format_func: cambia solo cómo SE VE cada opción
    )                                                          # (ROBO A MOTOS → Robo a motos); devuelve el texto
                                                               # original, "ROBO A MOTOS", y con ese se filtra

if delito != "Todos":
    seleccion = seleccion[seleccion["delito"] == delito]

# ── 1.4 ¿Quedó algo? ─────────────────────────────────────────────────────────────────────────
if seleccion.empty:                                            # .empty: True si no quedó ninguna fila
    st.info("No hay incidentes con estos filtros.")
    st.stop()                                                  # st.stop(): no dibuja nada de lo que sigue

cantidad = f"{len(seleccion):,}".replace(",", " ")             # 38131 → "38,131" → "38 131"
st.sidebar.caption(f"📍 {zona}: {cantidad} incidentes")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · LAS CIFRAS DE LO QUE QUEDÓ
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.columns(3)        tres columnas; una tarjeta en cada una
#   st.metric            el número grande; delta = la nota de abajo; chart_data = la mini-tendencia
# 👀 Qué mirar: cambie el delito: los tres números cambian.
# ══════════════════════════════════════════════════════════════════════════════════════════════

# Incidentes por mes, de enero (1) a diciembre (12)
por_mes = seleccion["fecha"].dt.month.value_counts()           # .dt.month: el mes de cada fecha; value_counts: cuántos en cada mes
por_mes = por_mes.reindex(
    range(1, 13),                                              # los 12 meses, en orden: 1, 2, …, 12
    fill_value=0,                                              # fill_value: un mes sin incidentes queda en 0
)

# Incidentes por hora: de "19:30" se toman los 2 primeros caracteres, "19"
por_hora = seleccion["hora"].str[:2].value_counts()            # cuántos en cada hora; la hora con más queda primera
hora_pico = por_hora.index[0]                                  # la primera: la hora con más incidentes, por ejemplo "10"
parte_pico = por_hora.iloc[0] / len(seleccion)                 # qué parte del total pasa en esa hora, por ejemplo 0,08

k1, k2, k3 = st.columns(3)                                     # tres columnas del mismo ancho

# st.metric: una tarjeta con un número grande
k1.metric(
    "Incidentes en 2014",                                      # etiqueta: el texto de arriba
    cantidad,                                                  # valor: el número grande ("38 131")
    border=True,                                               # border: un marco alrededor de la tarjeta
    chart_data=por_mes.tolist(),                               # chart_data: los 12 valores de la mini-tendencia
    chart_type="area",                                         # chart_type: "line", "area" o "bar"
)
k2.metric(
    "Por día",                                                 # etiqueta
    f"{len(seleccion) / 365:.1f}",                             # valor: incidentes ÷ 365 días, con un decimal
    border=True,                                               # border
)
k3.metric(
    "Hora pico",                                               # etiqueta
    f"{hora_pico}:00 h",                                       # valor: "10:00 h"
    f"{parte_pico:.0%} del total",                             # delta: la nota de abajo ("8% del total")
    delta_color="off",                                         # delta_color: "off" la deja en gris (sin verde ni rojo)
    border=True,                                               # border
)


# # ══════════════════════════════════════════════════════════════════════════════════════════════
# # BLOQUE 3 · GRÁFICOS Y TABLA
# # ──────────────────────────────────────────────────────────────────────────────────────────────
# # 📖 Qué es cada cosa:
# #   st.bar_chart / st.line_chart   los gráficos rápidos del paso 1, ahora con los datos de verdad
# #   st.dataframe + ProgressColumn  la tabla con una barra dentro de cada celda
# # 👀 Qué mirar: elija un cantón: la tabla pasa de cantones a parroquias.
# # ══════════════════════════════════════════════════════════════════════════════════════════════

# g1, g2, g3 = st.columns(3)

# # Los 8 delitos más frecuentes, como tabla de dos columnas. Se arma en tres pasos:
# #   1. la columna delito, una fila por incidente:   ROBO A PERSONAS, HURTO, HURTO, …
# #   2. value_counts() la resume: cada delito UNA vez, con cuántas veces aparece (de más a menos)
# #   3. pd.DataFrame pone eso en una tabla de dos columnas con nombre
# #     delito            incidentes
# #     Robo a personas   8573
# #     Hurto             6661
# nombres_delito = seleccion["delito"].str.capitalize()          # 1 · ROBO A MOTOS → Robo a motos
# conteo_delito = nombres_delito.value_counts().head(8)          # 2 · los 8 más frecuentes y cuántos hay
# delitos = pd.DataFrame({                                       # 3 · la tabla, columna por columna
#     "delito": conteo_delito.index,                             #     .index: los nombres  (Robo a personas, Hurto, …)
#     "incidentes": conteo_delito.values,                        #     .values: los números (8573, 6661, …)
# })

# g1.markdown("**Los delitos que más se repiten**")
# # st.bar_chart: un gráfico de barras
# g1.bar_chart(
#     delitos,                                                   # data: la tabla de arriba
#     x="delito",                                                # x: la columna de las categorías
#     y="incidentes",                                            # y: la columna de los números
#     horizontal=True,                                           # horizontal: barras acostadas (se leen mejor los nombres largos)
#     sort="-incidentes",                                        # sort: el signo − ordena de la más larga a la más corta
#     color=COLOR,                                               # color: el color de las barras
#     x_label="",                                                # x_label: el título del eje (vacío = sin título)
#     y_label="",                                                # y_label
# )

# g2.markdown("**Mes a mes (1 = enero)**")
# # st.line_chart: un gráfico de líneas
# g2.line_chart(
#     por_mes,                                                   # data: los 12 meses del bloque 2
#     color=COLOR,                                               # color de la línea
#     x_label="",                                                # x_label: sin título
#     y_label="",                                                # y_label: sin título
# )

# # La tabla de la derecha: por cantón si no eligió cantón; por parroquia si eligió uno
# if canton == "Todos":
#     unidad = "canton"                                          # el nombre de la columna en los incidentes
#     titulo = "cantón"                                          # cómo se escribe en el título
# else:
#     unidad = "parroquia"
#     titulo = "parroquia"

# # Cuántos incidentes en cada cantón (o parroquia). Los mismos tres pasos de la tabla de delitos:
# #   1. la columna canton, una fila por incidente:   QUITO, QUITO, MEJIA, QUITO, …   (38 131 filas)
# #   2. value_counts() la resume: cada cantón UNA vez, con cuántos incidentes tiene (de más a menos)
# #          Quito       34821
# #          Rumiñahui   1409
# #   3. pd.DataFrame pone eso en una tabla de dos columnas con nombre
# #          Lugar       Incidentes
# #          Quito       34821
# #          Rumiñahui   1409
# nombres_lugar = seleccion[unidad].str.title()                  # 1 · QUITO → Quito (solo cambia cómo se ve)
# conteo_lugar = nombres_lugar.value_counts()                    # 2 · cuántos en cada uno, de más a menos
# tabla = pd.DataFrame({                                         # 3 · la tabla, columna por columna
#     "Lugar": conteo_lugar.index,                               #     .index: los nombres  (Quito, Rumiñahui, …)
#     "Incidentes": conteo_lugar.values,                         #     .values: los números (34821, 1409, …)
# })

# # Para la barra de cada celda: el número más alto de la tabla será la barra llena
# maximo = int(tabla["Incidentes"].max())                        # en Pichincha, 34821 (Quito)

# g3.markdown(f"**Por {titulo}**")
# # st.dataframe: una tabla que se puede ordenar y recorrer
# g3.dataframe(
#     tabla,                                                     # data: la tabla de arriba
#     hide_index=True,                                           # hide_index: no mostrar la columna 0, 1, 2…
#     height=300,                                                # height: alto en píxeles (si hay más filas, se recorre)
#     column_config={                                            # column_config: cómo se ve cada columna
#         "Incidentes": st.column_config.ProgressColumn(         # ProgressColumn: una barra dentro de la celda
#             format="%d",                                       # format: "%d" muestra el número entero
#             max_value=maximo,                                  # max_value: con este valor la barra queda llena
#         ),
#     },
# )


# # ══════════════════════════════════════════════════════════════════════════════════════════════
# # BLOQUE 4 · EL MAPA, CON LAS FUNCIONES DEL MÓDULO 02
# # ──────────────────────────────────────────────────────────────────────────────────────────────
# # 📖 Qué es cada cosa:
# #   go.mapa_de_puntos   cada incidente en su lugar; con muchos, una muestra fija (maximo=2000)
# #   go.mapa_de_grupos   al alejarse, los puntos se juntan en un número
# #   go.mapa_de_calor    una mancha que se intensifica donde hay más incidentes
# #   st_folium           pone el mapa de folium en la página, con el fondo de OpenStreetMap
# # 👀 Qué mirar: las mismas funciones del cuaderno del módulo 02; aquí solo se elige cuál usar.
# # ✏️ Pruebe: cambie maximo=2000 por 500, o height=480 por 700.
# # ══════════════════════════════════════════════════════════════════════════════════════════════

# st.markdown(f"#### 🗺️ Dónde pasan · {zona}")
# # st.radio: botones redondos; se elige uno. Devuelve el texto elegido, por ejemplo "Puntos"
# forma = st.radio(
#     "Forma del mapa",                                          # etiqueta
#     ["Puntos", "Grupos", "Calor"],                             # opciones
#     horizontal=True,                                           # horizontal: en fila, no uno debajo del otro
# )

# if forma == "Puntos":
#     mapa = go.mapa_de_puntos(
#         seleccion,                                             # los incidentes que quedaron
#         maximo=2000,                                           # maximo: con más, dibuja una muestra fija de 2 000
#     )                                                          # (un color por delito; cada uno se prende y apaga)
# elif forma == "Grupos":
#     mapa = go.mapa_de_grupos(seleccion)                        # los incidentes que quedaron
# else:
#     mapa = go.mapa_de_calor(seleccion)                         # los incidentes que quedaron

# # st_folium: pone el mapa de folium en la página
# st_folium(
#     mapa,                                                      # el mapa de arriba
#     height=480,                                                # height: alto en píxeles
#     use_container_width=True,                                  # use_container_width: ocupa todo el ancho
#     returned_objects=[],                                       # returned_objects: [] = mover el mapa NO vuelve a
# )                                                              # ejecutar la página (si no, cada arrastre recarga)


# # ══════════════════════════════════════════════════════════════════════════════════════════════
# # BLOQUE 5 · UNA PREGUNTA A CLAUDE CON LAS CIFRAS DE LA PANTALLA (con LangChain)
# # ──────────────────────────────────────────────────────────────────────────────────────────────
# # 📖 Qué es cada cosa (lo mismo que se usa en el módulo 05):
# #   ficha                 un texto corto con las cifras de lo que quedó: es lo ÚNICO que ve Claude
# #   ChatPromptTemplate    la pregunta con un HUECO entre llaves, {ficha}; se llena al preguntar
# #   ChatAnthropic         Claude dentro de LangChain; lee ANTHROPIC_API_KEY del .env
# #   plantilla | modelo    la CADENA: la plantilla arma la pregunta y se la pasa a Claude
# #   .stream(...)          llena el hueco y pregunta; la respuesta llega en pedazos, mientras se escribe
# #   st.status             la caja que muestra los pasos mientras Claude trabaja
# #   st.write_stream       escribe cada pedazo apenas llega, como si Claude tecleara
# #   st.toast              un aviso en la esquina cuando termina
# #   sin clave             la página no falla: muestra la pregunta que se habría enviado
# # 👀 Qué mirar: cambie de zona y vuelva a preguntar: la respuesta cambia con las cifras.
# # ══════════════════════════════════════════════════════════════════════════════════════════════

# # La ficha: lo único que ve Claude. Por ejemplo:
# #   "Pichincha, todos: 38131 incidentes en 2014, hora pico 10:00, por mes [3365, 2925, …]."
# ficha = (
#     f"{zona}, {delito.lower()}: {len(seleccion)} incidentes en 2014, "
#     f"hora pico {hora_pico}:00, por mes {por_mes.tolist()}."
# )

# # 1 · La plantilla: dos mensajes. El de "system" dice QUIÉN responde y CÓMO; el de "human", QUÉ se pregunta.
# plantilla = ChatPromptTemplate.from_messages([
#     ("system", "Explicas cifras de seguridad a un alcalde, en tres frases simples y sin tecnicismos."),
#     ("human", "¿Qué dicen estas cifras? {ficha}"),             # {ficha}: el hueco que se llena al preguntar
# ])

# st.markdown("#### 🤖 Pregúntele a Claude")
# if st.button("✍️ ¿Qué dicen estas cifras? (Claude)"):
#     if os.environ.get("ANTHROPIC_API_KEY"):                    # ¿hay clave en el .env?
#         # ── La parte divertida: se VE trabajar a Claude ──────────────────────────────────────
#         # st.status: una caja que dice qué está pasando. Lo que se escribe adentro aparece como
#         # una lista de pasos; al final la caja cambia de título y se pone verde.
#         with st.status(
#             "🤖 Claude está leyendo las cifras…",              # label: el título de la caja mientras trabaja
#             expanded=True,                                     # expanded: abierta, para ver los pasos
#         ) as estado:                                           # estado: la caja, para cambiarla al final
#             st.write(f"📋 Armando la pregunta con las cifras de {zona}…")
#             time.sleep(0.6)                                    # una pausa corta, solo para que se alcance a leer

#             # 2 · El modelo
#             modelo = ChatAnthropic(
#                 model=os.environ["MODELO_ESPECIALISTA"],       # model: qué modelo responde; sale del .env
#                 max_tokens=400,                                # max_tokens: el largo máximo (400 tokens ≈ 300 palabras)
#                 thinking={"type": "disabled"},                 # thinking: que responda directo, sin «pensar» antes.
#             )                                                  # Si piensa, gasta los 400 tokens pensando y responde vacío
#             # 3 · La cadena: plantilla → modelo
#             cadena = plantilla | modelo

#             st.write("📨 Enviándole la pregunta a Claude…")
#             time.sleep(0.6)
#             st.write("✍️ Claude está escribiendo:")

#             # 4 · Preguntar, pero con .stream en lugar de .invoke: la respuesta llega en PEDAZOS
#             #     (unas pocas palabras cada uno) a medida que Claude la escribe, no toda al final.
#             pedazos = cadena.stream(
#                 {"ficha": ficha},                              # el diccionario que llena el hueco {ficha}
#             )

#             # Cada pedazo es un mensaje; de cada uno solo interesa su texto (.text).
#             # Esta función los entrega uno por uno (yield = «entregue este y siga con el próximo»).
#             def solo_el_texto():
#                 for pedazo in pedazos:
#                     yield pedazo.text

#             # st.write_stream: escribe en la página cada pedazo apenas llega, como si tecleara
#             st.write_stream(solo_el_texto())

#             estado.update(
#                 label="✅ Claude respondió",                   # label: el nuevo título de la caja
#                 state="complete",                              # state: "complete" la pone verde
#                 expanded=True,                                 # expanded: sigue abierta para leer la respuesta
#             )
#         # st.toast: un aviso que aparece un momento en la esquina (se ve aunque la página esté arriba)
#         st.toast(
#             "Claude ya respondió: baje para leerlo",           # el texto del aviso
#             icon="🤖",                                         # icon: el dibujito del aviso
#         )
#     else:
#         # Sin clave: se muestra la pregunta ya llena, tal como la recibiría Claude
#         mensajes = plantilla.invoke({"ficha": ficha}).to_messages()
#         st.info(f"Sin clave en el .env. Esto es lo que vería Claude: {mensajes[1].content}")


# # # ══════════════════════════════════════════════════════════════════════════════════════════════
# # # BLOQUE 6 · LLEVARSE LOS DATOS
# # # ──────────────────────────────────────────────────────────────────────────────────────────────
# # # 📖 st.download_button: un botón que baja un archivo
# # # 👀 Qué mirar: ábralo en Excel: son exactamente las filas que quedaron con los filtros.
# # # ══════════════════════════════════════════════════════════════════════════════════════════════

# # sin_punto = seleccion.drop(columns="geometry")                 # el CSV lleva la tabla, sin la columna del punto
# # archivo = sin_punto.to_csv(index=False).encode("utf-8")        # la tabla como texto CSV; utf-8: tildes y ñ bien

# # st.download_button(
# #     "⬇️ Bajar las filas filtradas (CSV)",                       # etiqueta: el texto del botón
# #     archivo,                                                   # data: lo que se baja (el archivo de arriba)
# #     file_name=f"incidentes_{zona}.csv",                        # file_name: el nombre con que se guarda
# #     mime="text/csv",                                           # mime: el tipo de archivo
# #     on_click="ignore",                                         # on_click: "ignore" = bajar NO vuelve a ejecutar la página
# # )
