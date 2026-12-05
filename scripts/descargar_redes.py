"""Descarga la red de calles de OpenStreetMap de una zona y la guarda lista para el curso.

Es una **herramienta reutilizable**: sirve para Quito urbano (lo que trae el curso) y para
cualquier parroquia o cantón del Ecuador. Descarga la red **a pie** y **en auto** (o en
bicicleta) con osmnx, le calcula a cada tramo su largo en metros y su tiempo en minutos, y la
guarda en formato compacto (GeoParquet) junto a un ``fuente.md`` que dice de dónde salió.

Fuente: OpenStreetMap (© colaboradores de OpenStreetMap, licencia ODbL), mediante la API
Overpass. Necesita internet; Quito urbano tarda unos 2 minutos por red.

Uso (desde la carpeta del curso):

    python scripts/descargar_redes.py                       # Quito urbano, a pie y en auto
    python scripts/descargar_redes.py --parroquia 090150    # Guayaquil urbano
    python scripts/descargar_redes.py --canton 0101 --modos a_pie
    python scripts/descargar_redes.py --help

Lo que produce (por cada modo):

    datos/publicos/OSM/red_<modo>[_<zona>]/nodos.parquet     esquinas (x, y)
    datos/publicos/OSM/red_<modo>[_<zona>]/aristas.parquet   tramos (largo, tipo de vía, minutos)
    datos/publicos/OSM/red_<modo>[_<zona>]/fuente.md         origen, fecha, licencia y cifras

Luego se leen con ``geoia.accesibilidad.cargar_red(modo, zona="<codigo>")``.
"""

from __future__ import annotations

import argparse
import time
import warnings
from datetime import date
from pathlib import Path

import osmnx as ox

from geoia import DATOS_GENERADOS, DATOS_PUBLICOS
from geoia import introduccion as gi

warnings.filterwarnings("ignore")

#: Modos del curso → tipo de red de osmnx y velocidad fija (km/h) cuando no hay una por vía.
MODOS = {"a_pie": ("walk", 4.5), "auto": ("drive", None), "bicicleta": ("bike", 15.0)}
CARPETA_OSM = DATOS_PUBLICOS / "OSM"


def poligono_de_zona(parroquia: str | None, canton: str | None):
    """Devuelve el polígono INEC (EPSG:4326) de la parroquia o del cantón pedido."""
    if canton:
        capa = gi.cargar_limites("cantones")
        fila = capa[capa["codigo_canton"] == canton.zfill(4)]
        etiqueta = f"cantón {canton}"
    else:
        capa = gi.cargar_limites("parroquias")
        fila = capa[capa["codigo_parroquia"] == parroquia.zfill(6)]
        etiqueta = f"parroquia {parroquia}"
    if fila.empty:
        raise SystemExit(f"No existe la {etiqueta} en las capas del INEC. Revise el código DPA.")
    return fila.geometry.iloc[0], f"{etiqueta} ({fila['nombre_visible'].iloc[0]})"


def preparar_red(grafo, modo: str):
    """Agrega a cada tramo su tiempo en minutos (y velocidad en auto)."""
    _, velocidad = MODOS[modo]
    if velocidad is None:
        grafo = ox.routing.add_edge_speeds(grafo)
        grafo = ox.routing.add_edge_travel_times(grafo)
        for _, _, datos in grafo.edges(data=True):
            datos["minutos"] = datos["travel_time"] / 60
    else:
        metros_por_minuto = velocidad * 1000 / 60
        for _, _, datos in grafo.edges(data=True):
            datos["minutos"] = datos["length"] / metros_por_minuto
    return grafo


