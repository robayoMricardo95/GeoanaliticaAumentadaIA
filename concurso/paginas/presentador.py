"""Pantalla del presentador (para el proyector): controla la partida y muestra preguntas y podio."""

import html
import time
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

import almacen
import estilo

if not st.session_state.get("presentador"):
    estilo.cabeza("🎤 Presentador")
    clave = st.text_input("Clave del presentador", type="password")
    if clave and clave == almacen.clave_presentador():
        st.session_state["presentador"] = True
        st.rerun()
    elif clave:
        st.error("Clave incorrecta.")
    st.stop()

bancos = almacen.bancos()
est = almacen.estado()

# ------------------------------------------------------------------ controles (barra lateral)
with st.sidebar:
    st.subheader("Controles")
    edicion = st.text_input("Edición del curso", value=est["edicion"] if est else
                            f"Curso {date.today():%Y-%m}",
                            help="Agrupa los juegos para el ranking total (apertura + cierre).")
    nombres = list(bancos)
    banco = st.selectbox("Juego", nombres, format_func=lambda b: bancos[b]["titulo"],
                         index=nombres.index(est["banco"]) if est and est["banco"] in nombres else 0)
    enlace = st.text_input("Enlace para los participantes", value=st.session_state.get("enlace", ""),
                           placeholder="https://…")
    st.session_state["enlace"] = enlace
    if st.button("🚪 Abrir sala", width="stretch", type="primary"):
        almacen.poner_estado(edicion, banco, -1, "espera")
        st.rerun()
    if est:
        atras, adelante = st.columns(2)
        if atras.button("◀ Anterior", width="stretch",
                        help="Vuelve a la pregunta anterior y muestra su resultado (no reabre el tiempo)."):
            almacen.anterior(almacen.estado())
            st.rerun()
        if adelante.button("Siguiente ▶", width="stretch"):
            almacen.siguiente(almacen.estado())
            st.rerun()
        if st.button("⏹ Cerrar pregunta", width="stretch",
                     help="Deja de recibir respuestas y muestra el resultado. El tiempo es solo una referencia."):
            actual = almacen.estado()
            if actual["fase"] == "pregunta":
                almacen.revelar_ya(actual)
        if st.button("🏁 Ir al podio", width="stretch"):
            actual = almacen.estado()
            almacen.poner_estado(actual["edicion"], actual["banco"], actual["indice"], "fin")
    st.toggle("Avanzar solo", key="automatico",
              help=f"Cierra la pregunta al acabarse el tiempo y, {almacen.PAUSA_REVELACION} s después, "
                   "pasa a la siguiente. Apagado: usted cierra cada pregunta.")
    # Solo para el presentador: la respuesta correcta de cada pregunta y por qué
    with st.expander("🔑 Respuestas del juego"):
        for n, p in enumerate(bancos[banco]["preguntas"], start=1):
            if p.get("correcta") is None:
                continue                            # encuestas y nubes: no tienen respuesta correcta
            st.markdown(f"**{n}. {p['texto']}**  \n✔ {p['opciones'][p['correcta']]}"
                        + (f"  \n_{p['explicacion']}_" if p.get("explicacion") else ""))


def grafico_respuestas(opciones, conteos, correcta):
    """Barras: cuántas personas eligieron cada opción (la correcta en verde)."""
    total = max(sum(conteos), 1)
    datos = pd.DataFrame({"opción": [f"{estilo.FORMAS[i]} {o}" for i, o in enumerate(opciones)],
                          "personas": conteos,
                          "texto": [f"{c}  ({c / total:.0%})" for c in conteos],
                          "es": ["correcta" if i == correcta else "otra" for i in range(len(opciones))]})
    colores = alt.Scale(domain=["correcta", "otra"],
                        range=["#2f7d55", "#2f5d8a" if correcta is None else "#b8c2cf"])
    barras = alt.Chart(datos).mark_bar().encode(
        x=alt.X("personas:Q", title=None, axis=None),
        y=alt.Y("opción:N", sort=None, title=None, axis=alt.Axis(labelFontSize=16, labelLimit=500)),
        color=alt.Color("es:N", scale=colores, legend=None))
    etiquetas = barras.mark_text(align="left", dx=6, fontSize=16).encode(text="texto:N")
    return (barras + etiquetas).properties(height=45 * len(opciones))


