"""Genera las figuras de la presentación del módulo 01 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_01.py

Las figuras usan datos simulados (o Meuse) y se guardan en
presentaciones/01_introduccion/figuras/ como JPEG livianos.
"""

import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore", message="Se repararon")

from geoia import introduccion as gi  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "01_introduccion" / "figuras"


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    cafeterias = gi.crear_cafeterias()
    figuras = {
        "cafeterias_puntos": gi.dibujar_cafeterias(cafeterias, "puntos"),
        "cafeterias_zona": gi.dibujar_cafeterias(cafeterias, "zona"),
    }
    for nombre, figura in figuras.items():
        ruta = CARPETA / f"{nombre}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", pil_kwargs={"quality": 82})
        print(f"✔ {ruta.name} ({ruta.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
