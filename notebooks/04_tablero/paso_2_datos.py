"""Paso 2 · Los datos conectados: filtros, tabla, indicadores y gráficos que se mueven juntos.

Cómo abrirlo (en la terminal, desde la carpeta del curso y con el entorno activado):
    streamlit run notebooks/04_tablero/paso_2_datos.py

Qué es: las piezas del paso 1, ahora ORDENADAS y conectadas con los incidentes del módulo 02.
Todo depende de todo: los filtros de la barra lateral y los de arriba eligen las filas; la tabla
filtra con un clic; los indicadores y los gráficos se recalculan con lo que quedó; un clic en una
barra filtra los gráficos de abajo. Al final se guarda la vista y queda registrado qué hizo el
usuario (algo que Power BI no hace por sí solo).

CÓMO SE DA LA CLASE CON ESTE ARCHIVO
    Igual que en el paso 1: comente desde el BLOQUE 1 hasta el final (Ctrl + K, Ctrl + C), explique
    las definiciones de cada bloque y descoméntelo (Ctrl + K, Ctrl + U). Guarde y mire la página.
    Cada bloque funciona aunque los siguientes estén comentados.

DOS REGLAS DE ORDEN QUE SE CUMPLEN EN TODO EL MÓDULO
    · Provincias, cantones y parroquias: SIEMPRE en orden alfabético (se encuentran sin pensar).
    · Tipos de delito: del MÁS FRECUENTE al menos frecuente (lo importante, primero).

Revisión con la lista de chequeo del curso:
    python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_2_datos.py
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 0 · LEER LOS DATOS UNA SOLA VEZ (la caché)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de mostrar, explique:
#   @st.cache_data       «guarde el resultado de esta función». La primera vez lee 140 000 filas
#                        (unos segundos); las siguientes, por la regla de oro, lo saca de memoria
#   go.cargar_incidentes la función del curso (módulo 02): la página no lee archivos por su cuenta
#   tabla simple         de la capa se guarda solo lo que usa el tablero: más liviano y más rápido
#   códigos como texto   "17" y no 17: el código DPA es un nombre, no un número (01 ≠ 1)
#   en_orden_alfabetico  ordena sin que las tildes molesten (Bolívar va antes que Cañar)
# 👀 Qué mirar: la primera carga muestra «Leyendo…»; al tocar cualquier cosa ya no.
# ══════════════════════════════════════════════════════════════════════════════════════════════

import io                                                      # un archivo en memoria (la imagen PNG)
import json                                                    # guardar filtros como texto
import sqlite3                                                 # la base de datos de un solo archivo
import unicodedata                                             # quitar tildes para ordenar
import uuid                                                    # un identificador para cada sesión
from datetime import datetime                                  # la hora de cada acción

import altair as alt                                           # gráficos con más control
import matplotlib                                              # dibujar la imagen PNG para descargar
import pandas as pd                                            # tablas
import streamlit as st                                         # el tablero

import geoia                                                   # dónde guardar la base de datos
from geoia import introduccion as gi                           # la lista de provincias
from geoia import operaciones as go                            # los incidentes (módulo 02)
from geoia import tablero as gb                                # cantones y parroquias de cada zona

matplotlib.use("Agg")                                          # dibujar sin ventana
import matplotlib.pyplot as plt                                # noqa: E402

st.set_page_config(page_title="Paso 2 · Datos conectados", page_icon="🔗", layout="wide")

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
FRANJAS = {"🌙 Madrugada": range(0, 6), "🌅 Mañana": range(6, 12),   # la hora de cada franja
           "🌞 Tarde": range(12, 18), "🌆 Noche": range(18, 24)}
COLOR = "#ff6b35"                                              # el color que resalta


def en_orden_alfabetico(tabla, columna):
    """Ordena por nombre sin que las tildes cambien el orden (Bolívar, Cañar, Carchi…)."""
    sin_tildes = lambda serie: serie.map(                      # noqa: E731
        lambda texto: unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower())
    return tabla.sort_values(columna, key=sin_tildes).reset_index(drop=True)


def miles(numero):
    """34821 → '34 821': solo el número lleva espacio de miles (las comas del texto no se tocan)."""
    return f"{numero:,.0f}".replace(",", " ")


@st.cache_data(show_spinner="Leyendo 140 000 incidentes (solo la primera vez)…")
def leer_incidentes():
    """Los incidentes del módulo 02 como tabla simple: fecha, hora, delito y códigos DPA."""
    capa = go.cargar_incidentes()                              # la capa del curso
    hora = pd.to_numeric(capa["hora"].str[:2], errors="coerce")   # "19:30" → 19 (vacía → sin hora)
    return pd.DataFrame({
        "mes": capa["fecha"].dt.month,                         # 1 a 12
        "dia": capa["fecha"].dt.dayofweek,                     # 0 = lunes
        "hora": hora.astype("Int64"),
        "delito": capa["delito"].str.capitalize(),             # ROBO A MOTOS → Robo a motos
        "codigo_provincia": capa["codigo_provincia"].astype(str),
        "codigo_canton": capa["codigo_canton"].astype(str),
        "codigo_parroquia": capa["codigo_parroquia"].astype(str),
    })


@st.cache_data
def leer_provincias():
    """Las 24 provincias con su código, en orden alfabético."""
    return en_orden_alfabetico(gi.listar_provincias(), "provincia")


@st.cache_data
def leer_cantones(provincia):
    return en_orden_alfabetico(gb.opciones_cantones(provincia), "nombre")


@st.cache_data
def leer_parroquias(canton):
    return en_orden_alfabetico(gb.opciones_parroquias(canton), "nombre")


st.title("🔗 Paso 2 · Los datos conectados")
st.caption("Incidentes simulados de 2014 (módulo 02). Todo lo que se ve depende de los filtros.")
incidentes = leer_incidentes()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 · FILTROS EN CADENA EN LA BARRA LATERAL: provincia → cantón → parroquia
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   filtro en cadena   las opciones del cantón DEPENDEN de la provincia elegida (DPA: 2 → 4 → 6 dígitos)
#   key="provincia"    el nombre del filtro en la memoria de la sesión (sirve para guardar vistas)
#   "Todos"            la primera opción: no filtrar ese nivel
#   seleccion          la tabla que queda después de cada filtro; TODO lo de abajo usa esta tabla
# 👀 Qué mirar: cambie a Azuay: los cantones ya no son los de Pichincha.
# ══════════════════════════════════════════════════════════════════════════════════════════════

provincias = leer_provincias()
st.session_state.setdefault("provincia", "Pichincha")          # con qué provincia abre
with st.sidebar:
    st.markdown("## 🧭 ¿Dónde?")
    provincia = st.selectbox("Provincia", provincias["provincia"], key="provincia")
    codigo_provincia = provincias.loc[provincias["provincia"] == provincia, "codigo_provincia"].iloc[0]
    cantones = leer_cantones(provincia)
    opciones_canton = ["Todos"] + cantones["nombre"].tolist()
    if st.session_state.get("canton") not in opciones_canton:  # cambió la provincia: el cantón vuelve a "Todos"
        st.session_state["canton"] = "Todos"
    nombre_canton = st.selectbox("Cantón", opciones_canton, key="canton")
    canton = None if nombre_canton == "Todos" else cantones.loc[cantones["nombre"] == nombre_canton, "codigo"].iloc[0]
    parroquias = leer_parroquias(canton) if canton else pd.DataFrame(columns=["codigo", "nombre"])
    opciones_parroquia = ["Todas"] + parroquias["nombre"].tolist()
    if st.session_state.get("parroquia") not in opciones_parroquia:
        st.session_state["parroquia"] = "Todas"
    nombre_parroquia = st.selectbox("Parroquia", opciones_parroquia, key="parroquia", disabled=canton is None)
    parroquia = None if nombre_parroquia == "Todas" else parroquias.loc[parroquias["nombre"] == nombre_parroquia, "codigo"].iloc[0]

seleccion = incidentes[incidentes["codigo_provincia"] == codigo_provincia]   # provincia…
if canton:
    seleccion = seleccion[seleccion["codigo_canton"] == canton]                # …cantón…
if parroquia:
    seleccion = seleccion[seleccion["codigo_parroquia"] == parroquia]          # …parroquia
zona = nombre_parroquia if parroquia else (nombre_canton if canton else provincia)
st.sidebar.caption(f"📍 {zona}: {miles(len(seleccion))} incidentes")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 · FILTROS ARRIBA: qué delito, qué meses, qué hora
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   arriba vs. al costado   al costado va el DÓNDE (cambia poco); arriba, el QUÉ y el CUÁNDO (se juega más)
#   st.multiselect + format_func   cada delito con su cantidad entre paréntesis, ordenados por frecuencia
#   st.select_slider        un intervalo de meses: devuelve (desde, hasta)
#   st.segmented_control    la franja del día: un solo clic
#   st.container(border=True)  la caja que agrupa los filtros de arriba
# 👀 Qué mirar: los delitos están del más frecuente al menos frecuente DE ESTA ZONA.
# ══════════════════════════════════════════════════════════════════════════════════════════════

frecuencia = seleccion["delito"].value_counts()                # ordenados por frecuencia (regla)
st.session_state.setdefault("franja", "Todas")                 # el valor inicial va a la memoria (una vista guardada lo cambia)
with st.container(border=True):
    f1, f2, f3 = st.columns([3, 2, 2])
    delitos = f1.multiselect("🔎 Tipo de delito (vacío = todos)", frecuencia.index.tolist(), key="delitos",
                             format_func=lambda d: f"{d} ({miles(frecuencia.get(d, 0))})")
    desde, hasta = f2.select_slider("🗓️ Meses de 2014", options=MESES, value=("Ene", "Dic"), key="meses")   # value con DOS meses = intervalo
    franja = f3.segmented_control("⏱️ Franja del día", ["Todas"] + list(FRANJAS), key="franja")

if delitos:
    seleccion = seleccion[seleccion["delito"].isin(delitos)]
seleccion = seleccion[seleccion["mes"].between(MESES.index(desde) + 1, MESES.index(hasta) + 1)]
if franja and franja != "Todas":
    seleccion = seleccion[seleccion["hora"].isin(list(FRANJAS[franja]))]
if seleccion.empty:
    st.info("No hay incidentes con estos filtros: quite un delito o amplíe los meses.")
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 · LA TABLA QUE FILTRA: clic en una o varias filas
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   la unidad de la tabla      si no hay cantón: una fila por cantón; con cantón: una por parroquia
#   on_select="rerun"          al hacer clic en una fila, la página se vuelve a ejecutar…
#   selection_mode="multi-row" …y se pueden marcar varias filas (casillas a la izquierda)
#   evento.selection.rows      los números de las filas marcadas: con eso se filtra TODO lo de abajo
#   key con los filtros        si cambian los filtros, la tabla cambia y la selección se borra
# 👀 Qué mirar: marque dos cantones; todo lo de abajo cambia. Desmarque y vuelve.
#    La tabla va en orden alfabético; clic en el encabezado «Incidentes» para ordenar por cantidad.
# ══════════════════════════════════════════════════════════════════════════════════════════════

if canton:                                                     # la unidad: parroquias del cantón…
    unidad, codigo_unidad, nombres = "Parroquia", "codigo_parroquia", parroquias
else:                                                          # …o cantones de la provincia
    unidad, codigo_unidad, nombres = "Cantón", "codigo_canton", cantones
conteo = seleccion.groupby(codigo_unidad).agg(
    incidentes=("mes", "size"),
    noche=("hora", lambda h: h.isin(list(FRANJAS["🌆 Noche"])).mean()),
    principal=("delito", lambda d: d.value_counts().index[0]))
tabla = nombres.rename(columns={"codigo": codigo_unidad, "nombre": unidad}).merge(
    conteo, left_on=codigo_unidad, right_index=True)           # nombre + conteo, en orden alfabético
tabla = en_orden_alfabetico(tabla, unidad)

st.markdown(f"#### 📋 {'Cantones' if unidad == 'Cantón' else 'Parroquias'} de {zona} · marque filas para filtrar todo")
evento = st.dataframe(
    tabla[[unidad, "incidentes", "noche", "principal"]], hide_index=True, width="stretch", height=260,
    on_select="rerun", selection_mode="multi-row",
    key=f"tabla_{codigo_provincia}_{canton}_{parroquia}_{len(seleccion)}",
    column_config={
        "incidentes": st.column_config.ProgressColumn("Incidentes", format="%d", min_value=0,
                                                      max_value=int(tabla["incidentes"].max())),
        "noche": st.column_config.ProgressColumn("% en la noche", format="percent", min_value=0, max_value=1),
        "principal": "Delito más frecuente"})
filas = evento.selection.rows
elegidas = tabla.iloc[filas] if filas else tabla               # sin marcas = todas
if filas:
    seleccion = seleccion[seleccion[codigo_unidad].isin(elegidas[codigo_unidad])]
    zona = ", ".join(elegidas[unidad])
    st.markdown(" ".join(f":orange-background[📌 {n}]" for n in elegidas[unidad]))


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 · LOS INDICADORES DE LO QUE QUEDÓ
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   un indicador = un número + una comparación + una tendencia
#   chart_data          la mini-tendencia mes a mes, debajo del número
#   delta               el último mes frente al anterior; delta_color="inverse": subir es malo
#   por qué después de la tabla   porque usan la selección que dejó la tabla
# 👀 Qué mirar: marque una fila en la tabla: los cuatro números cambian.
# ══════════════════════════════════════════════════════════════════════════════════════════════

por_mes = seleccion.groupby("mes").size().reindex(range(MESES.index(desde) + 1, MESES.index(hasta) + 2), fill_value=0)
por_hora = seleccion.groupby("hora").size()
principal = seleccion["delito"].value_counts()
cambio = (por_mes.iloc[-1] - por_mes.iloc[-2]) / por_mes.iloc[-2] * 100 if len(por_mes) > 1 and por_mes.iloc[-2] else None
dias = (pd.Timestamp(2014, MESES.index(hasta) + 1, 1) + pd.offsets.MonthEnd(0) - pd.Timestamp(2014, MESES.index(desde) + 1, 1)).days + 1

k1, k2, k3, k4 = st.columns(4)
k1.metric("Incidentes", miles(len(seleccion)), None if cambio is None else f"{cambio:+.0f} % último mes",
          delta_color="inverse", border=True, chart_data=por_mes.tolist(), chart_type="area")
k2.metric("Por día", f"{len(seleccion) / dias:.1f}", border=True, help=f"{dias} días entre {desde} y {hasta}.")
k3.metric("Hora pico", f"{int(por_hora.idxmax()):02d}:00 h" if not por_hora.empty else "—",
          f"{por_hora.max() / len(seleccion) * 100:.0f} % del total" if not por_hora.empty else None,
          delta_color="off", border=True, chart_data=por_hora.reindex(range(24), fill_value=0).tolist(), chart_type="bar")
nombre = principal.index[0]
k4.metric("Delito más frecuente", nombre if len(nombre) <= 24 else nombre[:22] + "…",   # nombres largos: recortados…
          f"{principal.iloc[0] / len(seleccion) * 100:.0f} % del total", delta_color="off", border=True,
          help=nombre)                                         # …y completos en el signo ?


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 · GRÁFICOS QUE SE FILTRAN ENTRE SÍ (altair)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   altair                 gráficos por capas: datos + marca (barra, línea, cuadro) + codificación (x, y, color)
#   alt.selection_point    «el usuario puede hacer clic en una barra»
#   on_select="rerun"      el clic vuelve a ejecutar la página y dice qué barra se eligió
#   filtrado cruzado       la barra elegida filtra la línea del tiempo y el mapa de calor de al lado
#   menú ⋯ del gráfico     guardar como PNG o SVG
# 👀 Qué mirar: clic en «Hurto»: la línea y el calor muestran solo hurtos. Clic afuera: todo vuelve.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.markdown("#### 📊 Clic en una barra para filtrar los gráficos de la derecha")
top = principal.head(10).rename_axis("delito").reset_index(name="incidentes")
clic = alt.selection_point(fields=["delito"], name="clic")
barras = alt.Chart(top).mark_bar(cornerRadiusEnd=4).encode(
    y=alt.Y("delito", sort="-x", title=None, axis=alt.Axis(labelLimit=260)),
    x=alt.X("incidentes", title=None),
    color=alt.condition(clic, alt.value(COLOR), alt.value("#c9d3de")),
    tooltip=["delito", "incidentes"]).add_params(clic).properties(height=330)
izquierda, derecha = st.columns([5, 6])
with izquierda:
    respuesta = st.altair_chart(barras, on_select="rerun", key="barras", width="stretch")
elegido = [p["delito"] for p in respuesta.selection.get("clic", []) if "delito" in p]
detalle = seleccion[seleccion["delito"].isin(elegido)] if elegido else seleccion
with derecha:
    titulo = elegido[0] if elegido else "todos los delitos"
    tiempo = detalle.groupby("mes").size().reset_index(name="incidentes")
    tiempo["mes"] = tiempo["mes"].map(lambda m: MESES[m - 1])
    linea = alt.Chart(tiempo).encode(x=alt.X("mes", sort=MESES, title=None), y=alt.Y("incidentes", title=None))
    st.altair_chart((linea.mark_area(color=COLOR, opacity=0.15) + linea.mark_line(color=COLOR, point=True))
                    .properties(height=150, title=f"Mes a mes · {titulo}"), width="stretch")
    calor = detalle.groupby(["dia", "hora"]).size().reset_index(name="incidentes")
    calor["día"] = calor["dia"].map(dict(enumerate(["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"])))
    st.altair_chart(alt.Chart(calor).mark_rect().encode(
        x=alt.X("hora:O", title=None), y=alt.Y("día", sort=["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"], title=None),
        color=alt.Color("incidentes", scale=alt.Scale(scheme="orangered"), legend=None),
        tooltip=["día", "hora", "incidentes"]).properties(height=150, title=f"Día y hora · {titulo}"), width="stretch")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 6 · LLEVARSE LOS DATOS: tabla, imagen y ficha
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   CSV               las filas filtradas, para Excel
#   Excel (.xlsx)     varias hojas en un solo archivo: el resumen y el detalle
#   PNG               una imagen del gráfico, hecha con matplotlib, para pegar en un informe
#   on_click="ignore" bajar un archivo NO vuelve a ejecutar la página
# 👀 Qué mirar: abra el Excel: una hoja con el resumen y otra con los meses.
# ══════════════════════════════════════════════════════════════════════════════════════════════

st.markdown("#### ⬇️ Llevarse lo que se ve")
d1, d2, d3 = st.columns(3)
d1.download_button("Filas filtradas (CSV)", seleccion.to_csv(index=False).encode("utf-8"),
                   file_name=f"incidentes_{zona}.csv", mime="text/csv", on_click="ignore", width="stretch")
libro = io.BytesIO()
with pd.ExcelWriter(libro) as excel:                           # un Excel con dos hojas
    tabla.drop(columns=[codigo_unidad]).to_excel(excel, sheet_name="resumen", index=False)
    por_mes.rename(index=lambda m: MESES[m - 1]).rename("incidentes").to_excel(excel, sheet_name="meses")
d2.download_button("Resumen (Excel)", libro.getvalue(), file_name=f"resumen_{zona}.xlsx",
                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                   on_click="ignore", width="stretch")
figura, eje = plt.subplots(figsize=(7, 3.6))                   # la imagen del gráfico de barras
eje.barh(top["delito"][::-1], top["incidentes"][::-1], color=COLOR)
eje.set_title(f"Delitos más frecuentes · {zona}", loc="left", fontsize=11)
eje.spines[["top", "right"]].set_visible(False)
figura.tight_layout()
imagen = io.BytesIO()
figura.savefig(imagen, format="png", dpi=160)
plt.close(figura)
d3.download_button("Gráfico (PNG)", imagen.getvalue(), file_name=f"delitos_{zona}.png",
                   mime="image/png", on_click="ignore", width="stretch")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# BLOQUE 7 · LA BASE DE DATOS: vistas guardadas y lo que hizo el usuario
# ──────────────────────────────────────────────────────────────────────────────────────────────
# 🗣️ Antes de descomentar, explique:
#   sqlite3              una base de datos en UN archivo (datos/generados/tablero_04.sqlite); sin servidor
#   vista guardada       un NOMBRE + los FILTROS (no los datos): al abrirla, los filtros vuelven
#   on_click=función     la función se ejecuta ANTES de dibujar la página: así puede cambiar los filtros
#   bitácora             cada cambio de filtros queda escrito: quién, cuándo y qué miró
#   ¿por qué importa?    con la bitácora se sabe qué zonas consultan más, qué delitos preocupan y
#                        qué vistas se usan; un tablero comercial no lo guarda en su propia base
# 👀 Qué mirar: guarde «Quito de noche», cambie todo, ábrala: los filtros vuelven solos.
# ══════════════════════════════════════════════════════════════════════════════════════════════

BASE = geoia.DATOS_GENERADOS / "tablero_04.sqlite"


def conectar():
    """Abre la base y crea las tablas si no existen."""
    conexion = sqlite3.connect(BASE)
    conexion.execute("CREATE TABLE IF NOT EXISTS vistas (nombre TEXT PRIMARY KEY, filtros TEXT, creada TEXT)")
    conexion.execute("CREATE TABLE IF NOT EXISTS bitacora (momento TEXT, sesion TEXT, accion TEXT, detalle TEXT)")
    return conexion


def registrar(accion, detalle):
    """Escribe una fila en la bitácora."""
    with conectar() as conexion:
        conexion.execute("INSERT INTO bitacora VALUES (?, ?, ?, ?)",
                         (datetime.now().isoformat(timespec="seconds"), st.session_state["sesion"], accion,
                          json.dumps(detalle, ensure_ascii=False)))


def abrir_vista(nombre):
    """Pone los filtros de la vista en la memoria de la sesión (antes de dibujar los filtros)."""
    with conectar() as conexion:
        texto = conexion.execute("SELECT filtros FROM vistas WHERE nombre = ?", (nombre,)).fetchone()[0]
    for clave, valor in json.loads(texto).items():
        st.session_state[clave] = tuple(valor) if clave == "meses" else valor
    registrar("abrir vista", {"nombre": nombre})


st.session_state.setdefault("sesion", uuid.uuid4().hex[:8])   # un código por cada persona que abre la página
filtros = {"provincia": provincia, "canton": nombre_canton, "parroquia": nombre_parroquia,
           "delitos": delitos, "meses": [desde, hasta], "franja": franja}
if st.session_state.get("ultimos_filtros") != filtros:         # ¿cambió algo desde la última vez?
    registrar("filtrar", filtros)
    st.session_state["ultimos_filtros"] = filtros

st.divider()
st.markdown("#### 💾 Vistas guardadas y bitácora")
v1, v2 = st.columns(2)
with v1, st.container(border=True):
    st.markdown("**Guardar lo que estoy mirando**")
    nombre_vista = st.text_input("Nombre de la vista", placeholder="Quito de noche")
    if st.button("💾 Guardar vista", disabled=not nombre_vista):
        with conectar() as conexion:
            conexion.execute("INSERT OR REPLACE INTO vistas VALUES (?, ?, ?)",
                             (nombre_vista, json.dumps(filtros, ensure_ascii=False), datetime.now().isoformat(timespec="seconds")))
        registrar("guardar vista", {"nombre": nombre_vista})
        st.toast(f"Vista «{nombre_vista}» guardada", icon="💾")
    with conectar() as conexion:
        vistas = pd.read_sql("SELECT nombre, creada FROM vistas ORDER BY creada DESC", conexion)
    if not vistas.empty:
        elegida = st.selectbox("Abrir una vista", vistas["nombre"])
        st.button("📂 Abrir", on_click=abrir_vista, args=(elegida,))
with v2, st.container(border=True):
    st.markdown("**Lo que se hizo en este tablero**")
    with conectar() as conexion:
        bitacora = pd.read_sql("SELECT * FROM bitacora ORDER BY momento DESC LIMIT 500", conexion)
    mias = bitacora[bitacora["sesion"] == st.session_state["sesion"]]
    st.caption(f"Esta sesión: {len(mias)} acciones · todas las sesiones: {bitacora['sesion'].nunique()} personas")
    st.dataframe(mias[["momento", "accion", "detalle"]].head(8), hide_index=True, width="stretch", height=200)
    zonas = bitacora.loc[bitacora["accion"] == "filtrar", "detalle"].map(lambda d: json.loads(d)["provincia"])
    if not zonas.empty:
        st.bar_chart(zonas.value_counts().head(5), horizontal=True, height=160, color=COLOR,
                     x_label="Veces consultada", y_label="")
