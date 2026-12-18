"""Genera las figuras de la presentación del módulo 07 con las funciones de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_07.py                  # todas
    python presentaciones/figuras_07.py cajeros_grupos   # solo una

Usa los mismos ayudantes de fondo que figuras_06.py y guarda JPEG livianos en
presentaciones/07_estadistica/figuras/. Todos los números de las figuras se calculan aquí.
"""

import functools
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import esda  # noqa: E402
import geopandas as gpd  # noqa: E402
import libpysal  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.patheffects import withStroke  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from sklearn.cluster import DBSCAN, HDBSCAN  # noqa: E402
from sklearn.neighbors import NearestNeighbors  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figuras_06 import MERCATOR, _credito, _fondo_osm  # noqa: E402

from geoia import estadistica as ge  # noqa: E402
from geoia import tratamiento as gt  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "07_estadistica" / "figuras"
TINTA, SUAVE, GRIS = "#1e2a3b", "#5d6b7e", "#d5dae2"
AZUL, ROJO = "#2c5d8a", "#c0392b"
CLASES = {"Alto-Alto": "#d7191c", "Bajo-Bajo": "#2c7bb6", "Alto-Bajo": "#fdae61", "Bajo-Alto": "#abd9e9",
          "Caliente": "#d7191c", "Fría": "#2c7bb6", "No significativa": "#e3e7ec"}
# Colores de los seis grupos más grandes; los demás van en azul oscuro y el ruido en gris
GRUPOS = ["#d1495b", "#2b7a8b", "#e0a100", "#6a4c93", "#3d9a50", "#e07a3f"]
QUITO_ENTERO = (-78.585, -0.345, -78.445, -0.075)


# ══════════════════════════════════════════════════════════════════════════════
# Datos y ayudas de dibujo
# ══════════════════════════════════════════════════════════════════════════════

@functools.cache
def _cajeros_quito() -> gpd.GeoDataFrame:
    """Los cajeros de Quito urbano, uno por cajero, en metros (igual que el cuaderno §5.3)."""
    registros = gt.cargar_cajeros()
    cajeros = registros.drop_duplicates(subset="id_cajero")
    quito = ge.densidad_quito("zona").union_all()
    cajeros = cajeros[cajeros.within(quito)]
    return cajeros.to_crs(32717)


@functools.cache
def _contorno_quito() -> gpd.GeoSeries:
    """El borde de Quito urbano, sin las rendijas que hay entre sector y sector."""
    figura = ge.densidad_quito("zona").to_crs(32717).buffer(60).union_all().buffer(-60)
    partes = figura.geoms if hasattr(figura, "geoms") else [figura]
    return gpd.GeoSeries([Polygon(max(partes, key=lambda p: p.area).exterior)], crs=32717)


def _xy(capa: gpd.GeoDataFrame) -> np.ndarray:
    return np.column_stack([capa.geometry.x, capa.geometry.y])


@functools.cache
def _parroquias() -> gpd.GeoDataFrame:
    """Las parroquias con su tasa, en metros y con bordes livianos para dibujar."""
    zonas = ge.tasa_por_parroquia().to_crs(32717)
    zonas["geometry"] = zonas.simplify(400)
    return zonas


# Cuánto se corre cada nombre (en metros) para que no se encimen en el mapa
MOVER = {"Quito": (-3_000, 0), "Guangopolo": (-1_200, 600), "Nayón": (1_800, 3_200), "Cumbayá": (-600, -800), "Tumbaco": (1_600, -5_200), "Conocoto": (1_500, -1_500), "Alangasí": (2_500, -800)}
NOMBRES = {"Calderon": "Calderón", "Cumbaya": "Cumbayá", "Nayon": "Nayón", "Alangasi": "Alangasí"}


@functools.cache
def _pichincha() -> gpd.GeoDataFrame:
    """Las 61 parroquias de Pichincha con su densidad (personas por hectárea), como en el cuaderno §2.1."""
    zonas = ge.tasa_por_parroquia()
    zonas = zonas[zonas["provincia"] == "PICHINCHA"].to_crs(32717)
    zonas["densidad"] = zonas["poblacion"] / (zonas.area / 10_000)
    zonas["nombre"] = zonas["nombre_visible"].str.split(" (", regex=False).str[0].replace(NOMBRES)
    return zonas.set_index("nombre")


def _siete() -> gpd.GeoDataFrame:
    """Las siete parroquias del cuaderno §2.1."""
    siete = _pichincha().loc[["Quito", "Calderón", "Conocoto", "Cumbayá", "Nayón", "Tumbaco", "Pifo"]].copy()
    siete["densidad"] = siete["densidad"].round(0)
    return siete


def _reina(zonas, forma="r"):
    pesos = libpysal.weights.Queen.from_dataframe(zonas, use_index=True)
    pesos.transform = forma
    return pesos


def _coma(numero, decimales=2) -> str:
    return f"{numero:.{decimales}f}".replace("-0.00", "0.00").replace(".", ",").replace("-", "−")


def _claro(color) -> bool:
    return sum(matplotlib.colors.to_rgb(color)) > 1.75


def _pinta_zonas(ax, zonas, colores, textos, letra=15):
    """Las parroquias, cada una con su color y su texto."""
    zonas.plot(ax=ax, color=list(colores), edgecolor="white", linewidth=2)
    for (_, fila), color, texto in zip(zonas.iterrows(), colores, textos):
        punto = fila.geometry.representative_point()
        dx, dy = MOVER.get(fila.name, (0, 0))
        tinta, halo = (TINTA, "white") if _claro(color) else ("white", TINTA)
        ax.text(punto.x + dx, punto.y + dy, texto, ha="center", va="center", fontsize=letra, fontweight="bold",
                color=tinta, linespacing=1.1, path_effects=[withStroke(linewidth=3, foreground=halo)])
    ax.set_axis_off()


def _rotulo(ax, titulo, detalle="", color=TINTA, tam=19):
    """Título arriba y detalle abajo, para leer la figura sin ir a una tabla."""
    ax.set_title(titulo, fontsize=tam, fontweight="bold", color=color, pad=12)
    if detalle:
        ax.text(0.5, -0.03, detalle, transform=ax.transAxes, ha="center", va="top", fontsize=tam - 3,
                color=TINTA, linespacing=1.45)


def _marco(ax, x, y):
    ax.set_xlim(*x)
    ax.set_ylim(*y)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for borde in ax.spines.values():
        borde.set_color(GRIS)


# ══════════════════════════════════════════════════════════════════════════════
# 1 · Qué datos tengo y qué es la autocorrelación
# ══════════════════════════════════════════════════════════════════════════════

def tipos_de_datos() -> plt.Figure:
    """Puntos, los mismos puntos agregados por zona, y una variable continua medida en estaciones."""
    from geoia import geoestadistica as gk

    cajeros = _cajeros_quito()
    zonas = ge.densidad_quito("zona").to_crs(32717)
    unidos = cajeros[["geometry"]].sjoin(zonas[["geometry"]], predicate="within")
    zonas["cajeros"] = unidos.groupby("index_right").size().reindex(zonas.index).fillna(0)
    figura, ejes = plt.subplots(1, 3, figsize=(15, 7.4), gridspec_kw={"width_ratios": [1, 1, 1.5]})
    _contorno_quito().plot(ax=ejes[0], color="#eef1f6", edgecolor=SUAVE, linewidth=0.8)
    cajeros.plot(ax=ejes[0], color=ROJO, markersize=8)
    _rotulo(ejes[0], "1 · Puntos", "Cada cajero, en su lugar")
    nombres = ["0", "hasta 5", "5 a 15", "15 a 40", "más de 40"]
    grados = pd.cut(zonas["cajeros"] / zonas["area_km2"], [-1, 0, 5, 15, 40, 100_000], labels=False)
    tonos = ["#eef1f6", "#fdd9b5", "#fba35b", "#e5601e", "#8f2d04"]
    zonas.plot(ax=ejes[1], color=[tonos[g] for g in grados], edgecolor="white", linewidth=0.3)
    ejes[1].legend(handles=[Patch(color=t, label=n) for t, n in zip(tonos, nombres)], title="cajeros por km²",
                   fontsize=12, title_fontsize=12, loc="upper left", bbox_to_anchor=(-0.15, 1), frameon=False)
    _rotulo(ejes[1], "2 · Zonas (agregado)", "Los mismos cajeros,\ncontados por zona censal")
    _parroquias().buffer(1500).to_frame("geometry").dissolve().buffer(-1500).plot(ax=ejes[2], color="#eef1f6", edgecolor=SUAVE, linewidth=0.8)
    estaciones = gk.cargar_estaciones("lluvia").to_crs(32717)
    columna = [c for c in ("valor", "lluvia", "lluvia_mm") if c in estaciones][0]
    estaciones.plot(ax=ejes[2], column=columna, cmap="Blues", markersize=80, edgecolor=TINTA, linewidth=0.6,
                    scheme="quantiles", k=5)
    _rotulo(ejes[2], "3 · Valor continuo", "La lluvia existe en todo el país,\npero solo se mide en las estaciones")
    for ax in ejes:
        ax.set_axis_off()
    figura.tight_layout()
    return figura


