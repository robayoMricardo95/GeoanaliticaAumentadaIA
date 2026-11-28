"""Herramientas del agente de IA (se activan en el chat del módulo 04).

Cada herramienta envuelve funciones oficiales de ``geoia``: el agente nunca escribe ni ejecuta
código, solo elige una herramienta y sus parámetros. Si un parámetro no es válido, la
herramienta responde con un mensaje claro y los valores permitidos (no lanza errores).

Todas se reúnen en la lista ``HERRAMIENTAS``.
"""

from __future__ import annotations

from typing import Literal

from langchain_core.tools import tool
from pydantic import BaseModel, Field, ValidationError

from geoia import ErrorGeoIA
from geoia import introduccion as gi

CapaDisponible = Literal[
    "provincias",
    "cantones",
    "parroquias",
    "delitos_simulados",
    "poblacion_simulada",
    "cafeterias_simuladas",
    "estaciones_lluvia_simuladas",
    "meuse",
]


def _lista_provincias() -> str:
    return ", ".join(gi.listar_provincias()["provincia"])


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
        elif detalle.get("type", "").startswith(("greater", "less")):
            texto += ". Debe estar entre 1 y 20"
        partes.append(texto + ".")
    return " ".join(partes) or "Parámetros no válidos."


# ---------------------------------------------------------------------------


class _SinParametros(BaseModel):
    pass


@tool(
    "listar_provincias",
    args_schema=_SinParametros,
)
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
    color_por: Literal["conteo", "tasa"] = Field(
        default="tasa",
        description="'tasa' (delitos por 100 000 habitantes) o 'conteo' (número de delitos).",
    )
    con_delitos: bool = Field(default=True, description="Dibujar los delitos simulados.")


@tool(
    "mostrar_mapa_provincia",
    args_schema=_ParametrosMapa,
    response_format="content_and_artifact",
)
def mostrar_mapa_provincia(provincia: str, color_por: str = "tasa", con_delitos: bool = True):
    """Dibuja el mapa de una provincia con sus cantones coloreados por número de delitos
    simulados o por tasa por 100 000 habitantes."""
    try:
        codigo = gi._resolver_provincia(provincia)
        mapa = gi.mapa_provincia(codigo, color_por=color_por, con_delitos=con_delitos)
    except ErrorGeoIA as error:
        return str(error), None
    cantones = gi.tasas_por_zona("cantones", codigo)
    nombre = gi.listar_provincias().set_index("codigo_provincia").loc[codigo, "provincia"]
    delitos = int(cantones["delitos"].sum())
    poblacion = int(cantones["poblacion"].sum())
    tasa = gi.calcular_tasa(delitos, poblacion)
    texto = (
        f"Mapa de {nombre} (datos simulados): {len(cantones)} cantones, {delitos} delitos "
        f"simulados, tasa provincial {tasa} por 100 000 habitantes. Cantones coloreados por "
        f"{'tasa' if color_por == 'tasa' else 'número de delitos'}. Sistema EPSG:4326."
    )
    return texto, mapa


class _ParametrosCapa(BaseModel):
    capa: CapaDisponible = Field(description="Nombre de la capa a describir.")


@tool(
    "describir_capa",
    args_schema=_ParametrosCapa,
)
def describir_capa(capa: str) -> str:
    """Indica el tipo de geometría, cuántos elementos tiene, su sistema de coordenadas y de
    dónde vienen los datos."""
    try:
        d = gi.describir_capa(capa)
    except ErrorGeoIA as error:
        return str(error)
    return (
        f"Capa '{capa}': {d['numero_elementos']} elementos de tipo {d['tipo_geometria']}. "
        f"Sistema {d['sistema_coordenadas']} ({d['tipo_sistema']}, en {d['unidades']}). "
        f"Origen: {d['origen']}. {d['explicacion']}"
    )


class _ParametrosFrecuencias(BaseModel):
    capa: CapaDisponible = Field(description="Nombre de la capa.")
    variable: str = Field(description="Columna categórica a contar, por ejemplo 'categoria'.")
    provincia: str | None = Field(
        default=None, description="Nombre o código de provincia para filtrar (opcional)."
    )


@tool(
    "tabla_frecuencias",
    args_schema=_ParametrosFrecuencias,
)
def tabla_frecuencias(capa: str, variable: str, provincia: str | None = None) -> str:
    """Cuenta cuántas veces aparece cada valor de una variable y su porcentaje."""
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


class _ParametrosTasas(BaseModel):
    nivel: Literal["provincias", "cantones", "parroquias"] = Field(
        default="parroquias", description="Nivel de las zonas a ordenar."
    )
    provincia: str | None = Field(
        default=None, description="Nombre o código de provincia para limitar (opcional)."
    )
    cantidad: int = Field(default=5, ge=1, le=20, description="Cuántas zonas mostrar (1 a 20).")


@tool(
    "zonas_con_mayor_tasa",
    args_schema=_ParametrosTasas,
)
def zonas_con_mayor_tasa(
    nivel: str = "parroquias", provincia: str | None = None, cantidad: int = 5
) -> str:
    """Ordena las provincias, cantones o parroquias por tasa de delitos simulados por cada
    100 000 habitantes."""
    try:
        tabla = gi.zonas_con_mayor_tasa(nivel, provincia, cantidad)
    except ErrorGeoIA as error:
        return str(error)
    columnas = [c for c in ("provincia", "canton", "parroquia") if c in tabla.columns]
    vista = tabla[columnas + ["delitos", "poblacion", "tasa", "aviso"]]
    return (
        f"Las {len(vista)} {nivel} con mayor tasa de delitos simulados por 100 000 habitantes"
        f"{' en ' + str(provincia) if provincia else ''}:\n\n{_a_markdown(vista)}\n\n"
        "Las tasas permiten comparar zonas de distinto tamaño (datos simulados)."
    )


#: Herramientas registradas que cargarán los agentes de ``geoia/agentes``.
HERRAMIENTAS = [
    listar_provincias,
    mostrar_mapa_provincia,
    describir_capa,
    tabla_frecuencias,
    zonas_con_mayor_tasa,
]

for _herramienta in HERRAMIENTAS:
    # Si el agente manda parámetros inválidos, responde con un mensaje en vez de fallar.
    _herramienta.handle_validation_error = _mensaje_validacion

__all__ = ["HERRAMIENTAS"]
