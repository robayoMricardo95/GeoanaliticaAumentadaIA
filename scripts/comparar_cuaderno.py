"""Compara un cuaderno editado a mano con lo que produce su script generador.

Sirve para no perder ediciones: si alguien cambia `notebooks/03_tratamiento.ipynb` directamente
en el editor, este script muestra, celda por celda, qué es distinto de lo que genera
`scripts/construir_cuaderno_03.py`. Con esa lista, los cambios se pasan al script y el cuaderno
se vuelve a generar (también el de soluciones). Solo lee: no modifica ningún archivo del curso.

Uso (desde la carpeta del curso):

    python scripts/comparar_cuaderno.py 03              # cuaderno del participante
    python scripts/comparar_cuaderno.py 03 soluciones   # cuaderno de soluciones

Devuelve el código de salida 0 si no hay diferencias y 1 si las hay.
"""

import difflib
import subprocess
import sys
import tempfile
from pathlib import Path

import nbformat

RAIZ = Path(__file__).resolve().parent.parent
NOMBRES = {"02": "02_operaciones", "03": "03_tratamiento", "05": "05_agentes", "06": "06_accesibilidad",
           "07": "07_estadistica", "08": "08_geoestadistica", "09": "09_modelos"}   # el 04 no tiene cuaderno: son .py


def _fuentes(ruta: Path) -> list[tuple[str, str]]:
    cuaderno = nbformat.read(ruta, as_version=4)
    return [(celda.cell_type, celda.source.strip()) for celda in cuaderno.cells]


def comparar(modulo: str, soluciones: bool = False) -> int:
    if modulo not in NOMBRES:
        print(f"Módulo '{modulo}' sin script generador. Use uno de: {', '.join(NOMBRES)}. "
              "(El cuaderno 01 no tiene script: se edita directamente.)")
        return 2
    nombre = NOMBRES[modulo] + ("_soluciones" if soluciones else "")
    actual = RAIZ / "notebooks" / f"{nombre}.ipynb"
    with tempfile.TemporaryDirectory() as carpeta:
        (Path(carpeta) / "notebooks").mkdir()
        argumentos = [sys.executable, str(RAIZ / "scripts" / f"construir_cuaderno_{modulo}.py"),
                      carpeta] + (["soluciones"] if soluciones else [])
        subprocess.run(argumentos, check=True, capture_output=True)
        generado = _fuentes(Path(carpeta) / "notebooks" / f"{nombre}.ipynb")
    editado = _fuentes(actual)
    bloques = difflib.SequenceMatcher(a=generado, b=editado, autojunk=False).get_opcodes()
    cambios = [b for b in bloques if b[0] != "equal"]
    if not cambios:
        print(f"✔ {actual.name} es idéntico a lo que genera su script.")
        return 0
    print(f"✘ {actual.name} tiene {len(cambios)} bloque(s) distinto(s) de su script:\n")
    for operacion, a0, a1, b0, b1 in cambios:
        etiqueta = {"replace": "CAMBIADA", "delete": "BORRADA en el cuaderno",
                    "insert": "NUEVA en el cuaderno"}[operacion]
        print(f"=== {etiqueta}: celdas del cuaderno {b0 + 1}–{b1} (script: {a0 + 1}–{a1}) ===")
        antes = "\n\n".join(f"[{t}]\n{s}" for t, s in generado[a0:a1]).splitlines()
        despues = "\n\n".join(f"[{t}]\n{s}" for t, s in editado[b0:b1]).splitlines()
        for linea in difflib.unified_diff(antes, despues, "script", "cuaderno", lineterm="", n=1):
            print(linea)
        print()
    return 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(comparar(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "soluciones"))
