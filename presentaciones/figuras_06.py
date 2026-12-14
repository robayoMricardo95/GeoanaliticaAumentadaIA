"""Genera las figuras de la presentación del módulo 06 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_06.py

Las figuras se dibujan sobre un fondo de OpenStreetMap (teselas descargadas una vez y
guardadas en presentaciones/06_accesibilidad/figuras/ como JPEG livianos).
"""

import functools
import io
import math
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import geopandas as gpd  # noqa: E402
import networkx as nx  # noqa: E402
import osmnx as ox  # noqa: E402
import pandas as pd  # noqa: E402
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


@functools.lru_cache(maxsize=None)
def _bajar_tesela(z: int, x: int, y: int) -> bytes:
    """Descarga una tesela de OpenStreetMap una sola vez por ejecución."""
    respuesta = requests.get(TESELAS.format(z=z, x=x, y=y), headers=CABECERA, timeout=30)
    respuesta.raise_for_status()
    return respuesta.content


def _fondo_osm(ax, caja_4326, z: int = 15) -> None:
    """Pega en el eje el mosaico de OpenStreetMap que cubre la caja (oeste, sur, este, norte)."""
    oeste, sur, este, norte = caja_4326
    x0, y0 = _tesela(oeste, norte, z)
    x1, y1 = _tesela(este, sur, z)
    mosaico = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            contenido = _bajar_tesela(z, x, y)
            mosaico.paste(Image.open(io.BytesIO(contenido)).convert("RGB"), ((x - x0) * 256, (y - y0) * 256))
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


def calles_como_grafo() -> plt.Figure:
    """Cuatro cuadras alrededor de la Plaza Grande: las esquinas (nodos) y los tramos (aristas).

    Se dibuja la red de calles (la de auto) para que los senderos de la plaza no enreden el dibujo;
    el peso se rotula a pie: metros ÷ 75 m por minuto (4,5 km/h).
    """
    red = ga.cargar_red("auto")
    esquinas, tramos = ox.graph_to_gdfs(red)
    lat, lon, _ = ga.ubicar(ga.PLAZA_GRANDE)
    lado = 0.0016                                        # unos 180 m hacia cada lado
    tramos = tramos.cx[lon - lado:lon + lado, lat - lado:lat + lado].to_crs(MERCATOR)
    esquinas = esquinas.cx[lon - lado:lon + lado, lat - lado:lat + lado].to_crs(MERCATOR)

    figura, ax = plt.subplots(figsize=(8, 7))
    _fondo_osm(ax, (lon - lado, lat - lado, lon + lado, lat + lado), z=18)
    tramos.plot(ax=ax, color="#2c5d8a", linewidth=3, zorder=1)
    esquinas.plot(ax=ax, color="#f2c14e", edgecolor="#0f1e33", markersize=70, zorder=2)
    # un tramo de ejemplo: una cuadra típica (80 a 200 m), la más cercana al centro
    centro = gpd.GeoSeries([Point(lon, lat)], crs="EPSG:4326").to_crs(MERCATOR).iloc[0]
    cuadras = tramos[tramos["length"].between(80, 200)]
    ejemplo = cuadras.iloc[cuadras.distance(centro).argmin()]
    ax.plot(*ejemplo.geometry.xy, color="#c0392b", linewidth=6, zorder=3)
    medio = ejemplo.geometry.interpolate(0.5, normalized=True)
    metros = ejemplo["length"]
    minutos = metros / 75
    texto_peso = f"arista (un tramo de calle)\npeso: {metros:.0f} m = {minutos:.1f} min".replace(".", ",")
    ax.annotate(texto_peso, (medio.x, medio.y), xytext=(25, 60), textcoords="offset points",
                fontsize=12, color="#c0392b", fontweight="bold",
                bbox={"facecolor": "white", "alpha": 0.9, "edgecolor": "#c0392b"},
                arrowprops={"arrowstyle": "->", "color": "#c0392b", "linewidth": 2})
    nodo = esquinas.iloc[(esquinas.distance(centro)).argmin()]
    ax.annotate("nodo (una esquina)", (nodo.geometry.x, nodo.geometry.y), xytext=(-150, -70),
                textcoords="offset points", fontsize=12, color="#0f1e33", fontweight="bold",
                bbox={"facecolor": "#fff6dc", "alpha": 0.95, "edgecolor": "#b9802f"},
                arrowprops={"arrowstyle": "->", "color": "#0f1e33", "linewidth": 2})
    _encuadrar(ax, gpd.GeoSeries([Point(lon - lado, lat - lado), Point(lon + lado, lat + lado)],
                                 crs="EPSG:4326").to_crs(MERCATOR), margen=0)
    _credito(ax)
    return figura


