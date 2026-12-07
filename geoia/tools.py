"""Herramientas del agente de IA (el chat se activa en el módulo 05).

Cada herramienta envuelve funciones oficiales de ``geoia``: el agente nunca escribe ni ejecuta
código, solo elige una herramienta y sus parámetros. Si un parámetro no es válido, la
herramienta responde con un mensaje claro y los valores permitidos (no lanza errores).

Todas son de solo lectura (constitución, regla 21.1): ninguna crea, modifica ni borra archivos
de datos/. El texto que viene dentro de los datos se trata como dato, nunca como instrucción.

Módulo 01 · lectura y chequeo de capas: ``listar_provincias``, ``mostrar_mapa_provincia``,
``describir_capa`` y ``tabla_frecuencias``.
Módulo 02 · operaciones espaciales: ``contar_por_zona``, ``calcular_tasa``,
``zona_de_influencia`` y ``mostrar_mapa_incidentes``.
Módulo 03 · tratamiento de datos: ``contar_calidad_coordenadas``, ``estandarizar_direccion`` y
``geocodificar_direccion``.
Módulo 06 · accesibilidad: ``ruta_mas_corta``, ``isocrona``, ``poblacion_cubierta`` y
``zonas_desatendidas``.
Módulo 07 · estadística espacial: ``moran_global``, ``zonas_calientes`` y ``clusters_puntos``.
Módulo 08 · geoestadística y machine learning espacial: ``variograma``, ``predecir_en_punto``,
``mapa_kriging`` y ``comparar_modelos``.
``HERRAMIENTAS_DATOS`` (11), ``HERRAMIENTAS_ACCESIBILIDAD`` (4), ``HERRAMIENTAS_ESTADISTICA`` (3)
Módulo 09 · modelos predictivos: ``competencia_modelos``, ``explicar_prediccion`` y
``riesgo_por_vecindad``.
``HERRAMIENTAS_GEOESTADISTICA`` (4) y ``HERRAMIENTAS_MODELOS`` (3) son las de cada especialista;
todas se reúnen en ``HERRAMIENTAS`` (25).
"""

from __future__ import annotations

import functools
from typing import Literal

import pandas as pd

from langchain_core.tools import tool
from pydantic import BaseModel, Field, ValidationError

from geoia import ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tratamiento as gt

#: Capas que el agente puede consultar en el módulo 01.
CapaDisponible = Literal["provincias", "cantones", "parroquias", "cafeterias_simuladas"]

#: Los 29 tipos de delito de la base del curso (módulo 02).
TipoDelito = Literal[go.TIPOS_DE_DELITO]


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
        contexto = detalle.get("ctx", {})
        if permitidos:
            texto += f". Valores permitidos: {str(permitidos).replace(' or ', ' o ')}"
        elif "ge" in contexto:
            texto += f". Debe ser mayor o igual a {contexto['ge']}"
        elif "le" in contexto:
            texto += f". Debe ser menor o igual a {contexto['le']}"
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



# ---------------------------------------------------------------------------
# Módulo 02 · operaciones espaciales (incidentes simulados)
# ---------------------------------------------------------------------------


class _ParametrosConteo(BaseModel):
    nivel: Literal["provincias", "cantones", "parroquias", "subcircuitos"] = Field(
        default="provincias", description="Nivel de las zonas a contar."
    )
    provincia: str | None = Field(default=None, description="Nombre o código de provincia (opcional).")
    tipo_delito: TipoDelito | None = Field(default=None, description="Tipo de delito (opcional).")
    cantidad: int = Field(default=10, ge=1, le=30, description="Cuántas zonas mostrar (1 a 30).")


@tool("contar_por_zona", args_schema=_ParametrosConteo)
@_de_solo_lectura
def contar_por_zona(nivel: str = "provincias", provincia: str | None = None,
                    tipo_delito: str | None = None, cantidad: int = 10) -> str:
    """Cuenta los incidentes simulados por provincia, cantón, parroquia o subcircuito según la
    zona a la que pertenece cada incidente, y muestra las zonas con más incidentes."""
    try:
        conteo = go.contar_por_zona(nivel, provincia, tipo_delito)
    except ErrorGeoIA as error:
        return str(error)
    nombre = "subcircuito" if nivel == "subcircuitos" else "nombre_visible"
    tabla = (conteo.sort_values("incidentes", ascending=False)
             .head(cantidad)[[nombre, "incidentes"]].rename(columns={nombre: "zona"}))
    reporte = conteo.attrs.get("reporte", {})
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    lugar = f" en {provincia}" if provincia else ""
    return (
        f"Las {len(tabla)} {nivel} con más incidentes simulados{filtro}{lugar} (según la zona "
        f"a la que pertenece cada incidente):\n\n{_a_markdown(tabla)}\n\n"
        f"Incidentes sin código en este nivel: {reporte.get('sin_codigo', 0)}."
    )


class _ParametrosTasa(BaseModel):
    tipo_delito: TipoDelito | None = Field(default=None, description="Tipo de delito (opcional).")
    cantidad: int = Field(default=5, ge=1, le=23, description="Cuántas provincias mostrar (1 a 23).")


