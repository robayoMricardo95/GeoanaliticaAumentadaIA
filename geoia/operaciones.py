"""Módulo 02 · Datos y operaciones espaciales.

Funciones oficiales del módulo. Siguen el espíritu de los scripts 2, 2.1 y 2.2 del curso
anterior en R:

- cada incidente trae su **pertenencia declarada** (provincia, cantón, parroquia y subcircuito);
- los conteos por zona son **estadísticos** por esa pertenencia y se unen a las capas **por
  código**, nunca por nombre;
- la unión espacial se usa para enseñar relaciones y para las zonas de influencia.

Datos: `Delitos ECU.xlsx` y los conteos de `Base_Delitos.RData` (modificados por el autor con un
factor de simulación, rotulados "simulado"); la población 2017 y la encuesta sociodemográfica son
del INEC. `datos/publicos/Data Points` se descarga de Google Drive (enlace en `datos/LEEME.md`).

Regla del curso: se guarda en grados (EPSG:4326), se mide en metros (EPSG:32717).
"""

from __future__ import annotations

import functools
import warnings
from pathlib import Path
from typing import Literal

import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.figure import Figure
from shapely.geometry import LineString, Point, Polygon

from geoia import (
    CARPETA_INEC,
    DATOS_GENERADOS,
    DATOS_PUBLICOS,
    EPSG_GUARDAR,
    EPSG_MEDIR,
    ROTULO_SIMULADO,
    SEMILLA_CURSO,
    ErrorGeoIA,
)
from geoia import introduccion as gi

# Funciones del módulo 01 que este módulo reutiliza sin renombrar (regla 29).
calcular_tasa = gi.calcular_tasa
tabla_frecuencias = gi.tabla_frecuencias

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

#: Bases del curso anterior; se descargan de Drive (enlace en datos/LEEME.md).
CARPETA_DATA_POINTS = DATOS_PUBLICOS / "Data Points"

#: Capas de OpenStreetMap descargadas una sola vez por el autor.
CARPETA_OSM = DATOS_PUBLICOS / "OSM"

#: Subcircuitos de policía (SEMPLADES).
RUTA_SUBCIRCUITOS = CARPETA_INEC.parent / "Semplades" / "SUBCIRCUITOS.shp"

#: Los 29 tipos de delito de `Delitos ECU.xlsx`.
TIPOS_DE_DELITO = (
    "ABIGEATO",
    "ABUSO DE CONFIANZA",
    "APROPIACIÓN FRAUDULENTA POR MEDIOS ELECTRÓNICOS",
    "APROVECHAMIENTO ILÍCITO DE SERVICIOS PÚBLICOS",
    "ESTAFA",
    "EXTORSIÓN",
    "HURTO",
    "INSOLVENCIA FRAUDULENTA",
    "OCUPACIÓN, USO ILEGAL DE SUELO O TRÁFICO DE TIERRAS",
    "OTROS ROBOS",
    "QUIEBRA",
    "RECEPTACIÓN",
    "ROBO A CARROS",
    "ROBO A EMBARCACIONES DE ESPACIOS ACUÁTICOS",
    "ROBO A ENTIDADES FINANCIERAS",
    "ROBO A ESTABLECIMIENTOS DE COLECTIVOS U ORGANIZACIONES SOCIALES",
    "ROBO A INSTITUCIONES DE SALUD",
    "ROBO A INSTITUCIONES EDUCATIVAS",
    "ROBO A MOTOS",
    "ROBO A PERSONAS",
    "ROBO A UNIDADES ECONÓMICAS",
    "ROBO A VEHÍCULOS DE TRANSPORTE DE VALORES",
    "ROBO DE BIENES PATRIMONIALES",
    "ROBO DE BIENES, ACCESORIOS Y AUTOPARTES DE VEHÍCULOS",
    "ROBO DOMICILIOS",
    "ROBO EN EJES VIALES O CARRETERAS",
    "ROBO EN INSTITUCIONES PUBLICAS",
    "TENTATIVA DE ROBO",
    "USURA",
)

#: Región natural de cada provincia (para disolver provincias en regiones).
REGION_POR_PROVINCIA = {
    "01": "Sierra", "02": "Sierra", "03": "Sierra", "04": "Sierra", "05": "Sierra",
    "06": "Sierra", "10": "Sierra", "11": "Sierra", "17": "Sierra", "18": "Sierra",
    "07": "Costa", "08": "Costa", "09": "Costa", "12": "Costa", "13": "Costa", "23": "Costa",
    "24": "Costa",
    "14": "Amazonía", "15": "Amazonía", "16": "Amazonía", "19": "Amazonía", "21": "Amazonía",
    "22": "Amazonía",
    "20": "Insular",
}

_NIVELES_CONTEO = ("provincias", "cantones", "parroquias", "subcircuitos")
_CODIGO_NIVEL = {
    "provincias": "codigo_provincia",
    "cantones": "codigo_canton",
    "parroquias": "codigo_parroquia",
    "subcircuitos": "codigo_subcircuito",
}
_VERSION_DATOS = "v1"
_MENSAJE_DATA_POINTS = (
    "Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
    "datos/publicos/Data Points/."
)


# ---------------------------------------------------------------------------
# Utilidades internas
# ---------------------------------------------------------------------------


def _exigir_data_points(nombre: str) -> Path:
    """Devuelve la ruta de un archivo de Data Points o explica cómo conseguirlo."""
    ruta = CARPETA_DATA_POINTS / nombre
    if not ruta.exists():
        raise ErrorGeoIA(f"No encontré {ruta}. {_MENSAJE_DATA_POINTS}")
    return ruta


def _reparar_codificacion(texto: object) -> str:
    """Repara tildes mal codificadas ("BAÃ‘OS" → "BAÑOS"); si no hay nada que reparar, no cambia."""
    s = "" if texto is None or (isinstance(texto, float) and np.isnan(texto)) else str(texto)
    if "Ã" in s or "Â" in s:
        for codificacion in ("cp1252", "latin1"):
            try:
                return s.encode(codificacion).decode("utf-8")
            except (UnicodeEncodeError, UnicodeDecodeError):
                continue
    return s


def _arreglar_texto(texto: object) -> str:
    """Repara la codificación y normaliza (sin tildes, mayúsculas) para comparar nombres."""
    return gi._normalizar_texto(_reparar_codificacion(texto))


def _leer_rdata(ruta: Path) -> dict:
    """Lee un archivo .RData cuyos textos están en Latin-1 aunque digan UTF-8."""
    import rdata

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        crudo = rdata.parser.parse_file(ruta, extension="rda")
        return rdata.conversion.convert(
            crudo, default_encoding="latin1", force_default_encoding=True
        )


def _a_texto_codigo(serie: pd.Series, digitos: int) -> pd.Series:
    """Asegura que un código DPA sea texto con ceros a la izquierda."""
    return serie.astype("string").str.strip().str.zfill(digitos)


# ---------------------------------------------------------------------------
# Datos de la clase
# ---------------------------------------------------------------------------


def tipos_de_delito() -> list[str]:
    """Lista los 29 tipos de delito de la base del curso, en orden alfabético.

    Devuelve:
        Lista de textos.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> "HURTO" in tipos_de_delito()
        True
    """
    return list(TIPOS_DE_DELITO)


@functools.lru_cache(maxsize=1)
def _diccionarios_pertenencia() -> tuple[dict, dict, dict, dict, dict]:
    parroquias = gi.cargar_limites("parroquias")
    prov = {}
    cant = {}
    parr = {}
    for fila in parroquias.itertuples():
        p = _arreglar_texto(fila.provincia)
        c = _arreglar_texto(fila.canton)
        q = _arreglar_texto(fila.parroquia)
        prov[p] = fila.codigo_provincia
        cant[(p, c)] = fila.codigo_canton
        parr[(p, c, q)] = fila.codigo_parroquia
    sub = gpd.read_file(RUTA_SUBCIRCUITOS, ignore_geometry=True)
    claves = pd.DataFrame(
        {
            "p": sub["PROVINCIA"].map(_arreglar_texto),
            "c": sub["CANTON"].map(_arreglar_texto),
            "s": sub["SUBCIRCUIT"].map(_arreglar_texto),
            "codigo": sub["COD_SUBCIR"].astype(str),
        }
    )
    sub_canton = dict(zip(zip(claves.p, claves.c, claves.s), claves.codigo))
    unicos = claves.drop_duplicates(["p", "s"], keep=False)
    sub_provincia = dict(zip(zip(unicos.p, unicos.s), unicos.codigo))
    return prov, cant, parr, sub_canton, sub_provincia


