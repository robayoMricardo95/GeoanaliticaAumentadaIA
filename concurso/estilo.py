"""Colores y piezas visuales del concurso (con la paleta de las presentaciones del curso)."""

import html

import streamlit as st

COLORES = ["#b4443c", "#2f5d8a", "#b9802f", "#3d7d5e"]
FORMAS = ["▲", "◆", "●", "■"]

CSS = """
<style>
.block-container {padding-top: 2.2rem; max-width: 1200px;}
.cabeza {display:flex; flex-wrap:wrap; align-items:baseline; column-gap:14px; margin-bottom:0.6rem;}
.cabeza h1 {margin:0; padding:0; font-size:1.8rem; color:#1e2a3b; white-space:nowrap;}
.cabeza span {color:#5d6b7e; font-weight:600;}
.tarjeta {background:#fff; border:1px solid #dfe4ec; border-radius:16px; padding:22px 26px;}
.oscura {background:linear-gradient(135deg,#0f1e33 0%,#1c3557 100%); color:#fff; border:none;}
.oscura h2, .oscura h3 {color:#fff;}
.pregunta-grande {font-size:2.3rem; font-weight:800; line-height:1.2; color:#1e2a3b; margin:0.3rem 0 1rem;}
.pregunta-media {font-size:1.4rem; font-weight:800; line-height:1.25; color:#1e2a3b; margin:0.2rem 0 0.8rem;}
.contador {display:flex; justify-content:space-between; color:#5d6b7e; font-weight:700;}
.reloj {font-size:3.6rem; font-weight:900; color:#2f5d8a; text-align:center; line-height:1;}
.reloj.poco {color:#b4443c;}
.mosaico {display:grid; grid-template-columns:1fr 1fr; gap:14px;}
.op {border-radius:14px; padding:20px 22px; color:#fff; font-size:1.45rem; font-weight:700;
     display:flex; gap:14px; align-items:center; min-height:84px;}
.op .forma {font-size:1.6rem;}
.op .n {margin-left:auto; background:rgba(255,255,255,.25); border-radius:999px; padding:2px 14px;}
.op.apagada {opacity:.28;}
.op.bien {outline:5px solid #ffd166;}
.chips {display:flex; flex-wrap:wrap; gap:8px;}
.chip {background:#eef2f7; color:#1e2a3b; border-radius:999px; padding:6px 14px; font-weight:700;}
.oscura .chip {background:rgba(255,255,255,.14); color:#fff;}
.podio {display:grid; grid-template-columns:1fr 1fr 1fr; gap:14px; align-items:end; text-align:center;}
.podio > div {border-radius:14px 14px 0 0; color:#fff; padding:14px 8px; font-weight:800;}
.podio .p1 {background:#b9802f; min-height:200px;} .podio .p2 {background:#5d6b7e; min-height:150px;}
.podio .p3 {background:#8a5a3b; min-height:115px;}
.podio span {display:block;} .podio .medalla {font-size:2.6rem;} .podio .apodo {font-size:1.4rem;} .podio .pts {opacity:.85;}
[data-baseweb="tab-highlight"] {background:#2f5d8a;}
button[role="tab"][aria-selected="true"] p {color:#2f5d8a;}
.resultado {text-align:center; padding:30px 10px; border-radius:16px; color:#fff;}
.resultado.si {background:#2f7d55;} .resultado.no {background:#b4443c;} .resultado.neutro {background:#2f5d8a;}
.resultado b {font-size:2.2rem; display:block;}
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background:#2f5d8a; border-color:#2f5d8a; color:#fff;}
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover {
  background:#1c3557; border-color:#1c3557; color:#fff;}
.nube {display:flex; flex-wrap:wrap; justify-content:center; align-items:center; gap:6px 22px;
       min-height:300px; padding:26px; background:#fff; border:1px solid #dfe4ec; border-radius:16px;}
.nube span {font-weight:800; line-height:1.1;}
.nube .vacia {color:#8a96a8; font-weight:600; font-size:1.3rem;}
/* botones de respuesta del participante: uno por color */
""" + "".join(
    f".st-key-op{i} button {{background:{c}; color:#fff; border:none; min-height:96px; border-radius:14px;}}"
    f".st-key-op{i} button p {{font-size:1.2rem; font-weight:700;}}"
    f".st-key-op{i} button:hover {{filter:brightness(1.1); color:#fff; border:none;}}"
    for i, c in enumerate(COLORES)) + "</style>"