@tool("calcular_tasa", args_schema=_ParametrosTasa)
@_de_solo_lectura
def calcular_tasa(tipo_delito: str | None = None, cantidad: int = 5) -> str:
    """Ordena las provincias por tasa de incidentes simulados por cada 100 000 habitantes
    (población del INEC 2017)."""
    try:
        ranking = go.tasas_por_provincia(tipo_delito)
    except ErrorGeoIA as error:
        return str(error)
    tabla = ranking.dropna(subset=["tasa"]).head(cantidad)
    tabla = tabla[["nombre_visible", "incidentes", "poblacion", "tasa"]].rename(
        columns={"nombre_visible": "provincia"})
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    return (
        f"Provincias con la tasa más alta de incidentes simulados{filtro} por 100 000 "
        f"habitantes:\n\n{_a_markdown(tabla)}\n\nPoblación: INEC 2017. Galápagos no tiene "
        "población en la base."
    )


class _ParametrosInfluencia(BaseModel):
    lugar: Literal["colegios", "hospitales", "upc"] = Field(
        default="colegios", description="Lugares de OpenStreetMap en Quito urbano."
    )
    metros: int = Field(default=300, ge=50, le=2000, description="Radio en metros (50 a 2000).")
    tipo_delito: TipoDelito | None = Field(default=None, description="Tipo de delito (opcional).")


@tool("zona_de_influencia", args_schema=_ParametrosInfluencia,
      response_format="content_and_artifact")
@_de_solo_lectura
def zona_de_influencia(lugar: str = "colegios", metros: int = 300,
                       tipo_delito: str | None = None):
    """Cuenta los incidentes simulados que ocurrieron a menos de X metros de colegios,
    hospitales o UPC de Quito urbano. Cada incidente cuenta una sola vez."""
    import folium

    try:
        resultado = go.contar_cerca_de(lugar, metros, tipo_delito)
    except ErrorGeoIA as error:
        return str(error), None
    mapa = gi._mapa_base()
    folium.GeoJson(resultado["zona"], name=f"A menos de {metros} m de {lugar}",
                   style_function=lambda _: {"color": "#2c5d8a", "fillOpacity": 0.15}).add_to(mapa)
    for punto in resultado["incidentes"].geometry.head(3000):
        folium.CircleMarker([punto.y, punto.x], radius=2, color="#c0392b").add_to(mapa)
    xmin, ymin, xmax, ymax = resultado["zona"].total_bounds
    mapa.fit_bounds([[ymin, xmin], [ymax, xmax]])
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    singular = {"colegios": "colegio", "hospitales": "hospital", "upc": "UPC"}[lugar]
    texto = (
        f"Hay {resultado['incidentes_unicos']} incidentes simulados{filtro} a menos de "
        f"{metros} m de algún {singular} en Quito urbano ({resultado['lugares']} lugares de "
        "OpenStreetMap). Distancias medidas en EPSG:32717."
    )
    return texto, mapa


class _ParametrosMapaIncidentes(BaseModel):
    provincia: str = Field(description="Nombre o código de provincia, por ejemplo 'Pichincha'.")
    tipo_delito: TipoDelito | None = Field(default=None, description="Tipo de delito (opcional).")
    tipo_mapa: Literal["coropletico", "puntos", "grupos", "calor"] = Field(
        default="coropletico",
        description="'coropletico' (tasa por provincia), 'puntos', 'grupos' o 'calor'.",
    )


@tool("mostrar_mapa_incidentes", args_schema=_ParametrosMapaIncidentes,
      response_format="content_and_artifact")
@_de_solo_lectura
def mostrar_mapa_incidentes(provincia: str, tipo_delito: str | None = None,
                            tipo_mapa: str = "coropletico"):
    """Dibuja un mapa de los incidentes simulados: tasa por provincia (coroplético) o los
    incidentes de una provincia como puntos, grupos o mapa de calor."""
    try:
        mapa = go.mapa_incidentes(provincia, tipo_delito, tipo_mapa)
        conteo = go.contar_por_zona("provincias", tipo_delito=tipo_delito)
        codigo = gi._resolver_provincia(provincia)
    except ErrorGeoIA as error:
        return str(error), None
    fila = conteo[conteo["codigo_provincia"] == codigo].iloc[0]
    tasa = "sin población" if pd.isna(fila["tasa"]) else f"{fila['tasa']} por 100 000 habitantes"
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    texto = (
        f"Mapa de {tipo_mapa} de incidentes simulados{filtro}. {fila['nombre_visible']}: "
        f"{int(fila['incidentes'])} incidentes, tasa {tasa}."
    )
    return texto, mapa


# ---------------------------------------------------------------------------
# Módulo 03 · Tratamiento de datos
# ---------------------------------------------------------------------------

#: Colores del semáforo de calidad que el agente puede consultar.
ColorSemaforo = Literal["verde", "amarillo", "naranja", "revisión", "rojo"]
_CALIDAD_DE_COLOR = {"verde": "alta", "amarillo": "media", "naranja": "baja",
                     "revisión": "ambigua", "rojo": "sin corregir"}


class _ParametrosCalidad(BaseModel):
    provincia: str = Field(description="Nombre o código de la provincia.")
    institucion: str | None = Field(default=None, description="Institución (opcional).")
    calidad: ColorSemaforo | None = Field(
        default=None, description="Color del semáforo a contar (opcional): verde = alta, "
        "amarillo = media, naranja = baja, revisión = ambigua, rojo = sin corregir.")


