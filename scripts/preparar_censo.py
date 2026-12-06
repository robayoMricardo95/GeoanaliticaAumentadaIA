"""Prepara la población del Censo 2022 del INEC por sector censal, con sus polígonos.

Es una **herramienta reutilizable**: sirve para Quito urbano (lo que trae el curso) y para
cualquier zona del Ecuador, indicando el comienzo de su código DPA:

    170150   Quito urbano (parroquia)        0901    Guayaquil (cantón)
    17       toda Pichincha (provincia)      010150  Cuenca urbano (parroquia)

Pasos:
1. Descarga la base del Censo 2022 **a nivel de sector** del INEC (≈ 595 MB, a una carpeta
   temporal que se borra al final; con ``--zip`` se usa una ya descargada).
2. Suma, por sector, las personas de cada vivienda (``TOTPER`` de la tabla Vivienda). Es lo mismo
   que contar las personas de la tabla Población (4,4 GB), pero mucho más rápido.
3. Descarga los polígonos de los sectores de esa zona del servicio de mapas de la cartografía
   censal 2022 (capa 7, "Sector censal").
4. Los une por el código de sector (12 dígitos, texto) y guarda un GeoPackage pequeño con
   ``codigo_sector``, ``codigo_zona``, ``poblacion`` y ``origen``, más su ``fuente.md``.

Solo se guarda la población **total por sector**: ningún dato de personas (regla 8).

Fuentes (INEC):
- Bases: https://www.censoecuador.gob.ec/data-censo-ecuador/
- Base por sector (CSV):
  https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECT_CSV.zip
- Guía de variables: https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf
- Cartografía censal 2022 (capa 7):
  https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/MapServer/7

Con ``--nivel parroquia`` suma la población por **parroquia** (6 dígitos) para todo el país
(o para el prefijo que se indique), sin polígonos: se unen después con los límites del INEC del
curso. Lo usa el módulo 07.

Uso (desde la carpeta del curso):

    python scripts/preparar_censo.py                    # Quito urbano (170150), por sector
    python scripts/preparar_censo.py --codigo 0901      # Guayaquil, por sector
    python scripts/preparar_censo.py --zip BDD_CPV2022_SECT_CSV.zip --codigo 0101
    python scripts/preparar_censo.py --nivel parroquia  # todo el país, por parroquia
    python scripts/preparar_censo.py --help

Lo que produce:

    datos/publicos/INEC_Censo2022/sectores_<codigo>.gpkg      (--nivel sector)
    datos/publicos/INEC_Censo2022/fuente_<codigo>.md
    datos/publicos/INEC_Censo2022/poblacion_parroquias[_<codigo>].csv   (--nivel parroquia)
    datos/publicos/INEC_Censo2022/fuente_parroquias[_<codigo>].md

Luego se leen con ``geoia.accesibilidad.cargar_poblacion_sectores(codigo)`` y
``geoia.estadistica.cargar_poblacion_parroquias()``.
"""

from __future__ import annotations

import argparse
import json
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import geopandas as gpd
import pandas as pd

from geoia import DATOS_PUBLICOS

URL_BASE = ("https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/"
            "BDD_CPV2022_SECT_CSV.zip")
URL_SECTORES = ("https://idgn.ecuadorencifras.gob.ec/server/rest/services/"
                "Cartografia_Censal_WMS_2022/MapServer/7/query")
TABLA_VIVIENDA = "1.2 BDD_CPV_2022_SECTOR_CSV/CPV_2022_Vivienda_Sector.csv"
CODIGOS = ["I01", "I02", "I03", "I04", "I05"]   # provincia, cantón, parroquia, zona, sector
AGENTE = {"User-Agent": "GeoIA-curso/1.0"}
CARPETA = DATOS_PUBLICOS / "INEC_Censo2022"


def descargar_base(destino: Path) -> Path:
    """Descarga la base del censo por sector (≈ 595 MB) mostrando el avance."""
    print(f"Descargando la base del Censo 2022 por sector (≈ 595 MB) a {destino}…")
    pedido = urllib.request.Request(URL_BASE, headers=AGENTE)
    with urllib.request.urlopen(pedido, timeout=300) as respuesta, open(destino, "wb") as archivo:
        total = int(respuesta.headers.get("Content-Length", 0))
        bajado = 0
        while bloque := respuesta.read(8 * 1024 * 1024):
            archivo.write(bloque)
            bajado += len(bloque)
            if total:
                print(f"\r  {100 * bajado / total:5.1f} %", end="", flush=True)
    print()
    return destino


