"""Módulo 01 · Introducción a la geoanalítica con Python.

Funciones oficiales del módulo. El cuaderno ``notebooks/01_introduccion.ipynb`` las escribe y
explica paso a paso; aquí quedan automatizadas para el tablero y el agente.

Regla del curso: **se guarda en grados (EPSG:4326), se mide en metros (EPSG:32717)**.
Todo dato simulado lleva la columna ``origen = "simulado"``.
"""

from __future__ import annotations

import contextlib
import contextvars
import functools
import unicodedata
import warnings
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Literal

import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from pyproj import CRS, Proj
from shapely.geometry import (
    GeometryCollection,
    LineString,
    MultiLineString,
    MultiPoint,
    MultiPolygon,
    Point,
    Polygon,
)
from shapely.geometry.base import BaseGeometry

from geoia import (
    CARPETA_INEC,
    DATOS_GENERADOS,
    EPSG_GUARDAR,
    EPSG_MEDIR,
    ROTULO_SIMULADO,
    SEMILLA_CURSO,
    ErrorGeoIA,
)

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

#: Códigos que se confunden con frecuencia con el sistema correcto para Ecuador (32717).
EPSG_RECHAZADOS = {
    32317: (
        "EPSG:32317 es otro sistema (WGS 72, zona 17 Sur). Lo usaba por error el curso "
        "anterior en R."
    ),
    32617: "EPSG:32617 es la zona 17 Norte, pensada para el hemisferio norte.",
}

#: Rectángulo que contiene a Ecuador, Galápagos incluido (longitud, latitud).
LIMITES_ECUADOR = {"lon_min": -92.1, "lon_max": -75.1, "lat_min": -5.1, "lat_max": 1.7}

#: Atribución obligatoria del mapa base de OpenStreetMap.
ATRIBUCION_OSM = (
    '&copy; colaboradores de <a href="https://www.openstreetmap.org/copyright">'
    "OpenStreetMap</a>"
)

#: Coordenadas (longitud, latitud) de las 8 cafeterías simuladas de Quito.
COORDENADAS_CAFETERIAS = {
    "A": (-78.493957, -0.211751),
    "B": (-78.492162, -0.206055),
    "C": (-78.488182, -0.205250),
    "D": (-78.485296, -0.208694),
    "E": (-78.4865284, -0.2093347),
    "F": (-78.4875284, -0.2093347),
    "G": (-78.490855, -0.210689),
    "H": (-78.4921097, -0.2101194),
}

#: Los 10 vértices (longitud, latitud) de la Zona EPN.
VERTICES_ZONA_EPN = [
    *COORDENADAS_CAFETERIAS.values(),
    (-78.490337, -0.210937),
    (-78.493629, -0.212509),
]

#: Marcador de la Zona EPN: folium pide [latitud, longitud].
MARCADOR_POLIBURGERS = (-0.208713, -78.488945)

#: Tipos de delito simulados por categoría (sin tildes, regla 7).
TIPOS_DELITO = {
    "contra la propiedad": ["robo a personas", "robo a domicilio", "robo de vehiculos", "hurto"],
    "contra la vida": ["lesiones", "homicidio"],
}

#: Nombres de provincia con tildes para mostrar.
NOMBRES_VISIBLES = {
    "AZUAY": "Azuay",
    "BOLIVAR": "Bolívar",
    "CANAR": "Cañar",
    "CARCHI": "Carchi",
    "COTOPAXI": "Cotopaxi",
    "CHIMBORAZO": "Chimborazo",
    "EL ORO": "El Oro",
    "ESMERALDAS": "Esmeraldas",
    "GUAYAS": "Guayas",
    "IMBABURA": "Imbabura",
    "LOJA": "Loja",
    "LOS RIOS": "Los Ríos",
    "MANABI": "Manabí",
    "MORONA SANTIAGO": "Morona Santiago",
    "NAPO": "Napo",
    "PASTAZA": "Pastaza",
    "PICHINCHA": "Pichincha",
    "TUNGURAHUA": "Tungurahua",
    "ZAMORA CHINCHIPE": "Zamora Chinchipe",
    "GALAPAGOS": "Galápagos",
    "SUCUMBIOS": "Sucumbíos",
    "ORELLANA": "Orellana",
    "SANTO DOMINGO DE LOS TSACHILAS": "Santo Domingo de los Tsáchilas",
    "SANTA ELENA": "Santa Elena",
    "ZONA NO DELIMITADA": "Zona no delimitada",
}

_NIVELES = ("provincias", "cantones", "parroquias")
_ARCHIVOS_INEC = {
    "provincias": "nxprovincias.shp",
    "cantones": "nxcantones.shp",
    "parroquias": "nxparroquias.shp",
}
_RENOMBRAR_INEC = {
    "DPA_PROVIN": "codigo_provincia",
    "DPA_DESPRO": "provincia",
    "DPA_CANTON": "codigo_canton",
    "DPA_DESCAN": "canton",
    "DPA_PARROQ": "codigo_parroquia",
    "DPA_DESPAR": "parroquia",
}
_CLAVE_NIVEL = {
    "provincias": ("codigo_provincia", "provincia"),
    "cantones": ("codigo_canton", "canton"),
    "parroquias": ("codigo_parroquia", "parroquia"),
}
_VERSION_DATOS = "v2"

#: Cuando es True, las funciones calculan en memoria y no escriben en datos/ (regla 21.1).
_SOLO_LECTURA = contextvars.ContextVar("solo_lectura", default=False)


@contextlib.contextmanager
def solo_lectura():
    """Ejecuta un bloque sin crear ni modificar archivos de ``datos/``.

    Lo usan las herramientas del agente (constitución, regla 21.1): si una capa simulada o
    simplificada no está en ``datos/generados``, se calcula en memoria y no se guarda.

    Devuelve:
        Un administrador de contexto para usar con ``with``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> with solo_lectura():
        ...     delitos = simular_delitos()  # no escribe ningún archivo
    """
    marca = _SOLO_LECTURA.set(True)
    try:
        yield
    finally:
        _SOLO_LECTURA.reset(marca)


def _guardar_cache(capa: gpd.GeoDataFrame, ruta: Path, **opciones) -> None:
    """Guarda una copia de trabajo en datos/generados, salvo en modo solo lectura."""
    if _SOLO_LECTURA.get():
        return
    DATOS_GENERADOS.mkdir(parents=True, exist_ok=True)
    capa.to_file(ruta, **opciones)


# ---------------------------------------------------------------------------
# Utilidades internas
# ---------------------------------------------------------------------------


def _normalizar_texto(texto: object) -> str:
    """Quita tildes, pasa a mayúsculas y elimina espacios repetidos ("Bolívar " -> "BOLIVAR")."""
    sin_marcas = "".join(
        c for c in unicodedata.normalize("NFD", str(texto)) if unicodedata.category(c) != "Mn"
    )
    return " ".join(sin_marcas.upper().split())


def _nombre_visible(nombre: str) -> str:
    """Devuelve el nombre con tildes y mayúsculas iniciales para mostrar en pantalla."""
    clave = _normalizar_texto(nombre)
    if clave in NOMBRES_VISIBLES:
        return NOMBRES_VISIBLES[clave]
    menores = {"DE", "DEL", "LA", "LAS", "LOS", "Y", "EL"}
    palabras = str(nombre).split()
    return " ".join(
        p.lower() if (i > 0 and p.upper() in menores) else p.capitalize()
        for i, p in enumerate(palabras)
    )


def _exigir_crs(capa) -> None:
    """Lanza un error claro si la capa no tiene sistema de coordenadas."""
    if getattr(capa, "crs", None) is None:
        raise ErrorGeoIA(
            "La capa no tiene sistema de coordenadas: sus números todavía no son un lugar. "
            "Si las coordenadas son longitud y latitud, asígnelo con "
            "asignar_crs(capa, 4326) (en geopandas: capa.set_crs('EPSG:4326'))."
        )


def _como_capa(objeto, crs_por_defecto: int | None = EPSG_GUARDAR) -> gpd.GeoDataFrame:
    """Convierte una geometría suelta, GeoSeries o GeoDataFrame en GeoDataFrame."""
    if isinstance(objeto, gpd.GeoDataFrame):
        return objeto
    if isinstance(objeto, gpd.GeoSeries):
        return gpd.GeoDataFrame(geometry=objeto)
    if isinstance(objeto, BaseGeometry):
        return gpd.GeoDataFrame(geometry=[objeto], crs=crs_por_defecto)
    raise ErrorGeoIA(
        f"Se esperaba una geometría o una capa (GeoDataFrame) y llegó {type(objeto).__name__}."
    )


def _cerrar_figura(fig: Figure) -> Figure:
    """Evita que el cuaderno muestre la figura dos veces y libera memoria."""
    plt.close(fig)
    return fig


def _titulo_simulado(texto: str) -> str:
    return texto if ROTULO_SIMULADO in texto else f"{texto} ({ROTULO_SIMULADO})"


# ---------------------------------------------------------------------------
# Ecuador: límites del INEC
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=8)
def _leer_limites(nivel: str, simplificado: bool) -> gpd.GeoDataFrame:
    if simplificado:
        return _leer_limites_simplificados(nivel)
    ruta = CARPETA_INEC / _ARCHIVOS_INEC[nivel]
    if not ruta.exists():
        raise ErrorGeoIA(
            f"No encontré la capa del INEC en {ruta}. Revise que la carpeta "
            "'datos/publicos/Shape File/Provincias_Cantones_Parroquias' esté completa."
        )
    capa = gpd.read_file(ruta, encoding="latin1")
    capa = capa.rename(columns=_RENOMBRAR_INEC)
    capa = capa[[c for c in capa.columns if not c.startswith(("DPA_", "REI_", "REN_", "PEE_"))]]
    invalidas = int((~capa.is_valid).sum())
    if invalidas:
        capa["geometry"] = capa.geometry.make_valid()
        warnings.warn(
            f"Se repararon {invalidas} geometrías inválidas de {nivel} del INEC.",
            stacklevel=3,
        )
    codigo, nombre = _CLAVE_NIVEL[nivel]
    capa["nombre_visible"] = capa[nombre].map(_nombre_visible)
    capa["origen"] = "INEC 2012"
    return capa.to_crs(EPSG_GUARDAR)


def _leer_limites_simplificados(nivel: str) -> gpd.GeoDataFrame:
    ruta = DATOS_GENERADOS / f"limites_simplificados_{_VERSION_DATOS}.gpkg"
    if ruta.exists():
        try:
            return gpd.read_file(ruta, layer=nivel)
        except Exception:  # capa faltante o archivo dañado: se regenera
            pass
    completa = _leer_limites(nivel, False).to_crs(EPSG_MEDIR)
    geometrias = completa.geometry.values
    try:
        simplificadas = shapely.coverage_simplify(geometrias, tolerance=200)
    except Exception:
        simplificadas = shapely.simplify(geometrias, 200, preserve_topology=True)
    simplificada = completa.copy()
    simplificada["geometry"] = shapely.make_valid(simplificadas)
    simplificada = simplificada.to_crs(EPSG_GUARDAR)
    _guardar_cache(simplificada, ruta, layer=nivel, driver="GPKG")
    return simplificada


