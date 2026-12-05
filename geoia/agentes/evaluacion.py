"""Evaluar al agente (¿elige la herramienta correcta?) y revisar respuestas del taller."""

from __future__ import annotations

import json
import re

import pandas as pd

from geoia import RAIZ
from geoia.agentes.chat import preguntar
from geoia.agentes.memoria import nueva_conversacion
from geoia.agentes.modelo import hay_clave

#: Conjunto de preguntas de evaluación (regla 18.1).
RUTA_PREGUNTAS = RAIZ / "tests" / "evaluacion_agente" / "preguntas.json"

_NUMERO = re.compile(r"\d{1,3}(?:[   .,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?")


def _a_numero(texto: str) -> float | None:
    limpio = re.sub(r"[   ]", "", texto)
    if "." in limpio and "," in limpio:   # el último separador es el decimal
        decimal = "." if limpio.rfind(".") > limpio.rfind(",") else ","
        miles = "," if decimal == "." else "."
        limpio = limpio.replace(miles, "").replace(decimal, ".")
    elif "," in limpio:
        partes = limpio.split(",")
        limpio = limpio.replace(",", "") if len(partes[-1]) == 3 and len(partes) > 1 \
            else limpio.replace(",", ".")
    elif limpio.count(".") > 1 or (limpio.count(".") == 1 and len(limpio.split(".")[-1]) == 3
                                   and len(limpio.split(".")[0]) <= 3 and len(limpio) > 4):
        limpio = limpio.replace(".", "")
    try:
        return float(limpio)
    except ValueError:
        return None


def numeros_de(texto: str) -> list[float]:
    """Saca los números de un texto, entienda o no los separadores de miles y decimales.

    Ejemplo:
        >>> numeros_de("En Guayas hay 35 648 incidentes y la tasa es 847,2")
        [35648.0, 847.2]
    """
    return [n for n in (_a_numero(m.group()) for m in _NUMERO.finditer(texto or "")) if n is not None]


def evaluar_agente(agente=None, preguntas: list[dict] | None = None) -> pd.DataFrame | None:
    """Mide si el agente elige la herramienta correcta en el conjunto de evaluación.

    Para cada pregunta compara la herramienta esperada con las que usó el agente (también las
    que usó un especialista). La pregunta sin herramienta acierta si el agente no usó ninguna.
    Sin clave, informa "pendiente".

    Parámetros:
        agente: el agente a evaluar (por defecto, el coordinador con Claude).
        preguntas: lista de preguntas (por defecto, ``tests/evaluacion_agente/preguntas.json``).

    Devuelve:
        DataFrame con ``pregunta``, ``herramienta_esperada``, ``herramientas_usadas`` y
        ``acierto`` (✔/✘); ``attrs["porcentaje"]`` es el total. None si está pendiente.

    Ejemplo:
        >>> evaluar_agente()  # doctest: +SKIP
    """
    if agente is None:
        if not hay_clave():
            print("⏳ Evaluación pendiente: necesita la clave de Claude en .env.")
            return None
        from geoia.agentes.coordinador import crear_coordinador

        agente = crear_coordinador()
    if preguntas is None:
        preguntas = json.loads(RUTA_PREGUNTAS.read_text(encoding="utf-8"))
    filas = []
    for caso in preguntas:
        respuesta = preguntar(agente, caso["pregunta"], nueva_conversacion(), registrar=False)
        usadas = [ll.herramienta for ll in respuesta.llamadas]
        esperada = caso["herramienta_esperada"]
        acierto = (not usadas) if esperada is None else (esperada in usadas)
        filas.append({"pregunta": caso["pregunta"], "herramienta_esperada": esperada or "(ninguna)",
                      "herramientas_usadas": ", ".join(usadas) or "(ninguna)",
                      "acierto": "✔" if acierto else "✘"})
    tabla = pd.DataFrame(filas)
    tabla.attrs["porcentaje"] = round(100 * float((tabla["acierto"] == "✔").mean()), 1)
    return tabla


def revisar_respuesta(respuesta, herramienta_esperada: str) -> bool | None:
    """Revisa una respuesta del taller: herramienta correcta y cifras que salen de herramientas.

    Da ✔ si el agente usó la herramienta esperada y cada número de la respuesta (de 10 en
    adelante y que no esté en la pregunta) aparece en el resultado de alguna herramienta. Da ✘
    si no, mostrando la diferencia. Sin respuesta (por ejemplo, sin clave), "pendiente".

    Parámetros:
        respuesta: la ``Respuesta`` de ``preguntar`` (o None).
        herramienta_esperada: el nombre de la herramienta que debía usar.

    Devuelve:
        True (✔), False (✘) o None (pendiente).

    Ejemplo:
        >>> revisar_respuesta(None, "calcular_tasa")
        ⏳ pendiente: todavía no hay respuesta (¿falta la clave de Claude en .env?).
    """
    if respuesta is None:
        print("⏳ pendiente: todavía no hay respuesta (¿falta la clave de Claude en .env?).")
        return None
    if respuesta.error:
        print(f"✘ el agente no respondió: {respuesta.error}")
        return False
    usadas = [ll.herramienta for ll in respuesta.llamadas]
    if herramienta_esperada not in usadas:
        print(f"✘ debía usar {herramienta_esperada} y usó: {', '.join(usadas) or 'ninguna'}.")
        return False
    de_herramientas = [n for ll in respuesta.llamadas for n in numeros_de(ll.resumen)]
    de_pregunta = set(numeros_de(respuesta.pregunta)) | {100000.0, 100.0}
    sueltos = []
    for numero in numeros_de(respuesta.texto):
        if numero < 10 or numero in de_pregunta:
            continue
        if not any(abs(numero - n) <= max(0.51, 0.005 * abs(n)) for n in de_herramientas):
            sueltos.append(numero)
    if sueltos:
        print(f"✘ estas cifras no salen de ninguna herramienta: {sueltos}")
        return False
    print(f"✔ usó {herramienta_esperada} y todas sus cifras salen de las herramientas.")
    return True


__all__ = ["RUTA_PREGUNTAS", "evaluar_agente", "numeros_de", "revisar_respuesta"]