# ------------------------------------------------------------------ pantalla grande
@st.fragment(run_every=1)
def pantalla():
    est = almacen.estado()
    if not est:
        st.info("Abra la sala desde la barra lateral.")
        return
    banco = bancos[est["banco"]]
    fase, pregunta, restante = almacen.situacion(est)
    total = len(banco["preguntas"])

    if fase == "espera":
        apodos = almacen.participantes(est["edicion"])
        enlace = st.session_state.get("enlace") or "el enlace del concurso"
        chips = "".join(f'<span class="chip">{html.escape(a)}</span>' for a in apodos)
        st.markdown(f'<div class="tarjeta oscura"><h2>{html.escape(banco["titulo"])}</h2>'
                    f'<p style="font-size:1.4rem">Entre desde su celular a <b>{html.escape(enlace)}</b> '
                    f'y escriba su apodo.</p><h3>{len(apodos)} participantes</h3>'
                    f'<div class="chips">{chips}</div></div>', unsafe_allow_html=True)
        return

    if fase == "fin":
        st.markdown(f"### 🏁 {html.escape(banco['titulo'])}: podio")
        st.markdown(estilo.podio(almacen.ranking(est["edicion"], est["banco"])), unsafe_allow_html=True)
        st.markdown(f"#### Total acumulado de la edición «{html.escape(est['edicion'])}»")
        st.dataframe(almacen.ranking(est["edicion"]).head(10), hide_index=True, width="stretch")
        return

    if almacen.es_nube(pregunta):                   # nube de palabras: crece en vivo
        textos = almacen.palabras(est["edicion"], est["banco"], est["indice"])["texto"]
        st.markdown(participacion(est, len(textos)), unsafe_allow_html=True)
        izquierda, derecha = st.columns([5, 1])
        izquierda.markdown(f'<div class="contador"><span>Pregunta {est["indice"] + 1} de {total} · '
                           f'nube de palabras, sin puntos</span></div><div class="pregunta-grande">'
                           f'{html.escape(pregunta["texto"])}</div>', unsafe_allow_html=True)
        reloj = f"{restante:.0f}" if fase == "pregunta" else "✔"
        poco = " poco" if fase == "pregunta" and restante <= 5 else ""
        derecha.markdown(f'<div class="reloj{poco}">{reloj}</div><p style="text-align:center">'
                         f'{len(textos)} respuestas</p>', unsafe_allow_html=True)
        if fase == "pregunta" and derecha.button("⏹ Cerrar", key=f"cerrar{est['indice']}",
                                                 type="primary", width="stretch"):
            almacen.revelar_ya(est)
            st.rerun(scope="fragment")
        st.markdown(estilo.nube(textos), unsafe_allow_html=True)
        avanzar_solo(est, fase, restante)
        return

    datos = almacen.respuestas(est["edicion"])
    datos = datos[(datos["banco"] == est["banco"]) & (datos["indice"] == est["indice"])]
    encuesta = pregunta.get("correcta") is None
    st.markdown(participacion(est, len(datos)), unsafe_allow_html=True)
    izquierda, derecha = st.columns([5, 1])
    izquierda.markdown(f'<div class="contador"><span>Pregunta {est["indice"] + 1} de {total}'
                       f'{" · encuesta, sin puntos" if encuesta else ""}</span></div>'
                       f'<div class="pregunta-grande">{html.escape(pregunta["texto"])}</div>',
                       unsafe_allow_html=True)

    if fase == "pregunta":
        poco = " poco" if restante <= 5 else ""
        derecha.markdown(f'<div class="reloj{poco}">{restante:.0f}</div>'
                         f'<p style="text-align:center">{"tiempo de referencia" if restante > 0 else "tiempo cumplido"}</p>',
                         unsafe_allow_html=True)
        if derecha.button("⏹ Cerrar", key=f"cerrar{est['indice']}", type="primary", width="stretch"):
            almacen.revelar_ya(est)
            st.rerun(scope="fragment")
        st.markdown(estilo.mosaico(pregunta["opciones"]), unsafe_allow_html=True)
        avanzar_solo(est, fase, restante)
        return

    # cerrada: cuántos eligieron cada opción, la correcta y por qué
    conteos = [int((datos["opcion"] == i).sum()) for i in range(len(pregunta["opciones"]))]
    derecha.markdown('<div class="reloj">✔</div><p style="text-align:center">cerrada</p>',
                     unsafe_allow_html=True)
    st.markdown(estilo.mosaico(pregunta["opciones"], conteos, pregunta.get("correcta"), revelada=True),
                unsafe_allow_html=True)
    grafico, explicacion = st.columns([3, 2])
    grafico.markdown(f"**Cuántos eligieron cada respuesta** ({len(datos)} respuestas)")
    grafico.altair_chart(grafico_respuestas(pregunta["opciones"], conteos, pregunta.get("correcta")),
                         width="stretch")
    if encuesta:
        explicacion.info("Encuesta: no tiene respuesta correcta y no da puntos. Es para conocernos.")
    else:
        texto = f"**✔ Respuesta correcta: {pregunta['opciones'][pregunta['correcta']]}**"
        if pregunta.get("explicacion"):
            texto += f"\n\n{pregunta['explicacion']}"
        explicacion.success(texto)
        st.markdown("#### Top 5 del juego")
        st.dataframe(almacen.ranking(est["edicion"], est["banco"]).head(5), hide_index=True,
                     width="stretch")
    avanzar_solo(est, fase, restante)


def participacion(est, respondieron):
    """Cuántas personas están dentro y cuántas ya respondieron esta pregunta."""
    dentro = len(almacen.participantes(est["edicion"]))
    return (f'<div class="contador"><span>👥 {dentro} participando</span>'
            f'<span>✍️ {respondieron} de {dentro} ya respondieron</span></div>')


def avanzar_solo(est, fase, restante):
    """Con "Avanzar solo": cierra al acabarse el tiempo y, tras la pausa, pasa a la siguiente."""
    if not st.session_state.get("automatico"):
        return
    if fase == "pregunta" and restante <= 0:
        almacen.revelar_ya(est)
    elif fase == "revelada" and time.time() - est["inicio"] > almacen.PAUSA_REVELACION:
        almacen.siguiente(est)


pantalla()