def tres_patrones() -> plt.Figure:
    """Las mallas del cuaderno §1.1, cada una con su I y cómo se lee."""
    figura, ejes = plt.subplots(1, 3, figsize=(15, 6))
    casos = [("ajedrez", "NEGATIVA", "Lo alto está junto a lo bajo", "#9a6a1f"),
             ("azar", "NINGUNA", "Los vecinos no dicen nada", SUAVE),
             ("agrupado", "POSITIVA", "Lo alto junto a lo alto,\nlo bajo junto a lo bajo", ROJO)]
    for ax, (patron, nombre, frase, color) in zip(ejes, casos):
        malla = ge.malla_ejemplo(patron, 10)
        valor = ge.moran_global(malla, "valor", "torre")["I"]
        malla.plot(ax=ax, column="valor", cmap="Reds", edgecolor="white", linewidth=1.2)
        ax.set_axis_off()
        _rotulo(ax, f"{nombre} · I = {_coma(valor)}", frase, color, 22)
    figura.tight_layout()
    return figura


def escala_quito() -> plt.Figure:
    """La densidad de Quito con zonas chicas y grandes: el mismo dato, otro I."""
    figura, ejes = plt.subplots(1, 2, figsize=(9.4, 8.2))
    for ax, nivel in zip(ejes, ["sector", "zona"]):
        tabla = ge.densidad_quito(nivel)
        valor = esda.Moran(tabla["densidad"], _reina(tabla.to_crs(32717)), permutations=0).I   # como el cuaderno §1.5
        print("  ", nivel, round(valor, 2))
        tabla.to_crs(32717).plot(ax=ax, column="densidad", scheme="quantiles", k=5, cmap="YlOrRd",
                                 edgecolor="white", linewidth=0.05 if nivel == "sector" else 0.4)
        ax.set_axis_off()
        cantidad = f"{len(tabla):,}".replace(",", " ")
        _rotulo(ax, f"{cantidad} {'sectores' if nivel == 'sector' else 'zonas'}", f"I = {_coma(valor)}", tam=23)
    figura.tight_layout()
    return figura


# ══════════════════════════════════════════════════════════════════════════════
# 2 · Vecinos y matriz de pesos
# ══════════════════════════════════════════════════════════════════════════════

def vecinos_cinco() -> plt.Figure:
    """Torre, alfil, reina, k vecinos y distancia, dibujados alrededor de una zona."""
    figura, ejes = plt.subplots(1, 5, figsize=(17, 4.4))
    lados = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    esquinas = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    casos = [("Torre", "♜", lados), ("Alfil", "♝", esquinas), ("Reina", "♛", lados + esquinas)]
    for ax, (nombre, pieza, vecinos) in zip(ejes[:3], casos):
        for x in range(-1, 2):
            for y in range(-1, 2):
                color = TINTA if (x, y) == (0, 0) else ("#8f93cc" if (x, y) in vecinos else "#e9edf3")
                ax.add_patch(plt.Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=color, edgecolor="white", linewidth=4))
        for x, y in vecinos:
            ax.annotate("", (x * 1.15, y * 1.15), (x * 0.42, y * 0.42),
                        arrowprops={"arrowstyle": "-|>", "color": TINTA, "lw": 3, "mutation_scale": 24})
        ax.text(0, -0.03, pieza, ha="center", va="center", fontsize=42, color="white", family="DejaVu Sans")
        ax.set_xlim(-1.55, 1.55)
        ax.set_ylim(-1.55, 1.55)
        _rotulo(ax, nombre, f"{len(vecinos)} vecinos", tam=22)
    puntos = np.array([[0.55, 0.4], [-0.5, 0.55], [-0.6, -0.35], [0.35, -0.7], [0.85, -0.3], [1.2, 0.95], [-1.25, 0.1], [0.1, 1.2],
                       [-1.1, 1.2], [-1.0, -1.1], [1.15, -1.1], [-0.2, -1.3], [0.8, 1.35]])
    lejos = np.hypot(*puntos.T)
    radio = 1.0
    cercanos = np.argsort(lejos)[:4]
    adentro = np.where(lejos <= radio)[0]
    for ax, quienes, nombre, pie in [(ejes[3], cercanos, "K más cercanos", "siempre k (aquí, 4)"),
                                     (ejes[4], adentro, "Distancia", f"los que caigan (aquí, {len(adentro)})")]:
        ax.add_patch(plt.Rectangle((-1.5, -1.5), 3, 3, facecolor="#f0f2f7", edgecolor="white"))
        if nombre == "Distancia":
            ax.add_patch(plt.Circle((0, 0), radio, facecolor="#8f93cc", alpha=0.25, zorder=1))
            ax.add_patch(plt.Circle((0, 0), radio, facecolor="none", edgecolor="#5a5fa8", linewidth=2.5, linestyle="--"))
        for i in quienes:
            ax.plot([0, puntos[i, 0]], [0, puntos[i, 1]], color=TINTA, linewidth=2.6)
        ax.scatter(*puntos.T, s=120, color="#b9c1ce", zorder=3)
        ax.scatter(*puntos[quienes].T, s=150, color="#5a5fa8", zorder=4)
        ax.scatter(0, 0, s=300, color=TINTA, zorder=5)
        ax.set_xlim(-1.55, 1.55)
        ax.set_ylim(-1.55, 1.55)
        _rotulo(ax, nombre, pie, tam=22)
    for ax in ejes:
        ax.set_aspect("equal")
        ax.set_axis_off()
    figura.tight_layout()
    return figura


def ajedrez_piezas() -> plt.Figure:
    """El mismo mapa de ajedrez con torre, alfil y reina: cambia el I (cuaderno §1.3)."""
    figura, ejes = plt.subplots(1, 3, figsize=(15, 6.2))
    malla = ge.malla_ejemplo("ajedrez", 10)
    lados = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    esquinas = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    casos = [("Torre", "torre", "♜", lados, "Por los lados, todos son\ndel color contrario"),
             ("Alfil", "alfil", "♝", esquinas, "En diagonal, todos son\ndel mismo color"),
             ("Reina", "reina", "♛", lados + esquinas, "Mira a los dos\ny se cancelan")]
    for ax, (nombre, criterio, pieza, pasos, frase) in zip(ejes, casos):
        valor = ge.moran_global(malla, "valor", criterio)["I"]
        for x in range(5):
            for y in range(5):
                oscuro = (x + y) % 2 == 0
                ax.add_patch(plt.Rectangle((x - 2.5, y - 2.5), 1, 1, facecolor="#7a1420" if oscuro else "#fbe3dc", edgecolor="white", linewidth=3))
        for x, y in pasos:
            ax.add_patch(plt.Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor="none", edgecolor="#e0a100", linewidth=5, zorder=4))
        ax.text(0, -0.04, pieza, ha="center", va="center", fontsize=40, color="white", family="DejaVu Sans", zorder=5)
        ax.set_xlim(-2.55, 2.55)
        ax.set_ylim(-2.55, 2.55)
        ax.set_aspect("equal")
        ax.set_axis_off()
        _rotulo(ax, f"{nombre} · I = {_coma(valor)}", frase, tam=23)
    figura.tight_layout()
    return figura


def matriz_pesos() -> plt.Figure:
    """Del mapa a la tabla de unos y ceros, y de ahí a la tabla por filas (la fila de Quito, marcada)."""
    siete = _siete()
    nombres = list(siete.index)
    vecinas = _reina(siete).neighbors["Quito"]
    figura, ejes = plt.subplots(1, 3, figsize=(19, 6.4), gridspec_kw={"width_ratios": [1.15, 1.2, 1.2]})
    colores = [TINTA if z == "Quito" else ("#8f93cc" if z in vecinas else "#e2e6ee") for z in nombres]
    _pinta_zonas(ejes[0], siete, colores, nombres, 14)
    _rotulo(ejes[0], "1 · El mapa", "Quito toca a cuatro", tam=23)
    for ax, forma, titulo, pie in [(ejes[1], "b", "2 · Unos y ceros", "1 = se tocan · 0 = no"),
                                   (ejes[2], "r", "3 · Por filas", "1 ÷ número de vecinas: cada fila suma 1")]:
        tabla, _ = _reina(siete, forma).full()
        for i in range(7):
            for j in range(7):
                valor = tabla[i, j]
                fondo = ("#5a5fa8" if i == 0 else "#c9cbe6") if valor > 0 else ("#e2e4f3" if i == 0 else "#f5f6fa")
                ax.add_patch(plt.Rectangle((j, 6 - i), 1, 1, facecolor=fondo, edgecolor="white", linewidth=2))
                texto = f"{valor:.0f}" if valor in (0, 1) else _coma(valor)
                ax.text(j + 0.5, 6.5 - i, texto, ha="center", va="center", fontsize=14,
                        color="white" if valor > 0 and i == 0 else (TINTA if valor > 0 else "#8d97a6"),
                        fontweight="bold" if valor > 0 else "normal")
            ax.text(-0.15, 6.5 - i, nombres[i], ha="right", va="center", fontsize=15, fontweight="bold", color=TINTA)
            ax.text(i + 0.5, 7.1, nombres[i], ha="left", va="bottom", rotation=40, fontsize=14, fontweight="bold", color=TINTA)
            ax.text(7.55, 6.5 - i, f"{tabla[i].sum():.0f}", ha="center", va="center", fontsize=17, color=ROJO, fontweight="bold")
        ax.text(7.55, -0.3, "suma", ha="center", va="center", fontsize=14, color=ROJO, fontweight="bold")
        ax.set_xlim(-2, 8.6)
        ax.set_ylim(-0.6, 8.7)
        ax.set_aspect("equal")
        ax.set_axis_off()
        _rotulo(ax, titulo, pie, tam=23)
    figura.tight_layout()
    return figura


