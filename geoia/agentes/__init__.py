"""Agentes de IA del curso (módulo 05): agente único, coordinador y especialistas.

Se construyen con LangChain (``create_agent``) sobre LangGraph y usan las herramientas de
``geoia.tools``. Se importa como ``from geoia import agentes as ga``.
"""

from geoia.agentes.almacen import Llamada, Turno, herramientas_para_agente, turno_actual, turno_nuevo
from geoia.agentes.chat import LIMITE_PASOS, Respuesta, preguntar
from geoia.agentes.coordinador import crear_coordinador
from geoia.agentes.especialistas import (ESPECIALISTAS, crear_agente_unico,
                                         crear_especialista_accesibilidad,
                                         crear_especialista_datos,
                                         crear_especialista_estadistica,
                                         crear_especialista_geoestadistica,
                                         crear_especialista_modelos)
from geoia.agentes.evaluacion import evaluar_agente, numeros_de, revisar_respuesta
from geoia.agentes.instrucciones import (
    INSTRUCCIONES_AGENTE,
    INSTRUCCIONES_COORDINADOR,
    INSTRUCCIONES_ESPECIALISTA_DATOS,
)
from geoia.agentes.memoria import (
    RUTA_MEMORIA,
    abrir_memoria,
    leer_bitacora,
    listar_conversaciones,
    mensajes_de,
    nueva_conversacion,
    registrar_consulta,
)
from geoia.agentes.modelo import AVISO_SIN_CLAVE, ModeloEnsayo, crear_modelo, hay_clave, hay_langsmith

__all__ = [
    "AVISO_SIN_CLAVE", "ESPECIALISTAS", "INSTRUCCIONES_AGENTE", "INSTRUCCIONES_COORDINADOR",
    "INSTRUCCIONES_ESPECIALISTA_DATOS", "LIMITE_PASOS", "Llamada", "ModeloEnsayo", "RUTA_MEMORIA",
    "Respuesta", "Turno", "abrir_memoria", "crear_agente_unico", "crear_coordinador",
    "crear_especialista_accesibilidad", "crear_especialista_datos",
    "crear_especialista_estadistica", "crear_especialista_geoestadistica", "crear_especialista_modelos", "crear_modelo", "evaluar_agente", "hay_clave", "hay_langsmith",
    "herramientas_para_agente", "leer_bitacora", "listar_conversaciones", "mensajes_de",
    "numeros_de", "nueva_conversacion", "preguntar", "registrar_consulta", "revisar_respuesta",
    "turno_actual", "turno_nuevo",
]
