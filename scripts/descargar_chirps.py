"""Obtiene la lluvia satelital CHIRPS en las estaciones del INAMHI de una zona (Quito por defecto).

Es una **herramienta reutilizable**: sirve para cualquier cantón del Ecuador y cualquier periodo
desde 1981. Para cada estación de la zona pide a la API de ClimateSERV la lluvia diaria de
CHIRPS en un cuadrado de 0,05° (una celda) alrededor del punto y la resume en milímetros por año.
No baja imágenes: solo guarda una tabla con un valor por estación, más su ``fuente.md``.

Fuente: CHIRPS 2.0 (Climate Hazards Group InfraRed Precipitation with Station data), Climate
Hazards Center, Universidad de California en Santa Bárbara; dominio público. Combina imágenes
infrarrojas de satélite con estaciones en tierra, en celdas de unos 5 km. Se consulta con la API
de ClimateSERV (NASA SERVIR), sin clave.

- CHIRPS: https://www.chc.ucsb.edu/data/chirps
- ClimateSERV: https://climateserv.servirglobal.net/

**Lento**: la API acepta como máximo unos 10 años por consulta y cada consulta tarda unos 30 s.
Las 41 estaciones de Quito (1981–2010) tardan unos 20 minutos. Es para el autor, una vez.

Uso (desde la carpeta del curso):

    python scripts/descargar_chirps.py                         # Quito (cantón 1701) y 15 km alrededor
    python scripts/descargar_chirps.py --zona 0101 --margen-km 10   # Cuenca
    python scripts/descargar_chirps.py --help

Requiere la normal de lluvia del INAMHI (``scripts/descargar_inamhi.py --variable lluvia``).

Lo que produce:

    datos/publicos/CHIRPS/lluvia_estaciones_<zona>_<desde>_<hasta>.csv
        (codigo_estacion, nombre, latitud, longitud, lluvia_satelite)
    datos/publicos/CHIRPS/fuente.md
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import geopandas as gpd
import pandas as pd

from geoia import DATOS_PUBLICOS
from geoia.introduccion import cargar_limites

AGENTE = {"User-Agent": "GeoIA-curso/1.0"}
API = "https://climateserv.servirglobal.net/api/"
CARPETA = DATOS_PUBLICOS / "CHIRPS"
NORMAL = DATOS_PUBLICOS / "INAMHI" / "normal_lluvia_1981_2010.csv"
MITAD_CELDA = 0.025          # grados: el cuadrado mide 0,05°, una celda de CHIRPS


def _json(url: str):
    pedido = urllib.request.Request(url, headers=AGENTE)
    with urllib.request.urlopen(pedido, timeout=120) as respuesta:
        return json.load(respuesta)


def lluvia_del_tramo(latitud: float, longitud: float, desde: str, hasta: str) -> float:
    """Suma de la lluvia diaria (mm) en el tramo, promedio de la celda. Reintenta 4 veces."""
    h = MITAD_CELDA
    cuadrado = {"type": "Polygon", "coordinates": [[
        [longitud - h, latitud - h], [longitud + h, latitud - h], [longitud + h, latitud + h],
        [longitud - h, latitud + h], [longitud - h, latitud - h]]]}
    consulta = {"datatype": 0, "begintime": desde, "endtime": hasta, "intervaltype": 0,
                "operationtype": 5, "geometry": json.dumps(cuadrado)}
    for intento in range(4):
        try:
            pedido = _json(API + "submitDataRequest/?" + urllib.parse.urlencode(consulta))[0]
            while True:
                progreso = _json(API + "getDataRequestProgress/?id=" + pedido)
                progreso = progreso[0] if isinstance(progreso, list) else progreso
                if progreso >= 100 or progreso < 0:
                    break
                time.sleep(3)
            if progreso >= 100:
                datos = _json(API + "getDataFromRequest/?id=" + pedido)["data"]
                return float(sum(dia["value"]["avg"] for dia in datos))
        except Exception as error:                                    # noqa: BLE001
            print(f"  reintento {intento + 1} ({error})", flush=True)
        time.sleep(15 * (intento + 1))
    raise SystemExit(f"ClimateSERV no respondió para ({latitud}, {longitud}) {desde}–{hasta}.")


def tramos(desde: int, hasta: int, largo: int = 10) -> list[tuple[str, str]]:
    """Parte el periodo en tramos de hasta ``largo`` años (fechas MM/DD/AAAA)."""
    return [(f"01/01/{inicio}", f"12/31/{min(inicio + largo - 1, hasta)}")
            for inicio in range(desde, hasta + 1, largo)]


def estaciones_de_la_zona(zona: str, margen_km: float) -> pd.DataFrame:
    if not NORMAL.exists():
        raise SystemExit("Falta la normal de lluvia: python scripts/descargar_inamhi.py "
                         "--variable lluvia")
    estaciones = pd.read_csv(NORMAL, dtype={"codigo_estacion": str})
    nivel = {2: "provincias", 4: "cantones", 6: "parroquias"}.get(len(zona))
    if nivel is None:
        raise SystemExit("--zona debe ser un código DPA de 2, 4 o 6 dígitos (por ejemplo 1701).")
    limites = cargar_limites(nivel)
    columna = {"provincias": "codigo_provincia", "cantones": "codigo_canton",
               "parroquias": "codigo_parroquia"}[nivel]
    poligono = limites[limites[columna] == zona]
    if poligono.empty:
        raise SystemExit(f"No existe la zona {zona} en los límites del INEC.")
    area = poligono.to_crs("EPSG:32717").buffer(margen_km * 1000).union_all()
    puntos = gpd.GeoSeries(gpd.points_from_xy(estaciones.longitud, estaciones.latitud),
                           crs="EPSG:4326").to_crs("EPSG:32717")
    return estaciones[puntos.within(area).values].reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lluvia satelital CHIRPS (ClimateSERV, sin clave) en las estaciones del INAMHI "
                    "de una zona, para compararla con lo medido.")
    parser.add_argument("--zona", default="1701",
                        help="código DPA de provincia, cantón o parroquia (por defecto 1701, Quito)")
    parser.add_argument("--margen-km", type=float, default=15,
                        help="kilómetros alrededor de la zona (por defecto 15)")
    parser.add_argument("--desde", type=int, default=1981, help="primer año (desde 1981)")
    parser.add_argument("--hasta", type=int, default=2010, help="último año (por defecto 2010)")
    parser.add_argument("--simultaneas", type=int, default=4,
                        help="consultas a la vez (por defecto 4; no abuse del servicio)")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/CHIRPS)")
    argumentos = parser.parse_args()
    if argumentos.desde < 1981 or argumentos.desde > argumentos.hasta:
        raise SystemExit("El periodo debe empezar en 1981 o después y --desde ≤ --hasta.")

    inicio = time.perf_counter()
    estaciones = estaciones_de_la_zona(argumentos.zona, argumentos.margen_km)
    partes = tramos(argumentos.desde, argumentos.hasta)
    anios = argumentos.hasta - argumentos.desde + 1
    print(f"{len(estaciones)} estaciones × {len(partes)} tramos de hasta 10 años.", flush=True)
    tareas = [(i, a, b) for i in range(len(estaciones)) for a, b in partes]

    def resolver(tarea):
        i, a, b = tarea
        return i, lluvia_del_tramo(estaciones.latitud[i], estaciones.longitud[i], a, b)

    sumas: dict[int, float] = {}
    with ThreadPoolExecutor(max(1, min(argumentos.simultaneas, 8))) as grupo:
        for hechas, (i, valor) in enumerate(grupo.map(resolver, tareas), start=1):
            sumas[i] = sumas.get(i, 0.0) + valor
            if hechas % 10 == 0:
                print(f"  {hechas}/{len(tareas)} consultas · {time.perf_counter() - inicio:.0f} s",
                      flush=True)

    tabla = estaciones[["codigo_estacion", "nombre", "latitud", "longitud"]].copy()
    tabla["lluvia_satelite"] = [round(sumas[i] / anios, 1) for i in range(len(tabla))]
    argumentos.salida.mkdir(parents=True, exist_ok=True)
    nombre = f"lluvia_estaciones_{argumentos.zona}_{argumentos.desde}_{argumentos.hasta}.csv"
    tabla.to_csv(argumentos.salida / nombre, index=False, encoding="utf-8")
    (argumentos.salida / "fuente.md").write_text(
        "# Lluvia satelital CHIRPS en estaciones del INAMHI\n\n"
        f"## {nombre}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/descargar_chirps.py --zona "
        f"{argumentos.zona} --margen-km {argumentos.margen_km:g} --desde {argumentos.desde} "
        f"--hasta {argumentos.hasta}`.\n"
        "- **Fuente**: CHIRPS 2.0, Climate Hazards Center, Universidad de California en Santa "
        "Bárbara ([chc.ucsb.edu/data/chirps](https://www.chc.ucsb.edu/data/chirps)); dominio "
        "público. Consultado con la API de [ClimateSERV](https://climateserv.servirglobal.net/) "
        "(NASA SERVIR), sin clave.\n"
        f"- **Variable**: lluvia media anual {argumentos.desde}–{argumentos.hasta} (mm/año): suma de "
        "la lluvia diaria promedio de la celda de 0,05° (unos 5 km) que rodea cada estación, "
        "dividida para el número de años.\n"
        f"- **Estaciones**: {len(tabla)} de la normal del INAMHI dentro de la zona "
        f"{argumentos.zona} y {argumentos.margen_km:g} km alrededor.\n"
        "- **Qué es**: una estimación satelital corregida con estaciones (rotular \"satélite\"), no "
        "una medición. Suaviza los microclimas de montaña.\n"
        "- **Volver a generar u otra zona**: `python scripts/descargar_chirps.py --help` (lento: "
        "unos 30 s por tramo de 10 años y estación).\n", encoding="utf-8")
    print(f"✔ {argumentos.salida / nombre} · {len(tabla)} estaciones · "
          f"{time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
