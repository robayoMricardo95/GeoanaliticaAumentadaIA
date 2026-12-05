"""Módulo 06 · Accesibilidad y cobertura.

Las calles como **red**: rutas más cortas y más rápidas, isócronas (lo alcanzable en X
minutos) y **cobertura de población** de un servicio (UPC, hospitales, colegios) con la
población del Censo 2022 del INEC por sector censal.

Datos (ya vienen en el repositorio; se regeneran con scripts reutilizables, ver datos/FUENTES.md):

- redes a pie y en auto de Quito urbano: ``datos/publicos/OSM/red_a_pie`` y ``red_auto``
  (``scripts/descargar_redes.py``);
- población por sector censal: ``datos/publicos/INEC_Censo2022`` (``scripts/preparar_censo.py``);
- servicios: lugares de OpenStreetMap del módulo 02.

Regla del curso: se guarda en latitud y longitud (EPSG:4326) y se mide en metros (EPSG:32717).
"""

from __future__ import annotations

import functools
import json
import math
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Literal

import folium
import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd
import shapely

from geoia import DATOS_PUBLICOS, EPSG_GUARDAR, EPSG_MEDIR, ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go

#: Zona del curso: parroquia urbana Quito (INEC 170150).
ZONA = "170150"
#: Modos de viaje del curso.
MODOS = ("a_pie", "auto")
#: Servicios (capas de OpenStreetMap del módulo 02).
SERVICIOS = ("upc", "hospitales", "colegios")
#: Velocidad a pie (km/h).
VELOCIDAD_A_PIE = 4.5
#: Ancho (m) alrededor de las calles alcanzadas que se considera cubierto.
ANCHO_COBERTURA_M = 60
#: Lado (m) de las celdas de la rejilla con que se mide la cobertura.
LADO_CELDA_M = 50
CARPETA_REDES = DATOS_PUBLICOS / "OSM"
CARPETA_CENSO = DATOS_PUBLICOS / "INEC_Censo2022"
_DISTANCIA_AVISO_M = 500
_AVISO_REDES = ("Faltan las redes viales en datos/publicos/OSM/red_<modo>/. Vienen con el "
                "repositorio; si las borró, vuelva a generarlas con: python scripts/descargar_redes.py")


# ---------------------------------------------------------------------------
# La red (6.1)
# ---------------------------------------------------------------------------


def _miles(numero) -> str:
    """1234567 -> '1 234 567' (separador de miles del curso)."""
    return f"{numero:,.0f}".replace(",", " ")


def _validar_modo(modo: str) -> str:
    if modo not in MODOS:
        raise ErrorGeoIA(f"Modo '{modo}' no válido. Use: {', '.join(MODOS)}.")
    return modo


def _validar_minutos(minutos) -> list[int]:
    lista = minutos if isinstance(minutos, (list, tuple)) else [minutos]
    try:
        lista = sorted({int(m) for m in lista})
    except (TypeError, ValueError):
        raise ErrorGeoIA("Los minutos deben ser números enteros de 1 a 60.") from None
    if not lista or lista[0] < 1 or lista[-1] > 60:
        raise ErrorGeoIA("Los minutos deben estar entre 1 y 60.")
    return lista


@functools.lru_cache(maxsize=4)
def _red(carpeta: str) -> nx.MultiDiGraph:
    ruta = Path(carpeta)
    if not (ruta / "aristas.parquet").exists():
        raise ErrorGeoIA(_AVISO_REDES)
    nodos = gpd.read_parquet(ruta / "nodos.parquet")
    aristas = gpd.read_parquet(ruta / "aristas.parquet").set_index(["u", "v", "key"])
    return ox.graph_from_gdfs(nodos, aristas, graph_attrs={"crs": "epsg:4326"})


def cargar_red(modo: Literal["a_pie", "auto"] = "a_pie", carpeta=None,
               zona: str | None = None) -> nx.MultiDiGraph:
    """Carga la red de calles de Quito urbano: esquinas (nodos) y tramos (aristas).

    Cada tramo trae su largo en metros (``length``) y su tiempo en minutos (``minutos``): a pie
    a 4,5 km/h; en auto, según el tipo de vía y **sin tráfico**. La red se lee del disco (no se
    descarga) y queda en memoria para los siguientes usos.

    Parámetros:
        modo: "a_pie" o "auto".
        carpeta: carpeta de las redes (por defecto ``datos/publicos/OSM``).
        zona: código de otra zona preparada con ``scripts/descargar_redes.py`` (por ejemplo
            "0101" lee ``red_a_pie_0101``). Por defecto, Quito urbano.

    Devuelve:
        Un grafo de networkx (``MultiDiGraph``) en EPSG:4326.

    Ejemplo:
        >>> red = cargar_red("a_pie")  # doctest: +SKIP
        >>> cuenca = cargar_red("a_pie", zona="0101")  # doctest: +SKIP
    """
    sufijo = f"_{zona}" if zona and str(zona) != ZONA else ""
    return _red(str(Path(carpeta or CARPETA_REDES) / f"red_{_validar_modo(modo)}{sufijo}"))


