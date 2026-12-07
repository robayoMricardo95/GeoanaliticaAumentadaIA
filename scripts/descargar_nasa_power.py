"""Obtiene la climatología de NASA POWER (un modelo global) en las estaciones del INAMHI.

Es una **herramienta reutilizable**: sirve para cualquier tabla de puntos con latitud y longitud
y para cualquier periodo de 1981 en adelante. Hace una consulta por punto a la API de
climatología de NASA POWER, sin clave, y guarda el valor anual medio en una tabla pequeña, más su
``fuente.md``. No baja imágenes.

Fuente: NASA POWER (Prediction Of Worldwide Energy Resources), NASA Langley Research Center;
datos abiertos. La lluvia (``PRECTOTCORR``, lluvia corregida) viene del reanálisis MERRA-2, en
celdas de unos 50 km: es un **modelo**, no una medición.

- API de climatología: https://power.larc.nasa.gov/docs/services/api/temporal/climatology/

Uso (desde la carpeta del curso):

    python scripts/descargar_nasa_power.py                       # las 312 estaciones de lluvia (≈ 3 min)
    python scripts/descargar_nasa_power.py --estaciones mis_puntos.csv --salida otra_carpeta
    python scripts/descargar_nasa_power.py --help

Por defecto requiere la normal de lluvia del INAMHI (``scripts/descargar_inamhi.py``).

Lo que produce:

    datos/publicos/NASA_POWER/lluvia_estaciones_<desde>_<hasta>.csv
        (codigo_estacion, latitud, longitud, lluvia_modelo)
    datos/publicos/NASA_POWER/fuente.md
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from geoia import DATOS_PUBLICOS

AGENTE = {"User-Agent": "GeoIA-curso/1.0"}
API = "https://power.larc.nasa.gov/api/temporal/climatology/point"
CARPETA = DATOS_PUBLICOS / "NASA_POWER"
NORMAL = DATOS_PUBLICOS / "INAMHI" / "normal_lluvia_1981_2010.csv"
DIAS_POR_ANIO = 365.25


def climatologia(latitud: float, longitud: float, parametro: str, desde: int, hasta: int) -> float:
    """Valor anual ("ANN") de la climatología en un punto. Reintenta ante errores."""
    url = (f"{API}?parameters={parametro}&community=AG&longitude={longitud:.4f}"
           f"&latitude={latitud:.4f}&start={desde}&end={hasta}&format=JSON")
    for intento in range(5):
        try:
            pedido = urllib.request.Request(url, headers=AGENTE)
            with urllib.request.urlopen(pedido, timeout=60) as respuesta:
                return float(json.load(respuesta)["properties"]["parameter"][parametro]["ANN"])
        except Exception as error:                                    # noqa: BLE001
            print(f"  reintento {intento + 1} ({error})", flush=True)
            time.sleep(10 * (intento + 1))
    raise SystemExit(f"NASA POWER no respondió para ({latitud}, {longitud}).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Climatología de NASA POWER (modelo global, sin clave) en cada punto de una "
                    "tabla; por defecto, la lluvia en las estaciones del INAMHI.")
    parser.add_argument("--estaciones", type=Path, default=NORMAL,
                        help="CSV con latitud y longitud (por defecto la normal de lluvia)")
    parser.add_argument("--desde", type=int, default=1981, help="primer año (por defecto 1981)")
    parser.add_argument("--hasta", type=int, default=2010, help="último año (por defecto 2010)")
    parser.add_argument("--parametro", default="PRECTOTCORR",
                        help="parámetro de POWER (por defecto PRECTOTCORR, lluvia en mm/día)")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/NASA_POWER)")
    argumentos = parser.parse_args()
    if not argumentos.estaciones.exists():
        raise SystemExit(f"No existe {argumentos.estaciones}. Para la normal de lluvia: "
                         "python scripts/descargar_inamhi.py --variable lluvia")

    inicio = time.perf_counter()
    puntos = pd.read_csv(argumentos.estaciones, dtype={"codigo_estacion": str})
    valores = []
    for i, fila in puntos.iterrows():
        valores.append(climatologia(fila.latitud, fila.longitud, argumentos.parametro,
                                    argumentos.desde, argumentos.hasta))
        time.sleep(0.2)
        if (i + 1) % 50 == 0:
            print(f"  {i + 1}/{len(puntos)} · {time.perf_counter() - inicio:.0f} s", flush=True)

    tabla = puntos[[c for c in ("codigo_estacion", "latitud", "longitud") if c in puntos]].copy()
    es_lluvia = argumentos.parametro.startswith("PRECTOT")
    columna = "lluvia_modelo" if es_lluvia else argumentos.parametro.lower()
    tabla[columna] = [round(v * DIAS_POR_ANIO if es_lluvia else v, 1) for v in valores]

    argumentos.salida.mkdir(parents=True, exist_ok=True)
    prefijo = "lluvia_estaciones" if es_lluvia else f"{argumentos.parametro.lower()}_puntos"
    nombre = f"{prefijo}_{argumentos.desde}_{argumentos.hasta}.csv"
    tabla.to_csv(argumentos.salida / nombre, index=False, encoding="utf-8")
    unidad = "mm/año (mm/día × 365,25)" if es_lluvia else "unidades de POWER"
    (argumentos.salida / "fuente.md").write_text(
        "# NASA POWER en puntos\n\n"
        f"## {nombre}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/descargar_nasa_power.py "
        f"--parametro {argumentos.parametro} --desde {argumentos.desde} --hasta "
        f"{argumentos.hasta}` sobre `{argumentos.estaciones.name}`.\n"
        "- **Fuente**: NASA POWER, NASA Langley Research Center "
        "([API de climatología](https://power.larc.nasa.gov/docs/services/api/temporal/climatology/)); "
        "datos abiertos, sin clave.\n"
        f"- **Variable**: `{argumentos.parametro}`, valor anual de la climatología "
        f"{argumentos.desde}–{argumentos.hasta}, en {unidad}.\n"
        f"- **Puntos**: {len(tabla)}.\n"
        "- **Qué es**: un **modelo** (reanálisis MERRA-2, celdas de unos 50 km), no una medición. "
        "Rotular \"modelo\".\n"
        "- **Volver a generar u otros puntos**: `python scripts/descargar_nasa_power.py --help`.\n",
        encoding="utf-8")
    print(f"✔ {argumentos.salida / nombre} · {len(tabla)} puntos · "
          f"{time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
