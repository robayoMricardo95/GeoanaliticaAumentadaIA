"""Genera las figuras de la presentación del módulo 01 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_01.py

Las figuras usan datos simulados o los límites del INEC y se guardan en
presentaciones/01_introduccion/figuras/ como JPEG livianos.
"""

import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
warnings.filterwarnings("ignore", message="Se repararon")

from geoia import introduccion as gi  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "01_introduccion" / "figuras"


def franjas_utm():
    """Ecuador (INEC) con las franjas UTM 15 a 18 encima: por qué se mide con la 17."""
    provincias = gi.cargar_limites("provincias", simplificado=True)
    fig, eje = plt.subplots(figsize=(11, 4.6))
    colores = {15: "#f2f2f2", 16: "#e6e6e6", 17: "#f7e7c8", 18: "#e6e6e6"}
    for zona, color in colores.items():
        oeste = -180 + (zona - 1) * 6
        eje.axvspan(oeste, oeste + 6, color=color, zorder=0)
        eje.axvline(oeste, color="#8a96a8", lw=1, ls="--", zorder=1)
        eje.text(oeste + 3, 2.55, f"Franja {zona}", ha="center", fontsize=13,
                 fontweight="bold", color="#b9802f" if zona == 17 else "#5d6b7e")
    provincias.plot(ax=eje, color="#3d7d5e", edgecolor="white", linewidth=0.4, zorder=2)
    eje.annotate("Galápagos", (-90.4, -0.6), (-93.2, -3.6), fontsize=12, color="#1e2a3b",
                 arrowprops={"arrowstyle": "->", "color": "#5d6b7e"})
    eje.annotate("Costa y Sierra:\ncasi todo en la 17", (-79.5, -2.0), (-87.3, -4.4), fontsize=12,
                 color="#1e2a3b", arrowprops={"arrowstyle": "->", "color": "#5d6b7e"})
    eje.annotate("Amazonía oriental", (-76.2, -1.2), (-76.6, -4.6), fontsize=12, color="#1e2a3b",
                 arrowprops={"arrowstyle": "->", "color": "#5d6b7e"})
    eje.set_xlim(-96, -72)
    eje.set_ylim(-5.2, 3.0)
    eje.set_aspect("equal")
    eje.set_xlabel("longitud")
    eje.set_ylabel("latitud")
    eje.set_title("Ecuador y las franjas UTM (límites: INEC 2012)", fontsize=12, color="#5d6b7e")
    for borde in eje.spines.values():
        borde.set_visible(False)
    return fig


def snow_anotado():
    """Recorte del mapa original de Snow (dominio público) con la bomba de Broad Street señalada."""
    from matplotlib.patches import Circle
    from PIL import Image

    original = Path(__file__).resolve().parents[1] / "referencias" / "r" / "1_Introduccion" / "snow_mapa_colera_1854.jpg"
    x0, y0, x1, y1 = 420, 380, 1320, 1040                     # zona central del brote (píxeles)
    recorte = Image.open(original).convert("L").crop((x0, y0, x1, y1))
    fig, eje = plt.subplots(figsize=(9, 6.6))
    eje.imshow(recorte, cmap="gray")
    bomba = (900 - x0, 683 - y0)
    eje.add_patch(Circle(bomba, 150, color="#c0392b", alpha=0.14))
    eje.add_patch(Circle(bomba, 150, fill=False, color="#c0392b", lw=3))
    eje.add_patch(Circle(bomba, 13, color="#c0392b"))
    eje.annotate("Bomba de Broad Street:\nlas muertes se amontonan a su alrededor", bomba, (430, 45),
                 fontsize=13, fontweight="bold", color="#c0392b",
                 bbox={"boxstyle": "round", "fc": "white", "ec": "#c0392b"},
                 arrowprops={"arrowstyle": "->", "color": "#c0392b", "lw": 2})
    for otra in [(520 - x0, 573 - y0), (975 - x0, 1012 - y0), (1260 - x0, 915 - y0)]:
        eje.add_patch(Circle(otra, 13, color="#2f5d8a"))
    eje.annotate("Otras bombas:\ncasi sin muertes", (975 - x0, 1012 - y0), (650, 600), fontsize=12,
                 fontweight="bold", color="#2f5d8a", bbox={"boxstyle": "round", "fc": "white", "ec": "#2f5d8a"},
                 arrowprops={"arrowstyle": "->", "color": "#2f5d8a", "lw": 2})
    eje.text(10, 650, "▮ cada barrita negra = una muerte", fontsize=12, color="#1e2a3b",
             bbox={"boxstyle": "round", "fc": "white", "ec": "#8a96a8"})
    eje.set_axis_off()
    return fig