def resumen_red(modo: Literal["a_pie", "auto"] = "a_pie") -> dict:
    """Cuenta esquinas, tramos y kilómetros de calle de una red.

    Ejemplo:
        >>> resumen_red("auto")["esquinas"]  # doctest: +SKIP
        30385
    """
    red = cargar_red(modo)
    vistos, metros = set(), 0.0
    for u, v, datos in red.edges(data=True):
        par = (u, v) if u <= v else (v, u)
        if par not in vistos:          # ida y vuelta de la misma calle cuentan una vez
            vistos.add(par)
            metros += datos["length"]
    return {"modo": modo, "esquinas": red.number_of_nodes(), "tramos": red.number_of_edges(),
            "km_de_calle": round(metros / 1000, 1)}


# ---------------------------------------------------------------------------
# Ubicar puntos
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=1)
def _poligono_zona():
    capa = gi.cargar_limites("parroquias")
    return capa[capa["codigo_parroquia"] == ZONA].geometry.iloc[0]


@functools.lru_cache(maxsize=1)
def _lugares() -> gpd.GeoDataFrame:
    capas = []
    for servicio in SERVICIOS:
        capa = go.cargar_osm(servicio)
        capas.append(capa.assign(servicio=servicio))
    lugares = pd.concat(capas, ignore_index=True)
    lugares["clave"] = lugares["nombre"].map(gi._normalizar_texto)
    return gpd.GeoDataFrame(lugares, geometry="geometry", crs=EPSG_GUARDAR)


def ubicar(punto) -> tuple[float, float, str]:
    """Convierte lo que escribe el usuario en un punto de Quito urbano.

    Acepta coordenadas ("-0.18, -78.48" o una tupla), el nombre de un lugar de OpenStreetMap
    (hospital, UPC o colegio: "Hospital Eugenio Espejo") o una dirección del catálogo del
    módulo 03.

    Parámetros:
        punto: texto o tupla (latitud, longitud).

    Devuelve:
        (latitud, longitud, descripción).

    Ejemplo:
        >>> ubicar("-0.1807, -78.4678")[:2]
        (-0.1807, -78.4678)
    """
    descripcion = None
    if isinstance(punto, (tuple, list)) and len(punto) == 2:
        lat, lon = float(punto[0]), float(punto[1])
        descripcion = f"({lat:.5f}, {lon:.5f})"
    else:
        texto = str(punto).strip()
        numeros = re.fullmatch(r"\(?\s*(-?\d+(?:\.\d+)?)\s*[,;]\s*(-?\d+(?:\.\d+)?)\s*\)?", texto)
        if numeros:
            lat, lon = float(numeros.group(1)), float(numeros.group(2))
            descripcion = f"({lat:.5f}, {lon:.5f})"
        else:
            clave = gi._normalizar_texto(texto)
            lugares = _lugares()
            encontrados = lugares[lugares["clave"].str.contains(re.escape(clave), na=False)]
            if encontrados.empty:
                from geoia import tratamiento as gt

                try:
                    resultado = gt.geocodificar(texto, "1701").iloc[0]
                except (ErrorGeoIA, FileNotFoundError):
                    resultado = None
                if resultado is None or resultado["resultado"] != "encontrado":
                    raise ErrorGeoIA(f"No ubiqué «{texto}». Escriba coordenadas (latitud, longitud), "
                                     "el nombre de un hospital, UPC o colegio, o una dirección de "
                                     "Quito.")
                lat, lon = resultado.geometry.y, resultado.geometry.x
                descripcion = f"{resultado['direccion_encontrada']} (catálogo)"
            else:
                fila = encontrados.iloc[0]
                lat, lon = fila.geometry.y, fila.geometry.x
                descripcion = f"{fila['nombre']} ({fila['servicio']}, OpenStreetMap)"
    if not _poligono_zona().contains(shapely.Point(lon, lat)):
        raise ErrorGeoIA(f"El punto {descripcion} está fuera de Quito urbano, la zona de las redes "
                         "del curso. Para otra zona, genere su red con scripts/descargar_redes.py.")
    return lat, lon, descripcion


def _esquina(red, lat: float, lon: float) -> tuple[int, float]:
    nodo = ox.distance.nearest_nodes(red, lon, lat)
    datos = red.nodes[nodo]
    return nodo, float(ox.distance.great_circle(lat, lon, datos["y"], datos["x"]))


def _metros_recta(lat1, lon1, lat2, lon2) -> float:
    puntos = gpd.GeoSeries([shapely.Point(lon1, lat1), shapely.Point(lon2, lat2)],
                           crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR)
    return float(puntos.iloc[0].distance(puntos.iloc[1]))


# ---------------------------------------------------------------------------
# Rutas (6.2)
# ---------------------------------------------------------------------------


