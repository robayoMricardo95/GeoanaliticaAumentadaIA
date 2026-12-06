"""Módulo 07 · Estadística espacial.

¿Los delitos se agrupan de verdad o es casualidad? Escala y autocorrelación, matriz de pesos
espaciales, I de Moran, indicadores locales (LISA y Getis-Ord) y grupos de puntos con HDBSCAN.

Datos (ya vienen en el repositorio; se regeneran con scripts reutilizables, ver datos/FUENTES.md):

- datos **reales**: emergencias del ECU 911 por parroquia (datos abiertos, CC-BY;
  ``scripts/descargar_ecu911.py``), para ver cómo se comportan las pruebas con el país real;

- tasa de incidentes **simulados** por parroquia, con la población del Censo 2022 del INEC
  (``datos/publicos/INEC_Censo2022/poblacion_parroquias.csv``, ``scripts/preparar_censo.py
  --nivel parroquia``);
- dato **real**: densidad de población por sector censal de Quito urbano (módulo 06).

Regla del curso: se guarda en latitud y longitud (EPSG:4326) y se mide en metros (EPSG:32717).
"""

from __future__ import annotations

import functools
import warnings
from typing import Literal

import esda
import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from libpysal import weights
from sklearn.cluster import HDBSCAN

from geoia import DATOS_PUBLICOS, EPSG_GUARDAR, EPSG_MEDIR, SEMILLA_CURSO, ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go

#: Criterios de vecindad del curso ("alfil" solo en la malla de ejemplo).
CRITERIOS = ("reina", "torre", "knn", "distancia")
#: Colores fijos de los grupos (convención de GeoDa).
COLORES_GRUPOS = {
    "Alto-Alto": "#d7191c", "Bajo-Bajo": "#2c7bb6", "Alto-Bajo": "#fdae61",
    "Bajo-Alto": "#abd9e9", "Caliente": "#d7191c", "Fría": "#2c7bb6",
    "No significativa": "#d9d9d9",
}
_GRUPOS_LISA = {1: "Alto-Alto", 2: "Bajo-Alto", 3: "Bajo-Bajo", 4: "Alto-Bajo"}
CARPETA_CENSO = DATOS_PUBLICOS / "INEC_Censo2022"
ARCHIVO_PARROQUIAS = CARPETA_CENSO / "poblacion_parroquias.csv"
QUITO_URBANO = "170150"
_LADO_CELDA_M = 1_000


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=1)
def _poblacion_parroquias() -> pd.DataFrame:
    if not ARCHIVO_PARROQUIAS.exists():
        raise ErrorGeoIA("Falta poblacion_parroquias.csv. Viene con el repositorio; si lo borró, "
                         "vuelva a generarlo con: python scripts/preparar_censo.py --nivel parroquia")
    return pd.read_csv(ARCHIVO_PARROQUIAS, dtype={"codigo_parroquia": str})


def cargar_poblacion_parroquias() -> pd.DataFrame:
    """Carga la población del Censo 2022 (INEC) por parroquia de todo el país.

    Devuelve:
        DataFrame con ``codigo_parroquia`` (6 dígitos, texto), ``poblacion`` y ``origen``.

    Ejemplo:
        >>> int(cargar_poblacion_parroquias()["poblacion"].sum())
        16938986
    """
    return _poblacion_parroquias().copy()


def _validar_delito(tipo_delito: str | None) -> str | None:
    if tipo_delito in (None, "", "Todos"):
        return None
    if tipo_delito not in go.TIPOS_DE_DELITO:
        raise ErrorGeoIA(f"Tipo de delito '{tipo_delito}' no existe. Use uno de "
                         "go.tipos_de_delito() o None para todos.")
    return tipo_delito


@functools.lru_cache(maxsize=8)
def _tasa(tipo_delito: str | None) -> gpd.GeoDataFrame:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        limites = gi.cargar_limites("parroquias")
    poblacion = _poblacion_parroquias().set_index("codigo_parroquia")["poblacion"]
    incidentes = go.cargar_incidentes(reparados=False)
    if tipo_delito:
        incidentes = incidentes[incidentes["delito"] == tipo_delito]
    conteo = incidentes.groupby("codigo_parroquia").size()
    zonas = limites[limites["codigo_provincia"] != "20"].copy()        # sin Galápagos
    zonas["poblacion"] = zonas["codigo_parroquia"].map(poblacion)
    zonas = zonas[zonas["poblacion"].fillna(0) > 0].copy()
    zonas["poblacion"] = zonas["poblacion"].astype(int)
    zonas["incidentes"] = zonas["codigo_parroquia"].map(conteo).fillna(0).astype(int)
    zonas["tasa"] = zonas["incidentes"] / zonas["poblacion"] * 100_000
    sin_unir = poblacion[~poblacion.index.isin(limites["codigo_parroquia"])]
    columnas = ["codigo_parroquia", "nombre_visible", "canton", "provincia", "incidentes",
                "poblacion", "tasa", "geometry"]
    zonas = gpd.GeoDataFrame(zonas[columnas].reset_index(drop=True), geometry="geometry",
                             crs=limites.crs).to_crs(EPSG_GUARDAR)
    zonas.attrs = {"tipo_delito": tipo_delito or "Todos",
                   "sin_unir": {"parroquias": len(sin_unir), "poblacion": int(sin_unir.sum())}}
    return zonas