def tres_formas() -> plt.Figure:
    """Hospital Eugenio Espejo, 15 min a pie: la isócrona convexa, cóncava y por calles, con el círculo."""
    formas = ga.comparar_metodos_isocrona("Hospital Eugenio Espejo", 15).to_crs(MERCATOR)
    circulo = formas[formas["metodo"] == "buffer"]
    lat, lon, _ = ga.ubicar("Hospital Eugenio Espejo")
    centro = gpd.GeoSeries([Point(lon, lat)], crs="EPSG:4326").to_crs(MERCATOR)
    titulos = {"convexa": "Convexa", "concava": "Cóncava", "calles": "Por calles"}

    figura, ejes = plt.subplots(1, 3, figsize=(15, 5.4))
    for ax, metodo in zip(ejes, ["convexa", "concava", "calles"]):
        forma = formas[formas["metodo"] == metodo]
        _fondo_osm(ax, circulo.to_crs("EPSG:4326").total_bounds, z=15)
        circulo.boundary.plot(ax=ax, color="#2c5d8a", linewidth=2.5, linestyle="--", zorder=1)
        forma.plot(ax=ax, facecolor="#c0392b", alpha=0.40, edgecolor="#c0392b", linewidth=2, zorder=2)
        centro.plot(ax=ax, color="#0f1e33", markersize=60, zorder=3)
        _encuadrar(ax, circulo, margen=0.03)
        area = f"{forma['area_km2'].iloc[0]:.2f}".replace(".", ",")
        ax.set_title(f"{titulos[metodo]} · {area} km²", fontsize=17, fontweight="bold")
    _credito(ejes[0])
    figura.tight_layout()
    return figura


def un_sector_tres_casos() -> plt.Figure:
    """UPC Santo Domingo, 15 min a pie, y tres sectores censales: adentro, a la mitad y afuera."""
    sectores = ga.cargar_poblacion_sectores()
    mancha = ga.isocrona("Policia Comunitaria Santo Domingo", 15).to_crs("EPSG:32717")
    codigos = ["170150237005", "170150235006", "170150257002"]
    tres = sectores[sectores["codigo_sector"].isin(codigos)].to_crs("EPSG:32717")
    tres["fraccion"] = tres.intersection(mancha.geometry.iloc[0]).area / tres.area
    tres["cubierta"] = (tres["poblacion"] * tres["fraccion"]).round()
    tres = tres.sort_values("fraccion", ascending=False)

    # un cuadro alrededor de los tres sectores, con margen para las etiquetas a la derecha
    x0, y0, x1, y1 = tres.to_crs(MERCATOR).total_bounds
    alto = (y1 - y0) * 1.15
    centro_x = (x0 + x1) / 2
    centro_y = (y0 + y1) / 2
    marco = gpd.GeoSeries([Point(centro_x - alto * 0.45, centro_y - alto / 2),
                           Point(centro_x + alto * 0.75, centro_y + alto / 2)], crs=MERCATOR)

    figura, ax = plt.subplots(figsize=(9, 8))
    _fondo_osm(ax, marco.to_crs("EPSG:4326").total_bounds, z=16)
    mancha.to_crs(MERCATOR).plot(ax=ax, facecolor="#c0392b", alpha=0.20, edgecolor="#c0392b",
                                 linewidth=3, zorder=1)
    colores = ["#1f6e3b", "#5fae7a", "#9aa6b4"]
    for (_, fila), color in zip(tres.to_crs(MERCATOR).iterrows(), colores):
        gpd.GeoSeries([fila.geometry]).plot(ax=ax, facecolor=color, alpha=0.85,
                                            edgecolor="#0f1e33", linewidth=2, zorder=2)
        punto = fila.geometry.representative_point()
        porcentaje = f"{100 * fila['fraccion']:.0f} %"
        texto = f"{porcentaje} del sector adentro\n{porcentaje} × {fila['poblacion']:.0f} personas = {fila['cubierta']:.0f}"
        ax.annotate(texto, (punto.x, punto.y), xytext=(centro_x + alto * 0.18, punto.y),
                    fontsize=13, fontweight="bold", va="center",
                    bbox={"facecolor": "white", "alpha": 0.95, "edgecolor": color, "linewidth": 2},
                    arrowprops={"arrowstyle": "->", "color": "#0f1e33", "linewidth": 2}, zorder=4)
    _encuadrar(ax, marco, margen=0)
    leyenda = [Patch(facecolor="#c0392b", alpha=0.3, edgecolor="#c0392b",
                     label="a 15 min a pie de la UPC Santo Domingo")]
    ax.legend(handles=leyenda, loc="lower left", fontsize=11, framealpha=0.92)
    _credito(ax)
    return figura