def homologar_pertenencia(tabla: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Asigna los códigos de la pertenencia declarada de cada incidente.

    `Delitos ECU` dice a qué provincia, cantón, parroquia y subcircuito pertenece cada incidente,
    pero solo por nombre. Esta función busca, una sola vez, el código de esa pertenencia en la
    propia tabla de las capas (parroquias del INEC y subcircuitos de policía). Desde ahí, todas
    las uniones se hacen por código.

    Parámetros:
        tabla: tabla con las columnas ``provincia``, ``canton``, ``parroquia`` y
            ``subcircuito``.

    Devuelve:
        (tabla, reporte): la tabla con ``codigo_provincia`` (2 dígitos), ``codigo_canton`` (4),
        ``codigo_parroquia`` (6) y ``codigo_subcircuito`` como texto (vacío si no cruza), y un
        reporte por nivel con el total, los que no tienen código, los "sin dato" y los nombres
        más frecuentes que no cruzaron.

    Sistema de coordenadas: no aplica (solo atributos).

    Ejemplo:
        >>> t = pd.DataFrame({"provincia": ["PICHINCHA"], "canton": ["QUITO"],
        ...                   "parroquia": ["QUITO"], "subcircuito": ["S/D"]})
        >>> homologar_pertenencia(t)[0]["codigo_parroquia"].iloc[0]
        '170150'
    """
    faltan = [c for c in ("provincia", "canton", "parroquia", "subcircuito") if c not in tabla]
    if faltan:
        raise ErrorGeoIA(f"Faltan las columnas {faltan} para homologar la pertenencia.")
    prov, cant, parr, sub_canton, sub_provincia = _diccionarios_pertenencia()
    salida = tabla.copy()
    p = salida["provincia"].map(_arreglar_texto)
    c = salida["canton"].map(_arreglar_texto)
    q = salida["parroquia"].map(_arreglar_texto)
    s = salida["subcircuito"].map(_arreglar_texto)
    salida["codigo_provincia"] = pd.array([prov.get(x) for x in p], dtype="string")
    salida["codigo_canton"] = pd.array([cant.get(k) for k in zip(p, c)], dtype="string")
    salida["codigo_parroquia"] = pd.array([parr.get(k) for k in zip(p, c, q)], dtype="string")
    salida["codigo_subcircuito"] = pd.array(
        [sub_canton.get(k) or sub_provincia.get((k[0], k[2])) for k in zip(p, c, s)],
        dtype="string",
    )
    sin_dato_sub = s.isin(["S/D", "", "NAN"])
    reporte = {}
    for nivel, codigo, nombres in (
        ("provincias", "codigo_provincia", p),
        ("cantones", "codigo_canton", c),
        ("parroquias", "codigo_parroquia", q),
        ("subcircuitos", "codigo_subcircuito", s),
    ):
        sin_codigo = salida[codigo].isna()
        sin_dato = sin_dato_sub if nivel == "subcircuitos" else pd.Series(False, index=s.index)
        reporte[nivel] = {
            "total": int(len(salida)),
            "sin_codigo": int(sin_codigo.sum()),
            "sin_dato": int(sin_dato.sum()),
            "porcentaje_con_codigo": round(float((~sin_codigo).mean() * 100), 2),
            "no_cruzaron": nombres[sin_codigo & ~sin_dato].value_counts().head(10).to_dict(),
        }
    return salida, reporte


@functools.lru_cache(maxsize=1)
def _poligonos_provincias() -> pd.Series:
    return gi.cargar_limites("provincias").set_index("codigo_provincia").geometry


def reparar_coordenadas(tabla: pd.DataFrame) -> pd.DataFrame:
    """Repara las coordenadas que perdieron el punto decimal (caja negra).

    **Caja negra: se explica a fondo en el módulo 03.** Para cada coordenada prueba dividirla
    entre 1, 10, 100… hasta que caiga dentro del Ecuador. Para la latitud elige la primera opción
    cuyo punto cae dentro de la **provincia declarada**, como hacía el script 2.1.

    Parámetros:
        tabla: tabla con ``latitud_original``, ``longitud_original`` y ``codigo_provincia``.

    Devuelve:
        La tabla con ``latitud``, ``longitud`` y ``estado_coordenadas`` ("reparada" o
        "sin reparar").

    Sistema de coordenadas: entrega grados de EPSG:4326.

    Ejemplo:
        >>> t = pd.DataFrame({"latitud_original": [-2.19e12], "longitud_original": [-7.85e13],
        ...                   "codigo_provincia": ["17"]})
        >>> reparar_coordenadas(t)["estado_coordenadas"].iloc[0]
        'reparada'
    """
    limites = gi.LIMITES_ECUADOR

    def candidatos(valores, minimo, maximo):
        v = pd.to_numeric(valores, errors="coerce").to_numpy(dtype=float)
        matriz = np.stack([v / 10.0**k for k in range(20)], axis=1)
        matriz[(matriz < minimo) | (matriz > maximo) | (matriz == 0)] = np.nan
        return matriz

    lat_c = candidatos(tabla["latitud_original"], limites["lat_min"], limites["lat_max"])
    lon_c = candidatos(tabla["longitud_original"], limites["lon_min"], limites["lon_max"])
    hay_lon = ~np.isnan(lon_c).all(axis=1)
    primera = np.argmax(~np.isnan(lon_c), axis=1)  # primer k con longitud válida
    longitud = np.where(hay_lon, lon_c[np.arange(len(lon_c)), primera], np.nan)
    latitud = np.full(len(tabla), np.nan)
    codigos = tabla["codigo_provincia"].astype("string").to_numpy(dtype=object)
    poligonos = _poligonos_provincias()
    tiene_codigo = pd.notna(codigos) & np.isin(codigos, poligonos.index.to_numpy())
    for k in range(20):
        pendientes = np.isnan(latitud) & ~np.isnan(lat_c[:, k]) & hay_lon & tiene_codigo
        if not pendientes.any():
            continue
        indices = np.where(pendientes)[0]
        puntos = shapely.points(longitud[indices], lat_c[indices, k])
        geometrias = poligonos.reindex(codigos[indices]).to_numpy()
        dentro = shapely.contains(geometrias, puntos)
        latitud[indices[dentro]] = lat_c[indices[dentro], k]
    reparada = ~np.isnan(latitud)
    salida = tabla.copy()
    salida["latitud"] = np.where(reparada, latitud, np.nan)
    salida["longitud"] = np.where(reparada, longitud, np.nan)
    salida["estado_coordenadas"] = np.where(reparada, "reparada", "sin reparar")
    return salida


def _leer_delitos_ecu() -> pd.DataFrame:
    ruta = _exigir_data_points("Delitos ECU.xlsx")
    crudo = pd.read_excel(ruta)
    tabla = pd.DataFrame(
        {
            "id_incidente": np.arange(1, len(crudo) + 1),
            "fecha": pd.to_datetime(crudo["Fecha"]),
            "hora": crudo["Hora"].map(lambda h: str(h)[:5] if pd.notna(h) else ""),
            "delito": crudo["delito"].map(_reparar_codificacion),
            "provincia": crudo["Provincia"].map(_reparar_codificacion),
            "canton": crudo["canton"].map(_reparar_codificacion),
            "parroquia": crudo["parroquia"].map(_reparar_codificacion),
            "subcircuito": crudo["subcircuito"].map(_reparar_codificacion),
            "latitud_original": pd.to_numeric(crudo["latitud"], errors="coerce"),
            "longitud_original": pd.to_numeric(crudo["longitud"], errors="coerce"),
            "origen": ROTULO_SIMULADO,
        }
    )
    return tabla


@functools.lru_cache(maxsize=2)
def _incidentes(reparados: bool) -> pd.DataFrame:
    if not reparados:
        tabla, _ = homologar_pertenencia(_leer_delitos_ecu())
        return tabla
    ruta = DATOS_GENERADOS / f"incidentes_reparados_{_VERSION_DATOS}.gpkg"
    if ruta.exists():
        try:
            capa = gpd.read_file(ruta)
            capa["fecha"] = pd.to_datetime(capa["fecha"])
            for columna in ("codigo_provincia", "codigo_canton", "codigo_parroquia",
                            "codigo_subcircuito"):
                capa[columna] = capa[columna].astype("string")
            return capa
        except Exception:
            pass
    _exigir_data_points("Delitos ECU.xlsx")
    tabla = reparar_coordenadas(_incidentes(False))
    geometria = [
        Point(lon, lat) if estado == "reparada" else None
        for lon, lat, estado in zip(tabla["longitud"], tabla["latitud"],
                                    tabla["estado_coordenadas"])
    ]
    capa = gpd.GeoDataFrame(tabla.drop(columns=["latitud", "longitud"]), geometry=geometria,
                            crs=EPSG_GUARDAR)
    gi._guardar_cache(capa, ruta, driver="GPKG")
    return capa


def cargar_incidentes(reparados: bool = True) -> gpd.GeoDataFrame | pd.DataFrame:
    """Carga los incidentes de `Delitos ECU.xlsx` (modificados por el autor: **simulados**).

    Cada incidente trae su pertenencia declarada con sus códigos (provincia, cantón, parroquia y
    subcircuito). Con ``reparados=True`` también trae su punto, con las coordenadas reparadas por
    la caja negra ``reparar_coordenadas`` (se explica en el módulo 03). La primera vez tarda unos
    20 segundos; luego usa la copia de ``datos/generados``.

    Parámetros:
        reparados: True para obtener la capa con puntos; False para la tabla sin geometría.

    Devuelve:
        GeoDataFrame (o DataFrame) con ``id_incidente``, ``fecha``, ``hora``, ``delito``, los
        nombres y códigos de pertenencia, las coordenadas originales, ``estado_coordenadas`` y
        ``origen`` = "simulado".

    Sistema de coordenadas: devuelve EPSG:4326 (los incidentes sin reparar no tienen punto).

    Ejemplo:
        >>> incidentes = cargar_incidentes()  # doctest: +SKIP
    """
    return _incidentes(bool(reparados)).copy()


@functools.lru_cache(maxsize=1)
def _poblacion() -> gpd.GeoDataFrame:
    bases = _leer_rdata(_exigir_data_points("Base_Delitos.RData"))
    urbana = bases["base_final_urbana"].copy()
    rural = bases["base_final_rural"].copy()
    for base in (urbana, rural):
        base["codigo_provincia"] = _a_texto_codigo(base["cod_provincias"], 2)
        base.set_index("codigo_provincia", inplace=True)
    rural = rural.rename(columns={"Delitos.x": "Delitos", "Muertes.x": "Muertes"})
    pob_u = pd.to_numeric(urbana["2017"])
    pob_r = pd.to_numeric(rural["2017"])
    tabla = pd.DataFrame(index=urbana.index)
    tabla["poblacion_urbana"] = pob_u.round().astype("Int64")
    tabla["poblacion_rural"] = pob_r.round().astype("Int64")
    tabla["poblacion"] = (pob_u + pob_r).round().astype("Int64")
    ponderar = {
        "prop_pobreza": "pobreza_pct",
        "tasa_desem": "desempleo_pct",
        "gini_ingresos": "gini",
        "prop_edad_delinquir": "jovenes_12_26_pct",
    }
    for original, nuevo in ponderar.items():
        u = pd.to_numeric(urbana[original])
        r = pd.to_numeric(rural[original])
        tabla[nuevo] = ((u * pob_u + r * pob_r) / (pob_u + pob_r)).round(2)
    sumar = {
        "Delitos": "delitos_base",
        "Muertes": "muertes_base",
        "Hurto": "hurto",
        "RoboLugares": "robo_lugares",
        "RoboPersonas": "robo_personas",
        "RoboVehiculos": "robo_vehiculos",
        "HOMICIDIO": "homicidio",
        "SUICIDIO": "suicidio",
        "FORTUITO": "muertes_fortuitas",
    }
    for original, nuevo in sumar.items():
        u = pd.to_numeric(urbana[original]).fillna(0)
        r = pd.to_numeric(rural[original]).fillna(0)
        tabla[nuevo] = (u + r).astype(int)
    tabla["origen_poblacion"] = "INEC 2017"
    tabla["origen_conteos"] = ROTULO_SIMULADO
    tabla = tabla.reset_index()
    provincias = gi.cargar_limites("provincias")
    capa, _ = unir_por_codigo(provincias, tabla, "codigo_provincia")
    capa["region"] = capa["codigo_provincia"].map(REGION_POR_PROVINCIA)
    capa["aviso"] = np.where(capa["poblacion"].isna(), "sin población en la base", "")
    return capa


def cargar_poblacion_provincias() -> gpd.GeoDataFrame:
    """Carga las provincias con su población 2017 (INEC) y los indicadores de `Base_Delitos`.

    La población es la proyección 2017 del INEC: urbana + rural. Los indicadores (pobreza,
    desempleo, Gini, jóvenes de 12 a 26 años) se ponderan por población; los conteos de delitos
    por tipo son de la base modificada por el autor (**simulados**). Galápagos y la zona no
    delimitada no tienen población en la base.

    Devuelve:
        GeoDataFrame de provincias (INEC 2012) con ``poblacion``, indicadores, conteos,
        ``region`` y ``aviso``.

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> int(cargar_poblacion_provincias()["poblacion"].sum())  # doctest: +SKIP
        16706657
    """
    return _poblacion().copy()


def _tabla_encuesta() -> pd.DataFrame:
    """Agrega la encuesta por cantón (sin geometría); usa la copia de datos/generados si existe."""
    ruta_cache = DATOS_GENERADOS / f"encuesta_canton_{_VERSION_DATOS}.csv"
    if ruta_cache.exists():
        try:
            return pd.read_csv(ruta_cache, dtype={"codigo_canton": "string"})
        except Exception:
            pass
    encuesta = _leer_rdata(_exigir_data_points("Data_Sociodemografica.RData"))["x"]
    edad = pd.to_numeric(encuesta["Edad"], errors="coerce")
    jovenes = encuesta[(edad >= 12) & (edad <= 26)].copy()
    agrupar = {
        "Educación Básica": "primaria",
        "Primaria": "primaria",
        "Educación  Media": "secundaria",
        "Secundaria": "secundaria",
        "Superior Universitario": "universitario",
        "Superior no universitario": "universitario",
        "Post-grado": "universitario",
    }
    jovenes["nivel"] = jovenes["NivelEducacion"].map(agrupar)
    jovenes["codigo_canton"] = _a_texto_codigo(jovenes["IdCanton"], 4)
    educacion = jovenes.dropna(subset=["nivel"]).pivot_table(
        index="codigo_canton", columns="nivel", values="Edad", aggfunc="count", fill_value=0
    )
    genero = jovenes.pivot_table(index="codigo_canton", columns="Genero", values="Edad",
                                 aggfunc="count", fill_value=0)
    genero = genero.rename(columns={"Hombre": "hombre", "Mujer": "mujer"})
    tabla = pd.concat([educacion, genero[["hombre", "mujer"]]], axis=1).fillna(0).astype(int)
    tabla["encuestados"] = jovenes.groupby("codigo_canton").size()
    for nivel in ("primaria", "secundaria", "universitario"):
        tabla[f"{nivel}_pct"] = (tabla[nivel] / tabla["encuestados"] * 100).round(2)
    tabla["origen_estadisticas"] = "encuesta INEC"
    tabla = tabla.reset_index()
    tabla["codigo_canton"] = tabla["codigo_canton"].astype("string")
    if not gi._SOLO_LECTURA.get():
        DATOS_GENERADOS.mkdir(parents=True, exist_ok=True)
        tabla.to_csv(ruta_cache, index=False)
    return tabla


@functools.lru_cache(maxsize=1)
def _encuesta() -> gpd.GeoDataFrame:
    capa, reporte = unir_por_codigo(gi.cargar_limites("cantones"), _tabla_encuesta(),
                                    "codigo_canton")
    capa.attrs["reporte"] = reporte
    return capa


def agregar_encuesta_por_canton() -> gpd.GeoDataFrame:
    """Agrega la encuesta sociodemográfica del INEC por cantón, como el script 2.1.

    Toma a las personas de 12 a 26 años, agrupa su educación en primaria, secundaria y
    universitaria, y cuenta por cantón y por género. Además calcula porcentajes, porque los
    conteos dependen de cuántas personas se encuestaron. Nunca muestra registros individuales.

    Devuelve:
        GeoDataFrame de cantones con ``primaria``, ``secundaria``, ``universitario``,
        ``hombre``, ``mujer``, ``encuestados``, los porcentajes y ``origen_estadisticas`` = "encuesta INEC".

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> encuesta = agregar_encuesta_por_canton()  # doctest: +SKIP
    """
    capa = _encuesta()
    copia = capa.copy()
    copia.attrs["reporte"] = capa.attrs["reporte"]
    return copia


def cargar_osm(capa: Literal["vias", "colegios", "hospitales", "upc"]) -> gpd.GeoDataFrame:
    """Carga una capa de OpenStreetMap de Quito urbano, descargada una sola vez por el autor.

    Parámetros:
        capa: "vias", "colegios", "hospitales" o "upc" (Unidad de Policía Comunitaria).

    Devuelve:
        GeoDataFrame (líneas en "vias", puntos en los demás) con ``origen`` = "OpenStreetMap".

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> len(cargar_osm("colegios")) > 0
        True
    """
    capas = ("vias", "colegios", "hospitales", "upc")
    if capa not in capas:
        raise ErrorGeoIA(f"Capa '{capa}' no válida. Use una de: {', '.join(capas)}.")
    ruta = CARPETA_OSM / f"{capa}.gpkg"
    if not ruta.exists():
        raise ErrorGeoIA(
            f"No encontré {ruta}. Las capas de OpenStreetMap vienen en el repositorio; si falta, "
            "el autor las genera con: python scripts/descargar_osm.py"
        )
    return gpd.read_file(ruta)


@functools.lru_cache(maxsize=1)
def _subcircuitos() -> gpd.GeoDataFrame:
    capa = gpd.read_file(RUTA_SUBCIRCUITOS)
    capa = capa.rename(
        columns={
            "COD_SUBCIR": "codigo_subcircuito",
            "SUBCIRCUIT": "subcircuito",
            "COD_CIRCUI": "codigo_circuito",
            "CIRCUITO": "circuito",
            "COD_DISTRI": "codigo_distrito",
            "DISTRITO": "distrito",
            "PROVINCIA": "provincia",
            "CANTON": "canton",
        }
    )
    columnas = ["codigo_subcircuito", "subcircuito", "codigo_circuito", "circuito",
                "codigo_distrito", "distrito", "provincia", "canton", "geometry"]
    capa = capa[columnas]
    capa["codigo_subcircuito"] = capa["codigo_subcircuito"].astype("string")
    capa["geometry"] = capa.geometry.make_valid()
    capa["origen"] = "SEMPLADES"
    return capa.to_crs(EPSG_GUARDAR)


def cargar_subcircuitos() -> gpd.GeoDataFrame:
    """Carga los 1 871 subcircuitos de policía (SEMPLADES).

    Devuelve:
        GeoDataFrame con ``codigo_subcircuito``, ``subcircuito``, circuito, distrito, provincia y
        cantón.

    Sistema de coordenadas: lee EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> len(cargar_subcircuitos())
        1871
    """
    return _subcircuitos().copy()


# ---------------------------------------------------------------------------
# §11 Atributos y uniones por código
# ---------------------------------------------------------------------------


def _es_texto(serie: pd.Series) -> bool:
    return pd.api.types.is_string_dtype(serie) or pd.api.types.is_object_dtype(serie)


def unir_por_codigo(
    espacial: gpd.GeoDataFrame,
    tabla: pd.DataFrame,
    columna: str,
    como: Literal["left", "inner"] = "left",
) -> tuple[gpd.GeoDataFrame, dict]:
    """Une una tabla a una capa espacial por un código leído como texto.

    La capa espacial va **siempre a la izquierda**: así el resultado conserva el mapa. Si el
    código es un número, se pierde el cero inicial ("01" → 1) y la unión falla; por eso se
    exige texto.

    Parámetros:
        espacial: capa con geometría.
        tabla: tabla de datos.
        columna: nombre del código en ambas tablas.
        como: "left" (conserva todas las zonas) o "inner" (solo las que cruzan).

    Devuelve:
        (capa unida, reporte) con ``filas``, ``con_pareja`` y ``sin_pareja`` (códigos de la
        tabla que no encontraron zona).

    Sistema de coordenadas: conserva el de la capa espacial.

    Ejemplo:
        >>> capa, reporte = unir_por_codigo(gi.cargar_limites("provincias"),
        ...     pd.DataFrame({"codigo_provincia": ["17"], "x": [1]}), "codigo_provincia")
        >>> reporte["con_pareja"]
        1
    """
    if columna not in espacial.columns or columna not in tabla.columns:
        raise ErrorGeoIA(f"La columna '{columna}' debe estar en las dos tablas.")
    for nombre, datos in (("capa espacial", espacial), ("tabla", tabla)):
        if not _es_texto(datos[columna]):
            raise ErrorGeoIA(
                f"En la {nombre}, el código '{columna}' no está como texto: se perderían los "
                "ceros a la izquierda ('01' → 1). Conviértalo con .astype(str).str.zfill(n)."
            )
    if como not in ("left", "inner"):
        raise ErrorGeoIA("Use como='left' o como='inner'.")
    izquierda = espacial.copy()
    derecha = tabla.copy()
    izquierda[columna] = izquierda[columna].astype("string")
    derecha[columna] = derecha[columna].astype("string")
    repetidas = [c for c in derecha.columns if c in izquierda.columns and c != columna]
    derecha = derecha.drop(columns=repetidas)
    unida = izquierda.merge(derecha, on=columna, how=como, indicator=True)
    sin_pareja = sorted(set(derecha[columna].dropna()) - set(izquierda[columna].dropna()))
    reporte = {
        "filas": int(len(derecha)),
        "con_pareja": int(derecha[columna].isin(izquierda[columna]).sum()),
        "sin_pareja": sin_pareja,
    }
    unida = unida.drop(columns="_merge")
    return gpd.GeoDataFrame(unida, geometry=espacial.geometry.name, crs=espacial.crs), reporte


# ---------------------------------------------------------------------------
# §12 Relaciones espaciales, conteos y tasas
# ---------------------------------------------------------------------------


def ejemplo_relaciones() -> dict:
    """Devuelve el ejemplo del blog: un triángulo, una línea y cuatro puntos.

    Es el mismo ejemplo del script 2.1, rehecho con shapely. El punto 1 está dentro del
    triángulo; el punto 2 está justo en una esquina (lo toca, pero no está dentro).

    Devuelve:
        Diccionario con ``poligono``, ``linea`` y ``puntos`` (lista de 4 Point).

    Sistema de coordenadas: plano cartesiano simple (sin sistema geográfico).

    Ejemplo:
        >>> ejemplo_relaciones()["poligono"].contains(ejemplo_relaciones()["puntos"][0])
        True
    """
    return {
        "poligono": Polygon([(-1, -1), (1, -1), (1, 1), (-1, -1)]),
        "linea": LineString([(-1, -0.5), (-1, 1)]),
        "puntos": [Point(0.5, 0), Point(1, 1), Point(-1, 0.5), Point(0, 1)],
    }


def relaciones_espaciales(a, b, metros: float | None = None) -> dict:
    """Responde las preguntas espaciales entre dos geometrías o capas de una fila.

    Parámetros:
        a, b: geometrías de shapely o capas de una fila.
        metros: si se da, agrega "a_menos_de" (distancia medida en EPSG:32717; las geometrías
            sueltas se asumen en EPSG:4326).

    Devuelve:
        Diccionario con ``intersecta``, ``disjunto``, ``dentro_de``, ``toca`` y, si hay metros,
        ``a_menos_de``.

    Sistema de coordenadas: mide en EPSG:32717.

    Ejemplo:
        >>> e = ejemplo_relaciones()
        >>> relaciones_espaciales(e["puntos"][1], e["poligono"])["toca"]
        True
    """
    def geometria(x):
        if isinstance(x, (gpd.GeoDataFrame, gpd.GeoSeries)):
            return x.geometry.union_all()
        return x

    ga, gb = geometria(a), geometria(b)
    resultado = {
        "intersecta": bool(ga.intersects(gb)),
        "disjunto": bool(ga.disjoint(gb)),
        "dentro_de": bool(ga.within(gb)),
        "toca": bool(ga.touches(gb)),
    }
    if metros is not None:
        distancia = gi.medir_distancia(a, b)["metros"]
        resultado["a_menos_de"] = bool(distancia <= metros)
        resultado["distancia_m"] = distancia
    return resultado


def unir_por_ubicacion(
    puntos: gpd.GeoDataFrame,
    zonas: gpd.GeoDataFrame,
    columnas: list[str] | None = None,
) -> tuple[gpd.GeoDataFrame, dict]:
    """Pega a cada punto los datos de la zona donde cae ("dentro de"), sin duplicados.

    Se usa para enseñar la unión espacial y para las zonas de influencia. Los conteos por zona
    del curso se hacen por pertenencia declarada (``contar_por_zona``).

    Parámetros:
        puntos: capa de puntos.
        zonas: capa de polígonos.
        columnas: columnas de las zonas que se agregan (por defecto, todas).

    Devuelve:
        (puntos con los datos de su zona, reporte con ``fuera`` y ``duplicados``).

    Sistema de coordenadas: transforma las zonas al sistema de los puntos.

    Ejemplo:
        >>> zonas = gpd.GeoDataFrame({"z": ["A"]}, geometry=[Polygon([(0,0),(2,0),(2,2),(0,2)])])
        >>> pts = gpd.GeoDataFrame(geometry=[Point(1, 1), Point(5, 5)])
        >>> unir_por_ubicacion(pts, zonas)[1]["fuera"]
        1
    """
    if puntos.crs is not None and zonas.crs is not None:
        zonas = zonas.to_crs(puntos.crs)
    seleccion = zonas if columnas is None else zonas[[*columnas, zonas.geometry.name]]
    base = puntos[puntos.geometry.notna() & ~puntos.geometry.is_empty].copy()
    base["_fila"] = np.arange(len(base))
    unida = gpd.sjoin(base, seleccion, how="left", predicate="within")
    duplicados = int(unida["_fila"].duplicated().sum())
    unida = unida[~unida["_fila"].duplicated()]
    reporte = {
        "puntos": int(len(base)),
        "fuera": int(unida["index_right"].isna().sum()),
        "duplicados": duplicados,
    }
    unida = unida.drop(columns=["_fila", "index_right"])
    return unida, reporte


def _filtrar_incidentes(tabla, provincia=None, tipo_delito=None):
    if tipo_delito is not None:
        if tipo_delito not in TIPOS_DE_DELITO:
            raise ErrorGeoIA(
                f"El tipo de delito '{tipo_delito}' no existe. Tipos válidos: "
                f"{', '.join(TIPOS_DE_DELITO)}."
            )
        tabla = tabla[tabla["delito"] == tipo_delito]
    if provincia is not None:
        tabla = tabla[tabla["codigo_provincia"] == gi._resolver_provincia(provincia)]
    return tabla


def contar_por_zona(
    nivel: Literal["provincias", "cantones", "parroquias", "subcircuitos"] = "provincias",
    provincia: str | None = None,
    tipo_delito: str | None = None,
) -> gpd.GeoDataFrame:
    """Cuenta los incidentes por zona según su **pertenencia declarada** y los une al mapa.

    Es un conteo estadístico (como ``group_by`` en R), no espacial: cada incidente cuenta en la
    zona que declara. El conteo se une a la capa por código. En "provincias" se agrega la
    población 2017 del INEC y la tasa por 100 000 habitantes.

    Parámetros:
        nivel: "provincias", "cantones", "parroquias" o "subcircuitos".
        provincia: nombre o código para limitar a una provincia (opcional).
        tipo_delito: uno de ``tipos_de_delito()`` (opcional).

    Devuelve:
        GeoDataFrame de zonas con ``incidentes`` (0 donde no hay) y ``origen`` = "simulado". En
        provincias, además ``poblacion``, ``tasa`` y ``aviso``. ``attrs["reporte"]`` dice cuántos
        incidentes no tienen código en ese nivel.

    Sistema de coordenadas: devuelve EPSG:4326 (bordes simplificados).

    Ejemplo:
        >>> conteo = contar_por_zona("provincias")  # doctest: +SKIP
    """
    if nivel not in _NIVELES_CONTEO:
        raise ErrorGeoIA(f"Nivel '{nivel}' no válido. Use uno de: {', '.join(_NIVELES_CONTEO)}.")
    codigo = _CODIGO_NIVEL[nivel]
    tabla = _filtrar_incidentes(_incidentes(False), provincia, tipo_delito)
    sin_codigo = int(tabla[codigo].isna().sum())
    conteo = tabla.dropna(subset=[codigo]).groupby(codigo).size().rename("incidentes")
    conteo = conteo.reset_index()
    conteo[codigo] = conteo[codigo].astype("string")
    if nivel == "subcircuitos":
        zonas = cargar_subcircuitos()
    else:
        zonas = gi.cargar_limites(nivel, simplificado=True)
    if provincia is not None:
        clave = gi._resolver_provincia(provincia)
        if "codigo_provincia" in zonas.columns:
            zonas = zonas[zonas["codigo_provincia"] == clave]
        else:
            zonas = zonas[zonas[codigo].isin(conteo[codigo])]
    capa, reporte = unir_por_codigo(zonas, conteo, codigo)
    capa["incidentes"] = capa["incidentes"].fillna(0).astype(int)
    capa["origen"] = ROTULO_SIMULADO
    if nivel == "provincias":
        poblacion = _poblacion()[["codigo_provincia", "poblacion"]].copy()
        capa = capa.merge(pd.DataFrame(poblacion), on="codigo_provincia", how="left")
        con_gente = capa["poblacion"].notna() & (capa["poblacion"] > 0)
        capa["tasa"] = np.nan
        capa.loc[con_gente, "tasa"] = calcular_tasa(
            capa.loc[con_gente, "incidentes"], capa.loc[con_gente, "poblacion"].astype(float)
        )
        capa["aviso"] = np.where(con_gente, "", "sin población en la base")
        capa = gpd.GeoDataFrame(capa, geometry="geometry", crs=EPSG_GUARDAR)
    capa.attrs["reporte"] = {
        "incidentes": int(len(tabla)),
        "sin_codigo": sin_codigo,
        "sin_zona_en_mapa": reporte["sin_pareja"],
    }
    return capa


def tasas_por_provincia(tipo_delito: str | None = None) -> gpd.GeoDataFrame:
    """Ordena las provincias por tasa de incidentes simulados por 100 000 habitantes.

    Parámetros:
        tipo_delito: uno de ``tipos_de_delito()`` (opcional).

    Devuelve:
        GeoDataFrame de provincias ordenado por ``tasa`` de mayor a menor (sin población al
        final).

    Sistema de coordenadas: devuelve EPSG:4326.

    Ejemplo:
        >>> ranking = tasas_por_provincia("HURTO")  # doctest: +SKIP
    """
    capa = contar_por_zona("provincias", tipo_delito=tipo_delito)
    reporte = capa.attrs.get("reporte")
    capa = capa.sort_values("tasa", ascending=False, na_position="last").reset_index(drop=True)
    capa.attrs["reporte"] = reporte
    return capa


def mas_cercano(
    puntos: gpd.GeoDataFrame,
    lugares: gpd.GeoDataFrame,
    columna_nombre: str = "nombre",
) -> gpd.GeoDataFrame:
    """Encuentra, para cada punto, el lugar más cercano y la distancia en metros.

    Ejemplo de negocio: ¿cuál es la UPC más cercana a cada incidente?

    Parámetros:
        puntos: capa de puntos.
        lugares: capa de lugares (por ejemplo ``cargar_osm("upc")``).
        columna_nombre: columna del lugar que se agrega.

    Devuelve:
        Los puntos con ``lugar_mas_cercano`` y ``distancia_m``.

    Sistema de coordenadas: calcula en EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> cerca = mas_cercano(gi.crear_cafeterias(), cargar_osm("upc"))
    """
    base = puntos[puntos.geometry.notna() & ~puntos.geometry.is_empty].to_crs(EPSG_MEDIR)
    destino = lugares[[columna_nombre, lugares.geometry.name]].to_crs(EPSG_MEDIR)
    destino = destino.rename(columns={columna_nombre: "lugar_mas_cercano"})
    unida = gpd.sjoin_nearest(base, destino, how="left", distance_col="distancia_m")
    unida = unida[~unida.index.duplicated()].drop(columns="index_right", errors="ignore")
    unida["distancia_m"] = unida["distancia_m"].round(1)
    return unida.to_crs(EPSG_GUARDAR)


def comparar_conteos(canton: str = "1701") -> pd.DataFrame:
    """Compara dos caminos para pasar de puntos a zonas en las parroquias de un cantón.

    1) Conteo por **pertenencia declarada** (el que usa el curso).
    2) Conteo por **unión espacial** con las coordenadas reparadas.
    Las diferencias se estudian en el módulo 03.

    Parámetros:
        canton: código de 4 dígitos (por defecto Quito, 1701).

    Devuelve:
        Tabla por parroquia con ``por_pertenencia``, ``por_ubicacion`` y ``coinciden``;
        ``attrs["porcentaje_coinciden"]`` resume.

    Sistema de coordenadas: une en EPSG:4326.

    Ejemplo:
        >>> tabla = comparar_conteos("1701")  # doctest: +SKIP
    """
    canton = str(canton).zfill(4)
    parroquias = gi.cargar_limites("parroquias")
    parroquias = parroquias[parroquias["codigo_canton"] == canton]
    if parroquias.empty:
        raise ErrorGeoIA(f"No existe el cantón '{canton}'. Use un código de 4 dígitos.")
    incidentes = _incidentes(True)
    declarados = incidentes[incidentes["codigo_canton"] == canton]
    por_pertenencia = declarados.groupby("codigo_parroquia").size()
    con_punto = incidentes[incidentes["estado_coordenadas"] == "reparada"]
    unidos, _ = unir_por_ubicacion(con_punto, parroquias[["codigo_parroquia", "geometry"]]
                                   .rename(columns={"codigo_parroquia": "parroquia_detectada"}))
    por_ubicacion = unidos.groupby("parroquia_detectada").size()
    tabla = pd.DataFrame({
        "codigo_parroquia": parroquias["codigo_parroquia"].astype(str).to_numpy(),
        "parroquia": parroquias["nombre_visible"].to_numpy(),
    })
    tabla["por_pertenencia"] = tabla["codigo_parroquia"].map(por_pertenencia).fillna(0).astype(int)
    tabla["por_ubicacion"] = tabla["codigo_parroquia"].map(por_ubicacion).fillna(0).astype(int)
    tabla["coinciden"] = tabla["por_pertenencia"] == tabla["por_ubicacion"]
    tabla = tabla.sort_values("por_pertenencia", ascending=False).reset_index(drop=True)
    tabla.attrs["porcentaje_coinciden"] = round(float(tabla["coinciden"].mean() * 100), 1)
    return tabla


# ---------------------------------------------------------------------------
# §13 Geoprocesos
# ---------------------------------------------------------------------------


def zona_de_influencia(capa, metros: float) -> gpd.GeoDataFrame:
    """Dibuja una zona a X metros alrededor de cada elemento (buffer).

    El buffer se calcula siempre en metros (EPSG:32717). Hacerlo en grados dibujaría un círculo
    de X **grados**: el planeta entero.

    Parámetros:
        capa: capa o geometría en EPSG:4326.
        metros: radio en metros (mayor que 0).

    Devuelve:
        GeoDataFrame con un polígono por elemento y la columna ``metros``.

    Sistema de coordenadas: calcula en EPSG:32717 y devuelve EPSG:4326.

    Ejemplo:
        >>> round(gi.medir_area(zona_de_influencia(Point(-78.49, -0.21), 300))["area_m2"].iloc[0], -3)
        283000.0
    """
    if metros is None or float(metros) <= 0:
        raise ErrorGeoIA("Los metros deben ser un número mayor que 0, por ejemplo 300.")
    capa = gi._como_capa(capa)
    gi._exigir_crs(capa)
    medible = capa.to_crs(EPSG_MEDIR).copy()
    medible["geometry"] = medible.geometry.buffer(float(metros), resolution=32)
    medible["metros"] = float(metros)
    return medible.to_crs(EPSG_GUARDAR)


def contar_cerca_de(
    lugar: Literal["colegios", "hospitales", "upc"] = "colegios",
    metros: float = 300,
    tipo_delito: str | None = None,
) -> dict:
    """Cuenta los incidentes simulados a menos de X metros de colegios, hospitales o UPC.

    Se unen todos los radios en una sola zona: un incidente cerca de dos colegios cuenta una
    vez. También se entrega el conteo por lugar (que sí puede repetir).

    Parámetros:
        lugar: "colegios", "hospitales" o "upc" (Quito urbano, OpenStreetMap).
        metros: radio en metros.
        tipo_delito: uno de ``tipos_de_delito()`` (opcional).

    Devuelve:
        Diccionario con ``lugar``, ``metros``, ``lugares``, ``incidentes_unicos``,
        ``por_lugar`` (tabla) y ``zona`` (radios unidos).

    Sistema de coordenadas: mide en EPSG:32717.

    Ejemplo:
        >>> resultado = contar_cerca_de("colegios", 300)  # doctest: +SKIP
    """
    lugares = cargar_osm(lugar)
    radios = zona_de_influencia(lugares, metros)
    incidentes = _filtrar_incidentes(_incidentes(True), None, tipo_delito)
    incidentes = incidentes[incidentes["estado_coordenadas"] == "reparada"]
    zona_unida = gpd.GeoDataFrame(geometry=[radios.geometry.union_all()], crs=EPSG_GUARDAR)
    dentro = incidentes[incidentes.geometry.within(zona_unida.geometry.iloc[0])]
    por_lugar = gpd.sjoin(incidentes, radios[["nombre", "geometry"]], predicate="within")
    tabla = (por_lugar.groupby("nombre").size().rename("incidentes")
             .sort_values(ascending=False).reset_index())
    return {
        "lugar": lugar,
        "metros": float(metros),
        "lugares": int(len(lugares)),
        "incidentes_unicos": int(len(dentro)),
        "por_lugar": tabla,
        "zona": zona_unida,
        "incidentes": dentro,
    }


def interseccion(a: gpd.GeoDataFrame, b: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Devuelve la parte que comparten dos capas de polígonos.

    Parámetros:
        a, b: capas de polígonos con sistema de coordenadas.

    Devuelve:
        GeoDataFrame con los pedazos compartidos y los atributos de ambas capas.

    Sistema de coordenadas: transforma ``b`` al sistema de ``a``.

    Ejemplo:
        >>> zona = zona_de_influencia(Point(-78.49, -0.21), 300)
        >>> parte = interseccion(gi.filtrar_provincias("17", "parroquias"), zona)
    """
    gi._exigir_crs(a)
    gi._exigir_crs(b)
    return gpd.overlay(a, b.to_crs(a.crs), how="intersection", keep_geom_type=True)


