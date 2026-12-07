"""Descarga la base de emergencias del ECU 911 (datos abiertos) y la resume por parroquia.

Es una **herramienta reutilizable**: sirve para cualquier año publicado (desde julio de 2021).
Lista los archivos mensuales con la API del portal de datos abiertos del Ecuador, los descarga
a una carpeta temporal (que se borra al final) y cuenta las emergencias por **parroquia**,
**servicio** y **subtipo**. Solo guarda ese conteo agregado, más su ``fuente.md``.

Fuente: Servicio Integrado de Seguridad ECU 911, "ECU911_Base de Emergencias", en el portal de
datos abiertos del Ecuador, licencia Creative Commons Atribución (CC-BY). La base no trae datos
de personas ni coordenadas: fecha, provincia, cantón, código de parroquia (DPA del INEC),
servicio y subtipo de cada emergencia.

- Conjunto de datos: https://www.datosabiertos.gob.ec/dataset/base-de-emergencias
- API (lista de archivos): https://www.datosabiertos.gob.ec/api/3/action/package_show?id=00c650e7-42a9-4f3c-9f29-45000091f8b3
- Diccionario de datos: recurso "ECU911_Formato Diccionario de Datos_DD" del mismo conjunto.

Uso (desde la carpeta del curso):

    python scripts/descargar_ecu911.py                 # 2022 (≈ 420 MB temporales, ≈ 5 min)
    python scripts/descargar_ecu911.py --anio 2024
    python scripts/descargar_ecu911.py --help

Lo que produce:

    datos/publicos/ECU911/emergencias_<anio>_parroquias.csv   (codigo_parroquia, servicio, subtipo, emergencias)
    datos/publicos/ECU911/fuente_<anio>.md

Luego se lee con ``geoia.estadistica.cargar_emergencias_ecu911(anio)``.
"""

from __future__ import annotations

import argparse
import json
import re
import tempfile
import time
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from geoia import DATOS_PUBLICOS

API = ("https://www.datosabiertos.gob.ec/api/3/action/package_show?"
       "id=00c650e7-42a9-4f3c-9f29-45000091f8b3")
PAGINA = "https://www.datosabiertos.gob.ec/dataset/base-de-emergencias"
AGENTE = {"User-Agent": "GeoIA-curso/1.0"}
CARPETA = DATOS_PUBLICOS / "ECU911"


def archivos_del_anio(anio: int) -> list[tuple[str, str]]:
    """Devuelve [(AAAAMM, url)] de los archivos mensuales del año, según la API del portal."""
    pedido = urllib.request.Request(API, headers=AGENTE)
    with urllib.request.urlopen(pedido, timeout=60) as respuesta:
        recursos = json.load(respuesta)["result"]["resources"]
    meses = {}
    for recurso in recursos:
        encontrado = re.search(r"(20\d{2})(0[1-9]|1[0-2])", recurso["name"])
        if encontrado and int(encontrado.group(1)) == anio:
            meses[encontrado.group(0)] = recurso["url"]
    return sorted(meses.items())


def descargar(url: str, destino: Path) -> Path:
    pedido = urllib.request.Request(url, headers=AGENTE)
    with urllib.request.urlopen(pedido, timeout=600) as respuesta, open(destino, "wb") as archivo:
        while bloque := respuesta.read(8 * 1024 * 1024):
            archivo.write(bloque)
    return destino


def leer_mes(ruta: Path) -> pd.DataFrame:
    """Lee un mes (CSV con ; o , en UTF-8 o Latin-1, o XLSX) y normaliza las columnas."""
    if ruta.read_bytes()[:2] == b"PK":                     # algunos meses vienen en Excel
        tabla = pd.read_excel(ruta, dtype=str)
    else:
        tabla = None
        for codificacion in ("utf-8-sig", "latin-1"):
            try:
                tabla = pd.read_csv(ruta, sep=None, engine="python", dtype=str,
                                    encoding=codificacion)
                break
            except UnicodeDecodeError:
                continue
    columnas = {c: re.sub(r"[^a-z_]", "", c.strip().lower()) for c in tabla.columns}
    tabla = tabla.rename(columns=columnas)
    codigo = next(c for c in tabla.columns if "parroquia" in c and "cod" in c)
    return pd.DataFrame({
        "codigo_parroquia": tabla[codigo].str.strip().str.zfill(6),
        "servicio": tabla["servicio"].str.strip(),
        "subtipo": tabla["subtipo"].str.strip(),
    })


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Descarga la base de emergencias del ECU 911 (datos abiertos) y la cuenta por "
                    "parroquia, servicio y subtipo.")
    parser.add_argument("--anio", type=int, default=2022, help="año (por defecto 2022; desde 2021)")
    parser.add_argument("--salida", type=Path, default=CARPETA,
                        help="carpeta de salida (por defecto datos/publicos/ECU911)")
    argumentos = parser.parse_args()

    inicio = time.perf_counter()
    meses = archivos_del_anio(argumentos.anio)
    if not meses:
        raise SystemExit(f"El portal no tiene archivos de {argumentos.anio}.")
    print(f"{len(meses)} meses de {argumentos.anio} en el portal de datos abiertos.")
    partes = []
    with tempfile.TemporaryDirectory() as temporal:
        for mes, url in meses:
            ruta = descargar(url, Path(temporal) / f"{mes}.dat")
            tabla = leer_mes(ruta)
            ruta.unlink()
            partes.append(tabla.groupby(["codigo_parroquia", "servicio", "subtipo"])
                          .size().rename("emergencias"))
            print(f"  {mes}: {len(tabla):,} emergencias".replace(",", " "))
    conteo = (pd.concat(partes).groupby(level=[0, 1, 2]).sum().reset_index()
              .sort_values(["codigo_parroquia", "servicio", "subtipo"]))
    conteo = conteo[conteo["codigo_parroquia"].str.fullmatch(r"\d{6}")]
    argumentos.salida.mkdir(parents=True, exist_ok=True)
    destino = argumentos.salida / f"emergencias_{argumentos.anio}_parroquias.csv"
    conteo.to_csv(destino, index=False, encoding="utf-8")
    total = int(conteo["emergencias"].sum())
    (argumentos.salida / f"fuente_{argumentos.anio}.md").write_text(
        f"# Emergencias del ECU 911 por parroquia · {argumentos.anio}\n\n"
        f"- **Preparado**: {date.today():%Y-%m-%d}, con `scripts/descargar_ecu911.py --anio "
        f"{argumentos.anio}`.\n"
        "- **Fuente**: Servicio Integrado de Seguridad ECU 911, \"ECU911_Base de Emergencias\", "
        f"[portal de datos abiertos del Ecuador]({PAGINA}). Licencia Creative Commons Atribución "
        "(CC-BY).\n"
        f"- **Meses**: {', '.join(m for m, _ in meses)}.\n"
        f"- **Cifras**: {total:_} emergencias en {conteo['codigo_parroquia'].nunique():_} "
        "parroquias.\n".replace("_", " ")
        + "- **Qué es**: emergencias **coordinadas** por el ECU 911 (llamadas y alertas atendidas), "
        "contadas por la parroquia donde se generó la alerta. No es lo mismo que delitos "
        "denunciados: depende de quién llama y de dónde hay cobertura.\n"
        "- **Privacidad**: la base pública no trae datos de personas; aquí solo se guarda el "
        "conteo por parroquia, servicio y subtipo.\n"
        "- **Volver a generar u otro año**: `python scripts/descargar_ecu911.py --help`.\n",
        encoding="utf-8")
    print(f"✔ {destino} · {total:,} emergencias · ".replace(",", " ")
          + f"{time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    main()
