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
todas = almacen.respuestas()
if todas.empty:
    st.info("Todavía no hay respuestas guardadas.")
    st.stop()

ediciones = sorted(todas["edicion"].unique(), reverse=True)
edicion = st.selectbox("Edición del curso", ediciones)
datos = todas[todas["edicion"] == edicion].copy()


def texto_pregunta(fila):
    return bancos[fila["banco"]]["preguntas"][fila["indice"]]["texto"]


ranking, por_juego, por_pregunta, antes_despues, encuestas, historico = st.tabs(
    ["🏆 Ranking total", "Por juego", "Por pregunta", "Antes y después", "Encuestas", "Histórico"])

with ranking:
    total = almacen.ranking(edicion)
    st.markdown(estilo.podio(total), unsafe_allow_html=True)
    st.dataframe(total, hide_index=True, width="stretch")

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