def recortar(capa: gpd.GeoDataFrame, mascara) -> gpd.GeoDataFrame:
    """Corta una capa con la forma de otra (por ejemplo, las vías de una parroquia).

    Parámetros:
        capa: capa a recortar.
        mascara: capa o polígono que hace de molde.

    Devuelve:
        La capa recortada.

    Sistema de coordenadas: transforma la máscara al sistema de la capa.

    Ejemplo:
        >>> vias = recortar(cargar_osm("vias"), zona_de_influencia(Point(-78.49, -0.21), 500))
    """
    gi._exigir_crs(capa)
    mascara = gi._como_capa(mascara)
    return gpd.clip(capa, mascara.to_crs(capa.crs))


def disolver_por(capa: gpd.GeoDataFrame, columna: str, sumar: list[str]) -> gpd.GeoDataFrame:
    """Junta las zonas que comparten un valor y suma sus conteos.

    Las tasas **no se promedian**: si hay ``incidentes`` y ``poblacion``, la tasa del grupo se
    recalcula con los totales.

    Parámetros:
        capa: capa de polígonos.
        columna: columna por la que se agrupa (por ejemplo, ``codigo_canton`` o ``region``).
        sumar: columnas numéricas que se suman.

    Devuelve:
        GeoDataFrame disuelto, con las sumas y, si corresponde, ``tasa``.

    Sistema de coordenadas: conserva el de la capa.

    Ejemplo:
        >>> regiones = disolver_por(cargar_poblacion_provincias().dropna(subset=["poblacion"]),
        ...                         "region", ["poblacion"])  # doctest: +SKIP
    """
    faltan = [c for c in [columna, *sumar] if c not in capa.columns]
    if faltan:
        raise ErrorGeoIA(f"Faltan las columnas {faltan}. Disponibles: {list(capa.columns)}.")
    base = capa[[columna, *sumar, capa.geometry.name]].copy()
    for c in sumar:
        base[c] = pd.to_numeric(base[c], errors="coerce").fillna(0)
    disuelta = base.dissolve(by=columna, aggfunc="sum").reset_index()
    if "incidentes" in disuelta.columns and "poblacion" in disuelta.columns:
        con_gente = disuelta["poblacion"] > 0
        disuelta["tasa"] = np.nan
        disuelta.loc[con_gente, "tasa"] = calcular_tasa(
            disuelta.loc[con_gente, "incidentes"], disuelta.loc[con_gente, "poblacion"]
        )
    return disuelta


