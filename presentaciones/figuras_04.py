"""Genera las figuras de la presentación del módulo 04 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_04.py

Las figuras se guardan en presentaciones/04_tableros/figuras/ como JPEG livianos.
"""

import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import matplotlib.pyplot as plt  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

from geoia import RAIZ  # noqa: E402
from geoia import introduccion as gi  # noqa: E402
from geoia import operaciones as go  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "04_tableros" / "figuras"
EJEMPLO = RAIZ / "app" / "ejemplos" / "regla_de_oro.py"


def _medir(usar_cache: bool, veces: int = 4) -> list[float]:
    app = AppTest.from_file(str(EJEMPLO), default_timeout=120)
    app.session_state["usar_cache"] = usar_cache
    app.session_state["capa"] = "parroquias"
    tiempos = []
    for _ in range(veces):
        app.run()
        tiempos.append(app.session_state["segundos"])
    return tiempos


def tiempos_cache() -> plt.Figure:
    """Tiempo de cada ejecución de una página con y sin st.cache_data."""
    sin, con = _medir(False), _medir(True)
    fig, ax = plt.subplots(figsize=(9, 4))
    x = range(1, len(sin) + 1)
    ax.bar([i - 0.2 for i in x], sin, width=0.4, color="#9e9e9e", label="sin caché")
    ax.bar([i + 0.2 for i in x], con, width=0.4, color="#2c5d8a", label="con @st.cache_data")
    for i, valor in zip(x, con):
        ax.text(i + 0.2, valor + 0.01, f"{valor:.2f} s", ha="center", fontsize=9)
    ax.set_xticks(list(x), [f"ejecución {i}" for i in x])
    ax.set_ylabel("segundos leyendo las parroquias")
    ax.set_title("Cada clic vuelve a ejecutar la página: la caché guarda lo que ya está listo",
                 loc="left", fontsize=11)
    ax.legend(frameon=False)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    plt.close(fig)
    return fig


def clic_parroquia() -> plt.Figure:
    """Parroquias del cantón Quito por incidentes, con la parroquia tocada resaltada."""
    capa = go.contar_por_zona("parroquias", "17")
    capa = capa[capa["codigo_canton"] == "1701"]
    tocada = capa[capa["nombre_visible"].str.upper() == "CONOCOTO"]
    fig, ax = plt.subplots(figsize=(7, 8))
    capa.plot(ax=ax, column="incidentes", scheme="Quantiles", k=5, cmap="YlOrRd",
              edgecolor="#888888", linewidth=0.3, legend=True,
              legend_kwds={"loc": "lower left", "fontsize": 8, "title": "incidentes (simulado)"})
    tocada.plot(ax=ax, facecolor="none", edgecolor="#2c5d8a", linewidth=3)
    punto = tocada.representative_point().iloc[0]
    ax.annotate("clic → filtra los indicadores", (punto.x, punto.y), xytext=(punto.x + 0.08,
                punto.y - 0.12), arrowprops={"arrowstyle": "->", "color": "#2c5d8a"},
                color="#2c5d8a", fontsize=11, fontweight="bold")
    ax.set_title("Del mapa al tablero: el clic en una parroquia", fontsize=11)
    ax.set_axis_off()
    plt.close(fig)
    return fig


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    for nombre, funcion in {"tiempos_cache": tiempos_cache, "clic_parroquia": clic_parroquia}.items():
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