def cobertura_en_tres_pasos() -> plt.Figure:
    """Un barrio del borde de Quito: calles alcanzadas, la rejilla de puntos y la fracción por sector."""
    red = ga.cargar_red("a_pie")
    origenes = ga._origenes(red, "upc")
    tiempos = nx.multi_source_dijkstra_path_length(red, set(origenes), cutoff=15, weight="minutos")
    calles = ga._calles_alcanzadas(red, set(tiempos)).to_crs(MERCATOR)
    _, todas = ox.graph_to_gdfs(red)
    puntos, sector = ga._rejilla()
    cubierto = ga._cubiertos(red, set(tiempos), puntos)
    sectores = ga.cobertura("upc", 15)["sectores"]

    zona = sectores[sectores["codigo_zona"] == "170150136"].to_crs("EPSG:4326")
    x0, y0, x1, y1 = zona.total_bounds
    dx = 0.006
    caja = (x0 - dx, y0 - dx, x1 + dx, y1 + dx)
    marco = gpd.GeoSeries([Point(caja[0], caja[1]), Point(caja[2], caja[3])], crs="EPSG:4326").to_crs(MERCATOR)
    todas = todas.cx[caja[0]:caja[2], caja[1]:caja[3]].to_crs(MERCATOR)
    calles = calles.cx[marco.x.min():marco.x.max(), marco.y.min():marco.y.max()]
    rejilla = gpd.GeoDataFrame({"cubierto": cubierto}, geometry=puntos, crs="EPSG:32717").to_crs(MERCATOR)
    rejilla = rejilla.cx[marco.x.min():marco.x.max(), marco.y.min():marco.y.max()]
    sectores = sectores.to_crs(MERCATOR).cx[marco.x.min():marco.x.max(), marco.y.min():marco.y.max()]
    upc = go.cargar_osm("upc").to_crs(MERCATOR).cx[marco.x.min():marco.x.max(), marco.y.min():marco.y.max()]

    figura, ejes = plt.subplots(1, 3, figsize=(15, 5.6))
    titulos = ["1 · Calles a 15 min de una UPC", "2 · Puntos cada 50 m", "3 · Parte cubierta de cada sector"]
    for ax, titulo in zip(ejes, titulos):
        _fondo_osm(ax, caja, z=15)
        _encuadrar(ax, marco, margen=0)
        ax.set_title(titulo, fontsize=16, fontweight="bold")
    todas.plot(ax=ejes[0], color="#9aa6b4", linewidth=1, zorder=1)
    calles.plot(ax=ejes[0], color="#c0392b", linewidth=2, zorder=2)
    upc.plot(ax=ejes[0], color="#0f1e33", marker="*", markersize=160, zorder=3)
    rejilla[~rejilla["cubierto"]].plot(ax=ejes[1], color="#9aa6b4", markersize=7, zorder=1)
    rejilla[rejilla["cubierto"]].plot(ax=ejes[1], color="#3d7d5e", markersize=7, zorder=2)
    sectores.plot(ax=ejes[2], column="fraccion_cubierta", cmap="Greens", vmin=0, vmax=1, alpha=0.8,
                  edgecolor="#0f1e33", linewidth=0.6, zorder=1)
    ejes[0].legend(handles=[Line2D([], [], color="#c0392b", linewidth=2, label="se llega en 15 min"),
                            Line2D([], [], color="#9aa6b4", linewidth=1, label="no se llega"),
                            Line2D([], [], color="#0f1e33", marker="*", linestyle="", markersize=12, label="UPC")],
                   loc="lower left", fontsize=10, framealpha=0.92)
    ejes[1].legend(handles=[Line2D([], [], color="#3d7d5e", marker="o", linestyle="", label="a menos de 60 m de una calle roja"),
                            Line2D([], [], color="#9aa6b4", marker="o", linestyle="", label="más lejos")],
                   loc="lower left", fontsize=10, framealpha=0.92)
    ejes[2].legend(handles=[Patch(facecolor="#1f6e3b", label="todo cubierto"),
                            Patch(facecolor="#e8f4e8", edgecolor="#0f1e33", label="nada cubierto")],
                   loc="lower left", fontsize=10, framealpha=0.92)
    _credito(ejes[0])
    figura.tight_layout()
    return figura


FIGURAS = {
    "circulo_frente_a_calles": circulo_frente_a_calles,
    "calles_como_grafo": calles_como_grafo,
    "ruta_frente_a_recta": ruta_frente_a_recta,
    "tres_formas": tres_formas,
    "un_sector_tres_casos": un_sector_tres_casos,
    "cobertura_en_tres_pasos": cobertura_en_tres_pasos,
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