def cargar_limites(
    nivel: Literal["provincias", "cantones", "parroquias"] = "provincias",
    simplificado: bool = False,
) -> gpd.GeoDataFrame:
    """Carga los límites oficiales del INEC (2012) de provincias, cantones o parroquias.

    Lee la copia local de ``datos/publicos`` sin modificarla y sin descargar nada.

    Parámetros:
        nivel: "provincias" (25 elementos), "cantones" (224) o "parroquias" (1.040).
        simplificado: si es True, devuelve bordes simplificados a 200 m, más livianos para
            mapas interactivos y el tablero.

    Devuelve:
        GeoDataFrame con códigos (2, 4 o 6 dígitos), nombres, ``nombre_visible`` y
        ``origen``.

    Sistema de coordenadas: lee EPSG:32717 (como viene del INEC) y devuelve EPSG:4326.

    Ejemplo:
        >>> provincias = cargar_limites("provincias")
        >>> len(provincias)
        25
    """
    if nivel not in _NIVELES:
        raise ErrorGeoIA(f"Nivel '{nivel}' no válido. Use uno de: {', '.join(_NIVELES)}.")
    return _leer_limites(nivel, bool(simplificado)).copy()


def listar_provincias() -> pd.DataFrame:
    """Lista las 24 provincias del Ecuador con su código de dos dígitos.

    No incluye la zona no delimitada (código 90).

    Devuelve:
        DataFrame con ``codigo_provincia`` y ``provincia`` (nombre con tildes), ordenado por
        código.

    Sistema de coordenadas: no aplica (tabla sin geometría).

    Ejemplo:
        >>> listar_provincias().iloc[0].tolist()
        ['01', 'Azuay']
    """
    provincias = cargar_limites("provincias")
    validas = provincias[provincias["codigo_provincia"].astype(int).between(1, 24)]
    tabla = pd.DataFrame(
        {
            "codigo_provincia": validas["codigo_provincia"].to_numpy(),
            "provincia": validas["nombre_visible"].to_numpy(),
        }
    )
    return tabla.sort_values("codigo_provincia").reset_index(drop=True)


def _resolver_provincia(texto: str | int) -> str:
    """Convierte un nombre (con o sin tildes) o un código en el código de 2 dígitos."""
    tabla = listar_provincias()
    entrada = str(texto).strip()
    if entrada.isdigit():
        codigo = entrada.zfill(2)
        if codigo in set(tabla["codigo_provincia"]):
            return codigo
    else:
        clave = _normalizar_texto(entrada)
        for _, fila in tabla.iterrows():
            if _normalizar_texto(fila["provincia"]) == clave:
                return fila["codigo_provincia"]
    validas = ", ".join(tabla["provincia"])
    raise ErrorGeoIA(
        f"No encontré la provincia '{texto}'. Escriba el nombre o el código de una de estas: "
        f"{validas}."
    )


def filtrar_provincias(
    provincias: str | int | Iterable[str | int],
    nivel: Literal["provincias", "cantones", "parroquias"] = "provincias",
) -> gpd.GeoDataFrame:
    """Filtra una o varias provincias por nombre (sin importar tildes ni mayúsculas) o código.

    Parámetros:
        provincias: un nombre o código, o una lista ("Guayas", "19", "zamora chinchipe").
        nivel: devuelve las provincias, o los cantones o parroquias que están dentro de ellas.

    Devuelve:
        GeoDataFrame filtrado, en EPSG:4326.

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> len(filtrar_provincias(["Guayas", "19"]))
        2
    """
    if isinstance(provincias, (str, int)):
        provincias = [provincias]
    codigos = [_resolver_provincia(p) for p in provincias]
    capa = cargar_limites(nivel)
    return capa[capa["codigo_provincia"].isin(codigos)].reset_index(drop=True)


def mapa_estatico(
    capa: gpd.GeoDataFrame,
    columna: str | None = None,
    titulo: str = "",
    puntos: gpd.GeoDataFrame | None = None,
) -> Figure:
    """Dibuja un mapa fijo (imagen) de una capa, opcionalmente coloreado por una columna.

    Parámetros:
        capa: capa a dibujar (con sistema de coordenadas).
        columna: columna para colorear (agrega leyenda).
        titulo: título del mapa; si la capa es simulada se agrega "(simulado)".
        puntos: capa de puntos para dibujar encima.

    Devuelve:
        Figura de matplotlib.

    Sistema de coordenadas: dibuja en EPSG:4326 (ejes en grados).

    Ejemplo:
        >>> fig = mapa_estatico(cargar_limites("provincias"), titulo="Ecuador")
    """
    _exigir_crs(capa)
    capa = capa.to_crs(EPSG_GUARDAR)
    fig, ax = plt.subplots(figsize=(8, 7))
    if columna:
        capa.plot(ax=ax, column=columna, legend=True, cmap="viridis", edgecolor="#555555",
                  linewidth=0.3)
    else:
        capa.plot(ax=ax, color="#e8e8e8", edgecolor="#555555", linewidth=0.4)
    simulado = "origen" in capa.columns and (capa["origen"] == ROTULO_SIMULADO).any()
    if puntos is not None:
        _exigir_crs(puntos)
        puntos.to_crs(EPSG_GUARDAR).plot(ax=ax, color="#c0392b", markersize=6, alpha=0.7)
        simulado = simulado or (
            "origen" in puntos.columns and (puntos["origen"] == ROTULO_SIMULADO).any()
        )
    ax.set_title(_titulo_simulado(titulo) if simulado else titulo)
    ax.set_xlabel("Longitud (grados)")
    ax.set_ylabel("Latitud (grados)")
    return _cerrar_figura(fig)


# ---------------------------------------------------------------------------
# §4 Geometrías: cafeterías y modelo vectorial
# ---------------------------------------------------------------------------


def crear_cafeterias(semilla: int = 0) -> gpd.GeoDataFrame:
    """Crea las 8 cafeterías simuladas de Quito (A a H) con ganancias simuladas.

    Parámetros:
        semilla: semilla fija para que las ganancias salgan siempre iguales.

    Devuelve:
        GeoDataFrame de puntos con ``nombre``, ``ganancia`` (0 a 1000) y ``origen``.

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> cafeterias = crear_cafeterias()
        >>> cafeterias["nombre"].tolist()[:3]
        ['A', 'B', 'C']
    """
    rng = np.random.default_rng(semilla)
    ganancia = np.round((rng.random(len(COORDENADAS_CAFETERIAS)) * 10) ** 3).astype(int)
    return gpd.GeoDataFrame(
        {
            "nombre": list(COORDENADAS_CAFETERIAS),
            "ganancia": ganancia,
            "origen": ROTULO_SIMULADO,
        },
        geometry=[Point(c) for c in COORDENADAS_CAFETERIAS.values()],
        crs=EPSG_GUARDAR,
    )


def geometrias_cafeterias(cafeterias: gpd.GeoDataFrame) -> dict[str, BaseGeometry]:
    """Construye la línea, el multipunto y la zona (envolvente convexa) de las cafeterías.

    Agrupar puntos da un **multipunto**, no un polígono; el área se obtiene con la
    **envolvente convexa**: el polígono más pequeño que encierra a todos los puntos.

    Parámetros:
        cafeterias: capa de ``crear_cafeterias``.

    Devuelve:
        Diccionario con ``linea`` (LineString), ``multipunto`` (MultiPoint) y ``zona``
        (Polygon).

    Sistema de coordenadas: las geometrías quedan en el mismo sistema de la capa (EPSG:4326).

    Ejemplo:
        >>> geometrias_cafeterias(crear_cafeterias())["zona"].geom_type
        'Polygon'
    """
    coordenadas = [(p.x, p.y) for p in cafeterias.geometry]
    multipunto = MultiPoint(coordenadas)
    return {
        "linea": LineString(coordenadas),
        "multipunto": multipunto,
        "zona": multipunto.convex_hull,
    }


def dibujar_cafeterias(
    cafeterias: gpd.GeoDataFrame,
    forma: Literal["puntos", "linea", "multipunto", "zona"] = "puntos",
) -> Figure:
    """Dibuja las cafeterías como puntos, línea, multipunto o zona de cobertura.

    En "puntos" el tamaño de cada punto depende de su ganancia.

    Parámetros:
        cafeterias: capa de ``crear_cafeterias``.
        forma: "puntos", "linea", "multipunto" o "zona".

    Devuelve:
        Figura de matplotlib rotulada "(simulado)".

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> fig = dibujar_cafeterias(crear_cafeterias(), "zona")
    """
    formas = ("puntos", "linea", "multipunto", "zona")
    if forma not in formas:
        raise ErrorGeoIA(f"Forma '{forma}' no válida. Use una de: {', '.join(formas)}.")
    geometrias = geometrias_cafeterias(cafeterias)
    xs = cafeterias.geometry.x.to_numpy()
    ys = cafeterias.geometry.y.to_numpy()
    fig, ax = plt.subplots(figsize=(7, 6))
    if forma == "zona":
        x, y = geometrias["zona"].exterior.xy
        ax.fill(x, y, color="#3b6fb6", alpha=0.25, label="Zona (envolvente convexa)")
        ax.plot(x, y, color="#3b6fb6")
    if forma == "linea":
        x, y = geometrias["linea"].xy
        ax.plot(x, y, color="#c0392b", linewidth=2, label="Línea A→H")
    if forma == "puntos":
        tamanos = 20 * (1 + cafeterias["ganancia"].to_numpy() / 500)
        ax.scatter(xs, ys, s=tamanos * 4, color="#c0392b", alpha=0.8)
        for corte in (100, 250, 500, 1000):
            ax.scatter([], [], s=20 * (1 + corte / 500) * 4, color="#c0392b", alpha=0.8,
                       label=f"${corte}")
        ax.legend(title="Ganancia", loc="upper right", labelspacing=1.2)
    else:
        ax.scatter(xs, ys, s=40, color="black", zorder=3,
                   label="Multipunto (8 cafeterías)" if forma == "multipunto" else None)
        if forma != "puntos":
            ax.legend(loc="upper right")
    for nombre, x, y in zip(cafeterias["nombre"], xs, ys):
        ax.annotate(nombre, (x, y), xytext=(5, 5), textcoords="offset points")
    titulos = {
        "puntos": "Cafeterías: tamaño según ganancia",
        "linea": "Cafeterías unidas en una línea",
        "multipunto": "Cafeterías como multipunto",
        "zona": "Zona de cafeterías (envolvente convexa)",
    }
    ax.set_title(_titulo_simulado(titulos[forma]))
    ax.set_xlabel("Longitud (grados)")
    ax.set_ylabel("Latitud (grados)")
    ax.ticklabel_format(useOffset=False)
    return _cerrar_figura(fig)


def crear_poligono(
    exterior: Iterable[tuple[float, float]],
    huecos: Iterable[Iterable[tuple[float, float]]] | None = None,
) -> Polygon:
    """Crea un polígono exigiendo que su borde cierre donde empieza.

    Un polígono es una línea **cerrada**: el último punto debe repetir al primero. (shapely
    cerraría el anillo solo, pero el curso lo exige para que se entienda la idea.)

    Parámetros:
        exterior: lista de (longitud, latitud) del anillo exterior, cerrada.
        huecos: lista de anillos interiores (huecos), cada uno cerrado.

    Devuelve:
        Polygon de shapely.

    Sistema de coordenadas: la geometría no guarda sistema; use las coordenadas en el mismo
    sistema de la capa donde la ponga (normalmente EPSG:4326).

    Ejemplo:
        >>> crear_poligono([(0, 0), (1, 0), (1, 1), (0, 0)]).area
        0.5
    """
    anillos = [("exterior", list(exterior))]
    anillos += [(f"hueco {i + 1}", list(h)) for i, h in enumerate(huecos or [])]
    for nombre, anillo in anillos:
        if not anillo:
            raise ErrorGeoIA(f"El anillo {nombre} está vacío.")
        if tuple(anillo[0]) != tuple(anillo[-1]):
            raise ErrorGeoIA(
                f"Un polígono debe cerrar donde empieza: el anillo {nombre} termina en "
                f"{tuple(anillo[-1])} pero empezó en {tuple(anillo[0])}. Repita el primer "
                "punto al final. Una línea abierta no encierra un área."
            )
        if len(anillo) < 4:
            raise ErrorGeoIA(
                f"El anillo {nombre} tiene {len(anillo)} puntos: un polígono necesita al menos "
                "3 esquinas más el punto de cierre (4 puntos)."
            )
    return Polygon(anillos[0][1], [a for _, a in anillos[1:]])


