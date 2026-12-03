"""Construye la presentación autocontenida de un módulo (un solo HTML, sin servidor).

Lee ``presentaciones/<modulo>/plantilla.html``, reemplaza cada hoja de estilo local (por ejemplo
``../comun/estilos.css``) por su contenido y cada imagen local por su contenido en base64 (data URI),
y escribe ``presentaciones/<modulo>/index.html``. Lo que viene de internet (reveal.js y la letra
Inter) se deja como enlace: las presentaciones se publican en GitHub Pages.

Uso (desde la carpeta del curso):

    python presentaciones/construir.py            # módulo 01_introduccion
    python presentaciones/construir.py 01_introduccion
"""

import base64
import re
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
LIMITE_MB = 5
TIPOS = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml",
         ".avif": "image/avif"}


def incrustar(plantilla: Path) -> str:
    """Devuelve el HTML de la plantilla con sus hojas de estilo e imágenes locales incrustadas."""
    html = plantilla.read_text(encoding="utf-8")

    def estilo(coincidencia: re.Match) -> str:
        ruta = (plantilla.parent / coincidencia.group(1)).resolve()
        if not ruta.exists():
            raise FileNotFoundError(f"No encontré la hoja de estilo {ruta}")
        return "<style>\n" + ruta.read_text(encoding="utf-8") + "</style>"

    html = re.sub(r'<link rel="stylesheet" href="(?!https?:)([^"]+)">', estilo, html)

    def reemplazar(coincidencia: re.Match) -> str:
        ruta = (plantilla.parent / coincidencia.group(2)).resolve()
        if not ruta.exists():
            raise FileNotFoundError(f"No encontré la imagen {ruta}")
        datos = base64.b64encode(ruta.read_bytes()).decode("ascii")
        return f'{coincidencia.group(1)}"data:{TIPOS[ruta.suffix.lower()]};base64,{datos}"'

    return re.sub(r'(src=)"(?!data:|https?:)([^"]+)"', reemplazar, html)


def main(modulo: str = "01_introduccion") -> int:
    plantilla = CARPETA / modulo / "plantilla.html"
    destino = CARPETA / modulo / "index.html"
    html = incrustar(plantilla)
    destino.write_text(html, encoding="utf-8")
    tamano = destino.stat().st_size / 1_048_576
    print(f"✔ {destino.relative_to(CARPETA.parent)}: {tamano:.2f} MB")
    if tamano > LIMITE_MB:
        print(f"✘ Supera {LIMITE_MB} MB: reduzca las imágenes.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
