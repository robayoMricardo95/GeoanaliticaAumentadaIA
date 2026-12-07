"""Descarga las ventas de licor por tienda del estado de Iowa (datos abiertos) y las ubica en el mapa.

Es una **herramienta reutilizable** para el caso de negocio del módulo 09 ("¿qué tienda vende
más y por qué?"). Sirve para cualquier año publicado desde 2025, con el formato nuevo del Iowa
Data Hub. Hace cuatro pasos:

1. Baja el archivo del año (un ZIP con varios CSV, unos 650 MB) a una carpeta temporal, que se
   borra al final.
2. Suma las ventas del año **por tienda**: dólares, litros y líneas de factura.
3. Ubica cada tienda con Nominatim (OpenStreetMap), igual que en el módulo 03: primero por la
   dirección y, si no la encuentra, por el código postal. Hace una consulta por segundo, con un
   agente de usuario genérico. Es **reanudable**: si se corta, al volver a correrlo sigue donde
   iba.
4. Baja la población por condado del Censo de EE. UU.

Solo guarda el resumen por tienda (unas 2 200 filas) y la población por condado, más su
``fuente.md``. La base no trae datos de personas.

Fuentes:
- Iowa Department of Revenue, Alcoholic Beverages Division, "Iowa Liquor Sales", Iowa Data Hub
  (https://data.iowa.gov), licencia Creative Commons Atribución 4.0 (CC BY 4.0).
- U.S. Census Bureau, estimaciones de población por condado 2020-2024 (dominio público).
- Ubicaciones: © colaboradores de OpenStreetMap (ODbL), vía Nominatim.

Uso (desde la carpeta del curso):

    python scripts/descargar_iowa.py                       # 2025 (≈ 1 min + ≈ 45 min de geocodificación)
    python scripts/descargar_iowa.py --anio 2026
    python scripts/descargar_iowa.py --sin-geocodificar    # solo el resumen por tienda
    python scripts/descargar_iowa.py --help

Lo que produce:

    datos/publicos/Iowa/ventas_tiendas_<anio>.csv
    datos/publicos/Iowa/poblacion_condados.csv
    datos/publicos/Iowa/fuente.md

Luego se lee con ``geoia.modelos.cargar_tiendas_iowa()``.
"""

from __future__ import annotations

import argparse
import io
import re
import tempfile
import time
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

from geoia import DATOS_PUBLICOS

AGENTE = "GeoIA-curso/1.0"
CARPETA = DATOS_PUBLICOS / "Iowa"
#: Identificador de cada año en el Iowa Data Hub (data.iowa.gov/catalog/dataset/<id>).
CONJUNTOS = {2025: 1262, 2026: 1263}
API = "https://idh-be.iowa.gov/api/v1/datasets/{id}/rows.csv"
CENSO = ("https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/"
         "co-est2024-alldata.csv")
COLUMNAS = {"store_no": "numero_tienda", "store_name": "nombre", "store_address": "direccion",
            "store_city": "ciudad", "store_zip_code": "codigo_postal", "county_name": "condado",
            "county_fips_code": "fips"}


def descargar(url: str, destino: Path) -> Path:
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(pedido, timeout=900) as respuesta, open(destino, "wb") as archivo:
        while bloque := respuesta.read(8 * 1024 * 1024):
            archivo.write(bloque)
    return destino


def resumir(zip_ventas: Path) -> tuple[pd.DataFrame, int]:
    """Suma las ventas por tienda, leyendo los CSV del ZIP por bloques."""
    partes, filas = [], 0
    with zipfile.ZipFile(zip_ventas) as comprimido:
        for nombre in comprimido.namelist():
            with comprimido.open(nombre) as archivo:
                for bloque in pd.read_csv(archivo, dtype=str, chunksize=500_000,
                                          usecols=[*COLUMNAS, "sales_dollars", "sales_liters"]):
                    filas += len(bloque)
                    bloque = bloque.rename(columns=COLUMNAS)
                    bloque["ventas_usd"] = pd.to_numeric(bloque.pop("sales_dollars"), errors="coerce")
                    bloque["litros"] = pd.to_numeric(bloque.pop("sales_liters"), errors="coerce")
                    bloque["lineas"] = 1
                    descriptivas = [c for c in COLUMNAS.values() if c != "numero_tienda"]
                    partes.append(bloque.groupby("numero_tienda").agg(
                        **{c: (c, "last") for c in descriptivas},
                        ventas_usd=("ventas_usd", "sum"), litros=("litros", "sum"),
                        lineas=("lineas", "sum")))
    juntas = pd.concat(partes)
    texto = [c for c in COLUMNAS.values() if c != "numero_tienda"]
    tiendas = juntas.groupby(level=0).agg({**{c: "last" for c in texto}, "ventas_usd": "sum",
                                           "litros": "sum", "lineas": "sum"}).reset_index()
    for columna in texto:
        tiendas[columna] = tiendas[columna].str.strip().str.replace(r"\s+", " ", regex=True)
    tiendas["codigo_postal"] = tiendas["codigo_postal"].str[:5]
    tiendas["fips"] = tiendas["fips"].str.zfill(5)
    tiendas[["ventas_usd", "litros"]] = tiendas[["ventas_usd", "litros"]].round(2)
    return tiendas.sort_values("numero_tienda").reset_index(drop=True), filas


