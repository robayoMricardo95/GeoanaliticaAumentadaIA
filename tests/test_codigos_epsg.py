"""Comprueba que el código del curso nunca use EPSG:32317 ni EPSG:32617 (SC-007).

Esos códigos solo pueden aparecer en la lista de rechazo ``EPSG_RECHAZADOS`` y en el texto
explicativo del cuaderno (la corrección del blog, FR-006), nunca en código que se ejecute.
"""

import json
import re

from geoia import RAIZ

PATRON = re.compile(r"\b(32317|32617)\b")


def _codigo_de(archivo) -> str:
    texto = archivo.read_text(encoding="utf-8")
    if archivo.suffix == ".ipynb":
        celdas = json.loads(texto)["cells"]
        return "\n".join("".join(c["source"]) for c in celdas if c["cell_type"] == "code")
    if archivo.name == "introduccion.py" and archivo.parent.name == "geoia":
        inicio = texto.index("EPSG_RECHAZADOS = {")
        fin = texto.index("\n}\n", inicio)
        texto = texto[:inicio] + texto[fin:]
    return texto


def test_sin_codigos_prohibidos_en_el_codigo():
    archivos = [*RAIZ.glob("geoia/**/*.py"), *RAIZ.glob("app/**/*.py"),
                *RAIZ.glob("notebooks/*.ipynb"), *RAIZ.glob("presentaciones/*.py")]
    problemas = []
    for archivo in archivos:
        for coincidencia in PATRON.finditer(_codigo_de(archivo)):
            problemas.append(f"{archivo.relative_to(RAIZ)}: {coincidencia.group(0)}")
    assert not problemas, f"Códigos EPSG prohibidos en el código: {problemas}"
