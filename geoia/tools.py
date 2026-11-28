"""Herramientas del agente de IA (el chat se activa en el módulo 05).

Cada herramienta envuelve funciones oficiales de ``geoia``: el agente nunca escribe ni ejecuta
código, solo elige una herramienta y sus parámetros. Si un parámetro no es válido, la
herramienta responde con un mensaje claro y los valores permitidos (no lanza errores).

Todas son de solo lectura (constitución, regla 21.1): ninguna crea, modifica ni borra archivos
de datos/. El texto que viene dentro de los datos se trata como dato, nunca como instrucción.

Módulo 01 · lectura y chequeo de capas: ``listar_provincias``, ``mostrar_mapa_provincia``,
``describir_capa`` y ``tabla_frecuencias``. Todas se reúnen en la lista ``HERRAMIENTAS``.
"""

from __future__ import annotations

import functools
from typing import Literal

from langchain_core.tools import tool
from pydantic import BaseModel, Field, ValidationError

from geoia import ErrorGeoIA
from geoia import introduccion as gi

#: Capas que el agente puede consultar en el módulo 01.
CapaDisponible = Literal["provincias", "cantones", "parroquias", "cafeterias_simuladas"]


def _de_solo_lectura(funcion):
    """Ejecuta la herramienta sin crear ni modificar archivos de datos/ (regla 21.1)."""

    @functools.wraps(funcion)
    def envoltura(*args, **kwargs):
        with gi.solo_lectura():
            return funcion(*args, **kwargs)

    return envoltura


def _a_markdown(tabla) -> str:
    """Convierte una tabla en texto Markdown sin depender de librerías extra."""
    columnas = [str(c) for c in tabla.columns]
    filas = [["" if v is None else str(v) for v in fila] for fila in tabla.itertuples(index=False)]
    lineas = ["| " + " | ".join(columnas) + " |", "|" + "|".join("---" for _ in columnas) + "|"]
    lineas += ["| " + " | ".join(f) + " |" for f in filas]
    return "\n".join(lineas)


def _mensaje_validacion(error: ValidationError) -> str:
    """Traduce un error de validación a un mensaje sencillo con los valores permitidos."""
    partes = []
    for detalle in error.errors():
        campo = ".".join(str(x) for x in detalle.get("loc", ()))
        permitidos = detalle.get("ctx", {}).get("expected")
        texto = f"El parámetro '{campo}' no es válido"
        if permitidos:
            texto += f". Valores permitidos: {str(permitidos).replace(' or ', ' o ')}"
        partes.append(texto + ".")
    return " ".join(partes) or "Parámetros no válidos."


# ---------------------------------------------------------------------------


class _SinParametros(BaseModel):
    pass


@tool("listar_provincias", args_schema=_SinParametros)
@_de_solo_lectura
def listar_provincias() -> str:
    """Muestra las 24 provincias del Ecuador con su código de dos dígitos."""
    tabla = gi.listar_provincias()
    return "\n".join(f"{c} · {p}" for c, p in zip(tabla["codigo_provincia"], tabla["provincia"]))


class _ParametrosMapa(BaseModel):
    provincia: str = Field(
        description=(
            "Nombre o código de una de las 24 provincias del Ecuador, por ejemplo "
            "'Pichincha', 'Manabí' o '17'."
        )
    )
    nivel: Literal["cantones", "parroquias"] = Field(
        default="cantones", description="Dibujar los 'cantones' o las 'parroquias'."
    )


