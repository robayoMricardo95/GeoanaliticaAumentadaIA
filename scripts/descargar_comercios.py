"""Descarga UNA SOLA VEZ los comercios de Quito urbano para el paso 6 del módulo 04 (solo el autor).

Supermercados, mercados y centros comerciales de OpenStreetMap: los lugares que atraen gente y,
con la gente, incidentes. Los participantes no ejecutan este script: la capa ya viene en
datos/publicos/OSM/comercios.gpkg. Requiere internet; si los servidores de Overpass están
saturados, reintenta cada 2 minutos.

Uso (desde la carpeta del curso):

    python scripts/descargar_comercios.py
"""

import time
import warnings
from datetime import date

import geopandas as gpd
import requests
from shapely.geometry import Point

from geoia import DATOS_PUBLICOS, EPSG_GUARDAR
from geoia import introduccion as gi

warnings.filterwarnings("ignore")

CARPETA = DATOS_PUBLICOS / "OSM"
PARROQUIA_QUITO_URBANO = "170150"
CAJA = "-0.37,-78.60,-0.05,-78.40"                             # sur, oeste, norte, este: cubre Quito urbano
CONSULTA = (f'[out:json][timeout:180];(nwr["shop"~"^(supermarket|mall)$"]({CAJA});'
            f'nwr["amenity"="marketplace"]({CAJA}););out center tags;')
SERVIDORES = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
              "https://overpass.kumi.systems/api/interpreter"]
TIPOS = {"supermarket": "Supermercado", "mall": "Centro comercial", "marketplace": "Mercado"}


def _descargar() -> dict:
    for intento in range(20):
        servidor = SERVIDORES[intento % len(SERVIDORES)]
        try:
            respuesta = requests.post(servidor, data={"data": CONSULTA}, timeout=200,
                                      headers={"User-Agent": "curso-geoanalitica/1.0"})
            if respuesta.status_code == 200:
                return respuesta.json()
            print(f"  intento {intento + 1} en {servidor}: código {respuesta.status_code}")
        except (requests.RequestException, ValueError) as error:
            print(f"  intento {intento + 1} en {servidor}: {type(error).__name__}")
        if intento % len(SERVIDORES) == len(SERVIDORES) - 1:
            time.sleep(120)                                    # todos saturados: esperar y volver a empezar
    raise RuntimeError("No se pudo descargar de Overpass después de 20 intentos.")


def main() -> None:
    filas = []
    for elemento in _descargar()["elements"]:
        etiquetas = elemento.get("tags", {})
        clave = etiquetas.get("shop") if etiquetas.get("shop") in TIPOS else etiquetas.get("amenity")
        centro = elemento if "lat" in elemento else elemento.get("center", {})
        if clave in TIPOS and "lat" in centro:
            filas.append({"osm_id": str(elemento["id"]), "nombre": str(etiquetas.get("name", "sin nombre")),
                          "tipo": TIPOS[clave], "origen": "OpenStreetMap",
                          "geometry": Point(float(centro["lon"]), float(centro["lat"]))})
    capa = gpd.GeoDataFrame(filas, crs=EPSG_GUARDAR)
    parroquias = gi.cargar_limites("parroquias")
    quito = parroquias.loc[parroquias["codigo_parroquia"] == PARROQUIA_QUITO_URBANO, "geometry"].iloc[0]
    capa = capa[capa.within(quito)].drop_duplicates("osm_id").reset_index(drop=True)
    capa.to_file(CARPETA / "comercios.gpkg", driver="GPKG")
    print(f"✔ comercios: {len(capa)} lugares")
    print(capa["tipo"].value_counts().to_string())
    fuente = CARPETA / "fuente.md"
    texto = fuente.read_text(encoding="utf-8")
    if "**Comercios**" not in texto:
        fuente.write_text(texto.rstrip("\n") + "\n" + (
            "- **Comercios** (supermercados shop=supermarket, centros comerciales shop=mall y mercados "
            f"amenity=marketplace): {date.today().isoformat()}, API Overpass, recortados a la parroquia urbana "
            "Quito; script `scripts/descargar_comercios.py`.\n"), encoding="utf-8")
    print("✔ fuente.md")


if __name__ == "__main__":
    main()
