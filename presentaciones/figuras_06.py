"""Genera las figuras de la presentación del módulo 06 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_06.py

Las figuras se dibujan sobre un fondo de OpenStreetMap (teselas descargadas una vez y
guardadas en presentaciones/06_accesibilidad/figuras/ como JPEG livianos).
"""

import io
import math
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import requests  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from PIL import Image  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402

from geoia import accesibilidad as ga  # noqa: E402
from geoia import operaciones as go  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "06_accesibilidad" / "figuras"
TESELAS = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
CABECERA = {"User-Agent": "curso-geoanalitica-figuras/1.0"}
MERCATOR = "EPSG:3857"
MITAD_MUNDO = 20037508.342789244   # medio ancho del mundo en metros Web Mercator


def _tesela(lon: float, lat: float, z: int) -> tuple[int, int]:
    """Número de tesela (x, y) que contiene un punto, al zoom z."""
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def _fondo_osm(ax, caja_4326, z: int = 15) -> None:
    """Pega en el eje el mosaico de OpenStreetMap que cubre la caja (oeste, sur, este, norte)."""
    oeste, sur, este, norte = caja_4326
    x0, y0 = _tesela(oeste, norte, z)
    x1, y1 = _tesela(este, sur, z)
    mosaico = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            respuesta = requests.get(TESELAS.format(z=z, x=x, y=y), headers=CABECERA, timeout=30)
            respuesta.raise_for_status()
            mosaico.paste(Image.open(io.BytesIO(respuesta.content)), ((x - x0) * 256, (y - y0) * 256))
    lado = 2 * MITAD_MUNDO / 2 ** z
    izquierda = -MITAD_MUNDO + x0 * lado
    arriba = MITAD_MUNDO - y0 * lado
    derecha = -MITAD_MUNDO + (x1 + 1) * lado
    abajo = MITAD_MUNDO - (y1 + 1) * lado
    ax.imshow(mosaico, extent=(izquierda, derecha, abajo, arriba), zorder=0)


def circulo_frente_a_calles() -> plt.Figure:
    """Plaza Grande: el círculo de 15 minutos frente a lo que se alcanza caminando por las calles."""
    mancha = ga.isocrona(ga.PLAZA_GRANDE, 15)
    lat, lon, _ = ga.ubicar(ga.PLAZA_GRANDE)
    centro = gpd.GeoSeries([Point(lon, lat)], crs="EPSG:4326")
    radio = math.sqrt(mancha["area_buffer_km2"].iloc[0] * 1e6 / math.pi)
    circulo = centro.to_crs("EPSG:32717").buffer(radio).to_crs(MERCATOR)

    figura, ax = plt.subplots(figsize=(8, 8))
    caja = circulo.to_crs("EPSG:4326").total_bounds
    _fondo_osm(ax, caja)
    circulo.plot(ax=ax, facecolor="#2c5d8a", alpha=0.10, zorder=1)
    circulo.boundary.plot(ax=ax, color="#2c5d8a", linewidth=3, linestyle="--", zorder=2)
    mancha.to_crs(MERCATOR).plot(ax=ax, facecolor="#c0392b", alpha=0.35, edgecolor="#c0392b",
                                 linewidth=2.5, zorder=3)
    centro.to_crs(MERCATOR).plot(ax=ax, color="#0f1e33", markersize=90, zorder=4)
    x0, y0, x1, y1 = circulo.total_bounds
    margen = (x1 - x0) * 0.04
    ax.set_xlim(x0 - margen, x1 + margen)
    ax.set_ylim(y0 - margen, y1 + margen)
    ax.set_axis_off()
    leyenda = [
        Line2D([], [], color="#2c5d8a", linewidth=3, linestyle="--", label="círculo de 15 min (buffer)"),
        Patch(facecolor="#c0392b", alpha=0.35, edgecolor="#c0392b", label="lo que se alcanza por las calles"),
        Line2D([], [], color="#0f1e33", marker="o", linestyle="", markersize=9, label="Plaza Grande"),
    ]
    ax.legend(handles=leyenda, loc="upper left", fontsize=11, framealpha=0.92)
    ax.text(0.01, 0.005, "© colaboradores de OpenStreetMap", transform=ax.transAxes,
            fontsize=9, color="#333", backgroundcolor="white")
    return figura


def _encuadrar(ax, capa_3857, margen: float = 0.06) -> None:
    """Ajusta el eje a la caja de una capa en Web Mercator, con un poco de margen."""
    x0, y0, x1, y1 = capa_3857.total_bounds
    dx = (x1 - x0) * margen
    dy = (y1 - y0) * margen
    ax.set_xlim(x0 - dx, x1 + dx)
    ax.set_ylim(y0 - dy, y1 + dy)
    ax.set_axis_off()