_TIPOS_GEOMETRIA = (
    "punto",
    "multipunto",
    "linea",
    "multilinea",
    "poligono",
    "poligono_con_huecos",
    "multipoligono",
    "coleccion",
)


def crear_geometria(
    tipo: Literal[
        "punto",
        "multipunto",
        "linea",
        "multilinea",
        "poligono",
        "poligono_con_huecos",
        "multipoligono",
        "coleccion",
    ],
    coordenadas,
) -> BaseGeometry:
    """Crea cualquiera de los ocho tipos de geometría del modelo vectorial.

    Parámetros:
        tipo: "punto", "multipunto", "linea", "multilinea", "poligono", "poligono_con_huecos",
            "multipoligono" o "coleccion".
        coordenadas: según el tipo:
            - punto: (x, y);
            - multipunto y linea: [(x, y), ...];
            - multilinea: [[(x, y), ...], ...];
            - poligono: anillo cerrado [(x, y), ..., primer punto];
            - poligono_con_huecos: (exterior, [hueco1, hueco2, ...]);
            - multipoligono: [poligono1, poligono2, ...], cada uno anillo o (exterior, huecos);
            - coleccion: [geometría1, geometría2, ...].

    Devuelve:
        La geometría de shapely.

    Sistema de coordenadas: recuerde el orden (longitud, latitud) si usa EPSG:4326.

    Ejemplo:
        >>> crear_geometria("punto", (-78.49, -0.21)).geom_type
        'Point'
    """
    if tipo not in _TIPOS_GEOMETRIA:
        raise ErrorGeoIA(f"Tipo '{tipo}' no válido. Use uno de: {', '.join(_TIPOS_GEOMETRIA)}.")
    try:
        if tipo == "punto":
            return Point(coordenadas)
        if tipo == "multipunto":
            return MultiPoint(list(coordenadas))
        if tipo == "linea":
            return LineString(list(coordenadas))
        if tipo == "multilinea":
            return MultiLineString([list(linea) for linea in coordenadas])
        if tipo == "poligono":
            return crear_poligono(coordenadas)
        if tipo == "poligono_con_huecos":
            exterior, huecos = coordenadas
            return crear_poligono(exterior, huecos)
        if tipo == "multipoligono":
            partes = []
            for parte in coordenadas:
                if isinstance(parte, Polygon):
                    partes.append(parte)
                elif isinstance(parte, tuple) and len(parte) == 2 and not np.isscalar(parte[0][0]):
                    partes.append(crear_poligono(parte[0], parte[1]))
                else:
                    partes.append(crear_poligono(parte))
            return MultiPolygon(partes)
        return GeometryCollection(list(coordenadas))
    except ErrorGeoIA:
        raise
    except (TypeError, ValueError, IndexError, shapely.errors.ShapelyError) as error:
        raise ErrorGeoIA(
            f"Las coordenadas no sirven para crear un(a) {tipo}: {error}. Revise el formato "
            "en la ayuda de crear_geometria."
        ) from error


def ejemplos_geometrias() -> dict[str, BaseGeometry]:
    """Devuelve un ejemplo de cada tipo de geometría, más un polígono inválido en forma de "8".

    Devuelve:
        Diccionario tipo → geometría. Incluye "poligono_invalido", cuyo borde se cruza.

    Sistema de coordenadas: los ejemplos de Quito están en (longitud, latitud); los de huecos
    usan un plano simple de 0 a 10.

    Ejemplo:
        >>> sorted(ejemplos_geometrias())[:3]
        ['coleccion', 'linea', 'multilinea']
    """
    cafes = list(COORDENADAS_CAFETERIAS.values())
    exterior = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
    hueco_1 = [(1, 1), (1, 2), (2, 2), (2, 1), (1, 1)]
    hueco_2 = [(5, 5), (5, 6), (6, 6), (6, 5), (5, 5)]
    con_huecos = crear_poligono(exterior, [hueco_1, hueco_2])
    desplazar = lambda anillo, d: [(x + d, y) for x, y in anillo]  # noqa: E731
    return {
        "punto": Point(cafes[0]),
        "multipunto": MultiPoint(cafes),
        "linea": LineString(cafes),
        "multilinea": MultiLineString([cafes[:4], cafes[4:]]),
        "poligono": crear_poligono([*cafes, cafes[0]]),
        "poligono_con_huecos": con_huecos,
        "multipoligono": MultiPolygon(
            [
                con_huecos,
                crear_poligono(desplazar(exterior, 12), [desplazar(hueco_1, 12)]),
                crear_poligono(desplazar(exterior, 24)),
            ]
        ),
        "coleccion": GeometryCollection(
            [crear_poligono([*cafes, cafes[0]]), *[Point(c) for c in cafes]]
        ),
        "poligono_invalido": Polygon([(0, 0), (2, 2), (2, 0), (0, 2), (0, 0)]),
    }


def describir_geometria(geometria: BaseGeometry, crs: int | str | None = None) -> dict:
    """Describe una geometría: tipo, vértices, validez y medidas en metros.

    Parámetros:
        geometria: geometría de shapely.
        crs: sistema en el que están sus coordenadas (por ejemplo 4326). Sin él no se puede
            medir en metros.

    Devuelve:
        Diccionario con ``tipo``, ``numero_vertices``, ``es_valida``, ``motivo``,
        ``longitud_m``, ``area_m2`` y ``aviso``.

    Sistema de coordenadas: si se da ``crs``, mide en EPSG:32717.

    Ejemplo:
        >>> describir_geometria(Point(-78.49, -0.21), crs=4326)["tipo"]
        'Point'
    """
    if not isinstance(geometria, BaseGeometry):
        raise ErrorGeoIA("describir_geometria espera una geometría de shapely.")
    descripcion = {
        "tipo": geometria.geom_type,
        "numero_vertices": int(shapely.get_num_coordinates(geometria)),
        "es_valida": bool(geometria.is_valid),
        "motivo": shapely.is_valid_reason(geometria),
        "longitud_m": None,
        "area_m2": None,
        "aviso": "",
    }
    if crs is None:
        descripcion["aviso"] = (
            "Sin sistema de coordenadas no se puede medir en metros. Si las coordenadas son "
            "longitud y latitud, use crs=4326."
        )
        return descripcion
    medible = gpd.GeoSeries([geometria], crs=crs).to_crs(EPSG_MEDIR).iloc[0]
    if geometria.geom_type in ("Polygon", "MultiPolygon"):
        descripcion["longitud_m"] = round(float(medible.boundary.length), 2)
    else:
        descripcion["longitud_m"] = round(float(medible.length), 2)
    descripcion["area_m2"] = round(float(medible.area), 2)
    if not descripcion["es_valida"]:
        descripcion["aviso"] = (
            "La geometría es inválida: el área puede estar mal. Repárela con reparar_geometria."
        )
    return descripcion


def reparar_geometria(geometria: BaseGeometry) -> BaseGeometry:
    """Repara una geometría inválida (por ejemplo, un borde en forma de "8").

    Usa ``make_valid`` de shapely y avisa qué cambió.

    Parámetros:
        geometria: geometría de shapely.

    Devuelve:
        Geometría válida (puede cambiar de tipo, por ejemplo de Polygon a MultiPolygon).

    Sistema de coordenadas: no cambia las coordenadas.

    Ejemplo:
        >>> reparar_geometria(ejemplos_geometrias()["poligono_invalido"]).is_valid
        True
    """
    if geometria.is_valid:
        return geometria
    motivo = shapely.is_valid_reason(geometria)
    reparada = shapely.make_valid(geometria)
    warnings.warn(
        f"La geometría era inválida ({motivo}). Se reparó y ahora es un {reparada.geom_type} "
        f"con {shapely.get_num_geometries(reparada)} parte(s).",
        stacklevel=2,
    )
    return reparada


def revisar_orden_coordenadas(lon: float, lat: float) -> None:
    """Comprueba que un punto de Ecuador esté escrito como (longitud, latitud).

    Parámetros:
        lon: longitud (en Ecuador, entre -92,1 y -75,1).
        lat: latitud (en Ecuador, entre -5,1 y 1,7).

    Devuelve:
        Nada si el punto cae dentro del Ecuador; si no, lanza un error que explica el problema.

    Sistema de coordenadas: espera grados de EPSG:4326.

    Ejemplo:
        >>> revisar_orden_coordenadas(-78.49, -0.21)  # Quito: correcto
    """
    def dentro(x: float, y: float) -> bool:
        return (
            LIMITES_ECUADOR["lon_min"] <= x <= LIMITES_ECUADOR["lon_max"]
            and LIMITES_ECUADOR["lat_min"] <= y <= LIMITES_ECUADOR["lat_max"]
        )

    if dentro(lon, lat):
        return
    if dentro(lat, lon):
        raise ErrorGeoIA(
            f"Parece que invirtió el orden: ({lon}, {lat}) cae fuera del Ecuador, pero "
            f"({lat}, {lon}) sí está dentro. En Python va (longitud, latitud): primero x "
            "(este-oeste), luego y (norte-sur)."
        )
    raise ErrorGeoIA(
        f"El punto ({lon}, {lat}) está fuera del Ecuador. Revise que sea (longitud, latitud) "
        "en grados."
    )


# ---------------------------------------------------------------------------
# §4 Archivos
# ---------------------------------------------------------------------------

_EXTENSIONES = {"gpkg": ".gpkg", "shp": ".shp", "geojson": ".geojson"}


def guardar_capa(
    capa: gpd.GeoDataFrame,
    ruta: str | Path,
    formato: Literal["gpkg", "shp", "geojson"] = "gpkg",
) -> Path:
    """Guarda una capa en GeoPackage (recomendado), shapefile o GeoJSON.

    Parámetros:
        capa: capa con sistema de coordenadas.
        ruta: archivo de destino; se corrige la extensión según el formato.
        formato: "gpkg", "shp" o "geojson".

    Devuelve:
        Ruta del archivo guardado.

    Sistema de coordenadas: guarda la capa en el sistema que tenga (normalmente EPSG:4326).

    Ejemplo:
        >>> guardar_capa(crear_cafeterias(), "datos/generados/cafeterias")  # doctest: +SKIP
    """
    if formato not in _EXTENSIONES:
        raise ErrorGeoIA(f"Formato '{formato}' no válido. Use: gpkg, shp o geojson.")
    _exigir_crs(capa)
    ruta = Path(ruta).with_suffix(_EXTENSIONES[formato])
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if formato == "shp":
        largas = [c for c in capa.columns if c != capa.geometry.name and len(c) > 10]
        if largas:
            warnings.warn(
                f"El shapefile recorta los nombres de columna a 10 caracteres: {largas}. "
                "Use GeoPackage (formato='gpkg') para conservarlos.",
                UserWarning,
                stacklevel=2,
            )
    capa.to_file(ruta, driver={"gpkg": "GPKG", "shp": "ESRI Shapefile",
                               "geojson": "GeoJSON"}[formato])
    return ruta


def leer_capa(ruta: str | Path) -> gpd.GeoDataFrame:
    """Lee una capa espacial desde GeoPackage, shapefile o GeoJSON.

    Parámetros:
        ruta: archivo a leer.

    Devuelve:
        GeoDataFrame con su sistema de coordenadas.

    Sistema de coordenadas: devuelve el que trae el archivo.

    Ejemplo:
        >>> leer_capa("datos/generados/cafeterias.gpkg")  # doctest: +SKIP
    """
    ruta = Path(ruta)
    if not ruta.exists():
        raise ErrorGeoIA(
            f"No existe el archivo {ruta.resolve()}. Revise el nombre y la carpeta."
        )
    return gpd.read_file(ruta)