def ruta_mas_corta(origen, destino, modo: Literal["a_pie", "auto"] = "a_pie",
                   criterio: Literal["distancia", "tiempo"] = "distancia") -> gpd.GeoDataFrame:
    """Calcula la ruta por las calles entre dos puntos y la compara con la línea recta.

    Busca la esquina más cercana a cada punto y pide a la red el camino de menor peso: metros
    (la ruta más corta) o minutos (la más rápida). Algoritmo de Dijkstra.

    Parámetros:
        origen, destino: coordenadas, nombre de un lugar o dirección (ver ``ubicar``).
        modo: "a_pie" o "auto".
        criterio: "distancia" (la más corta) o "tiempo" (la más rápida).

    Devuelve:
        GeoDataFrame de una fila con ``metros_red``, ``minutos``, ``metros_recta``,
        ``cociente`` (red / recta), las distancias a las esquinas y la línea de la ruta.

    Sistema de coordenadas: entrega EPSG:4326; las distancias se miden en metros.

    Ejemplo:
        >>> ruta_mas_corta("-0.2203, -78.5126", "-0.1807, -78.4678")  # doctest: +SKIP
    """
    if criterio not in ("distancia", "tiempo"):
        raise ErrorGeoIA("Criterio no válido. Use 'distancia' (la más corta) o 'tiempo' (la más "
                         "rápida).")
    red = cargar_red(modo)
    lat1, lon1, nombre1 = ubicar(origen)
    lat2, lon2, nombre2 = ubicar(destino)
    nodo1, a_esquina1 = _esquina(red, lat1, lon1)
    nodo2, a_esquina2 = _esquina(red, lat2, lon2)
    peso = "length" if criterio == "distancia" else "minutos"
    try:
        camino = nx.shortest_path(red, nodo1, nodo2, weight=peso)
    except nx.NetworkXNoPath:
        raise ErrorGeoIA("No hay camino por la red entre esos dos puntos (partes de la red que "
                         "no se conectan). Pruebe con otro punto cercano.") from None
    if len(camino) < 2:
        tramos = gpd.GeoDataFrame({"length": [0.0], "minutos": [0.0]},
                                  geometry=[shapely.LineString([(lon1, lat1), (lon2, lat2)])],
                                  crs=EPSG_GUARDAR)
    else:
        tramos = ox.routing.route_to_gdf(red, camino, weight=peso)
    recta = _metros_recta(lat1, lon1, lat2, lon2)
    metros = float(tramos["length"].sum())
    aviso = ""
    if max(a_esquina1, a_esquina2) > _DISTANCIA_AVISO_M:
        aviso = "Uno de los puntos está a más de 500 m de la calle más cercana."
    return gpd.GeoDataFrame([{
        "origen": nombre1, "destino": nombre2, "modo": modo, "criterio": criterio,
        "metros_red": round(metros, 1), "minutos": round(float(tramos["minutos"].sum()), 1),
        "metros_recta": round(recta, 1), "cociente": round(metros / recta, 2) if recta else np.nan,
        "metros_a_esquina_origen": round(a_esquina1, 1),
        "metros_a_esquina_destino": round(a_esquina2, 1), "aviso": aviso,
    }], geometry=[shapely.line_merge(shapely.MultiLineString(list(tramos.geometry)))
                  if len(tramos) > 1 else tramos.geometry.iloc[0]], crs=EPSG_GUARDAR)


def comparar_con_google(origen, destino) -> pd.DataFrame:
    """Compara la ruta en auto de OpenStreetMap (sin tráfico) con la de Google (con tráfico).

    Google es **opcional** y usa la clave propia (``GOOGLE_MAPS_API_KEY`` en ``.env``, regla
    8.2). Su resultado se muestra solo como tabla: no se guarda ni se dibuja sobre
    OpenStreetMap. Sin clave, la fila de Google lo dice.

    Parámetros:
        origen, destino: como en ``ruta_mas_corta``.

    Devuelve:
        DataFrame con ``fuente``, ``minutos``, ``metros`` y ``nota``.

    Ejemplo:
        >>> comparar_con_google("Hospital Eugenio Espejo", "-0.2203, -78.5126")  # doctest: +SKIP
    """
    from geoia import tratamiento as gt

    osm = ruta_mas_corta(origen, destino, "auto", "tiempo").iloc[0]
    filas = [{"fuente": "OpenStreetMap", "minutos": osm["minutos"], "metros": osm["metros_red"],
              "nota": "sin tráfico: tiempos optimistas"}]
    if not gt.hay_clave_google():
        filas.append({"fuente": "Google", "minutos": np.nan, "metros": np.nan,
                      "nota": "opcional: sin GOOGLE_MAPS_API_KEY en .env"})
        return pd.DataFrame(filas)
    lat1, lon1, _ = ubicar(origen)
    lat2, lon2, _ = ubicar(destino)
    cuerpo = json.dumps({
        "origin": {"location": {"latLng": {"latitude": lat1, "longitude": lon1}}},
        "destination": {"location": {"latLng": {"latitude": lat2, "longitude": lon2}}},
        "travelMode": "DRIVE", "routingPreference": "TRAFFIC_AWARE"}).encode("utf-8")
    pedido = urllib.request.Request(
        "https://routes.googleapis.com/directions/v2:computeRoutes", data=cuerpo, method="POST",
        headers={"Content-Type": "application/json",
                 "X-Goog-Api-Key": os.environ["GOOGLE_MAPS_API_KEY"],
                 "X-Goog-FieldMask": "routes.duration,routes.distanceMeters"})
    try:
        with urllib.request.urlopen(pedido, timeout=20) as respuesta:
            ruta = json.load(respuesta)["routes"][0]
        filas.append({"fuente": "Google", "minutos": round(int(ruta["duration"].rstrip("s")) / 60, 1),
                      "metros": float(ruta["distanceMeters"]),
                      "nota": "con tráfico · fuente: Google (no se guarda ni se dibuja)"})
    except urllib.error.HTTPError as error:
        nota = {403: "Google negó el permiso: active la «Routes API» en su proyecto de Google "
                     "Cloud para esta clave",
                429: "Google: se acabó la cuota"}.get(error.code, f"Google respondió {error.code}")
        filas.append({"fuente": "Google", "minutos": np.nan, "metros": np.nan, "nota": nota})
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError) as error:
        filas.append({"fuente": "Google", "minutos": np.nan, "metros": np.nan,
                      "nota": f"Google no respondió ({type(error).__name__})"})
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Isócronas (6.3)
# ---------------------------------------------------------------------------


