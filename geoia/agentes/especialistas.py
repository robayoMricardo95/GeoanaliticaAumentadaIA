"""El agente único y los especialistas del equipo.

Módulo 05: el agente único (para entender el ciclo) y el especialista "datos y mapas", con las
11 herramientas de los módulos 01 a 03. Módulo 06: el especialista "accesibilidad", con 4
herramientas de rutas, isócronas y cobertura. Módulo 07: el especialista "estadística espacial",
con 3 herramientas (Moran, zonas calientes y grupos de puntos). Módulo 08: el especialista
"geoestadística", con 4 herramientas (variograma, predicción en un punto, mapa de kriging y
comparación con random forest, XGBoost y procesos gaussianos). Módulo 09: el especialista
"modelos predictivos", con 3 herramientas (competencia con la nota honesta, SHAP y vecindad). Los
módulos siguientes agregan los
suyos al registro ``ESPECIALISTAS`` sin tocar el coordinador.
"""

from __future__ import annotations

from langchain.agents import create_agent

from geoia.agentes.almacen import herramientas_para_agente
from geoia.agentes.instrucciones import (INSTRUCCIONES_AGENTE,
                                        INSTRUCCIONES_ESPECIALISTA_ACCESIBILIDAD,
                                        INSTRUCCIONES_ESPECIALISTA_DATOS,
                                        INSTRUCCIONES_ESPECIALISTA_ESTADISTICA,
                                        INSTRUCCIONES_ESPECIALISTA_GEOESTADISTICA,
                                        INSTRUCCIONES_ESPECIALISTA_MODELOS)
from geoia.agentes.modelo import crear_modelo


def crear_agente_unico(modelo=None, checkpointer=None):
    """Crea un agente con todas las herramientas del curso (25): el ciclo pensar → herramienta → responder.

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
    from geoia.tools import HERRAMIENTAS_DATOS

    return create_agent(modelo if modelo is not None else crear_modelo("especialista"),
                        herramientas_para_agente(HERRAMIENTAS_DATOS, especialista="datos_y_mapas"),
                        system_prompt=INSTRUCCIONES_ESPECIALISTA_DATOS, name="datos_y_mapas")


def crear_especialista_accesibilidad(modelo=None):
    """Crea el especialista "accesibilidad" con las 4 herramientas del módulo 06.

    Parámetros:
        modelo: por defecto, Claude con ``MODELO_ESPECIALISTA``.

    Devuelve:
        El agente especialista.

    Ejemplo:
        >>> especialista = crear_especialista_accesibilidad()  # doctest: +SKIP
    """
    from geoia.tools import HERRAMIENTAS_ACCESIBILIDAD

    return create_agent(modelo if modelo is not None else crear_modelo("especialista"),
                        herramientas_para_agente(HERRAMIENTAS_ACCESIBILIDAD,
                                                 especialista="accesibilidad"),
                        system_prompt=INSTRUCCIONES_ESPECIALISTA_ACCESIBILIDAD,
                        name="accesibilidad")


def crear_especialista_estadistica(modelo=None):
    """Crea el especialista "estadística espacial" con las 3 herramientas del módulo 07.

    Parámetros:
        modelo: por defecto, Claude con ``MODELO_ESPECIALISTA``.

    Devuelve:
        El agente especialista.

    Ejemplo:
        >>> especialista = crear_especialista_estadistica()  # doctest: +SKIP
    """
    from geoia.tools import HERRAMIENTAS_ESTADISTICA

    return create_agent(modelo if modelo is not None else crear_modelo("especialista"),
                        herramientas_para_agente(HERRAMIENTAS_ESTADISTICA,
                                                 especialista="estadistica_espacial"),
                        system_prompt=INSTRUCCIONES_ESPECIALISTA_ESTADISTICA,
                        name="estadistica_espacial")


def crear_especialista_geoestadistica(modelo=None):
    """Crea el especialista "geoestadística" con las 4 herramientas del módulo 08.

    Parámetros:
        modelo: por defecto, Claude con ``MODELO_ESPECIALISTA``.

    Devuelve:
        El agente especialista.

    Ejemplo:
        >>> especialista = crear_especialista_geoestadistica()  # doctest: +SKIP
    """
    from geoia.tools import HERRAMIENTAS_GEOESTADISTICA

    return create_agent(modelo if modelo is not None else crear_modelo("especialista"),
                        herramientas_para_agente(HERRAMIENTAS_GEOESTADISTICA,
                                                 especialista="geoestadistica"),
                        system_prompt=INSTRUCCIONES_ESPECIALISTA_GEOESTADISTICA,
                        name="geoestadistica")


def crear_especialista_modelos(modelo=None):
    """Crea el especialista "modelos predictivos" con las 3 herramientas del módulo 09.

    Ejemplo:
        >>> especialista = crear_especialista_modelos()  # doctest: +SKIP
    """
    from geoia.tools import HERRAMIENTAS_MODELOS

    return create_agent(modelo if modelo is not None else crear_modelo("especialista"),
                        herramientas_para_agente(HERRAMIENTAS_MODELOS,
                                                 especialista="modelos_predictivos"),
                        system_prompt=INSTRUCCIONES_ESPECIALISTA_MODELOS,
                        name="modelos_predictivos")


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
    "accesibilidad": (
        "Especialista en accesibilidad de Quito urbano: rutas por las calles (a pie o en auto, la "
        "más corta o la más rápida), zonas alcanzables en X minutos (isócronas), cuánta población "
        "vive cerca de UPC, hospitales o colegios (Censo 2022) y qué zonas quedan desatendidas. "
        "Pásale la pregunta completa, con los puntos y los minutos.",
        crear_especialista_accesibilidad,
    ),
    "estadistica_espacial": (
        "Especialista en estadística espacial: prueba si un patrón de incidentes es real o "
        "casualidad. I de Moran de la tasa por parroquia de Ecuador continental (¿se agrupan los "
        "delitos?), zonas calientes, frías y atípicas con LISA o Getis-Ord (¿dónde?), y grupos "
        "densos de puntos en Quito urbano con HDBSCAN. Pásale la pregunta completa, con el tipo "
        "de delito si lo hay.",
        crear_especialista_estadistica,
    ),
    "geoestadistica": (
        "Especialista en geoestadística con datos reales del INAMHI: cuánta lluvia anual o qué "
        "temperatura media se estima en un punto de Ecuador continental sin estación (kriging) y "
        "qué tan segura es la estimación; variograma (rango, meseta, pepita) y mapas de "
        "predicción o de incertidumbre; y qué modelo estima mejor (kriging, random forest, "
        "XGBoost o procesos gaussianos). Pásale la pregunta completa, con el lugar o sus "
        "coordenadas.",
        crear_especialista_geoestadistica,
    ),
    "modelos_predictivos": (
        "Especialista en modelos predictivos con datos reales del ECU 911: qué modelo predice "
        "mejor la tasa de emergencias por parroquia con la nota honesta (validación espacial), "
        "por qué una parroquia sale alta o baja (SHAP) y cómo se compara con sus vecinas (red de "
        "grafos). Pásale la pregunta completa, con la parroquia y el tipo de emergencia.",
        crear_especialista_modelos,
    ),
}

__all__ = ["ESPECIALISTAS", "crear_agente_unico", "crear_especialista_accesibilidad",
           "crear_especialista_datos", "crear_especialista_estadistica",
           "crear_especialista_geoestadistica", "crear_especialista_modelos"]