# ---------------------------------------------------------------------------
# §5 Mapa web
# ---------------------------------------------------------------------------


def crear_zona_epn() -> gpd.GeoDataFrame:
    """Crea la Zona EPN: el polígono de 10 vértices alrededor de la Politécnica.

    Devuelve:
        GeoDataFrame con una fila (``nombre`` = "Zona EPN").

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> crear_zona_epn().geometry.iloc[0].is_valid
        True
    """
    zona = Polygon(VERTICES_ZONA_EPN)
    return gpd.GeoDataFrame({"nombre": ["Zona EPN"]}, geometry=[zona], crs=EPSG_GUARDAR)


def mapa_zona_epn() -> folium.Map:
    """Muestra la Zona EPN y el marcador "Se venden Poliburgers" en un mapa interactivo.

    Es el ejemplo del guion §5. Ojo: folium pide el marcador como [latitud, longitud].

    Devuelve:
        Mapa de folium sobre OpenStreetMap.

    Sistema de coordenadas: usa EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_zona_epn()  # en un cuaderno, escriba "mapa" para verlo
    """
    zona = crear_zona_epn()
    mapa = zona.explore(color="green", style_kwds={"fillOpacity": 0.08})
    folium.Marker(list(MARCADOR_POLIBURGERS), popup="Se venden Poliburgers").add_to(mapa)
    return mapa


def _mapa_base() -> folium.Map:
    mapa = folium.Map(tiles=None, control_scale=True)
    folium.TileLayer(
        tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        attr=ATRIBUCION_OSM,
        name="OpenStreetMap",
    ).add_to(mapa)
    return mapa


def mapa_interactivo(
    poligonos: gpd.GeoDataFrame | None = None,
    puntos: gpd.GeoDataFrame | None = None,
    ventana: str | list[str] | None = None,
    color: str | None = None,
    agrupar_puntos: bool = False,
) -> folium.Map:
    """Dibuja polígonos y puntos sobre un mapa web de OpenStreetMap.

    Recibe capas completas, nunca pares sueltos de coordenadas, para evitar la trampa de
    folium ([latitud, longitud]).

    Parámetros:
        poligonos: capa de polígonos.
        puntos: capa de puntos.
        ventana: columna(s) de los puntos que se muestran al hacer clic.
        color: color de los polígonos (por defecto, verde).
        agrupar_puntos: agrupa los puntos cercanos (útil con miles de puntos).

    Devuelve:
        Mapa de folium.

    Sistema de coordenadas: transforma todo a EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_interactivo(poligonos=crear_zona_epn(), puntos=crear_cafeterias(),
        ...                         ventana="nombre")
    """
    from folium.plugins import FastMarkerCluster

    if poligonos is None and puntos is None:
        raise ErrorGeoIA("Entregue al menos una capa: poligonos o puntos.")
    mapa = _mapa_base()
    limites = []
    if poligonos is not None:
        _exigir_crs(poligonos)
        poligonos = poligonos.to_crs(EPSG_GUARDAR)
        campos = [c for c in poligonos.columns if c in ("nombre_visible", "nombre", "provincia",
                                                         "canton", "parroquia")][:2]
        folium.GeoJson(
            poligonos,
            name="Polígonos",
            style_function=lambda _: {
                "color": color or "green",
                "weight": 1.5,
                "fillOpacity": 0.1,
            },
            tooltip=folium.GeoJsonTooltip(fields=campos) if campos else None,
        ).add_to(mapa)
        limites.append(poligonos.total_bounds)
    if puntos is not None:
        _exigir_crs(puntos)
        puntos = puntos.to_crs(EPSG_GUARDAR)
        columnas = [ventana] if isinstance(ventana, str) else list(ventana or [])
        faltan = [c for c in columnas if c not in puntos.columns]
        if faltan:
            raise ErrorGeoIA(
                f"Las columnas {faltan} no existen en la capa de puntos. Disponibles: "
                f"{[c for c in puntos.columns if c != puntos.geometry.name]}."
            )
        textos = (
            puntos[columnas].astype(str).apply(
                lambda fila: "<br>".join(f"<b>{c}</b>: {v}" for c, v in fila.items()), axis=1
            ).tolist()
            if columnas
            else [""] * len(puntos)
        )
        if agrupar_puntos:
            datos = [[p.y, p.x, t] for p, t in zip(puntos.geometry, textos)]
            funcion = (
                "function (fila) {"
                "var m = L.circleMarker(new L.LatLng(fila[0], fila[1]),"
                "{radius: 5, color: '#c0392b', fillOpacity: 0.8});"
                "if (fila[2]) { m.bindPopup(fila[2]); } return m; };"
            )
            FastMarkerCluster(datos, callback=funcion, name="Puntos").add_to(mapa)
        else:
            for p, t in zip(puntos.geometry, textos):
                folium.CircleMarker(
                    [p.y, p.x], radius=5, color="#c0392b", fill=True, fill_opacity=0.8,
                    popup=folium.Popup(t, max_width=250) if t else None,
                ).add_to(mapa)
        limites.append(puntos.total_bounds)
    xmin = min(b[0] for b in limites)
    ymin = min(b[1] for b in limites)
    xmax = max(b[2] for b in limites)
    ymax = max(b[3] for b in limites)
    mapa.fit_bounds([[ymin, xmin], [ymax, xmax]])
    return mapa


# ---------------------------------------------------------------------------
# §6 Sistema de coordenadas
# ---------------------------------------------------------------------------


def describir_crs(capa: gpd.GeoDataFrame) -> dict:
    """Explica en palabras sencillas el sistema de coordenadas de una capa.

    Parámetros:
        capa: capa con sistema de coordenadas.

    Devuelve:
        Diccionario con ``codigo``, ``nombre``, ``tipo_sistema``, ``unidades`` y
        ``explicacion``.

    Sistema de coordenadas: no cambia nada; solo describe.

    Ejemplo:
        >>> describir_crs(crear_cafeterias())["codigo"]
        'EPSG:4326'
    """
    _exigir_crs(capa)
    crs = CRS.from_user_input(capa.crs)
    epsg = crs.to_epsg()
    codigo = f"EPSG:{epsg}" if epsg else crs.to_string()
    if crs.is_geographic:
        tipo, unidades = "geográfico", "grados"
        explicacion = (
            f"{codigo} ({crs.name}) ubica con ángulos sobre la Tierra (latitud y longitud, en "
            "grados). Sirve para guardar y compartir. Para medir distancias o áreas se "
            "transforma a EPSG:32717: se guarda en grados, se mide en metros."
        )
    else:
        tipo, unidades = "proyectado", "metros"
        explicacion = (
            f"{codigo} ({crs.name}) aplana la Tierra sobre un plano y mide en metros. Sirve "
            "para medir distancias y áreas."
        )
    return {
        "codigo": codigo,
        "nombre": crs.name,
        "tipo_sistema": tipo,
        "unidades": unidades,
        "explicacion": explicacion,
    }


def asignar_crs(capa: gpd.GeoDataFrame, epsg: int = EPSG_GUARDAR) -> gpd.GeoDataFrame:
    """Pone la etiqueta del sistema de coordenadas **sin cambiar los números**.

    Es el equivalente a ``capa.set_crs(...)``: como escribir "dólares" en un sobre que ya
    tiene dólares. Úselo cuando la capa no tiene sistema y usted sabe cuál es.

    Parámetros:
        capa: capa (o geometría) sin sistema.
        epsg: código EPSG del sistema en que YA están las coordenadas (por defecto 4326).

    Devuelve:
        Copia de la capa con el sistema asignado.

    Sistema de coordenadas: asigna ``epsg``; las coordenadas no se mueven.

    Ejemplo:
        >>> capa = gpd.GeoDataFrame(geometry=[Point(-78.49, -0.21)])
        >>> asignar_crs(capa).crs.to_epsg()
        4326
    """
    if epsg in EPSG_RECHAZADOS:
        raise ErrorGeoIA(f"{EPSG_RECHAZADOS[epsg]} Para Ecuador use EPSG:4326 o EPSG:32717.")
    capa = _como_capa(capa, crs_por_defecto=None)
    return capa.set_crs(epsg, allow_override=True)


def cambiar_crs(capa: gpd.GeoDataFrame, epsg: Literal[4326, 32717]) -> gpd.GeoDataFrame:
    """Transforma los números de la capa a otro sistema de coordenadas.

    Es el equivalente a ``capa.to_crs(...)``: como cambiar dólares a euros. En el curso solo
    se usan EPSG:4326 (guardar, en grados) y EPSG:32717 (medir, en metros).

    Parámetros:
        capa: capa con sistema de coordenadas.
        epsg: 4326 o 32717.

    Devuelve:
        Copia de la capa con las coordenadas transformadas.

    Sistema de coordenadas: de cualquiera a ``epsg``.

    Ejemplo:
        >>> cambiar_crs(crear_cafeterias(), 32717).crs.to_epsg()
        32717
    """
    if epsg in EPSG_RECHAZADOS:
        raise ErrorGeoIA(f"{EPSG_RECHAZADOS[epsg]} Para Ecuador use EPSG:32717 (UTM 17 Sur).")
    if epsg not in (EPSG_GUARDAR, EPSG_MEDIR):
        raise ErrorGeoIA(
            f"En el curso solo se usan EPSG:4326 (guardar) y EPSG:32717 (medir); llegó {epsg}."
        )
    capa = _como_capa(capa)
    _exigir_crs(capa)
    return capa.to_crs(epsg)


def verificar_superposicion(*capas: gpd.GeoDataFrame) -> None:
    """Comprueba que varias capas se puedan dibujar una sobre otra.

    Todas deben tener sistema de coordenadas y el mismo.

    Parámetros:
        capas: dos o más capas.

    Devuelve:
        Nada si todo está bien; si no, lanza un error que dice cuál corregir.

    Sistema de coordenadas: no cambia nada.

    Ejemplo:
        >>> verificar_superposicion(crear_cafeterias(), crear_zona_epn())
    """
    sistemas = []
    for i, capa in enumerate(capas, start=1):
        if getattr(capa, "crs", None) is None:
            raise ErrorGeoIA(
                f"La capa {i} no tiene sistema de coordenadas, así que no se puede poner sobre "
                "un mapa. Asígnelo con asignar_crs(capa, 4326) si son longitud y latitud."
            )
        sistemas.append(CRS.from_user_input(capa.crs))
    if any(s != sistemas[0] for s in sistemas[1:]):
        codigos = [s.to_epsg() for s in sistemas]
        raise ErrorGeoIA(
            f"Las capas están en sistemas distintos {codigos}. Páselas todas al mismo con "
            "cambiar_crs(capa, 4326)."
        )


def distorsion_utm(lon: float, lat: float) -> float:
    """Calcula cuánto se estiran las distancias al medir en EPSG:32717 en un lugar.

    UTM zona 17 Sur es muy precisa en la Costa y la Sierra, pero Galápagos y el este amazónico
    quedan fuera de su franja.

    Parámetros:
        lon: longitud en grados.
        lat: latitud en grados.

    Devuelve:
        Distorsión en porcentaje (por ejemplo, 0,06 en Quito y 1,36 en Galápagos).

    Sistema de coordenadas: recibe EPSG:4326 y evalúa EPSG:32717.

    Ejemplo:
        >>> round(distorsion_utm(-78.49, -0.21), 2)
        0.06
    """
    factor = Proj(EPSG_MEDIR).get_factors(lon, lat).meridional_scale
    return round(abs(factor - 1) * 100, 2)