def _credito(ax) -> None:
    ax.text(0.01, 0.005, "© colaboradores de OpenStreetMap", transform=ax.transAxes,
            fontsize=9, color="#333", backgroundcolor="white")


def ruta_frente_a_recta() -> plt.Figure:
    """De la Plaza Grande al parque La Carolina: la ruta a pie por las calles y la línea recta."""
    ruta = ga.ruta_mas_corta(ga.PLAZA_GRANDE, ga.PARQUE_LA_CAROLINA, "a_pie").to_crs(MERCATOR)
    lat_1, lon_1, _ = ga.ubicar(ga.PLAZA_GRANDE)
    lat_2, lon_2, _ = ga.ubicar(ga.PARQUE_LA_CAROLINA)
    puntos = gpd.GeoSeries([Point(lon_1, lat_1), Point(lon_2, lat_2)], crs="EPSG:4326").to_crs(MERCATOR)
    recta = gpd.GeoSeries([LineString(list(puntos))], crs=MERCATOR)

    figura, ax = plt.subplots(figsize=(7, 8))
    _fondo_osm(ax, ruta.to_crs("EPSG:4326").total_bounds, z=15)
    recta.plot(ax=ax, color="#2c5d8a", linewidth=3, linestyle="--", zorder=1)
    ruta.plot(ax=ax, color="#c0392b", linewidth=4.5, zorder=2)
    puntos.plot(ax=ax, color="#0f1e33", markersize=110, zorder=3)
    _encuadrar(ax, ruta)
    metros_red = ruta["metros_red"].iloc[0]
    metros_recta = ruta["metros_recta"].iloc[0]
    leyenda = [
        Line2D([], [], color="#c0392b", linewidth=4.5, label=f"por las calles: {metros_red / 1000:.1f} km".replace(".", ",")),
        Line2D([], [], color="#2c5d8a", linewidth=3, linestyle="--", label=f"línea recta: {metros_recta / 1000:.1f} km".replace(".", ",")),
        Line2D([], [], color="#0f1e33", marker="o", linestyle="", markersize=9, label="Plaza Grande (abajo) y La Carolina (arriba)"),
    ]
    ax.legend(handles=leyenda, loc="upper left", fontsize=11, framealpha=0.92)
    _credito(ax)
    return figura


def zonas_sin_upc() -> plt.Figure:
    """Quito urbano: el área a 15 minutos a pie de una UPC y las zonas censales que quedan fuera."""
    resultado = ga.cobertura("upc", 15, "a_pie")
    area = gpd.GeoSeries([resultado["poligono"]], crs="EPSG:4326").to_crs(MERCATOR)
    desatendidas = ga.zonas_desatendidas("upc", 15, "a_pie", cantidad=16).to_crs(MERCATOR)
    es_dispersa = desatendidas["codigo_zona"].str.endswith("999")   # laderas casi vacías: taparían el mapa
    desatendidas = desatendidas[~es_dispersa].head(15)
    sectores = resultado["sectores"].to_crs(MERCATOR)
    upc = go.cargar_osm("upc").to_crs(MERCATOR)
    upc = upc[upc.within(sectores.union_all().envelope)]

    figura, ax = plt.subplots(figsize=(6, 10))
    _fondo_osm(ax, sectores.to_crs("EPSG:4326").total_bounds, z=13)
    area.plot(ax=ax, facecolor="#2c5d8a", alpha=0.30, edgecolor="none", zorder=1)
    desatendidas.plot(ax=ax, facecolor="#c0392b", alpha=0.65, edgecolor="#7b1d14", linewidth=1, zorder=2)
    upc.plot(ax=ax, color="#0f1e33", markersize=10, zorder=3)
    _encuadrar(ax, sectores, margen=0.02)
    leyenda = [
        Patch(facecolor="#2c5d8a", alpha=0.30, label="a 15 min a pie de una UPC"),
        Patch(facecolor="#c0392b", alpha=0.65, edgecolor="#7b1d14", label="las 15 zonas urbanas con más gente sin UPC"),
        Line2D([], [], color="#0f1e33", marker="o", linestyle="", markersize=5, label="UPC"),
    ]
    ax.legend(handles=leyenda, loc="upper left", fontsize=10, framealpha=0.92)
    _credito(ax)
    return figura


FIGURAS = {
    "circulo_frente_a_calles": circulo_frente_a_calles,
    "ruta_frente_a_recta": ruta_frente_a_recta,
    "zonas_sin_upc": zonas_sin_upc,
}


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    for nombre, dibujar in FIGURAS.items():
        figura = dibujar()
        ruta = CARPETA / f"{nombre}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", pil_kwargs={"quality": 82})
        plt.close(figura)
        print(f"✔ {ruta.name} ({ruta.stat().st_size // 1024} KB)")