def normalizar() -> plt.Figure:
    """Para qué se promedia: la suma no se puede comparar con el promedio de todas; el promedio, sí."""
    siete = _siete()
    media = siete["densidad"].mean()
    pesos = _reina(siete)
    casos = ["Quito", "Calderón", "Tumbaco"]
    figura = plt.figure(figsize=(17, 8.6))
    rejilla = figura.add_gridspec(2, 6, height_ratios=[1.25, 1], hspace=0.42, wspace=0.5)
    sumas, medias = [], []
    for k, yo in enumerate(casos):
        ax = figura.add_subplot(rejilla[0, 2 * k:2 * k + 2])
        vecinas = [z for z in siete.index if z in pesos.neighbors[yo]]
        colores = [TINTA if z == yo else ("#8f93cc" if z in vecinas else "#e9edf3") for z in siete.index]
        _pinta_zonas(ax, siete, colores, [f"{z}\n{d:.0f}" if z == yo or z in vecinas else "" for z, d in siete["densidad"].items()], 13)
        valores = siete.loc[vecinas, "densidad"]
        sumas.append(valores.sum())
        medias.append(valores.mean())
        cuenta = " + ".join(f"{v:.0f}" for v in valores)
        _rotulo(ax, f"Alrededor de {yo}", f"suma: {cuenta} = {valores.sum():.0f}\npromedio: {valores.sum():.0f} ÷ {len(vecinas)} = {_coma(valores.mean(), 1).replace(',0', '')}", tam=19)
    for lado, alturas, titulo in [(slice(0, 3), sumas, "Si SUMO: las tres pasan la línea"), (slice(3, 6), medias, "Si PROMEDIO: se ve quién sí y quién no")]:
        ax = figura.add_subplot(rejilla[1, lado])
        for i, v in enumerate(alturas):
            ax.barh(2 - i, v, color=ROJO if v > media else AZUL, height=0.62)
            ax.text(v + 1.5, 2 - i, _coma(v, 1).replace(",0", ""), va="center", fontsize=18, fontweight="bold", color=TINTA)
        ax.axvline(media, color=TINTA, linewidth=3, linestyle="--")
        ax.text(media + 1, -0.72, f"promedio de las siete: {_coma(media, 1)}", fontsize=15, fontweight="bold", color=TINTA, va="center")
        ax.set_yticks([2, 1, 0], casos, fontsize=17)
        ax.set_xlim(0, 112)
        ax.set_ylim(-1, 2.5)
        ax.set_xticks([])
        ax.spines[["top", "right", "bottom"]].set_visible(False)
        ax.set_title(titulo, fontsize=19, fontweight="bold", color=TINTA, pad=8)
    return figura


def pichincha_seis() -> plt.Figure:
    """Toda Pichincha con seis maneras de elegir vecinas, y el I que da cada una (cuaderno §2.5)."""
    zonas = _pichincha()
    W = libpysal.weights
    casos = {"Torre": W.Rook.from_dataframe(zonas, use_index=True), "Reina": W.Queen.from_dataframe(zonas, use_index=True),
             "5 más cercanas": W.KNN.from_dataframe(zonas, k=5, use_index=True)}
    for km in (10, 20, 40):
        casos[f"A menos de {km} km"] = W.DistanceBand.from_dataframe(zonas, km * 1000, use_index=True, silence_warnings=True)
    centros = zonas.centroid
    figura, ejes = plt.subplots(2, 3, figsize=(17, 9.6))
    for ax, (nombre, pesos) in zip(ejes.flat, casos.items()):
        pesos.transform = "r"
        valor = esda.Moran(zonas["densidad"], pesos, permutations=0).I
        lineas = [((centros[a].x, centros[a].y), (centros[b].x, centros[b].y)) for a, vec in pesos.neighbors.items() for b in vec]
        zonas.plot(ax=ax, color="#e9edf3", edgecolor="#b9c1ce", linewidth=0.6)
        ax.add_collection(LineCollection(lineas, colors=AZUL, linewidths=0.35 if "40" in nombre else 1.1, alpha=0.7))
        solas = centros[centros.index.isin(pesos.islands)]
        ax.scatter(solas.x, solas.y, s=60, color=ROJO, zorder=5)
        ax.set_axis_off()
        _rotulo(ax, f"{nombre} · I = {_coma(valor)}", f"{_coma(pesos.mean_neighbors, 1)} vecinas · {len(solas)} solas", tam=22)
        print("  ", nombre, round(valor, 2), round(pesos.mean_neighbors, 1), len(solas))
    figura.tight_layout(h_pad=1.5)
    return figura


def parroquias_seis() -> plt.Figure:
    """Las mismas parroquias con seis reglas de vecindad; en rojo, las que se quedan sin vecinas."""
    zonas = _parroquias()
    completas = ge.tasa_por_parroquia()
    centros = np.column_stack([zonas.centroid.x, zonas.centroid.y])
    casos = [("Torre", {"criterio": "torre"}), ("Reina", {"criterio": "reina", "tolerancia_m": 0}),
             ("Reina + 10 m de tolerancia", {"criterio": "reina"}), ("5 más cercanas", {"criterio": "knn", "k": 5}),
             ("A menos de 10 km", {"criterio": "distancia", "metros": 10_000}),
             ("A menos de 30 km", {"criterio": "distancia", "metros": 30_000})]
    figura, ejes = plt.subplots(2, 3, figsize=(17, 10.2))
    for ax, (nombre, regla) in zip(ejes.flat, casos):
        pesos, _ = ge.pesos_espaciales(completas, **regla)
        valor = ge.moran_global(**regla)["I"]
        lineas = [(centros[i], centros[j]) for i, vec in pesos.neighbors.items() for j in vec]
        zonas.plot(ax=ax, color="#e9edf3", edgecolor="white", linewidth=0.3)
        ax.add_collection(LineCollection(lineas, colors=AZUL, linewidths=0.3 if "30" in nombre else 0.8, alpha=0.6))
        solas = np.array(pesos.islands, dtype=int)
        if len(solas):
            ax.scatter(*centros[solas].T, s=26 if len(solas) > 20 else 110, color=ROJO, zorder=5)
        media = np.mean(list(pesos.cardinalities.values()))
        ax.set_axis_off()
        _rotulo(ax, nombre, f"{_coma(media, 1)} vecinas en promedio · {len(solas)} islas\nI de Moran = {_coma(valor)}", tam=21)
    figura.tight_layout(h_pad=2)
    return figura


# ══════════════════════════════════════════════════════════════════════════════
# 3 · Moran
# ══════════════════════════════════════════════════════════════════════════════

def _partes_moran():
    siete = _siete()
    z = siete["densidad"] - siete["densidad"].mean()
    vecinas = pd.Series(libpysal.weights.lag_spatial(_reina(siete), z), index=z.index)
    return siete, z, vecinas


def moran_yo() -> plt.Figure:
    """Paso 1: de dónde sale el promedio (22,9) y cuánto se aleja cada parroquia."""
    siete, z, _ = _partes_moran()
    media = siete["densidad"].mean()
    figura, ejes = plt.subplots(1, 2, figsize=(17, 6.6), gridspec_kw={"width_ratios": [1, 1.75]})
    _pinta_zonas(ejes[0], siete, [CLASES["Alto-Alto"] if v > 0 else CLASES["Bajo-Bajo"] for v in z],
                 [f"{a}\n{d:.0f}" for a, d in siete["densidad"].items()], 14)
    _rotulo(ejes[0], "El dato: personas por hectárea", "rojo: más que el promedio · azul: menos", tam=19)
    ax = ejes[1]
    for i, (zona, d) in enumerate(siete["densidad"].items()):
        color = CLASES["Alto-Alto"] if d > media else CLASES["Bajo-Bajo"]
        ax.bar(i, d, color="#dde2ea", width=0.62)
        ax.annotate("", (i, d), (i, media), arrowprops={"arrowstyle": "-|>", "color": color, "lw": 5, "mutation_scale": 22})
        signo = "+" if d > media else ""
        ax.text(i, d + 1.2 if d > media else d - 3.6, signo + _coma(d - media, 1), ha="center", fontsize=20, fontweight="bold", color=color) if zona not in ("Pifo", "Tumbaco", "Nayón", "Cumbayá") else \
            ax.text(i, media + 1.6, _coma(d - media, 1), ha="center", fontsize=20, fontweight="bold", color=color)
    ax.axhline(media, color=TINTA, linewidth=3, linestyle="--")
    ax.text(6.45, media + 7, f"promedio\n{_coma(media, 1)}", ha="right", fontsize=18, fontweight="bold", color=TINTA)
    ax.set_xticks(range(7), [f"{a}\n{d:.0f}" for a, d in siete["densidad"].items()], fontsize=17, fontweight="bold")
    ax.set_yticks([])
    ax.set_ylim(0, 56)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_title("Yo = la flecha: cuánto me alejo del promedio", fontsize=20, fontweight="bold", color=TINTA, pad=10)
    figura.tight_layout()
    return figura