def tasa_por_parroquia(tipo_delito: str | None = None) -> gpd.GeoDataFrame:
    """Tasa de incidentes simulados por 100 000 habitantes, por parroquia de Ecuador continental.

    Cuenta los incidentes por **pertenencia** (el código de parroquia de cada uno, como en el
    módulo 02) y los divide para la población del Censo 2022. Galápagos queda fuera porque no
    tiene vecinos por contigüidad.

    Parámetros:
        tipo_delito: uno de ``go.tipos_de_delito()`` o None para todos.

    Devuelve:
        GeoDataFrame (EPSG:4326) con ``codigo_parroquia``, ``nombre_visible``, ``canton``,
        ``provincia``, ``incidentes``, ``poblacion`` y ``tasa``. ``attrs["sin_unir"]`` dice
        cuántas parroquias del censo no tienen polígono en los límites de 2012.

    Ejemplo:
        >>> len(tasa_por_parroquia())  # doctest: +SKIP
        1023
    """
    zonas = _tasa(_validar_delito(tipo_delito))
    copia = zonas.copy()
    copia.attrs = dict(zonas.attrs)
    return copia


#: Carpeta de los datos abiertos del ECU 911 (``scripts/descargar_ecu911.py``).
CARPETA_ECU911 = DATOS_PUBLICOS / "ECU911"
#: Categorías de emergencias del ECU 911 que usa el curso (datos **reales**).
CATEGORIAS_ECU911 = {
    "seguridad": "Todas las emergencias de Seguridad Ciudadana",
    "robos": "Robos, asaltos y hurtos",
    "violencia": "Violencia intrafamiliar y contra la mujer",
    "transito": "Tránsito y movilidad (accidentes y otros)",
    "sanitaria": "Gestión sanitaria (salud)",
}
FUENTE_ECU911 = ("ECU 911, Base de Emergencias (datos abiertos, CC-BY) · población INEC, "
                 "Censo 2022")


@functools.lru_cache(maxsize=2)
def _emergencias(anio: int) -> pd.DataFrame:
    ruta = CARPETA_ECU911 / f"emergencias_{anio}_parroquias.csv"
    if not ruta.exists():
        raise ErrorGeoIA(f"Falta {ruta.name}. Viene con el repositorio (2022); para otro año, "
                         f"genérelo con: python scripts/descargar_ecu911.py --anio {anio}")
    tabla = pd.read_csv(ruta, dtype={"codigo_parroquia": str})
    tabla["servicio_clave"] = tabla["servicio"].map(gi._normalizar_texto)
    tabla["subtipo_clave"] = tabla["subtipo"].map(gi._normalizar_texto)
    return tabla


def cargar_emergencias_ecu911(anio: int = 2022) -> pd.DataFrame:
    """Carga las emergencias **reales** del ECU 911 contadas por parroquia, servicio y subtipo.

    Son datos abiertos oficiales (licencia CC-BY), sin datos de personas: cada fila dice cuántas
    emergencias de un subtipo coordinó el ECU 911 en una parroquia durante el año.

    Parámetros:
        anio: año preparado con ``scripts/descargar_ecu911.py`` (en el repositorio: 2022).

    Devuelve:
        DataFrame con ``codigo_parroquia`` (6 dígitos, texto), ``servicio``, ``subtipo`` y
        ``emergencias``.

    Ejemplo:
        >>> cargar_emergencias_ecu911()["emergencias"].sum() > 3_000_000  # doctest: +SKIP
        True
    """
    return _emergencias(int(anio))[["codigo_parroquia", "servicio", "subtipo",
                                    "emergencias"]].copy()


def _filtro_categoria(tabla: pd.DataFrame, categoria: str) -> pd.Series:
    servicio, subtipo = tabla["servicio_clave"], tabla["subtipo_clave"]
    if categoria == "seguridad":
        return servicio == "SEGURIDAD CIUDADANA"
    if categoria == "robos":
        return (servicio == "SEGURIDAD CIUDADANA") & subtipo.str.contains(
            r"^(?:ROBO|ASALTO|HURTO|TENTATIVA DE ROBO)", regex=True)
    if categoria == "violencia":
        return subtipo.str.contains("VIOLENCIA INTRAFAMILIAR|VIOLENCIA CONTRA LA MUJER",
                                    regex=True)
    if categoria == "transito":
        return servicio == "TRANSITO Y MOVILIDAD"
    return servicio == "GESTION SANITARIA"


@functools.lru_cache(maxsize=12)
def _tasa_ecu911(categoria: str, anio: int) -> gpd.GeoDataFrame:
    tabla = _emergencias(anio)
    conteo = tabla[_filtro_categoria(tabla, categoria)].groupby("codigo_parroquia")[
        "emergencias"].sum()
    zonas = _tasa(None).drop(columns=["incidentes", "tasa"]).copy()
    zonas["emergencias"] = zonas["codigo_parroquia"].map(conteo).fillna(0).astype(int)
    zonas["tasa"] = zonas["emergencias"] / zonas["poblacion"] * 1_000
    sin_zona = conteo[~conteo.index.isin(zonas["codigo_parroquia"])]
    zonas.attrs = {"categoria": categoria, "anio": anio, "origen": "real",
                   "fuente": FUENTE_ECU911, "por": "1 000 habitantes",
                   "sin_zona": {"parroquias": len(sin_zona), "emergencias": int(sin_zona.sum())}}
    return zonas


def tasa_ecu911(categoria: Literal["seguridad", "robos", "violencia", "transito", "sanitaria"]
                = "robos", anio: int = 2022) -> gpd.GeoDataFrame:
    """Tasa **real** de emergencias del ECU 911 por 1 000 habitantes, por parroquia.

    Mismas parroquias y población que ``tasa_por_parroquia`` (Ecuador continental, Censo 2022),
    pero con emergencias reales. Ojo al leerla: son emergencias **coordinadas** por el ECU 911
    (alertas atendidas) en la parroquia donde se generó la alerta, no delitos denunciados.

    Parámetros:
        categoria: "seguridad", "robos", "violencia", "transito" o "sanitaria" (ver
            ``CATEGORIAS_ECU911``).
        anio: por defecto 2022.

    Devuelve:
        GeoDataFrame con ``emergencias``, ``poblacion`` y ``tasa`` (por 1 000 habitantes).
        ``attrs["origen"] == "real"`` y ``attrs["fuente"]``.

    Ejemplo:
        >>> moran_global(tasa_ecu911("robos"), "tasa")  # doctest: +SKIP
    """
    if categoria not in CATEGORIAS_ECU911:
        raise ErrorGeoIA(f"Categoría '{categoria}' no válida. Use: {', '.join(CATEGORIAS_ECU911)}.")
    zonas = _tasa_ecu911(categoria, int(anio))
    copia = zonas.copy()
    copia.attrs = dict(zonas.attrs)
    return copia


