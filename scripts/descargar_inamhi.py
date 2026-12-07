"""Descarga las estaciones meteorológicas del INAMHI (datos abiertos) y calcula su normal.

Es una **herramienta reutilizable**: sirve para la lluvia o la temperatura y para cualquier
periodo publicado (1960–2019). Lista los archivos con la API del portal de datos abiertos del
Ecuador, baja el CSV a una carpeta temporal (que se borra al final) y calcula, para cada
estación, la **normal climatológica**: el promedio de los años con los 12 meses completos.
Solo guarda esa tabla por estación, más su ``fuente.md``.

Fuente: Instituto Nacional de Meteorología e Hidrología (INAMHI), en el portal de datos abiertos
del Ecuador, licencia Creative Commons Atribución (CC-BY). Una fila por estación y año, con el
código, el nombre, la longitud, la latitud y la altitud de la estación.

- Lluvia: https://www.datosabiertos.gob.ec/dataset/precipitacion-total-mensual
- Temperatura: https://www.datosabiertos.gob.ec/dataset/temperatura-media-mensual

Uso (desde la carpeta del curso):

    python scripts/descargar_inamhi.py --variable lluvia
    python scripts/descargar_inamhi.py --variable temperatura
    python scripts/descargar_inamhi.py --variable lluvia --desde 1991 --hasta 2019 --minimo-anios 15
    python scripts/descargar_inamhi.py --help

Lo que produce:

    datos/publicos/INAMHI/normal_<variable>_<desde>_<hasta>.csv
        (codigo_estacion, nombre, latitud, longitud, altitud, valor, anios, variable)
    datos/publicos/INAMHI/fuente.md   (una sección por archivo)

Luego se lee con ``geoia.geoestadistica.cargar_estaciones(variable)``.
"""

from __future__ import annotations

import argparse
import json
import tempfile
import time
import urllib.request
from datetime import date
from pathlib import Path

import geopandas as gpd
import pandas as pd

from geoia import DATOS_PUBLICOS
from geoia.introduccion import cargar_limites

AGENTE = {"User-Agent": "GeoIA-curso/1.0"}
CARPETA = DATOS_PUBLICOS / "INAMHI"
CONJUNTOS = {
    "lluvia": ("precipitacion-total-mensual", "suma", "mm al año (total anual medio)"),
    "temperatura": ("temperatura-media-mensual", "promedio", "°C (media anual)"),
}
API = "https://www.datosabiertos.gob.ec/api/3/action/package_show?id="
PAGINA = "https://www.datosabiertos.gob.ec/dataset/"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def pedir(url: str, intentos: int = 4) -> bytes:
    """Descarga una URL con agente de usuario genérico y reintentos."""
    for intento in range(intentos):
        try:
            pedido = urllib.request.Request(url, headers=AGENTE)
            with urllib.request.urlopen(pedido, timeout=300) as respuesta:
                return respuesta.read()
        except Exception as error:                                   # noqa: BLE001
            if intento == intentos - 1:
                raise SystemExit(f"No se pudo descargar {url}: {error}") from error
            time.sleep(10 * (intento + 1))
    raise AssertionError


def url_del_csv(conjunto: str) -> str:
    """Devuelve la URL del CSV del conjunto, según la API del portal."""
    recursos = json.loads(pedir(API + conjunto))["result"]["resources"]
    for recurso in recursos:
        if recurso["url"].lower().endswith(".csv"):
            return recurso["url"]
    raise SystemExit(f"El conjunto {conjunto} no tiene un CSV en el portal.")


