"""Módulo 03 · Tratamiento de datos.

Funciones oficiales del módulo. Siguen los scripts 3.1, 3.2 y 3.3 del curso anterior en R, con
las correcciones del insumo (§16 a §20):

- **diagnóstico** con las cinco dimensiones de calidad DAMA, sin modificar la base;
- **direcciones** limpias (conservando la Ñ), sin palabras vacías y comparadas con la similitud
  del coseno, solo dentro del mismo subcircuito;
- **semáforo de calidad de coordenadas**: cada punto recibe una sola calidad según cómo se ganó
  su lugar en el mapa;
- **geocodificación** con un catálogo local y una demo de Nominatim con resultados guardados;
- **estandarización con IA** opcional (Claude), validada para no inventar.

Datos: `Cajeros_2020.xlsx` de `datos/publicos/Data Points` (modificado por el autor; se usa sin
anonimizar por decisión del autor). Regla del curso: se guarda en grados (EPSG:4326) y se mide
en metros (EPSG:32717).
"""

from __future__ import annotations

import difflib
import functools
import os
import re
import unicodedata
import warnings
from pathlib import Path

import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from geoia import (
    DATOS_GENERADOS,
    DATOS_PUBLICOS,
    EPSG_GUARDAR,
    EPSG_MEDIR,
    SEMILLA_CURSO,
    ErrorGeoIA,
)
from geoia import introduccion as gi
from geoia import operaciones as go

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

#: Rótulo de origen de los cajeros (regla 9).
ROTULO_CAJEROS = "simulado (modificado por el autor)"

#: Rango de Ecuador continental usado en los scripts 3.2 y 3.3 (Galápagos queda fuera).
RANGO_CONTINENTAL = {"lat_min": -5.016, "lat_max": 1.682, "lon_min": -81.084, "lon_max": -75.187}

#: Las calidades posibles de una coordenada, en el orden en que se asignan.
CALIDADES = (
    "alta",
    "media (herencia)",
    "media (distancia 100)",
    "media (distancia 150)",
    "media (distancia 200)",
    "baja",
    "ambigua",
    "sin corregir",
    "imputada",
)

#: Color de semáforo de cada calidad.
SEMAFORO = {
    "alta": "verde",
    "media (herencia)": "amarillo",
    "media (distancia 100)": "amarillo",
    "media (distancia 150)": "amarillo",
    "media (distancia 200)": "amarillo",
    "baja": "naranja",
    "ambigua": "revisión",
    "sin corregir": "rojo",
    "imputada": "gris",
}

#: Color en pantalla de cada luz del semáforo, en orden de confianza.
COLORES_SEMAFORO = {
    "verde": "#1a9850",
    "amarillo": "#e6b800",
    "naranja": "#f46d43",
    "revisión": "#7b3294",
    "rojo": "#d73027",
    "gris": "#9e9e9e",
}

#: Escala de aprobación de la similitud de direcciones (script 3.3), inclusiva por abajo.
ESCALA_SIMILITUD = (
    (0.50, "aprueba"),
    (0.40, "semi aprueba"),
    (0.30, "revisar"),
    (0.20, "existen problemas"),
    (0.0, "problemas"),
)

#: Palabras vacías propias del curso, además de la lista de datos/publicos/StopWords.
PALABRAS_VACIAS_PROPIAS = (
    "SECTOR", "UBICADO", "UBICADA", "FRENTE", "JUNTO", "DIAGONAL", "MZ", "MANZANA", "LOCAL",
    "PB", "PISO", "EDIFICIO", "EDIF", "CC", "CENTRO", "COMERCIAL", "HIPOTECARIA", "AGENCIA",
    "ESQUINA", "ENTRE", "VIA", "AV", "AVENIDA", "CALLE", "Y", "E",
)

#: Reemplazos de nombres de institución que el script 3.2 hacía con ``fct_recode``.
REEMPLAZOS_INSTITUCION = {
    "CACEZCH": "CACECH",
    "COOPROGRESO": "COOP. COOPROGRESO",
}

#: Ciudades escritas de otra forma que su cantón o parroquia oficial del INEC.
SINONIMOS_CIUDAD = {
    "EL EMPALME": "EMPALME",
    "YAGUACHI": "SAN JACINTO DE YAGUACHI",
    "PUERTO FRANCISCO DE ORELLANA": "ORELLANA",
    "TRONCAL": "LA TRONCAL",
    "MENDEZ": "SANTIAGO DE MENDEZ",
    "QUINCHE": "EL QUINCHE",
    "MARCELINO MARIDUENA": "CRNEL. MARCELINO MARIDUENA",
    "GENERAL ANTONIO ELIZALDE": "GNRAL. ANTONIO ELIZALDE",
}

#: Archivo de la lista de palabras vacías del curso.
RUTA_PALABRAS_VACIAS = DATOS_PUBLICOS / "StopWords" / "CustomStopWords.xlsx"

_COLUMNAS_CAJEROS = (
    "mes", "institucion_escrita", "region", "provincia_escrita", "ciudad_escrita", "zona",
    "numero_cajero", "nombre_cajero", "direccion", "ubicacion", "marca", "latitud_original",
    "longitud_original",
)
_VERSION_DATOS = "v1"
_RUTA_CACHE = DATOS_GENERADOS / f"cajeros_validados_{_VERSION_DATOS}.gpkg"


# ---------------------------------------------------------------------------
# Lectura y pertenencia (§16)
# ---------------------------------------------------------------------------


def convertir_coordenada(serie) -> pd.Series:
    """Convierte coordenadas escritas como texto en números, sin adivinar nada.

    Quita los espacios (incluido el invisible ``\\xa0``) y la coma final, cambia la coma
    decimal por punto, y convierte "NO DEFINIDO" o el vacío en ``NaN``. Un número sin punto
    decimal se deja tal cual: lo corrige ``validar_coordenadas``.

    Parámetros:
        serie: valores de latitud o longitud (texto o número).

    Devuelve:
        Serie de números (``float``); ``NaN`` donde el texto no es un número.

    Sistema de coordenadas: grados de EPSG:4326 (si el dato está bien escrito).

    Ejemplo:
        >>> convertir_coordenada(["-0,19 ", "\\xa0-78.5", "NO DEFINIDO"]).tolist()
        [-0.19, -78.5, nan]
    """
    texto = pd.Series(serie, copy=True).astype("string")
    texto = texto.str.replace("\xa0", "", regex=False).str.replace(r"\s+", "", regex=True)
    texto = texto.str.replace(r",+$", "", regex=True).str.replace(",", ".", regex=False)
    texto = texto.mask(texto.str.upper().isin(["NODEFINIDO", ""]))
    return pd.to_numeric(texto, errors="coerce").astype(float)


def _nombre_unificado(texto: object) -> str:
    nombre = gi._normalizar_texto(go._reparar_codificacion(texto)).strip()
    nombre = re.sub(r"\bBCO\b\.?", "BANCO", nombre)
    nombre = re.sub(r"\bCOOPERATIVA\b", "COOP.", nombre)
    return REEMPLAZOS_INSTITUCION.get(nombre, nombre)