def poblacion_por_sector(zip_base: Path, codigo: str) -> pd.Series:
    """Suma las personas de cada vivienda por sector, solo para la zona pedida."""
    with zipfile.ZipFile(zip_base) as base, base.open(TABLA_VIVIENDA) as tabla:
        partes = []
        for bloque in pd.read_csv(tabla, sep=";", usecols=[*CODIGOS, "TOTPER"], dtype=str,
                                  chunksize=2_000_000):
            sector = (bloque["I01"] + bloque["I02"] + bloque["I03"] + bloque["I04"]
                      + bloque["I05"])            # 12 dígitos; sumar columnas es lo rápido
            elegidos = bloque[sector.str.startswith(codigo)]
            if not elegidos.empty:
                partes.append(pd.DataFrame({
                    "codigo_sector": sector[elegidos.index],
                    "poblacion": pd.to_numeric(elegidos["TOTPER"], errors="coerce").fillna(0)}))
    if not partes:
        raise SystemExit(f"El código '{codigo}' no tiene sectores en el censo. Revise el código DPA.")
    return pd.concat(partes).groupby("codigo_sector")["poblacion"].sum().astype(int)


def poblacion_por_parroquia(zip_base: Path, codigo: str = "") -> pd.Series:
    """Suma las personas de cada vivienda por parroquia (provincia + cantón + parroquia)."""
    with zipfile.ZipFile(zip_base) as base, base.open(TABLA_VIVIENDA) as tabla:
        partes = []
        for bloque in pd.read_csv(tabla, sep=";", usecols=[*CODIGOS[:3], "TOTPER"], dtype=str,
                                  chunksize=2_000_000):
            parroquia = bloque["I01"] + bloque["I02"] + bloque["I03"]
            elegidos = parroquia.str.startswith(codigo) if codigo else parroquia.notna()
            partes.append(pd.DataFrame({
                "codigo_parroquia": parroquia[elegidos],
                "poblacion": pd.to_numeric(bloque.loc[elegidos, "TOTPER"],
                                           errors="coerce").fillna(0)}))
    poblacion = pd.concat(partes).groupby("codigo_parroquia")["poblacion"].sum().astype(int)
    if poblacion.empty:
        raise SystemExit(f"El código '{codigo}' no tiene parroquias en el censo. Revise el código DPA.")
    return poblacion


def guardar_parroquias(poblacion: pd.Series, salida: Path, codigo: str) -> Path:
    """Guarda el CSV por parroquia y su fuente.md."""
    sufijo = f"_{codigo}" if codigo else ""
    destino = salida / f"poblacion_parroquias{sufijo}.csv"
    tabla = poblacion.rename("poblacion").reset_index()
    tabla["origen"] = "INEC, Censo 2022"
    tabla.to_csv(destino, index=False, encoding="utf-8")
    (salida / f"fuente_parroquias{sufijo}.md").write_text(
        f"# Población del Censo 2022 por parroquia{' · código ' + codigo if codigo else ' · todo el país'}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/preparar_censo.py --nivel parroquia"
        f"{' --codigo ' + codigo if codigo else ''}`.\n"
        "- **Población**: suma de `TOTPER` (personas por vivienda) de la tabla Vivienda de la "
        f"[base del Censo 2022 por sector]({URL_BASE}) del INEC, por provincia + cantón + "
        "parroquia (`I01 + I02 + I03`, 6 dígitos, texto).\n"
        "- **Página de origen**: [Data – Censo Ecuador](https://www.censoecuador.gob.ec/data-censo-ecuador/)"
        " · [Guía de variables](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/"
        "5.GUIA_BASE_CPV_2022_v6.pdf).\n"
        f"- **Cifras**: {len(tabla):,} parroquias · {int(tabla['poblacion'].sum()):,} habitantes.\n"
        "- **Polígonos**: no se incluyen; se unen por código con los límites del INEC del curso. "
        "Las parroquias creadas después de 2012 no tienen polígono allí y se informan como "
        "\"sin unir\".\n"
        "- **Privacidad**: solo población total por parroquia; ningún dato de personas (regla 8).\n"
        "- **Volver a generar u otra zona**: `python scripts/preparar_censo.py --help`.\n",
        encoding="utf-8")
    return destino


