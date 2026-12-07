"""Resultados: ranking total para el premio, detalle por pregunta, antes y después, e histórico."""

import altair as alt
import pandas as pd
import streamlit as st

import almacen
import estilo

estilo.cabeza("📊 Resultados")

if not st.session_state.get("presentador"):
    clave = st.text_input("Clave del presentador", type="password")
    if clave and clave == almacen.clave_presentador():
        st.session_state["presentador"] = True
        st.rerun()
    elif clave:
        st.error("Clave incorrecta.")
    st.stop()

bancos = almacen.bancos()

# Limpiar pruebas: borra una edición completa (pida escribir su nombre para no borrar por error)
with st.sidebar.expander("🗑 Borrar una edición (pruebas)"):
    lista = almacen.ediciones()
    if not lista:
        st.caption("No hay ediciones guardadas.")
    else:
        a_borrar = st.selectbox("Edición", lista, key="a_borrar")
        confirmar = st.text_input("Escriba el nombre exacto para confirmar", key="confirmar_borrar")
        if st.button("Borrar para siempre", type="primary", disabled=confirmar != a_borrar):
            almacen.borrar_edicion(a_borrar)
            st.success(f"Se borró la edición «{a_borrar}».")
            st.rerun()

todas = almacen.respuestas()
if todas.empty:
    st.info("Todavía no hay respuestas guardadas.")
    st.stop()

ediciones = sorted(todas["edicion"].unique(), reverse=True)
edicion = st.selectbox("Edición del curso", ediciones)
datos = todas[todas["edicion"] == edicion].copy()


def texto_pregunta(fila):
    return bancos[fila["banco"]]["preguntas"][fila["indice"]]["texto"]


ranking, perfiles, por_juego, por_pregunta, antes_despues, encuestas, historico = st.tabs(
    ["🏆 Ranking total", "👥 Participantes", "Por juego", "Por pregunta", "Antes y después", "Encuestas",
     "Histórico"])

with ranking:
    total = almacen.ranking(edicion)
    st.markdown(estilo.podio(total), unsafe_allow_html=True)
    st.dataframe(total, hide_index=True, width="stretch")

with perfiles:
    # Una fila por participante con sus respuestas a las preguntas marcadas con "perfil" en el JSON
    # (a qué se dedica, para qué quiere datos espaciales, niveles autopercibidos...).
    columnas, opciones_de = [], {}
    for banco in bancos.values():
        for p in banco["preguntas"]:
            if p.get("perfil") and p["perfil"] not in columnas:
                columnas.append(p["perfil"])
                if p.get("opciones"):
                    opciones_de[p["perfil"]] = p["opciones"]
    filas = {a: {"apodo": a} for a in almacen.participantes(edicion)}

    def anotar(apodo, banco, indice, valor_de):
        pregunta = bancos.get(banco, {}).get("preguntas", [])
        if indice < len(pregunta) and pregunta[indice].get("perfil"):
            filas.setdefault(apodo, {"apodo": apodo})[pregunta[indice]["perfil"]] = valor_de(pregunta[indice])

    for _, r in almacen.palabras(edicion).iterrows():
        anotar(r["apodo"], r["banco"], int(r["indice"]), lambda p, r=r: r["texto"])
    for _, r in datos[datos["correcta"] < 0].iterrows():
        anotar(r["apodo"], r["banco"], int(r["indice"]), lambda p, r=r: p["opciones"][int(r["opcion"])])

    perfil = pd.DataFrame(list(filas.values()))
    for columna in columnas:
        if columna not in perfil:
            perfil[columna] = None
    perfil = perfil[["apodo", *columnas]]
    if not columnas:
        st.info('Ninguna pregunta tiene "perfil" en los archivos de preguntas.')
    else:
        st.caption(f"{len(perfil)} participantes. Sirve para elegir ejemplos que les toquen de cerca "
                   "y saber a quién hacer participar.")
        niveles = [c for c in columnas if c in opciones_de]
        for grupo in [niveles[i:i + 2] for i in range(0, len(niveles), 2)]:
            for columna, lugar in zip(grupo, st.columns(2)):
                conteo = pd.DataFrame({"respuesta": opciones_de[columna],
                                       "personas": [int((perfil[columna] == o).sum())
                                                    for o in opciones_de[columna]]})
                lugar.markdown(f"**{columna}**")
                lugar.altair_chart(alt.Chart(conteo).mark_bar(color="#2f5d8a").encode(
                    x=alt.X("personas:Q", axis=alt.Axis(tickMinStep=1)),
                    y=alt.Y("respuesta:N", sort=None, title=None)), width="stretch")
        st.markdown("#### Cada participante")
        st.dataframe(perfil, hide_index=True, width="stretch")
        st.download_button("⬇ Descargar participantes (CSV)", perfil.to_csv(index=False).encode("utf-8-sig"),
                           f"participantes_{edicion}.csv", "text/csv")