def _aviso_distorsion(distorsion: float) -> str:
    if distorsion > 0.3:
        return (
            f"Aviso: aquí EPSG:32717 estira las distancias cerca de {distorsion} %. Es "
            "aceptable para clase."
        )
    return ""


def medir_distancia(a, b) -> dict:
    """Mide la distancia en metros entre dos geometrías o capas de una fila.

    Parámetros:
        a, b: geometrías en (longitud, latitud) o capas con sistema de coordenadas.

    Devuelve:
        Diccionario con ``metros``, ``distorsion_pct`` y ``aviso``.

    Sistema de coordenadas: recibe EPSG:4326 (u otro con sistema) y mide en EPSG:32717.

    Ejemplo:
        >>> c = crear_cafeterias()
        >>> round(medir_distancia(c.iloc[[0]], c.iloc[[1]])["metros"])
        661
    """
    capa_a = cambiar_crs(_como_capa(a), EPSG_MEDIR)
    capa_b = cambiar_crs(_como_capa(b), EPSG_MEDIR)
    geom_a = capa_a.geometry.union_all()
    geom_b = capa_b.geometry.union_all()
    metros = round(float(geom_a.distance(geom_b)), 1)
    centro = gpd.GeoSeries([geom_a.centroid], crs=EPSG_MEDIR).to_crs(EPSG_GUARDAR).iloc[0]
    distorsion = distorsion_utm(centro.x, centro.y)
    return {"metros": metros, "distorsion_pct": distorsion, "aviso": _aviso_distorsion(distorsion)}


def medir_area(capa) -> pd.DataFrame:
    """Mide el área de cada elemento en metros cuadrados y kilómetros cuadrados.

    Parámetros:
        capa: capa de polígonos con sistema de coordenadas (o un polígono en lon/lat).

    Devuelve:
        DataFrame con los atributos de la capa más ``area_m2`` y ``area_km2``.

    Sistema de coordenadas: recibe EPSG:4326 y mide en EPSG:32717.

    Ejemplo:
        >>> round(medir_area(crear_zona_epn())["area_m2"].iloc[0], -2)
        395700.0
    """
    capa = _como_capa(capa)
    _exigir_crs(capa)
    areas = capa.to_crs(EPSG_MEDIR).area
    tabla = pd.DataFrame(capa.drop(columns=capa.geometry.name))
    tabla["area_m2"] = areas.round(1).to_numpy()
    tabla["area_km2"] = (areas / 1e6).round(3).to_numpy()
    return tabla


# ---------------------------------------------------------------------------
# Ecuador en datos: población y delitos simulados, tasas y frecuencias
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=4)
def _poblacion(semilla: int) -> gpd.GeoDataFrame:
    parroquias = cargar_limites("parroquias")
    rng = np.random.default_rng(semilla)
    base = rng.lognormal(mean=8.0, sigma=0.7, size=len(parroquias))
    codigo = parroquias["codigo_parroquia"]
    # Las parroquias cabecera (urbanas, código terminado en 50) concentran más gente.
    base = np.where(codigo.str.endswith("50"), base * 10, base)
    base = np.where(parroquias["codigo_provincia"] == "90", 0, base)
    # Guayaquil y Quito urbanos son las dos ciudades más grandes del país.
    resto = base.sum()
    base = np.where(codigo == "090150", resto * 0.16, base)
    base = np.where(codigo == "170150", resto * 0.14, base)
    poblacion = np.round(base / base.sum() * 18_000_000).astype(int)
    resultado = parroquias[
        ["codigo_parroquia", "parroquia", "codigo_canton", "canton", "codigo_provincia",
         "provincia", "geometry"]
    ].copy()
    resultado["poblacion"] = poblacion
    resultado["origen"] = ROTULO_SIMULADO
    return resultado


def simular_poblacion(semilla: int = SEMILLA_CURSO) -> gpd.GeoDataFrame:
    """Genera una población **simulada** para cada una de las 1.040 parroquias.

    No es el censo: es un dato simulado con semilla fija para practicar tasas. Las parroquias
    cabecera (código terminado en 50) tienen más gente, y Guayaquil y Quito urbanos son las
    dos más pobladas, así que Guayas y Pichincha quedan como las provincias más pobladas.
    Total ≈ 18 millones.

    Parámetros:
        semilla: semilla fija.

    Devuelve:
        GeoDataFrame de parroquias con ``poblacion`` y ``origen`` = "simulado".

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> int(simular_poblacion()["poblacion"].sum()) // 1_000_000
        18
    """
    return _poblacion(int(semilla)).copy()


def _repartir_delitos(n: int, semilla: int) -> tuple[pd.DataFrame, str]:
    """Decide cuántos delitos simulados caen en cada parroquia."""
    poblacion = _poblacion(semilla)
    rng = np.random.default_rng(semilla + 1)
    pob_canton = poblacion.groupby("codigo_canton")["poblacion"].sum()
    cantones = pob_canton.index.to_numpy()
    riesgo = pd.Series(rng.lognormal(mean=0.0, sigma=0.6, size=len(cantones)), index=cantones)
    # Un cantón pequeño con el riesgo más alto: tasa alta con pocos delitos.
    pequenos = sorted(pob_canton[(pob_canton > 5_000) & (pob_canton < 20_000)].index)
    destacado = str(rng.choice(pequenos))
    riesgo[destacado] = riesgo.max() * 2
    pesos = poblacion["poblacion"].to_numpy() * poblacion["codigo_canton"].map(riesgo).to_numpy()
    conteos = rng.multinomial(n, pesos / pesos.sum())
    tabla = poblacion[["codigo_parroquia", "codigo_provincia", "poblacion"]].copy()
    tabla["delitos"] = conteos
    # Garantiza al menos 10 delitos por provincia (01 a 24).
    for codigo_prov in [f"{i:02d}" for i in range(1, 25)]:
        en_prov = tabla["codigo_provincia"] == codigo_prov
        faltan = 10 - int(tabla.loc[en_prov, "delitos"].sum())
        while faltan > 0:
            donante = tabla.loc[~en_prov, "delitos"].idxmax()
            receptora = tabla.loc[en_prov, "poblacion"].idxmax()
            tabla.loc[donante, "delitos"] -= 1
            tabla.loc[receptora, "delitos"] += 1
            faltan -= 1
    return tabla, destacado


@functools.lru_cache(maxsize=4)
def _delitos(n: int, semilla: int) -> gpd.GeoDataFrame:
    ruta = DATOS_GENERADOS / f"delitos_simulados_{_VERSION_DATOS}_{n}_{semilla}.gpkg"
    if ruta.exists():
        try:
            capa = gpd.read_file(ruta)
            capa["fecha"] = pd.to_datetime(capa["fecha"])
            return capa
        except Exception:
            pass
    tabla, _ = _repartir_delitos(n, semilla)
    poblacion = _poblacion(semilla)
    rng = np.random.default_rng(semilla + 2)
    parroquias_m = poblacion.to_crs(EPSG_MEDIR)
    conteos = tabla["delitos"].to_numpy()
    muestras = parroquias_m.geometry.sample_points(size=conteos, rng=rng)
    filas = []
    for (_, parroquia), muestra, k in zip(parroquias_m.iterrows(), muestras, conteos):
        if k == 0 or muestra is None or muestra.is_empty:
            continue
        puntos = list(muestra.geoms) if hasattr(muestra, "geoms") else [muestra]
        for punto in puntos:
            filas.append(
                {
                    "codigo_parroquia": parroquia["codigo_parroquia"],
                    "parroquia": parroquia["parroquia"],
                    "codigo_canton": parroquia["codigo_canton"],
                    "canton": parroquia["canton"],
                    "codigo_provincia": parroquia["codigo_provincia"],
                    "provincia": parroquia["provincia"],
                    "geometry": punto,
                }
            )
    capa = gpd.GeoDataFrame(filas, geometry="geometry", crs=EPSG_MEDIR).to_crs(EPSG_GUARDAR)
    total = len(capa)
    categorias = list(TIPOS_DELITO)
    capa["categoria"] = rng.choice(categorias, size=total, p=[0.85, 0.15])
    capa["tipo"] = [rng.choice(TIPOS_DELITO[c]) for c in capa["categoria"]]
    dias = rng.integers(0, 365, size=total)
    capa["fecha"] = pd.Timestamp("2025-01-01") + pd.to_timedelta(dias, unit="D")
    capa["origen"] = ROTULO_SIMULADO
    capa.insert(0, "id_delito", np.arange(1, total + 1))
    columnas = ["id_delito", "categoria", "tipo", "fecha", "codigo_parroquia", "parroquia",
                "codigo_canton", "canton", "codigo_provincia", "provincia", "origen", "geometry"]
    capa = capa[columnas]
    _guardar_cache(capa, ruta, driver="GPKG")
    return capa


def simular_delitos(n: int = 10_000, semilla: int = SEMILLA_CURSO) -> gpd.GeoDataFrame:
    """Genera delitos **simulados** en todo el Ecuador, cada uno dentro de su parroquia.

    El reparto sigue la población simulada y un riesgo simulado por cantón, así que algunos
    cantones pequeños quedan con tasas altas. Cada provincia tiene al menos 10 delitos. El
    resultado se guarda en ``datos/generados`` para no recalcularlo.

    Parámetros:
        n: número de delitos (por defecto 10 000).
        semilla: semilla fija.

    Devuelve:
        GeoDataFrame de puntos con ``id_delito``, ``categoria``, ``tipo``, ``fecha``, la
        parroquia, cantón y provincia, y ``origen`` = "simulado".

    Sistema de coordenadas: genera en EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> len(simular_delitos())
        10000
    """
    if n < 240:
        raise ErrorGeoIA("Use al menos 240 delitos para que cada provincia tenga 10.")
    return _delitos(int(n), int(semilla)).copy()


def canton_destacado(semilla: int = SEMILLA_CURSO) -> str:
    """Devuelve el código del cantón pequeño con el riesgo simulado más alto.

    Sirve para mostrar que una tasa alta puede estar en un cantón con pocos delitos.

    Parámetros:
        semilla: la misma semilla usada en ``simular_delitos``.

    Devuelve:
        Código de 4 dígitos del cantón.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> len(canton_destacado())
        4
    """
    return _repartir_delitos(10_000, int(semilla))[1]


def calcular_tasa(casos, poblacion, por: int = 100_000):
    """Calcula la tasa por cada ``por`` habitantes: casos / población × por.

    Permite comparar zonas de distinto tamaño (tasas, no conteos).

    Parámetros:
        casos: número de casos (número o columna).
        poblacion: población (número o columna); debe ser mayor que cero.
        por: base de la tasa (100 000 por defecto).

    Devuelve:
        La tasa con 2 decimales (número o columna).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> calcular_tasa(60, 40_000)
        150.0
    """
    valores = np.asarray(poblacion, dtype=float)
    if np.any(valores <= 0):
        raise ErrorGeoIA(
            "La población debe ser mayor que cero: no se puede dividir para cero habitantes."
        )
    tasa = np.asarray(casos, dtype=float) / valores * por
    if isinstance(casos, pd.Series):
        return pd.Series(np.round(tasa, 2), index=casos.index)
    if np.ndim(tasa) == 0:
        return round(float(tasa), 2)
    return np.round(tasa, 2)