def unificar_instituciones(tabla: pd.DataFrame, columna: str = "institucion_escrita"
                           ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Unifica los nombres de institución escritos de varias formas, con una tabla visible.

    Primero repara la codificación, quita tildes y espacios sobrantes; luego aplica
    ``REEMPLAZOS_INSTITUCION`` (los mismos del ``fct_recode`` del script 3.2). Nada se corrige
    a mano fila por fila.

    Parámetros:
        tabla: tabla con la columna de nombres escritos.
        columna: nombre de esa columna.

    Devuelve:
        La tabla con la columna nueva ``institucion`` y un reporte con ``escrito``,
        ``unificado``, ``regla`` y ``registros`` (cuántos registros cambió cada reemplazo).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> t = pd.DataFrame({"institucion_escrita": ["CACEZCH", "CACECH"]})
        >>> unificar_instituciones(t)[0]["institucion"].tolist()
        ['CACECH', 'CACECH']
    """
    salida = tabla.copy()
    escritos = salida[columna].astype("string").fillna("")
    mapa = {valor: _nombre_unificado(valor) for valor in escritos.unique()}
    salida["institucion"] = escritos.map(mapa)
    filas = []
    for escrito, unificado in mapa.items():
        if escrito == unificado:
            continue
        base = gi._normalizar_texto(go._reparar_codificacion(escrito)).strip()
        regla = "tabla de reemplazos" if base in REEMPLAZOS_INSTITUCION else "tildes y espacios"
        filas.append({"escrito": escrito, "unificado": unificado, "regla": regla,
                      "registros": int((escritos == escrito).sum())})
    reporte = pd.DataFrame(filas, columns=["escrito", "unificado", "regla", "registros"])
    return salida, reporte.sort_values(["regla", "registros"], ascending=[True, False],
                                       ignore_index=True)


def _codigo_provincia_seguro(texto: object) -> str | None:
    if texto is None or pd.isna(texto):
        return None
    try:
        return gi._resolver_provincia(str(texto).strip())
    except ErrorGeoIA:
        return None


@functools.lru_cache(maxsize=1)
def _nombres_oficiales() -> tuple[pd.DataFrame, pd.DataFrame]:
    cantones = gi.cargar_limites("cantones")[["codigo_canton", "canton", "codigo_provincia"]]
    parroquias = gi.cargar_limites("parroquias")[["codigo_parroquia", "parroquia"]].copy()
    parroquias["codigo_canton"] = parroquias["codigo_parroquia"].str[:4]
    parroquias["codigo_provincia"] = parroquias["codigo_parroquia"].str[:2]
    cantones = cantones.assign(nombre=cantones["canton"].map(gi._normalizar_texto))
    parroquias = parroquias.assign(nombre=parroquias["parroquia"].map(gi._normalizar_texto))
    return pd.DataFrame(cantones), pd.DataFrame(parroquias)


def _buscar_canton(codigo_provincia: str | None, ciudad: object) -> tuple[str | None, str | None, str]:
    """Busca el cantón de una ciudad: (código de cantón, provincia propuesta, regla)."""
    nombre = gi._normalizar_texto(go._reparar_codificacion(ciudad))
    nombre = SINONIMOS_CIUDAD.get(nombre, nombre)
    if not nombre:
        return None, None, "ciudad vacía"
    cantones, parroquias = _nombres_oficiales()
    for tabla in (cantones, parroquias):
        propias = tabla[tabla["codigo_provincia"] == codigo_provincia]
        exacta = propias[propias["nombre"] == nombre]
        if len(exacta):
            return exacta["codigo_canton"].iloc[0], codigo_provincia, "ok"
    for tabla in (cantones, parroquias):
        propias = tabla[tabla["codigo_provincia"] == codigo_provincia]
        # "BAÑOS" es el comienzo de "BAÑOS DE AGUA SANTA"
        prefijo = propias[propias["nombre"].str.startswith(nombre + " ")]
        if len(prefijo):
            return prefijo["codigo_canton"].iloc[0], codigo_provincia, "ok"
        parecida = difflib.get_close_matches(nombre, propias["nombre"].tolist(), n=1, cutoff=0.85)
        if parecida:
            fila = propias[propias["nombre"] == parecida[0]].iloc[0]
            return fila["codigo_canton"], codigo_provincia, "ok"
    # Solo un CANTÓN con ese nombre en otra provincia justifica corregir la provincia;
    # una parroquia homónima (hay muchas "San José") no basta.
    en_pais = cantones[cantones["nombre"] == nombre]
    if en_pais["codigo_provincia"].nunique() == 1:
        fila = en_pais.iloc[0]
        return fila["codigo_canton"], fila["codigo_provincia"], "provincia corregida"
    return None, codigo_provincia, "ciudad sin cruzar"


def resolver_pertenencia(tabla: pd.DataFrame) -> pd.DataFrame:
    """Resuelve la provincia y el cantón de cada registro contra la tabla oficial del INEC.

    Es la versión robusta de las siete correcciones a mano del script 3.2 (Cayambe en
    Imbabura, Manta en Guayas…): la ciudad se busca entre los cantones y parroquias de **su**
    provincia; si está en otra provincia, se corrige por código DPA y se avisa.

    Parámetros:
        tabla: tabla con ``provincia_escrita`` y ``ciudad_escrita``.

    Devuelve:
        La tabla con ``codigo_provincia`` (corregido si hacía falta), ``codigo_canton`` y
        ``consistencia`` ("ok", "provincia corregida (de 10 a 17)", "ciudad sin cruzar" o
        "provincia sin cruzar"). Los códigos son texto.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> t = pd.DataFrame({"provincia_escrita": ["IMBABURA"], "ciudad_escrita": ["CAYAMBE"]})
        >>> resolver_pertenencia(t)["codigo_provincia"].iloc[0]  # doctest: +SKIP
        '17'
    """
    salida = tabla.copy()
    escrita = salida["provincia_escrita"].astype("string")
    provincias = {valor: _codigo_provincia_seguro(valor) for valor in escrita.dropna().unique()}
    declarada = escrita.map(provincias)
    claves = pd.DataFrame({"p": declarada, "c": salida["ciudad_escrita"]}).drop_duplicates()
    resultado = {}
    for p, c in claves.itertuples(index=False):
        if p is None or pd.isna(p):
            resultado[(p, c)] = (None, None, "provincia sin cruzar")
        else:
            resultado[(p, c)] = _buscar_canton(p, c)
    filas = [resultado[(p, c)] for p, c in zip(declarada, salida["ciudad_escrita"])]
    salida["codigo_canton"] = pd.array([f[0] for f in filas], dtype="string")
    salida["codigo_provincia"] = pd.array([f[1] for f in filas], dtype="string")
    reglas = []
    for (canton, propuesta, regla), original in zip(filas, declarada):
        if regla == "provincia corregida":
            regla = f"provincia corregida (de {original} a {propuesta})"
        reglas.append(regla)
    salida["consistencia"] = reglas
    return salida


def _leer_cajeros() -> pd.DataFrame:
    ruta = go._exigir_data_points("Cajeros_2020.xlsx")
    crudo = pd.read_excel(ruta, dtype=str)
    if crudo.shape[1] != len(_COLUMNAS_CAJEROS):
        raise ErrorGeoIA(f"{ruta.name} debería tener {len(_COLUMNAS_CAJEROS)} columnas y tiene "
                         f"{crudo.shape[1]}. Vuelva a descargar Data Points (datos/LEEME.md).")
    tabla = crudo.set_axis(list(_COLUMNAS_CAJEROS), axis=1)
    tabla.insert(0, "id_registro", np.arange(1, len(tabla) + 1))
    tabla["mes"] = pd.to_datetime(tabla["mes"]).dt.to_period("M").dt.to_timestamp()
    for columna in ("region", "zona", "ubicacion", "marca", "numero_cajero", "nombre_cajero",
                    "direccion", "provincia_escrita", "ciudad_escrita"):
        tabla[columna] = tabla[columna].map(go._reparar_codificacion).str.strip()
    tabla, _ = unificar_instituciones(tabla)
    tabla["id_cajero"] = tabla["institucion"] + "-" + tabla["numero_cajero"]
    tabla["latitud_leida"] = convertir_coordenada(tabla["latitud_original"])
    tabla["longitud_leida"] = convertir_coordenada(tabla["longitud_original"])
    tabla = resolver_pertenencia(tabla)
    tabla["origen"] = ROTULO_CAJEROS
    return tabla


@functools.lru_cache(maxsize=2)
def _cajeros(validados: bool) -> pd.DataFrame:
    if not validados:
        return _leer_cajeros()
    if _RUTA_CACHE.exists():
        capa = gpd.read_file(_RUTA_CACHE)
        for columna in ("codigo_provincia", "codigo_canton", "provincia_detectada",
                        "codigo_subcircuito", "numero_cajero"):
            if columna in capa:
                capa[columna] = capa[columna].astype("string")
        capa["mes"] = pd.to_datetime(capa["mes"])
        return capa
    capa = asignar_subcircuito(validar_coordenadas(_leer_cajeros()))
    gi._guardar_cache(capa, _RUTA_CACHE, driver="GPKG")
    return capa


def cargar_cajeros(validados: bool = True) -> gpd.GeoDataFrame | pd.DataFrame:
    """Carga los cajeros de 2020 (enero a abril), listos para la clase.

    Lee ``Cajeros_2020.xlsx`` de Data Points, unifica los nombres de institución, convierte
    las coordenadas a número y resuelve provincia y cantón contra la tabla oficial. Con
    ``validados=True`` además aplica el semáforo de calidad y asigna el subcircuito (se guarda
    una copia en ``datos/generados`` para no recalcular).

    Parámetros:
        validados: si es True, devuelve el GeoDataFrame con ``calidad`` y ``semaforo``.

    Devuelve:
        DataFrame (``validados=False``) o GeoDataFrame en EPSG:4326, un registro por cajero y
        mes, rotulado "simulado (modificado por el autor)".

    Sistema de coordenadas: entrega EPSG:4326.

    Ejemplo:
        >>> len(cargar_cajeros(validados=False))  # doctest: +SKIP
        25028
    """
    return _cajeros(bool(validados)).copy()


# ---------------------------------------------------------------------------
# Diagnóstico de calidad (§16)
# ---------------------------------------------------------------------------


def _en_rango(lat, lon) -> np.ndarray:
    r = RANGO_CONTINENTAL
    lat = np.asarray(lat, dtype=float)
    lon = np.asarray(lon, dtype=float)
    return ((lat >= r["lat_min"]) & (lat <= r["lat_max"])
            & (lon >= r["lon_min"]) & (lon <= r["lon_max"]))


@functools.lru_cache(maxsize=1)
def _poligonos_preparados() -> pd.Series:
    poligonos = go._poligonos_provincias()
    shapely.prepare(poligonos.to_numpy())
    return poligonos


def _dentro_de(codigos, lon, lat) -> np.ndarray:
    """True si cada punto cae dentro del polígono de su provincia (todo de una vez)."""
    poligonos = _poligonos_preparados()
    codigos = pd.Series(codigos, dtype="string").to_numpy(dtype=object)
    lon = np.asarray(lon, dtype=float)
    lat = np.asarray(lat, dtype=float)
    salida = np.zeros(len(codigos), dtype=bool)
    validos = (pd.notna(codigos) & np.isin(codigos, poligonos.index.to_numpy())
               & ~np.isnan(lon) & ~np.isnan(lat))
    if validos.any():
        geometrias = poligonos.reindex(codigos[validos]).to_numpy()
        salida[validos] = shapely.contains(geometrias, shapely.points(lon[validos], lat[validos]))
    return salida


def _problema_formato(original: pd.Series) -> pd.Series:
    texto = original.astype("string")
    vacio = texto.isna() | texto.str.strip().str.upper().isin(["NO DEFINIDO", ""])
    directo = pd.to_numeric(texto, errors="coerce")
    sin_punto = directo.abs() >= 1000
    return (~vacio & (directo.isna() | sin_punto)).fillna(False).astype(bool)


def diagnosticar_calidad(tabla: pd.DataFrame) -> pd.DataFrame:
    """Revisa la base con las cinco preguntas de calidad de datos (marco DAMA).

    No modifica la tabla: solo cuenta. Las dimensiones son completitud (¿falta algo?), validez
    (¿tiene un formato posible?), unicidad (¿hay repetidos?), consistencia (¿se contradice?) y
    exactitud (¿coincide con la realidad?).

    Parámetros:
        tabla: los cajeros de ``cargar_cajeros(validados=False)`` (o una tabla con las mismas
            columnas).

    Devuelve:
        DataFrame de 5 filas con ``dimension``, ``pregunta``, ``registros``, ``porcentaje`` y
        ``ejemplo``.

    Sistema de coordenadas: EPSG:4326 para ubicar los puntos en su provincia.

    Ejemplo:
        >>> diagnosticar_calidad(cargar_cajeros(validados=False))["dimension"].tolist()  # doctest: +SKIP
        ['completitud', 'validez', 'unicidad', 'consistencia', 'exactitud']
    """
    total = len(tabla)
    lat_o = tabla["latitud_original"].astype("string")
    lon_o = tabla["longitud_original"].astype("string")

    def vacio(s):
        return (s.isna() | s.str.strip().str.upper().isin(["NO DEFINIDO", ""])).astype(bool)

    falta = vacio(lat_o) | vacio(lon_o)
    formato = _problema_formato(lat_o) | _problema_formato(lon_o)
    repetido = tabla.duplicated(["institucion", "nombre_cajero", "mes"], keep=False)
    inconsistente = tabla["consistencia"].astype(str) != "ok"
    lat = tabla["latitud_leida"].to_numpy(dtype=float)
    lon = tabla["longitud_leida"].to_numpy(dtype=float)
    medible = ~falta.to_numpy() & ~formato.to_numpy() & ~np.isnan(lat) & ~np.isnan(lon)
    inexacto = medible & ~_dentro_de(tabla["codigo_provincia"], lon, lat)

    def ejemplo(mascara, columnas):
        filas = tabla.loc[np.asarray(mascara, dtype=bool), columnas]
        if filas.empty:
            return "—"
        fila = filas.iloc[0]
        return " · ".join(f"{c}={fila[c]!r}" for c in columnas)

    filas = [
        ("completitud", "¿Falta algo?", falta, ["latitud_original", "longitud_original"]),
        ("validez", "¿Tiene un formato posible?", formato,
         ["latitud_original", "longitud_original"]),
        ("unicidad", "¿Hay repetidos? (misma institución y nombre de cajero en el mismo mes)",
         repetido, ["institucion", "nombre_cajero", "mes"]),
        ("consistencia", "¿Se contradice? (ciudad que no es de su provincia)", inconsistente,
         ["provincia_escrita", "ciudad_escrita", "consistencia"]),
        ("exactitud", "¿Coincide con la realidad? (punto fuera de su provincia o del país)",
         inexacto, ["provincia_escrita", "latitud_leida", "longitud_leida"]),
    ]
    return pd.DataFrame([
        {"dimension": d, "pregunta": p, "registros": int(np.sum(m)),
         "porcentaje": round(100 * float(np.sum(m)) / total, 2) if total else 0.0,
         "ejemplo": ejemplo(m, cols)}
        for d, p, m, cols in filas
    ])


def revisar_provincia_ciudad(tabla: pd.DataFrame) -> pd.DataFrame:
    """Lista las combinaciones de provincia y ciudad que no cuadran con la tabla oficial.

    Parámetros:
        tabla: cajeros con ``provincia_escrita``, ``ciudad_escrita``, ``codigo_provincia`` y
            ``consistencia`` (de ``cargar_cajeros(validados=False)``).

    Devuelve:
        DataFrame con ``provincia_escrita``, ``ciudad_escrita``, ``consistencia``,
        ``codigo_provincia`` (la propuesta por código DPA) y ``registros``, de mayor a menor.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> revisar_provincia_ciudad(cargar_cajeros(validados=False)).head(3)  # doctest: +SKIP
    """
    raros = tabla[tabla["consistencia"].astype(str) != "ok"]
    columnas = ["provincia_escrita", "ciudad_escrita", "consistencia", "codigo_provincia"]
    return (raros.groupby(columnas, dropna=False).size().rename("registros").reset_index()
            .sort_values("registros", ascending=False, ignore_index=True))


# ---------------------------------------------------------------------------
# Direcciones con reglas (§17)
# ---------------------------------------------------------------------------

_TILDE_DE_ENIE = "̃"


def limpiar_direccion(texto: object) -> str:
    """Limpia el formato de una dirección: mayúsculas, sin tildes (conservando la Ñ), sin "S/N",
    sin signos sueltos y con espacios simples.

    Corrige dos errores del material en R: el script 3.2 convertía "RUMIÑAHUI" en
    "RUMINAHUI", y el 3.3 aplicaba dos veces ``chartr`` y las tildes nunca se quitaban.

    Parámetros:
        texto: la dirección como venga escrita (``None`` o vacío devuelven "").

    Devuelve:
        La dirección limpia.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> limpiar_direccion("Av. Amazonas N36-152 y NNUU, s/n")
        'AV AMAZONAS N36 152 Y NNUU'
    """
    if texto is None or (not isinstance(texto, str) and pd.isna(texto)):
        return ""
    texto = str(texto).upper()
    texto = "".join(c for c in unicodedata.normalize("NFD", texto)
                    if unicodedata.category(c) != "Mn" or c == _TILDE_DE_ENIE)
    texto = unicodedata.normalize("NFC", texto)
    texto = re.sub(r"\bS\s*/\s*N\b", " ", texto)                # sin número
    texto = re.sub(r"[.,;:#\-/()\"'`]", " ", texto)             # signos sueltos
    return re.sub(r"\s+", " ", texto).strip()                   # espacios dobles


@functools.lru_cache(maxsize=1)
def palabras_vacias() -> frozenset[str]:
    """Devuelve las palabras vacías del curso: las que no ayudan a ubicar una dirección.

    Junta la lista de ``datos/publicos/StopWords/CustomStopWords.xlsx`` con
    ``PALABRAS_VACIAS_PROPIAS`` y saca toda palabra con dígitos, para no borrar números de casa
    (como hacía el script 3.3).

    Devuelve:
        Conjunto de palabras limpias (mayúsculas, sin tildes, con Ñ).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> "SECTOR" in palabras_vacias()
        True
    """
    if not RUTA_PALABRAS_VACIAS.exists():
        raise ErrorGeoIA(f"No encontré {RUTA_PALABRAS_VACIAS}. Vuelva a descargar el repositorio "
                         "del curso: la lista de palabras vacías viene incluida.")
    lista = pd.read_excel(RUTA_PALABRAS_VACIAS)["Palabra"].dropna().astype(str)
    palabras = {limpiar_direccion(p) for p in lista} | set(PALABRAS_VACIAS_PROPIAS)
    return frozenset(p for p in palabras
                     if p and " " not in p and not any(ch.isdigit() for ch in p))


def palabras_direccion(texto: object) -> list[str]:
    """Limpia una dirección, la parte en palabras y quita las palabras vacías.

    Parámetros:
        texto: la dirección.

    Devuelve:
        Lista de palabras útiles, en orden; los números se conservan.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> palabras_direccion("Av. Amazonas N36-152 y Naciones Unidas, sector Iñaquito")
        ['AMAZONAS', 'N36', '152', 'NACIONES', 'UNIDAS', 'IÑAQUITO']
    """
    vacias = palabras_vacias()
    return [p for p in limpiar_direccion(texto).split() if p not in vacias]


def _documentos(textos) -> list[str]:
    return [" ".join(palabras_direccion(t)) for t in textos]


def _vectorizador() -> CountVectorizer:
    return CountVectorizer(analyzer=str.split, lowercase=False)


def similitud_direcciones(a, b):
    """Mide cuánto se parecen dos direcciones (0 = nada en común, 1 = iguales).

    Cada dirección se vuelve un vector de conteos de palabras útiles y se mide el coseno del
    ángulo entre los dos vectores (``CountVectorizer`` y ``cosine_similarity`` de
    scikit-learn), como ``pairwise_similarity`` del script 3.3.

    Parámetros:
        a, b: dos direcciones, o dos listas del mismo largo (se comparan par a par).

    Devuelve:
        Un número entre 0 y 1 (o un arreglo); ``NaN`` si alguna no tiene palabras útiles.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> similitud_direcciones("Av. Amazonas y NNUU", "amazonas y nnuu s/n")
        1.0
    """
    escalar = isinstance(a, str) or a is None
    lista_a = [a] if escalar else list(a)
    lista_b = [b] if escalar else list(b)
    if len(lista_a) != len(lista_b):
        raise ErrorGeoIA("Las dos listas de direcciones deben tener el mismo largo.")
    docs_a, docs_b = _documentos(lista_a), _documentos(lista_b)
    resultado = np.full(len(docs_a), np.nan)
    validos = np.array([bool(x) and bool(y) for x, y in zip(docs_a, docs_b)])
    if validos.any():
        usados_a = [d for d, v in zip(docs_a, validos) if v]
        usados_b = [d for d, v in zip(docs_b, validos) if v]
        vectorizador = _vectorizador().fit(usados_a + usados_b)
        va = normalize(vectorizador.transform(usados_a))
        vb = normalize(vectorizador.transform(usados_b))
        resultado[validos] = np.asarray(va.multiply(vb).sum(axis=1)).ravel()
    resultado = np.clip(np.round(resultado, 6), 0.0, 1.0)
    return float(resultado[0]) if escalar else resultado


def clasificar_similitud(valor):
    """Clasifica una similitud con la escala de aprobación del script 3.3.

    0,50 o más: aprueba · 0,40–0,49: semi aprueba · 0,30–0,39: revisar · 0,20–0,29: existen
    problemas · menos de 0,20: problemas. Los límites se incluyen en el nivel de arriba (0,20 es
    "existen problemas"). Corrige el ``which`` mal combinado del script 3.3.

    Parámetros:
        valor: un número o una lista; ``NaN`` significa que no había palabras útiles.

    Devuelve:
        La decisión (texto) o una Serie de decisiones; "sin dirección" si el valor es ``NaN``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> clasificar_similitud(0.25)
        'existen problemas'
    """
    escalar = np.isscalar(valor) or valor is None
    serie = pd.Series([valor] if escalar else list(valor), dtype=float)
    limites = sorted(limite for limite, _ in ESCALA_SIMILITUD if limite > 0)
    nombres = [nombre for _, nombre in sorted(ESCALA_SIMILITUD)]
    decision = pd.cut(serie, bins=[-np.inf, *limites, np.inf], labels=nombres,
                      right=False).astype(object)
    decision = decision.where(serie.notna(), "sin dirección")
    return decision.iloc[0] if escalar else decision.reset_index(drop=True)


def par_mas_parecido(tabla: pd.DataFrame, columna: str = "direccion",
                     grupo: str = "codigo_subcircuito",
                     excluir: str | None = "id_cajero") -> pd.DataFrame:
    """Busca, para cada dirección, la más parecida **dentro de su mismo grupo**.

    Como el script 3.3: solo se compara dentro del mismo subcircuito (así "AV. AMAZONAS" de
    Quito no se confunde con la de Lago Agrio). Si una fila no tiene subcircuito, se usa su
    cantón. No se compara una fila consigo misma ni con el mismo cajero de otro mes.

    Parámetros:
        tabla: tabla con la dirección, el grupo y (opcional) el identificador a excluir.
        columna: columna de la dirección.
        grupo: columna del grupo (``codigo_subcircuito``; si falta el valor, ``codigo_canton``).
        excluir: columna con el identificador que no se compara consigo mismo (o None).

    Devuelve:
        Copia de la tabla con ``direccion_limpia``, ``par_mas_parecido``, ``similitud`` y
        ``decision`` ("sin par" si el grupo no tiene con quién comparar).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> par_mas_parecido(cajeros.query("codigo_canton == '1701'"))  # doctest: +SKIP
    """
    salida = tabla.copy()
    if grupo in salida:
        claves = salida[grupo].astype("string")
    else:
        claves = pd.Series(pd.NA, index=salida.index, dtype="string")
    if "codigo_canton" in salida:
        claves = claves.fillna("cantón " + salida["codigo_canton"].astype("string"))
    if excluir:
        identidad = salida[excluir].astype(str)
    else:
        identidad = pd.Series(salida.index.astype(str), index=salida.index)
    unicos = pd.DataFrame({"clave": claves, "id": identidad,
                           "direccion": salida[columna]}).drop_duplicates(["clave", "id"])
    unicos = unicos.dropna(subset=["clave"])
    unicos["doc"] = _documentos(unicos["direccion"])
    unicos["limpia"] = unicos["direccion"].map(limpiar_direccion)
    par, similitud = {}, {}
    for clave, bloque in unicos.groupby("clave"):
        utiles = bloque[bloque["doc"] != ""]
        if len(utiles) < 2:
            continue
        matriz = cosine_similarity(_vectorizador().fit_transform(utiles["doc"]))
        ids = utiles["id"].to_numpy()
        matriz[ids[:, None] == ids[None, :]] = -1.0
        mejor = matriz.argmax(axis=1)
        limpias = utiles["limpia"].to_numpy()
        for i, fila_id in enumerate(ids):
            if matriz[i, mejor[i]] >= 0:
                par[(clave, fila_id)] = limpias[mejor[i]]
                similitud[(clave, fila_id)] = round(float(matriz[i, mejor[i]]), 6)
    llaves = list(zip(claves, identidad))
    salida["direccion_limpia"] = salida[columna].map(limpiar_direccion)
    salida["par_mas_parecido"] = [par.get(k) for k in llaves]
    salida["similitud"] = [similitud.get(k, np.nan) for k in llaves]
    decision = clasificar_similitud(salida["similitud"].to_numpy()).to_numpy()
    tiene_palabras = np.array([bool(d) for d in _documentos(salida[columna])])
    sin_par = salida["par_mas_parecido"].isna().to_numpy() & tiene_palabras
    salida["decision"] = np.where(sin_par, "sin par", decision)
    return salida


def estandarizar_direcciones(tabla: pd.DataFrame, columna: str = "direccion",
                             grupo: str = "codigo_subcircuito",
                             excluir: str | None = "id_cajero") -> pd.DataFrame:
    """Aplica los cuatro pasos de §17 y devuelve la "dirección estandarizada".

    Limpia, quita palabras vacías, parte en palabras y busca el par más parecido dentro del
    mismo grupo, con su similitud y su decisión.

    Parámetros:
        tabla, columna, grupo, excluir: como en ``par_mas_parecido``.

    Devuelve:
        DataFrame con ``direccion``, ``direccion_limpia``, ``palabras``,
        ``par_mas_parecido``, ``similitud`` y ``decision``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> estandarizar_direcciones(cajeros.head(50))  # doctest: +SKIP
    """
    resultado = par_mas_parecido(tabla, columna, grupo, excluir)
    resultado["palabras"] = resultado[columna].map(palabras_direccion)
    columnas = ["direccion_limpia", "palabras", "par_mas_parecido", "similitud", "decision"]
    return resultado[[columna, *columnas]].rename(columns={columna: "direccion"})


# ---------------------------------------------------------------------------
# Semáforo de calidad de coordenadas (§19)
# ---------------------------------------------------------------------------

_VERSIONES_LATITUD = ("d.ddd", "0.d", "0.0d", "0.00d", "0.000d",
                      "-d.ddd", "-0.d", "-0.0d", "-0.00d", "-0.000d")
_VERSIONES_LONGITUD = ("original", "-dd.resto")


def _digitos(valores) -> pd.Series:
    texto = pd.Series(valores, copy=False).astype("string").fillna("")
    texto = texto.str.replace(r"(?i)NO\s*DEFINIDO", "", regex=True)
    return texto.str.replace(r"\D", "", regex=True)


def corregir_latitud(valores) -> pd.DataFrame:
    """Genera de una vez las 10 versiones posibles de una latitud mal escrita.

    Quita el signo y los puntos y deja los dígitos *d*; luego prueba el punto después del
    primer dígito, "0.", "0.0", "0.00" y "0.000", cada una con y sin signo menos. Es lo que el
    script 3.2 hacía en diez bloques repetidos. Las versiones fuera de Ecuador continental
    quedan vacías.

    Parámetros:
        valores: latitudes como texto o número (por ejemplo ``"-1226826"``).

    Devuelve:
        DataFrame con una columna por versión (``"d.ddd"``, ``"0.d"``… ``"-0.000d"``).

    Sistema de coordenadas: grados de EPSG:4326.

    Ejemplo:
        >>> corregir_latitud(["-1226826"])["-d.ddd"].iloc[0]
        -1.226826
    """
    d = _digitos(valores)
    texto = {
        "d.ddd": d.str[:1] + "." + d.str[1:],
        "0.d": "0." + d,
        "0.0d": "0.0" + d,
        "0.00d": "0.00" + d,
        "0.000d": "0.000" + d,
    }
    versiones = {}
    for nombre, valor in texto.items():
        numero = pd.to_numeric(valor.where(d != ""), errors="coerce")
        versiones[nombre] = numero
        versiones["-" + nombre] = -numero
    tabla = pd.DataFrame(versiones, index=d.index)[list(_VERSIONES_LATITUD)].astype(float)
    r = RANGO_CONTINENTAL
    return tabla.where((tabla >= r["lat_min"]) & (tabla <= r["lat_max"]) & (tabla != 0))


def corregir_longitud(valores) -> pd.DataFrame:
    """Genera las dos versiones de una longitud: la original y "-dd.resto".

    La regla del script 3.2 quita signos y puntos, pone el punto después de los dos primeros
    dígitos y agrega el signo menos. Funciona porque toda la longitud continental empieza con
    -7X u -8X; **no sirve para Galápagos** (-89 a -92), que queda fuera a propósito.

    Parámetros:
        valores: longitudes como texto o número.

    Devuelve:
        DataFrame con las columnas ``"original"`` y ``"-dd.resto"``; vacías si quedan fuera del
        rango continental.

    Sistema de coordenadas: grados de EPSG:4326.

    Ejemplo:
        >>> corregir_longitud(["-78485123"])["-dd.resto"].iloc[0]
        -78.485123
    """
    serie = pd.Series(valores, copy=False)
    d = _digitos(serie)
    tabla = pd.DataFrame({
        "original": convertir_coordenada(serie).to_numpy(),
        "-dd.resto": -pd.to_numeric((d.str[:2] + "." + d.str[2:]).where(d.str.len() >= 3),
                                    errors="coerce").to_numpy(),
    }, index=serie.index).astype(float)
    r = RANGO_CONTINENTAL
    return tabla.where((tabla >= r["lon_min"]) & (tabla <= r["lon_max"]))


def _costo_version(versiones: np.ndarray, leido: np.ndarray) -> np.ndarray:
    """0 si la versión es el valor leído, 1 si solo cambia el signo, 2 si mueve el punto."""
    leido = np.asarray(leido, dtype=float)[:, None]
    igual = np.isclose(versiones, leido, rtol=0, atol=1e-7)
    signo = np.isclose(versiones, -leido, rtol=0, atol=1e-7)
    return np.where(igual, 0, np.where(signo, 1, 2))


def _a_metros(lon, lat) -> np.ndarray:
    puntos = gpd.GeoSeries(shapely.points(np.asarray(lon, float), np.asarray(lat, float)),
                           crs=EPSG_GUARDAR)
    return puntos.to_crs(EPSG_MEDIR).to_numpy()


@functools.lru_cache(maxsize=1)
def _provincias_en_metros() -> pd.Series:
    poligonos = go._poligonos_provincias()
    return gpd.GeoSeries(poligonos, crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR)


def _provincia_detectada(lon, lat) -> np.ndarray:
    lon = np.asarray(lon, float)
    lat = np.asarray(lat, float)
    salida = np.full(len(lon), None, dtype=object)
    validos = ~np.isnan(lon) & ~np.isnan(lat)
    if validos.any():
        poligonos = _poligonos_preparados()
        arbol = shapely.STRtree(poligonos.to_numpy())
        indices = np.flatnonzero(validos)
        punto, poligono = arbol.query(shapely.points(lon[validos], lat[validos]),
                                      predicate="within")
        codigos = poligonos.index.to_numpy()
        salida[indices[punto]] = codigos[poligono]
    return salida


def validar_coordenadas(tabla: pd.DataFrame, imputar: bool = False) -> gpd.GeoDataFrame:
    """Pasa cada punto por los filtros del semáforo de calidad y le da una sola calidad.

    Pasos, en orden (cada uno trabaja solo con lo que los anteriores no resolvieron):

    0. Galápagos: se valida contra su provincia, sin correcciones (la regla de la longitud no
       sirve allí).
    1. ¿Está dentro de Ecuador continental?
    2. ¿Cae en su provincia declarada? → **alta** (verde).
    3. ¿El mismo cajero tiene puntos buenos en otros meses? → mediana: **media (herencia)**.
    4. ¿Queda a 100, 150 o 200 m del borde de su provincia (medido en EPSG:32717)? →
       **media (distancia …)**.
    5. ¿Se arregla moviendo el punto decimal o el signo? Se prueban todas las versiones de una
       vez: una sola cae en la provincia → **baja**; dos o más → **ambigua** (revisión).
    6. Nada funcionó → **sin corregir** (rojo).
    7. Solo con ``imputar=True``: los que no tienen coordenadas van al centro de su provincia
       como **imputada** (gris), que nunca entra a un análisis de puntos.

    Todo se hace para todos los puntos a la vez, sin recorrer provincia por provincia.

    Parámetros:
        tabla: cajeros con ``latitud_original``, ``longitud_original``, ``latitud_leida``,
            ``longitud_leida``, ``codigo_provincia`` e ``id_cajero``.
        imputar: si es True, aplica el paso 7.

    Devuelve:
        GeoDataFrame con ``latitud``, ``longitud``, ``calidad``, ``semaforo``, ``paso``,
        ``version_elegida``, ``versiones_validas``, ``provincia_detectada``,
        ``distancia_borde_m``, ``dispersion_m`` y ``nota``.

    Sistema de coordenadas: entrega EPSG:4326; las distancias se miden en EPSG:32717.

    Ejemplo:
        >>> validados = validar_coordenadas(cargar_cajeros(validados=False))  # doctest: +SKIP
        >>> validados["semaforo"].value_counts()  # doctest: +SKIP
    """
    t = tabla.reset_index(drop=True)
    n = len(t)
    codigos = t["codigo_provincia"].astype("string")
    cod = codigos.to_numpy(dtype=object)
    lat0 = t["latitud_leida"].to_numpy(dtype=float)
    lon0 = t["longitud_leida"].to_numpy(dtype=float)
    calidad = np.full(n, None, dtype=object)
    paso = np.zeros(n, dtype=int)
    lat = np.full(n, np.nan)
    lon = np.full(n, np.nan)
    version = np.full(n, "", dtype=object)
    versiones_validas = np.zeros(n, dtype=int)
    nota = np.full(n, "", dtype=object)
    distancia = np.full(n, np.nan)
    dispersion = np.full(n, np.nan)

    def asignar(mascara, valor, numero, nueva_lat=None, nueva_lon=None):
        mascara = mascara & pd.isna(calidad)
        calidad[mascara] = valor
        paso[mascara] = numero
        if nueva_lat is not None:
            lat[mascara] = np.asarray(nueva_lat)[mascara]
            lon[mascara] = np.asarray(nueva_lon)[mascara]
        return mascara

    dentro_leido = _dentro_de(codigos, lon0, lat0)

    # Paso 0: Galápagos (fuera del rango continental a propósito).
    galapagos = (codigos == "20").fillna(False).to_numpy(dtype=bool)
    nota[galapagos] = "Galápagos: fuera del rango continental a propósito"
    asignar(galapagos & dentro_leido, "alta", 0, lat0, lon0)
    asignar(galapagos, "sin corregir", 0)

    # Pasos 1 y 2: rango continental y provincia declarada.
    asignar(_en_rango(lat0, lon0) & dentro_leido, "alta", 2, lat0, lon0)

    # Paso 3: herencia entre meses (mediana de los puntos buenos del mismo cajero).
    altas = pd.DataFrame({"id": t["id_cajero"], "lat": lat, "lon": lon})[calidad == "alta"]
    if len(altas):
        mediana = altas.groupby("id")[["lat", "lon"]].median()
        xy = _a_metros(altas["lon"], altas["lat"])
        metros = pd.DataFrame({"id": altas["id"].to_numpy(), "x": shapely.get_x(xy),
                               "y": shapely.get_y(xy)})
        varianza = metros.groupby("id")[["x", "y"]].var(ddof=0)
        desvio = np.sqrt(varianza["x"] + varianza["y"])
        dispersion = t["id_cajero"].map(desvio).to_numpy(dtype=float)
        med_lat = t["id_cajero"].map(mediana["lat"]).to_numpy(dtype=float)
        med_lon = t["id_cajero"].map(mediana["lon"]).to_numpy(dtype=float)
        hereda = pd.isna(calidad) & ~galapagos & _dentro_de(codigos, med_lon, med_lat)
        asignar(hereda, "media (herencia)", 3, med_lat, med_lon)

    # Paso 4: distancia al borde de la provincia declarada, en metros.
    pendientes = pd.isna(calidad) & ~galapagos & _en_rango(lat0, lon0)
    pendientes &= np.isin(cod, _provincias_en_metros().index.to_numpy())
    if pendientes.any():
        indices = np.flatnonzero(pendientes)
        borde = _provincias_en_metros().reindex(cod[indices]).to_numpy()
        distancia[indices] = shapely.distance(borde, _a_metros(lon0[indices], lat0[indices]))
        for umbral in (100, 150, 200):
            asignar(pendientes & (distancia <= umbral), f"media (distancia {umbral})", 4,
                    lat0, lon0)

    # Paso 5: todas las versiones de latitud y longitud a la vez.
    pendientes = pd.isna(calidad) & ~galapagos
    if pendientes.any():
        indices = np.flatnonzero(pendientes)
        v_lat = corregir_latitud(t.loc[indices, "latitud_original"]).to_numpy()
        v_lon = corregir_longitud(t.loc[indices, "longitud_original"]).to_numpy()
        # Cuánto cambia cada versión: 0 = nada, 1 = solo el signo, 2 = mover el punto decimal.
        costo_lat = _costo_version(v_lat, lat0[indices])
        costo_lon = _costo_version(v_lon, lon0[indices])
        costo_lon[:, 0] = 0  # la longitud "original" no cambia nada
        n_lat, n_lon = v_lat.shape[1], v_lon.shape[1]
        cand_lat = np.repeat(v_lat, n_lon, axis=1).ravel()
        cand_lon = np.tile(v_lon, (1, n_lat)).ravel()
        costo = (np.repeat(costo_lat, n_lon, axis=1) + np.tile(costo_lon, (1, n_lat))).ravel()
        fila = np.repeat(np.arange(len(indices)), n_lat * n_lon)
        combinacion = np.tile(np.arange(n_lat * n_lon), len(indices))
        dentro = _dentro_de(np.repeat(cod[indices], n_lat * n_lon), cand_lon, cand_lat)
        buenas = pd.DataFrame({"fila": fila[dentro], "comb": combinacion[dentro],
                               "costo": costo[dentro],
                               "lat": np.round(cand_lat[dentro], 7),
                               "lon": np.round(cand_lon[dentro], 7)})
        # Se queda con la corrección más pequeña; solo hay ambigüedad dentro de ese nivel.
        minimo = buenas.groupby("fila")["costo"].transform("min")
        buenas = buenas[buenas["costo"] == minimo].drop_duplicates(["fila", "lat", "lon"])
        cuantas = buenas.groupby("fila").size()
        primera = buenas.groupby("fila").first()
        for f, total in cuantas.items():
            i = indices[f]
            versiones_validas[i] = total
            comb = int(primera.loc[f, "comb"])
            etiqueta = (f"lat: {_VERSIONES_LATITUD[comb // n_lon]} · "
                        f"lon: {_VERSIONES_LONGITUD[comb % n_lon]}")
            if total == 1:
                calidad[i], paso[i] = "baja", 5
                lat[i], lon[i] = primera.loc[f, "lat"], primera.loc[f, "lon"]
                version[i] = etiqueta
            else:
                calidad[i], paso[i] = "ambigua", 5
                nota[i] = f"{total} versiones caen en su provincia: revisar a mano"

    # Paso 6 y 7: sin corregir; imputación opcional (marcada y excluida).
    sin_coordenadas = np.isnan(lat0) | np.isnan(lon0)
    if imputar:
        centros = go._poligonos_provincias().representative_point()
        c_lat = pd.Series(cod).map(centros.y).to_numpy(dtype=float)
        c_lon = pd.Series(cod).map(centros.x).to_numpy(dtype=float)
        imputados = asignar(sin_coordenadas & ~np.isnan(c_lat), "imputada", 7, c_lat, c_lon)
        nota[imputados] = "imputada al centro de su provincia: no usar en análisis de puntos"
    asignar(np.ones(n, dtype=bool), "sin corregir", 6)

    salida = t.copy()
    salida["latitud"] = lat
    salida["longitud"] = lon
    salida["calidad"] = calidad
    salida["semaforo"] = pd.Series(calidad).map(SEMAFORO).to_numpy()
    salida["paso"] = paso
    salida["version_elegida"] = version
    salida["versiones_validas"] = versiones_validas
    salida["provincia_detectada"] = pd.array(_provincia_detectada(lon0, lat0), dtype="string")
    salida["distancia_borde_m"] = np.round(distancia, 1)
    salida["dispersion_m"] = np.round(dispersion, 1)
    salida["nota"] = nota
    geometria = [shapely.Point(x, y) if not (np.isnan(x) or np.isnan(y)) else None
                 for x, y in zip(lon, lat)]
    return gpd.GeoDataFrame(salida, geometry=geometria, crs=EPSG_GUARDAR)


def puntos_para_analisis(validados: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Deja solo los puntos en los que se puede confiar para un análisis de puntos.

    Excluye rojo (sin corregir), revisión (ambiguos) y gris (imputados): un punto imputado al
    centro de su provincia crea grupos falsos que después parecen clusters (módulo 07).

    Parámetros:
        validados: salida de ``validar_coordenadas`` o de ``cargar_cajeros()``.

    Devuelve:
        GeoDataFrame con los verdes, amarillos y naranjas.

    Sistema de coordenadas: EPSG:4326.

    Ejemplo:
        >>> puntos_para_analisis(cargar_cajeros())["semaforo"].unique()  # doctest: +SKIP
    """
    return validados[validados["semaforo"].isin(["verde", "amarillo", "naranja"])].copy()


def asignar_subcircuito(validados: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Asigna a cada punto confiable el subcircuito de policía donde cae, en una sola operación.

    El script 3.3 recorría subcircuito por subcircuito con ``st_intersects``; aquí es una sola
    unión espacial con ``predicate="within"``. Los rojos, ambiguos e imputados quedan sin
    subcircuito.

    Parámetros:
        validados: salida de ``validar_coordenadas``.

    Devuelve:
        La misma capa con ``codigo_subcircuito`` y ``nombre_subcircuito`` (texto).

    Sistema de coordenadas: EPSG:4326.

    Ejemplo:
        >>> asignar_subcircuito(validar_coordenadas(cajeros))  # doctest: +SKIP
    """
    salida = validados.drop(columns=["codigo_subcircuito", "nombre_subcircuito"],
                            errors="ignore").copy()
    confiables = puntos_para_analisis(salida)
    subcircuitos = go.cargar_subcircuitos()[["codigo_subcircuito", "subcircuito", "geometry"]]
    unidos = gpd.sjoin(confiables[["geometry"]], subcircuitos, how="left", predicate="within")
    unidos = unidos[~unidos.index.duplicated(keep="first")]
    salida["codigo_subcircuito"] = unidos["codigo_subcircuito"].reindex(salida.index).astype("string")
    salida["nombre_subcircuito"] = unidos["subcircuito"].reindex(salida.index).astype("string")
    return salida


def resumen_semaforo(validados: pd.DataFrame, provincia: str | None = None,
                     institucion: str | None = None) -> pd.DataFrame:
    """Cuenta cuántos puntos hay de cada color del semáforo, en número y porcentaje.

    Parámetros:
        validados: salida de ``validar_coordenadas`` o de ``cargar_cajeros()``.
        provincia: nombre o código para filtrar (opcional).
        institucion: nombre de la institución para filtrar (opcional).

    Devuelve:
        DataFrame con ``semaforo``, ``registros`` y ``porcentaje``, en orden de confianza
        (verde → gris). Incluye los colores en cero.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> resumen_semaforo(cargar_cajeros(), provincia="Guayas")  # doctest: +SKIP
    """
    datos = _filtrar_cajeros(validados, provincia, institucion)
    conteo = datos["semaforo"].value_counts().reindex(list(COLORES_SEMAFORO), fill_value=0)
    total = int(conteo.sum())
    return pd.DataFrame({
        "semaforo": conteo.index,
        "registros": conteo.to_numpy().astype(int),
        "porcentaje": np.round(100 * conteo.to_numpy() / total, 2) if total else 0.0,
    })


#: Equivalencia entre las calidades del script 3.2 en R y las de Python.
EQUIVALENCIAS_R = {
    "alta": "alta",
    "medio.herencia": "media (herencia)",
    "medio.bajo.union.no.lat.lon": "media (herencia)",
    "media (distancia 100)": "media (distancia 100)",
    "media (distancia 150)": "media (distancia 150)",
    "media (distancia 200)": "media (distancia 200)",
    "bajo.menos.manual": "baja",
    "No.corregida": "sin corregir",
    "No.corregida.sin.geo": "sin corregir",
}


def comparar_con_r(validados: pd.DataFrame | None = None) -> dict:
    """Compara el semáforo de Python con la calidad que calculó el script 3.2 en R.

    La salida de R (``capa_competencia_1.csv``, solo enero y febrero) se une a los cajeros por
    mes, institución (unificada igual en los dos lados) y número de cajero. Solo se comparan
    los registros que se pueden emparejar.

    Parámetros:
        validados: salida de ``validar_coordenadas`` (por defecto, ``cargar_cajeros()``).

    Devuelve:
        Diccionario con ``matriz`` (filas: calidad en R; columnas: calidad en Python),
        ``coincidencia`` (proporción de 0 a 1), ``filas_cruzadas`` y ``filas_r``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> comparar_con_r()["coincidencia"]  # doctest: +SKIP
    """
    if validados is None:
        validados = cargar_cajeros()
    ruta = go._exigir_data_points("capa_competencia_1.csv")
    r = pd.read_csv(ruta, dtype=str).drop(columns=["mes", "year"], errors="ignore")
    columnas = list(r.columns)
    r = r.rename(columns={columnas[0]: "mes", columnas[1]: "institucion_r",
                          columnas[6]: "numero_cajero", "calidad.info": "calidad_r"})
    r["mes"] = pd.to_datetime(r["mes"]).dt.tz_localize(None).dt.to_period("M").dt.to_timestamp()
    r["institucion"] = r["institucion_r"].map(_nombre_unificado)
    r["numero_cajero"] = r["numero_cajero"].str.strip()
    r = r.drop_duplicates(["mes", "institucion", "numero_cajero"])
    python = pd.DataFrame(validados)[["mes", "institucion", "numero_cajero", "calidad"]].copy()
    python["mes"] = pd.to_datetime(python["mes"])
    python["numero_cajero"] = python["numero_cajero"].astype(str).str.strip()
    unidos = r.merge(python, on=["mes", "institucion", "numero_cajero"], how="inner")
    unidos["calidad_r_equivalente"] = unidos["calidad_r"].map(EQUIVALENCIAS_R)
    matriz = pd.crosstab(unidos["calidad_r"], unidos["calidad"])
    coincide = unidos["calidad_r_equivalente"] == unidos["calidad"]
    return {"matriz": matriz, "coincidencia": round(float(coincide.mean()), 4),
            "filas_cruzadas": int(len(unidos)), "filas_r": int(len(r)),
            "detalle": unidos}


def mapa_semaforo(validados: gpd.GeoDataFrame, provincia: str | None = None,
                  institucion: str | None = None, mes=None) -> folium.Map:
    """Dibuja los cajeros con el color de su semáforo de calidad.

    Cada color es una capa que se prende y apaga. Los rojos y los ambiguos no tienen punto
    confiable: se dibujan en su coordenada leída (si cae en el país) para que se vea el
    problema, con borde punteado.

    Parámetros:
        validados: salida de ``validar_coordenadas`` o de ``cargar_cajeros()``.
        provincia: nombre o código (opcional).
        institucion: nombre de la institución (opcional).
        mes: primer día del mes, por ejemplo "2020-04-01" (opcional; evita repetir cajeros).

    Devuelve:
        Mapa de folium con leyenda.

    Sistema de coordenadas: usa EPSG:4326 (folium recibe [latitud, longitud]).

    Ejemplo:
        >>> mapa_semaforo(cargar_cajeros(), "Guayas", mes="2020-04-01")  # doctest: +SKIP
    """
    datos = _filtrar_cajeros(validados, provincia, institucion, mes)
    if datos.empty:
        raise ErrorGeoIA("No hay cajeros con esos filtros. Pruebe con otra provincia, "
                         "institución o mes.")
    lat = datos["latitud"].fillna(datos["latitud_leida"])
    lon = datos["longitud"].fillna(datos["longitud_leida"])
    visibles = _en_rango(lat, lon)
    if not visibles.any():
        raise ErrorGeoIA("Ningún cajero de esa selección tiene un punto dentro del país.")
    mapa = folium.Map(tiles=go._TILES, control_scale=True)
    mapa.fit_bounds([[lat[visibles].min(), lon[visibles].min()],
                     [lat[visibles].max(), lon[visibles].max()]])
    for color, hexa in COLORES_SEMAFORO.items():
        elegidos = (datos["semaforo"] == color).to_numpy() & visibles
        if not elegidos.any():
            continue
        grupo = folium.FeatureGroup(name=f"{color} ({int(elegidos.sum())})")
        dudoso = color in ("rojo", "revisión", "gris")
        sub = datos[elegidos]
        for y, x, (_, fila) in zip(lat[elegidos], lon[elegidos], sub.iterrows()):
            texto = (f"<b>{fila['institucion']}</b><br>{fila['direccion']}<br>"
                     f"Calidad: {fila['calidad']}<br>{fila['nota']}")
            folium.CircleMarker([y, x], radius=4, color=hexa, fill=True, fill_opacity=0.75,
                                dash_array="3" if dudoso else None, weight=1.5,
                                popup=folium.Popup(texto, max_width=260)).add_to(grupo)
        grupo.add_to(mapa)
    filas = "".join(f'<div><span style="color:{h}">●</span> {c}</div>'
                    for c, h in COLORES_SEMAFORO.items())
    leyenda = (f'<div style="position:fixed;bottom:24px;left:12px;z-index:9999;background:white;'
               f'padding:6px 10px;border-radius:6px;font-size:12px;box-shadow:0 0 4px #888">'
               f"<b>Semáforo</b>{filas}<i>{ROTULO_CAJEROS}</i></div>")
    mapa.get_root().html.add_child(folium.Element(leyenda))
    folium.LayerControl(collapsed=False).add_to(mapa)
    return mapa


# ---------------------------------------------------------------------------
# Puente con el módulo 02: abrir la caja negra de reparar_coordenadas
# ---------------------------------------------------------------------------


def explicar_reparacion(provincia: str | None = None) -> pd.DataFrame:
    """Abre la caja negra con la que el módulo 02 reparó las coordenadas de los incidentes.

    En ``Delitos ECU`` las coordenadas perdieron el punto decimal (-2.19e12). La reparación
    prueba dividir entre 1, 10, 100… (20 versiones) y se queda con la **primera** longitud
    dentro del Ecuador y la **primera** latitud que cae en la provincia declarada. Esta función
    hace lo mismo, paso a paso, y muestra cuántas versiones había y cuál se eligió.

    Parámetros:
        provincia: nombre o código para mostrar solo esa provincia (opcional; el cálculo es el
            mismo).

    Devuelve:
        DataFrame con ``latitud_original``, ``longitud_original``, ``divisor_longitud``,
        ``versiones_validas_latitud`` (cuántas caen en el país), ``versiones_en_provincia``,
        ``divisor_latitud``, ``seria_ambiguo`` (latitud reparada con más de una versión en la
        provincia: el semáforo la mandaría a revisión),
        ``latitud``, ``longitud`` y ``estado_coordenadas`` (idéntico al del módulo 02).

    Sistema de coordenadas: entrega grados de EPSG:4326.

    Ejemplo:
        >>> explicar_reparacion("Pichincha")["divisor_latitud"].value_counts()  # doctest: +SKIP
    """
    tabla = go.cargar_incidentes(reparados=False)
    if provincia is not None:
        tabla = tabla[tabla["codigo_provincia"] == gi._resolver_provincia(provincia)]
    tabla = tabla.reset_index(drop=True)
    limites = gi.LIMITES_ECUADOR
    potencias = 10.0 ** np.arange(20)

    def versiones(valores, minimo, maximo):
        v = pd.to_numeric(valores, errors="coerce").to_numpy(dtype=float)[:, None] / potencias
        return np.where((v < minimo) | (v > maximo) | (v == 0), np.nan, v)

    lat_v = versiones(tabla["latitud_original"], limites["lat_min"], limites["lat_max"])
    lon_v = versiones(tabla["longitud_original"], limites["lon_min"], limites["lon_max"])
    hay_lon = ~np.isnan(lon_v).all(axis=1)
    k_lon = np.argmax(~np.isnan(lon_v), axis=1)
    longitud = np.where(hay_lon, lon_v[np.arange(len(tabla)), k_lon], np.nan)
    n, k = lat_v.shape
    en_provincia = _dentro_de(np.repeat(tabla["codigo_provincia"].astype("string").to_numpy(
        dtype=object), k), np.repeat(longitud, k), lat_v.ravel()).reshape(n, k)
    hay_lat = en_provincia.any(axis=1)
    k_lat = np.argmax(en_provincia, axis=1)
    salida = tabla[["id_incidente", "delito", "provincia", "codigo_provincia", "canton",
                    "parroquia", "codigo_parroquia", "subcircuito", "codigo_subcircuito",
                    "latitud_original", "longitud_original"]].copy()
    salida["divisor_longitud"] = np.where(hay_lon, potencias[k_lon], np.nan)
    salida["versiones_validas_latitud"] = (~np.isnan(lat_v)).sum(axis=1)
    salida["versiones_en_provincia"] = en_provincia.sum(axis=1)
    salida["divisor_latitud"] = np.where(hay_lat, potencias[k_lat], np.nan)
    # Si la latitud ya venía bien escrita (divisor 1), dividirla más no es otra lectura posible.
    salida["seria_ambiguo"] = (salida["versiones_en_provincia"] > 1) & (
        salida["divisor_latitud"] > 1)
    salida["latitud"] = np.where(hay_lat, lat_v[np.arange(n), k_lat], np.nan)
    salida["longitud"] = np.where(hay_lat, longitud, np.nan)
    salida["estado_coordenadas"] = np.where(hay_lat, "reparada", "sin reparar")
    salida["origen"] = "simulado"
    return salida


def _filtrar_cajeros(tabla: pd.DataFrame, provincia=None, institucion=None, mes=None):
    datos = tabla
    if provincia is not None:
        datos = datos[datos["codigo_provincia"] == gi._resolver_provincia(provincia)]
    if institucion is not None:
        nombre = _nombre_unificado(institucion)
        if nombre not in set(tabla["institucion"]):
            parecidas = difflib.get_close_matches(nombre, sorted(set(tabla["institucion"])), n=3)
            raise ErrorGeoIA(f"No encontré la institución '{institucion}'. "
                             f"¿Quiso decir: {', '.join(parecidas) or 'ninguna parecida'}?")
        datos = datos[datos["institucion"] == nombre]
    if mes is not None:
        datos = datos[pd.to_datetime(datos["mes"]) == pd.Timestamp(mes)]
    return datos


# ---------------------------------------------------------------------------
# Muestra simulada de direcciones con respuesta conocida (§18 y §19)
# ---------------------------------------------------------------------------

_REFERENCIAS = ("FRENTE AL PARQUE", "JUNTO A LA FARMACIA", "DIAGONAL A LA IGLESIA",
                "DONDE ERA EL SUPERMAXI VIEJO", "A LADO DE LA PANADERIA", "",
                # referencias sin palabra clave: las reglas no las reconocen
                "CASA DEL PORTON VERDE", "EDIFICIO AZUL DE TRES PISOS")
#: Formas de unir la calle con su intersección; las tres últimas confunden a las reglas.
_CONECTORES = ("y", "Y", "e", "y", "esq.", "intersección con", "esquina con")
_CALLES_GENERICAS = re.compile(r"^(CALLE [A-Z0-9]{1,2}|PASAJE.*|[NSEO]{1,2}\s?\d+\w*|S\d+\w*)$")


@functools.lru_cache(maxsize=1)
def _cruces_osm() -> pd.DataFrame:
    vias = go.cargar_osm("vias")
    vias = vias[vias["tipo_via"].isin(["primary", "secondary", "tertiary"])
                & vias["nombre"].str.len().ge(8)]
    vias = vias[~vias["nombre"].map(limpiar_direccion).str.match(_CALLES_GENERICAS)
                & ~vias["nombre"].str.contains("[,;]")]
    calles = vias.dissolve(by="nombre").reset_index()[["nombre", "geometry"]]
    arbol = shapely.STRtree(calles.geometry.to_numpy())
    i, j = arbol.query(calles.geometry.to_numpy(), predicate="intersects")
    pares = pd.DataFrame({"i": i, "j": j})
    pares = pares[pares["i"] < pares["j"]]
    filas = []
    for a, b in pares.itertuples(index=False):
        limpio_a = _canonico(calles["nombre"].iloc[a])
        limpio_b = _canonico(calles["nombre"].iloc[b])
        if limpio_a in limpio_b or limpio_b in limpio_a:
            continue                      # "Av. Morán Valverde" y "Morán Valverde": la misma
        cruce =calles.geometry.iloc[a].intersection(calles.geometry.iloc[b])
        puntos = shapely.get_parts(shapely.extract_unique_points(cruce))
        if len(puntos):
            filas.append({"nombre_a": calles["nombre"].iloc[a], "nombre_b": calles["nombre"].iloc[b],
                          "geometry": puntos[0]})
    return gpd.GeoDataFrame(filas, geometry="geometry", crs=EPSG_GUARDAR)


def _abreviar(nombre: str, rng: np.random.Generator) -> str:
    estilo = rng.integers(4)
    if estilo == 0:
        return nombre.lower()
    if estilo == 1:
        return re.sub(r"^Avenida\b", "Av.", nombre)
    if estilo == 2:
        return re.sub(r"^Avenida\s+", "", nombre).upper()
    return nombre


def muestra_direcciones(n: int = 30, semilla: int = SEMILLA_CURSO) -> gpd.GeoDataFrame:
    """Genera direcciones **simuladas** de Quito con su respuesta correcta conocida.

    Toma pares de calles de OpenStreetMap que se cruzan de verdad en Quito urbano, les agrega
    un número, una referencia y el cantón, y luego las "desordena" como las escribiría una
    persona (minúsculas, "Av.", "s/n", "donde era…"). Como se parte de la versión limpia, se
    sabe cuál es la respuesta correcta y dónde queda el cruce: sirve para medir cuánto acierta
    cada método (reglas, IA o un geocodificador).

    Parámetros:
        n: cuántas direcciones (máximo 200).
        semilla: semilla fija para que siempre salgan las mismas.

    Devuelve:
        GeoDataFrame con ``direccion_desordenada``, los campos correctos (``calle_principal``,
        ``numero``, ``interseccion``, ``referencia``, ``canton``), ``consulta`` (texto para un
        geocodificador), ``origen="simulado"`` y la geometría del cruce real (``punto_real``).

    Sistema de coordenadas: EPSG:4326.

    Ejemplo:
        >>> muestra_direcciones(3)["direccion_desordenada"].tolist()  # doctest: +SKIP
    """
    if not 1 <= int(n) <= 200:
        raise ErrorGeoIA("Pida entre 1 y 200 direcciones.")
    cruces = _cruces_osm()
    rng = np.random.default_rng(semilla)
    elegidos = cruces.iloc[rng.choice(len(cruces), size=int(n), replace=False)].reset_index(drop=True)
    filas = []
    for fila in elegidos.itertuples():
        sin_numero = rng.random() < 0.25
        numero = "" if sin_numero else (f"{rng.choice(list('NSEO'))}{rng.integers(1, 80)}-"
                                        f"{rng.integers(10, 300)}")
        referencia = str(rng.choice(_REFERENCIAS))
        partes = [_abreviar(fila.nombre_a, rng)]
        partes.append("s/n" if sin_numero and rng.random() < 0.7 else numero)
        partes.append(str(rng.choice(_CONECTORES)) + " " + _abreviar(fila.nombre_b, rng))
        texto = " ".join(p for p in partes if p)
        if referencia:
            texto += ", " + referencia.lower()
        con_canton = rng.choice([", Quito", " - QUITO", ""])
        texto += con_canton
        filas.append({
            "direccion_desordenada": texto,
            "calle_principal": limpiar_direccion(fila.nombre_a),
            "numero": limpiar_direccion(numero),
            "interseccion": limpiar_direccion(fila.nombre_b),
            "referencia": referencia,
            "canton": "QUITO" if con_canton else "",     # solo si está escrito
            "consulta": f"{fila.nombre_a} y {fila.nombre_b}, Quito, Ecuador",
            "consulta_calle": f"{fila.nombre_a}, Quito, Ecuador",
            "origen": "simulado",
            "geometry": fila.geometry,
        })
    return gpd.GeoDataFrame(filas, geometry="geometry", crs=EPSG_GUARDAR).rename_geometry(
        "punto_real")


# ---------------------------------------------------------------------------
# Separar en campos: reglas (§17) e IA opcional (§18)
# ---------------------------------------------------------------------------

CAMPOS_DIRECCION = ("calle_principal", "numero", "interseccion", "referencia", "canton")

#: Abreviaturas que se consideran la misma palabra al comparar campos.
_EQUIVALENCIAS = {"AV": "AVENIDA", "AVDA": "AVENIDA", "NNUU": "NACIONES UNIDAS",
                  "CDLA": "CIUDADELA", "GRAL": "GENERAL", "STA": "SANTA", "STO": "SANTO"}
_PALABRAS_REFERENCIA = r"(FRENTE|JUNTO|DIAGONAL|DONDE|A LADO|AL LADO|CERCA|ATRAS|DETRAS|ENTRE)"


def _canonico(texto: object) -> str:
    palabras = []
    for p in limpiar_direccion(texto).split():
        palabras.extend(_EQUIVALENCIAS.get(p, p).split())
    return " ".join(p for p in palabras if p not in ("CALLE", "AVENIDA"))


@functools.lru_cache(maxsize=1)
def _nombres_cantones() -> frozenset[str]:
    cantones, _ = _nombres_oficiales()
    return frozenset(limpiar_direccion(c) for c in cantones["canton"])


def separar_campos(texto: object) -> dict:
    """Separa una dirección en calle principal, número, intersección, referencia y cantón, con
    reglas (sin IA).

    Reglas, en orden: el número tiene la forma "N36-152"; la referencia empieza con FRENTE,
    JUNTO, DIAGONAL, DONDE, A LADO…; el cantón es el último trozo después de una coma o un guion
    si es un cantón oficial; la intersección es lo que sigue a " Y " o " E "; lo que queda es la
    calle principal.

    Parámetros:
        texto: la dirección como venga escrita.

    Devuelve:
        Diccionario con los 5 campos (texto limpio, vacío si no está), ``metodo="reglas"`` y
        ``estado="aceptada"``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> separar_campos("Av. Amazonas N36-152 y Naciones Unidas, frente al CC")["numero"]
        'N36 152'
    """
    campos = dict.fromkeys(CAMPOS_DIRECCION, "")
    crudo = "" if texto is None or (not isinstance(texto, str) and pd.isna(texto)) else str(texto)
    partes = re.split(r"\s*,\s*|\s+-\s+", crudo)
    if len(partes) > 1 and limpiar_direccion(partes[-1]) in _nombres_cantones():
        campos["canton"] = limpiar_direccion(partes.pop())
    resto = " , ".join(partes)
    resto = re.sub(r"(?i)\bs\s*/\s*n\b", " ", resto)
    numero = re.search(r"(?i)\b[NSEO]?\s?\d{1,3}[A-Z]?\s?-\s?\d{1,4}[A-Z]?\b", resto)
    if numero:
        campos["numero"] = limpiar_direccion(numero.group())
        resto = resto[:numero.start()] + " " + resto[numero.end():]
    resto = limpiar_direccion(resto)
    referencia = re.search(rf"\b{_PALABRAS_REFERENCIA}\b.*$", resto)
    if referencia:
        campos["referencia"] = referencia.group().strip()
        resto = resto[:referencia.start()]
    division = re.split(r"\s(?:Y|E)\s", f" {resto} ", maxsplit=1)
    campos["calle_principal"] = division[0].strip()
    campos["interseccion"] = division[1].strip() if len(division) > 1 else ""
    return {**campos, "metodo": "reglas", "estado": "aceptada", "nota": ""}


def hay_clave_ia() -> bool:
    """Dice si hay una clave de Claude configurada en ``.env`` (sin mostrarla).

    Revisa ``ANTHROPIC_API_KEY`` y ``MODELO_ESPECIALISTA`` (regla 17).

    Devuelve:
        True si las dos variables tienen valor.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> isinstance(hay_clave_ia(), bool)
        True
    """
    try:
        from dotenv import load_dotenv

        load_dotenv(DATOS_PUBLICOS.parent.parent / ".env", override=False)
    except ImportError:  # pragma: no cover - python-dotenv está en la lista base
        pass
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip()
                and os.environ.get("MODELO_ESPECIALISTA", "").strip())


_INSTRUCCION_IA = (
    "Eres un asistente que separa direcciones de Ecuador en partes. Devuelve SOLO lo que está "
    "escrito en el texto. Si una parte no aparece, déjala vacía. No completes números, "
    "intersecciones ni cantones que no estén escritos. Campos: calle_principal, numero (por "
    "ejemplo N36-152), interseccion (la calle que cruza), referencia (frente a…, junto a…, donde "
    "era…) y canton."
)


def _modelo_ia():
    if not hay_clave_ia():
        raise ErrorGeoIA(
            "Falta la clave de Claude. Copie .env.ejemplo como .env y complete "
            "ANTHROPIC_API_KEY y MODELO_ESPECIALISTA. Sin clave, todo lo demás funciona.")
    from langchain_anthropic import ChatAnthropic
    from pydantic import BaseModel, Field

    class DireccionPorCampos(BaseModel):
        """Dirección separada en partes; vacío si la parte no está escrita."""

        calle_principal: str = Field(default="", description="calle principal")
        numero: str = Field(default="", description="número de casa, p. ej. N36-152")
        interseccion: str = Field(default="", description="calle que cruza")
        referencia: str = Field(default="", description="frente a, junto a, donde era…")
        canton: str = Field(default="", description="cantón, si está escrito")

    # Sin "temperature": los modelos Claude 5 solo aceptan el valor por defecto. La
    # estabilidad la da la salida estructurada y la validación de abajo.
    modelo = ChatAnthropic(model=os.environ["MODELO_ESPECIALISTA"], timeout=30, max_retries=1)
    return modelo.with_structured_output(DireccionPorCampos)


def estandarizar_direccion_ia(texto: str, modelo=None) -> dict:
    """Pide a Claude que separe una dirección en campos fijos, y revisa que no invente nada.

    Primero reglas, después IA: esta función es para lo que las reglas no resuelven. La
    respuesta se **valida** antes de aceptarse: cada palabra de cada campo tiene que estar en el
    texto original (se aceptan abreviaturas como AV/AVENIDA). Si el modelo inventa algo, o falla,
    la dirección queda "para revisión" y no se rellena.

    Parámetros:
        texto: la dirección.
        modelo: un modelo con ``invoke`` ya preparado (para pruebas); por defecto, Claude con el
            modelo de ``MODELO_ESPECIALISTA``.

    Devuelve:
        Diccionario con los 5 campos, ``metodo="IA"``, ``estado`` ("aceptada" o "para
        revisión") y ``nota``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> estandarizar_direccion_ia("av amazonas n36-152 y nnuu")  # doctest: +SKIP
    """
    vacio = {**dict.fromkeys(CAMPOS_DIRECCION, ""), "metodo": "IA"}
    if modelo is None:
        modelo = _modelo_ia()
    try:
        respuesta = modelo.invoke([("system", _INSTRUCCION_IA), ("human", str(texto))])
    except Exception as error:  # noqa: BLE001 - cualquier falla del servicio va a revisión
        return {**vacio, "estado": "para revisión",
                "nota": f"el modelo no respondió ({type(error).__name__})"}
    if hasattr(respuesta, "model_dump"):
        respuesta = respuesta.model_dump()
    if not isinstance(respuesta, dict) or not set(CAMPOS_DIRECCION) <= set(respuesta):
        return {**vacio, "estado": "para revisión", "nota": "la respuesta no trae los 5 campos"}
    original = set(_canonico(texto).split())
    inventado = {}
    for campo in CAMPOS_DIRECCION:
        palabras = set(_canonico(respuesta.get(campo) or "").split())
        ajenas = palabras - original
        if ajenas:
            inventado[campo] = sorted(ajenas)
    if inventado:
        detalle = "; ".join(f"{c}: {', '.join(p)}" for c, p in inventado.items())
        return {**vacio, "estado": "para revisión",
                "nota": f"trae palabras que no están en el texto ({detalle})"}
    campos = {c: limpiar_direccion(respuesta.get(c) or "") for c in CAMPOS_DIRECCION}
    return {**campos, "metodo": "IA", "estado": "aceptada", "nota": ""}


def comparar_metodos(muestra: pd.DataFrame, usar_ia: bool | None = None) -> pd.DataFrame:
    """Mide qué porcentaje de campos acierta cada método frente a la respuesta correcta.

    "Medir, no creer": la muestra simulada trae la versión correcta de cada dirección. Se
    compara campo por campo (después de limpiar y unificar abreviaturas).

    Parámetros:
        muestra: salida de ``muestra_direcciones``.
        usar_ia: True para incluir la IA; None la incluye solo si hay clave.

    Devuelve:
        DataFrame con una fila por método y una columna por campo (porcentaje de acierto), más
        ``total``. ``attrs["segundos"]`` dice cuánto tardó cada método.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> comparar_metodos(muestra_direcciones(30))  # doctest: +SKIP
    """
    if usar_ia is None:
        usar_ia = hay_clave_ia()
        if not usar_ia:
            print("ℹ️ Sin clave de Claude: se compara solo el método de reglas.")
    metodos = {"reglas": separar_campos}
    if usar_ia:
        modelo = _modelo_ia()
        metodos["IA"] = lambda t: estandarizar_direccion_ia(t, modelo=modelo)
    filas, segundos = [], {}
    for nombre, funcion in metodos.items():
        import time

        inicio = time.perf_counter()
        respuestas = [funcion(t) for t in muestra["direccion_desordenada"]]
        segundos[nombre] = round(time.perf_counter() - inicio, 1)
        fila = {"metodo": nombre}
        for campo in CAMPOS_DIRECCION:
            aciertos = [_canonico(r[campo]) == _canonico(v)
                        for r, v in zip(respuestas, muestra[campo])]
            fila[campo] = round(100 * float(np.mean(aciertos)), 1)
        fila["total"] = round(float(np.mean([fila[c] for c in CAMPOS_DIRECCION])), 1)
        filas.append(fila)
    tabla = pd.DataFrame(filas).set_index("metodo")
    tabla.attrs["segundos"] = segundos
    return tabla


# ---------------------------------------------------------------------------
# Geocodificación (§19)
# ---------------------------------------------------------------------------

#: Resultados guardados de la demo con Nominatim (se versionan; ODbL).
RUTA_NOMINATIM = DATOS_PUBLICOS / "Nominatim" / "demo_nominatim.csv"
_AGENTE_NOMINATIM = "curso-geoia-python"


def catalogo_geocodificacion(validados: gpd.GeoDataFrame | None = None) -> gpd.GeoDataFrame:
    """Arma el catálogo local de direcciones con punto confiable: los cajeros de calidad alta.

    No usa internet y siempre da el mismo resultado. Hay una fila por cajero (la del mes más
    reciente).

    Parámetros:
        validados: salida de ``cargar_cajeros()`` (por defecto se carga).

    Devuelve:
        GeoDataFrame con ``id_cajero``, ``institucion``, ``direccion``, ``direccion_limpia``,
        ``codigo_canton`` y la geometría.

    Sistema de coordenadas: EPSG:4326.

    Ejemplo:
        >>> len(catalogo_geocodificacion())  # doctest: +SKIP
    """
    if validados is None:
        validados = cargar_cajeros()
    altas = validados[(validados["calidad"] == "alta") & validados["codigo_canton"].notna()]
    altas = altas.sort_values("mes").drop_duplicates("id_cajero", keep="last")
    catalogo = altas[["id_cajero", "institucion", "direccion", "codigo_canton", "geometry"]].copy()
    catalogo["direccion_limpia"] = catalogo["direccion"].map(limpiar_direccion)
    catalogo["documento"] = _documentos(catalogo["direccion"])
    return catalogo[catalogo["documento"] != ""].reset_index(drop=True)


def _resolver_canton(canton: str | int) -> str:
    texto = str(canton).strip()
    if texto.isdigit():
        return texto.zfill(4)
    cantones, _ = _nombres_oficiales()
    nombre = gi._normalizar_texto(texto)
    encontrados = cantones[cantones["nombre"] == nombre]
    if len(encontrados) == 1:
        return encontrados["codigo_canton"].iloc[0]
    if len(encontrados) > 1:
        opciones = ", ".join(encontrados["codigo_canton"])
        raise ErrorGeoIA(f"Hay varios cantones '{texto}'. Use el código: {opciones}.")
    parecidos = difflib.get_close_matches(nombre, cantones["nombre"].tolist(), n=3)
    raise ErrorGeoIA(f"No encontré el cantón '{texto}'. ¿Quiso decir: "
                     f"{', '.join(parecidos) or 'ninguno parecido'}? También sirve el código de "
                     "4 dígitos.")


def geocodificar(direcciones, canton: str | int, umbral: float = 0.50,
                 catalogo: gpd.GeoDataFrame | None = None) -> gpd.GeoDataFrame:
    """Convierte direcciones en puntos buscándolas en el catálogo local de su mismo cantón.

    Para cada dirección busca la más parecida del catálogo **en el mismo cantón**. Si la
    similitud llega al umbral (0,50, "aprueba"), devuelve ese punto; si no, "sin resultado" con
    el motivo. **Nunca** pone el punto en el centro del cantón.

    Parámetros:
        direcciones: una dirección o una lista.
        canton: nombre o código de 4 dígitos (por ejemplo "Quito" o "1701").
        umbral: similitud mínima para aceptar (de 0 a 1).
        catalogo: el de ``catalogo_geocodificacion`` (por defecto se arma).

    Devuelve:
        GeoDataFrame con ``direccion``, ``metodo="catálogo"``, ``resultado``, ``motivo``,
        ``similitud``, ``direccion_encontrada`` y la geometría (vacía si no hay resultado).

    Sistema de coordenadas: EPSG:4326.

    Ejemplo:
        >>> geocodificar("Av. 10 de Agosto y Cuero y Caicedo", "Quito")  # doctest: +SKIP
    """
    if isinstance(direcciones, str):
        direcciones = [direcciones]
    codigo = _resolver_canton(canton)
    if catalogo is None:
        catalogo = catalogo_geocodificacion()
    propio = catalogo[catalogo["codigo_canton"] == codigo]
    consultas = _documentos(direcciones)
    filas = []
    if len(propio) and any(consultas):
        vectorizador = _vectorizador().fit(list(propio["documento"]) + [c for c in consultas if c])
        matriz_catalogo = vectorizador.transform(propio["documento"])
    for direccion, consulta in zip(direcciones, consultas):
        fila = {"direccion": direccion, "metodo": "catálogo", "resultado": "sin resultado",
                "motivo": "", "similitud": np.nan, "direccion_encontrada": None, "geometry": None}
        if not consulta:
            fila["motivo"] = "la dirección no tiene palabras útiles"
        elif propio.empty:
            fila["motivo"] = f"el cantón {codigo} no tiene direcciones en el catálogo"
        else:
            similitudes = cosine_similarity(vectorizador.transform([consulta]),
                                            matriz_catalogo).ravel()
            mejor = int(similitudes.argmax())
            fila["similitud"] = round(float(similitudes[mejor]), 3)
            if similitudes[mejor] >= umbral:
                fila.update(resultado="encontrado", motivo="",
                            direccion_encontrada=propio["direccion_limpia"].iloc[mejor],
                            geometry=propio.geometry.iloc[mejor])
            else:
                fila["motivo"] = (f"similitud máxima {similitudes[mejor]:.2f} < {umbral:.2f} "
                                  f"en el cantón {codigo}")
        filas.append(fila)
    return gpd.GeoDataFrame(filas, geometry="geometry", crs=EPSG_GUARDAR)


def _leer_nominatim_guardado(direcciones) -> gpd.GeoDataFrame:
    if not RUTA_NOMINATIM.exists():
        raise ErrorGeoIA(f"No encontré {RUTA_NOMINATIM}. El autor lo genera una vez con "
                         "scripts/demo_nominatim.py (necesita internet).")
    guardado = pd.read_csv(RUTA_NOMINATIM, dtype={"direccion": str})
    if direcciones is not None:
        pedidas = pd.DataFrame({"direccion": list(direcciones)})
        guardado = pedidas.merge(guardado, on="direccion", how="left")
        faltan = guardado["resultado"].isna()
        guardado.loc[faltan, "resultado"] = "sin resultado"
        guardado.loc[faltan, "motivo"] = "no está entre los resultados guardados"
    guardado["metodo"] = "Nominatim"
    guardado["guardado"] = True
    geometria = [shapely.Point(x, y) if pd.notna(x) and pd.notna(y) else None
                 for x, y in zip(guardado["longitud"], guardado["latitud"])]
    fecha = guardado["consultado_el"].dropna().iloc[0] if guardado["consultado_el"].notna().any() else "?"
    print(f"ℹ️ Resultados de Nominatim guardados el {fecha} (no se consultó internet).")
    return gpd.GeoDataFrame(guardado, geometry=geometria, crs=EPSG_GUARDAR)


def geocodificar_nominatim(direcciones=None, usar_guardado: bool = True,
                           puntos_reales=None) -> gpd.GeoDataFrame:
    """Demo con Nominatim, el geocodificador gratuito de OpenStreetMap (librería geopy).

    Su política de uso permite **como máximo una consulta por segundo** y no sirve para cargas
    masivas; por eso la demo se limita a 20 direcciones y sus resultados se guardan. En clase
    se usan los resultados guardados (``usar_guardado=True``): no hace falta internet.

    Parámetros:
        direcciones: lista de hasta 20 direcciones (None: todas las guardadas).
        usar_guardado: True lee ``datos/publicos/Nominatim/demo_nominatim.csv``; False consulta
            en vivo (si falla la red, usa lo guardado y avisa).
        puntos_reales: puntos correctos (GeoSeries) para medir el error en metros (opcional).

    Devuelve:
        GeoDataFrame con ``direccion``, ``metodo="Nominatim"``, ``resultado``,
        ``direccion_encontrada``, ``latitud``, ``longitud``, ``distancia_al_real_m`` y
        ``guardado``.

    Sistema de coordenadas: EPSG:4326; la distancia se mide en EPSG:32717.

    Ejemplo:
        >>> geocodificar_nominatim()  # doctest: +SKIP
    """
    if direcciones is not None:
        direcciones = [direcciones] if isinstance(direcciones, str) else list(direcciones)
        if len(direcciones) > 20:
            raise ErrorGeoIA("La demo con Nominatim admite como máximo 20 direcciones: su "
                             "política de uso no permite cargas masivas.")
    if usar_guardado:
        return _leer_nominatim_guardado(direcciones)
    if not direcciones:
        raise ErrorGeoIA("Para consultar en vivo, pase la lista de direcciones (máximo 20).")
    try:
        from geopy.extra.rate_limiter import RateLimiter
        from geopy.geocoders import Nominatim

        buscador = RateLimiter(Nominatim(user_agent=_AGENTE_NOMINATIM, timeout=10).geocode,
                               min_delay_seconds=1, max_retries=1, swallow_exceptions=False)
        filas = []
        for direccion in direcciones:
            lugar = buscador(direccion, country_codes="ec")
            filas.append({
                "direccion": direccion,
                "resultado": "encontrado" if lugar else "sin resultado",
                "motivo": "" if lugar else "Nominatim no la encontró",
                "direccion_encontrada": lugar.address if lugar else None,
                "latitud": lugar.latitude if lugar else np.nan,
                "longitud": lugar.longitude if lugar else np.nan,
            })
    except Exception as error:  # noqa: BLE001 - sin red o servicio caído: se usa lo guardado
        print(f"⚠️ No se pudo consultar Nominatim ({type(error).__name__}); uso lo guardado.")
        return _leer_nominatim_guardado(direcciones)
    tabla = pd.DataFrame(filas)
    tabla["consultado_el"] = pd.Timestamp.now().strftime("%Y-%m-%d")
    tabla["metodo"] = "Nominatim"
    tabla["guardado"] = False
    geometria = [shapely.Point(x, y) if pd.notna(x) else None
                 for x, y in zip(tabla["longitud"], tabla["latitud"])]
    capa = gpd.GeoDataFrame(tabla, geometry=geometria, crs=EPSG_GUARDAR)
    if puntos_reales is not None:
        reales = gpd.GeoSeries(list(puntos_reales), crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR)
        capa["distancia_al_real_m"] = np.round(
            capa.geometry.to_crs(EPSG_MEDIR).distance(reales, align=False).to_numpy(), 0)
    return capa


# ---------------------------------------------------------------------------
# Google Maps (opcional, constitución regla 8.2)
# ---------------------------------------------------------------------------


def hay_clave_google() -> bool:
    """Dice si hay una clave de Google Maps en ``.env`` (``GOOGLE_MAPS_API_KEY``), sin mostrarla.

    Ejemplo:
        >>> isinstance(hay_clave_google(), bool)
        True
    """
    hay_clave_ia()  # carga .env
    return bool(os.environ.get("GOOGLE_MAPS_API_KEY", "").strip())


def geocodificar_google(direcciones, region: str = "ec") -> pd.DataFrame:
    """Geocodifica con Google Maps (opcional, con la clave propia del participante).

    Google suele ser más preciso con direcciones reales, pero es de pago y sus términos de uso
    no permiten guardar los resultados ni dibujarlos sobre mapas que no sean de Google. Por
    eso esta función devuelve una **tabla sin geometría** (no se dibuja sobre OpenStreetMap),
    con la atribución "Google", y no guarda nada. Sin clave, responde con un aviso.

    Parámetros:
        direcciones: una dirección o una lista de hasta 20.
        region: sesgo de país para Google (por defecto Ecuador, "ec").

    Devuelve:
        DataFrame con ``direccion``, ``metodo`` ("Google"), ``resultado``,
        ``direccion_encontrada``, ``latitud``, ``longitud`` y ``atribucion``.

    Sistema de coordenadas: grados de EPSG:4326.

    Ejemplo:
        >>> geocodificar_google("Av. Amazonas y Naciones Unidas, Quito")  # doctest: +SKIP
    """
    if isinstance(direcciones, str):
        direcciones = [direcciones]
    direcciones = list(direcciones)
    if len(direcciones) > 20:
        raise ErrorGeoIA("Geocodifique como máximo 20 direcciones por vez con Google: es un "
                         "servicio de pago.")
    if not hay_clave_google():
        raise ErrorGeoIA("Falta la clave de Google Maps. Es opcional: si la tiene, póngala en .env "
                         "como GOOGLE_MAPS_API_KEY. Sin ella use el catálogo local o Nominatim.")
    from geopy.geocoders import GoogleV3

    buscador = GoogleV3(api_key=os.environ["GOOGLE_MAPS_API_KEY"], timeout=10)
    filas = []
    for direccion in direcciones:
        try:
            lugar = buscador.geocode(direccion, region=region, language="es")
        except Exception as error:  # noqa: BLE001 - clave inválida, cuota, red
            raise ErrorGeoIA(f"Google no respondió ({type(error).__name__}). Revise la clave, su "
                             "cuota o su conexión.") from error
        filas.append({
            "direccion": direccion, "metodo": "Google",
            "resultado": "encontrado" if lugar else "sin resultado",
            "direccion_encontrada": lugar.address if lugar else None,
            "latitud": lugar.latitude if lugar else np.nan,
            "longitud": lugar.longitude if lugar else np.nan,
            "atribucion": "Google",
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Taller final
# ---------------------------------------------------------------------------

#: Provincia del taller final (Guayas).
PROVINCIA_TALLER = "09"

#: Preguntas del taller "¿Cuánto le creemos a los cajeros de Guayas?".
PREGUNTAS_TALLER = {
    "taller_1": "¿Cuántos registros de Guayas tienen una coordenada con formato inválido (validez)?",
    "taller_2": "¿Cuántos cajeros de Guayas quedan en verde en abril de 2020?",
    "taller_3": "¿Qué porcentaje de los registros de Guayas queda en amarillo o naranja?",
    "taller_4": "¿Qué institución tiene más registros en rojo en Guayas?",
    "taller_5": "¿Cuántos cajeros de Guayas (abril) tienen un par 'aprueba' en su subcircuito?",
}
_TOLERANCIA_TALLER = {"taller_3": 0.05}


@functools.lru_cache(maxsize=1)
def _respuestas_taller() -> dict:
    validados = cargar_cajeros()
    guayas = validados[validados["codigo_provincia"] == PROVINCIA_TALLER]
    abril = guayas[guayas["mes"] == "2020-04-01"]
    diagnostico = diagnosticar_calidad(guayas).set_index("dimension")["registros"]
    resumen = resumen_semaforo(validados, PROVINCIA_TALLER).set_index("semaforo")["porcentaje"]
    return {
        "taller_1": int(diagnostico["validez"]),
        "taller_2": int((abril["semaforo"] == "verde").sum()),
        "taller_3": float(resumen["amarillo"] + resumen["naranja"]),
        "taller_4": str(guayas.loc[guayas["semaforo"] == "rojo", "institucion"]
                        .value_counts().idxmax()),
        "taller_5": int((estandarizar_direcciones(abril)["decision"] == "aprueba").sum()),
    }


def revisar(ejercicio: str, respuesta) -> bool | None:
    """Revisa una respuesta del taller final y dice si es correcta, sin revelar el valor.

    Muestra ✔, ✘ o "pendiente". Los números se aceptan redondeados (el porcentaje, con ±0,05);
    los textos, sin importar tildes ni mayúsculas.

    Parámetros:
        ejercicio: "taller_1" a "taller_5" (ver ``PREGUNTAS_TALLER``).
        respuesta: su respuesta; ``None`` o ``...`` si todavía no la tiene.

    Devuelve:
        True si es correcta, False si no, None si está pendiente.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> revisar("taller_1", None)  # doctest: +SKIP
        ⏳ taller_1: pendiente. ¿Cuántos registros de Guayas tienen una coordenada…
    """
    return go._revisar_con(PREGUNTAS_TALLER, _respuestas_taller, _TOLERANCIA_TALLER,
                           ejercicio, respuesta)


__all__ = [
    "CAMPOS_DIRECCION",
    "PREGUNTAS_TALLER",
    "PROVINCIA_TALLER",
    "RUTA_NOMINATIM",
    "catalogo_geocodificacion",
    "comparar_metodos",
    "estandarizar_direccion_ia",
    "geocodificar",
    "geocodificar_google",
    "geocodificar_nominatim",
    "hay_clave_google",
    "hay_clave_ia",
    "muestra_direcciones",
    "revisar",
    "separar_campos",
    "CALIDADES",
    "COLORES_SEMAFORO",
    "EQUIVALENCIAS_R",
    "ESCALA_SIMILITUD",
    "PALABRAS_VACIAS_PROPIAS",
    "RANGO_CONTINENTAL",
    "REEMPLAZOS_INSTITUCION",
    "ROTULO_CAJEROS",
    "SEMAFORO",
    "SINONIMOS_CIUDAD",
    "asignar_subcircuito",
    "cargar_cajeros",
    "clasificar_similitud",
    "comparar_con_r",
    "convertir_coordenada",
    "corregir_latitud",
    "corregir_longitud",
    "diagnosticar_calidad",
    "estandarizar_direcciones",
    "explicar_reparacion",
    "limpiar_direccion",
    "mapa_semaforo",
    "palabras_direccion",
    "palabras_vacias",
    "par_mas_parecido",
    "puntos_para_analisis",
    "resolver_pertenencia",
    "resumen_semaforo",
    "revisar_provincia_ciudad",
    "similitud_direcciones",
    "unificar_instituciones",
    "validar_coordenadas",
]