def limpiar_direccion(direccion: object) -> str | None:
    """Quita el local o la suite ("STE 140", "SUITE D3", "UNIT 3265") y expande abreviaturas."""
    if not isinstance(direccion, str) or not direccion.strip():
        return None
    texto = re.sub(r"\b(STE|SUITE|UNIT|APT|#)\.?\s*[\w-]+$", "", direccion.upper()).strip(" ,.")
    texto = re.sub(r"\bHWY\.?\b", "HIGHWAY", texto)
    return re.sub(r"\.", "", texto)


def _consultas(fila) -> list[tuple[object, str]]:
    """De la más precisa a la más gruesa: dirección limpia, código postal y ciudad."""
    consultas = []
    direccion = limpiar_direccion(fila.direccion)
    if direccion:
        consultas.append((f"{direccion}, {fila.ciudad}, Iowa {fila.codigo_postal}, USA",
                          "direccion"))
    if isinstance(fila.codigo_postal, str):
        consultas.append(({"postalcode": fila.codigo_postal, "country": "USA"}, "codigo_postal"))
    if isinstance(fila.ciudad, str):
        consultas.append(({"city": fila.ciudad, "state": "Iowa", "country": "USA"}, "ciudad"))
    return consultas


def geocodificar(tiendas: pd.DataFrame, avance: Path) -> pd.DataFrame:
    """Ubica cada tienda con Nominatim (1 consulta por segundo). Reanudable con ``avance``:
    al volver a correr, sigue donde iba y reintenta las que quedaron sin ubicar."""
    from geopy.geocoders import Nominatim

    geocodificador = Nominatim(user_agent=AGENTE, timeout=30)
    hechos = (pd.read_csv(avance, dtype=str).drop_duplicates("numero_tienda", keep="last")
              if avance.exists() else pd.DataFrame(columns=["numero_tienda", "ubicacion"]))
    ubicadas = set(hechos.loc[hechos["ubicacion"] != "sin_ubicar", "numero_tienda"])
    pendientes = tiendas[~tiendas["numero_tienda"].isin(ubicadas)]
    print(f"Geocodificando {len(pendientes)} tiendas ({len(ubicadas)} ya ubicadas)…", flush=True)
    for n, fila in enumerate(pendientes.itertuples(), start=1):
        lugar, origen = None, "sin_ubicar"
        for consulta, tipo in _consultas(fila):
            for intento in range(3):
                try:
                    lugar = geocodificador.geocode(consulta)
                    break
                except Exception:                                       # noqa: BLE001
                    time.sleep(10 * (intento + 1))
            time.sleep(1.1)
            if lugar is not None:
                origen = tipo
                break
        nueva = pd.DataFrame({"numero_tienda": [fila.numero_tienda],
                              "latitud": [lugar.latitude if lugar else None],
                              "longitud": [lugar.longitude if lugar else None],
                              "ubicacion": [origen]})
        nueva.to_csv(avance, mode="a", header=not avance.exists(), index=False)
        if n % 100 == 0:
            print(f"  {n}/{len(pendientes)}", flush=True)
    hechos = pd.read_csv(avance, dtype={"numero_tienda": str}).drop_duplicates("numero_tienda",
                                                                              keep="last")
    return tiendas.merge(hechos, on="numero_tienda", how="left")


