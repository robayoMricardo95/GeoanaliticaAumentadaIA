"""Paso 1 · El catálogo: los elementos de Streamlit que más se usan, uno por bloque.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_1_elementos.py

Qué es: una página a propósito DESORDENADA. No cuenta ninguna historia ni usa datos reales; muestra
las piezas sueltas con las que se arma cualquier tablero: textos, mensajes, botones, selectores,
deslizadores, tablas, indicadores, gráficos, mapas, la barra lateral, descargas, una ventana
emergente y un pedazo que se actualiza solo. En el paso 2 estas piezas se conectan con los datos.

CÓMO LEER ESTE ARCHIVO
    Cada BLOQUE es una parte de la página. Su encabezado dice qué es cada función (📖), qué mirar
    en la página (👀) y qué probar (✏️).
    🗂️ Cada tabla trae, encima, sus columnas y dos filas de ejemplo.
    🔧 Cada función va con UN parámetro por línea y, al lado, para qué sirve. No hace falta
       saberse los parámetros de memoria: están escritos ahí.

LA REGLA DE ORO DE STREAMLIT
    Cada vez que alguien toca algo (un botón, un selector, un deslizador), Streamlit vuelve a
    ejecutar ESTE ARCHIVO COMPLETO, de arriba abajo. Por eso el orden de las líneas es el orden de
    la página, y por eso existen la caché (paso 2) y la memoria de la sesión (bloque 12).
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LA PÁGINA VACÍA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   import streamlit as st   la librería que convierte un archivo de Python en una página web
#   st.set_page_config       el nombre de la pestaña, el ícono y el ancho; SIEMPRE la primera orden
#   st.title                 el título grande (uno por página)
# 👀 Qué mirar: la pestaña del navegador dice «Catálogo» con el ícono 🧰.
# ══════════════════════════════════════════════════════════════════════════════════════════════

import time                                                    # para mostrar la hora (bloques 3 y 12)

import folium                                                  # el tercer mapa (bloque 9), el de los cuadernos
import pandas as pd                                            # tablas
import pydeck as pdk                                           # el segundo mapa (bloque 9)
import streamlit as st                                         # la librería del tablero
from streamlit_folium import st_folium                         # pone un mapa de folium dentro de la página

st.set_page_config(
    page_title="Catálogo",                                     # page_title: el texto de la pestaña del navegador
    page_icon="🧰",                                            # page_icon: el ícono de la pestaña
    layout="wide",                                             # layout: "wide" usa todo el ancho; "centered", una columna angosta
)
st.title("🧰 El catálogo de Streamlit")                        # el título grande
st.caption("Paso 1 · las piezas sueltas, sin orden y con datos de juguete")   # una nota gris pequeña


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · TEXTOS: tamaños, colores y énfasis
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.header / st.subheader   títulos de sección (grande / mediano); bajo cada uno, una idea
#   st.markdown                texto con formato: **negrita**, *cursiva*, listas y enlaces
#   # … ######                 en markdown, de 1 a 6 almohadillas = de más grande a más chico
#   :red[texto]                color de letra (red, orange, green, blue, violet, gray, rainbow)
#   :blue-background[texto]    color de fondo, como un resaltador
#   st.badge                   una etiqueta de color, como las de un correo
#   st.divider                 una línea horizontal para separar
# 👀 Qué mirar: la jerarquía. Título > encabezado > subtítulo > texto > nota.
# ✏️ Pruebe: cambie :red por :green y guarde.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("1 · Textos")                                        # título de sección
st.subheader("Tamaños, colores y énfasis")                     # un nivel más abajo
st.markdown("Un párrafo con **negrita**, *cursiva*, `código` y un [enlace](https://streamlit.io).")   # [texto](dirección) = enlace
st.markdown("# Un título de nivel 4 ")                      # 4 almohadillas
st.markdown("##### y uno de nivel 5")                          # 5 almohadillas: más chico
st.markdown("Colores: :red[peligro] · :orange[atención] · :green[bien] · :blue[dato] · :rainbow[arcoíris]")
st.markdown("Resaltados: :red-background[robo] · :blue-background[Pichincha] · :green-background[en verde]")
st.badge(
    "Nuevo",                                                   # el texto de la etiqueta
    icon="✨",                                                 # icon: un emoji delante
    color="violet",                                            # color: blue, green, orange, red, violet, gray
)
st.markdown("- primera viñeta\n- segunda viñeta\n    - una viñeta adentro")   # «- » al inicio = viñeta; 4 espacios = un nivel adentro
st.divider()                                                   # la línea que cierra cada bloque


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · MENSAJES: avisarle algo al usuario
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.success   caja verde: algo salió bien
#   st.info      caja azul: un dato o una ayuda
#   st.warning   caja amarilla: cuidado, falta algo
#   st.error     caja roja: algo falló
# 👀 Qué mirar: el color dice la intención antes de leer el texto.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("2 · Mensajes")
# # Las cuatro cajas reciben lo mismo: el texto y, con icon=, un emoji propio. Solo cambia el color.
st.success(
    "Los datos se leyeron bien.",                              # el texto
    icon="✅",                                                 # icon: el emoji de la caja
)
st.info("Los incidentes de este curso son simulados.", icon="ℹ️")             # azul: un dato
st.warning("Falta la población de Galápagos: la tasa no se calcula.", icon="⚠️")   # amarillo: cuidado
st.error("No se encontró el archivo de cajeros.", icon="🚨")                   # rojo: algo falló
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · BOTONES E INTERRUPTORES: la regla de oro en vivo
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.button     devuelve True SOLO en la ejecución del clic; en la siguiente vuelve a False
#   st.toggle     un interruptor sí / no que se queda prendido
#   st.checkbox   lo mismo, con casilla
#   st.toast      un aviso flotante abajo a la derecha que desaparece solo
#   st.columns(2) dos columnas lado a lado; cada una se usa como si fuera la página (izquierda.button…)
# 👀 Qué mirar: la hora cambia con CADA clic. Prueba de que se ejecuta todo el archivo otra vez.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("3 · Botones e interruptores")
st.write("Esta página se ejecutó a las", time.strftime("%H:%M:%S"))   # st.write: muestra lo que le den; la hora cambia en cada clic

izquierda, derecha = st.columns(2)                             # 2 columnas del mismo ancho

if izquierda.button(
    "Saludar",                                                 # etiqueta: el texto del botón
    type="primary",                                            # type: "primary" = de color (el botón principal); "secondary" = gris
):
    izquierda.write("👋 ¡Hola! (si toca otra cosa, este saludo desaparece)")
    st.toast(
        "Botón presionado",                                    # el texto del aviso
        icon="🔔",                                             # icon: el emoji del aviso
    )

modo_noche = derecha.toggle("Modo noche")                      # etiqueta; devuelve True / False y se queda prendido
if modo_noche:
    derecha.write("🌙 prendido")
else:
    derecha.write("☀️ apagado")
acepto = derecha.checkbox("Acepto los términos")               # igual que el interruptor, con casilla: True / False
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · SELECTORES: elegir de una lista
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.selectbox           una lista desplegable: se elige UNO
#   st.multiselect         una lista donde se eligen VARIOS (aparecen como etiquetas)
#   st.radio               botones redondos: se elige uno
#   st.pills               píldoras: se ven todas las opciones a la vez (uno o varios)
#   st.segmented_control   botones pegados, como un interruptor de varias posiciones
# 👀 Qué mirar: la lista de provincias va en ORDEN ALFABÉTICO (regla del curso). Los delitos,
#    en cambio, van del MÁS FRECUENTE al menos frecuente: es lo que el usuario busca primero.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("4 · Selectores")
PROVINCIAS = sorted(["Pichincha", "Guayas", "Azuay", "Manabí", "Loja", "El Oro"])   # sorted: siempre alfabético
DELITOS = ["Robo a personas", "Robo a domicilio", "Robo de carros", "Robo a motos"]   # ya van por frecuencia
lugar_pichincha = PROVINCIAS.index("Loja")                # en qué lugar de la lista está (se cuenta desde 0)

c1, c2, c3 = st.columns(3)

provincia = c1.selectbox(
    "Provincia",                                               # etiqueta: el texto de encima
    PROVINCIAS,                                                # opciones: lo que se puede elegir
    index=lugar_pichincha,                                     # index: cuál viene elegida al abrir (su lugar en la lista)
)                                                              # devuelve UNA: "Pichincha"
delitos = c2.multiselect(
    "Delitos",                                                 # etiqueta
    DELITOS,                                                   # opciones
    default=DELITOS[:2],                                       # default: las que vienen elegidas (aquí, las 2 primeras)
)                                                              # devuelve una LISTA: ["Robo a personas", "Robo a domicilio"]
nivel = c3.radio(
    "Nivel",                                                   # etiqueta
    ["Provincia", "Cantón", "Parroquia"],                      # opciones
    horizontal=True,                                           # horizontal: en fila, no una debajo de otra
)
franja = st.pills(
    "Franja del día",                                          # etiqueta
    ["🌅 Mañana", "🌞 Tarde", "🌆 Noche", "🌙 Madrugada"],      # opciones: se ven todas
    selection_mode="multi",                                    # selection_mode: "multi" = varias; "single" = una
    default=["🌆 Noche"],                                      # default: las que vienen elegidas
)
vista = st.segmented_control(
    "Vista",                                                   # etiqueta
    ["Mapa", "Tabla", "Gráfico"],                              # opciones: botones pegados
    default="Mapa",                                            # default: la que viene elegida
)
# # Cada selector devolvió una variable; con ellas el resto del tablero filtra (eso se hace en el paso 2)
st.write(f"Eligió **{provincia}**, {len(delitos)} delitos, nivel **{nivel}**, franjas {franja} y vista **{vista}**.")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · DESLIZADORES E INTERVALOS: elegir un número o un rango
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.slider            un número; si value trae DOS números, un intervalo (desde, hasta)
#   st.select_slider     el deslizador con valores de texto (meses)
#   st.number_input      escribir un número con botones + y −
#   st.date_input        un calendario
# 👀 Qué mirar: el intervalo devuelve una pareja (desde, hasta).
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("5 · Deslizadores e intervalos")
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
c1, c2 = st.columns(2)

metros = c1.slider(
    "Metros alrededor del colegio",                            # etiqueta
    100,                                                       # mínimo
    1000,                                                      # máximo
    value=300,                                                 # value: dónde arranca (UN número → devuelve un número)
    step=50,                                                   # step: de cuánto en cuánto se mueve
)
hora_desde, hora_hasta = c1.slider(
    "Horas del día",                                           # etiqueta
    0,                                                         # mínimo
    23,                                                        # máximo
    value=(7, 13),                                             # value con DOS números → devuelve un intervalo (desde, hasta)
)
mes_desde, mes_hasta = c2.select_slider(
    "Meses",                                                   # etiqueta
    options=MESES,                                             # options: los valores de texto, en orden
    value=("Mar", "Ago"),                                      # value: el intervalo con que arranca
)
cantidad = c2.number_input(
    "¿Cuántos mostrar?",                                       # etiqueta
    min_value=1,                                               # min_value: el más chico permitido
    max_value=20,                                              # max_value: el más grande permitido
    value=5,                                                   # value: con cuál arranca
)
fecha = c2.date_input("Fecha del informe")                     # etiqueta; sin value, abre en hoy
st.write(f"{metros} m · de {hora_desde}:00 a {hora_hasta}:00 · de {mes_desde} a {mes_hasta} · top {cantidad} · {fecha}")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · TABLAS: mostrar, ordenar, decorar y editar
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.dataframe       la tabla interactiva: ordenar con clic en el encabezado, buscar, ampliar
#                      y descargar en CSV (íconos arriba a la derecha de la tabla)
#   column_config      cómo se ve cada columna: números con formato, barras, porcentajes
#   ProgressColumn     una barra dentro de la celda
#   st.data_editor     la tabla que el usuario PUEDE EDITAR (útil para metas o comentarios)
# 👀 Qué mirar: las barras dentro de la tabla se leen más rápido que los números.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("6 · Tablas")
# 🗂️ LA TABLA DE JUGUETE (datos INVENTADOS): 6 filas, 4 columnas
#     provincia   incidentes   tasa    cajeros_en_verde
#     Azuay       4200         512.4   0.92
#     El Oro      3900         601.2   0.88
juguete = pd.DataFrame({
    "provincia": ["Azuay", "El Oro", "Guayas", "Loja", "Manabí", "Pichincha"],
    "incidentes": [4200, 3900, 21800, 1500, 7400, 18300],
    "tasa": [512.4, 601.2, 498.7, 289.0, 486.1, 581.3],
    "cajeros_en_verde": [0.92, 0.88, 0.95, 0.81, 0.77, 0.97],
})

st.dataframe(
    juguete,                                                   # data: la tabla
    hide_index=True,                                           # hide_index: sin la columna 0, 1, 2…
    width="stretch",                                           # width: "stretch" usa todo el ancho
    column_config={                                            # column_config: {columna: cómo se ve}
        "provincia": "Provincia",                              #   solo un texto = cambiar el título
        "incidentes": st.column_config.NumberColumn(           #   NumberColumn: un número
            "Incidentes",                                      #     el título de la columna
            format="%d",                                       #     format: "%d" = entero, sin decimales
        ),
        "tasa": st.column_config.ProgressColumn(               #   ProgressColumn: una barra dentro de la celda
            "Tasa por 100 000",                                #     el título
            format="%.0f",                                     #     format: "%.0f" = sin decimales
            min_value=0,                                       #     min_value: la barra vacía
            max_value=700,                                     #     max_value: la barra llena
        ),
        "cajeros_en_verde": st.column_config.ProgressColumn(
            "Cajeros en verde",                                #     el título
            format="percent",                                  #     format: "percent" = 0.92 se ve como 92 %
            min_value=0,                                       #     min_value
            max_value=1,                                       #     max_value: 1 = 100 %
        ),
    },
)

# # La tabla editable: la provincia, más dos columnas vacías para que el usuario escriba
para_editar = juguete[["provincia"]].assign(meta=0, comentario="")   # assign: agrega columnas (meta = 0, comentario vacío)
metas = st.data_editor(
    para_editar,                                               # data: la tabla que se puede editar
    hide_index=True,                                           # hide_index
    width="stretch",                                           # width
    key="metas",                                               # key: su nombre en la memoria (guarda lo que se escribió)
)                                                              # devuelve la tabla CON lo que escribió el usuario
st.write("Metas escritas:", int(metas["meta"].sum()))          # se usa como cualquier tabla: suma la columna meta
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 7 · INDICADORES: el número grande y su comparación
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.metric          la tarjeta: un número grande y, abajo, cuánto cambió (delta)
#   delta_color        "normal": subir verde · "inverse": subir rojo (incidentes) · "off": gris
# 👀 Qué mirar: «+12 %» en rojo en incidentes, «+3 %» en verde en cajeros. Mismo signo, distinto juicio.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("7 · Indicadores")
tendencia = [310, 290, 335, 360, 342, 401, 389, 420, 398, 445, 430, 470]   # 12 meses inventados
t1, t2, t3, t4 = st.columns(4)                                 # una tarjeta por columna

t1.metric(
    "Incidentes",                                              # etiqueta: el texto de arriba
    "Numero: 470",                                                     # valor: el número grande
    "+12 %",                                                   # delta: el cambio, abajo
    delta_color="inverse",                                     # delta_color: "inverse" = subir es MALO (rojo)
    border=True,                                               # border: un marco alrededor
    chart_data=tendencia,                                      # chart_data: los valores de la mini-tendencia
    chart_type="area",                                         # chart_type: "line", "area" o "bar"
    help="Frente al mes anterior (datos inventados).",         # help: el signo ? con esta explicación
)
t2.metric(
    "Cajeros en verde",                                        # etiqueta
    "92 %",                                                    # valor
    "+3 %",                                                    # delta
    border=True,                                               # border (sin delta_color: subir es bueno, verde)
    chart_data=[85, 87, 88, 90, 92],                           # chart_data
    chart_type="bar",                                          # chart_type: barritas
)
t3.metric(
    "Hora pico",                                               # etiqueta
    "19:00 h",                                                 # valor
    "18 % del total",                                          # delta: aquí es una nota, no un cambio
    delta_color="off",                                         # delta_color: "off" = gris, ni bueno ni malo
    border=True,                                               # border
)
t4.metric(
    "Puesto en el país",                                       # etiqueta
    "4.º de 24",                                               # valor
    "-2 puestos",                                              # delta: bajó dos puestos
    delta_color="inverse",                                     # delta_color: bajar de puesto aquí es BUENO (verde)
    border=True,                                               # border
)
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 8 · GRÁFICOS RÁPIDOS
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.bar_chart       barras (horizontal=True las acuesta: mejor para nombres largos)
#   st.line_chart      líneas: para el tiempo
#   st.area_chart      líneas con el área pintada; stack=True apila
#   st.scatter_chart   puntos: para ver si dos números se mueven juntos
#   menú ⋯ del gráfico guardar como PNG o SVG (sirve para el informe)
# 👀 Qué mirar: son rápidos, pero con poco control; para más control, extras/.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("8 · Gráficos rápidos")
# 🗂️ LA TABLA POR MES (inventada): 12 filas, 3 columnas
#     mes   Robo a personas   Robo a domicilio
#     Ene   310               186.0
#     Feb   290               174.0
por_mes = pd.DataFrame({
    "mes": MESES,
    "Robo a personas": tendencia,
    "Robo a domicilio": [t * 0.6 for t in tendencia],          # 60 % de la otra, para que se vean dos líneas
})

g1, g2 = st.columns(2)
g1.bar_chart(
    juguete,                                                   # data: la tabla de juguete del bloque 6
    x="provincia",                                             # x: la columna de las categorías
    y="incidentes",                                            # y: la columna de los números
    horizontal=True,                                           # horizontal: barras acostadas
    color="#ff6b35",                                           # color: uno para todas las barras
)
g2.line_chart(
    por_mes,                                                   # data: la tabla por mes
    x="mes",                                                   # x: el eje horizontal
    y=["Robo a personas", "Robo a domicilio"],                 # y: una LISTA de columnas = una línea por columna
    x_label="",                                                # x_label: el título del eje (vacío = sin título)
)
g3, g4 = st.columns(2)
g3.area_chart(
    por_mes,                                                   # data
    x="mes",                                                   # x
    y=["Robo a personas", "Robo a domicilio"],                 # y: dos áreas
    stack=True,                                                # stack: True = una encima de la otra (se suman)
)
g4.scatter_chart(
    juguete,                                                   # data
    x="tasa",                                                  # x: un número
    y="cajeros_en_verde",                                      # y: otro número
    size="incidentes",                                         # size: el tamaño de cada punto sale de esta columna
    color="#0f2742",                                           # color: uno para todos los puntos
)
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 9 · MAPAS RÁPIDOS: tres formas
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.map             el mapa de una línea: puntos sobre un fondo; necesita columnas de latitud
#                      y longitud en grados (EPSG:4326)
#   st.pydeck_chart    el mapa con más control: capas, fondo, inclinación y un texto al pasar el
#                      mouse (tooltip). Es la librería de extras/mapas_avanzados.py
#   pdk.Layer          una capa; "ScatterplotLayer" = un círculo por fila
#   pdk.ViewState      dónde mira la cámara: centro, acercamiento (zoom) e inclinación (pitch)
#   folium + st_folium el mapa de los cuadernos (módulos 01 a 03), con el fondo de OpenStreetMap,
#                      marcadores con ícono y ventanas al hacer clic. st_folium lo pone en la página
#   ¿cuál usar?        st.map para mirar rápido; folium para pocos puntos con detalle (decenas o
#                      cientos); pydeck para miles de puntos y para filtrar con clic
# 👀 Qué mirar: el primero no tiene nombres; en el segundo, pase el mouse por un punto (Ctrl +
#    arrastrar inclina el mapa); en el tercero, haga clic en un marcador y se abre su ventana.
# ✏️ Pruebe: cambie map_style="dark" por "light", o tiles="OpenStreetMap" por "CartoDB positron".
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("9 · Mapas rápidos")
# 🗂️ LA TABLA DE LUGARES: 3 lugares de Quito, 3 columnas (latitud y longitud en grados)
#     nombre               lat       lon
#     Plaza Grande         -0.2202   -78.5123
#     Parque La Carolina   -0.1832   -78.4842
lugares = pd.DataFrame({
    "nombre": ["Plaza Grande", "Parque La Carolina", "Estadio Olímpico Atahualpa"],
    "lat": [-0.2202, -0.1832, -0.1769],
    "lon": [-78.5123, -78.4842, -78.4767],
})
m1, m2, m3 = st.columns(3)

# Forma 1 · st.map: una línea y listo
with m1:
    st.markdown("**Con `st.map`: una línea**")
    st.map(
        lugares,                                               # data: la tabla
        latitude="lat",                                        # latitude: la columna de la latitud
        longitude="lon",                                       # longitude: la columna de la longitud
        size=250,                                              # size: el radio de cada punto, en metros
        color="#ff6b35",                                       # color: uno para todos (o el nombre de una columna)
        zoom=12,                                               # zoom: el acercamiento (más alto = más cerca)
    )

# Forma 2 · pydeck: se arma una capa, una cámara y se juntan en un Deck
with m2:
    st.markdown("**Con `pydeck`: nombres, fondo oscuro e inclinación**")
    puntos = pdk.Layer(
        "ScatterplotLayer",                                    # el tipo de capa: un círculo por fila
        data=lugares,                                          # data: la tabla
        get_position=["lon", "lat"],                           # get_position: [longitud, latitud], en ese orden
        get_fill_color=[255, 107, 53, 200],                    # get_fill_color: [rojo, verde, azul, transparencia], de 0 a 255
        get_radius=250,                                        # get_radius: el radio en metros
        pickable=True,                                         # pickable: el punto responde al mouse (para el tooltip)
    )
    camara = pdk.ViewState(
        latitude=-0.195,                                       # latitude: el centro de la vista
        longitude=-78.49,                                      # longitude
        zoom=12,                                               # zoom: el acercamiento
        pitch=45,                                              # pitch: la inclinación en grados (0 = desde arriba)
    )
    st.pydeck_chart(
        pdk.Deck(
            layers=[puntos],                                   # layers: la lista de capas
            initial_view_state=camara,                         # initial_view_state: la cámara de arriba
            map_style="dark",                                  # map_style: el fondo, "dark" o "light"
            tooltip={"text": "{nombre}"},                      # tooltip: el texto al pasar el mouse; {columna} = su valor
        ),
    )

# Forma 3 · folium, como en los cuadernos: el mapa se arma igual y st_folium lo muestra
with m3:
    st.markdown("**Con `folium`: OpenStreetMap y marcadores**")
    mapa = folium.Map(
        location=[-0.195, -78.49],                             # location: el centro, [latitud, longitud]
        zoom_start=13,                                         # zoom_start: el acercamiento al abrir
        tiles="OpenStreetMap",                                 # tiles: el fondo del mapa
    )
    for lugar in lugares.itertuples():                         # itertuples: recorre la tabla fila por fila
        marcador = folium.Marker(
            [lugar.lat, lugar.lon],                            # dónde va: [latitud, longitud]
            tooltip=lugar.nombre,                              # tooltip: el texto al pasar el mouse
            popup=f"<b>{lugar.nombre}</b>",                    # popup: la ventana que se abre con un clic (acepta HTML)
            icon=folium.Icon(
                color="orange",                                # color: el color del marcador
                icon="star",                                   # icon: el dibujo de adentro
            ),
        )
        marcador.add_to(mapa)                                  # add_to: lo pone en el mapa
    st_folium(
        mapa,                                                  # el mapa de arriba
        height=500,                                            # height: alto en píxeles
        use_container_width=True,                              # use_container_width: ocupa todo el ancho de la columna
        returned_objects=[],                                   # returned_objects: [] = mover el mapa NO vuelve a ejecutar la página
    )
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 10 · LA BARRA LATERAL
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.sidebar.xxx       cualquier elemento, pero en la barra de la izquierda
#   with st.sidebar:     o todo un grupo a la vez
#   key="…"              el nombre del elemento en la memoria; dos elementos no pueden llamarse igual
#   para qué             los filtros van a la izquierda; el contenido, al centro
# 👀 Qué mirar: la barra se esconde con la flecha « y la página gana espacio.
# ══════════════════════════════════════════════════════════════════════════════════════════════

with st.sidebar:                                               # todo lo que va adentro aparece a la izquierda
    st.markdown("## 10 · 🎛️ Filtros")
    st.selectbox(
        "Provincia ",                                          # etiqueta (el espacio final evita repetir la del bloque 4)
        PROVINCIAS,                                            # opciones
        key="provincia_lateral",                               # key: su nombre propio en la memoria
    )
    st.slider(
        "Metros",                                              # etiqueta
        100,                                                   # mínimo
        1000,                                                  # máximo
        300,                                                   # el valor con que arranca
        key="metros_lateral",                                  # key: distinto del deslizador del bloque 5
    )
    st.caption("Así se verán los filtros en los pasos 2 y 3.")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 11 · DESCARGAS: llevarse los datos
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   st.download_button        un botón que baja un archivo
#   .to_csv(index=False)      la tabla como texto CSV (se abre en Excel)
#   .encode("utf-8")          el texto convertido en bytes, con tildes y eñes bien guardadas
# 👀 Qué mirar: el archivo baja con el nombre que se le dio.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("11 · Descargas")
d1, d2 = st.columns(2)

tabla_csv = juguete.to_csv(index=False).encode("utf-8")        # la tabla del bloque 6, como archivo CSV
d1.download_button(
    "⬇️ La tabla en CSV",                                       # etiqueta: el texto del botón
    tabla_csv,                                                 # data: lo que se baja
    file_name="provincias_juguete.csv",                        # file_name: el nombre con que se guarda
    mime="text/csv",                                           # mime: el tipo de archivo
)

nota = "# Nota\n\nTodo bien en el catálogo.\n".encode("utf-8")   # cualquier texto también se puede bajar
d2.download_button(
    "⬇️ Una nota en Markdown",                                  # etiqueta
    nota,                                                      # data
    file_name="nota.md",                                       # file_name
    mime="text/markdown",                                      # mime: Markdown
)


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 12 · UNA VENTANA EMERGENTE Y UN PEDAZO QUE SE ACTUALIZA SOLO
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 📖 Qué es cada cosa:
#   @st.dialog("título")      una función que se abre como ventana encima de la página
#   @st.fragment              una parte que se vuelve a ejecutar SOLA, sin el resto del archivo
#                             (más rápido: tocar algo adentro no recalcula toda la página)
#   st.session_state          la memoria de la sesión: lo que se guarda ahí sobrevive a cada clic
#   st.rerun()                vuelve a ejecutar la página en ese mismo momento
# 👀 Qué mirar: el contador del fragmento cambia, pero la hora del bloque 3 NO.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("12 · Ventana emergente y fragmento")


@st.dialog("📌 Guardar esta vista")                            # el título de la ventana
def guardar_vista():
    nombre = st.text_input(
        "Nombre de la vista",                                  # etiqueta
        "Pichincha de noche",                                  # el texto con que arranca la caja
    )
    if st.button("Guardar"):
        st.session_state["vista_guardada"] = nombre            # se guarda en la memoria: sobrevive al cerrar la ventana
        st.rerun()                                             # cierra la ventana y vuelve a dibujar


@st.fragment                                                   # solo esta función se vuelve a ejecutar
def contador_rapido():
    if "rapido" not in st.session_state:                       # la primera vez: el contador en 0
        st.session_state["rapido"] = 0
    if st.button("Sumar dentro del fragmento"):
        st.session_state["rapido"] += 1
    st.write(f"Fragmento: {st.session_state['rapido']} · hora del fragmento {time.strftime('%H:%M:%S')}")


# Las líneas finales USAN las dos funciones: el botón abre la ventana; el mensaje verde muestra lo
# que quedó en la memoria; contador_rapido() dibuja el fragmento.
if st.button("Abrir la ventana"):
    guardar_vista()
if "vista_guardada" in st.session_state:
    st.success(f"Vista guardada: {st.session_state['vista_guardada']}")
contador_rapido()