def comparar_simulado_real(categoria: str = "robos", anio: int = 2022,
                           criterio: str = "reina") -> pd.DataFrame:
    """Compara el I de Moran de los incidentes simulados con el de las emergencias reales.

    Ejemplo:
        >>> comparar_simulado_real("robos")  # doctest: +SKIP
    """
    real = moran_global(tasa_ecu911(categoria, anio), "tasa", criterio)
    simulado = moran_global(criterio=criterio, tipo_delito=_SIMULADO_EQUIVALENTE.get(categoria))
    return pd.DataFrame([
        {"datos": "simulados (curso)", "variable": _SIMULADO_EQUIVALENTE.get(categoria) or "todos",
         "I": simulado["I"], "p_valor": simulado["p_valor"]},
        {"datos": f"reales (ECU 911, {anio})", "variable": CATEGORIAS_ECU911[categoria],
         "I": real["I"], "p_valor": real["p_valor"]},
    ])


_SIMULADO_EQUIVALENTE = {"robos": "ROBO A PERSONAS"}


def densidad_quito(nivel: Literal["sector", "zona"] = "sector") -> gpd.GeoDataFrame:
    """Densidad de población (personas por km²) de Quito urbano: un dato **real** del INEC.

    Parámetros:
        nivel: "sector" (4 758 sectores censales) o "zona" (504 zonas censales).

    Devuelve:
        GeoDataFrame (EPSG:4326) con el código, ``poblacion``, ``area_km2`` y ``densidad``.

    Ejemplo:
        >>> len(densidad_quito("zona"))  # doctest: +SKIP
        504
    """
    from geoia import accesibilidad as ga6

    if nivel not in ("sector", "zona"):
        raise ErrorGeoIA("Nivel no válido. Use 'sector' o 'zona'.")
    sectores = ga6.cargar_poblacion_sectores()
    if nivel == "zona":
        sectores = sectores.dissolve(by="codigo_zona", aggfunc={"poblacion": "sum"}).reset_index()
        clave = "codigo_zona"
    else:
        clave = "codigo_sector"
    area = sectores.to_crs(EPSG_MEDIR).area / 1e6
    zonas = sectores[[clave, "poblacion", "geometry"]].copy()
    zonas["area_km2"] = area.round(4)
    zonas = zonas[zonas["area_km2"] > 0].reset_index(drop=True)
    zonas["densidad"] = zonas["poblacion"] / zonas["area_km2"]
    return gpd.GeoDataFrame(zonas, geometry="geometry", crs=EPSG_GUARDAR)


def malla_ejemplo(patron: Literal["agrupado", "ajedrez", "azar"] = "agrupado",
                  lado: int = 10) -> gpd.GeoDataFrame:
    """Malla de celdas cuadradas de 1 km con un patrón simulado (no es un lugar real).

    - **agrupado**: los valores altos juntos (autocorrelación positiva);
    - **ajedrez**: alto y bajo alternados (negativa);
    - **azar**: sin relación con los vecinos (cercana a cero).

    Parámetros:
        patron: "agrupado", "ajedrez" o "azar".
        lado: celdas por lado (2 a 50).

    Devuelve:
        GeoDataFrame en EPSG:32717 (metros) con ``fila``, ``columna`` y ``valor``.

    Ejemplo:
        >>> len(malla_ejemplo("ajedrez", 3))
        9
    """
    if patron not in ("agrupado", "ajedrez", "azar"):
        raise ErrorGeoIA("Patrón no válido. Use 'agrupado', 'ajedrez' o 'azar'.")
    if not 2 <= int(lado) <= 50:
        raise ErrorGeoIA("El lado de la malla debe estar entre 2 y 50 celdas.")
    rng = np.random.default_rng(SEMILLA_CURSO)
    filas, columnas = np.divmod(np.arange(lado * lado), lado)
    if patron == "agrupado":
        valor = filas + columnas + rng.normal(0, lado / 10, len(filas))
    elif patron == "ajedrez":
        valor = ((filas + columnas) % 2).astype(float)
    else:
        valor = rng.normal(0, 1, len(filas))
    x0, y0, d = 780_000, 9_970_000, _LADO_CELDA_M          # cerca de Quito, en metros
    celdas = shapely.box(x0 + columnas * d, y0 + filas * d, x0 + (columnas + 1) * d,
                         y0 + (filas + 1) * d)
    return gpd.GeoDataFrame({"fila": filas, "columna": columnas, "valor": valor},
                            geometry=celdas, crs=EPSG_MEDIR)


# ---------------------------------------------------------------------------
# Pesos espaciales (7.2)
# ---------------------------------------------------------------------------