# ---------------------------------------------------------------------------
# §14 Mapas
# ---------------------------------------------------------------------------

_CORTES = {"quantiles": "cuantiles", "equalinterval": "intervalos iguales",
           "naturalbreaks": "cortes naturales"}
_TILES = "OpenStreetMap"  # sin clave (CartoDB ahora pide una)


def mapa_coropletico(
    capa: gpd.GeoDataFrame,
    columna: str,
    corte: Literal["quantiles", "equalinterval", "naturalbreaks"] = "quantiles",
    clases: int = 5,
    etiquetas: str | None = None,
) -> folium.Map:
    """Pinta cada zona según su valor, con el corte de colores indicado en la leyenda.

    Use tasas, no conteos, para comparar zonas de distinto tamaño.

    Parámetros:
        capa: capa de polígonos.
        columna: columna numérica a pintar.
        corte: "quantiles" (cuantiles), "equalinterval" (intervalos iguales) o "naturalbreaks"
            (cortes naturales).
        clases: número de colores (2 a 9).
        etiquetas: columna cuyo texto se escribe en el punto representativo de cada zona.

    Devuelve:
        Mapa de folium con leyenda "columna · corte · k clases".

    Sistema de coordenadas: usa EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_coropletico(cargar_poblacion_provincias().dropna(subset=["poblacion"]),
        ...                         "poblacion")  # doctest: +SKIP
    """
    if corte not in _CORTES:
        raise ErrorGeoIA(f"Corte '{corte}' no válido. Use: {', '.join(_CORTES)}.")
    if not 2 <= int(clases) <= 9:
        raise ErrorGeoIA("Use entre 2 y 9 clases de color.")
    if columna not in capa.columns:
        raise ErrorGeoIA(f"La columna '{columna}' no existe.")
    datos = capa.dropna(subset=[columna]).to_crs(EPSG_GUARDAR)
    leyenda = f"{columna} · {_CORTES[corte]} · {int(clases)} clases"
    simulado = "origen" in datos.columns and (datos["origen"] == ROTULO_SIMULADO).any()
    if simulado:
        leyenda += " (simulado)"
    mapa = datos.explore(
        column=columna, scheme=corte, k=int(clases), cmap="YlOrRd", tiles=_TILES,
        legend=True, legend_kwds={"caption": leyenda}, name=leyenda,
        style_kwds={"weight": 0.6, "fillOpacity": 0.7},
    )
    if etiquetas:
        puntos = datos.representative_point()
        for p, texto in zip(puntos, datos[etiquetas]):
            folium.Marker(
                [p.y, p.x],
                icon=folium.DivIcon(html=f'<div style="font-size:10px">{texto}</div>'),
            ).add_to(mapa)
    folium.LayerControl().add_to(mapa)
    return mapa


