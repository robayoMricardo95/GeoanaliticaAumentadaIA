"""Hacerle una pregunta al agente y recibir todo lo que el tablero necesita mostrar."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable

from langchain_core.messages import AIMessage
from langgraph.errors import GraphRecursionError

from geoia.agentes.almacen import Llamada, turno_nuevo

#: Pasos máximos por pregunta (regla 21.1): evita que el agente entre en un ciclo.
LIMITE_PASOS = 12


@dataclass
class Respuesta:
    """Lo que devuelve ``preguntar``: el texto y todo lo que pasó para llegar a él."""

    pregunta: str
    conversacion: str
    texto: str = ""
    llamadas: list[Llamada] = field(default_factory=list)
    artefactos: list[Any] = field(default_factory=list)
    segundos: float = 0.0
    tokens_entrada: int = 0
    tokens_salida: int = 0
    error: str | None = None


def _texto(mensaje: AIMessage) -> str:
    texto = getattr(mensaje, "text", None)  # propiedad en langchain-core 1.x
    return str(texto) if isinstance(texto, str) else str(mensaje.content)


def _mensaje_de_error(error: Exception) -> str:
    nombre = type(error).__name__
    if isinstance(error, GraphRecursionError):
        return (f"La pregunta necesitó demasiados pasos (más de {LIMITE_PASOS}). Hágala más "
                "concreta, por ejemplo con una sola provincia.")
    if "Authentication" in nombre or "401" in str(error):
        return "La clave de Claude no es válida: revise ANTHROPIC_API_KEY en .env."
    if "Permission" in nombre or "credit" in str(error).lower():
        return "La cuenta de Claude no tiene saldo o permiso para ese modelo: revise su consola."
    if "Timeout" in nombre or "Connection" in nombre:
        return "No hubo respuesta a tiempo (revise su conexión a internet) y vuelva a preguntar."
    return f"El agente no pudo responder ({nombre}): {error}"


def preguntar(agente, pregunta: str, conversacion: str,
              al_avanzar: Callable[[str], None] | None = None, registrar: bool = True,
              ruta=None) -> Respuesta:
    """Le hace una pregunta al agente y devuelve el texto, las herramientas usadas y los mapas.

    Mientras el agente trabaja, ``al_avanzar`` recibe mensajes como "Consultando la
    herramienta contar_por_zona…" (el chat los muestra). Si algo falla (clave, límite de pasos,
    internet), la respuesta trae un ``error`` claro y la conversación no se pierde.

    Parámetros:
        agente: el agente único o el coordinador.
        pregunta: la pregunta en español.
        conversacion: id de la conversación (``thread_id``); la memoria la usa para el contexto.
        al_avanzar: función opcional para mostrar el avance.
        registrar: si es True, anota la consulta en la bitácora.
        ruta: archivo de la memoria (por defecto ``datos/generados/agente.sqlite``).

    Devuelve:
        Una ``Respuesta`` con ``texto``, ``llamadas`` (herramienta y parámetros),
        ``artefactos`` (mapas y tablas), ``segundos``, tokens y ``error``.

    Ejemplo:
        >>> respuesta = preguntar(coordinador, "¿Qué provincia tiene la tasa más alta?",
        ...                       nueva_conversacion())  # doctest: +SKIP
    """
    turno = turno_nuevo(al_avanzar)
    inicio = time.perf_counter()
    respuesta = Respuesta(pregunta=pregunta, conversacion=conversacion)
    turno.avisar("Pensando…")
    configuracion = {"configurable": {"thread_id": conversacion}, "recursion_limit": LIMITE_PASOS}
    ultimo = None
    try:
        for evento in agente.stream({"messages": [{"role": "user", "content": pregunta}]},
                                    configuracion, stream_mode="updates"):
            for datos in evento.values():
                for mensaje in (datos or {}).get("messages", []):
                    if isinstance(mensaje, AIMessage):
                        turno.sumar_tokens(mensaje)
                        if not mensaje.tool_calls:
                            ultimo = mensaje
    except Exception as error:  # noqa: BLE001 - cualquier falla se informa con un mensaje claro
        respuesta.error = _mensaje_de_error(error)
    respuesta.texto = _texto(ultimo) if ultimo is not None else ""
    respuesta.llamadas = list(turno.llamadas)
    respuesta.artefactos = list(turno.artefactos.values())
    respuesta.tokens_entrada, respuesta.tokens_salida = turno.tokens_entrada, turno.tokens_salida
    respuesta.segundos = time.perf_counter() - inicio
    if registrar:
        from geoia.agentes.memoria import registrar_consulta

        registrar_consulta(respuesta, ruta)
    return respuesta


__all__ = ["LIMITE_PASOS", "Respuesta", "preguntar"]
