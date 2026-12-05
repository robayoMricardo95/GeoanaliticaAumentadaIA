"""Comprueba que el entorno del curso funciona en este equipo.

Uso (desde la carpeta del curso):

    python -m geoia.verificar

Muestra una línea por librería, hace tres pruebas mínimas y termina con "Entorno listo" o con
la lista de lo que falla y cómo corregirlo. Devuelve el código 0 si todo está bien y 1 si no.
"""

from __future__ import annotations

import importlib.metadata
import re
import sys

from geoia import RAIZ

_INSTRUCCION = "ejecute: pip install -r requirements.txt"


def leer_requisitos() -> dict[str, str]:
    """Lee ``requirements.txt`` y devuelve {librería: versión fijada}.

    Ignora comentarios, líneas vacías y la línea ``-e .`` del paquete del curso.

    Devuelve:
        Diccionario nombre → versión.

    Ejemplo:
        >>> "geopandas" in leer_requisitos()
        True
    """
    requisitos = {}
    for linea in (RAIZ / "requirements.txt").read_text(encoding="utf-8").splitlines():
        linea = linea.split("#", 1)[0].strip()
        if not linea or linea.startswith("-"):
            continue
        coincidencia = re.match(r"^([A-Za-z0-9_.\-]+)\s*==\s*([^\s;]+)", linea)
        if coincidencia:
            requisitos[coincidencia.group(1)] = coincidencia.group(2)
    return requisitos


def revisar_librerias() -> list[dict]:
    """Compara la versión instalada de cada librería con la fijada en ``requirements.txt``.

    Devuelve:
        Lista de diccionarios con ``nombre``, ``version_esperada``, ``version_instalada``
        (None si falta), ``ok`` y ``motivo``.

    Ejemplo:
        >>> all("ok" in r for r in revisar_librerias())
        True
    """
    resultados = []
    for nombre, esperada in leer_requisitos().items():
        try:
            instalada = importlib.metadata.version(nombre)
        except importlib.metadata.PackageNotFoundError:
            instalada = None
        if instalada is None:
            motivo = f"no instalada → {_INSTRUCCION}"
        elif instalada != esperada:
            motivo = f"versión {instalada}, se esperaba {esperada} → {_INSTRUCCION}"
        else:
            motivo = ""
        resultados.append(
            {
                "nombre": nombre,
                "version_esperada": esperada,
                "version_instalada": instalada,
                "ok": instalada == esperada,
                "motivo": motivo,
            }
        )
    return resultados


def pruebas_minimas() -> list[dict]:
    """Hace cinco pruebas rápidas: leer el INEC, transformar coordenadas, crear un mapa web,
    revisar que esté la carpeta Data Points (se descarga de Drive) y cargar los agentes.

    Devuelve:
        Lista de diccionarios con ``prueba``, ``ok`` y ``detalle``.

    Ejemplo:
        >>> len(pruebas_minimas())
        5
    """
    resultados = []

    def probar(nombre: str, funcion) -> None:
        try:
            detalle = funcion()
            resultados.append({"prueba": nombre, "ok": True, "detalle": detalle})
        except Exception as error:  # se informa cualquier falla
            resultados.append({"prueba": nombre, "ok": False, "detalle": str(error)})

    def leer_inec() -> str:
        from geoia.introduccion import cargar_limites

        provincias = cargar_limites("provincias")
        if len(provincias) != 25:
            raise RuntimeError(f"se esperaban 25 registros y llegaron {len(provincias)}")
        return "25 registros de provincias del INEC"

    def transformar() -> str:
        from pyproj import Transformer

        transformador = Transformer.from_crs(4326, 32717, always_xy=True)
        _, norte = transformador.transform(-78.49, -0.21)
        if abs(norte - 9_976_766) > 5:
            raise RuntimeError(f"Quito quedó en {norte:.0f} m al norte")
        return f"Quito en EPSG:32717: {norte:,.0f} m al norte"

    def mapa_web() -> str:
        import folium

        folium.Map(location=[-0.21, -78.49], zoom_start=12).get_root().render()
        return "mapa folium creado"

    def data_points() -> str:
        from geoia import DATOS_PUBLICOS

        carpeta = DATOS_PUBLICOS / "Data Points"
        archivos = ["Delitos ECU.xlsx", "Base_Delitos.RData", "Data_Sociodemografica.RData"]
        faltan = [a for a in archivos if not (carpeta / a).exists()]
        if faltan:
            raise RuntimeError(
                f"faltan {faltan} → descárguelos desde el enlace de datos/LEEME.md y póngalos "
                "en datos/publicos/Data Points/"
            )
        return "Data Points en su lugar"

    def agentes() -> str:
        try:
            import langgraph.checkpoint.sqlite  # noqa: F401
            from langchain.agents import create_agent  # noqa: F401
        except ImportError as error:
            if "Control de aplicaciones" in str(error) or "DLL" in str(error):
                raise RuntimeError(
                    "Windows bloqueó una librería de los agentes. Reinstálela con: "
                    "uv pip install --python .venv\Scripts\python.exe --reinstall ormsgpack"
                ) from error
            raise
        return "LangChain, LangGraph y la memoria SQLite cargan bien"

    probar("Leer las capas del INEC", leer_inec)
    probar("Transformar coordenadas a metros", transformar)
    probar("Crear un mapa web", mapa_web)
    probar("Bases del curso (Data Points)", data_points)
    probar("Agentes de IA (LangGraph)", agentes)
    return resultados


def main() -> int:
    """Muestra el estado del entorno y devuelve 0 (listo) o 1 (hay problemas).

    Ejemplo:
        >>> main()  # doctest: +SKIP
    """
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print("GeoIA con Python · verificación del entorno")
    print(f"Python {sys.version.split()[0]}\n")
    problemas = 0
    print("Librerías:")
    for r in revisar_librerias():
        if r["ok"]:
            print(f"  ✔ {r['nombre']} {r['version_instalada']}")
        else:
            problemas += 1
            print(f"  ✘ {r['nombre']}: {r['motivo']}")
    print("\nPruebas mínimas:")
    for p in pruebas_minimas():
        if p["ok"]:
            print(f"  ✔ {p['prueba']}: {p['detalle']}")
        else:
            problemas += 1
            print(f"  ✘ {p['prueba']}: {p['detalle']}")
    if sys.version_info[:2] != (3, 14):
        problemas += 1
        print(f"\n  ✘ El curso usa Python 3.14 y este es {sys.version.split()[0]}.")
    print()
    if problemas:
        print(f"Hay {problemas} problema(s). Revise las líneas con ✘ y siga la instrucción.")
        return 1
    print("Entorno listo ✔")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