def poligonos_de_sectores(codigo: str) -> gpd.GeoDataFrame:
    """Descarga los polígonos de los sectores cuyo código empieza con ``codigo`` (2 000 por vez)."""
    partes, desde = [], 0
    while True:
        consulta = urllib.parse.urlencode({
            "where": f"sec LIKE '{codigo}%'", "outFields": "sec", "outSR": 4326, "f": "geojson",
            "resultOffset": desde, "resultRecordCount": 2000, "orderByFields": "OBJECTID"})
        pedido = urllib.request.Request(f"{URL_SECTORES}?{consulta}", headers=AGENTE)
        with urllib.request.urlopen(pedido, timeout=180) as respuesta:
            datos = json.load(respuesta)
        lote = gpd.GeoDataFrame.from_features(datos.get("features", []), crs=4326)
        partes.append(lote)
        print(f"  polígonos: {desde + len(lote):,}")
        if len(lote) < 2000:
            break
        desde += 2000
    capa = pd.concat(partes, ignore_index=True).rename(columns={"sec": "codigo_sector"})
    capa["geometry"] = capa.geometry.make_valid()
    return gpd.GeoDataFrame(capa, geometry="geometry", crs=4326)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepara la población del Censo 2022 (INEC) por sector censal (con polígonos) "
        "o por parroquia.")
    parser.add_argument("--nivel", choices=["sector", "parroquia"], default="sector",
                        help="'sector' (con polígonos, por defecto) o 'parroquia' (tabla para "
                        "todo el país o el prefijo de --codigo)")
    parser.add_argument("--codigo", default=None,
                        help="comienzo del código DPA (por sector, por defecto 170150, Quito "
                        "urbano; por parroquia, por defecto todo el país)")
    parser.add_argument("--zip", type=Path, help="base del censo por sector ya descargada "
                        "(BDD_CPV2022_SECT_CSV.zip); si no se da, se descarga a una carpeta temporal")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/INEC_Censo2022)")
    argumentos = parser.parse_args()
    por_defecto = "170150" if argumentos.nivel == "sector" else ""
    codigo = (argumentos.codigo if argumentos.codigo is not None else por_defecto).strip()
    if (codigo or argumentos.nivel == "sector") and (not codigo.isdigit() or len(codigo) > 12):
        raise SystemExit("El código debe ser solo dígitos (por ejemplo 170150, 0901 o 17).")

    inicio = time.perf_counter()
    if argumentos.nivel == "parroquia":
        with tempfile.TemporaryDirectory() as temporal:
            zip_base = argumentos.zip or descargar_base(Path(temporal) / "base_sector.zip")
            print("Sumando la población por parroquia…")
            poblacion = poblacion_por_parroquia(zip_base, codigo)
        argumentos.salida.mkdir(parents=True, exist_ok=True)
        destino = guardar_parroquias(poblacion, argumentos.salida, codigo)
        print(f"✔ {destino} · {len(poblacion):,} parroquias · {poblacion.sum():,} habitantes · "
              f"{time.perf_counter() - inicio:.0f} s")
        return
    with tempfile.TemporaryDirectory() as temporal:
        zip_base = argumentos.zip or descargar_base(Path(temporal) / "base_sector.zip")
        print("Sumando la población por sector…")
        poblacion = poblacion_por_sector(zip_base, codigo)
    print(f"  {len(poblacion):,} sectores · {poblacion.sum():,} habitantes")
    print("Descargando los polígonos de la cartografía censal 2022…")
    sectores = poligonos_de_sectores(codigo)
    unidos = sectores.merge(poblacion.rename("poblacion").reset_index(), on="codigo_sector",
                            how="left")
    unidos["poblacion"] = unidos["poblacion"].fillna(0).astype(int)
    unidos["codigo_zona"] = unidos["codigo_sector"].str[:9]
    unidos["origen"] = "INEC, Censo 2022"
    sin_poligono = poblacion[~poblacion.index.isin(sectores["codigo_sector"])]
    argumentos.salida.mkdir(parents=True, exist_ok=True)
    destino = argumentos.salida / f"sectores_{codigo}.gpkg"
    unidos[["codigo_sector", "codigo_zona", "poblacion", "origen", "geometry"]].to_file(
        destino, driver="GPKG")
    (argumentos.salida / f"fuente_{codigo}.md").write_text(
        f"# Población del Censo 2022 por sector censal · código {codigo}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/preparar_censo.py --codigo {codigo}`.\n"
        "- **Población**: suma de `TOTPER` (personas por vivienda) de la tabla Vivienda de la "
        "[base del Censo 2022 por sector]"
        f"({URL_BASE}) del INEC. Coincide con el conteo de personas de la tabla Población.\n"
        "- **Polígonos**: capa 7 \"Sector censal\" del [servicio de cartografía censal 2022]"
        "(https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/"
        "MapServer/7) del INEC.\n"
        "- **Página de origen**: [Data – Censo Ecuador](https://www.censoecuador.gob.ec/data-censo-ecuador/)"
        " · [Guía de variables](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/"
        "5.GUIA_BASE_CPV_2022_v6.pdf).\n"
        f"- **Cifras**: {len(sectores):,} sectores con polígono · {poblacion.sum():,} habitantes · "
        f"{len(sin_poligono)} sectores ({int(sin_poligono.sum()):,} personas) sin polígono en la "
        "cartografía; se cuentan en el total como \"sin ubicar\".\n"
        "- **Privacidad**: solo población total por sector; ningún dato de personas (regla 8).\n"
        "- **Volver a generar u otra zona**: `python scripts/preparar_censo.py --help`.\n",
        encoding="utf-8")
    print(f"✔ {destino} ({destino.stat().st_size / 1e6:.1f} MB) · "
          f"{time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
