"""Genera las figuras de la presentación del módulo 07 sobre un fondo de OpenStreetMap.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_07.py

Usa los mismos ayudantes de fondo que figuras_06.py y guarda JPEG livianos en
presentaciones/07_estadistica/figuras/.
"""

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.cluster import DBSCAN, HDBSCAN  # noqa: E402
from sklearn.neighbors import NearestNeighbors  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figuras_06 import MERCATOR, _credito, _fondo_osm  # noqa: E402

from geoia import estadistica as ge  # noqa: E402
from geoia import tratamiento as gt  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "07_estadistica" / "figuras"


def _cajeros_quito() -> gpd.GeoDataFrame:
    """Los cajeros de Quito urbano, uno por cajero, en metros (igual que el cuaderno §5.3)."""
    registros = gt.cargar_cajeros()
    cajeros = registros.drop_duplicates(subset="id_cajero")
    quito = ge.densidad_quito("zona").union_all()
    cajeros = cajeros[cajeros.within(quito)]
    return cajeros.to_crs(32717)


def _xy(capa: gpd.GeoDataFrame) -> np.ndarray:
    return np.column_stack([capa.geometry.x, capa.geometry.y])


def _caja_centro_norte(capa_3857: gpd.GeoDataFrame):
    """Encuadre fijo: del Centro Histórico a La Carolina y El Condado (donde están casi todos)."""
    return (-78.53, -0.235, -78.46, -0.09)


def cajeros_grupos() -> plt.Figure:
    """HDBSCAN (tamaño mínimo 10) sobre los cajeros: grupos de colores y ruido gris."""
    cajeros = _cajeros_quito()
    cajeros["grupo"] = HDBSCAN(min_cluster_size=10, copy=True).fit_predict(_xy(cajeros))
    capa = cajeros.to_crs(MERCATOR)
    caja = _caja_centro_norte(capa)

    figura, ax = plt.subplots(figsize=(7, 10))
    _fondo_osm(ax, caja, z=13)
    ruido = capa[capa["grupo"] == -1]
    en_grupo = capa[capa["grupo"] >= 0]
    ruido.plot(ax=ax, color="#7a8696", markersize=10, alpha=0.8, zorder=2)
    en_grupo.plot(ax=ax, column="grupo", cmap="tab20", markersize=22, edgecolor="#1e2a3b",
                  linewidth=0.3, zorder=3)

    # Rótulo de los grupos más grandes que caen en el encuadre
    caja_3857 = gpd.GeoSeries.from_xy([caja[0], caja[2]], [caja[1], caja[3]], crs=4326).to_crs(MERCATOR)
    x0, x1 = caja_3857.x.min(), caja_3857.x.max()
    y0, y1 = caja_3857.y.min(), caja_3857.y.max()
    rotulos = {"ANDINATEL CENTRO": "Centro Histórico", "MALL EL JARDIN 1": "Mall El Jardín",
               "SANTA MARIA VILLAFLORA": "Villaflora", "CONDADO 2": "El Condado"}
    for nombre, texto in rotulos.items():
        fila = capa[capa["nombre_cajero"] == nombre]
        if fila.empty or fila["grupo"].iloc[0] < 0:
            continue
        grupo = capa[capa["grupo"] == fila["grupo"].iloc[0]]
        centro = grupo.geometry.union_all().centroid
        if not (x0 < centro.x < x1 and y0 < centro.y < y1):
            continue
        ax.annotate(f"{texto}\n{len(grupo)} cajeros", (centro.x, centro.y),
                    xytext=(centro.x + 1600, centro.y + 300), fontsize=12, fontweight="bold",
                    color="#0f1e33", arrowprops={"arrowstyle": "-", "color": "#0f1e33", "lw": 1.5},
                    bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#0f1e33", "alpha": 0.92},
                    zorder=5)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_axis_off()
    _credito(ax)
    return figura


def dbscan_tres_distancias() -> plt.Figure:
    """La misma zona con DBSCAN a 200, 300 y 500 m: la distancia decide cuántos grupos hay."""
    cajeros = _cajeros_quito()
    xy = _xy(cajeros)
    caja = (-78.505, -0.215, -78.465, -0.165)     # de La Mariscal a La Carolina
    capa = cajeros.to_crs(MERCATOR)
    caja_3857 = gpd.GeoSeries.from_xy([caja[0], caja[2]], [caja[1], caja[3]], crs=4326).to_crs(MERCATOR)

    figura, ejes = plt.subplots(1, 3, figsize=(15, 6.2))
    for ax, eps in zip(ejes, [200, 300, 500]):
        grupos = DBSCAN(eps=eps, min_samples=5).fit_predict(xy)
        _fondo_osm(ax, caja, z=14)
        capa[grupos == -1].plot(ax=ax, color="#7a8696", markersize=10, zorder=2)
        capa[grupos >= 0].assign(g=grupos[grupos >= 0]).plot(
            ax=ax, column="g", cmap="tab20", markersize=22, edgecolor="#1e2a3b", linewidth=0.3, zorder=3)
        ax.set_xlim(caja_3857.x.min(), caja_3857.x.max())
        ax.set_ylim(caja_3857.y.min(), caja_3857.y.max())
        ax.set_axis_off()
        cantidad = grupos.max() + 1
        ax.set_title(f"eps = {eps} m → {cantidad} grupos en Quito", fontsize=15, fontweight="bold")
        _credito(ax)
    figura.tight_layout()
    return figura


def vecino_mas_cercano() -> dict:
    """Los números del índice R, para comprobar las láminas."""
    cajeros = _cajeros_quito()
    xy = _xy(cajeros)
    distancias, _ = NearestNeighbors(n_neighbors=2).fit(xy).kneighbors(xy)
    quito = ge.densidad_quito("zona").union_all()
    area = gpd.GeoSeries([quito], crs=4326).to_crs(32717).area.iloc[0]
    al_azar = 0.5 / np.sqrt(len(xy) / area)
    return {"cajeros": len(xy), "observada": distancias[:, 1].mean(), "al_azar": al_azar,
            "R": distancias[:, 1].mean() / al_azar}


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    print(vecino_mas_cercano())
    for nombre, funcion in [("cajeros_grupos", cajeros_grupos), ("dbscan_tres_distancias", dbscan_tres_distancias)]:
        figura = funcion()
        ruta = CARPETA / f"{nombre}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", pil_kwargs={"quality": 82})
        plt.close(figura)
        print("Guardada", ruta)