def tasas_por_zona(
    nivel: Literal["provincias", "cantones", "parroquias"] = "cantones",
    provincia: str | None = None,
    por: int = 100_000,
) -> gpd.GeoDataFrame:
    """Cuenta los delitos simulados por zona y calcula su tasa por 100 000 habitantes.

    Parámetros:
        nivel: "provincias", "cantones" o "parroquias".
        provincia: nombre o código para limitar a una provincia (opcional).
        por: base de la tasa.

    Devuelve:
        GeoDataFrame con código, nombre, ``delitos``, ``poblacion``, ``tasa``, ``aviso``,
        ``origen`` y la geometría (simplificada) de cada zona.

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> len(tasas_por_zona("cantones"))
        224
    """
    if nivel not in _NIVELES:
        raise ErrorGeoIA(f"Nivel '{nivel}' no válido. Use uno de: {', '.join(_NIVELES)}.")
    codigo, nombre = _CLAVE_NIVEL[nivel]
    delitos = simular_delitos()
    poblacion = simular_poblacion()
    conteo = delitos.groupby(codigo).size().rename("delitos")
    habitantes = poblacion.groupby(codigo)["poblacion"].sum()
    zonas = cargar_limites(nivel, simplificado=True)
    zonas = zonas.merge(conteo, left_on=codigo, right_index=True, how="left")
    zonas = zonas.merge(habitantes.rename("poblacion"), left_on=codigo, right_index=True,
                        how="left")
    zonas["delitos"] = zonas["delitos"].fillna(0).astype(int)
    zonas["poblacion"] = zonas["poblacion"].fillna(0).astype(int)
    con_gente = zonas["poblacion"] > 0
    zonas["tasa"] = np.nan
    zonas.loc[con_gente, "tasa"] = calcular_tasa(
        zonas.loc[con_gente, "delitos"], zonas.loc[con_gente, "poblacion"], por
    )
    zonas["aviso"] = ""
    zonas.loc[con_gente & (zonas["poblacion"] < 5_000), "aviso"] = (
        "población pequeña: la tasa puede saltar por azar"
    )
    zonas.loc[~con_gente, "aviso"] = "sin población: no se calcula la tasa"
    zonas["origen"] = ROTULO_SIMULADO
    if provincia is not None:
        zonas = zonas[zonas["codigo_provincia"] == _resolver_provincia(provincia)]
    columnas = [c for c in ("codigo_provincia", "provincia", "codigo_canton", "canton",
                            "codigo_parroquia", "parroquia") if c in zonas.columns]
    orden = columnas + ["nombre_visible", "delitos", "poblacion", "tasa", "aviso", "origen",
                        "geometry"]
    return zonas[orden].reset_index(drop=True)


def zonas_con_mayor_tasa(
    nivel: Literal["provincias", "cantones", "parroquias"] = "parroquias",
    provincia: str | None = None,
    cantidad: int = 5,
) -> pd.DataFrame:
    """Ordena las zonas por tasa de delitos simulados por 100 000 habitantes.

    Parámetros:
        nivel: "provincias", "cantones" o "parroquias".
        provincia: nombre o código para limitar a una provincia (opcional).
        cantidad: cuántas zonas devolver (1 a 20).

    Devuelve:
        DataFrame (sin geometría) con la zona, ``delitos``, ``poblacion``, ``tasa`` y
        ``aviso``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> len(zonas_con_mayor_tasa("parroquias", "Pichincha", 5))
        5
    """
    if not 1 <= int(cantidad) <= 20:
        raise ErrorGeoIA("La cantidad debe estar entre 1 y 20.")
    zonas = tasas_por_zona(nivel, provincia)
    tabla = pd.DataFrame(zonas.drop(columns="geometry"))
    tabla = tabla.sort_values("tasa", ascending=False, na_position="last")
    return tabla.head(int(cantidad)).reset_index(drop=True)