def _ejes_moran(ax, limite=34):
    """El fondo del diagrama de Moran: cuatro esquinas con su nombre."""
    for x, y, clase, fuerza in [(0, 0, "Alto-Alto", 0.10), (-limite, -limite, "Bajo-Bajo", 0.12), (0, -limite, "Alto-Bajo", 0.2), (-limite, 0, "Bajo-Alto", 0.25)]:
        ax.add_patch(plt.Rectangle((x, y), limite, limite, facecolor=CLASES[clase], alpha=fuerza, zorder=0))
        ax.text(x + (limite - 1 if x == 0 else 1), y + (limite - 2 if y == 0 else 2), clase.upper(), fontsize=14, fontweight="bold",
                color=SUAVE, ha="right" if x == 0 else "left", va="center")
    ax.axhline(0, color=SUAVE, linewidth=1)
    ax.axvline(0, color=SUAVE, linewidth=1)
    ax.set_xlim(-limite, limite)
    ax.set_ylim(-limite, limite)
    ax.set_aspect("equal")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=12)


def moran_punto() -> plt.Figure:
    """Paso 2: cómo una parroquia se vuelve un punto del diagrama (Calderón y Tumbaco)."""
    siete, z, vecinas = _partes_moran()
    pesos = _reina(siete)
    figura, ejes = plt.subplots(1, 4, figsize=(20, 5.9), gridspec_kw={"width_ratios": [0.9, 1.1, 0.9, 1.1]})
    for k, (yo, clase) in enumerate([("Calderón", "Alto-Alto"), ("Tumbaco", "Bajo-Bajo")]):
        suyas = pesos.neighbors[yo]
        mapa, ax = ejes[2 * k], ejes[2 * k + 1]
        colores = [CLASES[clase] if a == yo else ("#8f93cc" if a in suyas else "#e9edf3") for a in siete.index]
        _pinta_zonas(mapa, siete, colores, [f"{a}\n{d:.0f}" if a == yo or a in suyas else "" for a, d in siete["densidad"].items()], 14)
        _rotulo(mapa, f"{yo} en el mapa", tam=20)
        _ejes_moran(ax)
        ax.annotate("", (z[yo], 0), (0, 0), arrowprops={"arrowstyle": "-|>", "color": ROJO, "lw": 4, "mutation_scale": 20})
        ax.annotate("", (z[yo], vecinas[yo]), (z[yo], 0), arrowprops={"arrowstyle": "-|>", "color": "#5a5fa8", "lw": 4, "mutation_scale": 20, "shrinkB": 8})
        ax.scatter(z[yo], vecinas[yo], s=330, color=CLASES[clase], edgecolor=TINTA, linewidth=2, zorder=5)
        lado, signo = (1, "+") if z[yo] > 0 else (-1, "")
        ax.text(z[yo] / 2, -3 * lado, f"① {signo}{_coma(z[yo], 1)}", ha="center", va="center", fontsize=18, fontweight="bold", color=ROJO)
        ax.text(z[yo] + 2 * lado, vecinas[yo] / 2, f"② {signo}{_coma(vecinas[yo], 1)}", fontsize=18, fontweight="bold", color="#5a5fa8",
                va="center", ha="left" if lado > 0 else "right")
        ax.text(z[yo] - 2.6 * lado, vecinas[yo] + 0.3, yo, fontsize=17, fontweight="bold", color=TINTA, ha="right" if lado > 0 else "left", va="center")
        ax.set_xlabel("① yo", fontsize=17, color=ROJO, fontweight="bold")
        ax.set_ylabel("② mis vecinas", fontsize=17, color="#5a5fa8", fontweight="bold", labelpad=-4)
        _rotulo(ax, f"{yo} en el diagrama", tam=20)
    figura.tight_layout()
    return figura


def moran_cuadrantes() -> plt.Figure:
    """El diagrama de Moran de las siete parroquias y, al lado, el mapa con esos colores."""
    siete, z, vecinas = _partes_moran()
    clases = [("Alto" if a > 0 else "Bajo") + "-" + ("Alto" if b > 0 else "Bajo") for a, b in zip(z, vecinas)]
    figura, ejes = plt.subplots(1, 2, figsize=(15.5, 6.9))
    ax = ejes[0]
    _ejes_moran(ax)
    pendiente = (z * vecinas).sum() / (z ** 2).sum()
    ax.plot([-34, 34], [-34 * pendiente, 34 * pendiente], color=TINTA, linewidth=2.5, linestyle="--")
    lugares = {"Quito": (0, -3.6, "center"), "Calderón": (-1.6, 0, "right"), "Conocoto": (1.6, 0, "left"), "Cumbayá": (1.4, -3, "left"),
               "Nayón": (-1.6, 1.5, "right"), "Tumbaco": (1.8, -1, "left"), "Pifo": (0, -4, "center")}
    for zona, clase in zip(siete.index, clases):
        ax.scatter(z[zona], vecinas[zona], s=240, color=CLASES[clase], edgecolor=TINTA, linewidth=1.3, zorder=4)
        dx, dy, lado = lugares[zona]
        ax.text(z[zona] + dx, vecinas[zona] + dy, zona, fontsize=16, fontweight="bold", color=TINTA, va="center", ha=lado, zorder=5)
    ax.set_xlabel("① yo:  ← menos gente · más gente →", fontsize=16, color=ROJO, fontweight="bold")
    ax.set_ylabel("② mis vecinas", fontsize=16, color="#5a5fa8", fontweight="bold")
    ax.set_title(f"La inclinación de la recta es el I: {_coma(pendiente)}", fontsize=20, fontweight="bold", pad=12)
    _pinta_zonas(ejes[1], siete, [CLASES[c] for c in clases], [f"{a}\n{d:.0f}" for a, d in siete["densidad"].items()], 14)
    _rotulo(ejes[1], "Las mismas, en el mapa", "Personas por hectárea · promedio: 22,9", tam=20)
    figura.tight_layout()
    return figura


def barajar_mapas() -> plt.Figure:
    """El mapa verdadero y tres con las mismas siete densidades repartidas al azar, cada uno con su I."""
    siete, z, _ = _partes_moran()
    pesos = _reina(siete)
    generador = np.random.default_rng(1)
    figura, ejes = plt.subplots(1, 4, figsize=(20, 6.2))
    for k, ax in enumerate(ejes):
        orden = np.arange(7) if k == 0 else generador.permutation(7)
        yo = z.values[orden]
        indice = (yo * libpysal.weights.lag_spatial(pesos, yo)).sum() / (yo ** 2).sum()
        colores = [plt.get_cmap("Reds")(0.06 + 0.8 * d / 48) for d in siete["densidad"].values[orden]]
        _pinta_zonas(ax, siete, colores, [f"{d:.0f}" for d in siete["densidad"].values[orden]], 19)
        _rotulo(ax, "El verdadero" if k == 0 else f"Barajado {k}", tam=22, color=ROJO if k == 0 else SUAVE)
        ax.text(0.5, -0.1, f"I = {_coma(indice)}", transform=ax.transAxes, ha="center", fontsize=30, fontweight="bold", color=ROJO if k == 0 else SUAVE)
        print("   ", k, round(indice, 2))
    figura.tight_layout()
    return figura


def moran_barajar() -> plt.Figure:
    """El histograma de los 999 I que da el azar, con el real marcado (igual que el cuaderno §3.2)."""
    siete, z, vecinas = _partes_moran()
    pesos = _reina(siete)
    real = (z * vecinas).sum() / (z ** 2).sum()
    generador = np.random.default_rng(1)
    azar = []
    for _ in range(999):
        barajado = generador.permutation(z.values)
        azar.append((barajado * libpysal.weights.lag_spatial(pesos, barajado)).sum() / (barajado ** 2).sum())
    azar = np.array(azar)
    mayores = azar >= real - 1e-9
    print("   barajadas iguales o mayores:", int(mayores.sum()))
    figura, ax = plt.subplots(figsize=(10, 6))
    cortes = np.linspace(-0.8, 0.7, 31)
    ax.hist(azar[~mayores], bins=cortes, color="#b8c2d0", edgecolor="white")
    ax.hist(azar[mayores], bins=cortes, color=ROJO, edgecolor="white")
    ax.axvline(real, color=ROJO, linewidth=3)
    alto = ax.get_ylim()[1] * 1.2
    ax.set_ylim(0, alto)
    ax.text(real - 0.02, alto * 0.97, f"nuestro mapa\nI = {_coma(real)}", fontsize=20, fontweight="bold", color=ROJO, va="top", ha="right")
    ax.text(-0.8, alto * 0.97, "999 mapas\nbarajados", fontsize=20, fontweight="bold", color=SUAVE, va="top")
    ax.set_xlabel("I de Moran de cada mapa barajado", fontsize=17)
    ax.set_ylabel("cuántos mapas", fontsize=17)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=14)
    figura.tight_layout()
    return figura