@tool("contar_calidad_coordenadas", args_schema=_ParametrosCalidad)
@_de_solo_lectura
def contar_calidad_coordenadas(provincia: str, institucion: str | None = None,
                               calidad: str | None = None) -> str:
    """Cuenta cuántos cajeros simulados de una provincia tienen cada color del semáforo de
    calidad de coordenadas (abril de 2020). Sirve para preguntas como "¿cuántos puntos tienen
    calidad baja en Guayas?"."""
    try:
        cajeros = gt.cargar_cajeros()
        abril = cajeros[cajeros["mes"] == "2020-04-01"]
        resumen = gt.resumen_semaforo(abril, provincia, institucion)
        nombre = gi.listar_provincias().set_index("codigo_provincia").loc[
            gi._resolver_provincia(provincia), "provincia"]
    except ErrorGeoIA as error:
        return str(error)
    filtro = f" de {institucion}" if institucion else ""
    if calidad:
        fila = resumen.set_index("semaforo").loc[calidad]
        return (f"En {nombre} hay {int(fila['registros'])} cajeros{filtro} en {calidad} (calidad "
                f"{_CALIDAD_DE_COLOR[calidad]}), el {fila['porcentaje']} % de los de abril de "
                "2020. Datos simulados (modificados por el autor).")
    return (f"Semáforo de calidad de los cajeros{filtro} de {nombre} (abril de 2020):\n\n"
            f"{_a_markdown(resumen)}\n\nDatos simulados (modificados por el autor).")


class _ParametrosDireccion(BaseModel):
    direccion: str = Field(min_length=3, max_length=200, description="La dirección a limpiar.")
    usar_ia: bool = Field(default=False, description="True para separarla también con Claude "
                          "(solo si hay clave).")


@tool("estandarizar_direccion", args_schema=_ParametrosDireccion)
@_de_solo_lectura
def estandarizar_direccion(direccion: str, usar_ia: bool = False) -> str:
    """Estandariza una dirección: la limpia (mayúsculas, sin tildes, conservando la Ñ), muestra
    sus palabras útiles y la separa en calle principal, número, intersección, referencia y
    cantón. Con usar_ia=True y clave configurada, también la separa con IA y la revisa."""
    campos = gt.separar_campos(direccion)
    lineas = [f"Versión limpia: {gt.limpiar_direccion(direccion)}",
              f"Palabras útiles: {', '.join(gt.palabras_direccion(direccion)) or 'ninguna'}",
              "Campos (reglas): " + "; ".join(f"{c}: {campos[c] or '—'}"
                                             for c in gt.CAMPOS_DIRECCION)]
    if usar_ia:
        if not gt.hay_clave_ia():
            lineas.append("La IA no está disponible: falta la clave de Claude en .env.")
        else:
            ia = gt.estandarizar_direccion_ia(direccion)
            lineas.append("Campos (IA): " + "; ".join(f"{c}: {ia[c] or '—'}"
                                                       for c in gt.CAMPOS_DIRECCION)
                          + f" · estado: {ia['estado']} {ia['nota']}".rstrip())
    return "\n".join(lineas)


class _ParametrosGeocodificar(BaseModel):
    direccion: str = Field(min_length=3, max_length=200, description="La dirección a ubicar.")
    canton: str = Field(description="Nombre del cantón o su código de 4 dígitos.")


@tool("geocodificar_direccion", args_schema=_ParametrosGeocodificar)
@_de_solo_lectura
def geocodificar_direccion(direccion: str, canton: str) -> str:
    """Ubica una dirección en el mapa buscándola en el catálogo local de direcciones con punto
    confiable (cajeros de calidad alta) del mismo cantón. Si no se parece lo suficiente y hay
    clave de Google Maps, la busca en Google y lo dice; si no, dice "sin resultado". Nunca
    inventa un punto."""
    try:
        resultado = gt.geocodificar(direccion, canton).iloc[0]
    except ErrorGeoIA as error:
        return str(error)
    if resultado["resultado"] != "encontrado":
        if gt.hay_clave_google():   # respaldo opcional (regla 8.2): no se guarda ni se dibuja
            try:
                google = gt.geocodificar_google(f"{direccion}, {canton}, Ecuador").iloc[0]
            except ErrorGeoIA as error:
                return f"Sin resultado en el catálogo local y Google falló: {error}"
            if google["resultado"] == "encontrado":
                return (f"No está en el catálogo local. Según Google (fuente: Google): "
                        f"«{google['direccion_encontrada']}», latitud {google['latitud']:.6f}, "
                        f"longitud {google['longitud']:.6f}. Por los términos de Google, este punto "
                        "no se guarda ni se dibuja en los mapas del curso.")
        return f"Sin resultado para «{direccion}»: {resultado['motivo']}. No se inventa un punto."
    punto = resultado.geometry
    return (f"«{direccion}» se parece a «{resultado['direccion_encontrada']}» (similitud "
            f"{resultado['similitud']:.2f}, {gt.clasificar_similitud(resultado['similitud'])}). "
            f"Punto: latitud {punto.y:.6f}, longitud {punto.x:.6f} (EPSG:4326). Fuente: catálogo "
            "de cajeros de calidad alta (simulados).")


