"""Descarga UNA SOLA VEZ las capas de OpenStreetMap del módulo 02 (solo para el autor).

Los participantes no ejecutan este script: las capas ya vienen en datos/publicos/OSM/.
Requiere internet y tarda unos 7 minutos.

Uso (desde la carpeta del curso):

    python scripts/descargar_osm.py
"""

import warnings
from datetime import date

import geopandas as gpd
import osmnx as ox

from geoia import DATOS_GENERADOS, DATOS_PUBLICOS, EPSG_GUARDAR
from geoia import introduccion as gi

warnings.filterwarnings("ignore")

CARPETA = DATOS_PUBLICOS / "OSM"
PARROQUIA_QUITO_URBANO = "170150"
LUGARES = {
    "colegios": {"amenity": "school"},
    "hospitales": {"amenity": ["hospital", "clinic"]},
    "upc": {"amenity": "police"},
}


def _lugares(poligono, etiquetas: dict) -> gpd.GeoDataFrame:
    capa = ox.features_from_polygon(poligono, etiquetas).reset_index()
    capa = capa.to_crs(32717)
    capa["geometry"] = capa.geometry.representative_point()
    nombre = capa["name"] if "name" in capa.columns else ""
    tipo = capa["amenity"] if "amenity" in capa.columns else ""
    salida = gpd.GeoDataFrame(
        {
            "osm_id": capa["id"].astype(str),
            "nombre": gpd.pd.Series(nombre).fillna("sin nombre").astype(str).to_numpy(),
            "tipo": gpd.pd.Series(tipo).astype(str).to_numpy(),
            "origen": "OpenStreetMap",
        },
        geometry=capa.geometry.to_numpy(),
        crs=32717,
    )
    return salida.to_crs(EPSG_GUARDAR)


def _vias(poligono) -> gpd.GeoDataFrame:
    grafo = ox.graph_from_polygon(poligono, network_type="drive", simplify=True)
    tramos = ox.graph_to_gdfs(grafo, nodes=False).reset_index()
    texto = lambda columna: tramos[columna].map(  # noqa: E731
        lambda v: ", ".join(map(str, v)) if isinstance(v, list) else ("" if v is None else str(v))
    )
    salida = gpd.GeoDataFrame(
        {
            "osm_id": texto("osmid"),
            "nombre": texto("name").replace({"nan": ""}),
            "tipo_via": texto("highway"),
            "longitud_m": tramos["length"].round(1),
            "origen": "OpenStreetMap",
        },
        geometry=tramos.geometry,
        crs=tramos.crs,
    )
    return salida.to_crs(EPSG_GUARDAR)


SERVIDORES = [
    "https://overpass-api.de/api",
    "https://overpass.kumi.systems/api",
    "https://maps.mail.ru/osm/tools/overpass/api",
]


def _con_reintentos(funcion, *args):
    """Reintenta con espera creciente y cambia de servidor si Overpass está saturado."""
    import time

    espera = 20
    for intento in range(8):
        ox.settings.overpass_url = SERVIDORES[intento % len(SERVIDORES)]
        try:
            return funcion(*args)
        except Exception as error:  # servidor saturado o caído: se reintenta
            print(f"  intento {intento + 1} en {ox.settings.overpass_url} falló "
                  f"({type(error).__name__}); espero {espera} s")
            time.sleep(espera)
            espera = min(espera * 2, 300)
    raise RuntimeError("No se pudo descargar de OpenStreetMap después de 8 intentos.")


def main() -> None:
    ox.settings.http_user_agent = "GeoIA-curso/1.0"
    ox.settings.cache_folder = str(DATOS_GENERADOS / "cache_osm")
    ox.settings.requests_timeout = 300
    CARPETA.mkdir(parents=True, exist_ok=True)
    parroquias = gi.cargar_limites("parroquias")
    poligono = parroquias.loc[
        parroquias["codigo_parroquia"] == PARROQUIA_QUITO_URBANO, "geometry"
    ].iloc[0]
    for nombre, etiquetas in LUGARES.items():
        capa = _con_reintentos(_lugares, poligono, etiquetas)
        capa.to_file(CARPETA / f"{nombre}.gpkg", driver="GPKG")
        print(f"✔ {nombre}: {len(capa)} lugares")
    vias = _con_reintentos(_vias, poligono)
    vias.to_file(CARPETA / "vias.gpkg", driver="GPKG")
    print(f"✔ vias: {len(vias)} tramos")
    (CARPETA / "fuente.md").write_text(
        "# Fuente de las capas de OpenStreetMap\n\n"
        "- **Datos**: © colaboradores de OpenStreetMap, licencia "
        "[ODbL](https://opendatacommons.org/licenses/odbl/).\n"
        "- **Zona**: parroquia urbana Quito (INEC 170150).\n"
        "- **Capas**: colegios (amenity=school), hospitales (amenity=hospital|clinic), "
        "upc (amenity=police) y vias (red para vehículos, osmnx network_type='drive').\n"
        f"- **Descarga**: {date.today().isoformat()}, con osmnx {ox.__version__}, mediante "
        "`scripts/descargar_osm.py`.\n",
        encoding="utf-8",
    )
    print("✔ fuente.md")


if __name__ == "__main__":
    main()