def _metros_por_minuto(red, modo: str) -> float:
    if modo == "a_pie":
        return VELOCIDAD_A_PIE * 1000 / 60
    velocidades = [d.get("speed_kph") for _, _, d in red.edges(data=True) if d.get("speed_kph")]
    return float(np.median(velocidades)) * 1000 / 60 if velocidades else 500.0


def _calles_alcanzadas(red, alcanzados: set):
    lineas = [d["geometry"] if "geometry" in d else
              shapely.LineString([(red.nodes[u]["x"], red.nodes[u]["y"]),
                                  (red.nodes[v]["x"], red.nodes[v]["y"])])
              for u, v, d in red.edges(data=True) if u in alcanzados and v in alcanzados]
    return gpd.GeoSeries(lineas, crs=EPSG_GUARDAR)


def _poligono(red, tiempos: dict, minutos: int, metodo: str):
    alcanzados = {n for n, t in tiempos.items() if t <= minutos}
    puntos = shapely.MultiPoint([(red.nodes[n]["x"], red.nodes[n]["y"]) for n in alcanzados])
    if metodo == "convexa":
        return puntos.convex_hull
    if metodo == "concava" and len(alcanzados) >= 4:
        return shapely.concave_hull(puntos, ratio=0.3)
    calles = _calles_alcanzadas(red, alcanzados).to_crs(EPSG_MEDIR)
    zona = shapely.buffer(shapely.MultiLineString(list(calles)), 40) if len(calles) else \
        gpd.GeoSeries([puntos], crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR).buffer(40).iloc[0]
    return gpd.GeoSeries([zona], crs=EPSG_MEDIR).to_crs(EPSG_GUARDAR).iloc[0]


def isocrona(punto, minutos=15, modo: Literal["a_pie", "auto"] = "a_pie",
             metodo: Literal["concava", "convexa", "calles"] = "concava") -> gpd.GeoDataFrame:
    """Dibuja la zona alcanzable en X minutos desde un punto, siguiendo las calles.

    A diferencia del buffer (un círculo perfecto), la isócrona se estira por las avenidas y se
    corta en las quebradas. Con una lista de minutos se obtienen anillos anidados.

    Parámetros:
        punto: coordenadas, nombre de un lugar o dirección (ver ``ubicar``).
        minutos: un número de 1 a 60, o una lista (por ejemplo ``[5, 10, 15]``).
        modo: "a_pie" o "auto".
        metodo: "concava" (por defecto), "convexa" (exagera) o "calles" (las calles alcanzadas
            con un margen de 40 m).

    Devuelve:
        GeoDataFrame con una fila por tiempo: ``minutos``, ``area_km2``, ``area_buffer_km2``
        (el círculo equivalente) y el polígono.

    Sistema de coordenadas: entrega EPSG:4326; las áreas se miden en EPSG:32717.

    Ejemplo:
        >>> isocrona("Hospital Eugenio Espejo", [5, 10, 15])  # doctest: +SKIP
    """
    if metodo not in ("concava", "convexa", "calles"):
        raise ErrorGeoIA("Método no válido. Use 'concava', 'convexa' o 'calles'.")
    lista = _validar_minutos(minutos)
    red = cargar_red(modo)
    lat, lon, nombre = ubicar(punto)
    origen, _ = _esquina(red, lat, lon)
    tiempos = nx.single_source_dijkstra_path_length(red, origen, cutoff=lista[-1], weight="minutos")
    velocidad = _metros_por_minuto(red, modo)
    filas, geometrias = [], []
    for m in sorted(lista, reverse=True):
        poligono = _poligono(red, tiempos, m, metodo)
        area = gpd.GeoSeries([poligono], crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR).area.iloc[0] / 1e6
        filas.append({"punto": nombre, "modo": modo, "minutos": m, "metodo": metodo,
                      "area_km2": round(area, 3),
                      "area_buffer_km2": round(math.pi * (velocidad * m) ** 2 / 1e6, 3)})
        geometrias.append(poligono)
    return gpd.GeoDataFrame(filas, geometry=geometrias, crs=EPSG_GUARDAR)


