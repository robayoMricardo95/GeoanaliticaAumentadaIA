"""Página del participante: se abre en el celular, se entra con un apodo y se responde."""

import html

import streamlit as st

import almacen
import estilo

estilo.cabeza("🏆 Concurso")

# El apodo queda en la dirección (?apodo=...): si recarga la página, sigue dentro con el mismo apodo
if "apodo" not in st.session_state and st.query_params.get("apodo"):
    st.session_state["apodo"] = st.query_params["apodo"]

if "apodo" not in st.session_state:
    with st.form("entrar"):
        st.markdown("**Escriba su apodo.** Use **el mismo** en la apertura y en el cierre: el premio "
                    "es para el mejor puntaje total.")
        apodo = st.text_input("Apodo", max_chars=20, placeholder="Por ejemplo: GeoAna")
        if st.form_submit_button("Entrar", type="primary", width="stretch") and apodo.strip():
            st.session_state["apodo"] = apodo.strip()
            st.query_params["apodo"] = apodo.strip()
            st.rerun()
    st.stop()

apodo = st.session_state["apodo"]


@st.fragment(run_every=1)
def juego():
    est = almacen.estado()
    if not est:
        st.info(f"Hola, **{apodo}**. El concurso todavía no empieza: espere en esta pantalla.")
        return
    if st.session_state.get("inscrito") != est["edicion"]:
        almacen.inscribir(est["edicion"], apodo)
        st.session_state["inscrito"] = est["edicion"]

    fase, pregunta, restante = almacen.situacion(est)
    banco = almacen.bancos()[est["banco"]]

    if fase == "espera":
        st.markdown(f'<div class="tarjeta oscura"><h3>¡Está dentro, {html.escape(apodo)}!</h3>'
                    f'<p>{html.escape(banco["titulo"])}. Mire la pantalla del proyector: la primera '
                    f'pregunta aparece aquí sola.</p></div>', unsafe_allow_html=True)
        return

    if fase == "fin":
        total = almacen.ranking(est["edicion"])
        fila = total[total["apodo"] == apodo]
        if not fila.empty:
            f = fila.iloc[0]
            st.markdown(f'<div class="resultado neutro">Puntaje total de la edición'
                        f'<b>{int(f["puntos"]):,} puntos</b>Puesto {int(f["puesto"])} de {len(total)}'
                        f'</div>'.replace(",", " "), unsafe_allow_html=True)
        st.caption("¡Gracias por jugar! El podio está en la pantalla del proyector.")
        return

    total = len(banco["preguntas"])
    st.markdown(f'<div class="contador"><span>Pregunta {est["indice"] + 1} de {total}</span>'
                f'<span>{html.escape(apodo)}</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="pregunta-media">{html.escape(pregunta["texto"])}</div>',
                unsafe_allow_html=True)
    mia = almacen.mi_respuesta(est, apodo)
    encuesta = pregunta.get("correcta") is None

    if almacen.es_nube(pregunta):                   # pregunta abierta: nube de palabras
        if fase == "pregunta" and mia is None:
            st.progress(min(1.0, max(0.0, restante / pregunta.get("segundos", 20))), text=f"⏱ {restante:.0f} s" if restante > 0 else "⏱ Tiempo cumplido: aún puede responder")
            with st.form(f"nube{est['indice']}", clear_on_submit=True):
                texto = st.text_input("Su respuesta (una o pocas palabras)", max_chars=40)
                if st.form_submit_button("Enviar", type="primary", width="stretch") and texto.strip():
                    if not almacen.responder_texto(est, apodo, texto):
                        st.warning("La pregunta ya se cerró.")
                    st.rerun(scope="fragment")
        elif mia is not None:
            st.markdown(f'<div class="resultado neutro"><b>✔ Enviado</b>«{html.escape(mia["texto"])}». '
                        f'Mire la nube en la pantalla.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="resultado neutro"><b>⏹ Pregunta cerrada</b>Mire la nube en '
                        'la pantalla.</div>', unsafe_allow_html=True)
        return

    if fase == "pregunta" and mia is None:
        st.progress(min(1.0, max(0.0, restante / pregunta.get("segundos", 20))), text=f"⏱ {restante:.0f} s" if restante > 0 else "⏱ Tiempo cumplido: aún puede responder")
        for i, texto in enumerate(pregunta["opciones"]):
            if i % 2 == 0:                          # dos opciones por fila, en el mismo orden que el proyector
                columnas = st.columns(2)
            with columnas[i % 2].container(key=f"op{i}"):
                if st.button(f"{estilo.FORMAS[i]}  {texto}", key=f"b{est['indice']}_{i}", width="stretch"):
                    if not almacen.responder(est, apodo, i):
                        st.warning("La pregunta ya se cerró.")
                    st.rerun(scope="fragment")
        return

    if fase == "pregunta":
        st.markdown('<div class="resultado neutro"><b>✔ Respuesta enviada</b>'
                    'Espere a que el profesor cierre la pregunta…</div>', unsafe_allow_html=True)
        return

    # se acabó el tiempo: cómo le fue
    if encuesta:
        st.markdown('<div class="resultado neutro"><b>¡Gracias!</b>Esta pregunta no da puntos: '
                    'es para conocernos.</div>', unsafe_allow_html=True)
    elif mia is None:
        st.markdown('<div class="resultado no"><b>⏹ Sin respuesta</b>La pregunta se cerró.</div>',
                    unsafe_allow_html=True)
    elif mia["correcta"] == 1:
        st.markdown(f'<div class="resultado si"><b>✔ ¡Correcto!</b>+{mia["puntos"]} puntos</div>',
                    unsafe_allow_html=True)
    else:
        correcta = pregunta["opciones"][pregunta["correcta"]]
        st.markdown(f'<div class="resultado no"><b>✘ Incorrecto</b>Era: {html.escape(correcta)}</div>',
                    unsafe_allow_html=True)
    if not encuesta and pregunta.get("explicacion"):
        st.info(pregunta["explicacion"])
    tabla = almacen.ranking(est["edicion"], est["banco"])
    fila = tabla[tabla["apodo"] == apodo]
    if not fila.empty:
        st.caption(f"En este juego va en el puesto {int(fila.iloc[0]['puesto'])} de {len(tabla)}, "
                   f"con {int(fila.iloc[0]['puntos'])} puntos.")


juego()
