"""El coordinador del equipo: recibe la pregunta y la reparte entre los especialistas.

Patrón de subagentes (constitución, regla 18): cada especialista es un agente propio envuelto
como herramienta del coordinador. El coordinador lleva la memoria de la conversación.
"""

from __future__ import annotations

from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from geoia.agentes.almacen import turno_actual
from geoia.agentes.especialistas import ESPECIALISTAS
from geoia.agentes.instrucciones import INSTRUCCIONES_COORDINADOR
from geoia.agentes.modelo import crear_modelo

#: Pasos máximos de un especialista por consulta (regla 21.1).
LIMITE_PASOS_ESPECIALISTA = 10


class _Consulta(BaseModel):
    pregunta: str = Field(description="La pregunta completa para el especialista, en español, "
                                      "con la provincia o zona aunque venga del contexto.")


def _texto(mensaje) -> str:
    texto = getattr(mensaje, "text", None)  # propiedad en langchain-core 1.x
    return str(texto) if isinstance(texto, str) else str(mensaje.content)


def _como_herramienta(nombre: str, descripcion: str, especialista) -> StructuredTool:
    def consultar(pregunta: str) -> str:
        turno = turno_actual()
        turno.avisar(f"Consultando al especialista «{nombre}»…")
        resultado = especialista.invoke({"messages": [{"role": "user", "content": pregunta}]},
                                        {"recursion_limit": LIMITE_PASOS_ESPECIALISTA})
        for mensaje in resultado["messages"]:
            if isinstance(mensaje, AIMessage):
                turno.sumar_tokens(mensaje)
        return _texto(resultado["messages"][-1])

    return StructuredTool.from_function(func=consultar, name=nombre, description=descripcion,
                                        args_schema=_Consulta)


def crear_coordinador(modelo=None, especialistas: dict | None = None, modelo_especialista=None,
                      checkpointer=None):
    """Crea el coordinador: no calcula, decide qué especialista responde cada pregunta.

    Parámetros:
        modelo: por defecto, Claude con ``MODELO_COORDINADOR``.
        especialistas: registro nombre → (descripción, fábrica); por defecto ``ESPECIALISTAS``.
        modelo_especialista: modelo para los especialistas (por defecto, ``MODELO_ESPECIALISTA``).
        checkpointer: memoria de la conversación (por ejemplo, ``abrir_memoria()``).

    Devuelve:
        El agente coordinador.

    Ejemplo:
        >>> coordinador = crear_coordinador(checkpointer=abrir_memoria())  # doctest: +SKIP
    """
    registro = ESPECIALISTAS if especialistas is None else especialistas
    herramientas = [_como_herramienta(nombre, descripcion, fabrica(modelo_especialista))
                    for nombre, (descripcion, fabrica) in registro.items()]
    return create_agent(modelo if modelo is not None else crear_modelo("coordinador"),
                        herramientas, system_prompt=INSTRUCCIONES_COORDINADOR,
                        checkpointer=checkpointer, name="coordinador")


__all__ = ["LIMITE_PASOS_ESPECIALISTA", "crear_coordinador"]