def comparar_metodos_isocrona(punto, minutos: int = 15,
                              modo: Literal["a_pie", "auto"] = "a_pie") -> gpd.GeoDataFrame:
    """Dibuja la misma isócrona de tres formas y el buffer circular equivalente.

    Ejemplo:
        >>> comparar_metodos_isocrona("Hospital Eugenio Espejo", 15)  # doctest: +SKIP
    """
    partes = [isocrona(punto, minutos, modo, metodo) for metodo in ("convexa", "concava", "calles")]
    tabla = pd.concat(partes, ignore_index=True)
    lat, lon, _ = ubicar(punto)
    radio = _metros_por_minuto(cargar_red(modo), modo) * minutos
    circulo = gpd.GeoSeries([shapely.Point(lon, lat)], crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR) \
        .buffer(radio).to_crs(EPSG_GUARDAR).iloc[0]
    buffer = tabla.iloc[[0]].copy()
    buffer["metodo"] = "buffer"
    buffer["area_km2"] = buffer["area_buffer_km2"]
    buffer = buffer.set_geometry([circulo])
    return gpd.GeoDataFrame(pd.concat([tabla, buffer], ignore_index=True), crs=EPSG_GUARDAR)


# ---------------------------------------------------------------------------
# Cobertura y zonas desatendidas (6.4)
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=4)
def _sectores(codigo: str) -> gpd.GeoDataFrame:
    ruta = CARPETA_CENSO / f"sectores_{codigo}.gpkg"
    if not ruta.exists():
        raise ErrorGeoIA(f"Falta {ruta.name}. Viene con el repositorio; si lo borró, vuelva a "
                         f"generarlo con: python scripts/preparar_censo.py --codigo {codigo}")
    capa = gpd.read_file(ruta)
    for columna in ("codigo_sector", "codigo_zona"):
        capa[columna] = capa[columna].astype(str)
    return capa


def cargar_poblacion_sectores(codigo: str = ZONA) -> gpd.GeoDataFrame:
    """Carga la población del Censo 2022 (INEC) por sector censal, con sus polígonos.

    Parámetros:
        codigo: comienzo del código DPA con que se preparó (por defecto 170150, Quito urbano).

    Devuelve:
        GeoDataFrame con ``codigo_sector`` (12 dígitos, texto), ``codigo_zona``,
        ``poblacion`` y ``origen``.

    Ejemplo:
        >>> int(cargar_poblacion_sectores()["poblacion"].sum())  # doctest: +SKIP
        1775989
    """
    return _sectores(str(codigo)).copy()


def _origenes(red, servicio: str) -> list:
    if servicio not in SERVICIOS:
        raise ErrorGeoIA(f"Servicio '{servicio}' no válido. Use: {', '.join(SERVICIOS)}.")
    lugares = go.cargar_osm(servicio)
    lugares = lugares[lugares.within(_poligono_zona())]
    if lugares.empty:
        raise ErrorGeoIA(f"No hay {servicio} en la zona.")
    return list(set(ox.distance.nearest_nodes(red, lugares.geometry.x.to_numpy(),
                                              lugares.geometry.y.to_numpy())))


@functools.lru_cache(maxsize=2)
def _rejilla(codigo: str = ZONA) -> tuple[np.ndarray, np.ndarray]:
    """Puntos cada ``LADO_CELDA_M`` metros dentro de los sectores (EPSG:32717) y su sector.

    Cada sector recibe además un punto interior, para que los sectores muy pequeños también
    cuenten.
    """
    sectores = _sectores(codigo).to_crs(EPSG_MEDIR).geometry.to_numpy()
    xmin, ymin, xmax, ymax = shapely.total_bounds(sectores)
    lado = LADO_CELDA_M
    xs = np.arange(np.floor(xmin / lado) * lado + lado / 2, xmax, lado)
    ys = np.arange(np.floor(ymin / lado) * lado + lado / 2, ymax, lado)
    x, y = np.meshgrid(xs, ys)
    puntos = shapely.points(x.ravel(), y.ravel())
    indice_punto, indice_sector = shapely.STRtree(sectores).query(puntos, predicate="within")
    puntos = np.concatenate([puntos[indice_punto], shapely.point_on_surface(sectores)])
    sector = np.concatenate([indice_sector, np.arange(len(sectores))])
    return puntos, sector


