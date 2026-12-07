"""Publica las presentaciones del curso en la página web de las clases (GitHub Pages).

El proyecto completo está en un repositorio privado. GitHub Pages gratis solo funciona con
repositorios públicos, así que las presentaciones ya armadas (los index.html, que no dependen de
ningún otro archivo) se copian a un repositorio público aparte, que solo contiene eso:

    https://github.com/robayoMricardo95/GeoanaliticaAumentadaIA-clases
    https://robayomricardo95.github.io/GeoanaliticaAumentadaIA-clases/

Uso (desde la carpeta del curso), después de armar una presentación con construir.py:

    python scripts/publicar_presentaciones.py

La primera vez clona el repositorio público en una carpeta hermana del curso
(../GeoanaliticaAumentadaIA-clases); las siguientes, solo copia, hace commit y sube. Necesita la
herramienta `gh` con la sesión iniciada.
"""

import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORIGEN = RAIZ / "presentaciones"
REPOSITORIO = "robayoMricardo95/GeoanaliticaAumentadaIA-clases"
PAGINA = "https://robayomricardo95.github.io/GeoanaliticaAumentadaIA-clases/"

LEEME = f"""# Geoanalítica aumentada con IA · Presentaciones

Presentaciones de las clases del curso **Geoanalítica aumentada con IA** (Sociedad Ecuatoriana de
Estadística · Ricardo Robayo Martínez).

👉 **Véalas aquí: {PAGINA}**

Dentro de cada presentación: flechas para avanzar, `F` para pantalla completa, `Esc` para ver todas
las láminas. Este repositorio se actualiza solo desde el proyecto del curso; no se edita a mano.
"""


def git(*argumentos, carpeta):
    return subprocess.run(["git", *argumentos], cwd=carpeta, check=True, capture_output=True,
                          text=True).stdout


def main() -> None:
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ.parent / "GeoanaliticaAumentadaIA-clases"
    if not (destino / ".git").exists():
        subprocess.run(["gh", "repo", "clone", REPOSITORIO, str(destino)], check=True)
    sin_commits = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=destino,
                                 capture_output=True).returncode != 0
    if sin_commits:
        git("checkout", "-B", "main", carpeta=destino)
    else:
        git("pull", "--ff-only", carpeta=destino)

    # Copiar la portada y cada presentación armada (cada index.html trae sus estilos e imágenes)
    shutil.copy2(ORIGEN / "index.html", destino / "index.html")
    copiadas = 0
    for carpeta in sorted(ORIGEN.glob("0*_*")):
        if (carpeta / "index.html").exists():
            (destino / carpeta.name).mkdir(exist_ok=True)
            shutil.copy2(carpeta / "index.html", destino / carpeta.name / "index.html")
            copiadas += 1
    (destino / ".nojekyll").write_text("", encoding="utf-8")   # GitHub Pages sirve los archivos tal cual
    (destino / "README.md").write_text(LEEME, encoding="utf-8")

    git("add", "-A", carpeta=destino)
    if not git("status", "--porcelain", carpeta=destino).strip():
        print(f"Sin cambios: las {copiadas} presentaciones ya estaban publicadas. {PAGINA}")
        return
    git("commit", "-m", "Actualiza las presentaciones", carpeta=destino)
    git("push", "-u", "origin", "main", carpeta=destino)
    print(f"✔ {copiadas} presentaciones publicadas. En uno o dos minutos se ven en {PAGINA}")


if __name__ == "__main__":
    main()
