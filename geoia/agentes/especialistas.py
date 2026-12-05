"""El agente único y los especialistas del equipo.

Módulo 05: el agente único (para entender el ciclo) y el especialista "datos y mapas", con las
11 herramientas de los módulos 01 a 03. Los módulos 07 y 09 agregan sus especialistas al
registro ``ESPECIALISTAS`` sin tocar el coordinador.
"""

from __future__ import annotations

from langchain.agents import create_agent

from geoia.agentes.almacen import herramientas_para_agente
from geoia.agentes.instrucciones import INSTRUCCIONES_AGENTE, INSTRUCCIONES_ESPECIALISTA_DATOS
from geoia.agentes.modelo import crear_modelo


def crear_agente_unico(modelo=None, checkpointer=None):
    """Crea un agente con las 11 herramientas del curso: el ciclo pensar → herramienta → responder.

    Parámetros:
        modelo: un modelo de lenguaje (por defecto, Claude con ``MODELO_COORDINADOR``); en
            clase sin clave, ``ModeloEnsayo``.
        checkpointer: memoria de la conversación (opcional).

    Devuelve:
        El agente de ``create_agent``, listo para ``invoke`` o ``stream``.

    Ejemplo:
        >>> agente = crear_agente_unico()  # doctest: +SKIP
    """
    return create_agent(modelo if modelo is not None else crear_modelo("coordinador"),
                        herramientas_para_agente(), system_prompt=INSTRUCCIONES_AGENTE,
                        checkpointer=checkpointer, name="agente_unico")


def crear_especialista_datos(modelo=None):
    """Crea el especialista "datos y mapas" con las 11 herramientas de los módulos 01 a 03.

    No lleva memoria propia: responde la pregunta concreta que le pasa el coordinador.

    Parámetros:
        modelo: por defecto, Claude con ``MODELO_ESPECIALISTA`` (más pequeño y barato).

    Devuelve:
        El agente especialista.

    Ejemplo:
        >>> especialista = crear_especialista_datos()  # doctest: +SKIP
    """
    return create_agent(modelo if modelo is not None else crear_modelo("especialista"),
                        herramientas_para_agente(especialista="datos_y_mapas"),
                        system_prompt=INSTRUCCIONES_ESPECIALISTA_DATOS, name="datos_y_mapas")


#: Registro de especialistas: nombre de la herramienta del coordinador → (descripción, fábrica).
#: Los módulos 07 (estadística espacial) y 09 (predicción) agregan aquí los suyos.
ESPECIALISTAS = {
    "datos_y_mapas": (
        "Especialista en datos y mapas de Ecuador: provincias, cantones y parroquias del INEC; "
        "incidentes simulados contados por zona; tasas por 100 000 habitantes; zonas de "
        "influencia alrededor de colegios, hospitales y UPC; mapas de incidentes (coroplético, "
        "puntos, grupos, calor); calidad de coordenadas de los cajeros (semáforo) y "
        "estandarización o geocodificación de direcciones. Pásale la pregunta completa.",
        crear_especialista_datos,
    ),
}

__all__ = ["ESPECIALISTAS", "crear_agente_unico", "crear_especialista_datos"]