def _cubiertos(red, alcanzados: set, puntos: np.ndarray) -> np.ndarray:
    """Marca los puntos que están a menos de ``ANCHO_COBERTURA_M`` de una calle alcanzada."""
    calles = _calles_alcanzadas(red, alcanzados).to_crs(EPSG_MEDIR).to_numpy()
    cubierto = np.zeros(len(puntos), dtype=bool)
    if len(calles):
        indices, _ = shapely.STRtree(calles).query(puntos, predicate="dwithin",
                                                   distance=ANCHO_COBERTURA_M)
        cubierto[np.unique(indices)] = True
    return cubierto


def _fraccion_por_sector(cubierto: np.ndarray, sector: np.ndarray, cantidad: int) -> np.ndarray:
    total = np.bincount(sector, minlength=cantidad)
    return np.bincount(sector[cubierto], minlength=cantidad) / np.maximum(total, 1)


def _poligono_celdas(puntos: np.ndarray, cubierto: np.ndarray):
    """Une las celdas cubiertas (cuadrados que no se superponen) en un polígono EPSG:4326."""
    if not cubierto.any():
        return shapely.Polygon()
    centros = np.unique(shapely.get_coordinates(puntos[cubierto]), axis=0)
    medio = LADO_CELDA_M / 2
    celdas = shapely.box(centros[:, 0] - medio, centros[:, 1] - medio,
                         centros[:, 0] + medio, centros[:, 1] + medio)
    try:
        union = shapely.coverage_union_all(celdas)
    except shapely.errors.GEOSException:            # puntos interiores fuera de la rejilla
        union = shapely.union_all(celdas)
    poligono = gpd.GeoSeries([union.simplify(LADO_CELDA_M / 5)], crs=EPSG_MEDIR)         .to_crs(EPSG_GUARDAR).iloc[0]
    return poligono if poligono.is_valid else shapely.make_valid(poligono)


@functools.lru_cache(maxsize=16)
def _calcular_cobertura(servicio: str, minutos: int, modo: str) -> tuple:
    red = cargar_red(modo)
    origenes = _origenes(red, servicio)
    tiempos = nx.multi_source_dijkstra_path_length(red, set(origenes), cutoff=minutos,
                                                   weight="minutos")
    puntos, sector = _rejilla()
    cubierto = _cubiertos(red, set(tiempos), puntos)
    sectores = cargar_poblacion_sectores()
    sectores["fraccion_cubierta"] = _fraccion_por_sector(cubierto, sector, len(sectores))
    sectores["poblacion_cubierta"] = sectores["poblacion"] * sectores["fraccion_cubierta"]
    sectores["poblacion_sin_cobertura"] = sectores["poblacion"] - sectores["poblacion_cubierta"]
    return len(origenes), _poligono_celdas(puntos, cubierto), sectores, cubierto


def cobertura(servicio: Literal["upc", "hospitales", "colegios"] = "upc", minutos: int = 15,
              modo: Literal["a_pie", "auto"] = "a_pie") -> dict:
    """Calcula cuánta gente vive a X minutos de un servicio (y cuánta no).

    1. Un solo cálculo desde **todos** los puntos del servicio a la vez (Dijkstra con varios
       orígenes) da las esquinas alcanzables en X minutos.
    2. Se cubre Quito urbano con una rejilla de puntos cada 50 m: un punto está cubierto si
       queda a menos de 60 m de una calle alcanzada.
    3. Cada sector censal aporta su población en proporción a sus puntos cubiertos.

    **Supuesto:** la gente está repartida de forma pareja dentro de cada sector. Tarda unos
    segundos y queda en memoria para las siguientes consultas.

    Parámetros:
        servicio: "upc", "hospitales" o "colegios".
        minutos: de 1 a 60.
        modo: "a_pie" o "auto".

    Devuelve:
        Diccionario con ``poblacion_total``, ``poblacion_cubierta``,
        ``poblacion_no_cubierta``, ``porcentaje``, ``puntos`` (cuántos lugares), ``poligono``
        (área cubierta, EPSG:4326), ``sectores`` (GeoDataFrame con ``fraccion_cubierta``,
        ``poblacion_cubierta`` y ``poblacion_sin_cobertura``) y ``origen``.

    Sistema de coordenadas: distancias en EPSG:32717; entrega EPSG:4326.

    Ejemplo:
        >>> cobertura("upc", 15, "a_pie")["porcentaje"]  # doctest: +SKIP
    """
    minutos = _validar_minutos(minutos)[0]
    _validar_modo(modo)
    if servicio not in SERVICIOS:
        raise ErrorGeoIA(f"Servicio '{servicio}' no válido. Use: {', '.join(SERVICIOS)}.")
    puntos, poligono, sectores, _ = _calcular_cobertura(servicio, minutos, modo)
    total = float(sectores["poblacion"].sum())
    cubierta = float(sectores["poblacion_cubierta"].sum())
    return {
        "servicio": servicio, "modo": modo, "minutos": minutos, "puntos": puntos,
        "poblacion_total": int(round(total)), "poblacion_cubierta": int(round(cubierta)),
        "poblacion_no_cubierta": int(round(total)) - int(round(cubierta)),
        "porcentaje": round(100 * cubierta / total, 1) if total else 0.0,
        "poligono": poligono, "sectores": sectores.copy(),
        "origen": "Población: INEC, Censo 2022 (sectores). Servicios y calles: OpenStreetMap.",
    }