def moran_parroquias() -> plt.Figure:
    """Tres mapas del curso con su I: el conteo, la tasa y la tasa de robos a personas."""
    robos = ge.tasa_por_parroquia("ROBO A PERSONAS").to_crs(32717)
    robos["geometry"] = robos.simplify(400)
    casos = [("Conteo de incidentes", _parroquias(), "incidentes", {"variable": "incidentes"}),
             ("Tasa de incidentes", _parroquias(), "tasa", {}),
             ("Tasa de robos a personas", robos, "tasa", {"tipo_delito": "ROBO A PERSONAS"})]
    figura, ejes = plt.subplots(1, 3, figsize=(17, 6.8))
    tonos = plt.get_cmap("YlOrRd")(np.linspace(0.08, 0.95, 5))
    for ax, (nombre, zonas, columna, opciones) in zip(ejes, casos):
        prueba = ge.moran_global(**opciones)
        grupo = pd.qcut(zonas[columna].rank(method="first"), 5, labels=False)
        zonas.plot(ax=ax, color=tonos[grupo], edgecolor="white", linewidth=0.15)
        ax.set_axis_off()
        lectura = "podría ser azar" if prueba["p_valor"] >= 0.05 else "se agrupa"
        _rotulo(ax, nombre, tam=22)
        ax.text(0.5, -0.07, f"I de Moran = {_coma(prueba['I'])}", transform=ax.transAxes, ha="center", fontsize=28, fontweight="bold",
                color=SUAVE if prueba["p_valor"] >= 0.05 else ROJO)
        ax.text(0.5, -0.15, f"p = {_coma(prueba['p_valor'], 3)} · {lectura}", transform=ax.transAxes, ha="center", fontsize=19, color=TINTA)
    figura.tight_layout()
    return figura


# ══════════════════════════════════════════════════════════════════════════════
# 4 · LISA y Getis-Ord
# ══════════════════════════════════════════════════════════════════════════════

def _ciudad_juguete() -> gpd.GeoDataFrame:
    """Una ciudad inventada de 7 × 7: un foco alto, un rincón bajo y una zona alta suelta en ese rincón."""
    valores = np.array([
        [20, 19, 21, 22, 34, 38, 37],
        [21, 20, 18, 24, 36, 40, 39],
        [19, 22, 20, 21, 33, 37, 36],
        [18, 20, 21, 19, 22, 23, 21],
        [6, 5, 7, 17, 20, 19, 22],
        [5, 34, 6, 18, 21, 20, 19],
        [4, 6, 5, 19, 20, 22, 21]], dtype=float)
    filas = [{"valor": valores[f, c], "geometry": box(c, 6 - f, c + 1, 7 - f)} for f in range(7) for c in range(7)]
    return gpd.GeoDataFrame(filas)


def tres_preguntas() -> plt.Figure:
    """El mismo mapa inventado con tres preguntas: Moran, LISA y Getis-Ord."""
    ciudad = _ciudad_juguete()
    pesos = libpysal.weights.Queen.from_dataframe(ciudad, use_index=False)
    pesos.transform = "r"
    moran = esda.Moran(ciudad["valor"], pesos)
    lisa = esda.Moran_Local(ciudad["valor"], pesos, permutations=9999, seed=1)
    pesos.transform = "b"
    gi = esda.G_Local(ciudad["valor"], pesos, star=True, permutations=9999, seed=1)
    nombres = {1: "Alto-Alto", 2: "Bajo-Alto", 3: "Bajo-Bajo", 4: "Alto-Bajo"}
    clase_lisa = [nombres[q] if p < 0.05 else "No significativa" for q, p in zip(lisa.q, lisa.p_sim)]
    clase_gi = [("Caliente" if zeta > 0 else "Fría") if p < 0.05 else "No significativa" for zeta, p in zip(gi.Zs, gi.p_sim)]
    tonos = [plt.get_cmap("Reds")(0.05 + 0.8 * (v - 4) / 36) for v in ciudad["valor"]]
    figura, ejes = plt.subplots(1, 4, figsize=(18, 6))
    paneles = [(tonos, "El mapa", "Un foco alto, un rincón bajo\ny una zona alta suelta: 34"),
               (["#c9cbe6"] * 49, "Moran", "¿Hay patrón?\nUn número para todo el mapa"),
               ([CLASES[c] for c in clase_lisa], "LISA", "¿Me parezco a mis vecinas?\nUna respuesta por zona"),
               ([CLASES[c] for c in clase_gi], "Getis-Ord Gi*", "¿Mi grupo suma mucho o poco?\nYo y mis vecinas, juntas")]
    for k, (ax, (colores, titulo, pie)) in enumerate(zip(ejes, paneles)):
        for (_, fila), color in zip(ciudad.iterrows(), colores):
            x, y = fila.geometry.bounds[:2]
            ax.add_patch(plt.Rectangle((x, y), 1, 1, facecolor=color, edgecolor="white", linewidth=2))
            if k != 1:
                ax.text(x + 0.5, y + 0.5, f"{fila['valor']:.0f}", ha="center", va="center", fontsize=15,
                        color=TINTA if _claro(color) else "white")
        if k == 1:
            ax.text(3.5, 3.5, f"I = {_coma(moran.I)}", ha="center", va="center", fontsize=42, fontweight="bold", color=TINTA)
        else:
            ax.add_patch(plt.Rectangle((1, 1), 1, 1, facecolor="none", edgecolor=TINTA, linewidth=4.5, zorder=5))
        ax.set_xlim(-0.1, 7.1)
        ax.set_ylim(-0.1, 7.1)
        ax.set_aspect("equal")
        ax.set_axis_off()
        _rotulo(ax, titulo, pie, tam=22)
    figura.tight_layout()
    print("   la suelta:", clase_lisa[36], "/", clase_gi[36], "· I", round(moran.I, 2), "p", moran.p_sim)
    print("  ", pd.Series(clase_lisa).value_counts().to_dict(), pd.Series(clase_gi).value_counts().to_dict())
    return figura


def _locales_pichincha():
    """LISA y Gi* de la densidad de Pichincha, como en el cuaderno §4.1 y §4.4."""
    zonas = _pichincha().copy()
    pesos = _reina(zonas)
    lisa = esda.Moran_Local(zonas["densidad"], pesos, permutations=999, seed=1)
    nombres = {1: "Alto-Alto", 2: "Bajo-Alto", 3: "Bajo-Bajo", 4: "Alto-Bajo"}
    zonas["lisa"] = [nombres[q] if p < 0.05 else "No significativa" for q, p in zip(lisa.q, lisa.p_sim)]
    pesos.transform = "b"
    gi = esda.G_Local(zonas["densidad"], pesos, star=True, permutations=999, seed=1)
    zonas["getis"] = [("Caliente" if v > 0 else "Fría") if p < 0.05 else "No significativa" for v, p in zip(gi.Zs, gi.p_sim)]
    return zonas


def getis_cuadras() -> plt.Figure:
    """Getis-Ord en la ciudad inventada: lo que suma una cuadra de 3 × 3 contra lo que le tocaría."""
    ciudad = _ciudad_juguete()
    media = ciudad["valor"].mean()
    figura, ejes = plt.subplots(1, 3, figsize=(16, 6.8))
    for ax, fila_c, col_c, clase, titulo in [(ejes[0], 1, 5, "Caliente", "Suma MUCHO → caliente"), (ejes[1], 3, 3, "No significativa", "Suma LO NORMAL → gris"),
                                             (ejes[2], 5, 1, "Fría", "Suma POCO → fría")]:
        grupo = []
        for i, valor in enumerate(ciudad["valor"]):
            f, c = divmod(i, 7)
            dentro = abs(f - fila_c) <= 1 and abs(c - col_c) <= 1
            if dentro:
                grupo.append(valor)
            fondo = (CLASES[clase] if clase != "No significativa" else "#c3cad5") if dentro else "#f3f5f9"
            ax.add_patch(plt.Rectangle((c, 6 - f), 1, 1, facecolor=fondo, edgecolor="white", linewidth=2))
            ax.text(c + 0.5, 6.5 - f, f"{valor:.0f}", ha="center", va="center", fontsize=17, fontweight="bold" if dentro else "normal",
                    color=("white" if clase != "No significativa" else TINTA) if dentro else "#a9b2bf")
        ax.add_patch(plt.Rectangle((col_c - 1, 5 - fila_c), 3, 3, facecolor="none", edgecolor=TINTA, linewidth=3.5))
        ax.add_patch(plt.Rectangle((col_c, 6 - fila_c), 1, 1, facecolor="none", edgecolor=TINTA, linewidth=3.5))
        ax.set_xlim(-0.1, 7.1)
        ax.set_ylim(-0.1, 7.1)
        ax.set_aspect("equal")
        ax.set_axis_off()
        _rotulo(ax, titulo, f"la cuadra suma {sum(grupo):.0f}\nle tocaría: 9 × {_coma(media, 1)} = {9 * media:.0f}", tam=22)
    figura.tight_layout()
    return figura


def lisa_cuenta() -> plt.Figure:
    """LISA de Guangopolo: en el mapa y en el diagrama de Moran de las 61 parroquias."""
    zonas = _pichincha()
    pesos = _reina(zonas)
    vecinas = pesos.neighbors["Guangopolo"]
    grupo = zonas.loc[["Guangopolo", *vecinas]]
    yo = zonas["densidad"] - zonas["densidad"].mean()
    ellas = pd.Series(libpysal.weights.lag_spatial(pesos, yo), index=yo.index)
    figura, ejes = plt.subplots(1, 2, figsize=(14, 6.8))
    _pinta_zonas(ejes[0], grupo, [CLASES["Bajo-Alto"]] + ["#8f93cc"] * len(vecinas), [f"{a}\n{d:.0f}" for a, d in grupo["densidad"].items()], 13)
    grupo.iloc[[0]].boundary.plot(ax=ejes[0], color=TINTA, linewidth=4)
    _rotulo(ejes[0], "En el mapa", f"ella: {_coma(grupo['densidad'].iloc[0], 1)} · sus vecinas: {_coma(zonas.loc[vecinas, 'densidad'].mean(), 1)}", tam=20)
    ax = ejes[1]
    _ejes_moran(ax, 45)
    ax.scatter(yo, ellas, s=45, color="#9aa5b4", zorder=3)
    ax.scatter(yo["Guangopolo"], ellas["Guangopolo"], s=300, color=CLASES["Bajo-Alto"], edgecolor=TINTA, linewidth=2, zorder=5)
    ax.text(yo["Guangopolo"] - 3, ellas["Guangopolo"] + 1, "Guangopolo", fontsize=16, fontweight="bold", ha="right", va="center", color=TINTA)
    ax.text(yo["Quito"], ellas["Quito"] + 3, "Quito", fontsize=14, ha="center", color=TINTA)
    ax.set_xlabel("① yo", fontsize=17, color=ROJO, fontweight="bold")
    ax.set_ylabel("② mis vecinas", fontsize=17, color="#5a5fa8", fontweight="bold")
    _rotulo(ax, "En el diagrama: 61 parroquias", tam=20)
    figura.tight_layout()
    return figura


