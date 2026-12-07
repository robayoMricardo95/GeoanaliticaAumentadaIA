"""Obtiene la altura del terreno en una malla de puntos (o en puntos propios), sin raster.

Es una **herramienta reutilizable**: arma una malla regular cada ``--paso`` km dentro de
Ecuador continental o de cualquier provincia, cantón o parroquia, o usa un CSV de puntos, y
pide la altura de cada punto a un servicio abierto y sin clave. Guarda una tabla de puntos con su
altura, más su ``fuente.md``. Nunca baja ni guarda una imagen (regla 10 del curso).

Servicios (elegir con ``--servicio``):
- ``opentopodata`` (por defecto): https://www.opentopodata.org/ · conjunto SRTM de 90 m (NASA,
  dominio público). 100 puntos por consulta, una consulta por segundo, 1 000 por día.
- ``open-meteo``: https://open-meteo.com/en/docs/elevation-api · Copernicus DEM de 90 m (ESA,
  licencia abierta de Copernicus). Comparte la cuota con los demás servicios de Open-Meteo.

Uso (desde la carpeta del curso):

    python scripts/descargar_elevacion.py                         # Ecuador continental cada 10 km (≈ 40 s)
    python scripts/descargar_elevacion.py --zona 1701 --paso 1    # Quito cada 1 km
    python scripts/descargar_elevacion.py --puntos mis_puntos.csv --salida otra_carpeta
    python scripts/descargar_elevacion.py --help

Lo que produce:

    datos/publicos/Elevacion/malla_<zona>_<paso>km.csv   (latitud, longitud, altura)
    datos/publicos/Elevacion/fuente.md

Luego se lee con ``geoia.geoestadistica.cargar_malla()``.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from geoia import DATOS_PUBLICOS
from geoia.introduccion import cargar_limites

AGENTE = {"User-Agent": "GeoIA-curso/1.0"}
CARPETA = DATOS_PUBLICOS / "Elevacion"
SERVICIOS = {
    "opentopodata": ("https://api.opentopodata.org/v1/srtm90m?locations=",
                     "OpenTopoData, SRTM de 90 m (NASA, dominio público)",
                     "https://www.opentopodata.org/datasets/srtm/"),
    "open-meteo": ("https://api.open-meteo.com/v1/elevation?",
                   "Open-Meteo, Copernicus DEM GLO-90 (ESA, licencia abierta de Copernicus)",
                   "https://open-meteo.com/en/docs/elevation-api"),
}
LOTE = 100


def malla(zona: str | None, paso_km: float) -> pd.DataFrame:
    """Puntos regulares cada ``paso_km`` dentro de la zona (EPSG:32717 → EPSG:4326)."""
    provincias = cargar_limites("provincias")
    if zona is None:
        area = provincias[provincias["codigo_provincia"] != "20"]
    else:
        niveles = {2: ("provincias", "codigo_provincia"), 4: ("cantones", "codigo_canton"),
                   6: ("parroquias", "codigo_parroquia")}
        if len(zona) not in niveles:
            raise SystemExit("--zona debe ser un código DPA de 2, 4 o 6 dígitos.")
        nivel, columna = niveles[len(zona)]
        limites = cargar_limites(nivel)
        area = limites[limites[columna] == zona]
        if area.empty:
            raise SystemExit(f"No existe la zona {zona} en los límites del INEC.")
    poligono = area.to_crs("EPSG:32717").union_all()
    x0, y0, x1, y1 = poligono.bounds
    paso = paso_km * 1000
    # Malla alineada a múltiplos del paso: la misma zona da siempre los mismos puntos.
    xs = np.arange(np.ceil(x0 / paso) * paso, x1, paso)
    ys = np.arange(np.ceil(y0 / paso) * paso, y1, paso)
    gx, gy = np.meshgrid(xs, ys)
    puntos = gpd.GeoSeries(gpd.points_from_xy(gx.ravel(), gy.ravel()), crs="EPSG:32717")
    puntos = puntos[puntos.within(poligono)].to_crs("EPSG:4326")
    return pd.DataFrame({"latitud": puntos.y.round(5).values,
                         "longitud": puntos.x.round(5).values})


def alturas(puntos: pd.DataFrame, servicio: str) -> list[float]:
    base = SERVICIOS[servicio][0]
    resultado: list[float] = []
    for i in range(0, len(puntos), LOTE):
        lote = puntos.iloc[i:i + LOTE]
        if servicio == "opentopodata":
            url = base + "|".join(f"{a:.5f},{b:.5f}" for a, b in zip(lote.latitud, lote.longitud))
        else:
            url = (base + "latitude=" + ",".join(f"{a:.5f}" for a in lote.latitud)
                   + "&longitude=" + ",".join(f"{b:.5f}" for b in lote.longitud))
        for intento in range(5):
            try:
                pedido = urllib.request.Request(url, headers=AGENTE)
                with urllib.request.urlopen(pedido, timeout=60) as respuesta:
                    datos = json.load(respuesta)
                break
            except Exception as error:                                # noqa: BLE001
                print(f"  reintento {intento + 1} ({error})", flush=True)
                time.sleep(15 * (intento + 1))
        else:
            raise SystemExit(f"El servicio {servicio} no respondió. Pruebe con el otro servicio.")
        if servicio == "opentopodata":
            valores = [r["elevation"] for r in datos["results"]]
        else:
            valores = datos["elevation"]
        # Sin dato = mar o borde del modelo: se toma 0 m.
        resultado += [0.0 if v is None else float(v) for v in valores]
        time.sleep(1.1)
    return resultado


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Altura del terreno (servicio abierto, sin clave) en una malla de puntos de "
                    "Ecuador o en puntos propios. No baja imágenes.")
    parser.add_argument("--paso", type=float, default=10,
                        help="separación de la malla en km (por defecto 10)")
    parser.add_argument("--zona", default=None,
                        help="código DPA de provincia, cantón o parroquia (por defecto Ecuador "
                             "continental)")
    parser.add_argument("--puntos", type=Path, default=None,
                        help="CSV propio con columnas latitud y longitud (en lugar de la malla)")
    parser.add_argument("--servicio", choices=sorted(SERVICIOS), default="opentopodata",
                        help="servicio de altura (por defecto opentopodata)")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/Elevacion)")
    argumentos = parser.parse_args()
    if argumentos.paso <= 0:
        raise SystemExit("--paso debe ser mayor que 0.")

    inicio = time.perf_counter()
    if argumentos.puntos is not None:
        puntos = pd.read_csv(argumentos.puntos)[["latitud", "longitud"]]
        nombre = f"alturas_{argumentos.puntos.stem}.csv"
        descripcion = f"los puntos de `{argumentos.puntos.name}`"
    else:
        puntos = malla(argumentos.zona, argumentos.paso)
        etiqueta = argumentos.zona or "ecuador"
        nombre = f"malla_{etiqueta}_{argumentos.paso:g}km.csv"
        descripcion = (f"una malla regular cada {argumentos.paso:g} km (EPSG:32717) dentro de "
                       + ("Ecuador continental (provincias del INEC sin Galápagos)"
                          if argumentos.zona is None else f"la zona {argumentos.zona} del INEC"))
    if len(puntos) > 90_000:
        raise SystemExit(f"{len(puntos)} puntos son demasiados para el servicio: suba --paso.")
    print(f"{len(puntos)} puntos; consultando {argumentos.servicio}…", flush=True)
    puntos = puntos.copy()
    puntos["altura"] = alturas(puntos, argumentos.servicio)

    argumentos.salida.mkdir(parents=True, exist_ok=True)
    puntos.to_csv(argumentos.salida / nombre, index=False, encoding="utf-8")
    _, cita, enlace = SERVICIOS[argumentos.servicio]
    (argumentos.salida / "fuente.md").write_text(
        "# Altura del terreno en puntos\n\n"
        f"## {nombre}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/descargar_elevacion.py` "
        f"(servicio `{argumentos.servicio}`).\n"
        f"- **Fuente**: [{cita}]({enlace}); consultado sin clave.\n"
        f"- **Puntos**: {len(puntos)}: {descripcion}.\n"
        f"- **Altura**: de {puntos['altura'].min():.0f} a {puntos['altura'].max():.0f} m; los "
        "puntos sin dato (mar) quedan en 0 m.\n"
        "- **Sin raster**: solo se guardan puntos con su altura (regla 10 del curso).\n"
        "- **Volver a generar u otra zona**: `python scripts/descargar_elevacion.py --help`.\n",
        encoding="utf-8")
    print(f"✔ {argumentos.salida / nombre} · {len(puntos)} puntos · "
          f"{time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