# ---------------------------------------------------------------------------
# Módulo 06 · Accesibilidad y cobertura (Quito urbano)
# ---------------------------------------------------------------------------

_DESCRIPCION_PUNTO = ("Coordenadas 'latitud, longitud' (por ejemplo '-0.2203, -78.5126'), el "
                      "nombre de un hospital, UPC o colegio de OpenStreetMap, o una dirección de "
                      "Quito urbano.")
ModoViaje = Literal["a_pie", "auto"]


def _miles(numero) -> str:
    """1234567 -> '1 234 567' (separador de miles del curso)."""
    return f"{numero:,.0f}".replace(",", " ")

Servicio = Literal["upc", "hospitales", "colegios"]


class _ParametrosRuta(BaseModel):
    origen: str = Field(min_length=3, max_length=200, description=_DESCRIPCION_PUNTO)
    destino: str = Field(min_length=3, max_length=200, description=_DESCRIPCION_PUNTO)
    modo: ModoViaje = Field(default="a_pie", description="'a_pie' o 'auto'.")
    criterio: Literal["distancia", "tiempo"] = Field(
        default="distancia", description="'distancia' (la más corta) o 'tiempo' (la más rápida).")


@tool("ruta_mas_corta", args_schema=_ParametrosRuta, response_format="content_and_artifact")
@_de_solo_lectura
def ruta_mas_corta(origen: str, destino: str, modo: str = "a_pie", criterio: str = "distancia"):
    """Calcula la ruta por las calles de Quito urbano entre dos puntos (a pie o en auto, la más
    corta o la más rápida) y la compara con la línea recta. Dibuja la ruta."""
    from geoia import accesibilidad as ga6

    try:
        ruta = ga6.ruta_mas_corta(origen, destino, modo, criterio)
    except ErrorGeoIA as error:
        return str(error), None
    fila = ruta.iloc[0]
    mapa = ruta.explore(color="#c0392b", style_kwds={"weight": 5}, tiles="OpenStreetMap",
                        tooltip=["metros_red", "minutos"])
    texto = (f"Ruta {modo.replace('_', ' ')} ({'la más corta' if criterio == 'distancia' else 'la más rápida'}) "
             f"de {fila['origen']} a {fila['destino']}: {_miles(fila['metros_red'])} m por las calles, "
             f"≈ {fila['minutos']:.0f} min; en línea recta son {_miles(fila['metros_recta'])} m "
             f"(la ruta es {fila['cociente']} veces más larga). Calles: OpenStreetMap"
             + ("; en auto, sin tráfico (tiempos optimistas)." if modo == "auto" else "; a 4,5 km/h.")
             + (f" {fila['aviso']}" if fila["aviso"] else ""))
    return texto, mapa


class _ParametrosIsocrona(BaseModel):
    punto: str = Field(min_length=3, max_length=200, description=_DESCRIPCION_PUNTO)
    minutos: int = Field(default=15, ge=1, le=60, description="Minutos de viaje (1 a 60).")
    modo: ModoViaje = Field(default="a_pie", description="'a_pie' o 'auto'.")


@tool("isocrona", args_schema=_ParametrosIsocrona, response_format="content_and_artifact")
@_de_solo_lectura
def isocrona(punto: str, minutos: int = 15, modo: str = "a_pie"):
    """Dibuja la zona alcanzable en X minutos desde un punto de Quito urbano siguiendo las calles
    (isócrona), con anillos de 5 en 5 minutos, y la compara con un círculo (buffer)."""
    from geoia import accesibilidad as ga6

    anillos = sorted({m for m in range(5, minutos, 5)} | {minutos})
    try:
        zonas = ga6.isocrona(punto, anillos, modo)
    except ErrorGeoIA as error:
        return str(error), None
    mayor = zonas.iloc[0]
    mapa = zonas.explore(column="minutos", cmap="viridis_r", tiles="OpenStreetMap",
                         style_kwds={"fillOpacity": 0.3}, tooltip=["minutos", "area_km2"])
    texto = (f"Desde {mayor['punto']}, en {minutos} min {modo.replace('_', ' ')} se alcanzan "
             f"{mayor['area_km2']} km² siguiendo las calles; un círculo del mismo tiempo cubriría "
             f"{mayor['area_buffer_km2']} km². Áreas medidas en EPSG:32717. Calles: OpenStreetMap"
             + (", sin tráfico." if modo == "auto" else "."))
    return texto, mapa


class _ParametrosCobertura(BaseModel):
    servicio: Servicio = Field(default="upc", description="'upc', 'hospitales' o 'colegios'.")
    minutos: int = Field(default=15, ge=1, le=60, description="Minutos de viaje (1 a 60).")
    modo: ModoViaje = Field(default="a_pie", description="'a_pie' o 'auto'.")


