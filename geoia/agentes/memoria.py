"""Memoria que sobrevive al cerrar el tablero: conversaciones y bitácora en SQLite.

Un solo archivo, ``datos/generados/agente.sqlite`` (no se sube al repositorio):

- las tablas del checkpointer de LangGraph guardan los mensajes de cada conversación;
- ``conversaciones`` guarda el título y las fechas de cada una;
- ``bitacora`` guarda cada consulta: pregunta, herramientas y parámetros, tiempo y tokens.

Nunca se guardan claves ni datos de personas. Las herramientas del agente no escriben aquí:
escribe el chat (regla 21.1).
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd

from geoia import DATOS_GENERADOS

#: Archivo de la memoria del agente.
RUTA_MEMORIA = DATOS_GENERADOS / "agente.sqlite"
_LARGO_TITULO = 80

_TABLAS = """
CREATE TABLE IF NOT EXISTS conversaciones (
    id TEXT PRIMARY KEY, titulo TEXT NOT NULL, creada TEXT NOT NULL, actualizada TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS bitacora (
    id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL, conversacion TEXT NOT NULL,
    pregunta TEXT NOT NULL, herramientas TEXT NOT NULL, segundos REAL, tokens_entrada INTEGER,
    tokens_salida INTEGER, error TEXT);
"""


def _conectar(ruta=None) -> sqlite3.Connection:
    ruta = Path(ruta) if ruta else RUTA_MEMORIA
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(ruta, check_same_thread=False)
    try:
        conexion.executescript(_TABLAS)
        return conexion
    except sqlite3.DatabaseError:
        conexion.close()  # en Windows no se puede renombrar un archivo abierto
        danado = ruta.with_suffix(".sqlite.danado")
        ruta.replace(danado)
        print(f"⚠️ La memoria {ruta.name} estaba dañada: se guardó como {danado.name} y se creó "
              "una nueva vacía.")
        conexion = sqlite3.connect(ruta, check_same_thread=False)
        conexion.executescript(_TABLAS)
        return conexion


def abrir_memoria(ruta=None):
    """Abre la memoria del agente (checkpointer SQLite de LangGraph).

    Con ella, una conversación sigue disponible después de cerrar el tablero. Si el archivo
    está dañado, se guarda aparte y se crea uno nuevo.

    Parámetros:
        ruta: archivo de la base (por defecto ``datos/generados/agente.sqlite``).

    Devuelve:
        Un ``SqliteSaver`` para el parámetro ``checkpointer`` de los agentes.

    Ejemplo:
        >>> memoria = abrir_memoria()  # doctest: +SKIP
    """
    from langgraph.checkpoint.sqlite import SqliteSaver

    return SqliteSaver(_conectar(ruta))


def nueva_conversacion() -> str:
    """Devuelve un identificador nuevo de conversación (el ``thread_id`` del agente).

    Ejemplo:
        >>> len(nueva_conversacion())
        32
    """
    return uuid.uuid4().hex


def _herramientas_json(respuesta) -> str:
    return json.dumps([{"herramienta": ll.herramienta, "parametros": ll.parametros,
                        "especialista": ll.especialista} for ll in respuesta.llamadas],
                      ensure_ascii=False, default=str)


def registrar_consulta(respuesta, ruta=None) -> None:
    """Anota una consulta en la bitácora y actualiza su conversación.

    Guarda la pregunta, las herramientas con sus parámetros, el tiempo, los tokens y el error
    (si hubo). No guarda los resúmenes de las herramientas ni ningún resultado de Google.

    Parámetros:
        respuesta: la ``Respuesta`` de ``preguntar``.
        ruta: archivo de la base.

    Ejemplo:
        >>> registrar_consulta(respuesta)  # doctest: +SKIP
    """
    ahora = datetime.now().isoformat(timespec="seconds")
    conexion = _conectar(ruta)
    try:
        with conexion:
            conexion.execute(
                "INSERT INTO bitacora (fecha, conversacion, pregunta, herramientas, segundos, "
                "tokens_entrada, tokens_salida, error) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (ahora, respuesta.conversacion, respuesta.pregunta, _herramientas_json(respuesta),
                 round(respuesta.segundos, 2), respuesta.tokens_entrada, respuesta.tokens_salida,
                 respuesta.error))
            conexion.execute(
                "INSERT INTO conversaciones (id, titulo, creada, actualizada) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(id) DO UPDATE SET actualizada = excluded.actualizada",
                (respuesta.conversacion, respuesta.pregunta[:_LARGO_TITULO], ahora, ahora))
    finally:
        conexion.close()


def listar_conversaciones(n: int = 20, ruta=None) -> pd.DataFrame:
    """Lista las conversaciones guardadas, de la más reciente a la más antigua.

    Parámetros:
        n: cuántas mostrar (por defecto 20).
        ruta: archivo de la base.

    Devuelve:
        DataFrame con ``id``, ``titulo``, ``creada`` y ``actualizada``.

    Ejemplo:
        >>> listar_conversaciones()  # doctest: +SKIP
    """
    conexion = _conectar(ruta)
    try:
        return pd.read_sql_query("SELECT * FROM conversaciones ORDER BY actualizada DESC, rowid "
                                 "DESC LIMIT ?", conexion, params=(int(n),))
    finally:
        conexion.close()


def _legible(herramientas_json: str) -> str:
    llamadas = json.loads(herramientas_json or "[]")
    partes = []
    for ll in llamadas:
        parametros = ", ".join(f"{k}={v}" for k, v in ll["parametros"].items() if v is not None)
        partes.append(f"{ll['herramienta']}({parametros})")
    return " · ".join(partes) or "ninguna"


def leer_bitacora(conversacion: str | None = None, n: int = 50, ruta=None) -> pd.DataFrame:
    """Lee la bitácora de consultas: el historial del agente.

    Parámetros:
        conversacion: id de una conversación (por defecto, todas).
        n: cuántas filas (las más recientes).
        ruta: archivo de la base.

    Devuelve:
        DataFrame con ``fecha``, ``pregunta``, ``herramientas`` (legible), ``segundos``,
        ``tokens_entrada``, ``tokens_salida``, ``error``, ``conversacion`` y ``llamadas`` (la
        lista con nombres y parámetros, para volver a dibujar).

    Ejemplo:
        >>> leer_bitacora()  # doctest: +SKIP
    """
    conexion = _conectar(ruta)
    try:
        consulta = "SELECT * FROM bitacora"
        parametros: tuple = ()
        if conversacion:
            consulta += " WHERE conversacion = ?"
            parametros = (conversacion,)
        consulta += " ORDER BY id DESC LIMIT ?"
        tabla = pd.read_sql_query(consulta, conexion, params=(*parametros, int(n)))
    finally:
        conexion.close()
    tabla["llamadas"] = tabla["herramientas"].map(lambda h: json.loads(h or "[]"))
    tabla["herramientas"] = tabla["herramientas"].map(_legible)
    return tabla[["fecha", "pregunta", "herramientas", "segundos", "tokens_entrada",
                  "tokens_salida", "error", "conversacion", "llamadas"]]


def mensajes_de(agente, conversacion: str) -> list[dict]:
    """Recupera los mensajes de una conversación guardada, listos para mostrar.

    Parámetros:
        agente: el agente con su checkpointer.
        conversacion: id de la conversación.

    Devuelve:
        Lista de ``{"rol": "usuario" | "asistente", "texto": ...}`` en orden.

    Ejemplo:
        >>> mensajes_de(coordinador, conversacion)  # doctest: +SKIP
    """
    from langchain_core.messages import AIMessage, HumanMessage

    estado = agente.get_state({"configurable": {"thread_id": conversacion}})
    mensajes = []
    for mensaje in (estado.values or {}).get("messages", []):
        if isinstance(mensaje, HumanMessage):
            mensajes.append({"rol": "usuario", "texto": str(mensaje.content)})
        elif isinstance(mensaje, AIMessage) and not mensaje.tool_calls:
            texto = mensaje.text if isinstance(getattr(mensaje, "text", None), str) else \
                str(mensaje.content)
            mensajes.append({"rol": "asistente", "texto": texto})
    return mensajes


__all__ = ["RUTA_MEMORIA", "abrir_memoria", "leer_bitacora", "listar_conversaciones",
           "mensajes_de", "nueva_conversacion", "registrar_consulta"]