def lisa_y_getis_cuenta() -> plt.Figure:
    """Guangopolo con cada método: LISA la compara con sus vecinas; Gi* la junta con ellas."""
    zonas = _pichincha()
    vecinas = _reina(zonas).neighbors["Guangopolo"]
    grupo = zonas.loc[["Guangopolo", *vecinas]]
    media = zonas["densidad"].mean()
    figura, ejes = plt.subplots(1, 2, figsize=(15, 7.2))
    textos = [f"{z}\n{d:.0f}" for z, d in grupo["densidad"].items()]
    pies = [f"ella {_coma(grupo['densidad'].iloc[0], 1)}  contra  vecinas {_coma(zonas.loc[vecinas, 'densidad'].mean(), 1)}",
            f"las seis suman {grupo['densidad'].sum():.0f}; les tocaría 6 × {_coma(media, 1)} = {6 * media:.0f}"]
    for ax, propio, vecino, titulo, pie in [(ejes[0], CLASES["Bajo-Alto"], "#f1b3aa", "LISA: ella CONTRA sus vecinas", pies[0]),
                                            (ejes[1], "#e58a80", "#e58a80", "Getis-Ord: ella JUNTO CON ellas", pies[1])]:
        _pinta_zonas(ax, grupo, [propio] + [vecino] * len(vecinas), textos, 13)
        borde = grupo.iloc[[0]] if ax is ejes[0] else grupo.buffer(60).to_frame("geometry").dissolve()
        borde.boundary.plot(ax=ax, color=TINTA, linewidth=4)
        _rotulo(ax, titulo, pie, tam=21)
    figura.tight_layout()
    return figura