def aplicar():
    st.markdown(CSS, unsafe_allow_html=True)


def cabeza(titulo: str, subtitulo: str = "Geoanalítica aumentada con IA"):
    st.markdown(f'<div class="cabeza"><h1>{html.escape(titulo)}</h1>'
                f'<span>{html.escape(subtitulo)}</span></div>', unsafe_allow_html=True)


def mosaico(opciones: list[str], conteos: list[int] | None = None, correcta: int | None = None,
            revelada: bool = False) -> str:
    """Las cuatro opciones en colores; al revelar, la correcta resalta y las demás se apagan."""
    piezas = []
    for i, texto in enumerate(opciones):
        clases = "op"
        if revelada and correcta is not None:
            clases += " bien" if i == correcta else " apagada"
        n = f'<span class="n">{conteos[i]}</span>' if conteos is not None else ""
        marca = " ✔" if revelada and i == correcta else ""
        piezas.append(f'<div class="{clases}" style="background:{COLORES[i]}">'
                      f'<span class="forma">{FORMAS[i]}</span>{html.escape(texto)}{marca}{n}</div>')
    return f'<div class="mosaico">{"".join(piezas)}</div>'


def podio(tabla) -> str:
    """Los tres primeros (tabla con columnas apodo y puntos, ya ordenada)."""
    medallas = {1: "🥇", 2: "🥈", 3: "🥉"}
    filas = tabla.head(3).to_dict("records")
    orden = [2, 1, 3]  # segundo, primero, tercero
    piezas = []
    for puesto in orden:
        if puesto <= len(filas):
            f = filas[puesto - 1]
            piezas.append(f'<div class="p{puesto}"><span class="medalla">{medallas[puesto]}</span>'
                          f'<span class="apodo">{html.escape(str(f["apodo"]))}</span>'
                          f'<span class="pts">{f["puntos"]:,} puntos</span></div>'.replace(",", " "))
        else:
            piezas.append("<span></span>")
    return f'<div class="podio">{"".join(piezas)}</div>'


def nube(textos) -> str:
    """Nube de palabras: cada respuesta, más grande mientras más personas la escribieron."""
    import zlib
    from collections import Counter

    limpios = [" ".join(str(t).split()) for t in textos if str(t).strip()]
    conteo = Counter(t.lower() for t in limpios)                 # "inec" e "INEC" cuentan juntos
    formas = {}                                                  # se muestra como la escribió la mayoría
    for forma, _ in Counter(limpios).most_common():               # de la forma más repetida a la menos
        formas.setdefault(forma.lower(), forma)
    if not conteo:
        return '<div class="nube"><span class="vacia">Las respuestas aparecerán aquí…</span></div>'
    maximo = max(conteo.values())
    paleta = COLORES + ["#5a5fa8", "#2b7a8b", "#1e2a3b"]
    piezas = []
    for palabra in sorted(conteo, key=lambda w: zlib.crc32(w.encode())):   # orden mezclado pero fijo
        n = conteo[palabra]
        tamano = 1.1 + 2.9 * (n - 1) / max(1, maximo - 1) if maximo > 1 else 1.8
        color = paleta[zlib.crc32(palabra.encode()) % len(paleta)]
        titulo = f"{n} persona" + ("s" if n > 1 else "")
        piezas.append(f'<span style="font-size:{tamano:.2f}rem; color:{color}" title="{titulo}">'
                      f'{html.escape(formas[palabra])}</span>')
    return f'<div class="nube">{"".join(piezas)}</div>'