def zonas_desatendidas(servicio: Literal["upc", "hospitales", "colegios"] = "upc",
                       minutos: int = 15, modo: Literal["a_pie", "auto"] = "a_pie",
                       cantidad: int = 10,
                       nivel: Literal["zona", "sector"] = "zona") -> gpd.GeoDataFrame:
    """Lista las zonas con más población **sin** cobertura del servicio.

    Por defecto agrupa los sectores en **zonas censales** (9 dígitos), que se leen mejor en un
    mapa que los 4 758 sectores.

    Parámetros:
        servicio, minutos, modo: como en ``cobertura``.
        cantidad: cuántas zonas devolver.
        nivel: "zona" (por defecto) o "sector".

    Devuelve:
        GeoDataFrame ordenado de mayor a menor ``poblacion_sin_cobertura``, con ``poblacion``,
        ``poblacion_cubierta`` y ``porcentaje_cubierto``.

    Ejemplo:
        >>> zonas_desatendidas("upc", 15).head(3)  # doctest: +SKIP
    """
    if nivel not in ("zona", "sector"):
        raise ErrorGeoIA("Nivel no válido. Use 'zona' o 'sector'.")
    if not 1 <= int(cantidad) <= 100:
        raise ErrorGeoIA("La cantidad debe estar entre 1 y 100.")
    sectores = cobertura(servicio, minutos, modo)["sectores"]
    columnas = ["poblacion", "poblacion_cubierta", "poblacion_sin_cobertura"]
    if nivel == "zona":
        tabla = sectores.dissolve(by="codigo_zona", aggfunc={c: "sum" for c in columnas})
        tabla = tabla.reset_index()
        clave = "codigo_zona"
    else:
        tabla = sectores[["codigo_sector", *columnas, "geometry"]].copy()
        clave = "codigo_sector"
    tabla["porcentaje_cubierto"] = np.where(tabla["poblacion"] > 0,
                                            100 * tabla["poblacion_cubierta"] / tabla["poblacion"], 0)
    tabla = tabla.sort_values("poblacion_sin_cobertura", ascending=False).head(int(cantidad))
    for columna in columnas:
        tabla[columna] = tabla[columna].round().astype(int)
    tabla["porcentaje_cubierto"] = tabla["porcentaje_cubierto"].round(1)
    return gpd.GeoDataFrame(tabla[[clave, *columnas, "porcentaje_cubierto", "geometry"]],
                            geometry="geometry", crs=EPSG_GUARDAR).reset_index(drop=True)


def mapa_cobertura(servicio: Literal["upc", "hospitales", "colegios"] = "upc", minutos: int = 15,
                   modo: Literal["a_pie", "auto"] = "a_pie", cantidad: int = 15) -> folium.Map:
    """Mapa de cobertura: área cubierta, zonas desatendidas y los puntos del servicio.

    Ejemplo:
        >>> mapa_cobertura("hospitales", 10)  # doctest: +SKIP
    """
    resultado = cobertura(servicio, minutos, modo)
    desatendidas = zonas_desatendidas(servicio, minutos, modo, cantidad)
    area = gpd.GeoDataFrame({"zona": [f"A {minutos} min {modo.replace('_', ' ')} de {servicio}"]},
                            geometry=[resultado["poligono"]], crs=EPSG_GUARDAR)
    mapa = area.explore(color="#2c5d8a", style_kwds={"fillOpacity": 0.25, "weight": 0},
                        tiles="OpenStreetMap", name="Área cubierta", tooltip=False)
    desatendidas.explore(m=mapa, column="poblacion_sin_cobertura", cmap="Reds",
                         name="Zonas desatendidas", legend=True,
                         legend_kwds={"caption": "Personas sin cobertura (INEC 2022)"},
                         tooltip=["codigo_zona", "poblacion", "poblacion_sin_cobertura",
                                  "porcentaje_cubierto"])
    lugares = go.cargar_osm(servicio)
    lugares[lugares.within(_poligono_zona())].explore(
        m=mapa, color="black", marker_kwds={"radius": 3}, name=servicio, tooltip=["nombre"])
    folium.LayerControl().add_to(mapa)
    return mapa


# ---------------------------------------------------------------------------
# Taller: ¿dónde pondría la próxima UPC?
# ---------------------------------------------------------------------------

#: Personas nuevas que debe cubrir una propuesta para dar ✔.
UMBRAL_PROPUESTA = 10_000

