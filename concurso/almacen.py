"""Dónde se guarda el concurso: estado de la partida, participantes y respuestas.

En la computadora usa un archivo SQLite (concurso/datos/concurso.db). En la nube basta con poner
la dirección de una base Postgres en los secretos:

    [base_de_datos]
    url = "postgresql+psycopg2://usuario:clave@servidor:5432/base"

Todo el histórico queda en la tabla `respuestas`.
"""

import json
import time
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text

CARPETA = Path(__file__).resolve().parent
CARPETA_PREGUNTAS = CARPETA / "preguntas"
PAUSA_REVELACION = 12  # segundos que se muestra el resultado antes de avanzar solo

TABLAS = [
    """CREATE TABLE IF NOT EXISTS estado (
        clave TEXT PRIMARY KEY, edicion TEXT, banco TEXT, indice INTEGER, inicio REAL, fase TEXT)""",
    """CREATE TABLE IF NOT EXISTS participantes (
        edicion TEXT, apodo TEXT, creado REAL, PRIMARY KEY (edicion, apodo))""",
    """CREATE TABLE IF NOT EXISTS respuestas (
        edicion TEXT, banco TEXT, indice INTEGER, apodo TEXT, opcion INTEGER, segundos REAL,
        correcta INTEGER, puntos INTEGER, momento REAL,
        PRIMARY KEY (edicion, banco, indice, apodo))""",
    """CREATE TABLE IF NOT EXISTS palabras (
        edicion TEXT, banco TEXT, indice INTEGER, apodo TEXT, texto TEXT, momento REAL,
        PRIMARY KEY (edicion, banco, indice, apodo))""",
]


def _secreto(*claves, defecto=None):
    """Lee st.secrets[clave1][clave2]...; si no hay archivo de secretos, devuelve el defecto."""
    try:
        valor = st.secrets
        for clave in claves:
            valor = valor[clave]
        return valor
    except Exception:
        return defecto


@st.cache_resource
def motor():
    url = _secreto("base_de_datos", "url")
    if not url:
        (CARPETA / "datos").mkdir(exist_ok=True)
        url = f"sqlite:///{(CARPETA / 'datos' / 'concurso.db').as_posix()}"
    m = create_engine(url, pool_pre_ping=True)
    with m.begin() as c:
        for tabla in TABLAS:
            c.execute(text(tabla))
    return m


def clave_presentador() -> str | None:
    """La clave va en .streamlit/secrets.toml (no se sube a Git). Sin ella, nadie entra."""
    clave = _secreto("clave_presentador")
    return str(clave) if clave else None


@st.cache_data
def bancos() -> dict:
    """Los juegos disponibles: un archivo JSON por juego en concurso/preguntas/."""
    return {p.stem: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(CARPETA_PREGUNTAS.glob("*.json"))}


# ------------------------------------------------------------------ estado de la partida
def estado() -> dict | None:
    with motor().connect() as c:
        fila = c.execute(text("SELECT edicion, banco, indice, inicio, fase FROM estado "
                              "WHERE clave = 'actual'")).mappings().first()
    return dict(fila) if fila else None


def poner_estado(edicion: str, banco: str, indice: int, fase: str, inicio: float | None = None):
    with motor().begin() as c:
        c.execute(text("DELETE FROM estado WHERE clave = 'actual'"))
        c.execute(text("INSERT INTO estado VALUES ('actual', :e, :b, :i, :t, :f)"),
                  {"e": edicion, "b": banco, "i": indice, "t": inicio or time.time(), "f": fase})


def situacion(est: dict) -> tuple[str, dict | None, float]:
    """Fase real (espera, pregunta, revelada, fin), la pregunta en curso y los segundos que quedan."""
    if est["fase"] != "pregunta":
        return est["fase"], None, 0.0
    pregunta = bancos()[est["banco"]]["preguntas"][est["indice"]]
    restante = pregunta.get("segundos", 20) - (time.time() - est["inicio"])
    return ("pregunta" if restante > 0 else "revelada"), pregunta, max(0.0, restante)


def siguiente(est: dict):
    total = len(bancos()[est["banco"]]["preguntas"])
    indice = est["indice"] + 1
    if indice >= total:
        poner_estado(est["edicion"], est["banco"], est["indice"], "fin")
    else:
        poner_estado(est["edicion"], est["banco"], indice, "pregunta", time.time())


def anterior(est: dict):
    """Vuelve a la pregunta anterior ya revelada: muestra su resultado sin volver a abrir el tiempo."""
    if est["fase"] == "fin":
        indice = est["indice"]                      # desde el podio, a la última pregunta
    else:
        indice = est["indice"] - 1
    if indice < 0:
        poner_estado(est["edicion"], est["banco"], -1, "espera")
        return
    pregunta = bancos()[est["banco"]]["preguntas"][indice]
    poner_estado(est["edicion"], est["banco"], indice, "pregunta",
                 time.time() - pregunta.get("segundos", 20) - 0.1)


def revelar_ya(est: dict):
    """Termina el tiempo de la pregunta actual (corre el inicio hacia atrás)."""
    pregunta = bancos()[est["banco"]]["preguntas"][est["indice"]]
    poner_estado(est["edicion"], est["banco"], est["indice"], "pregunta",
                 time.time() - pregunta.get("segundos", 20) - 0.1)