@tool("poblacion_cubierta", args_schema=_ParametrosCobertura)
@_de_solo_lectura
def poblacion_cubierta(servicio: str = "upc", minutos: int = 15, modo: str = "a_pie") -> str:
    """Cuenta cuántas personas de Quito urbano viven a X minutos (a pie o en auto) de una UPC,
    un hospital o un colegio, y cuántas no. Población: Censo 2022 del INEC por sector censal."""
    from geoia import accesibilidad as ga6

    try:
        r = ga6.cobertura(servicio, minutos, modo)
    except ErrorGeoIA as error:
        return str(error)
    return (f"En Quito urbano, {_miles(r['poblacion_cubierta'])} de {_miles(r['poblacion_total'])} personas "
            f"({r['porcentaje']} %) viven a {minutos} min {modo.replace('_', ' ')} o menos de alguno "
            f"de los {r['puntos']} puntos de {servicio}; {_miles(r['poblacion_no_cubierta'])} quedan "
            "fuera. Supuesto: la población está repartida de forma pareja dentro de cada sector. "
            f"{r['origen']}")


class _ParametrosDesatendidas(_ParametrosCobertura):
    cantidad: int = Field(default=10, ge=1, le=30, description="Cuántas zonas listar (1 a 30).")


@tool("zonas_desatendidas", args_schema=_ParametrosDesatendidas,
      response_format="content_and_artifact")
@_de_solo_lectura
def zonas_desatendidas(servicio: str = "upc", minutos: int = 15, modo: str = "a_pie",
                       cantidad: int = 10):
    """Lista y dibuja las zonas censales de Quito urbano con más personas que viven a más de X
    minutos de una UPC, un hospital o un colegio (Censo 2022 del INEC)."""
    from geoia import accesibilidad as ga6

    try:
        tabla = ga6.zonas_desatendidas(servicio, minutos, modo, cantidad)
        mapa = ga6.mapa_cobertura(servicio, minutos, modo, cantidad)
    except ErrorGeoIA as error:
        return str(error), None
    columnas = ["codigo_zona", "poblacion", "poblacion_sin_cobertura", "porcentaje_cubierto"]
    return (f"Zonas censales con más población a más de {minutos} min {modo.replace('_', ' ')} de "
            f"{servicio}:\n\n{_a_markdown(tabla[columnas])}\n\nPoblación: INEC, Censo 2022. "
            "Calles y servicios: OpenStreetMap."), mapa


# ---------------------------------------------------------------------------
# Módulo 07 · Estadística espacial
# ---------------------------------------------------------------------------

CriterioVecinos = Literal["reina", "torre", "knn", "distancia"]


class _ParametrosMoran(BaseModel):
    tipo_delito: TipoDelito | None = Field(default=None, description="Tipo de delito (opcional; "
                                           "sin él, todos los incidentes).")
    criterio: CriterioVecinos = Field(
        default="reina", description="Quién es vecino: 'reina' (comparten lado o esquina), "
        "'torre' (solo lado), 'knn' (los 5 más cercanos) o 'distancia' (a menos de 10 km).")


@tool("moran_global", args_schema=_ParametrosMoran)
@_de_solo_lectura
def moran_global(tipo_delito: str | None = None, criterio: str = "reina") -> str:
    """Prueba si la tasa de incidentes simulados por parroquia (Ecuador continental, población
    del Censo 2022) se agrupa en parroquias vecinas: I de Moran global con su p-valor y una
    explicación sencilla. Sirve para "¿los robos se agrupan o es casualidad?"."""
    from geoia import estadistica as ge

    try:
        r = ge.moran_global(tipo_delito=tipo_delito, criterio=criterio)
    except ErrorGeoIA as error:
        return str(error)
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    return (f"Tasa{filtro} por 100 000 habitantes en {r['zonas']} parroquias (vecinos: "
            f"{criterio}; {r['permutaciones']} permutaciones). {r['interpretacion']} Valor "
            f"esperado si fuera azar: {ge._coma(r['esperado'])}. Islas excluidas: "
            f"{', '.join(r['islas_excluidas']) or 'ninguna'}. Incidentes simulados; población "
            "INEC, Censo 2022.")


class _ParametrosCalientes(_ParametrosMoran):
    metodo: Literal["lisa", "getis"] = Field(
        default="lisa", description="'lisa' (zonas calientes, frías y atípicas) o 'getis' "
        "(Getis-Ord: solo calientes y frías).")


@tool("zonas_calientes", args_schema=_ParametrosCalientes, response_format="content_and_artifact")
@_de_solo_lectura
def zonas_calientes(tipo_delito: str | None = None, metodo: str = "lisa", criterio: str = "reina"):
    """Dice y dibuja dónde están las parroquias calientes (tasa alta rodeada de altas), frías y
    atípicas de incidentes simulados en Ecuador continental, con LISA o Getis-Ord."""
    from geoia import estadistica as ge

    try:
        funcion = ge.lisa if metodo == "lisa" else ge.getis_ord
        resultado = funcion(tipo_delito=tipo_delito, criterio=criterio)
        mapa = ge.mapa_local(resultado)
    except ErrorGeoIA as error:
        return str(error), None
    conteo = resultado.attrs["conteo"]
    grupos = "; ".join(f"{g}: {n}" for g, n in conteo.items() if g != "No significativa")
    caliente = "Alto-Alto" if metodo == "lisa" else "Caliente"
    top = (resultado[resultado["grupo"] == caliente].sort_values("tasa", ascending=False)
           .head(5))
    ejemplos = ", ".join(f"{n} ({c})" for n, c in zip(top["nombre_visible"], top["canton"]))
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    return (f"{'LISA' if metodo == 'lisa' else 'Getis-Ord Gi*'} de la tasa{filtro} por parroquia "
            f"(p < 0,05, {resultado.attrs['permutaciones']} permutaciones): {grupos}. Con la "
            "corrección por falsos descubrimientos quedan "
            f"{resultado.attrs['significativas_fdr']} parroquias significativas. Ejemplos de zonas "
            f"calientes: {ejemplos or 'ninguna'}. Incidentes simulados; población INEC 2022."), mapa