#: Preguntas del taller (con revisión ✔/✘/pendiente, sin revelar el valor).
PREGUNTAS_TALLER = {
    "taller_1": "¿Cuántas personas viven a 15 minutos caminando de una UPC en Quito urbano?",
    "taller_2": "¿Qué porcentaje de la población vive a 15 minutos caminando de un hospital?",
    "taller_3": "¿Cuál es el código de la zona censal con más población sin UPC a 15 minutos a pie?",
    "taller_4": "Entre la Plaza Grande (-0.2203, -78.5126) y el parque La Carolina (-0.1807, "
                "-78.4678), ¿cuántas veces más larga es la ruta a pie que la línea recta?",
}
_TOLERANCIA_TALLER = {"taller_1": 1_000, "taller_2": 0.5, "taller_4": 0.05}
PLAZA_GRANDE = "-0.2203, -78.5126"
PARQUE_LA_CAROLINA = "-0.1807, -78.4678"


@functools.lru_cache(maxsize=1)
def _respuestas_taller() -> dict:
    upc = cobertura("upc", 15, "a_pie")
    return {
        "taller_1": upc["poblacion_cubierta"],
        "taller_2": cobertura("hospitales", 15, "a_pie")["porcentaje"],
        "taller_3": str(zonas_desatendidas("upc", 15, "a_pie", 1)["codigo_zona"].iloc[0]),
        "taller_4": float(ruta_mas_corta(PLAZA_GRANDE, PARQUE_LA_CAROLINA)["cociente"].iloc[0]),
    }


def revisar(ejercicio: str, respuesta) -> bool | None:
    """Revisa una respuesta del taller: ✔, ✘ o "pendiente", sin revelar el valor.

    Ejemplo:
        >>> revisar("taller_1", None)  # doctest: +SKIP
    """
    return go._revisar_con(PREGUNTAS_TALLER, _respuestas_taller, _TOLERANCIA_TALLER,
                           ejercicio, respuesta)


def revisar_propuesta(punto, servicio: Literal["upc", "hospitales", "colegios"] = "upc",
                      minutos: int = 15, modo: Literal["a_pie", "auto"] = "a_pie") -> bool | None:
    """Taller: ¿cuánta gente **nueva** cubriría un punto de servicio más en ese lugar?

    Calcula la zona alcanzable desde el punto propuesto y cuenta la población que hoy no está
    cubierta y pasaría a estarlo. Da ✔ si son al menos ``UMBRAL_PROPUESTA`` personas.

    Parámetros:
        punto: coordenadas, nombre o dirección (``None`` o ``...`` = pendiente).
        servicio, minutos, modo: como en ``cobertura``.

    Devuelve:
        True (✔), False (✘) o None (pendiente).

    Ejemplo:
        >>> revisar_propuesta("-0.3, -78.55")  # doctest: +SKIP
    """
    if punto is None or punto is Ellipsis or str(punto).strip() in ("", "..."):
        print("⏳ propuesta: pendiente. Escriba las coordenadas de su nueva UPC.")
        return None
    cobertura(servicio, minutos, modo)                       # valida y calcula lo actual
    _, _, sectores, ya_cubierto = _calcular_cobertura(servicio, int(minutos), modo)
    red = cargar_red(modo)
    lat, lon, nombre = ubicar(punto)
    origen, _ = _esquina(red, lat, lon)
    tiempos = nx.single_source_dijkstra_path_length(red, origen, cutoff=int(minutos),
                                                    weight="minutos")
    puntos, sector = _rejilla()
    nuevos = _cubiertos(red, set(tiempos), puntos) & ~ya_cubierto
    fraccion_nueva = _fraccion_por_sector(nuevos, sector, len(sectores))
    ganancia = float((sectores["poblacion"] * fraccion_nueva).sum())
    singular = {"upc": "Una UPC", "hospitales": "Un hospital", "colegios": "Un colegio"}[servicio]
    print(f"{singular} en {nombre} cubriría ≈ {_miles(ganancia)} personas que hoy viven a "
          f"más de {minutos} min {modo.replace('_', ' ')}.")
    if ganancia >= UMBRAL_PROPUESTA:
        print(f"✔ propuesta: supera las {_miles(UMBRAL_PROPUESTA)} personas nuevas.")
        return True
    print(f"✘ propuesta: todavía no llega a {_miles(UMBRAL_PROPUESTA)} personas nuevas. Busque en "
          "las zonas desatendidas.")
    return False


__all__ = [
    "MODOS", "PARQUE_LA_CAROLINA", "PLAZA_GRANDE", "PREGUNTAS_TALLER", "SERVICIOS",
    "UMBRAL_PROPUESTA", "ZONA", "cargar_poblacion_sectores", "cargar_red", "cobertura",
    "comparar_con_google", "comparar_metodos_isocrona", "isocrona", "mapa_cobertura",
    "resumen_red", "revisar", "revisar_propuesta", "ruta_mas_corta", "ubicar",
    "zonas_desatendidas",
]