def tabla_frecuencias(capa: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Cuenta cuántas veces aparece cada categoría de una variable y su porcentaje.

    Parámetros:
        capa: tabla o capa con la variable.
        variable: nombre de la columna categórica.

    Devuelve:
        DataFrame con ``categoria``, ``frecuencia_absoluta``, ``frecuencia_relativa`` (%),
        ``frecuencia_absoluta_acumulada`` y ``frecuencia_relativa_acumulada`` (termina en 100).
        Los vacíos se cuentan como "Sin dato".

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> tabla_frecuencias(crear_cafeterias(), "origen")["frecuencia_absoluta"].tolist()
        [8]
    """
    if len(capa) == 0:
        raise ErrorGeoIA("La capa está vacía: no hay nada que contar.")
    geometria = getattr(capa, "geometry", None)
    nombre_geom = geometria.name if geometria is not None else None
    if variable not in capa.columns or variable == nombre_geom:
        disponibles = [c for c in capa.columns if c != nombre_geom]
        raise ErrorGeoIA(
            f"La variable '{variable}' no existe. Variables disponibles: {disponibles}."
        )
    serie = capa[variable]
    if pd.api.types.is_numeric_dtype(serie) and serie.nunique() > 50:
        raise ErrorGeoIA(
            f"'{variable}' es numérica con {serie.nunique()} valores distintos. Agrúpela en "
            "intervalos (por ejemplo con pandas.cut) antes de contar."
        )
    valores = serie.astype("object").where(serie.notna(), "Sin dato").astype(str)
    valores = valores.replace({"": "Sin dato", "nan": "Sin dato", "None": "Sin dato"})
    conteo = valores.value_counts().rename_axis("categoria").reset_index(name="frecuencia_absoluta")
    conteo = conteo.sort_values(["frecuencia_absoluta", "categoria"], ascending=[False, True])
    total = int(conteo["frecuencia_absoluta"].sum())
    acumulada = conteo["frecuencia_absoluta"].cumsum()
    conteo["frecuencia_relativa"] = (conteo["frecuencia_absoluta"] / total * 100).round(2)
    conteo["frecuencia_absoluta_acumulada"] = acumulada
    conteo["frecuencia_relativa_acumulada"] = (acumulada / total * 100).round(2)
    return conteo.reset_index(drop=True)


def capas_disponibles() -> dict[str, Callable[[], gpd.GeoDataFrame]]:
    """Lista las capas que conocen el tablero y el agente, con la función que las carga.

    Devuelve:
        Diccionario nombre → función sin parámetros que devuelve la capa.

    Sistema de coordenadas: todas las capas salen en EPSG:4326.

    Ejemplo:
        >>> "delitos_simulados" in capas_disponibles()
        True
    """
    return {
        "provincias": lambda: cargar_limites("provincias", simplificado=True),
        "cantones": lambda: cargar_limites("cantones", simplificado=True),
        "parroquias": lambda: cargar_limites("parroquias", simplificado=True),
        "delitos_simulados": simular_delitos,
        "poblacion_simulada": simular_poblacion,
        "cafeterias_simuladas": crear_cafeterias,
        "estaciones_lluvia_simuladas": simular_estaciones_lluvia,
        "meuse": lambda: cargar_meuse()[0],
    }


def describir_capa(capa: gpd.GeoDataFrame | str) -> dict:
    """Describe una capa: tipo de geometría, número de elementos, sistema y origen.

    Parámetros:
        capa: GeoDataFrame o nombre de una capa de ``capas_disponibles()``.

    Devuelve:
        Diccionario con ``tipo_geometria``, ``numero_elementos``, ``sistema_coordenadas``,
        ``tipo_sistema``, ``unidades``, ``explicacion`` y ``origen``.

    Sistema de coordenadas: no cambia nada.

    Ejemplo:
        >>> describir_capa(crear_cafeterias())["numero_elementos"]
        8
    """
    if isinstance(capa, str):
        disponibles = capas_disponibles()
        if capa not in disponibles:
            raise ErrorGeoIA(
                f"No conozco la capa '{capa}'. Capas disponibles: {', '.join(disponibles)}."
            )
        capa = disponibles[capa]()
    crs = describir_crs(capa)
    tipos = sorted(capa.geom_type.dropna().unique())
    origen = (
        ", ".join(sorted(capa["origen"].astype(str).unique()))
        if "origen" in capa.columns
        else "sin dato de origen"
    )
    return {
        "tipo_geometria": " y ".join(tipos),
        "numero_elementos": int(len(capa)),
        "sistema_coordenadas": crs["codigo"],
        "tipo_sistema": crs["tipo_sistema"],
        "unidades": crs["unidades"],
        "explicacion": crs["explicacion"],
        "origen": origen,
    }


def mapa_provincia(
    provincia: str,
    color_por: Literal["conteo", "tasa"] = "tasa",
    con_delitos: bool = True,
) -> folium.Map:
    """Mapa interactivo de una provincia: cantones coloreados y delitos simulados.

    Parámetros:
        provincia: nombre (con o sin tildes) o código.
        color_por: "tasa" (por 100 000 hab.) o "conteo" (número de delitos).
        con_delitos: si es True, dibuja los delitos simulados agrupados.

    Devuelve:
        Mapa de folium.

    Sistema de coordenadas: usa EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_provincia("Pichincha", color_por="tasa")
    """
    import branca.colormap as cm

    if color_por not in ("conteo", "tasa"):
        raise ErrorGeoIA("color_por debe ser 'conteo' o 'tasa'.")
    codigo = _resolver_provincia(provincia)
    cantones = tasas_por_zona("cantones", codigo)
    columna = "tasa" if color_por == "tasa" else "delitos"
    leyenda = (
        "Tasa de delitos por 100 000 hab. (simulado)"
        if color_por == "tasa"
        else "Número de delitos (simulado)"
    )
    valores = cantones[columna].fillna(0)
    escala = cm.linear.YlOrRd_09.scale(float(valores.min()), float(max(valores.max(), 1)))
    escala.caption = leyenda
    mapa = _mapa_base()
    folium.GeoJson(
        cantones[["nombre_visible", "delitos", "poblacion", "tasa", "geometry"]],
        name="Cantones",
        style_function=lambda f: {
            "fillColor": escala(f["properties"][columna] or 0),
            "color": "#555555",
            "weight": 1,
            "fillOpacity": 0.6,
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["nombre_visible", "delitos", "poblacion", "tasa"],
            aliases=["Cantón", "Delitos (simulado)", "Población (simulado)", "Tasa x 100 000"],
        ),
    ).add_to(mapa)
    escala.add_to(mapa)
    if con_delitos:
        from folium.plugins import FastMarkerCluster

        delitos = simular_delitos()
        delitos = delitos[delitos["codigo_provincia"] == codigo]
        datos = [
            [p.y, p.x, f"{c} · {t} · {f:%Y-%m-%d} · simulado"]
            for p, c, t, f in zip(delitos.geometry, delitos["categoria"], delitos["tipo"],
                                  delitos["fecha"])
        ]
        funcion = (
            "function (fila) {"
            "var m = L.circleMarker(new L.LatLng(fila[0], fila[1]),"
            "{radius: 4, color: '#2c3e50', fillOpacity: 0.8});"
            "m.bindPopup(fila[2]); return m; };"
        )
        FastMarkerCluster(datos, callback=funcion, name="Delitos (simulado)").add_to(mapa)
    xmin, ymin, xmax, ymax = cantones.total_bounds
    mapa.fit_bounds([[ymin, xmin], [ymax, xmax]])
    folium.LayerControl().add_to(mapa)
    return mapa


# ---------------------------------------------------------------------------
# Lectura y chequeo de capas (módulo 01)
# ---------------------------------------------------------------------------


def chequear_capa(capa: gpd.GeoDataFrame | str, columna_codigo: str | None = None) -> dict:
    """Revisa si una capa está lista para usarse: sistema, geometrías, vacíos y códigos.

    Es el "chequeo" que se hace siempre al leer una capa nueva.

    Parámetros:
        capa: GeoDataFrame o nombre de una capa de ``capas_disponibles()``.
        columna_codigo: columna de código que debe ser única (por ejemplo,
            ``codigo_provincia``). Si no se indica, se busca una columna ``codigo_*``.

    Devuelve:
        Diccionario con ``numero_elementos``, ``tiene_sistema``, ``sistema_coordenadas``,
        ``geometrias_vacias``, ``geometrias_invalidas``, ``columnas_con_vacios`` (columna →
        cantidad), ``columna_codigo``, ``codigos_duplicados``, ``codigos_como_texto``,
        ``problemas`` (lista de frases) y ``lista_para_usar`` (True si no hay problemas).

    Sistema de coordenadas: no cambia nada; solo revisa.

    Ejemplo:
        >>> chequear_capa("provincias")["lista_para_usar"]
        True
    """
    if isinstance(capa, str):
        disponibles = capas_disponibles()
        if capa not in disponibles:
            raise ErrorGeoIA(
                f"No conozco la capa '{capa}'. Capas disponibles: {', '.join(disponibles)}."
            )
        capa = disponibles[capa]()
    if len(capa) == 0:
        raise ErrorGeoIA("La capa está vacía: no tiene ningún elemento que revisar.")
    problemas = []
    tiene_sistema = capa.crs is not None
    if not tiene_sistema:
        problemas.append("No tiene sistema de coordenadas: asígnelo con asignar_crs(capa, 4326).")
    vacias = int(capa.geometry.is_empty.sum() + capa.geometry.isna().sum())
    if vacias:
        problemas.append(f"Hay {vacias} geometrías vacías.")
    invalidas = int((~capa.geometry.dropna().is_valid).sum())
    if invalidas:
        problemas.append(f"Hay {invalidas} geometrías inválidas: repárelas con reparar_geometria.")
    atributos = capa.drop(columns=capa.geometry.name)
    con_vacios = {c: int(n) for c, n in atributos.isna().sum().items() if n}
    if con_vacios:
        problemas.append(f"Hay columnas con valores vacíos: {con_vacios}.")
    if columna_codigo is None:
        candidatas = [c for c in atributos.columns if str(c).startswith("codigo_")]
        # El código de la capa es el más detallado: el que tiene más valores distintos.
        columna_codigo = (max(candidatas, key=lambda c: atributos[c].nunique())
                          if candidatas else None)
    duplicados = None
    como_texto = None
    if columna_codigo is not None:
        if columna_codigo not in capa.columns:
            raise ErrorGeoIA(
                f"La columna '{columna_codigo}' no existe. Columnas: {list(atributos.columns)}."
            )
        duplicados = int(capa[columna_codigo].duplicated().sum())
        if duplicados:
            problemas.append(f"El código '{columna_codigo}' se repite {duplicados} veces.")
        como_texto = bool(pd.api.types.is_string_dtype(capa[columna_codigo])
                          or capa[columna_codigo].dtype == object)
        if not como_texto:
            problemas.append(
                f"El código '{columna_codigo}' no está como texto: se perderían los ceros a la "
                "izquierda (por ejemplo '01'). Léalo como texto."
            )
    return {
        "numero_elementos": int(len(capa)),
        "tiene_sistema": tiene_sistema,
        "sistema_coordenadas": describir_crs(capa)["codigo"] if tiene_sistema else None,
        "geometrias_vacias": vacias,
        "geometrias_invalidas": invalidas,
        "columnas_con_vacios": con_vacios,
        "columna_codigo": columna_codigo,
        "codigos_duplicados": duplicados,
        "codigos_como_texto": como_texto,
        "problemas": problemas,
        "lista_para_usar": not problemas,
    }


def mapa_limites_provincia(
    provincia: str,
    nivel: Literal["cantones", "parroquias"] = "cantones",
) -> folium.Map:
    """Mapa interactivo de una provincia con sus cantones o parroquias del INEC.

    Parámetros:
        provincia: nombre (con o sin tildes) o código de 2 dígitos.
        nivel: "cantones" o "parroquias".

    Devuelve:
        Mapa de folium sobre OpenStreetMap; al pasar el ratón se ve el nombre de cada zona.

    Sistema de coordenadas: usa EPSG:4326 (bordes simplificados a 200 m).

    Ejemplo:
        >>> mapa = mapa_limites_provincia("Pichincha", "parroquias")
    """
    if nivel not in ("cantones", "parroquias"):
        raise ErrorGeoIA("Use nivel 'cantones' o 'parroquias'.")
    codigo = _resolver_provincia(provincia)
    zonas = cargar_limites(nivel, simplificado=True)
    zonas = zonas[zonas["codigo_provincia"] == codigo]
    clave, _ = _CLAVE_NIVEL[nivel]
    mapa = _mapa_base()
    folium.GeoJson(
        zonas[[clave, "nombre_visible", "geometry"]],
        name=nivel.capitalize(),
        style_function=lambda _: {"color": "#2c5d8a", "weight": 1.2, "fillOpacity": 0.15},
        tooltip=folium.GeoJsonTooltip(
            fields=[clave, "nombre_visible"],
            aliases=["Código", "Cantón" if nivel == "cantones" else "Parroquia"],
        ),
    ).add_to(mapa)
    xmin, ymin, xmax, ymax = zonas.total_bounds
    mapa.fit_bounds([[ymin, xmin], [ymax, xmax]])
    return mapa


# ---------------------------------------------------------------------------
# §7 Los tres tipos de datos espaciales
# ---------------------------------------------------------------------------


def simular_estaciones_lluvia(n: int = 25, semilla: int = SEMILLA_CURSO) -> gpd.GeoDataFrame:
    """Simula estaciones de lluvia dentro del cantón Quito (ejemplo geoestadístico).

    La lluvia anual sigue una tendencia suave de sur a norte más un poco de ruido.

    Parámetros:
        n: número de estaciones.
        semilla: semilla fija.

    Devuelve:
        GeoDataFrame de puntos con ``id_estacion`` (E01…), ``lluvia_mm`` (600 a 1 800) y
        ``origen`` = "simulado".

    Sistema de coordenadas: genera en EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> len(simular_estaciones_lluvia())
        25
    """
    cantones = cargar_limites("cantones")
    quito = cantones[cantones["codigo_canton"] == "1701"].to_crs(EPSG_MEDIR)
    rng = np.random.default_rng(semilla)
    muestra = quito.geometry.sample_points(size=n, rng=rng).iloc[0]
    puntos = list(muestra.geoms)
    ys = np.array([p.y for p in puntos])
    norte = (ys - ys.min()) / max(ys.max() - ys.min(), 1)
    lluvia = np.clip(1000 + 400 * norte + rng.normal(0, 80, size=len(puntos)), 600, 1800)
    capa = gpd.GeoDataFrame(
        {
            "id_estacion": [f"E{i:02d}" for i in range(1, len(puntos) + 1)],
            "lluvia_mm": np.round(lluvia, 1),
            "origen": ROTULO_SIMULADO,
        },
        geometry=puntos,
        crs=EPSG_MEDIR,
    )
    return capa.to_crs(EPSG_GUARDAR)


def superficie_ilustrativa(
    estaciones: gpd.GeoDataFrame,
    tamano_celda_m: int = 500,
    potencia: float = 2,
) -> gpd.GeoDataFrame:
    """Estima la lluvia en una malla de puntos con el promedio ponderado por distancia.

    Es solo **ilustrativa**: las estaciones cercanas pesan más. El kriging, que además dice
    qué tan segura es la estimación, se ve en el módulo de geoestadística.

    Parámetros:
        estaciones: capa de ``simular_estaciones_lluvia``.
        tamano_celda_m: separación de la malla en metros.
        potencia: cuánto pesa la cercanía (2 es lo habitual).

    Devuelve:
        GeoDataFrame de puntos con ``lluvia_estimada_mm`` y ``origen`` = "simulado".

    Sistema de coordenadas: calcula en EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> malla = superficie_ilustrativa(simular_estaciones_lluvia())
    """
    _exigir_crs(estaciones)
    medibles = estaciones.to_crs(EPSG_MEDIR)
    area = medibles.geometry.union_all().convex_hull.buffer(1000)
    xmin, ymin, xmax, ymax = area.bounds
    xs, ys = np.meshgrid(np.arange(xmin, xmax, tamano_celda_m),
                         np.arange(ymin, ymax, tamano_celda_m))
    xs, ys = xs.ravel(), ys.ravel()
    dentro = shapely.contains_xy(area, xs, ys)
    xs, ys = xs[dentro], ys[dentro]
    ex = medibles.geometry.x.to_numpy()
    ey = medibles.geometry.y.to_numpy()
    valores = medibles["lluvia_mm"].to_numpy()
    distancias = np.hypot(xs[:, None] - ex[None, :], ys[:, None] - ey[None, :])
    distancias = np.maximum(distancias, 1e-6)
    pesos = 1 / distancias**potencia
    estimada = (pesos * valores).sum(axis=1) / pesos.sum(axis=1)
    malla = gpd.GeoDataFrame(
        {"lluvia_estimada_mm": np.round(estimada, 1), "origen": ROTULO_SIMULADO},
        geometry=gpd.points_from_xy(xs, ys),
        crs=EPSG_MEDIR,
    )
    return malla.to_crs(EPSG_GUARDAR)


def graficar_geoestadistico(semilla: int = SEMILLA_CURSO) -> Figure:
    """Dibuja las estaciones simuladas y, al lado, la superficie estimada (ilustrativa).

    Parámetros:
        semilla: semilla fija.

    Devuelve:
        Figura con dos paneles, rotulada "(simulado)".

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> fig = graficar_geoestadistico()
    """
    estaciones = simular_estaciones_lluvia(semilla=semilla)
    malla = superficie_ilustrativa(estaciones)
    cantones = cargar_limites("cantones", simplificado=True)
    quito = cantones[cantones["codigo_canton"] == "1701"]
    fig, ejes = plt.subplots(1, 2, figsize=(12, 6), sharex=True, sharey=True)
    for ax in ejes:
        quito.plot(ax=ax, color="#f2f2f2", edgecolor="#777777")
    estaciones.plot(ax=ejes[0], column="lluvia_mm", cmap="Blues", markersize=60,
                    edgecolor="black", legend=True, legend_kwds={"label": "Lluvia (mm)"})
    ejes[0].set_title("Lo que medimos: 25 estaciones (simulado)")
    malla.plot(ax=ejes[1], column="lluvia_estimada_mm", cmap="Blues", markersize=4,
               legend=True, legend_kwds={"label": "Lluvia estimada (mm)"})
    estaciones.plot(ax=ejes[1], color="black", markersize=10)
    ejes[1].set_title("Lo que estimamos: superficie ilustrativa (simulado)")
    for ax in ejes:
        ax.set_xlabel("Longitud (grados)")
        ax.set_ylabel("Latitud (grados)")
    fig.suptitle("Datos geoestadísticos: medir en puntos algo que existe en todas partes")
    return _cerrar_figura(fig)


def cargar_meuse() -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Carga el dataset clásico Meuse: metales pesados en las llanuras del río Mosa.

    155 muestras tomadas cerca de Stein (Países Bajos). Viene de la librería scikit-gstat
    (que lo toma del paquete sp de R).

    Devuelve:
        (puntos, zona): los puntos con ``plomo``, ``zinc``, ``cobre``, ``cadmio`` (ppm),
        ``elevacion`` (m) y ``distancia_rio_m``; y la zona de muestreo aproximada (polígono
        que envuelve los puntos; no es el contorno exacto del río).

    Sistema de coordenadas: lee EPSG:28992 (sistema holandés) y devuelve EPSG:4326.

    Ejemplo:
        >>> puntos, zona = cargar_meuse()
        >>> len(puntos)
        155
    """
    import skgstat.data

    ruta = Path(skgstat.data.__file__).parent / "samples" / "meuse.txt"
    if not ruta.exists():
        raise ErrorGeoIA(
            "No encontré Meuse en scikit-gstat. Instale las librerías con "
            "pip install -r requirements.txt."
        )
    tabla = pd.read_csv(ruta)
    tabla = tabla.rename(
        columns={
            "lead": "plomo",
            "copper": "cobre",
            "cadmium": "cadmio",
            "elev": "elevacion",
            "dist.m": "distancia_rio_m",
        }
    )
    columnas = ["plomo", "zinc", "cobre", "cadmio", "elevacion", "distancia_rio_m"]
    puntos = gpd.GeoDataFrame(
        tabla[columnas].assign(fuente="Meuse (paquete sp de R, vía scikit-gstat)"),
        geometry=gpd.points_from_xy(tabla["x"], tabla["y"]),
        crs=28992,
    )
    zona = shapely.concave_hull(puntos.geometry.union_all(), ratio=0.3)
    zona = gpd.GeoDataFrame(
        {"nombre": ["zona de muestreo aproximada"]}, geometry=[zona], crs=28992
    )
    return puntos.to_crs(EPSG_GUARDAR), zona.to_crs(EPSG_GUARDAR)


_VARIABLES_MEUSE = ("plomo", "zinc", "cobre", "cadmio")


def graficar_tendencia_meuse(
    variable: Literal["plomo", "zinc", "cobre", "cadmio"] = "plomo",
) -> Figure:
    """Muestra el mapa de Meuse y cómo cambia un metal según cada coordenada.

    Parámetros:
        variable: "plomo", "zinc", "cobre" o "cadmio".

    Devuelve:
        Figura con tres paneles: mapa, variable frente a la longitud y variable frente a la
        latitud (escala logarítmica y línea de tendencia).

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> fig = graficar_tendencia_meuse("zinc")
    """
    if variable not in _VARIABLES_MEUSE:
        raise ErrorGeoIA(f"Variable '{variable}' no válida. Use: {', '.join(_VARIABLES_MEUSE)}.")
    puntos, zona = cargar_meuse()
    lon = puntos.geometry.x.to_numpy()
    lat = puntos.geometry.y.to_numpy()
    valor = puntos[variable].to_numpy()
    fig, ejes = plt.subplots(1, 3, figsize=(15, 5))
    zona.plot(ax=ejes[0], color="#eef3f8", edgecolor="#5b7fa6")
    puntos.plot(ax=ejes[0], column=variable, cmap="viridis", markersize=25, legend=True,
                legend_kwds={"label": f"{variable} (ppm)"})
    ejes[0].set_title(f"Meuse: {variable} en 155 puntos")
    ejes[0].set_xlabel("Longitud (grados)")
    ejes[0].set_ylabel("Latitud (grados)")
    for ax, x, etiqueta in ((ejes[1], lon, "Longitud"), (ejes[2], lat, "Latitud")):
        ax.scatter(x, valor, color="#2c5d8a", s=15)
        coeficientes = np.polyfit(x, np.log10(valor), 2)
        malla = np.linspace(x.min(), x.max(), 100)
        ax.plot(malla, 10 ** np.polyval(coeficientes, malla), color="#c0392b",
                label="Tendencia")
        ax.set_yscale("log")
        ax.set_xlabel(f"{etiqueta} (grados)")
        ax.set_ylabel(f"{variable} (ppm, escala log)")
        ax.set_title(f"{variable} según la {etiqueta.lower()}")
        ax.legend()
    for ax in ejes:
        ax.xaxis.set_major_locator(MaxNLocator(4))
    fig.suptitle("Meuse (Stein, Países Bajos): un clásico de la geoestadística")
    fig.tight_layout()
    return _cerrar_figura(fig)


def mapa_conteo_vs_tasa(nivel: Literal["provincias", "cantones"] = "provincias") -> Figure:
    """Compara lado a lado el mapa de conteos y el de tasas de delitos simulados.

    Muestra "el mapa de conteos que miente": con conteos destacan las zonas con más gente;
    con tasas se ve el riesgo por habitante.

    Parámetros:
        nivel: "provincias" o "cantones".

    Devuelve:
        Figura con dos mapas, rotulada "(simulado)".

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> fig = mapa_conteo_vs_tasa("cantones")
    """
    if nivel not in ("provincias", "cantones"):
        raise ErrorGeoIA("Use nivel 'provincias' o 'cantones'.")
    zonas = tasas_por_zona(nivel)
    zonas = zonas[zonas["codigo_provincia"] != "90"]
    continente = zonas[zonas["codigo_provincia"] != "20"]
    fig, ejes = plt.subplots(1, 2, figsize=(13, 6.5))
    paneles = (("delitos", "Número de delitos (simulado)"),
               ("tasa", "Tasa por 100 000 hab. (simulado)"))
    for ax, (columna, titulo) in zip(ejes, paneles):
        continente.plot(ax=ax, column=columna, cmap="viridis_r", legend=True,
                        edgecolor="#444444", linewidth=0.3)
        ax.set_title(f"{titulo}\npor {'cantón' if nivel == 'cantones' else 'provincia'}")
        ax.set_axis_off()
    fig.suptitle("¿Conteo o tasa? El mismo dato cuenta dos historias (sin Galápagos)")
    return _cerrar_figura(fig)


def mapa_patron_delitos(canton: Literal["QUITO", "GUAYAQUIL"]) -> Figure:
    """Dibuja los delitos simulados sobre las parroquias de Quito o de Guayaquil.

    Rehace con datos simulados los mapas de la tesis del autor (gráficos 3.5 y 3.6).

    Parámetros:
        canton: "QUITO" o "GUAYAQUIL".

    Devuelve:
        Figura rotulada "(simulado)", con los delitos coloreados por categoría.

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> fig = mapa_patron_delitos("QUITO")
    """
    codigos = {"QUITO": "1701", "GUAYAQUIL": "0901"}
    clave = _normalizar_texto(canton)
    if clave not in codigos:
        raise ErrorGeoIA("Use canton 'QUITO' o 'GUAYAQUIL'.")
    codigo = codigos[clave]
    parroquias = cargar_limites("parroquias", simplificado=True)
    parroquias = parroquias[parroquias["codigo_canton"] == codigo]
    delitos = simular_delitos()
    delitos = delitos[delitos["codigo_canton"] == codigo]
    fig, ax = plt.subplots(figsize=(8, 8))
    parroquias.plot(ax=ax, color="#e5e5e5", edgecolor="#555555", linewidth=0.5)
    colores = {"contra la propiedad": "#f8766d", "contra la vida": "#00bfc4"}
    for categoria, color in colores.items():
        sub = delitos[delitos["categoria"] == categoria]
        sub.plot(ax=ax, color=color, markersize=8, alpha=0.7,
                 label=f"{categoria.capitalize()} ({len(sub)})")
    ax.legend(title="Tipo de delito", loc="upper right")
    ax.set_title(f"Delitos simulados por parroquias de {clave.capitalize()} (simulado)")
    ax.set_xlabel("Longitud (grados)")
    ax.set_ylabel("Latitud (grados)")
    return _cerrar_figura(fig)


_PATRONES = ("aleatorio", "agrupado", "regular")
_CENTRO_PATRONES = (779_388.0, 9_976_766.0)  # Quito en EPSG:32717


def simular_patron(
    tipo: Literal["aleatorio", "agrupado", "regular"],
    n: int = 200,
    semilla: int = SEMILLA_CURSO,
) -> gpd.GeoDataFrame:
    """Simula un patrón de puntos aleatorio, agrupado o regular en un cuadrado de 1 km.

    Parámetros:
        tipo: "aleatorio" (como arroz lanzado al piso), "agrupado" (amontonado alrededor de
            5 centros) o "regular" (espaciado, como árboles en una plantación).
        n: número de puntos.
        semilla: semilla fija.

    Devuelve:
        GeoDataFrame de puntos con ``patron`` y ``origen`` = "simulado".

    Sistema de coordenadas: genera en EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> len(simular_patron("agrupado"))
        200
    """
    if tipo not in _PATRONES:
        raise ErrorGeoIA(f"Patrón '{tipo}' no válido. Use: {', '.join(_PATRONES)}.")
    rng = np.random.default_rng(semilla)
    lado = 1000.0
    if tipo == "aleatorio":
        xy = rng.uniform(0, lado, size=(n, 2))
    elif tipo == "agrupado":
        centros = rng.uniform(150, lado - 150, size=(5, 2))
        elegidos = centros[rng.integers(0, 5, size=n)]
        xy = np.clip(elegidos + rng.normal(0, 60, size=(n, 2)), 0, lado)
    else:
        por_lado = int(np.ceil(np.sqrt(n)))
        paso = lado / por_lado
        gx, gy = np.meshgrid(np.arange(por_lado), np.arange(por_lado))
        xy = np.column_stack([gx.ravel(), gy.ravel()])[:n] * paso + paso / 2
        xy = xy + rng.normal(0, paso * 0.08, size=xy.shape)
    x0, y0 = _CENTRO_PATRONES
    capa = gpd.GeoDataFrame(
        {"patron": [tipo] * len(xy), "origen": [ROTULO_SIMULADO] * len(xy)},
        geometry=gpd.points_from_xy(xy[:, 0] + x0 - lado / 2, xy[:, 1] + y0 - lado / 2),
        crs=EPSG_MEDIR,
    )
    return capa.to_crs(EPSG_GUARDAR)


def graficar_patrones(semilla: int = SEMILLA_CURSO) -> Figure:
    """Dibuja lado a lado los patrones aleatorio, agrupado y regular.

    Parámetros:
        semilla: semilla fija.

    Devuelve:
        Figura con tres paneles en metros, rotulada "(simulado)".

    Sistema de coordenadas: dibuja en EPSG:32717 (metros) para que se vean las distancias.

    Ejemplo:
        >>> fig = graficar_patrones()
    """
    fig, ejes = plt.subplots(1, 3, figsize=(15, 5))
    descripciones = {
        "aleatorio": "Aleatorio: sin orden",
        "agrupado": "Agrupado: amontonados",
        "regular": "Regular: se evitan",
    }
    for ax, tipo in zip(ejes, _PATRONES):
        capa = simular_patron(tipo, semilla=semilla).to_crs(EPSG_MEDIR)
        x = capa.geometry.x - capa.geometry.x.min()
        y = capa.geometry.y - capa.geometry.y.min()
        ax.scatter(x, y, s=12, color="#2c5d8a")
        ax.set_title(descripciones[tipo])
        ax.set_aspect("equal")
        ax.set_xlabel("metros")
    fig.suptitle("Tres patrones de puntos (simulado)")
    return _cerrar_figura(fig)


__all__ = [
    "EPSG_RECHAZADOS",
    "solo_lectura",
    "asignar_crs",
    "calcular_tasa",
    "cambiar_crs",
    "canton_destacado",
    "chequear_capa",
    "capas_disponibles",
    "cargar_limites",
    "cargar_meuse",
    "crear_cafeterias",
    "crear_geometria",
    "crear_poligono",
    "crear_zona_epn",
    "describir_capa",
    "describir_crs",
    "describir_geometria",
    "dibujar_cafeterias",
    "distorsion_utm",
    "ejemplos_geometrias",
    "filtrar_provincias",
    "geometrias_cafeterias",
    "graficar_geoestadistico",
    "graficar_patrones",
    "graficar_tendencia_meuse",
    "guardar_capa",
    "leer_capa",
    "listar_provincias",
    "mapa_conteo_vs_tasa",
    "mapa_estatico",
    "mapa_interactivo",
    "mapa_limites_provincia",
    "mapa_patron_delitos",
    "mapa_provincia",
    "mapa_zona_epn",
    "medir_area",
    "medir_distancia",
    "reparar_geometria",
    "revisar_orden_coordenadas",
    "simular_delitos",
    "simular_estaciones_lluvia",
    "simular_patron",
    "simular_poblacion",
    "superficie_ilustrativa",
    "tabla_frecuencias",
    "tasas_por_zona",
    "verificar_superposicion",
    "zonas_con_mayor_tasa",
]