class _ParametrosClusters(BaseModel):
    tipo_delito: TipoDelito | None = Field(default=None, description="Tipo de delito (opcional).")
    tamano_minimo: int = Field(default=100, ge=2, le=500,
                               description="Cuántos incidentes hacen un grupo (2 a 500).")


@tool("clusters_puntos", args_schema=_ParametrosClusters, response_format="content_and_artifact")
@_de_solo_lectura
def clusters_puntos(tipo_delito: str | None = None, tamano_minimo: int = 100):
    """Busca y dibuja grupos densos de incidentes simulados en Quito urbano con HDBSCAN (deja
    fuera el ruido). Recuerda que un grupo no es una prueba de que el patrón sea real."""
    from geoia import estadistica as ge

    try:
        resultado = ge.clusters_puntos(tipo_delito, tamano_minimo)
        mapa = ge.mapa_clusters(resultado)
    except ErrorGeoIA as error:
        return str(error), None
    a = resultado.attrs
    mayores = ge.resumen_clusters(resultado).head(3)["puntos"].tolist()
    filtro = f" de {tipo_delito.lower()}" if tipo_delito else ""
    return (f"HDBSCAN con tamaño mínimo {tamano_minimo}: {a['grupos']} grupos entre "
            f"{a['puntos']} incidentes simulados{filtro} de Quito urbano; {a['ruido']} quedan "
            f"como ruido. Los grupos más grandes tienen {', '.join(map(str, mayores)) or '—'} "
            "puntos. Un grupo no es una prueba: para eso están Moran y LISA. Distancias en "
            "EPSG:32717."), mapa


# ---------------------------------------------------------------------------
# Módulo 08 · Geoestadística
# ---------------------------------------------------------------------------

VariableClima = Literal["lluvia", "temperatura"]
ModeloVariograma = Literal["esferico", "exponencial", "gaussiano"]


class _ParametrosVariograma(BaseModel):
    variable: VariableClima = Field(default="lluvia", description="'lluvia' (total anual, mm) o "
                                    "'temperatura' (media anual, °C).")
    modelo: ModeloVariograma = Field(default="esferico", description="Curva que se ajusta: "
                                     "'esferico', 'exponencial' o 'gaussiano'.")


@tool("variograma", args_schema=_ParametrosVariograma, response_format="content_and_artifact")
@_de_solo_lectura
def variograma(variable: str = "lluvia", modelo: str = "esferico"):
    """Calcula y dibuja el variograma de la lluvia o la temperatura de las estaciones del INAMHI
    (Ecuador continental, normal 1981–2010): hasta qué distancia se parecen las estaciones
    vecinas (rango), la meseta y la pepita, explicados en español sencillo."""
    from geoia import geoestadistica as gg

    try:
        resultado = gg.variograma(variable, modelo)
        figura = gg.grafico_variograma(resultado)
    except ErrorGeoIA as error:
        return str(error), None
    return (f"Variograma de la {gg.VARIABLES[variable][2]} con {resultado['estaciones']} "
            f"estaciones del INAMHI (datos reales, normal 1981–2010). "
            f"{resultado['interpretacion']} Meseta total = meseta parcial "
            f"({gg._coma(resultado['meseta_parcial'])}) + pepita. Distancias medidas en metros "
            "(EPSG:32717)."), figura


class _ParametrosPunto(BaseModel):
    variable: VariableClima = Field(description="'lluvia' (total anual, mm) o 'temperatura' "
                                    "(media anual, °C).")
    latitud: float = Field(ge=-5.1, le=1.6, description="Latitud en grados (Ecuador continental: "
                           "-5,0 a 1,5). Ejemplo: la EPN de Quito es -0.2105.")
    longitud: float = Field(ge=-81.2, le=-75.1, description="Longitud en grados (Ecuador "
                            "continental: -81,1 a -75,2). Ejemplo: la EPN es -78.4889.")


@tool("predecir_en_punto", args_schema=_ParametrosPunto)
@_de_solo_lectura
def predecir_en_punto(variable: str, latitud: float, longitud: float) -> str:
    """Estima con kriging la lluvia anual o la temperatura media en un punto de Ecuador
    continental donde no hay estación, y dice qué tan segura es la estimación (más o menos e
    intervalo de 95 %) y cuál es la estación del INAMHI más cercana."""
    from geoia import geoestadistica as gg

    try:
        r = gg.predecir_en_punto(variable, latitud, longitud)
    except ErrorGeoIA as error:
        return str(error)
    return (f"{r['interpretacion']} Método: kriging ordinario esférico con las estaciones del "
            "INAMHI (datos reales).")