def lisa_getis_pichincha() -> plt.Figure:
    """El dato y lo que cada método dice de él: densidad de las 61 parroquias de Pichincha."""
    zonas = _locales_pichincha()
    figura, ejes = plt.subplots(1, 3, figsize=(21, 7))
    cortes, nombres = [-1, 1, 5, 15, 30, 100], ["menos de 1", "1 a 5", "5 a 15", "15 a 30", "más de 30"]
    tonos = ["#fdf3e1", "#fdd9a5", "#f9a15c", "#dd5430", "#8f1d10"]
    grados = pd.cut(zonas["densidad"], cortes, labels=False)
    zonas.plot(ax=ejes[0], color=[tonos[g] for g in grados], edgecolor="#c9b8a0", linewidth=0.8)
    ejes[0].legend(handles=[Patch(color=c, label=n) for c, n in zip(tonos, nombres)], title="personas por hectárea", title_fontsize=15,
                   fontsize=15, frameon=False, loc="lower left", bbox_to_anchor=(-0.04, -0.1))
    _rotulo(ejes[0], "1 · El dato: cuánta gente", tam=24)
    for ax, columna, titulo, orden in [(ejes[1], "lisa", "2 · LISA", ["Alto-Alto", "Bajo-Bajo", "Bajo-Alto", "No significativa"]),
                                       (ejes[2], "getis", "3 · Getis-Ord", ["Caliente", "Fría", "No significativa"])]:
        zonas.plot(ax=ax, color=zonas[columna].map(CLASES), edgecolor="white", linewidth=0.8)
        conteo = zonas[columna].value_counts()
        ax.legend(handles=[Patch(color=CLASES[c], label=f"{c}: {conteo[c]}") for c in orden], fontsize=15, frameon=False,
                  loc="lower left", bbox_to_anchor=(-0.04, -0.1))
        _rotulo(ax, titulo, tam=24)
    for ax in ejes:
        for nombre, dx, dy in [("Guangopolo", 34_000, 4_000), ("Mindo", -14_000, 34_000), ("Quito", 30_000, 24_000)]:
            punto = zonas.geometry[nombre].representative_point()
            ax.annotate(nombre, (punto.x, punto.y), xytext=(punto.x + dx, punto.y + dy), fontsize=17, fontweight="bold", color=TINTA,
                        ha="center", va="center", arrowprops={"arrowstyle": "->", "color": TINTA, "lw": 2},
                        bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": TINTA})
        ax.set_axis_off()
    figura.tight_layout()
    return figura


def _mapa_clases(ax, zonas, titulo, pie="", tam=20):
    zonas = zonas.to_crs(32717)
    zonas["geometry"] = zonas.simplify(400)
    zonas.plot(ax=ax, color=zonas["grupo"].map(CLASES), edgecolor="white", linewidth=0.15)
    ax.set_axis_off()
    _rotulo(ax, titulo, pie, tam=tam)


def lisa_getis_parroquias() -> plt.Figure:
    """El dato (tasa de incidentes), LISA y Gi* en las parroquias del país."""
    figura, ejes = plt.subplots(1, 3, figsize=(21, 7.6))
    zonas = _parroquias()
    grupo = pd.qcut(zonas["tasa"].rank(method="first"), 5, labels=False)
    tonos = plt.get_cmap("YlOrRd")(np.linspace(0.08, 0.95, 5))
    zonas.plot(ax=ejes[0], color=tonos[grupo], edgecolor="white", linewidth=0.15)
    ejes[0].set_axis_off()
    ejes[0].legend(handles=[Patch(color=tonos[4], label="las más altas"), Patch(color=tonos[0], label="las más bajas")], loc="lower right",
                   bbox_to_anchor=(1.08, 0), fontsize=16, frameon=False)
    _rotulo(ejes[0], "1 · El dato: la tasa", tam=25)
    for ax, tabla, titulo, orden in [
            (ejes[1], ge.lisa(), "2 · LISA", ["Alto-Alto", "Bajo-Bajo", "Alto-Bajo", "Bajo-Alto", "No significativa"]),
            (ejes[2], ge.getis_ord(), "3 · Getis-Ord", ["Caliente", "Fría", "No significativa"])]:
        conteo = tabla.attrs["conteo"]
        _mapa_clases(ax, tabla, titulo, tam=25)
        ax.legend(handles=[Patch(color=CLASES[c], label=f"{c}: {conteo[c]}") for c in orden], loc="lower right",
                  bbox_to_anchor=(1.12, 0), fontsize=16, frameon=False)
    figura.tight_layout()
    return figura


def falsos_descubrimientos() -> plt.Figure:
    """LISA en un mapa barajado (todo lo que sale es falso), en el verdadero, y en el verdadero corregido."""
    falso = ge.tasa_por_parroquia()
    falso["barajada"] = np.random.default_rng(1).permutation(falso["tasa"].values)
    figura, ejes = plt.subplots(1, 3, figsize=(20, 7))
    casos = [(ge.lisa(falso, "barajada"), "Mapa BARAJADO", "de color: todas falsas"),
             (ge.lisa(), "Mapa verdadero", "de color: ¿cuáles son suerte?"),
             (ge.lisa(corregir=True), "Verdadero, con FDR", "las que podemos afirmar")]
    for ax, (tabla, titulo, pie) in zip(ejes, casos):
        significativas = tabla[tabla["grupo"] != "No significativa"]
        _mapa_clases(ax, tabla, titulo, f"{len(significativas)} {pie}", tam=24)
        print("   ", titulo, len(significativas))
        if tabla.attrs["corregido"]:
            centros = significativas.to_crs(32717).centroid
            ax.scatter(centros.x, centros.y, s=300, facecolor="none", edgecolor=TINTA, linewidth=2)
    figura.tight_layout()
    return figura


# ══════════════════════════════════════════════════════════════════════════════
# 5 · Puntos: índice R, DBSCAN y HDBSCAN
# ══════════════════════════════════════════════════════════════════════════════

def _indice_r(xy, area):
    """(distancia observada, distancia al azar, quién es el vecino más cercano de cada punto)."""
    distancias, indices = NearestNeighbors(n_neighbors=2).fit(xy).kneighbors(xy)
    esperada = 0.5 / np.sqrt(len(xy) / area)
    return distancias[:, 1].mean(), esperada, indices[:, 1]


def indice_r_patrones() -> plt.Figure:
    """Tres patrones de 36 puntos en un cuadrado de 100 m, cada uno con su R."""
    azar = np.random.default_rng(4)
    centros = np.array([[22, 25], [75, 35], [45, 78]])
    juntos = np.vstack([c + azar.normal(0, 4.5, (12, 2)) for c in centros])
    sueltos = azar.uniform(2, 98, (36, 2))
    marcas = np.linspace(9, 91, 6)
    parejos = np.array([(x, y) for x in marcas for y in marcas]) + azar.uniform(-1.5, 1.5, (36, 2))
    figura, ejes = plt.subplots(1, 3, figsize=(15, 6.3))
    for ax, xy, nombre, color in zip(ejes, [juntos, sueltos, parejos], ["AGRUPADOS", "AL AZAR", "REPARTIDOS PAREJO"], [ROJO, SUAVE, "#3d7d5e"]):
        observada, esperada, vecino = _indice_r(xy, 100 * 100)
        ax.add_patch(plt.Rectangle((0, 0), 100, 100, facecolor="#f0f2f7", edgecolor=GRIS, linewidth=1.5))
        ax.add_collection(LineCollection([(xy[i], xy[j]) for i, j in enumerate(vecino)], colors=color, linewidths=2.5, alpha=0.65))
        ax.scatter(*xy.T, s=80, color=color, zorder=3)
        ax.set_xlim(-1, 101)
        ax.set_ylim(-1, 101)
        ax.set_aspect("equal")
        ax.set_axis_off()
        _rotulo(ax, nombre, f"las líneas miden, en promedio, {_coma(observada, 1)} m\nR = {_coma(observada, 1)} ÷ {_coma(esperada, 1)} = {_coma(observada / esperada)}", color, 20)
    figura.tight_layout()
    return figura


def r_lote() -> plt.Figure:
    """De dónde sale 8,3 m: el terreno se reparte en 36 lotes iguales y se toma medio lado."""
    xy = np.random.default_rng(4).uniform(2, 98, (36, 2))
    lado = 100 / 6
    figura, ejes = plt.subplots(1, 3, figsize=(18, 6.8))
    for ax in ejes[:2]:
        ax.add_patch(plt.Rectangle((0, 0), 100, 100, facecolor="#f0f2f7", edgecolor=TINTA, linewidth=2))
        ax.scatter(*xy.T, s=70, color=SUAVE, zorder=3)
        ax.set_xlim(-2, 102)
        ax.set_ylim(-2, 102)
    for k in range(1, 6):
        ejes[1].plot([k * lado] * 2, [0, 100], color=AZUL, linewidth=1.5)
        ejes[1].plot([0, 100], [k * lado] * 2, color=AZUL, linewidth=1.5)
    ejes[1].add_patch(plt.Rectangle((2 * lado, 3 * lado), lado, lado, facecolor="#9fc0dd", edgecolor=AZUL, linewidth=3))
    ax = ejes[2]
    ax.add_patch(plt.Rectangle((0, 0), lado, lado, facecolor="#dbe8f3", edgecolor=AZUL, linewidth=4))
    ax.annotate("", (0, -1), (lado, -1), arrowprops={"arrowstyle": "<->", "color": AZUL, "lw": 3})
    ax.text(lado / 2, -2.3, "lado: √278 = 16,7 m", ha="center", va="center", fontsize=20, fontweight="bold", color=AZUL)
    ax.annotate("", (lado / 2, lado / 2), (lado, lado / 2), arrowprops={"arrowstyle": "<->", "color": ROJO, "lw": 4})
    ax.text(lado * 0.75, lado / 2 + 1.1, "8,3 m", ha="center", fontsize=24, fontweight="bold", color=ROJO)
    ax.scatter(lado / 2, lado / 2, s=200, color=TINTA, zorder=4)
    ax.text(lado / 2, lado * 0.8, "278 m²", ha="center", fontsize=22, fontweight="bold", color=AZUL)
    ax.set_xlim(-1, lado + 1)
    ax.set_ylim(-3.4, lado + 0.6)
    for ax, titulo, pie in zip(ejes, ["1 · El terreno", "2 · Un lote para cada uno", "3 · La mitad del lado"],
                               ["36 puntos en 100 × 100 m\n= 10 000 m²", "10 000 ÷ 36\n= 278 m² por punto", "16,7 ÷ 2 = 8,3 m\nlo que daría el azar"]):
        ax.set_aspect("equal")
        ax.set_axis_off()
        _rotulo(ax, titulo, pie, tam=23)
    figura.tight_layout()
    return figura


def cajeros_frente_al_azar() -> plt.Figure:
    """Los cajeros de verdad y la misma cantidad de puntos lanzados al azar sobre Quito."""
    cajeros = _cajeros_quito()
    quito = ge.densidad_quito("zona").to_crs(32717).dissolve()
    xy = _xy(cajeros)
    area = quito.area.iloc[0]
    generador = np.random.default_rng(1)
    x0, y0, x1, y1 = quito.total_bounds
    candidatos = np.column_stack([generador.uniform(x0, x1, 20000), generador.uniform(y0, y1, 20000)])
    dentro = gpd.GeoSeries.from_xy(*candidatos.T, crs=32717).within(quito.geometry.iloc[0]).to_numpy()
    lanzados = candidatos[dentro][:len(xy)]
    figura, ejes = plt.subplots(1, 2, figsize=(9.6, 8.4))
    for ax, puntos, titulo, real in [(ejes[0], xy, "Los de verdad", True), (ejes[1], lanzados, "Lanzados al azar", False)]:
        observada, esperada, _ = _indice_r(puntos, area)
        _contorno_quito().plot(ax=ax, color="#eef1f6", edgecolor=SUAVE, linewidth=0.8)
        ax.scatter(*puntos.T, s=10, color=ROJO if real else AZUL)
        ax.set_axis_off()
        metros = observada if real else esperada
        _rotulo(ax, titulo, f"vecino más cercano:\n{metros:.0f} m en promedio", ROJO if real else AZUL, 22)
        print("  ", titulo, "observada", round(observada), "fórmula", round(esperada), "puntos", len(puntos), "km²", round(area / 1e6))
    figura.tight_layout()
    return figura


def dbscan_paso_a_paso() -> plt.Figure:
    """Cómo crece un grupo desde un punto, ronda por ronda (eps = 70 m, mínimo 3 puntos)."""
    xy = np.array([[150, 250], [195, 285], [200, 215], [245, 255], [290, 290], [295, 215], [340, 250], [385, 285],
                   [390, 215], [435, 250], [480, 285], [610, 420], [640, 120], [60, 80]], dtype=float)
    eps, minimo = 70, 3
    cerca = [np.where(np.hypot(*(xy - p).T) <= eps)[0] for p in xy]
    centro = [len(c) >= minimo for c in cerca]    # ¿tiene suficientes puntos en su círculo?
    rondas, grupo, frente = [], {0}, [0]
    while frente:
        rondas.append((set(grupo), list(frente)))
        nuevos = {int(j) for i in frente if centro[i] for j in cerca[i]} - grupo
        grupo |= nuevos
        frente = sorted(nuevos)
    print("   rondas:", [len(g) for g, _ in rondas], "centros:", sum(centro), "· sklearn:", DBSCAN(eps=eps, min_samples=minimo).fit_predict(xy))
    ultima = rondas[-1][0]
    cuadros = [(*rondas[0], "1 · Empieza en un punto", f"En su círculo hay {len(cerca[0])} puntos:\nalcanza para un grupo"),
               (*rondas[1], "2 · Entran sus vecinos", "y cada uno abre\nsu propio círculo"),
               (rondas[-2][0], rondas[-2][1], "3 · El grupo crece", "los vecinos de los vecinos\ntambién entran"),
               (ultima, [], "4 · Nadie más cerca: fin", f"Un grupo de {len(ultima)} puntos\ny {len(xy) - len(ultima)} sueltos: el ruido")]
    figura, ejes = plt.subplots(1, 4, figsize=(18, 5.4))
    for ax, (dentro, frente, titulo, pie) in zip(ejes, cuadros):
        for i in frente:
            ax.add_patch(plt.Circle(xy[i], eps, facecolor=GRUPOS[0], alpha=0.15))
            ax.add_patch(plt.Circle(xy[i], eps, facecolor="none", edgecolor=GRUPOS[0], linewidth=2, linestyle="--"))
        fin = not frente
        for i, (x, y) in enumerate(xy):
            color = GRUPOS[0] if i in dentro else ("#8a94a3" if fin else "#b9c1ce")
            ax.scatter(x, y, s=190 if i in frente else 130, color=color, edgecolor=TINTA if i in frente else "white", linewidth=1.8, zorder=3)
            if fin and i not in dentro:
                ax.text(x, y + 28, "ruido", fontsize=16, ha="center", color=SUAVE, fontweight="bold")
        _marco(ax, (0, 700), (30, 500))
        _rotulo(ax, titulo, pie, tam=21)
    figura.tight_layout()
    return figura


def _puntos_juguete() -> np.ndarray:
    """Puntos inventados (en metros): dos montones apretados y cercanos, uno disperso y algunos sueltos."""
    azar = np.random.default_rng(7)
    return np.vstack([azar.normal([150, 330], 24, (20, 2)), azar.normal([290, 345], 24, (20, 2)),
                      azar.normal([520, 150], 55, (22, 2)),
                      [[60, 90], [250, 60], [690, 420], [430, 470], [30, 470], [300, 190]]])


def _pinta_grupos(ax, xy, grupos, eps=None):
    for punto, grupo in zip(xy, grupos):
        if eps and grupo >= 0:
            ax.add_patch(plt.Circle(punto, eps, facecolor=GRUPOS[grupo % 6], alpha=0.10))
    colores = ["#8a94a3" if g < 0 else GRUPOS[g % 6] for g in grupos]
    ax.scatter(*xy.T, s=85, color=colores, edgecolor="white", linewidth=0.8, zorder=3)
    _marco(ax, (-20, 760), (-20, 520))


def dbscan_eps() -> plt.Figure:
    """Los mismos puntos con tres distancias."""
    xy = _puntos_juguete()
    figura, ejes = plt.subplots(1, 3, figsize=(17, 5.4))
    for ax, eps, nombre in zip(ejes, [18, 45, 90], ["Muy chica", "Intermedia", "Muy grande"]):
        grupos = DBSCAN(eps=eps, min_samples=4).fit_predict(xy)
        _pinta_grupos(ax, xy, grupos, eps)
        cuantos, ruido = grupos.max() + 1, int((grupos < 0).sum())
        _rotulo(ax, f"{nombre}: eps = {eps} m", f"{cuantos} {'grupo' if cuantos == 1 else 'grupos'} · {ruido} de ruido", tam=23)
        print("   ", eps, cuantos, ruido, np.bincount(grupos + 1))
    figura.tight_layout()
    return figura


def dbscan_hdbscan() -> plt.Figure:
    """El mismo mapa de puntos: DBSCAN con una distancia fija y HDBSCAN sin distancia."""
    xy = _puntos_juguete()
    figura, ejes = plt.subplots(1, 2, figsize=(14, 5.8))
    fijo = DBSCAN(eps=30, min_samples=4).fit_predict(xy)
    libre = HDBSCAN(min_cluster_size=8, copy=True).fit_predict(xy)
    for ax, grupos, eps, titulo in [(ejes[0], fijo, 30, "DBSCAN · 30 m para todos"), (ejes[1], libre, None, "HDBSCAN · sin decirle la distancia")]:
        _pinta_grupos(ax, xy, grupos, eps)
        cuantos, ruido = grupos.max() + 1, int((grupos < 0).sum())
        _rotulo(ax, titulo, f"{cuantos} grupos · {ruido} de ruido", tam=23)
        print("   ", titulo, cuantos, ruido, np.bincount(grupos + 1))
    figura.tight_layout()
    return figura


def _mapa_grupos(ax, cajeros, grupos, caja=QUITO_ENTERO, z=13):
    """Cajeros sobre OpenStreetMap: los seis grupos más grandes con color propio y todos con su contorno."""
    capa = cajeros.to_crs(MERCATOR)
    _fondo_osm(ax, caja, z=z)
    marco = gpd.GeoSeries.from_xy([caja[0], caja[2]], [caja[1], caja[3]], crs=4326).to_crs(MERCATOR)
    x0, x1, y0, y1 = marco.x.min(), marco.x.max(), marco.y.min(), marco.y.max()
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, color="white", alpha=0.55, zorder=1))
    capa[grupos < 0].plot(ax=ax, color="#7d8795", markersize=5, zorder=2)
    tamanos = pd.Series(grupos[grupos >= 0]).value_counts()
    for lugar, grupo in enumerate(tamanos.index):
        puntos = capa[grupos == grupo]
        color = GRUPOS[lugar] if lugar < 6 else "#34495e"
        contorno = puntos.geometry.union_all().convex_hull.buffer(110)
        gpd.GeoSeries([contorno], crs=MERCATOR).plot(ax=ax, facecolor=color, alpha=0.3, edgecolor=color, linewidth=1.5, zorder=3)
        puntos.plot(ax=ax, color=color, markersize=9, zorder=4)
        if lugar < 6:
            centro = contorno.centroid
            ax.text(centro.x, centro.y, f"{len(puntos)}", fontsize=15, fontweight="bold", color=TINTA, ha="center", va="center",
                    zorder=6, bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": color, "lw": 2.2})
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_axis_off()
    _credito(ax)
    return tamanos


def cajeros_grupos() -> plt.Figure:
    """Los grupos de cajeros con DBSCAN (300 m, 5 cajeros) y con HDBSCAN (10 cajeros)."""
    cajeros = _cajeros_quito()
    xy = _xy(cajeros)
    figura, ejes = plt.subplots(1, 2, figsize=(10.8, 10.4))
    for ax, grupos, titulo in [(ejes[0], DBSCAN(eps=300, min_samples=5).fit_predict(xy), "DBSCAN"),
                               (ejes[1], HDBSCAN(min_cluster_size=10, copy=True).fit_predict(xy), "HDBSCAN")]:
        tamanos = _mapa_grupos(ax, cajeros, grupos)
        ax.set_title(f"{titulo}: {len(tamanos)} grupos", fontsize=23, fontweight="bold", pad=10)
        print("  ", titulo, len(tamanos), int((grupos < 0).sum()))
        for grupo in tamanos.index[:6]:
            miembros = cajeros[grupos == grupo]
            lugar = miembros.to_crs(4326).union_all().centroid
            print("      ", len(miembros), miembros["nombre_cajero"].head(5).tolist(), round(lugar.x, 3), round(lugar.y, 3))
    figura.tight_layout()
    return figura


def dbscan_tres_distancias() -> plt.Figure:
    """Quito entero con DBSCAN a 200, 300 y 500 m: los grupos se van uniendo."""
    cajeros = _cajeros_quito()
    xy = _xy(cajeros)
    figura, ejes = plt.subplots(1, 3, figsize=(15.5, 9.9))
    for ax, eps in zip(ejes, [200, 300, 500]):
        grupos = DBSCAN(eps=eps, min_samples=5).fit_predict(xy)
        tamanos = _mapa_grupos(ax, cajeros, grupos)
        ax.set_title(f"{eps} m → {len(tamanos)} grupos", fontsize=25, fontweight="bold", pad=10)
        print("  ", eps, len(tamanos), int((grupos < 0).sum()), tamanos.head(6).tolist())
    figura.tight_layout()
    return figura


# ══════════════════════════════════════════════════════════════════════════════
# 6 · El Ecuador real (ECU 911)
# ══════════════════════════════════════════════════════════════════════════════

def ecu911_cinco() -> plt.Figure:
    """Las cinco categorías reales: su mapa LISA y su I de Moran."""
    nombres = {"violencia": "Violencia", "robos": "Robos", "seguridad": "Seguridad", "transito": "Tránsito", "sanitaria": "Salud"}
    figura, ejes = plt.subplots(1, 5, figsize=(19, 5.2))
    for ax, (categoria, nombre) in zip(ejes, nombres.items()):
        tasas = ge.tasa_ecu911(categoria)
        valor = ge.moran_global(tasas, "tasa")["I"]
        tabla = ge.lisa(tasas, "tasa")
        _mapa_clases(ax, tabla, nombre, f"I = {_coma(valor)}\n{tabla.attrs['conteo']['Alto-Alto']} calientes", tam=26)
    figura.tight_layout()
    return figura


def ecu911_lecciones() -> plt.Figure:
    """La tasa de tránsito alrededor de Quito, con las parroquias de las que habla la lámina."""
    tasas = ge.tasa_ecu911("transito").to_crs(32717)
    figura, ax = plt.subplots(figsize=(8.8, 7.4))
    tonos = plt.get_cmap("YlOrRd")(np.linspace(0.08, 0.95, 5))
    grupo = pd.cut(tasas["tasa"], [0, 10, 25, 50, 100, 1000], labels=False, include_lowest=True)
    tasas.plot(ax=ax, color=tonos[grupo], edgecolor="white", linewidth=0.8)
    ax.set_xlim(705_000, 850_000)
    ax.set_ylim(9_918_000, 10_035_000)
    for busca, nombre in {"Papallacta": "Papallacta", "Manuel Cornejo": "Tandapi", "Aloag": "Alóag", "Tababela": "Tababela"}.items():
        fila = tasas[tasas["nombre_visible"].str.startswith(busca)].iloc[0]
        punto = fila.geometry.representative_point()
        ax.text(punto.x, punto.y, f"{nombre}\n{fila['tasa']:.0f}", fontsize=17, fontweight="bold", ha="center", va="center",
                color=TINTA, bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": TINTA, "alpha": 0.9})
    ax.legend(handles=[Patch(color=t, label=n) for t, n in zip(tonos, ["0 a 10", "10 a 25", "25 a 50", "50 a 100", "más de 100"])],
              title="Emergencias de tránsito\npor 1 000 habitantes", fontsize=13, title_fontsize=13, loc="lower right")
    ax.set_axis_off()
    figura.tight_layout()
    return figura


FIGURAS = [tipos_de_datos, tres_patrones, ajedrez_piezas, escala_quito, vecinos_cinco, matriz_pesos, normalizar, pichincha_seis, parroquias_seis,
           moran_yo, moran_punto, moran_cuadrantes, barajar_mapas, moran_barajar, moran_parroquias, tres_preguntas, lisa_cuenta, getis_cuadras, lisa_y_getis_cuenta, lisa_getis_pichincha, lisa_getis_parroquias,
           falsos_descubrimientos, indice_r_patrones, r_lote, cajeros_frente_al_azar, dbscan_paso_a_paso, dbscan_eps, dbscan_hdbscan,
           cajeros_grupos, dbscan_tres_distancias, ecu911_cinco, ecu911_lecciones]


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    pedidas = sys.argv[1:]                        # sin argumentos: todas
    for funcion in FIGURAS:
        if pedidas and funcion.__name__ not in pedidas:
            continue
        print(funcion.__name__)
        figura = funcion()
        ruta = CARPETA / f"{funcion.__name__}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", facecolor="white", pil_kwargs={"quality": 76})
        plt.close(figura)
        print("  ", ruta.stat().st_size // 1024, "KB")