def _base_mapa(capa: gpd.GeoDataFrame) -> folium.Map:
    mapa = folium.Map(tiles=_TILES, control_scale=True)
    xmin, ymin, xmax, ymax = capa.total_bounds
    mapa.fit_bounds([[ymin, xmin], [ymax, xmax]])
    return mapa


def _solo_con_punto(incidentes: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if incidentes.empty:
        raise ErrorGeoIA("No hay incidentes para dibujar con esos filtros.")
    con_punto = incidentes[incidentes.geometry.notna() & ~incidentes.geometry.is_empty]
    if con_punto.empty:
        raise ErrorGeoIA("Ningún incidente tiene coordenadas reparadas para dibujar.")
    return con_punto.to_crs(EPSG_GUARDAR)


def mapa_de_puntos(
    incidentes: gpd.GeoDataFrame,
    color_por: str = "delito",
    maximo: int = 5000,
) -> folium.Map:
    """Dibuja cada incidente en su lugar exacto, sin moverlo al azar.

    Con más puntos que ``maximo``, dibuja una muestra fija (semilla del curso) y lo avisa.

    Parámetros:
        incidentes: capa de puntos.
        color_por: columna que define el color (una capa por valor, que se prende y apaga).
        maximo: número máximo de puntos a dibujar.

    Devuelve:
        Mapa de folium; ``mapa.aviso`` dice si se tomó una muestra.

    Sistema de coordenadas: usa EPSG:4326 (folium recibe [latitud, longitud]).

    Ejemplo:
        >>> mapa = mapa_de_puntos(cargar_incidentes().head(100))  # doctest: +SKIP
    """
    datos = _solo_con_punto(incidentes)
    total = len(datos)
    aviso = ""
    if total > maximo:
        datos = datos.sample(maximo, random_state=SEMILLA_CURSO)
        aviso = f"Se muestran {maximo} de {total} puntos (muestra fija)."
    mapa = _base_mapa(datos)
    colores = ["#c0392b", "#2c7fb8", "#27ae60", "#8e44ad", "#e67e22", "#16a085", "#7f8c8d"]
    valores = datos[color_por].astype(str).value_counts().index.tolist() if color_por in datos else [""]
    for i, valor in enumerate(valores):
        grupo = folium.FeatureGroup(name=f"{valor} (simulado)" if valor else "Puntos")
        sub = datos[datos[color_por].astype(str) == valor] if valor else datos
        for p, texto in zip(sub.geometry, sub.get(color_por, pd.Series([""] * len(sub)))):
            folium.CircleMarker([p.y, p.x], radius=3, color=colores[i % len(colores)],
                                fill=True, fill_opacity=0.7, popup=str(texto)).add_to(grupo)
        grupo.add_to(mapa)
    folium.LayerControl().add_to(mapa)
    if aviso:
        folium.map.Marker(
            [datos.total_bounds[3], datos.total_bounds[0]],
            icon=folium.DivIcon(html=f'<div style="font-size:11px;width:260px">{aviso}</div>'),
        ).add_to(mapa)
    mapa.aviso = aviso
    return mapa


def mapa_de_grupos(incidentes: gpd.GeoDataFrame) -> folium.Map:
    """Dibuja los incidentes agrupados: al alejarse, los puntos se juntan en un número.

    Parámetros:
        incidentes: capa de puntos.

    Devuelve:
        Mapa de folium.

    Sistema de coordenadas: usa EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_de_grupos(cargar_incidentes().head(100))  # doctest: +SKIP
    """
    from folium.plugins import FastMarkerCluster

    datos = _solo_con_punto(incidentes)
    mapa = _base_mapa(datos)
    FastMarkerCluster([[p.y, p.x] for p in datos.geometry],
                      name="Incidentes agrupados (simulado)").add_to(mapa)
    folium.LayerControl().add_to(mapa)
    return mapa


def mapa_de_calor(incidentes: gpd.GeoDataFrame) -> folium.Map:
    """Dibuja un mapa de calor: una mancha que se intensifica donde hay más incidentes.

    Se calcula desde los **puntos** y no respeta límites de parroquias (el "mapa de calor" del
    script 2.1 era en realidad un coroplético). Ojo: HeatMap recibe [latitud, longitud].

    Parámetros:
        incidentes: capa de puntos.

    Devuelve:
        Mapa de folium.

    Sistema de coordenadas: usa EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_de_calor(cargar_incidentes().head(100))  # doctest: +SKIP
    """
    from folium.plugins import HeatMap

    datos = _solo_con_punto(incidentes)
    mapa = _base_mapa(datos)
    HeatMap([[p.y, p.x] for p in datos.geometry], radius=12, blur=15,
            name="Calor de incidentes (simulado)").add_to(mapa)
    folium.LayerControl().add_to(mapa)
    return mapa


def mapa_incidentes(
    provincia: str,
    tipo_delito: str | None = None,
    tipo_mapa: Literal["coropletico", "puntos", "grupos", "calor"] = "coropletico",
    corte: Literal["quantiles", "equalinterval", "naturalbreaks"] = "quantiles",
) -> folium.Map:
    """El mapa del tablero y del agente: tasas por provincia o incidentes de una provincia.

    Parámetros:
        provincia: nombre o código.
        tipo_delito: uno de ``tipos_de_delito()`` (opcional).
        tipo_mapa: "coropletico" (tasa por provincia, todo el país), "puntos", "grupos" o
            "calor" (incidentes de la provincia).
        corte: corte de colores del coroplético.

    Devuelve:
        Mapa de folium.

    Sistema de coordenadas: usa EPSG:4326.

    Ejemplo:
        >>> mapa = mapa_incidentes("Pichincha", tipo_mapa="calor")  # doctest: +SKIP
    """
    tipos = ("coropletico", "puntos", "grupos", "calor")
    if tipo_mapa not in tipos:
        raise ErrorGeoIA(f"Tipo de mapa '{tipo_mapa}' no válido. Use: {', '.join(tipos)}.")
    codigo = gi._resolver_provincia(provincia)
    if tipo_mapa == "coropletico":
        tasas = contar_por_zona("provincias", tipo_delito=tipo_delito)
        return mapa_coropletico(tasas, "tasa", corte=corte, clases=5)
    incidentes = _filtrar_incidentes(_incidentes(True), codigo, tipo_delito)
    funciones = {"puntos": mapa_de_puntos, "grupos": mapa_de_grupos, "calor": mapa_de_calor}
    return funciones[tipo_mapa](incidentes)


def graficar_conteo_vs_tasa_provincias(tipo_delito: str | None = None) -> Figure:
    """Compara lado a lado el número de incidentes y la tasa por 100 000 habitantes.

    Parámetros:
        tipo_delito: uno de ``tipos_de_delito()`` (opcional).

    Devuelve:
        Figura con dos mapas (sin Galápagos), rotulada "(simulado)".

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> fig = graficar_conteo_vs_tasa_provincias()  # doctest: +SKIP
    """
    capa = contar_por_zona("provincias", tipo_delito=tipo_delito)
    capa = capa[~capa["codigo_provincia"].isin(["20", "90"])]
    titulo_delito = f" · {tipo_delito.lower()}" if tipo_delito else ""
    fig, ejes = plt.subplots(1, 2, figsize=(13, 6.5))
    for ax, (columna, titulo) in zip(
        ejes, (("incidentes", "Número de incidentes (simulado)"),
               ("tasa", "Tasa por 100 000 hab. (simulado; población INEC 2017)"))
    ):
        capa.plot(ax=ax, column=columna, cmap="viridis_r", legend=True, edgecolor="#444444",
                  linewidth=0.3)
        ax.set_title(titulo)
        ax.set_axis_off()
    fig.suptitle(f"¿Conteo o tasa? Incidentes por provincia{titulo_delito}")
    plt.close(fig)
    return fig


# ---------------------------------------------------------------------------
# Taller final: ¿están las UPC donde ocurren los incidentes?
# ---------------------------------------------------------------------------

#: Parroquia del taller: Quito urbano.
PARROQUIA_TALLER = "170150"

#: Preguntas del taller y la tolerancia con la que se aceptan las respuestas numéricas.
PREGUNTAS_TALLER = {
    "taller_1": "¿Cuántos incidentes con coordenadas reparadas hay en Quito urbano?",
    "taller_2": "¿Cuál es el tipo de delito más frecuente en Quito urbano?",
    "taller_3": "¿A qué distancia promedio (m) está un incidente de su UPC más cercana?",
    "taller_4": "¿Cuál es el osm_id de la UPC que tiene más incidentes cerca (como la más cercana)?",
    "taller_5": "¿Cuántos incidentes quedan a más de 1 000 m de cualquier UPC?",
}
_TOLERANCIA_TALLER = {"taller_3": 5.0}


@functools.lru_cache(maxsize=1)
def _respuestas_taller() -> dict:
    incidentes = _incidentes(True)
    quito = incidentes[(incidentes["codigo_parroquia"] == PARROQUIA_TALLER)
                       & (incidentes["estado_coordenadas"] == "reparada")]
    cerca = mas_cercano(quito, cargar_osm("upc"), "osm_id")
    return {
        "taller_1": int(len(quito)),
        "taller_2": str(quito["delito"].value_counts().idxmax()),
        "taller_3": float(cerca["distancia_m"].mean()),
        "taller_4": str(cerca.groupby("lugar_mas_cercano").size().idxmax()),
        "taller_5": int((cerca["distancia_m"] > 1000).sum()),
    }


def revisar(ejercicio: str, respuesta) -> bool | None:
    """Revisa la respuesta de una pregunta del taller final y dice si es correcta.

    No muestra la respuesta correcta: solo ✔, ✘ o "pendiente". Los números se aceptan
    redondeados (la distancia promedio, con ±5 m); los textos, sin importar mayúsculas.

    Parámetros:
        ejercicio: "taller_1" a "taller_5" (ver ``PREGUNTAS_TALLER``).
        respuesta: su respuesta; ``None`` o ``...`` si todavía no la tiene.

    Devuelve:
        True si es correcta, False si no, None si está pendiente.

    Ejemplo:
        >>> revisar("taller_1", None)  # doctest: +SKIP
        ⏳ taller_1: pendiente. ¿Cuántos incidentes con coordenadas reparadas hay en Quito urbano?
    """
    return _revisar_con(PREGUNTAS_TALLER, _respuestas_taller, _TOLERANCIA_TALLER,
                        ejercicio, respuesta)


def _revisar_con(preguntas: dict, respuestas, tolerancias: dict, ejercicio: str,
                 respuesta) -> bool | None:
    """Lógica común de ``revisar`` (módulos 02 y 03): ✔, ✘ o pendiente, sin revelar el valor.

    ``respuestas`` es una función sin parámetros que devuelve el dict de respuestas correctas;
    solo se llama cuando la respuesta no está pendiente.
    """
    if ejercicio not in preguntas:
        raise ErrorGeoIA(f"Ejercicio '{ejercicio}' no existe. Use uno de: "
                         f"{', '.join(preguntas)}.")
    if respuesta is None or respuesta is Ellipsis:
        print(f"⏳ {ejercicio}: pendiente. {preguntas[ejercicio]}")
        return None
    esperado = respuestas()[ejercicio]
    if isinstance(esperado, str):
        correcto = _normalizar(str(respuesta)) == _normalizar(esperado)
    else:
        try:
            valor = float(respuesta)
        except (TypeError, ValueError):
            correcto = False
        else:
            correcto = abs(valor - esperado) <= tolerancias.get(ejercicio, 0.5)
    if correcto:
        print(f"✔ {ejercicio}: correcto.")
    else:
        print(f"✘ {ejercicio}: todavía no. Revise el paso anterior y vuelva a intentar.")
    return correcto


def _normalizar(texto: str) -> str:
    return gi._normalizar_texto(texto.strip())


__all__ = [
    "PREGUNTAS_TALLER",
    "revisar",
    "CARPETA_DATA_POINTS",
    "TIPOS_DE_DELITO",
    "agregar_encuesta_por_canton",
    "calcular_tasa",
    "cargar_incidentes",
    "cargar_osm",
    "cargar_poblacion_provincias",
    "cargar_subcircuitos",
    "comparar_conteos",
    "contar_cerca_de",
    "contar_por_zona",
    "disolver_por",
    "ejemplo_relaciones",
    "graficar_conteo_vs_tasa_provincias",
    "homologar_pertenencia",
    "interseccion",
    "mapa_coropletico",
    "mapa_de_calor",
    "mapa_de_grupos",
    "mapa_de_puntos",
    "mapa_incidentes",
    "mas_cercano",
    "recortar",
    "relaciones_espaciales",
    "reparar_coordenadas",
    "tabla_frecuencias",
    "tasas_por_provincia",
    "tipos_de_delito",
    "unir_por_codigo",
    "unir_por_ubicacion",
    "zona_de_influencia",
]
