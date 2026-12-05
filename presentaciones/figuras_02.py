"""Genera las figuras de la presentación del módulo 02 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_02.py

Necesita las bases del curso (Data Points). La figura de colegios necesita además las capas de
OpenStreetMap (scripts/descargar_osm.py); si faltan, se omite con un aviso. Las figuras se
guardan en presentaciones/02_operaciones/figuras/ como JPEG livianos.
"""

import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import mapclassify  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from geoia import introduccion as gi  # noqa: E402
from geoia import operaciones as go  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "02_operaciones" / "figuras"


#: Distritos de policía (SEMPLADES) que forman el cantón Quito. Se filtra por código, no por
#: nombre: el nombre "QUITO" también aparece en el cantón Puerto Quito.
DISTRITOS_QUITO = [f"17D0{i}" for i in range(1, 10)]


#: Los tres cortes de la lámina 20: archivo, esquema de mapclassify y título.
CORTES = (("corte_cuantiles", "Quantiles", "Cuantiles"),
          ("corte_intervalos", "EqualInterval", "Intervalos iguales"),
          ("corte_naturales", "NaturalBreaks", "Cortes naturales"))


def un_corte(esquema: str, titulo: str) -> plt.Figure:
    """La tasa por provincia con un corte: el mapa, sus intervalos y dónde caen los puntos de corte.

    Se hace una figura por corte para ponerlas lado a lado en la lámina, cada una con su tarjeta.
    """
    capa = go.contar_por_zona("provincias")
    capa = capa[~capa["codigo_provincia"].isin(["20", "90"])].reset_index(drop=True)
    tasas = capa["tasa"].to_numpy()
    colores = plt.get_cmap("viridis_r")(np.linspace(0, 1, 5))
    np.random.seed(0)                                  # los cortes naturales usan un arranque al azar
    clases = getattr(mapclassify, esquema)(tasas, k=5)
    fig = plt.figure(figsize=(6, 6.4))
    rejilla = fig.add_gridspec(3, 1, height_ratios=[4, 1.25, 0.9], hspace=0.05)
    ax = fig.add_subplot(rejilla[0])
    capa.plot(ax=ax, color=[colores[c] for c in clases.yb], edgecolor="#444444", linewidth=0.4)
    ax.set_title(titulo, fontsize=19, fontweight="bold")
    ax.set_axis_off()
    leyenda = fig.add_subplot(rejilla[1])
    limites = [tasas.min(), *clases.bins]
    leyenda.legend(handles=[Patch(facecolor=colores[i], edgecolor="#444444",
                                  label=f"{limites[i]:,.0f} – {limites[i + 1]:,.0f}".replace(",", " "))
                            for i in range(5)],
                   loc="center", ncol=2, fontsize=13, title="tasa por 100 000 hab.",
                   title_fontsize=12, frameon=False, columnspacing=1.2, handlelength=1.4)
    leyenda.set_axis_off()
    recta = fig.add_subplot(rejilla[2])
    recta.scatter(tasas, np.zeros_like(tasas), c=[colores[c] for c in clases.yb], s=70,
                  edgecolor="#333333", zorder=3)
    for corte in clases.bins[:-1]:
        recta.axvline(corte, color="#c0392b", lw=2.2, ls="--")
    recta.set_yticks([])
    recta.set_xlim(300, 1290)
    recta.tick_params(labelsize=11)
    recta.set_xlabel("cada punto, una provincia · rojo: cortes", fontsize=12)
    for borde in ("left", "right", "top"):
        recta.spines[borde].set_visible(False)
    plt.close(fig)
    return fig


def subcircuitos_quito() -> plt.Figure:
    """Incidentes contados por pertenencia en todos los subcircuitos del cantón Quito."""
    todos = go.cargar_subcircuitos()
    todos = todos[todos["codigo_distrito"].isin(DISTRITOS_QUITO)]
    conteo = go.contar_por_zona("subcircuitos", provincia="17")[["codigo_subcircuito", "incidentes"]]
    capa = todos.merge(conteo, on="codigo_subcircuito", how="left")
    capa["incidentes"] = capa["incidentes"].fillna(0)      # contar_por_zona omite los ceros
    incidentes = go.cargar_incidentes()
    sin_dato = int(((incidentes["codigo_canton"] == "1701") & (incidentes["subcircuito"] == "S/D")).sum())
    fig, ax = plt.subplots(figsize=(7, 9.4))
    capa[capa["incidentes"] == 0].plot(ax=ax, color="#d9d9d9", edgecolor="#555555", linewidth=0.2)
    capa[capa["incidentes"] > 0].plot(
        ax=ax, column="incidentes", scheme="Quantiles", k=5, cmap="viridis_r", legend=True,
        edgecolor="#555555", linewidth=0.2,
        legend_kwds={"loc": "lower left", "fontsize": 10, "fmt": "{:.0f}",
                     "title": "incidentes (cuantiles)"})
    ax.set_title(f"Incidentes por subcircuito · Quito (simulado) · {len(capa)} subcircuitos",
                 fontsize=12)
    ax.text(0.0, -0.03, f"Gris: sin incidentes declarados ({(capa['incidentes'] == 0).sum()} subcircuitos rurales).\n"
            f"{sin_dato:,} incidentes de Quito no declaran subcircuito (S/D).".replace(",", " "),
            transform=ax.transAxes, fontsize=10, va="top", color="#444444")
    ax.set_axis_off()
    plt.close(fig)
    return fig


def colegios_300m() -> plt.Figure:
    """Radios de 300 m alrededor de colegios y los incidentes que caen dentro."""
    resultado = go.contar_cerca_de("colegios", 300)
    parroquia = gi.cargar_limites("parroquias", simplificado=True)
    parroquia = parroquia[parroquia["codigo_parroquia"] == "170150"]
    fig, ax = plt.subplots(figsize=(7, 9))
    parroquia.plot(ax=ax, color="#f4f4f4", edgecolor="#888888")
    resultado["zona"].plot(ax=ax, color="#2c5d8a", alpha=0.25)
    resultado["incidentes"].plot(ax=ax, color="#c0392b", markersize=1)
    ax.set_title(f"{resultado['incidentes_unicos']:,} incidentes (simulado) a menos de 300 m "
                 f"de {resultado['lugares']} colegios".replace(",", " "))
    ax.set_axis_off()
    plt.close(fig)
    return fig


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    figuras = {
        "geoestadistico": gi.graficar_geoestadistico,
        "patrones": gi.graficar_patrones,
        "conteo_tasa_provincias": go.graficar_conteo_vs_tasa_provincias,
        **{archivo: (lambda e=esquema, t=titulo: un_corte(e, t)) for archivo, esquema, titulo in CORTES},
        "subcircuitos_quito": subcircuitos_quito,
        "colegios_300m": colegios_300m,
    }
    for nombre, funcion in figuras.items():
        try:
            figura = funcion()
        except (FileNotFoundError, gi.ErrorGeoIA) as error:
            print(f"✘ {nombre}: se omite ({error})")
            continue
        ruta = CARPETA / f"{nombre}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", pil_kwargs={"quality": 82})
        print(f"✔ {ruta.name} ({ruta.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