def guardar_red(grafo, carpeta: Path, modo: str, zona: str) -> dict:
    """Guarda nodos y aristas en GeoParquet (zstd) y escribe el fuente.md."""
    carpeta.mkdir(parents=True, exist_ok=True)
    nodos, aristas = ox.graph_to_gdfs(grafo)
    nodos = nodos[["x", "y", "geometry"]]
    aristas = aristas.reset_index()
    columnas = ["u", "v", "key", "length", "minutos", "highway", "geometry"]
    if "speed_kph" in aristas:
        columnas.insert(5, "speed_kph")
    aristas = aristas[columnas].copy()
    aristas["highway"] = aristas["highway"].map(lambda v: ",".join(v) if isinstance(v, list) else str(v))
    nodos.to_parquet(carpeta / "nodos.parquet", compression="zstd")
    aristas.to_parquet(carpeta / "aristas.parquet", compression="zstd")
    # Una calle de doble sentido aparece como dos tramos (ida y vuelta): se cuenta una vez.
    pares = aristas[["u", "v"]].apply(lambda f: tuple(sorted(f)), axis=1)
    km = aristas.loc[~pares.duplicated(), "length"].sum() / 1000
    cifras = {"nodos": len(nodos), "aristas": len(aristas), "km": round(km, 1),
              "mb": round(sum(f.stat().st_size for f in carpeta.glob("*.parquet")) / 1e6, 1)}
    tipo, velocidad = MODOS[modo]
    (carpeta / "fuente.md").write_text(
        f"# Red vial «{modo}» de OpenStreetMap\n\n"
        f"- **Zona**: {zona}, según los límites del INEC del curso.\n"
        f"- **Descarga**: {date.today():%Y-%m-%d}, con osmnx {ox.__version__} "
        f"(`network_type='{tipo}'`, simplificada) y `scripts/descargar_redes.py`.\n"
        f"- **Datos**: © colaboradores de OpenStreetMap, licencia "
        "[ODbL](https://www.openstreetmap.org/copyright).\n"
        f"- **Cifras**: {cifras['nodos']:,} esquinas · {cifras['aristas']:,} tramos · "
        f"≈ {cifras['km']:,} km de calle · {cifras['mb']} MB.\n"
        f"- **Tiempos**: "
        + (f"velocidad fija de {velocidad} km/h." if velocidad else
           "velocidad por tipo de vía (osmnx), **sin tráfico**: los tiempos son optimistas.")
        + "\n- **Volver a generar**: `python scripts/descargar_redes.py --help`.\n",
        encoding="utf-8")
    return cifras


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Descarga la red de calles de OpenStreetMap de una zona del Ecuador.")
    zona = parser.add_mutually_exclusive_group()
    zona.add_argument("--parroquia", default="170150", help="código DPA de 6 dígitos (por defecto "
                      "170150, Quito urbano)")
    zona.add_argument("--canton", help="código DPA de 4 dígitos (por ejemplo 0101, Cuenca)")
    parser.add_argument("--modos", nargs="+", default=["a_pie", "auto"], choices=list(MODOS))
    parser.add_argument("--salida", type=Path, default=CARPETA_OSM,
                        help="carpeta de salida (por defecto datos/publicos/OSM)")
    parser.add_argument("--cache", type=Path, default=DATOS_GENERADOS / "cache_osm",
                        help="carpeta de caché de osmnx (permite repetir sin volver a descargar)")
    argumentos = parser.parse_args()

    ox.settings.http_user_agent = "GeoIA-curso/1.0"
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(argumentos.cache)
    poligono, nombre_zona = poligono_de_zona(argumentos.parroquia, argumentos.canton)
    sufijo = "" if (argumentos.canton is None and argumentos.parroquia == "170150") else \
        f"_{argumentos.canton or argumentos.parroquia}"
    for modo in argumentos.modos:
        inicio = time.perf_counter()
        print(f"Descargando la red «{modo}» de {nombre_zona}…")
        grafo = ox.graph_from_polygon(poligono, network_type=MODOS[modo][0], simplify=True)
        grafo = preparar_red(grafo, modo)
        cifras = guardar_red(grafo, argumentos.salida / f"red_{modo}{sufijo}", modo, nombre_zona)
        print(f"  ✔ {cifras['nodos']:,} esquinas · {cifras['aristas']:,} tramos · {cifras['mb']} MB "
              f"· {time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