with por_juego:
    for banco in datos["banco"].unique():
        st.markdown(f"#### {bancos[banco]['titulo']}")
        st.dataframe(almacen.ranking(edicion, banco), hide_index=True, width="stretch")

with por_pregunta:
    preguntas = datos[datos["correcta"] >= 0]
    if preguntas.empty:
        st.info("Sin preguntas con puntos todavía.")
    else:
        tabla = (preguntas.groupby(["banco", "indice"], as_index=False)
                 .agg(respuestas=("apodo", "count"), aciertos=("correcta", "sum"),
                      segundos=("segundos", "mean")))
        tabla["% aciertos"] = (tabla["aciertos"] / tabla["respuestas"] * 100).round(0)
        tabla["segundos"] = tabla["segundos"].round(1)
        tabla["pregunta"] = tabla.apply(texto_pregunta, axis=1)
        tabla["juego"] = tabla["banco"].map(lambda b: bancos[b]["titulo"])
        st.caption("Las preguntas con menos aciertos son los temas para reforzar.")
        st.dataframe(tabla[["juego", "pregunta", "respuestas", "% aciertos", "segundos"]]
                     .sort_values("% aciertos"), hide_index=True, width="stretch")

with antes_despues:
    # Preguntas marcadas con el mismo "tema" en la apertura y el cierre: ¿cuánto se aprendió?
    filas = []
    for _, r in datos[datos["correcta"] >= 0].iterrows():
        tema = bancos[r["banco"]]["preguntas"][r["indice"]].get("tema")
        if tema:
            filas.append({"tema": tema, "juego": bancos[r["banco"]]["titulo"], "correcta": r["correcta"]})
    if not filas:
        st.info("Todavía no hay preguntas repetidas entre la apertura y el cierre.")
    else:
        comparar = (pd.DataFrame(filas).groupby(["tema", "juego"], as_index=False)["correcta"].mean())
        comparar["% aciertos"] = (comparar["correcta"] * 100).round(0)
        st.altair_chart(alt.Chart(comparar).mark_bar().encode(
            x=alt.X("% aciertos:Q", scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("juego:N", title=None), color=alt.Color("juego:N", legend=None),
            row=alt.Row("tema:N", title=None)), width="stretch")

with encuestas:
    abiertas = almacen.palabras(edicion)
    for (banco, indice), grupo in abiertas.groupby(["banco", "indice"]):
        st.markdown(f"**{bancos[banco]['preguntas'][indice]['texto']}** ({len(grupo)} respuestas)")
        st.markdown(estilo.nube(grupo["texto"]), unsafe_allow_html=True)
    sondeo = datos[datos["correcta"] < 0]
    if sondeo.empty and abiertas.empty:
        st.info("Sin encuestas respondidas todavía.")
    for (banco, indice), grupo in sondeo.groupby(["banco", "indice"]):
        pregunta = bancos[banco]["preguntas"][indice]
        conteo = pd.DataFrame({"opción": pregunta["opciones"],
                               "personas": [int((grupo["opcion"] == i).sum())
                                            for i in range(len(pregunta["opciones"]))]})
        st.markdown(f"**{pregunta['texto']}**")
        st.altair_chart(alt.Chart(conteo).mark_bar(color="#2f5d8a").encode(
            x="personas:Q", y=alt.Y("opción:N", sort=None, title=None)), width="stretch")

with historico:
    st.caption("Todas las respuestas de todas las ediciones.")
    st.dataframe(todas, hide_index=True, width="stretch")
    st.download_button("⬇ Descargar CSV", todas.to_csv(index=False).encode("utf-8-sig"),
                       "concurso_historico.csv", "text/csv")