def _en_metros(zonas: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    zonas = zonas.reset_index(drop=True)
    return zonas if zonas.crs and zonas.crs.to_epsg() == EPSG_MEDIR else zonas.to_crs(EPSG_MEDIR)


def _codigo(zonas: gpd.GeoDataFrame, i: int) -> str:
    for columna in ("codigo_parroquia", "codigo_zona", "codigo_sector"):
        if columna in zonas:
            nombre = f" ({zonas['nombre_visible'].iloc[i]})" if "nombre_visible" in zonas else ""
            return f"{zonas[columna].iloc[i]}{nombre}"
    return str(i)


def _construir_pesos(zonas_m, criterio, k, metros, tolerancia_m) -> weights.W:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if criterio == "reina":
            if tolerancia_m and tolerancia_m > 0:
                return weights.fuzzy_contiguity(zonas_m, buffering=True, buffer=tolerancia_m,
                                                silence_warnings=True)
            return weights.Queen.from_dataframe(zonas_m, use_index=False, silence_warnings=True)
        if criterio == "torre":
            return weights.Rook.from_dataframe(zonas_m, use_index=False, silence_warnings=True)
        if criterio == "alfil":
            reina = weights.Queen.from_dataframe(zonas_m, use_index=False, silence_warnings=True)
            torre = weights.Rook.from_dataframe(zonas_m, use_index=False, silence_warnings=True)
            vecinos = {i: sorted(set(reina.neighbors[i]) - set(torre.neighbors[i]))
                       for i in reina.neighbors}
            return weights.W(vecinos, silence_warnings=True)
        if criterio == "knn":
            return weights.KNN.from_dataframe(zonas_m, k=int(k), silence_warnings=True)
        return weights.DistanceBand.from_dataframe(zonas_m, threshold=float(metros), binary=True,
                                                   silence_warnings=True)


def pesos_espaciales(zonas: gpd.GeoDataFrame,
                     criterio: Literal["reina", "torre", "alfil", "knn", "distancia"] = "reina",
                     k: int = 5, metros: float = 10_000, tolerancia_m: float = 10,
                     ) -> tuple[weights.W, dict]:
    """Arma la matriz de pesos: quién es vecino de quién.

    - **torre**: comparten un lado; **alfil**: solo una esquina (para la malla de ejemplo);
      **reina**: un lado o una esquina;
    - **knn**: los ``k`` centros más cercanos; **distancia**: los centros a menos de ``metros``.

    La reina usa por defecto una **tolerancia** de 10 m: los límites del INEC 2012 tienen rendijas
    que dejan a Cuenca urbana y Huaquillas sin vecinos. Con ``tolerancia_m=0`` es estricta. Los
    pesos se estandarizan por filas (cada vecino pesa 1 / número de vecinos).

    Parámetros:
        zonas: GeoDataFrame de polígonos.
        criterio: "reina", "torre", "alfil", "knn" o "distancia".
        k: vecinos para "knn" (1 a 30).
        metros: radio para "distancia" (en metros, EPSG:32717).
        tolerancia_m: tolerancia de la reina en metros (0 = estricta).

    Devuelve:
        ``(W, resumen)``: la matriz de libpysal y un diccionario con ``criterio``, ``zonas``,
        ``vecinos_media``, ``vecinos_min``, ``vecinos_max``, ``pct_no_nulos`` e ``islas``.

    Ejemplo:
        >>> w, resumen = pesos_espaciales(malla_ejemplo(lado=3), "torre")
        >>> resumen["vecinos_max"]
        4
    """
    if criterio not in (*CRITERIOS, "alfil"):
        raise ErrorGeoIA(f"Criterio '{criterio}' no válido. Use: {', '.join(CRITERIOS)} (y "
                         "'alfil' solo en la malla de ejemplo).")
    if criterio == "knn" and not 1 <= int(k) <= 30:
        raise ErrorGeoIA("k debe estar entre 1 y 30.")
    if criterio == "distancia" and not 100 <= float(metros) <= 500_000:
        raise ErrorGeoIA("La distancia debe estar entre 100 y 500 000 metros.")
    zonas_m = _en_metros(zonas)
    w = _construir_pesos(zonas_m, criterio, k, metros, tolerancia_m)
    cardinalidades = np.array([w.cardinalities[i] for i in w.id_order])
    w.transform = "r"
    parametro = {"reina": f"tolerancia {tolerancia_m} m", "knn": f"k = {k}",
                 "distancia": f"{metros:,.0f} m".replace(",", " ")}.get(criterio, "")
    resumen = {
        "criterio": criterio, "parametro": parametro, "zonas": w.n,
        "vecinos_media": round(float(cardinalidades.mean()), 2),
        "vecinos_min": int(cardinalidades.min()), "vecinos_max": int(cardinalidades.max()),
        "pct_no_nulos": round(float(w.pct_nonzero), 3),
        "islas": [_codigo(zonas_m, i) for i in w.islands],
    }
    return w, resumen


def comparar_criterios(zonas: gpd.GeoDataFrame, k: int = 5, metros: float = 10_000
                       ) -> pd.DataFrame:
    """Compara los criterios de vecindad sobre las mismas zonas: vecinos, islas y % no nulos.

    Ejemplo:
        >>> comparar_criterios(malla_ejemplo(lado=3))["criterio"].tolist()
        ['torre', 'reina estricta', 'reina', 'knn', 'distancia']
    """
    filas = []
    for nombre, criterio, tolerancia in (("torre", "torre", 10), ("reina estricta", "reina", 0),
                                         ("reina", "reina", 10), ("knn", "knn", 10),
                                         ("distancia", "distancia", 10)):
        _, resumen = pesos_espaciales(zonas, criterio, k, metros, tolerancia)
        filas.append({**resumen, "criterio": nombre, "islas": len(resumen["islas"]),
                      "ejemplo_islas": ", ".join(resumen["islas"][:3])})
    return pd.DataFrame(filas)[["criterio", "parametro", "vecinos_media", "vecinos_min",
                                "vecinos_max", "pct_no_nulos", "islas", "ejemplo_islas"]]


# ---------------------------------------------------------------------------
# Autocorrelación global (7.3)
# ---------------------------------------------------------------------------


def _zonas_y_variable(zonas, variable, tipo_delito):
    if isinstance(zonas, str):
        if zonas != "parroquias":
            raise ErrorGeoIA("Zonas no válidas. Use 'parroquias' o un GeoDataFrame.")
        zonas = tasa_por_parroquia(tipo_delito)
    if variable not in zonas:
        raise ErrorGeoIA(f"La variable '{variable}' no está en las zonas. Columnas: "
                         f"{', '.join(c for c in zonas.columns if c != 'geometry')}.")
    return zonas


def _sin_islas(zonas, criterio, k, metros, tolerancia_m):
    """Quita las zonas sin vecinos y arma la matriz de las que quedan."""
    w, resumen = pesos_espaciales(zonas, criterio, k, metros, tolerancia_m)
    if w.islands:
        zonas = zonas.drop(index=zonas.index[list(w.islands)]).reset_index(drop=True)
        w, _ = pesos_espaciales(zonas, criterio, k, metros, tolerancia_m)
    else:
        zonas = zonas.reset_index(drop=True)
    return zonas, w, resumen["islas"]


def _coma(numero: float, decimales: int = 3) -> str:
    """0.176 -> '0,176' (decimales con coma, como en la clase)."""
    return f"{numero:.{decimales}f}".replace(".", ",")


def _interpretar(I, esperado, p, variable):
    if p < 0.05 and I > esperado:
        fuerza = "fuerte" if I >= 0.5 else "moderado" if I >= 0.2 else "débil"
        return (f"I de Moran = {_coma(I)}, significativo (p = {_coma(p)}): hay agrupamiento "
                f"{fuerza}. Las zonas vecinas tienden a parecerse en {variable}.")
    if I < esperado and p < 0.05:
        return (f"I de Moran = {_coma(I)}, negativo y significativo: patrón de tablero de "
                "ajedrez; las zonas vecinas tienden a ser distintas.")
    return (f"I de Moran = {_coma(I)}, no significativo (p = {_coma(p)}): no hay evidencia de "
            f"agrupamiento en {variable}; el patrón podría ser casualidad.")


def _moran(zonas, variable, criterio, permutaciones, k, metros, tolerancia_m, tipo_delito):
    zonas = _zonas_y_variable(zonas, variable, tipo_delito)
    zonas, w, islas = _sin_islas(zonas, criterio, k, metros, tolerancia_m)
    y = zonas[variable].to_numpy(dtype=float)
    if np.allclose(y, y[0]):
        raise ErrorGeoIA(f"La variable '{variable}' tiene el mismo valor en todas las zonas: "
                         "Moran no es informativo.")
    np.random.seed(SEMILLA_CURSO)
    m = esda.Moran(y, w, permutations=int(permutaciones))
    p_agrupamiento = float((np.sum(m.sim >= m.I) + 1) / (int(permutaciones) + 1))
    p_dispersion = float((np.sum(m.sim <= m.I) + 1) / (int(permutaciones) + 1))
    p = p_agrupamiento if m.I >= m.EI else p_dispersion
    interpretacion = _interpretar(float(m.I), float(m.EI), p, variable)
    con_valor = int((y != 0).sum())
    if con_valor < max(30, 0.05 * len(y)):           # casi todo en cero: Moran no informa
        interpretacion = (f"Pocos datos: solo {con_valor} de {len(y)} zonas tienen un valor "
                          "distinto de cero, así que el resultado no es confiable. "
                          + interpretacion)
    return {
        "variable": variable, "criterio": criterio, "I": round(float(m.I), 4),
        "esperado": round(float(m.EI), 4), "p_valor": round(p, 4),
        "permutaciones": int(permutaciones), "zonas": int(w.n), "islas_excluidas": islas,
        "interpretacion": interpretacion, "zonas_con_valor": con_valor,
    }, zonas, w


@functools.lru_cache(maxsize=32)
def _moran_parroquias(tipo_delito, variable, criterio, permutaciones, k, metros, tolerancia_m):
    return _moran("parroquias", variable, criterio, permutaciones, k, metros, tolerancia_m,
                  tipo_delito)[0]


def moran_global(zonas="parroquias", variable: str = "tasa", criterio: str = "reina",
                 permutaciones: int = 999, tipo_delito: str | None = None, k: int = 5,
                 metros: float = 10_000, tolerancia_m: float = 10) -> dict:
    """I de Moran global: ¿las zonas vecinas se parecen más de lo que daría el azar?

    La prueba es por **permutaciones** (se reordenan los valores al azar muchas veces) y de
    **una cola**: el p-valor mide qué tan raro es un agrupamiento así por casualidad. Las islas
    (zonas sin vecinos) se excluyen.

    Parámetros:
        zonas: "parroquias" (tasa por parroquia, con ``tipo_delito``) o un GeoDataFrame.
        variable: columna a analizar ("tasa", "incidentes", "densidad", "valor"…).
        criterio: "reina", "torre", "knn" o "distancia" (ver ``pesos_espaciales``).
        permutaciones: 99 a 99 999 (por defecto 999).
        tipo_delito: solo con ``zonas="parroquias"``.

    Devuelve:
        Diccionario con ``I``, ``esperado``, ``p_valor``, ``permutaciones``, ``zonas``,
        ``islas_excluidas`` e ``interpretacion`` (en español).

    Ejemplo:
        >>> moran_global(malla_ejemplo("ajedrez"), "valor", "torre")["I"] < 0
        True
    """
    if not 99 <= int(permutaciones) <= 99_999:
        raise ErrorGeoIA("Las permutaciones deben estar entre 99 y 99 999.")
    if isinstance(zonas, str) and zonas == "parroquias":
        return dict(_moran_parroquias(_validar_delito(tipo_delito), variable, criterio,
                                      int(permutaciones), k, metros, tolerancia_m))
    return _moran(zonas, variable, criterio, permutaciones, k, metros, tolerancia_m,
                  tipo_delito)[0]


def diagrama_moran(zonas="parroquias", variable: str = "tasa", criterio: str = "reina",
                   tipo_delito: str | None = None, tolerancia_m: float = 10):
    """Diagrama de dispersión de Moran: cada zona frente al promedio de sus vecinos.

    El eje horizontal es el valor estandarizado de cada zona; el vertical, el promedio
    estandarizado de sus vecinos (rezago espacial). La pendiente de la recta es I.

    Devuelve:
        Figura de matplotlib.

    Ejemplo:
        >>> figura = diagrama_moran(malla_ejemplo(), "valor", "reina")
    """
    resultado, zonas, w = _moran(zonas, variable, criterio, 99, 5, 10_000, tolerancia_m,
                                 _validar_delito(tipo_delito))
    y = zonas[variable].to_numpy(dtype=float)
    z = (y - y.mean()) / y.std()
    rezago = weights.lag_spatial(w, z)
    figura, eje = plt.subplots(figsize=(6.5, 5.5))
    eje.scatter(z, rezago, s=12, alpha=0.6, color="#2c5d8a", edgecolor="none")
    eje.axhline(0, color="#888", lw=0.8)
    eje.axvline(0, color="#888", lw=0.8)
    xs = np.linspace(z.min(), z.max(), 50)
    eje.plot(xs, resultado["I"] * xs, color="#c0392b", lw=2, label=f"pendiente = I = {_coma(resultado['I'])}")
    for x, yy, texto in ((0.97, 0.97, "Alto-Alto"), (0.03, 0.03, "Bajo-Bajo"),
                         (0.97, 0.03, "Alto-Bajo"), (0.03, 0.97, "Bajo-Alto")):
        eje.text(x, yy, texto, transform=eje.transAxes, ha="right" if x > 0.5 else "left",
                 va="top" if yy > 0.5 else "bottom", color="#5f6b76", fontsize=10)
    eje.set_xlabel(f"{variable} de la zona (estandarizada)")
    eje.set_ylabel("Promedio de los vecinos (estandarizado)")
    eje.set_title(f"Diagrama de Moran · {criterio}")
    eje.legend(loc="upper center")
    figura.tight_layout()
    plt.close(figura)
    return figura


# ---------------------------------------------------------------------------
# Indicadores locales (7.4)
# ---------------------------------------------------------------------------


def _local(zonas, variable, criterio, permutaciones, nivel, corregir, metodo, tipo_delito,
           tolerancia_m):
    if not 0 < float(nivel) < 0.5:
        raise ErrorGeoIA("El nivel de significancia debe estar entre 0 y 0,5 (por ejemplo 0.05).")
    if not 99 <= int(permutaciones) <= 99_999:
        raise ErrorGeoIA("Las permutaciones deben estar entre 99 y 99 999.")
    zonas = _zonas_y_variable(zonas, variable, tipo_delito)
    zonas, w, islas = _sin_islas(zonas, criterio, 5, 10_000, tolerancia_m)
    y = zonas[variable].to_numpy(dtype=float)
    if metodo == "lisa":
        calculo = esda.Moran_Local(y, w, permutations=int(permutaciones), seed=SEMILLA_CURSO,
                                   n_jobs=1)
        cuadrante = pd.Series(calculo.q).map(_GRUPOS_LISA).to_numpy()
    else:
        w.transform = "b"                     # Gi* parte de pesos binarios (0/1)
        calculo = esda.G_Local(y, w, star=True, permutations=int(permutaciones),
                               seed=SEMILLA_CURSO, n_jobs=1)
        cuadrante = np.where(calculo.Zs > 0, "Caliente", "Fría")
    p = np.asarray(calculo.p_sim, dtype=float)
    umbral_fdr = esda.fdr(p, float(nivel))
    significativa = p <= umbral_fdr if corregir else p < float(nivel)
    resultado = zonas.copy()
    resultado["grupo"] = np.where(significativa, cuadrante, "No significativa")
    resultado["p_valor"] = p.round(4)
    resultado["significativa_fdr"] = p <= umbral_fdr
    conteo = resultado["grupo"].value_counts().to_dict()
    resultado.attrs = {"metodo": metodo, "variable": variable, "criterio": criterio,
                       "nivel": float(nivel), "corregido": bool(corregir),
                       "permutaciones": int(permutaciones), "conteo": conteo,
                       "islas_excluidas": islas,
                       "significativas_sin_corregir": int((p < float(nivel)).sum()),
                       "significativas_fdr": int((p <= umbral_fdr).sum())}
    return resultado


@functools.lru_cache(maxsize=16)
def _local_parroquias(tipo_delito, variable, criterio, permutaciones, nivel, corregir, metodo,
                      tolerancia_m):
    return _local("parroquias", variable, criterio, permutaciones, nivel, corregir, metodo,
                  tipo_delito, tolerancia_m)


def _local_publico(zonas, variable, criterio, permutaciones, nivel, corregir, metodo,
                   tipo_delito, tolerancia_m):
    if isinstance(zonas, str) and zonas == "parroquias":
        guardado = _local_parroquias(_validar_delito(tipo_delito), variable, criterio,
                                     int(permutaciones), float(nivel), bool(corregir), metodo,
                                     tolerancia_m)
        copia = guardado.copy()
        copia.attrs = dict(guardado.attrs)
        return copia
    return _local(zonas, variable, criterio, permutaciones, nivel, corregir, metodo,
                  _validar_delito(tipo_delito), tolerancia_m)


def lisa(zonas="parroquias", variable: str = "tasa", criterio: str = "reina",
         permutaciones: int = 9_999, nivel: float = 0.05, corregir: bool = False,
         tipo_delito: str | None = None, tolerancia_m: float = 10) -> gpd.GeoDataFrame:
    """LISA (Moran local): **dónde** están las zonas calientes, frías y atípicas.

    Cada zona cae en Alto-Alto (caliente), Bajo-Bajo (fría), Alto-Bajo o Bajo-Alto (atípicas) o
    "No significativa". Como se hace una prueba por zona, con ``corregir=True`` se usa la **tasa
    de falsos descubrimientos**. Por eso se usan 9 999 permutaciones: con 999, el p más chico
    posible es 0,001 y la corrección no deja ninguna zona.

    Parámetros:
        zonas, variable, criterio, tipo_delito: como en ``moran_global``.
        permutaciones: por defecto 9 999.
        nivel: nivel de significancia (por defecto 0,05).
        corregir: True para la corrección por falsos descubrimientos.

    Devuelve:
        GeoDataFrame con ``grupo``, ``p_valor`` y ``significativa_fdr``; ``attrs["conteo"]``
        tiene cuántas zonas hay en cada grupo.

    Ejemplo:
        >>> lisa("parroquias").attrs["conteo"]  # doctest: +SKIP
    """
    return _local_publico(zonas, variable, criterio, permutaciones, nivel, corregir, "lisa",
                          tipo_delito, tolerancia_m)


def getis_ord(zonas="parroquias", variable: str = "tasa", criterio: str = "reina",
              permutaciones: int = 9_999, nivel: float = 0.05, corregir: bool = False,
              tipo_delito: str | None = None, tolerancia_m: float = 10) -> gpd.GeoDataFrame:
    """Getis-Ord Gi*: zonas **calientes** y **frías** (no marca atípicos).

    Mismos parámetros y devolución que ``lisa``, con grupos "Caliente", "Fría" y
    "No significativa".

    Ejemplo:
        >>> getis_ord("parroquias").attrs["conteo"]  # doctest: +SKIP
    """
    return _local_publico(zonas, variable, criterio, permutaciones, nivel, corregir, "getis",
                          tipo_delito, tolerancia_m)


def mapa_local(resultado: gpd.GeoDataFrame) -> folium.Map:
    """Mapa de LISA o Getis-Ord con los colores fijos del curso y leyenda.

    Ejemplo:
        >>> mapa_local(lisa("parroquias"))  # doctest: +SKIP
    """
    if "grupo" not in resultado:
        raise ErrorGeoIA("Pase el resultado de ge.lisa(...) o ge.getis_ord(...).")
    orden = ([*_GRUPOS_LISA.values(), "No significativa"] if resultado.attrs.get("metodo") == "lisa"
             else ["Caliente", "Fría", "No significativa"])
    orden = [g for g in orden if g in set(resultado["grupo"])]
    columnas = [c for c in ("codigo_parroquia", "nombre_visible", "canton", "codigo_zona",
                            "codigo_sector", "grupo", "p_valor") if c in resultado]
    columnas += [resultado.attrs.get("variable", "tasa")]
    datos = resultado[[*dict.fromkeys(columnas), "geometry"]].copy()
    mapa = datos.explore(column="grupo", categorical=True, categories=orden,
                         cmap=[COLORES_GRUPOS[g] for g in orden], tiles="OpenStreetMap",
                         style_kwds={"weight": 0.3, "color": "#666", "fillOpacity": 0.75},
                         legend_kwds={"caption": "Grupo"}, tooltip=columnas)
    return mapa


# ---------------------------------------------------------------------------
# Grupos de puntos con HDBSCAN (7.5)
# ---------------------------------------------------------------------------


def incidentes_quito(tipo_delito: str | None = None) -> gpd.GeoDataFrame:
    """Incidentes simulados de Quito urbano (parroquia 170150) con coordenadas válidas.

    Se excluyen los que quedaron "sin reparar" (y cualquier punto imputado): HDBSCAN los vería
    como un grupo falso.

    Ejemplo:
        >>> len(incidentes_quito())  # doctest: +SKIP
        29451
    """
    tipo_delito = _validar_delito(tipo_delito)
    puntos = go.cargar_incidentes()
    puntos = puntos[(puntos["codigo_parroquia"] == QUITO_URBANO)
                    & puntos["estado_coordenadas"].isin(["reparada", "original"])
                    & ~puntos.geometry.is_empty & puntos.geometry.notna()]
    if tipo_delito:
        puntos = puntos[puntos["delito"] == tipo_delito]
    excluidos = int(((go.cargar_incidentes()["codigo_parroquia"] == QUITO_URBANO)).sum()
                    - len(puntos)) if not tipo_delito else None
    puntos = puntos[["id_incidente", "fecha", "hora", "delito", "geometry"]].reset_index(drop=True)
    puntos.attrs = {"excluidos": excluidos}
    return puntos


@functools.lru_cache(maxsize=16)
def _clusters(tipo_delito, tamano_minimo):
    puntos = incidentes_quito(tipo_delito)
    if len(puntos) < tamano_minimo:
        raise ErrorGeoIA(f"Hay {len(puntos)} incidentes; el tamaño mínimo ({tamano_minimo}) es "
                         "mayor. Baje el tamaño mínimo o elija otro tipo de delito.")
    metros = puntos.to_crs(EPSG_MEDIR)
    xy = np.column_stack([metros.geometry.x, metros.geometry.y])
    etiquetas = HDBSCAN(min_cluster_size=int(tamano_minimo), copy=True).fit_predict(xy)
    puntos = puntos.copy()
    puntos["grupo"] = etiquetas
    return puntos


def clusters_puntos(tipo_delito: str | None = None, tamano_minimo: int = 100) -> gpd.GeoDataFrame:
    """Busca grupos densos de incidentes en Quito urbano con HDBSCAN.

    HDBSCAN decide cuántos grupos hay, acepta formas irregulares y deja fuera el **ruido**
    (grupo -1). Trabaja en metros (EPSG:32717). Ojo: **un grupo no es una prueba**; HDBSCAN
    siempre encuentra algo. Para decir que un patrón es real se usan Moran y LISA.

    Parámetros:
        tipo_delito: uno de ``go.tipos_de_delito()`` o None para todos.
        tamano_minimo: cuántos incidentes hacen un grupo (2 a 500; por defecto 100).

    Devuelve:
        GeoDataFrame de puntos (EPSG:4326) con ``grupo``; ``attrs`` con ``grupos``, ``ruido``,
        ``excluidos`` y ``tamano_minimo``.

    Ejemplo:
        >>> clusters_puntos(tamano_minimo=100).attrs["grupos"]  # doctest: +SKIP
        38
    """
    if not 2 <= int(tamano_minimo) <= 500:
        raise ErrorGeoIA("El tamaño mínimo debe estar entre 2 y 500 incidentes.")
    guardado = _clusters(_validar_delito(tipo_delito), int(tamano_minimo))
    resultado = guardado.copy()
    resultado.attrs = {"grupos": int(guardado["grupo"].max() + 1),
                       "ruido": int((guardado["grupo"] == -1).sum()),
                       "puntos": len(guardado), "tamano_minimo": int(tamano_minimo),
                       "excluidos": incidentes_quito(tipo_delito).attrs["excluidos"],
                       "tipo_delito": tipo_delito or "Todos"}
    return resultado


def resumen_clusters(resultado: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Un polígono por grupo (envolvente convexa) con su número de puntos, del más grande al menor.

    Ejemplo:
        >>> resumen_clusters(clusters_puntos()).head()  # doctest: +SKIP
    """
    grupos = resultado[resultado["grupo"] >= 0]
    if grupos.empty:
        return gpd.GeoDataFrame({"grupo": [], "puntos": []}, geometry=[], crs=EPSG_GUARDAR)
    tabla = grupos.dissolve(by="grupo", aggfunc={"id_incidente": "count"}).reset_index()
    tabla = tabla.rename(columns={"id_incidente": "puntos"})
    tabla["geometry"] = tabla.geometry.convex_hull
    return tabla.sort_values("puntos", ascending=False).reset_index(drop=True)


def mapa_clusters(resultado: gpd.GeoDataFrame) -> folium.Map:
    """Mapa de los grupos de HDBSCAN: envolventes coloreadas y una muestra del ruido en gris.

    Ejemplo:
        >>> mapa_clusters(clusters_puntos())  # doctest: +SKIP
    """
    resumen = resumen_clusters(resultado)
    ruido = resultado[resultado["grupo"] == -1]
    ruido = ruido.sample(min(len(ruido), 3_000), random_state=SEMILLA_CURSO)
    mapa = ruido.explore(color="#9e9e9e", marker_kwds={"radius": 1.5}, tiles="OpenStreetMap",
                         name="Ruido (muestra)", tooltip=False,
                         style_kwds={"fillOpacity": 0.4, "weight": 0})
    if not resumen.empty:
        resumen.explore(m=mapa, column="puntos", cmap="plasma", name="Grupos",
                        style_kwds={"fillOpacity": 0.45, "weight": 1},
                        legend_kwds={"caption": "Incidentes por grupo"},
                        tooltip=["grupo", "puntos"])
    folium.LayerControl().add_to(mapa)
    return mapa


# ---------------------------------------------------------------------------
# Taller
# ---------------------------------------------------------------------------

#: Preguntas del taller (con revisión ✔/✘/pendiente, sin revelar el valor).
PREGUNTAS_TALLER = {
    "taller_1": "¿Cuál es el I de Moran de la tasa de ROBO A PERSONAS por parroquia (reina)?",
    "taller_2": "¿Cuántas parroquias son Alto-Alto en LISA de la tasa de todos los incidentes "
                "(reina, sin corregir)?",
    "taller_3": "¿Cuántas islas tienen las parroquias con la reina estricta (tolerancia 0)?",
    "taller_4": "¿Cuántos grupos encuentra HDBSCAN en Quito urbano con tamaño mínimo 50?",
    "taller_5": "Datos reales: ¿cuál es el I de Moran de la tasa de emergencias por violencia "
                "intrafamiliar y contra la mujer del ECU 911 en 2022 (reina)?",
}
_TOLERANCIA_TALLER = {"taller_1": 0.01, "taller_2": 0, "taller_3": 0, "taller_4": 0,
                      "taller_5": 0.01}


@functools.lru_cache(maxsize=1)
def _respuestas_taller() -> dict:
    _, resumen = pesos_espaciales(tasa_por_parroquia(), "reina", tolerancia_m=0)
    return {
        "taller_1": moran_global(tipo_delito="ROBO A PERSONAS")["I"],
        "taller_2": lisa().attrs["conteo"].get("Alto-Alto", 0),
        "taller_3": len(resumen["islas"]),
        "taller_4": clusters_puntos(tamano_minimo=50).attrs["grupos"],
        "taller_5": moran_global(tasa_ecu911("violencia"), "tasa")["I"],
    }


def revisar(ejercicio: str, respuesta) -> bool | None:
    """Revisa una respuesta del taller: ✔, ✘ o "pendiente", sin revelar el valor.

    Ejemplo:
        >>> revisar("taller_1", None)  # doctest: +SKIP
    """
    return go._revisar_con(PREGUNTAS_TALLER, _respuestas_taller, _TOLERANCIA_TALLER,
                           ejercicio, respuesta)


__all__ = [
    "CATEGORIAS_ECU911", "COLORES_GRUPOS", "CRITERIOS", "PREGUNTAS_TALLER",
    "cargar_emergencias_ecu911", "cargar_poblacion_parroquias", "comparar_simulado_real",
    "tasa_ecu911",
    "clusters_puntos", "comparar_criterios", "densidad_quito", "diagrama_moran", "getis_ord",
    "incidentes_quito", "lisa", "malla_ejemplo", "mapa_clusters", "mapa_local", "moran_global",
    "pesos_espaciales", "resumen_clusters", "revisar", "tasa_por_parroquia",
]
