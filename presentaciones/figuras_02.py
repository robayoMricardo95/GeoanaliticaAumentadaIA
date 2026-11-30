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

import matplotlib.pyplot as plt  # noqa: E402

from geoia import introduccion as gi  # noqa: E402
from geoia import operaciones as go  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "02_operaciones" / "figuras"


def tres_cortes() -> plt.Figure:
    """El mismo coroplético de tasas con tres cortes distintos."""
    capa = go.contar_por_zona("provincias")
    capa = capa[~capa["codigo_provincia"].isin(["20", "90"])]
    fig, ejes = plt.subplots(1, 3, figsize=(15, 6))
    for ax, (esquema, titulo) in zip(ejes, (("Quantiles", "Cuantiles"),
                                           ("EqualInterval", "Intervalos iguales"),
                                           ("NaturalBreaks", "Cortes naturales"))):
        capa.plot(ax=ax, column="tasa", scheme=esquema, k=5, cmap="viridis_r", legend=True,
                  edgecolor="#444444", linewidth=0.3,
                  legend_kwds={"loc": "lower left", "fontsize": 7, "title": "tasa · 5 clases"})
        ax.set_title(titulo)
        ax.set_axis_off()
    fig.suptitle("Tasa de incidentes por 100 000 hab. (simulado): un dato, tres cortes")
    plt.close(fig)
    return fig


def subcircuitos_quito() -> plt.Figure:
    """Incidentes contados por pertenencia en los subcircuitos del cantón Quito."""
    capa = go.contar_por_zona("subcircuitos", provincia="17")
    capa = capa[capa["canton"].astype(str).str.upper().str.contains("QUITO")]
    fig, ax = plt.subplots(figsize=(7, 9))
    capa.plot(ax=ax, column="incidentes", scheme="Quantiles", k=5, cmap="viridis_r",
              legend=True, edgecolor="#555555", linewidth=0.2,
              legend_kwds={"loc": "lower left", "fontsize": 8,
                           "title": "incidentes · cuantiles · 5 clases"})
    ax.set_title("Incidentes por subcircuito · Quito (simulado)")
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
        "tres_cortes": tres_cortes,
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