def poblacion_condados() -> pd.DataFrame:
    pedido = urllib.request.Request(CENSO, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(pedido, timeout=120) as respuesta:
        censo = pd.read_csv(io.BytesIO(respuesta.read()), dtype=str, encoding="latin-1")
    iowa = censo[(censo["STNAME"] == "Iowa") & (censo["COUNTY"] != "000")]
    return pd.DataFrame({"fips": (iowa["STATE"] + iowa["COUNTY"]).values,
                         "condado": iowa["CTYNAME"].str.replace(" County", "").str.upper().values,
                         "poblacion_2024": pd.to_numeric(iowa["POPESTIMATE2024"]).values})


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ventas de licor por tienda del estado de Iowa (datos abiertos, CC BY 4.0), "
                    "ubicadas con Nominatim, y la población por condado del Censo de EE. UU.")
    parser.add_argument("--anio", type=int, default=2025,
                        help=f"año (con formato nuevo: {', '.join(map(str, CONJUNTOS))})")
    parser.add_argument("--id", type=int, default=None,
                        help="identificador del conjunto en el Iowa Data Hub (si el año es otro)")
    parser.add_argument("--sin-geocodificar", action="store_true",
                        help="solo el resumen por tienda, sin ubicarlas (rápido)")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/Iowa)")
    argumentos = parser.parse_args()
    identificador = argumentos.id or CONJUNTOS.get(argumentos.anio)
    if identificador is None:
        raise SystemExit(f"No conozco el conjunto de {argumentos.anio}: búsquelo en "
                         "data.iowa.gov/catalog y páselo con --id.")

    inicio = time.perf_counter()
    argumentos.salida.mkdir(parents=True, exist_ok=True)
    destino = argumentos.salida / f"ventas_tiendas_{argumentos.anio}.csv"
    with tempfile.TemporaryDirectory() as temporal:
        print("Descargando el año completo (≈ 650 MB)…", flush=True)
        archivo = descargar(API.format(id=identificador), Path(temporal) / "ventas.zip")
        tiendas, filas = resumir(archivo)
    print(f"{filas:,} líneas · {len(tiendas):,} tiendas · {time.perf_counter() - inicio:.0f} s"
          .replace(",", " "), flush=True)

    if not argumentos.sin_geocodificar:
        avance = argumentos.salida / f"_avance_geocodificacion_{argumentos.anio}.csv"
        tiendas = geocodificar(tiendas, avance)
        tiendas.to_csv(destino, index=False, encoding="utf-8")
        avance.unlink()
    else:
        tiendas.to_csv(destino, index=False, encoding="utf-8")

    poblacion = poblacion_condados()
    poblacion.to_csv(argumentos.salida / "poblacion_condados.csv", index=False, encoding="utf-8")

    ubicadas = (tiendas["ubicacion"].value_counts().to_dict() if "ubicacion" in tiendas else {})
    total = f"{tiendas['ventas_usd'].sum():_.0f}".replace("_", " ")
    (argumentos.salida / "fuente.md").write_text(
        "# Ventas de licor por tienda · Iowa (EE. UU.)\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/descargar_iowa.py --anio "
        f"{argumentos.anio}`.\n"
        "- **Fuente**: Iowa Department of Revenue, Alcoholic Beverages Division, \"Iowa Liquor "
        f"Sales, {argumentos.anio}\" ([Iowa Data Hub](https://data.iowa.gov/catalog/dataset/"
        f"{identificador})). Licencia Creative Commons Atribución 4.0 (CC BY 4.0).\n"
        "- **Qué es**: compras de licor de las tiendas con licencia al estado (el mayorista), "
        f"sumadas por tienda en el año: {len(tiendas)} tiendas, {total} dólares, a partir de "
        f"{filas} líneas de factura.\n"
        "- **Ubicación**: dirección geocodificada con Nominatim (© colaboradores de "
        "OpenStreetMap, ODbL); si no se encuentra, el centro del código postal. Conteo: "
        f"{ubicadas or 'sin geocodificar'}.\n"
        "- **Población por condado**: U.S. Census Bureau, estimaciones 2024 "
        f"([co-est2024-alldata.csv]({CENSO})), dominio público.\n"
        "- **Privacidad**: no hay datos de personas; son establecimientos con licencia "
        "(constitución v4.6.0, regla 8). Rotular \"real\".\n"
        "- **Volver a generar u otro año**: `python scripts/descargar_iowa.py --help`.\n",
        encoding="utf-8")
    print(f"✔ {destino} · {time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