class _ParametrosMapaKriging(BaseModel):
    variable: VariableClima = Field(default="lluvia", description="'lluvia' o 'temperatura'.")
    mostrar: Literal["prediccion", "incertidumbre"] = Field(
        default="prediccion", description="'prediccion' (cuánto se estima) o 'incertidumbre' (qué "
        "tan seguro está el kriging en cada punto).")


@tool("mapa_kriging", args_schema=_ParametrosMapaKriging, response_format="content_and_artifact")
@_de_solo_lectura
def mapa_kriging(variable: str = "lluvia", mostrar: str = "prediccion"):
    """Dibuja el mapa de kriging de la lluvia anual o la temperatura media en Ecuador continental
    (malla de puntos cada 10 km): la predicción o su incertidumbre, con las estaciones del INAMHI
    encima."""
    from geoia import geoestadistica as gg

    try:
        resultado = gg.kriging(variable)
        mapa = gg.mapa_kriging(resultado, mostrar)
    except ErrorGeoIA as error:
        return str(error), None
    unidad = gg.VARIABLES[variable][1]
    cerca = resultado.loc[resultado["distancia_estacion_km"] < 5, "desviacion"].mean()
    lejos = resultado.loc[resultado["distancia_estacion_km"] > 40, "desviacion"].mean()
    resumen = gg.validacion_cruzada(variable).attrs["resumen"].set_index("metodo")
    decimales = 0 if variable == "lluvia" else 1
    return (f"Mapa de {'la ' + gg.VARIABLES[variable][2] + ' estimada' if mostrar == 'prediccion' else 'incertidumbre del kriging'} "
            f"en {len(resultado)} puntos (kriging ordinario, estaciones del INAMHI, normal "
            f"1981–2010). Estimado: de {gg._coma(resultado['prediccion'].min(), decimales)} a "
            f"{gg._coma(resultado['prediccion'].max(), decimales)} {unidad}. La incertidumbre es "
            f"de ±{gg._coma(cerca, decimales)} {unidad} cerca de una estación y de "
            f"±{gg._coma(lejos, decimales)} {unidad} lejos (a más de 40 km). En validación cruzada "
            f"el kriging se equivoca en promedio "
            f"{gg._coma(resumen.loc['kriging', 'error_medio_absoluto'], decimales)} {unidad}."), mapa


class _ParametrosComparar(BaseModel):
    variable: VariableClima = Field(default="lluvia", description="'lluvia' (total anual, mm) o "
                                    "'temperatura' (media anual, °C).")


@tool("comparar_modelos", args_schema=_ParametrosComparar, response_format="content_and_artifact")
@_de_solo_lectura
def comparar_modelos(variable: str = "lluvia"):
    """Compara qué método estima mejor la lluvia o la temperatura de las estaciones del INAMHI
    en validación cruzada: kriging, estación más cercana, regresión kriging, random forest,
    XGBoost y procesos gaussianos (con este, norte, altura y rezago espacial). Devuelve la tabla
    de errores y explica quién gana y por qué."""
    from geoia import geoestadistica as gg

    try:
        tabla = gg.comparar_modelos_ml(variable)
    except ErrorGeoIA as error:
        return str(error), None
    unidad = gg.VARIABLES[variable][1]
    decimales = 0 if variable == "lluvia" else 2
    filas = "; ".join(f"{n}: {gg._coma(e, decimales)} {unidad}"
                      for n, e in zip(tabla["nombre"], tabla["error_medio_absoluto"]))
    explicacion = ("Con la lluvia manda la ubicación (la vertiente), y la altura casi no ayuda: el "
                   "kriging basta." if variable == "lluvia" else
                   "Con la temperatura manda la altura: los modelos que la usan bajan el error a "
                   "menos de la mitad que el kriging solo.")
    return (f"Error medio absoluto en validación cruzada de {tabla.attrs['grupos']} grupos "
            f"({gg.VARIABLES[variable][2]}, estaciones reales del INAMHI): {filas}. Gana: "
            f"{gg.NOMBRES_METODOS[tabla.attrs['ganador']]}. {explicacion} Es una validación al "
            "azar; la nota honesta (validación espacial) llega en el módulo 09."),         tabla[["nombre", "error_medio_absoluto"]].round(decimales)


# ---------------------------------------------------------------------------
# Módulo 09 · Modelos predictivos
# ---------------------------------------------------------------------------

CategoriaEmergencia = Literal["seguridad", "robos", "violencia", "transito", "sanitaria"]


class _ParametrosCompetencia(BaseModel):
    categoria: CategoriaEmergencia = Field(
        default="seguridad", description="Tipo de emergencia del ECU 911: 'seguridad', 'robos', "
        "'violencia', 'transito' o 'sanitaria'.")


@tool("competencia_modelos", args_schema=_ParametrosCompetencia,
      response_format="content_and_artifact")
