"""El modelo de lenguaje del agente: Claude con la clave de ``.env``, o un modelo de ensayo.

Ningún nombre de modelo se escribe en el código (constitución, regla 17): salen de
``MODELO_COORDINADOR`` y ``MODELO_ESPECIALISTA``. Sin clave, el curso funciona con
``ModeloEnsayo``, que sigue un guion fijo y no usa internet.
"""

from __future__ import annotations

import itertools
import os
from typing import Literal

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from geoia import RAIZ, ErrorGeoIA

#: Mensaje cuando falta la clave (regla 22).
AVISO_SIN_CLAVE = (
    "Falta la clave de Claude. Copie .env.ejemplo como .env y complete ANTHROPIC_API_KEY, "
    "MODELO_COORDINADOR y MODELO_ESPECIALISTA. Sin clave, todo lo demás del curso funciona."
)

_VARIABLE_MODELO = {"coordinador": "MODELO_COORDINADOR", "especialista": "MODELO_ESPECIALISTA"}


def _cargar_env() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(RAIZ / ".env", override=False)
    except ImportError:  # pragma: no cover - python-dotenv está en la lista base
        pass


def _tiene(variable: str) -> bool:
    return bool(os.environ.get(variable, "").strip())


def hay_clave() -> bool:
    """Dice si hay clave de Claude y nombres de modelo en ``.env`` (sin mostrarlos).

    Devuelve:
        True si ``ANTHROPIC_API_KEY``, ``MODELO_COORDINADOR`` y ``MODELO_ESPECIALISTA`` tienen
        valor.

    Ejemplo:
        >>> isinstance(hay_clave(), bool)
        True
    """
    _cargar_env()
    return all(_tiene(v) for v in ("ANTHROPIC_API_KEY", *_VARIABLE_MODELO.values()))


def hay_langsmith() -> bool:
    """Dice si están activas las trazas de LangSmith (regla 18.1).

    Devuelve:
        True si ``LANGSMITH_TRACING=true`` y hay ``LANGSMITH_API_KEY`` y ``LANGSMITH_PROJECT``.

    Ejemplo:
        >>> isinstance(hay_langsmith(), bool)
        True
    """
    _cargar_env()
    return (os.environ.get("LANGSMITH_TRACING", "").strip().lower() == "true"
            and _tiene("LANGSMITH_API_KEY") and _tiene("LANGSMITH_PROJECT"))


def crear_modelo(rol: Literal["coordinador", "especialista"] = "coordinador"):
    """Crea el modelo de Claude para un rol, con el nombre que diga ``.env``.

    El coordinador suele ser un modelo grande y el especialista uno más pequeño y barato.

    Parámetros:
        rol: "coordinador" (``MODELO_COORDINADOR``) o "especialista" (``MODELO_ESPECIALISTA``).

    Devuelve:
        Un ``ChatAnthropic`` listo para ``create_agent``.

    Ejemplo:
        >>> crear_modelo("especialista")  # doctest: +SKIP
    """
    if rol not in _VARIABLE_MODELO:
        raise ErrorGeoIA(f"Rol '{rol}' no válido. Use 'coordinador' o 'especialista'.")
    if not hay_clave():
        raise ErrorGeoIA(AVISO_SIN_CLAVE)
    from langchain_anthropic import ChatAnthropic

    # Sin "temperature": los modelos Claude 5 solo aceptan el valor por defecto.
    return ChatAnthropic(model=os.environ[_VARIABLE_MODELO[rol]], max_tokens=2048, timeout=60,
                         max_retries=1)


def _mensajes(guion):
    numero = itertools.count(1)
    while True:
        for paso in guion:
            uso = {"input_tokens": 100, "output_tokens": 20, "total_tokens": 120}
            if paso[0] == "herramienta":
                _, nombre, argumentos = paso
                yield AIMessage(content="", usage_metadata=uso, tool_calls=[{
                    "name": nombre, "args": dict(argumentos), "id": f"ensayo-{next(numero)}",
                    "type": "tool_call"}])
            elif paso[0] == "responder":
                yield AIMessage(content=paso[1], usage_metadata=uso)
            else:
                raise ErrorGeoIA(f"Paso de guion no válido: {paso!r}. Use ('herramienta', nombre, "
                                 "argumentos) o ('responder', texto).")


class ModeloEnsayo(GenericFakeChatModel):
    """Modelo de ensayo: sigue un guion fijo, sin internet ni clave.

    Sirve para ver el ciclo del agente sin gastar, y para las pruebas. Cada paso del guion es
    una llamada a herramienta ``("herramienta", nombre, argumentos)`` o una respuesta final
    ``("responder", texto)``. Al terminar el guion, vuelve a empezar.

    Ejemplo:
        >>> modelo = ModeloEnsayo.con_guion([("herramienta", "listar_provincias", {}),
        ...                                  ("responder", "Hay 24 provincias.")])
    """

    @classmethod
    def con_guion(cls, guion: list[tuple]) -> "ModeloEnsayo":
        """Crea el modelo de ensayo a partir de un guion (ver la descripción de la clase)."""
        return cls(messages=_mensajes(list(guion)))

    def bind_tools(self, tools, **kwargs):  # noqa: ARG002 - el guion ya dice qué llamar
        return self


__all__ = ["AVISO_SIN_CLAVE", "ModeloEnsayo", "crear_modelo", "hay_clave", "hay_langsmith"]