def calcular_normal(tabla: pd.DataFrame, agregacion: str, desde: int, hasta: int,
                    minimo_anios: int) -> tuple[pd.DataFrame, dict]:
    """Normal por estación (años con 12 meses) y conteo de descartes."""
    completos = tabla[tabla[MESES].notna().all(axis=1) & tabla["anio"].between(desde, hasta)].copy()
    completos["valor"] = (completos[MESES].sum(axis=1) if agregacion == "suma"
                          else completos[MESES].mean(axis=1))
    normal = (completos.groupby("Estacion")
              .agg(nombre=("NombreEstacion", "first"), longitud=("longitud2", "first"),
                   latitud=("latitud2", "first"), altitud=("altitud", "first"),
                   valor=("valor", "mean"), anios=("valor", "size"))
              .reset_index().rename(columns={"Estacion": "codigo_estacion"}))
    descartes = {"publicadas": int(tabla["Estacion"].nunique()),
                 "pocos_anios": int((normal["anios"] < minimo_anios).sum())
                 + int(tabla["Estacion"].nunique() - len(normal))}
    normal = normal[normal["anios"] >= minimo_anios]

    puntos = gpd.GeoDataFrame(normal, geometry=gpd.points_from_xy(normal.longitud, normal.latitud),
                              crs="EPSG:4326")
    provincias = cargar_limites("provincias")
    continente = provincias[provincias["codigo_provincia"] != "20"].to_crs("EPSG:4326").union_all()
    dentro = puntos.within(continente)
    descartes["fuera_del_continente"] = int((~dentro).sum())
    normal = normal[dentro.values].sort_values("anios", ascending=False)
    repetidas = normal.duplicated(["latitud", "longitud"])
    descartes["repetidas"] = int(repetidas.sum())
    normal = normal[~repetidas].sort_values("codigo_estacion").reset_index(drop=True)
    return normal, descartes


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Descarga la lluvia o la temperatura mensual del INAMHI (datos abiertos) y "
                    "calcula la normal climatológica de cada estación de Ecuador continental.")
    parser.add_argument("--variable", choices=sorted(CONJUNTOS), default="lluvia",
                        help="lluvia (total anual) o temperatura (media anual)")
    parser.add_argument("--desde", type=int, default=1981, help="primer año (por defecto 1981)")
    parser.add_argument("--hasta", type=int, default=2010, help="último año (por defecto 2010)")
    parser.add_argument("--minimo-anios", type=int, default=10,
                        help="años completos mínimos por estación (por defecto 10)")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/INAMHI)")
    argumentos = parser.parse_args()
    if argumentos.desde > argumentos.hasta:
        raise SystemExit("--desde debe ser menor o igual que --hasta.")

    inicio = time.perf_counter()
    conjunto, agregacion, unidad = CONJUNTOS[argumentos.variable]
    url = url_del_csv(conjunto)
    with tempfile.TemporaryDirectory() as temporal:
        ruta = Path(temporal) / "inamhi.csv"
        ruta.write_bytes(pedir(url))
        tabla = pd.read_csv(ruta, sep=";", decimal=",", encoding="latin-1",
                            dtype={"Estacion": str})
    normal, descartes = calcular_normal(tabla, agregacion, argumentos.desde, argumentos.hasta,
                                        argumentos.minimo_anios)
    normal["valor"] = normal["valor"].round(2)
    # El CSV del portal trae la Ñ como "¥" (página de códigos antigua): se repara.
    normal["nombre"] = normal["nombre"].str.replace("¥", "Ñ").str.strip()
    normal["variable"] = argumentos.variable

    argumentos.salida.mkdir(parents=True, exist_ok=True)
    nombre = f"normal_{argumentos.variable}_{argumentos.desde}_{argumentos.hasta}.csv"
    normal.to_csv(argumentos.salida / nombre, index=False, encoding="utf-8")

    fuente = argumentos.salida / "fuente.md"
    secciones = {}
    if fuente.exists():
        for bloque in fuente.read_text(encoding="utf-8").split("\n## ")[1:]:
            secciones[bloque.split("\n", 1)[0].strip()] = "## " + bloque.rstrip() + "\n"
    secciones[nombre] = (
        f"## {nombre}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/descargar_inamhi.py --variable "
        f"{argumentos.variable} --desde {argumentos.desde} --hasta {argumentos.hasta} "
        f"--minimo-anios {argumentos.minimo_anios}`.\n"
        f"- **Fuente**: INAMHI, [{conjunto}]({PAGINA}{conjunto}), portal de datos abiertos del "
        "Ecuador. Licencia Creative Commons Atribución (CC-BY).\n"
        f"- **Variable**: normal {argumentos.desde}–{argumentos.hasta} en {unidad}: promedio de los "
        f"años con los 12 meses completos; solo estaciones con al menos "
        f"{argumentos.minimo_anios} de esos años.\n"
        f"- **Estaciones**: {len(normal)} en Ecuador continental (de {descartes['publicadas']} "
        f"publicadas; {descartes['pocos_anios']} con pocos años, "
        f"{descartes['fuera_del_continente']} fuera del continente o con coordenadas inválidas, "
        f"{descartes['repetidas']} repetidas en el mismo punto).\n"
        f"- **Rango**: {normal['valor'].min():.1f} a {normal['valor'].max():.1f}; mediana "
        f"{normal['valor'].median():.1f}.\n"
        "- **Cuidado**: el portal publica datos hasta 2019 y no se actualiza desde 2021; es una "
        "normal climatológica, no el clima de hoy.\n")
    fuente.write_text("# Estaciones del INAMHI · normales climatológicas\n\n"
                      + "\n".join(secciones[c] for c in sorted(secciones)), encoding="utf-8")
    print(f"✔ {argumentos.salida / nombre} · {len(normal)} estaciones · descartes {descartes} · "
          f"{time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