def mapa_piezas():
    """Un mapa real por dentro: subcircuito Iñaquito 3 (La Carolina, Quito) con sus cuatro piezas.

    1 geometrías (punto, línea, polígono) · 2 atributos · 3 latitud y longitud · 4 sistema de coordenadas.
    """
    from geoia import operaciones as go

    sub = go.cargar_subcircuitos()
    zona = sub[sub["codigo_subcircuito"] == "17D05C10S03"].to_crs(4326)
    poligono = zona.geometry.iloc[0]
    vias = go.cargar_osm("vias").to_crs(4326)
    vias = vias[vias.tipo_via.isin(["primary", "secondary"]) & vias.intersects(poligono)].clip(zona)
    upc = go.cargar_osm("upc").to_crs(4326)
    upc = upc[upc.intersects(poligono)]
    salud = go.cargar_osm("hospitales").to_crs(4326)
    salud = salud[salud.intersects(poligono)]
    carolina = upc[upc.nombre == "UPC La Carolina"].geometry.iloc[0]

    fig, eje = plt.subplots(figsize=(9.4, 7.0))
    zona.plot(ax=eje, color="#e7f1ec", edgecolor="#3d7d5e", linewidth=2.2, zorder=1)
    vias.plot(ax=eje, color="#8a96a8", linewidth=1.6, zorder=2)
    salud.plot(ax=eje, color="#c0392b", markersize=70, zorder=4, edgecolor="white")
    upc.plot(ax=eje, color="#2f5d8a", markersize=70, zorder=4, edgecolor="white")

    caja = {"boxstyle": "round,pad=0.4", "fc": "white", "ec": "#c9d3df"}
    flecha = {"arrowstyle": "->", "color": "#5d6b7e", "lw": 1.2}
    xmin, ymin, xmax, ymax = zona.total_bounds
    ancho, alto = xmax - xmin, ymax - ymin

    # 1 · geometrías: polígono, línea y puntos
    eje.annotate("1 · Polígono: el subcircuito", (xmin + 0.25 * ancho, ymax - 0.12 * alto),
                 (xmin - 0.02 * ancho, ymax + 0.09 * alto), fontsize=11, color="#3d7d5e",
                 fontweight="bold", arrowprops=flecha, bbox=caja, zorder=5)
    from shapely import Point
    punto_via = vias.geometry.union_all().interpolate(                # punto de vía junto al centro
        vias.geometry.union_all().project(Point(xmin + 0.62 * ancho, ymin + 0.62 * alto)))
    eje.annotate("1 · Línea: una avenida", (punto_via.x, punto_via.y), (xmax + 0.05 * ancho, ymax + 0.02 * alto),
                 fontsize=11, color="#5d6b7e", fontweight="bold", arrowprops=flecha, bbox=caja, zorder=5)
    clinica = salud.geometry.iloc[-1]
    eje.annotate("1 · Puntos: UPC (azul)\n      y clínicas (rojo)", (clinica.x, clinica.y),
                 (xmax + 0.05 * ancho, ymin + 0.30 * alto), fontsize=11, color="#c0392b",
                 fontweight="bold", arrowprops=flecha, bbox=caja, zorder=5)

    # 2 · atributos y 3 · latitud y longitud de la UPC La Carolina
    eje.annotate("2 · Atributos\nnombre: UPC La Carolina\ntipo:   policía\norigen: OpenStreetMap",
                 (carolina.x, carolina.y), (xmin - 0.62 * ancho, ymin + 0.58 * alto), fontsize=10.5,
                 family="monospace", color="#1e2a3b", arrowprops=flecha, bbox=caja, zorder=5)
    eje.annotate(f"3 · Dónde está\nlatitud:  {carolina.y:.4f}\nlongitud: {carolina.x:.4f}",
                 (carolina.x, carolina.y), (xmin - 0.62 * ancho, ymin + 0.18 * alto), fontsize=10.5,
                 family="monospace", color="#1e2a3b", arrowprops=flecha, bbox=caja, zorder=5)

    # 4 · sistema de coordenadas
    eje.text(0.99, 0.01, "4 · SRC: EPSG:4326 (latitud y longitud)", transform=eje.transAxes, ha="right",
             va="bottom", fontsize=10.5, color="#b9802f", fontweight="bold", bbox=caja, zorder=5)

    eje.set_xlim(xmin - 0.65 * ancho, xmax + 0.75 * ancho)
    eje.set_ylim(ymin - 0.12 * alto, ymax + 0.18 * alto)
    eje.set_aspect("equal")
    eje.set_xlabel("longitud (al oeste: negativa)", color="#5d6b7e")
    eje.set_ylabel("latitud (al sur: negativa)", color="#5d6b7e")
    eje.tick_params(labelsize=9, colors="#5d6b7e")
    eje.grid(color="#dfe4ec", lw=0.6, zorder=0)
    eje.set_title("Un mapa por dentro · subcircuito Iñaquito 3, La Carolina, Quito\n"
                  "Vías y puntos: © colaboradores de OpenStreetMap · subcircuito: SEMPLADES",
                  fontsize=10, color="#5d6b7e")
    for borde in eje.spines.values():
        borde.set_visible(False)
    return fig


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    cafeterias = gi.crear_cafeterias()
    figuras = {
        "cafeterias_puntos": gi.dibujar_cafeterias(cafeterias, "puntos"),
        "cafeterias_zona": gi.dibujar_cafeterias(cafeterias, "zona"),
        "mapa_piezas": mapa_piezas(),
        "franjas_utm": franjas_utm(),
        "snow_anotado": snow_anotado(),
    }
    for nombre, figura in figuras.items():
        ruta = CARPETA / f"{nombre}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", pil_kwargs={"quality": 82})
        print(f"✔ {ruta.name} ({ruta.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