@_de_solo_lectura
def competencia_modelos(categoria: str = "seguridad"):
    """Pone a competir a los modelos (promedio de vecinas, random forest, XGBoost, procesos
    gaussianos, red neuronal y redes de grafos) para predecir la tasa REAL de emergencias del
    ECU 911 por parroquia, con la nota aleatoria y con la nota honesta (validación espacial por
    provincia). Dice quién gana y por cuánto."""
    from geoia import modelos as gm

    try:
        tabla = gm.competencia(categoria)
    except ErrorGeoIA as error:
        return str(error), None
    a = tabla.attrs
    primero = tabla.iloc[0]
    texto = (f"Tasa de emergencias de {categoria} por 1 000 habitantes (ECU 911, 2022; 5 pliegues). "
             f"Con la nota honesta (validación espacial por provincia) gana {primero['nombre']} con "
             f"un error de {gm._n(primero['espacial'])}; con la nota aleatoria ganaba "
             f"{gm.MODELOS[a['ganador_aleatoria']]}. Todos empeoran al pasar a la espacial (en "
             f"promedio {gm._n(tabla['diferencia'].mean())} puntos): la aleatoria es optimista "
             f"porque cada parroquia tiene a su vecina en el entrenamiento. Predecir siempre el "
             f"promedio daría {gm._n(a['error_media'])}.")
    return texto, tabla[["nombre", "aleatoria", "espacial", "diferencia"]].round(1)


class _ParametrosParroquia(BaseModel):
    parroquia: str = Field(description="Nombre de la parroquia (por ejemplo, 'Tababela') o su "
                           "código DPA de 6 dígitos.")
    categoria: CategoriaEmergencia = Field(default="seguridad", description="Tipo de emergencia.")


@tool("explicar_prediccion", args_schema=_ParametrosParroquia)
@_de_solo_lectura
def explicar_prediccion(parroquia: str, categoria: str = "seguridad") -> str:
    """Explica con SHAP por qué el modelo (XGBoost) predice una tasa alta o baja de emergencias
    del ECU 911 en una parroquia: qué variables la suben y cuáles la bajan. Recuerda que SHAP
    explica el modelo, no la realidad."""
    from geoia import modelos as gm

    try:
        resultado = gm.explicar_zona(parroquia, categoria=categoria)
    except ErrorGeoIA as error:
        return str(error)
    principales = "; ".join(f"{v}: {'+' if a >= 0 else ''}{gm._n(a)}" for v, a in
                            zip(resultado["aportes"]["variable"][:4],
                                resultado["aportes"]["aporte"][:4]))
    return (f"{resultado['interpretacion']} Tasa real: {gm._n(resultado['real'])}. Aportes "
            f"principales: {principales}.")


@tool("riesgo_por_vecindad", args_schema=_ParametrosParroquia,
      response_format="content_and_artifact")
@_de_solo_lectura
def riesgo_por_vecindad(parroquia: str, categoria: str = "seguridad"):
    """Compara la tasa real de emergencias del ECU 911 de una parroquia con la de sus parroquias
    vecinas y con lo que estima la red neuronal de grafos (que aprende de las vecinas), y dibuja
    el mapa de la predicción honesta."""
    from geoia import modelos as gm

    try:
        resultado = gm.riesgo_por_vecindad(parroquia, categoria)
        mapa = gm.mapa_prediccion(gm.red_de_grafos(categoria=categoria))
    except ErrorGeoIA as error:
        return str(error), None
    return (f"{resultado['interpretacion']} Vecinas: {', '.join(resultado['vecinas']) or 'ninguna'}."), mapa


#: Herramientas del especialista "datos y mapas" (módulos 01 a 03).
HERRAMIENTAS_DATOS = [
    listar_provincias,
    mostrar_mapa_provincia,
    describir_capa,
    tabla_frecuencias,
    # Módulo 02
    contar_por_zona,
    calcular_tasa,
    zona_de_influencia,
    mostrar_mapa_incidentes,
    # Módulo 03
    contar_calidad_coordenadas,
    estandarizar_direccion,
    geocodificar_direccion,
]

#: Herramientas del especialista "accesibilidad" (módulo 06).
HERRAMIENTAS_ACCESIBILIDAD = [ruta_mas_corta, isocrona, poblacion_cubierta, zonas_desatendidas]

#: Herramientas del especialista "estadística espacial" (módulo 07).
HERRAMIENTAS_ESTADISTICA = [moran_global, zonas_calientes, clusters_puntos]

#: Herramientas del especialista "geoestadística" (módulo 08).
HERRAMIENTAS_GEOESTADISTICA = [variograma, predecir_en_punto, mapa_kriging, comparar_modelos]

#: Herramientas del especialista "modelos predictivos" (módulo 09).
HERRAMIENTAS_MODELOS = [competencia_modelos, explicar_prediccion, riesgo_por_vecindad]

#: Todas las herramientas registradas (el agente único las usa todas).
HERRAMIENTAS = (HERRAMIENTAS_DATOS + HERRAMIENTAS_ACCESIBILIDAD + HERRAMIENTAS_ESTADISTICA
                + HERRAMIENTAS_GEOESTADISTICA + HERRAMIENTAS_MODELOS)

for _herramienta in HERRAMIENTAS:
    # Si el agente manda parámetros inválidos, responde con un mensaje en vez de fallar.
    _herramienta.handle_validation_error = _mensaje_validacion

__all__ = ["HERRAMIENTAS", "HERRAMIENTAS_ACCESIBILIDAD", "HERRAMIENTAS_DATOS",
           "HERRAMIENTAS_ESTADISTICA", "HERRAMIENTAS_GEOESTADISTICA", "HERRAMIENTAS_MODELOS"]
