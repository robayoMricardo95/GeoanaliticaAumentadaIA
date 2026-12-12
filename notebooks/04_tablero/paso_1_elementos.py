"""Paso 1 · El catálogo: los 15 elementos de Streamlit que más se usan, uno por bloque.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_1_elementos.py

Qué es: una página a propósito DESORDENADA. No cuenta ninguna historia ni usa datos reales; muestra
las piezas sueltas con las que se arma cualquier tablero: textos, mensajes, botones, selectores,
deslizadores, tablas, indicadores, gráficos, un mapa, cajas para ordenar, la barra lateral,
esperas, estilo propio y descargas. En el paso 2 estas piezas se conectan con los datos.

CÓMO SE DA LA CLASE CON ESTE ARCHIVO
    1. Abra la página con el comando de arriba y, en la página, menú ⋮ → Settings → «Run on save»
       (o el botón «Always rerun» la primera vez que guarde).
    2. En VS Code, seleccione desde «BLOQUE 1» hasta el final y coméntelo: Ctrl + K, Ctrl + C.
       Solo queda el BLOQUE 0: una página casi vacía.
    3. Lea en voz alta las definiciones del bloque siguiente (están en su encabezado).
    4. Seleccione ese bloque y descoméntelo: Ctrl + K, Ctrl + U. Guarde: Ctrl + S.
    5. Muestre lo que apareció y haga el «✏️ Pruebe» del bloque. Repita desde el paso 3.
    Cada bloque funciona aunque los siguientes estén comentados.

LA REGLA DE ORO DE STREAMLIT
    Cada vez que alguien toca algo (un botón, un selector, un deslizador), Streamlit vuelve a
    ejecutar ESTE ARCHIVO COMPLETO, de arriba abajo. Por eso el orden de las líneas es el orden de
    la página, y por eso existen la caché (paso 2) y la memoria de la sesión (bloque 12).
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LA PÁGINA VACÍA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de mostrar, explique:
#   import streamlit as st   la librería que convierte un archivo de Python en una página web
#   st.set_page_config       el nombre de la pestaña, el ícono y el ancho; SIEMPRE la primera orden
#   layout="wide"            usar todo el ancho de la pantalla (sin esto, una columna angosta)
#   st.title                 el título grande (uno por página)
# 👀 Qué mirar: la pestaña del navegador dice «Catálogo» con el ícono 🧰.
# ══════════════════════════════════════════════════════════════════════════════════════════════

import time                                                    # para simular esperas (bloque 12)

import pandas as pd                                            # tablas
import streamlit as st                                         # la librería del tablero

st.set_page_config(page_title="Catálogo", page_icon="🧰", layout="wide")   # pestaña, ícono y ancho
st.title("🧰 El catálogo de Streamlit")                        # el título grande
st.caption("Paso 1 · las piezas sueltas, sin orden y con datos de juguete")   # una nota gris pequeña


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · TEXTOS: tamaños, colores y énfasis
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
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
st.subheader("Tamaños, colores y énfasis")                     # subtítulo
st.markdown("Un párrafo con **negrita**, *cursiva*, `código` y un [enlace](https://streamlit.io).")
st.markdown("#### Un título de nivel 4 · ##### y uno de nivel 5")   # tamaños con almohadillas
st.markdown("Colores: :red[peligro] · :orange[atención] · :green[bien] · :blue[dato] · :rainbow[arcoíris]")
st.markdown("Resaltados: :red-background[robo] · :blue-background[Pichincha] · :green-background[en verde]")
st.badge("Nuevo", icon="✨", color="violet")                    # una etiqueta
st.markdown("- primera viñeta\n- segunda viñeta\n    - una viñeta adentro")   # listas
st.divider()                                                   # una línea


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · MENSAJES: avisarle algo al usuario
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.success   caja verde: algo salió bien
#   st.info      caja azul: un dato o una ayuda
#   st.warning   caja amarilla: cuidado, falta algo
#   st.error     caja roja: algo falló
#   icon="…"     cada caja acepta un emoji propio
# 👀 Qué mirar: el color dice la intención antes de leer el texto.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("2 · Mensajes")
st.success("Los datos se leyeron bien.", icon="✅")
st.info("Los incidentes de este curso son simulados.", icon="ℹ️")
st.warning("Falta la población de Galápagos: la tasa no se calcula.", icon="⚠️")
st.error("No se encontró el archivo de cajeros.", icon="🚨")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · BOTONES E INTERRUPTORES: la regla de oro en vivo
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.button     devuelve True SOLO en la ejecución del clic; en la siguiente vuelve a False
#   st.toggle     un interruptor sí / no que se queda prendido
#   st.checkbox   lo mismo, con casilla
#   type="primary"  el botón principal, de color
#   st.toast      un aviso flotante abajo a la derecha que desaparece solo
# 👀 Qué mirar: la hora cambia con CADA clic. Prueba de que se ejecuta todo el archivo otra vez.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("3 · Botones e interruptores")
st.write("Esta página se ejecutó a las", time.strftime("%H:%M:%S"))   # cambia en cada clic
izquierda, derecha = st.columns(2)                             # dos columnas (bloque 10)
if izquierda.button("Saludar", type="primary"):                # True solo en este clic
    izquierda.write("👋 ¡Hola! (si toca otra cosa, este saludo desaparece)")
    st.toast("Botón presionado", icon="🔔")                    # aviso flotante
modo_noche = derecha.toggle("Modo noche")                      # se queda prendido
derecha.write("🌙 prendido" if modo_noche else "☀️ apagado")
acepto = derecha.checkbox("Acepto los términos")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · SELECTORES: elegir de una lista
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.selectbox           una lista desplegable: se elige UNO
#   st.multiselect         una lista donde se eligen VARIOS (aparecen como etiquetas)
#   st.radio               botones redondos; horizontal=True los pone en fila
#   st.pills               píldoras: se ven todas las opciones a la vez (uno o varios)
#   st.segmented_control   botones pegados, como un interruptor de varias posiciones
#   index / default        qué opción aparece elegida al abrir
# 👀 Qué mirar: la lista de provincias va en ORDEN ALFABÉTICO (regla del curso). Los delitos,
#    en cambio, van del MÁS FRECUENTE al menos frecuente: es lo que el usuario busca primero.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("4 · Selectores")
PROVINCIAS = sorted(["Pichincha", "Guayas", "Azuay", "Manabí", "Loja", "El Oro"])   # siempre alfabético
DELITOS = ["Robo a personas", "Robo a domicilio", "Robo de carros", "Robo a motos"]   # ya van por frecuencia
c1, c2, c3 = st.columns(3)
provincia = c1.selectbox("Provincia", PROVINCIAS, index=PROVINCIAS.index("Pichincha"))   # uno
delitos = c2.multiselect("Delitos", DELITOS, default=DELITOS[:2])   # varios
nivel = c3.radio("Nivel", ["Provincia", "Cantón", "Parroquia"], horizontal=True)   # uno, en fila
franja = st.pills("Franja del día", ["🌅 Mañana", "🌞 Tarde", "🌆 Noche", "🌙 Madrugada"],
                  selection_mode="multi", default=["🌆 Noche"])   # varios, todos visibles
vista = st.segmented_control("Vista", ["Mapa", "Tabla", "Gráfico"], default="Mapa")   # uno, pegados
st.write(f"Eligió **{provincia}**, {len(delitos)} delitos, nivel **{nivel}**, franjas {franja} y vista **{vista}**.")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · DESLIZADORES E INTERVALOS: elegir un número o un rango
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.slider(value=300)            un solo número (por ejemplo, metros alrededor de un colegio)
#   st.slider(value=(7, 13))        DOS números = un intervalo (desde, hasta)
#   st.select_slider                el deslizador con valores de texto (meses)
#   st.number_input                 escribir un número con botones + y −
#   st.date_input                   un calendario
# 👀 Qué mirar: el intervalo devuelve una pareja (desde, hasta).
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("5 · Deslizadores e intervalos")
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
c1, c2 = st.columns(2)
metros = c1.slider("Metros alrededor del colegio", 100, 1000, value=300, step=50)   # un número
hora_desde, hora_hasta = c1.slider("Horas del día", 0, 23, value=(7, 13))           # un intervalo
mes_desde, mes_hasta = c2.select_slider("Meses", options=MESES, value=("Mar", "Ago"))   # intervalo de texto
cantidad = c2.number_input("¿Cuántos mostrar?", min_value=1, max_value=20, value=5)
fecha = c2.date_input("Fecha del informe")
st.write(f"{metros} m · de {hora_desde}:00 a {hora_hasta}:00 · de {mes_desde} a {mes_hasta} · top {cantidad} · {fecha}")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · TABLAS: mostrar, ordenar, decorar y editar
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.dataframe       la tabla interactiva: ordenar con clic en el encabezado, buscar, ampliar
#                      y descargar en CSV (íconos arriba a la derecha de la tabla)
#   column_config      cómo se ve cada columna: números con formato, barras, porcentajes
#   ProgressColumn     una barra dentro de la celda
#   hide_index=True    sin la columna de números de fila
#   st.data_editor     la tabla que el usuario PUEDE EDITAR (útil para metas o comentarios)
# 👀 Qué mirar: las barras dentro de la tabla se leen más rápido que los números.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("6 · Tablas")
juguete = pd.DataFrame({                                       # datos INVENTADOS para el catálogo
    "provincia": ["Azuay", "El Oro", "Guayas", "Loja", "Manabí", "Pichincha"],
    "incidentes": [4200, 3900, 21800, 1500, 7400, 18300],
    "tasa": [512.4, 601.2, 498.7, 289.0, 486.1, 581.3],
    "cajeros_en_verde": [0.92, 0.88, 0.95, 0.81, 0.77, 0.97],
})
st.dataframe(juguete, hide_index=True, width="stretch", column_config={
    "provincia": "Provincia",
    "incidentes": st.column_config.NumberColumn("Incidentes", format="%d"),
    "tasa": st.column_config.ProgressColumn("Tasa por 100 000", format="%.0f", min_value=0, max_value=700),
    "cajeros_en_verde": st.column_config.ProgressColumn("Cajeros en verde", format="percent", min_value=0, max_value=1),
})
metas = st.data_editor(juguete[["provincia"]].assign(meta=0, comentario=""), hide_index=True,
                       width="stretch", key="metas")           # el usuario escribe aquí
st.write("Metas escritas:", int(metas["meta"].sum()))
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 7 · INDICADORES: el número grande y su comparación
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.metric(etiqueta, valor, delta)   la tarjeta: un número grande y, abajo, cuánto cambió
#   delta_color="inverse"               subir es MALO (incidentes): la flecha hacia arriba sale roja
#   delta_color="off"                   el cambio en gris: ni bueno ni malo
#   border=True                         la tarjeta con borde
#   chart_data / chart_type             una mini-tendencia debajo del número
#   help="…"                            el signo ? con la explicación
# 👀 Qué mirar: «+12 %» en rojo en incidentes, «+3 %» en verde en cajeros. Mismo signo, distinto juicio.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("7 · Indicadores")
tendencia = [310, 290, 335, 360, 342, 401, 389, 420, 398, 445, 430, 470]   # inventada
t1, t2, t3, t4 = st.columns(4)
t1.metric("Incidentes", "4 470", "+12 %", delta_color="inverse", border=True,
          chart_data=tendencia, chart_type="area", help="Frente al mes anterior (datos inventados).")
t2.metric("Cajeros en verde", "92 %", "+3 %", border=True, chart_data=[85, 87, 88, 90, 92], chart_type="bar")
t3.metric("Hora pico", "19:00 h", "18 % del total", delta_color="off", border=True)
t4.metric("Puesto en el país", "4.º de 24", "-2 puestos", delta_color="inverse", border=True)
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 8 · GRÁFICOS RÁPIDOS: una línea de código por gráfico
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.bar_chart       barras (horizontal=True las acuesta: mejor para nombres largos)
#   st.line_chart      líneas: para el tiempo
#   st.area_chart      líneas con el área pintada; stack=True apila
#   st.scatter_chart   puntos: para ver si dos números se mueven juntos
#   menú ⋯ del gráfico guardar como PNG o SVG (sirve para el informe)
# 👀 Qué mirar: son rápidos pero con poco control. En el paso 2 se usa altair para más control.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("8 · Gráficos rápidos")
por_mes = pd.DataFrame({"mes": MESES, "Robo a personas": tendencia,
                        "Robo a domicilio": [t * 0.6 for t in tendencia]}).set_index("mes")
g1, g2 = st.columns(2)
g1.bar_chart(juguete, x="provincia", y="incidentes", horizontal=True, color="#ff6b35")
g2.line_chart(por_mes.reset_index(), x="mes", y=["Robo a personas", "Robo a domicilio"], x_label="")
g3, g4 = st.columns(2)
g3.area_chart(por_mes.reset_index(), x="mes", y=["Robo a personas", "Robo a domicilio"], stack=True)
g4.scatter_chart(juguete, x="tasa", y="cajeros_en_verde", size="incidentes", color="#0f2742")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 9 · EL MAPA MÁS SIMPLE
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.map       puntos sobre un mapa; necesita columnas lat y lon (en grados, EPSG:4326)
#   size / color el tamaño (en metros) y el color de cada punto
# 👀 Qué mirar: es el mapa de una línea. El paso 3 trae mapas en 3D, hexágonos y clics.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("9 · El mapa más simple")
lugares = pd.DataFrame({                                       # tres lugares de Quito
    "nombre": ["Plaza Grande", "Parque La Carolina", "Estadio Olímpico Atahualpa"],
    "lat": [-0.2202, -0.1832, -0.1769], "lon": [-78.5123, -78.4842, -78.4767],
})
st.map(lugares, latitude="lat", longitude="lon", size=250, color="#ff6b35", zoom=12)
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 10 · CAJAS PARA ORDENAR LA PÁGINA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.columns([2, 1])        columnas; los números son el ancho relativo (2:1)
#   st.tabs                   pestañas: el contenido de una sola se ve a la vez
#   st.expander               una sección que se abre y se cierra (para detalles)
#   st.container(border=True) una caja con borde, para agrupar
#   st.popover                un botón que abre una ventanita (para opciones extra)
#   with …:                   todo lo que va adentro (con sangría) aparece dentro de esa caja
# 👀 Qué mirar: el mismo contenido, cinco formas de acomodarlo.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("10 · Cajas para ordenar")
ancha, angosta = st.columns([2, 1])
with ancha:
    pestaña_a, pestaña_b = st.tabs(["📊 Resumen", "📋 Detalle"])
    pestaña_a.write("Lo que ve el jefe primero.")
    pestaña_b.write("Lo que mira el analista después.")
with angosta:
    with st.container(border=True):
        st.markdown("**Una caja con borde**")
        st.write("Agrupa lo que va junto.")
    with st.popover("⚙️ Opciones"):
        st.checkbox("Mostrar cajeros")
        st.checkbox("Mostrar UPC")
with st.expander("📖 ¿Cómo se calcula la tasa?"):
    st.write("Incidentes ÷ población × 100 000.")
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 11 · LA BARRA LATERAL
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.sidebar.xxx       cualquier elemento, pero en la barra de la izquierda
#   with st.sidebar:     o todo un grupo a la vez
#   para qué            los filtros van a la izquierda; el contenido, al centro
# 👀 Qué mirar: la barra se esconde con la flecha « y la página gana espacio.
# ══════════════════════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 🎛️ Filtros")
    st.selectbox("Provincia ", PROVINCIAS, key="provincia_lateral")   # el espacio evita repetir la etiqueta del bloque 4
    st.slider("Metros", 100, 1000, 300, key="metros_lateral")
    st.caption("Así se verán los filtros en los pasos 2 a 6.")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 12 · ESPERAS, AVANCE Y MEMORIA
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.spinner           «Cargando…» mientras algo tarda
#   st.progress          una barra que avanza de 0 a 100
#   st.status            una caja que cuenta los pasos de un proceso largo y se cierra al final
#   st.session_state     la MEMORIA de la sesión: lo único que sobrevive entre ejecuciones
#   st.balloons          globos (para celebrar algo, con moderación)
# 👀 Qué mirar: el contador sube y NO vuelve a cero, aunque el archivo se ejecute otra vez.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("12 · Esperas, avance y memoria")
st.session_state.setdefault("clics", 0)                        # si no existe, empieza en 0
if st.button("Sumar 1 al contador"):
    st.session_state["clics"] += 1                             # sobrevive a la siguiente ejecución
st.write(f"Contador en la memoria de la sesión: **{st.session_state['clics']}**")
if st.button("Simular un proceso largo"):
    with st.status("Preparando el informe…", expanded=True) as estado:
        st.write("Leyendo los incidentes…")
        barra = st.progress(0)
        for paso in range(1, 6):
            time.sleep(0.3)
            barra.progress(paso * 20, text=f"{paso * 20} %")
        st.write("Calculando la tasa…")
        time.sleep(0.4)
        estado.update(label="Informe listo", state="complete", expanded=False)
    st.balloons()
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 13 · ESTILO PROPIO: colores y letra con CSS y HTML
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   CSS                        el idioma del estilo de las páginas web: colores, tamaños, bordes
#   st.markdown(…, unsafe_allow_html=True)   inyectar CSS en la página
#   st.html                    dibujar un pedazo de página hecho a mano (una tarjeta, un encabezado)
#   [data-testid="stMetric"]   el «nombre» de las tarjetas de Streamlit para darles estilo
# 👀 Qué mirar: las tarjetas del bloque 7 cambiaron de aspecto sin tocar el bloque 7.
# ✏️ Pruebe: cambie #ff6b35 por el color de su institución.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("13 · Estilo propio")
st.markdown("""
<style>
[data-testid="stMetric"] { background: #fff7f2; border-left: 6px solid #ff6b35; border-radius: 12px; }
.tarjeta { background: linear-gradient(120deg, #0f2742, #24507f); color: white; padding: 22px 26px;
           border-radius: 16px; font-size: 1.1rem; }
.tarjeta b { color: #ffb38a; font-size: 2rem; display: block; }
</style>
""", unsafe_allow_html=True)
st.html('<div class="tarjeta">Incidentes en la noche<b>38 %</b>de los robos a personas (datos inventados)</div>')
st.divider()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 14 · DESCARGAS: llevarse los datos
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   st.download_button(etiqueta, contenido, file_name, mime)   un botón que baja un archivo
#   .to_csv(index=False)      la tabla como texto CSV (se abre en Excel)
#   mime                       el tipo de archivo: text/csv, text/markdown, image/png…
# 👀 Qué mirar: el archivo baja con el nombre que se le dio.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("14 · Descargas")
d1, d2 = st.columns(2)
d1.download_button("⬇️ La tabla en CSV", juguete.to_csv(index=False).encode("utf-8"),
                   file_name="provincias_juguete.csv", mime="text/csv")
d2.download_button("⬇️ Una nota en Markdown", "# Nota\n\nTodo bien en el catálogo.\n".encode("utf-8"),
                   file_name="nota.md", mime="text/markdown")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 15 · UNA VENTANA EMERGENTE Y UN PEDAZO QUE SE ACTUALIZA SOLO
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   @st.dialog("título")      una función que se abre como ventana encima de la página
#   @st.fragment              una parte que se vuelve a ejecutar SOLA, sin el resto del archivo
#                             (más rápido: tocar algo adentro no recalcula toda la página)
# 👀 Qué mirar: el contador del fragmento cambia, pero la hora del bloque 3 NO.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.header("15 · Ventana emergente y fragmento")


@st.dialog("📌 Guardar esta vista")
def guardar_vista():
    nombre = st.text_input("Nombre de la vista", "Pichincha de noche")
    if st.button("Guardar"):
        st.session_state["vista_guardada"] = nombre
        st.rerun()                                             # cierra la ventana y vuelve a dibujar


@st.fragment
def contador_rapido():
    st.session_state.setdefault("rapido", 0)
    if st.button("Sumar dentro del fragmento"):
        st.session_state["rapido"] += 1
    st.write(f"Fragmento: {st.session_state['rapido']} · hora del fragmento {time.strftime('%H:%M:%S')}")


if st.button("Abrir la ventana"):
    guardar_vista()
if "vista_guardada" in st.session_state:
    st.success(f"Vista guardada: {st.session_state['vista_guardada']}")
contador_rapido()