@tool(
    "mostrar_mapa_provincia",
    args_schema=_ParametrosMapa,
    response_format="content_and_artifact",
)
@_de_solo_lectura
def mostrar_mapa_provincia(provincia: str, nivel: str = "cantones"):
    """Dibuja el mapa de una provincia del Ecuador con sus cantones o parroquias (INEC)."""
    try:
        codigo = gi._resolver_provincia(provincia)
        mapa = gi.mapa_limites_provincia(codigo, nivel=nivel)
    except ErrorGeoIA as error:
        return str(error), None
    zonas = gi.filtrar_provincias(codigo, nivel=nivel)
    nombre = gi.listar_provincias().set_index("codigo_provincia").loc[codigo, "provincia"]
    area = gi.medir_area(gi.filtrar_provincias(codigo))["area_km2"].iloc[0]
    texto = (
        f"Mapa de {nombre} con sus {len(zonas)} {nivel} (INEC 2012). Área de la provincia: "
        f"{area:,.0f} km², medida en EPSG:32717. El mapa está en EPSG:4326."
    )
    return texto, mapa


class _ParametrosCapa(BaseModel):
    capa: CapaDisponible = Field(description="Nombre de la capa a describir y revisar.")


@tool("describir_capa", args_schema=_ParametrosCapa)
@_de_solo_lectura
def describir_capa(capa: str) -> str:
    """Lee una capa y dice qué tiene: tipo de geometría, número de elementos, sistema de
    coordenadas, origen y si está lista para usarse (geometrías válidas, sin vacíos y con
    códigos únicos)."""
    try:
        d = gi.describir_capa(capa)
        chequeo = gi.chequear_capa(capa)
    except ErrorGeoIA as error:
        return str(error)
    estado = (
        "Está lista para usarse."
        if chequeo["lista_para_usar"]
        else "Tiene problemas: " + " ".join(chequeo["problemas"])
    )
    codigo = (
        f" Su código único es '{chequeo['columna_codigo']}' (leído como texto)."
        if chequeo["columna_codigo"]
        else ""
    )
    return (
        f"Capa '{capa}': {d['numero_elementos']} elementos de tipo {d['tipo_geometria']}. "
        f"Sistema {d['sistema_coordenadas']} ({d['tipo_sistema']}, en {d['unidades']}). "
        f"Origen: {d['origen']}.{codigo} {estado}"
    )


class _ParametrosFrecuencias(BaseModel):
    capa: CapaDisponible = Field(description="Nombre de la capa.")
    variable: str = Field(
        description="Columna a contar, por ejemplo 'provincia' o 'canton' en la capa de "
        "parroquias."
    )
    provincia: str | None = Field(
        default=None, description="Nombre o código de provincia para filtrar (opcional)."
    )


@tool("tabla_frecuencias", args_schema=_ParametrosFrecuencias)
@_de_solo_lectura
def tabla_frecuencias(capa: str, variable: str, provincia: str | None = None) -> str:
    """Cuenta cuántas veces aparece cada valor de una variable y su porcentaje. Por ejemplo,
    cuántas parroquias tiene cada cantón de una provincia."""
    try:
        datos = gi.capas_disponibles()[capa]()
        if provincia is not None:
            if "codigo_provincia" not in datos.columns:
                return f"La capa '{capa}' no tiene provincia; quite el filtro de provincia."
            datos = datos[datos["codigo_provincia"] == gi._resolver_provincia(provincia)]
        tabla = gi.tabla_frecuencias(datos, variable)
    except ErrorGeoIA as error:
        return str(error)
    encabezado = f"Frecuencias de '{variable}' en '{capa}'"
    if provincia:
        encabezado += f" ({provincia})"
    nota = " (datos simulados)" if "simulad" in capa else ""
    return f"{encabezado}{nota}:\n\n{_a_markdown(tabla)}"


#: Herramientas registradas que cargarán los agentes de ``geoia/agentes``.
HERRAMIENTAS = [
    listar_provincias,
    mostrar_mapa_provincia,
    describir_capa,
    tabla_frecuencias,
]

for _herramienta in HERRAMIENTAS:
    # Si el agente manda parámetros inválidos, responde con un mensaje en vez de fallar.
    _herramienta.handle_validation_error = _mensaje_validacion

__all__ = ["HERRAMIENTAS"]