# ------------------------------------------------------------------ participantes y respuestas
def inscribir(edicion: str, apodo: str):
    with motor().begin() as c:
        c.execute(text("INSERT INTO participantes VALUES (:e, :a, :t) ON CONFLICT DO NOTHING"),
                  {"e": edicion, "a": apodo, "t": time.time()})


def participantes(edicion: str) -> list[str]:
    with motor().connect() as c:
        filas = c.execute(text("SELECT apodo FROM participantes WHERE edicion = :e ORDER BY creado"),
                          {"e": edicion}).all()
    return [f[0] for f in filas]


def responder(est: dict, apodo: str, opcion: int) -> bool:
    """Guarda una respuesta. Puntos: hasta 1000 si acierta, más mientras más rápido; encuestas, 0."""
    pregunta = bancos()[est["banco"]]["preguntas"][est["indice"]]
    limite = pregunta.get("segundos", 20)
    segundos = time.time() - est["inicio"]
    if segundos > limite:
        return False
    if pregunta.get("correcta") is None:            # encuesta: no hay respuesta correcta
        correcta, puntos = -1, 0
    else:
        correcta = int(opcion == pregunta["correcta"])
        puntos = round(1000 * (1 - 0.5 * segundos / limite)) if correcta else 0
    with motor().begin() as c:
        c.execute(text("INSERT INTO respuestas VALUES (:e, :b, :i, :a, :o, :s, :c, :p, :t) "
                       "ON CONFLICT DO NOTHING"),
                  {"e": est["edicion"], "b": est["banco"], "i": est["indice"], "a": apodo,
                   "o": opcion, "s": round(segundos, 2), "c": correcta, "p": puntos, "t": time.time()})
    return True


def responder_texto(est: dict, apodo: str, texto: str) -> bool:
    """Guarda la respuesta abierta de una pregunta de nube de palabras (no da puntos)."""
    pregunta = bancos()[est["banco"]]["preguntas"][est["indice"]]
    if time.time() - est["inicio"] > pregunta.get("segundos", 20):
        return False
    limpio = " ".join(texto.split()).strip()[:40]
    if not limpio:
        return False
    with motor().begin() as c:
        c.execute(text("INSERT INTO palabras VALUES (:e, :b, :i, :a, :x, :t) ON CONFLICT DO NOTHING"),
                  {"e": est["edicion"], "b": est["banco"], "i": est["indice"], "a": apodo,
                   "x": limpio, "t": time.time()})
    return True


def palabras(edicion: str, banco: str | None = None, indice: int | None = None) -> pd.DataFrame:
    """Respuestas abiertas; con banco e índice, solo las de esa pregunta."""
    consulta = "SELECT * FROM palabras WHERE edicion = :e"
    parametros = {"e": edicion}
    if banco is not None:
        consulta += " AND banco = :b AND indice = :i"
        parametros |= {"b": banco, "i": indice}
    with motor().connect() as c:
        return pd.read_sql(text(consulta), c, params=parametros)


def es_nube(pregunta: dict) -> bool:
    return pregunta.get("tipo") == "nube"


def respuestas(edicion: str | None = None) -> pd.DataFrame:
    consulta = "SELECT * FROM respuestas" + (" WHERE edicion = :e" if edicion else "")
    with motor().connect() as c:
        return pd.read_sql(text(consulta), c, params={"e": edicion} if edicion else {})


def mi_respuesta(est: dict, apodo: str) -> dict | None:
    pregunta = bancos()[est["banco"]]["preguntas"][est["indice"]]
    if es_nube(pregunta):
        with motor().connect() as c:
            fila = c.execute(text("SELECT texto FROM palabras WHERE edicion = :e AND banco = :b "
                                  "AND indice = :i AND apodo = :a"),
                             {"e": est["edicion"], "b": est["banco"], "i": est["indice"],
                              "a": apodo}).mappings().first()
        return dict(fila) if fila else None
    with motor().connect() as c:
        fila = c.execute(text("SELECT opcion, correcta, puntos FROM respuestas WHERE edicion = :e "
                              "AND banco = :b AND indice = :i AND apodo = :a"),
                         {"e": est["edicion"], "b": est["banco"], "i": est["indice"],
                          "a": apodo}).mappings().first()
    return dict(fila) if fila else None


def ranking(edicion: str, banco: str | None = None) -> pd.DataFrame:
    """Puntos por apodo (de un juego o de toda la edición), del mayor al menor."""
    datos = respuestas(edicion)
    if banco:
        datos = datos[datos["banco"] == banco]
    todos = pd.DataFrame({"apodo": participantes(edicion)})
    tabla = (datos.groupby("apodo", as_index=False)
             .agg(puntos=("puntos", "sum"), aciertos=("correcta", lambda s: int((s == 1).sum()))))
    tabla = todos.merge(tabla, on="apodo", how="outer").fillna({"puntos": 0, "aciertos": 0})
    tabla = tabla.astype({"puntos": int, "aciertos": int})
    tabla = tabla.sort_values(["puntos", "aciertos"], ascending=False).reset_index(drop=True)
    tabla.insert(0, "puesto", range(1, len(tabla) + 1))
    return tabla
