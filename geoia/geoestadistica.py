"""Módulo 08 · Geoestadística y machine learning espacial.

¿Cuánto vale algo donde no se midió, y qué modelo lo estima mejor? Tendencia y
estacionariedad, variograma, kriging con su mapa de incertidumbre, validación cruzada y regresión
kriging; después, el espacio como variables (9.1) y random forest, XGBoost y procesos
gaussianos (9.2), comparados con el kriging.

Datos **reales** (vienen en el repositorio; se regeneran con scripts reutilizables, ver
datos/FUENTES.md):

- normales climatológicas 1981–2010 de las estaciones del **INAMHI** (lluvia y temperatura;
  ``scripts/descargar_inamhi.py``);
- altura del terreno en una malla de 10 km de Ecuador continental (SRTM;
  ``scripts/descargar_elevacion.py``);
- lluvia de un **modelo** global en las estaciones (NASA POWER; ``scripts/descargar_nasa_power.py``);
- lluvia **satelital** en las estaciones de Quito (CHIRPS; ``scripts/descargar_chirps.py``).

Regla del curso: se guarda en latitud y longitud (EPSG:4326) y se mide en metros (EPSG:32717).
Se predice sobre puntos, nunca sobre un raster.
"""

from __future__ import annotations

import functools
import warnings
from typing import Literal

import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import skgstat as skg
from pykrige.ok import OrdinaryKriging
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

from geoia import DATOS_PUBLICOS, EPSG_GUARDAR, EPSG_MEDIR, SEMILLA_CURSO, ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go

#: Variables del módulo: archivo de la normal, unidad y nombre en la clase.
VARIABLES = {
    "lluvia": ("normal_lluvia_1981_2010.csv", "mm", "lluvia anual"),
    "temperatura": ("normal_temperatura_1981_2010.csv", "°C", "temperatura media anual"),
}
#: Modelos de variograma (nombre del curso → nombre en scikit-gstat y pykrige).
MODELOS = {"esferico": "spherical", "exponencial": "exponential", "gaussiano": "gaussian"}
#: Zonas: todo el país o Quito (cantón 1701 con 15 km alrededor).
ZONAS = ("pais", "quito")

CARPETA_INAMHI = DATOS_PUBLICOS / "INAMHI"
ARCHIVO_MALLA = DATOS_PUBLICOS / "Elevacion" / "malla_ecuador_10km.csv"
ARCHIVO_NASA = DATOS_PUBLICOS / "NASA_POWER" / "lluvia_estaciones_1981_2010.csv"
ARCHIVO_CHIRPS = DATOS_PUBLICOS / "CHIRPS" / "lluvia_estaciones_1701_1981_2010.csv"
CANTON_QUITO = "1701"
MARGEN_QUITO_M = 15_000
PASO_MALLA_QUITO_M = 2_000
MINIMO_ESTACIONES = 50
LEJOS_KM = 50
#: Escuela Politécnica Nacional, el punto de ejemplo del insumo.
EPN = (-0.2105, -78.4889)
_CLASES_POR_DEFECTO = {("lluvia", "pais"): 15, ("temperatura", "pais"): 10}
_COLORES = {"lluvia": "YlGnBu", "temperatura": "RdYlBu_r", "incertidumbre": "Reds"}


# ---------------------------------------------------------------------------
# Validaciones y ayudas
# ---------------------------------------------------------------------------


def _validar(variable: str | None = None, modelo: str | None = None,
             zona: str | None = None) -> None:
    if variable is not None and variable not in VARIABLES:
        raise ErrorGeoIA(f"Variable '{variable}' no válida. Use una de: {', '.join(VARIABLES)}.")
    if modelo is not None and modelo not in MODELOS:
        raise ErrorGeoIA(f"Modelo '{modelo}' no válido. Use uno de: {', '.join(MODELOS)}.")
    if zona is not None and zona not in ZONAS:
        raise ErrorGeoIA(f"Zona '{zona}' no válida. Use una de: {', '.join(ZONAS)}.")


def _coma(numero: float, decimales: int = 0) -> str:
    """1250.4 -> '1 250'; 0.7 -> '0,7' (miles con espacio, decimales con coma)."""
    texto = f"{numero:,.{decimales}f}"
    return texto.replace(",", " ").replace(".", ",")


def _leer(ruta, script: str) -> pd.DataFrame:
    if not ruta.exists():
        raise ErrorGeoIA(f"Falta {ruta.name}. Viene con el repositorio; si lo borró, vuelva a "
                         f"generarlo con: python {script}")
    return pd.read_csv(ruta, dtype={"codigo_estacion": str})


@functools.lru_cache(maxsize=1)
def _continente():
    """Polígono de Ecuador continental (EPSG:32717)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        provincias = gi.cargar_limites("provincias")
    return provincias[provincias["codigo_provincia"] != "20"].to_crs(EPSG_MEDIR).union_all()


@functools.lru_cache(maxsize=1)
def _area_quito():
    """Cantón Quito con 15 km alrededor (EPSG:32717)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cantones = gi.cargar_limites("cantones")
    canton = cantones[cantones["codigo_canton"] == CANTON_QUITO].to_crs(EPSG_MEDIR)
    return canton.buffer(MARGEN_QUITO_M).union_all()


def _area(zona: str):
    return _continente() if zona == "pais" else _area_quito()


def _clases(variable: str, zona: str, clases: int | None) -> int:
    if clases is None:
        return _CLASES_POR_DEFECTO.get((variable, zona), 8)
    if not 5 <= int(clases) <= 30:
        raise ErrorGeoIA("El número de clases de distancia debe estar entre 5 y 30.")
    return int(clases)


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=8)
def _estaciones(variable: str, zona: str) -> gpd.GeoDataFrame:
    archivo = VARIABLES[variable][0]
    tabla = _leer(CARPETA_INAMHI / archivo,
                  f"scripts/descargar_inamhi.py --variable {variable}")
    estaciones = gpd.GeoDataFrame(
        tabla, geometry=gpd.points_from_xy(tabla.longitud, tabla.latitud), crs=EPSG_GUARDAR)
    if zona == "quito":
        dentro = estaciones.to_crs(EPSG_MEDIR).within(_area_quito())
        estaciones = estaciones[dentro.values].reset_index(drop=True)
    estaciones.attrs["fuente"] = "INAMHI, datos abiertos (CC-BY), normal 1981–2010"
    estaciones.attrs["origen"] = "real"
    if len(estaciones) < MINIMO_ESTACIONES:
        estaciones.attrs["advertencia"] = (
            f"Solo hay {len(estaciones)} estaciones: el variograma es inestable y conviene "
            "validar antes de creerle al mapa.")
    return estaciones


def cargar_estaciones(variable: Literal["lluvia", "temperatura"] = "lluvia",
                      zona: Literal["pais", "quito"] = "pais") -> gpd.GeoDataFrame:
    """Carga la normal climatológica 1981–2010 de las estaciones del INAMHI (datos reales).

    Parámetros:
        variable: "lluvia" (total anual medio, mm) o "temperatura" (media anual, °C).
        zona: "pais" (Ecuador continental) o "quito" (cantón Quito con 15 km alrededor).

    Devuelve:
        GeoDataFrame en EPSG:4326 con ``codigo_estacion``, ``nombre``, ``altitud``, ``valor``
        y ``anios``. ``attrs`` trae la fuente y, si hay menos de 50 estaciones, una advertencia.

    Ejemplo:
        >>> len(cargar_estaciones("lluvia")) > 250
        True
    """
    _validar(variable, zona=zona)
    estaciones = _estaciones(variable, zona)
    copia = estaciones.copy()
    copia.attrs = dict(estaciones.attrs)
    return copia


def _xy_z(variable: str, zona: str) -> tuple[np.ndarray, np.ndarray]:
    estaciones = _estaciones(variable, zona).to_crs(EPSG_MEDIR)
    return (np.c_[estaciones.geometry.x, estaciones.geometry.y],
            estaciones["valor"].to_numpy(dtype=float))


@functools.lru_cache(maxsize=2)
def _malla(zona: str) -> gpd.GeoDataFrame:
    if zona == "pais":
        tabla = _leer(ARCHIVO_MALLA, "scripts/descargar_elevacion.py")
        return gpd.GeoDataFrame(tabla, geometry=gpd.points_from_xy(tabla.longitud, tabla.latitud),
                                crs=EPSG_GUARDAR)
    area = _area_quito()
    x0, y0, x1, y1 = area.bounds
    paso = PASO_MALLA_QUITO_M
    gx, gy = np.meshgrid(np.arange(np.ceil(x0 / paso) * paso, x1, paso),
                         np.arange(np.ceil(y0 / paso) * paso, y1, paso))
    puntos = gpd.GeoSeries(gpd.points_from_xy(gx.ravel(), gy.ravel()), crs=EPSG_MEDIR)
    puntos = puntos[puntos.within(area)].to_crs(EPSG_GUARDAR)
    return gpd.GeoDataFrame({"latitud": puntos.y.values, "longitud": puntos.x.values,
                             "altura": np.nan}, geometry=puntos.values, crs=EPSG_GUARDAR)


def cargar_malla(zona: Literal["pais", "quito"] = "pais") -> gpd.GeoDataFrame:
    """Carga la malla de puntos donde se predice (no es un raster).

    - "pais": Ecuador continental cada 10 km, con la altura real del terreno (SRTM).
    - "quito": cantón Quito con 15 km alrededor, cada 2 km (sin altura).

    Ejemplo:
        >>> len(cargar_malla()) > 2000
        True
    """
    _validar(zona=zona)
    return _malla(zona).copy()


# ---------------------------------------------------------------------------
# 8.1 Tendencia y estacionariedad
# ---------------------------------------------------------------------------


def tendencia(variable: Literal["lluvia", "temperatura"] = "temperatura",
              eje: Literal["altura", "latitud", "longitud"] = "altura",
              zona: Literal["pais", "quito"] = "pais") -> dict:
    """Mide si la variable cambia de forma ordenada con la altura o con la ubicación.

    Devuelve:
        Dict con ``pendiente`` (por 1 000 m si el eje es la altura; por grado si es latitud o
        longitud), ``r`` (correlación), ``n``, ``interpretacion`` y ``figura`` (matplotlib).

    Ejemplo:
        >>> round(tendencia("temperatura", "altura")["r"], 2)
        -0.98
    """
    _validar(variable, zona=zona)
    columnas = {"altura": "altitud", "latitud": "latitud", "longitud": "longitud"}
    if eje not in columnas:
        raise ErrorGeoIA(f"Eje '{eje}' no válido. Use uno de: {', '.join(columnas)}.")
    estaciones = _estaciones(variable, zona)
    x = estaciones[columnas[eje]].to_numpy(dtype=float)
    y = estaciones["valor"].to_numpy(dtype=float)
    pendiente, intercepto = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    unidad = VARIABLES[variable][1]
    por = "por cada 1 000 m" if eje == "altura" else "por grado"
    escala = 1000 if eje == "altura" else 1
    fuerza = "fuerte" if abs(r) >= 0.7 else "moderada" if abs(r) >= 0.4 else "débil"
    sentido = "baja" if pendiente < 0 else "sube"
    if abs(r) >= 0.4:
        texto = (f"Hay tendencia {fuerza} (r = {_coma(r, 2)}): la {VARIABLES[variable][2]} "
                 f"{sentido} {_coma(abs(pendiente) * escala, 2)} {unidad} {por}. El promedio no "
                 "es el mismo en toda la zona: no hay estacionariedad; conviene quitar la "
                 "tendencia o incluirla en el modelo (regresión kriging).")
    else:
        texto = (f"Tendencia {fuerza} con la {eje} (r = {_coma(r, 2)}): la {eje} sola no explica "
                 f"la {VARIABLES[variable][2]}.")
    figura, ejes = plt.subplots(figsize=(7, 4.5))
    ejes.scatter(x, y, s=18, alpha=0.7, color="#2c7bb6", label="estaciones INAMHI")
    orden = np.sort(x)
    ejes.plot(orden, intercepto + pendiente * orden, color="#d7191c", lw=2,
              label=f"recta: {_coma(pendiente * escala, 2)} {unidad} {por}")
    ejes.set_xlabel({"altura": "Altura de la estación (m)", "latitud": "Latitud (°)",
                     "longitud": "Longitud (°)"}[eje])
    ejes.set_ylabel(f"{VARIABLES[variable][2].capitalize()} ({unidad})")
    ejes.set_title(f"Tendencia: {VARIABLES[variable][2]} frente a {eje} (r = {_coma(r, 2)})")
    ejes.legend()
    figura.tight_layout()
    plt.close(figura)
    return {"variable": variable, "eje": eje, "pendiente": float(pendiente * escala),
            "r": r, "n": len(x), "interpretacion": texto, "figura": figura}


# ---------------------------------------------------------------------------
# 8.2 Variograma
# ---------------------------------------------------------------------------


def _ajustar(xy: np.ndarray, z: np.ndarray, modelo: str, clases: int) -> dict:
    """Variograma empírico y ajustado (scikit-gstat) sobre coordenadas en metros."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        v = skg.Variogram(xy, z, model=MODELOS[modelo], n_lags=clases, maxlag="median",
                          use_nugget=True)
        rango, parcial, pepita = (float(p) for p in v.parameters[:3])
        empirico = np.asarray(v.experimental, dtype=float)
        pares = np.array([len(g) for g in v.lag_classes()])
    return {"modelo": modelo, "clases": clases,
            "distancias_km": np.asarray(v.bins, dtype=float) / 1000,
            "semivarianzas": empirico, "pares": pares,
            "pepita": pepita, "meseta_parcial": parcial, "meseta_total": parcial + pepita,
            "rango_km": rango / 1000, "distancia_maxima_km": float(v.maxlag) / 1000,
            "error_ajuste": float(v.rmse)}


def _interpretar_variograma(r: dict, variable: str) -> str:
    unidad = VARIABLES[variable][1]
    texto = (f"Modelo {r['modelo']}: las estaciones se parecen más entre sí hasta unos "
             f"{_coma(r['rango_km'])} km (el rango). A partir de ahí, la distancia ya no explica "
             f"las diferencias (la meseta: {_coma(r['meseta_total'])} {unidad}²). La pepita es "
             f"{_coma(r['pepita'])} {unidad}²: la diferencia que habría entre dos puntos pegados "
             "(error de medición o variación muy fina).")
    if r["rango_km"] >= 0.98 * r["distancia_maxima_km"]:
        texto += (" Cuidado: el rango quedó en el límite del ajuste; el variograma no llega a "
                  "aplanarse dentro de la zona.")
    return texto


@functools.lru_cache(maxsize=32)
def _variograma(variable: str, modelo: str, clases: int, zona: str) -> dict:
    xy, z = _xy_z(variable, zona)
    resultado = _ajustar(xy, z, modelo, clases)
    resultado.update(variable=variable, zona=zona, estaciones=len(z),
                     interpretacion=_interpretar_variograma(resultado, variable))
    advertencia = _estaciones(variable, zona).attrs.get("advertencia")
    if advertencia:
        resultado["advertencia"] = advertencia
    return resultado


def variograma(variable: Literal["lluvia", "temperatura"] = "lluvia",
               modelo: Literal["esferico", "exponencial", "gaussiano"] = "esferico",
               clases: int | None = None,
               zona: Literal["pais", "quito"] = "pais") -> dict:
    """Variograma empírico y ajustado de la variable, con distancias medidas en metros.

    Parámetros:
        variable: "lluvia" o "temperatura".
        modelo: "esferico", "exponencial" o "gaussiano".
        clases: número de clases de distancia (5 a 30; por defecto 15 para la lluvia del país,
            10 para la temperatura y 8 en Quito).
        zona: "pais" o "quito".

    Devuelve:
        Dict con ``distancias_km``, ``semivarianzas``, ``pares``, ``pepita``,
        ``meseta_parcial``, ``meseta_total`` (= parcial + pepita), ``rango_km``,
        ``error_ajuste`` e ``interpretacion``.

    Ejemplo:
        >>> round(variograma("lluvia")["rango_km"])
        140
    """
    _validar(variable, modelo, zona)
    resultado = _variograma(variable, modelo, _clases(variable, zona, clases), zona)
    return dict(resultado)


def comparar_modelos(variable: Literal["lluvia", "temperatura"] = "lluvia",
                     zona: Literal["pais", "quito"] = "pais",
                     clases: int | None = None) -> pd.DataFrame:
    """Compara los tres modelos de variograma (pepita, meseta, rango y error de ajuste).

    Ejemplo:
        >>> comparar_modelos("lluvia").iloc[0]["modelo"]
        'esferico'
    """
    filas = []
    for modelo in MODELOS:
        r = variograma(variable, modelo, clases, zona)
        filas.append({"modelo": modelo, "pepita": r["pepita"], "meseta_total": r["meseta_total"],
                      "rango_km": r["rango_km"], "error_ajuste": r["error_ajuste"]})
    return pd.DataFrame(filas).sort_values("error_ajuste").reset_index(drop=True)


def nube_variograma(variable: Literal["lluvia", "temperatura"] = "lluvia",
                    zona: Literal["pais", "quito"] = "pais",
                    muestra: int = 6_000) -> pd.DataFrame:
    """Nube de semivarianzas: un punto por par de estaciones (distancia y diferencia²/2).

    Si hay demasiados pares, devuelve una muestra al azar (semilla del curso).

    Ejemplo:
        >>> list(nube_variograma("lluvia").columns)
        ['distancia_km', 'semivarianza']
    """
    _validar(variable, zona=zona)
    xy, z = _xy_z(variable, zona)
    nube = pd.DataFrame({"distancia_km": pdist(xy) / 1000,
                         "semivarianza": pdist(z.reshape(-1, 1), "sqeuclidean") / 2})
    if len(nube) > muestra:
        nube = nube.sample(muestra, random_state=SEMILLA_CURSO)
    return nube.reset_index(drop=True)


def _curva(modelo: str, h: np.ndarray, r: dict) -> np.ndarray:
    funcion = getattr(skg.models, MODELOS[modelo])
    return np.array([funcion(d * 1000, r["rango_km"] * 1000, r["meseta_parcial"], r["pepita"])
                     for d in h])


def grafico_variograma(resultado: dict, nube: pd.DataFrame | None = None) -> plt.Figure:
    """Dibuja el variograma: puntos empíricos, curva ajustada, pepita, meseta y rango.

    Ejemplo:
        >>> grafico_variograma(variograma("lluvia"))  # doctest: +SKIP
    """
    if "rango_km" not in resultado:
        raise ErrorGeoIA("Pase el resultado de gg.variograma(...).")
    variable = resultado.get("variable", "lluvia")
    unidad = VARIABLES.get(variable, VARIABLES["lluvia"])[1]
    figura, ejes = plt.subplots(figsize=(7.5, 4.5))
    if nube is not None:
        ejes.scatter(nube["distancia_km"], nube["semivarianza"], s=3, alpha=0.12,
                     color="#999", label="nube (pares)")
    ejes.scatter(resultado["distancias_km"], resultado["semivarianzas"], s=40, color="#2c7bb6",
                 zorder=3, label="variograma empírico")
    h = np.linspace(0, max(resultado["distancias_km"].max(), resultado["rango_km"]) * 1.05, 200)
    ejes.plot(h, _curva(resultado["modelo"], h, resultado), color="#d7191c", lw=2,
              label=f"modelo {resultado['modelo']}")
    ejes.axhline(resultado["meseta_total"], ls="--", color="#555", lw=1)
    ejes.axvline(resultado["rango_km"], ls=":", color="#555", lw=1)
    ejes.annotate(f"meseta {_coma(resultado['meseta_total'])}", (h[-1], resultado["meseta_total"]),
                  ha="right", va="bottom", fontsize=9)
    ejes.annotate(f"rango {_coma(resultado['rango_km'])} km",
                  (resultado["rango_km"], resultado["meseta_total"] * 0.05),
                  ha="left", fontsize=9)
    ejes.annotate(f"pepita {_coma(resultado['pepita'])}", (0, resultado["pepita"]),
                  ha="left", va="bottom", fontsize=9)
    ejes.set_xlabel("Distancia entre estaciones (km)")
    ejes.set_ylabel(f"Semivarianza ({unidad}²)")
    if nube is not None:
        ejes.set_ylim(0, resultado["meseta_total"] * 2.2)
    ejes.set_title(f"Variograma de la {VARIABLES.get(variable, VARIABLES['lluvia'])[2]}")
    ejes.legend(loc="lower right")
    figura.tight_layout()
    plt.close(figura)
    return figura


# ---------------------------------------------------------------------------
# 8.3 Kriging ordinario e incertidumbre
# ---------------------------------------------------------------------------


def _krigeador(xy: np.ndarray, z: np.ndarray, ajuste: dict) -> OrdinaryKriging:
    parametros = {"sill": max(ajuste["meseta_total"], 1e-9),
                  "range": max(ajuste["rango_km"] * 1000, 1.0),
                  "nugget": max(ajuste["pepita"], 0.0)}
    return OrdinaryKriging(xy[:, 0], xy[:, 1], z, variogram_model=MODELOS[ajuste["modelo"]],
                           variogram_parameters=parametros)


def _predecir(krigeador: OrdinaryKriging, xp: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    prediccion, varianza = krigeador.execute("points", xp[:, 0], xp[:, 1])
    return (np.asarray(prediccion, dtype=float),
            np.sqrt(np.clip(np.asarray(varianza, dtype=float), 0, None)))


@functools.lru_cache(maxsize=16)
def _krigeador_de(variable: str, modelo: str, zona: str) -> OrdinaryKriging:
    xy, z = _xy_z(variable, zona)
    return _krigeador(xy, z, _variograma(variable, modelo, _clases(variable, zona, None), zona))


def _rango_95(variable: str, prediccion, desviacion):
    minimo = prediccion - 1.96 * desviacion
    maximo = prediccion + 1.96 * desviacion
    if variable == "lluvia":
        prediccion = np.clip(prediccion, 0, None)
        minimo = np.clip(minimo, 0, None)
    return prediccion, minimo, maximo


@functools.lru_cache(maxsize=16)
def _kriging(variable: str, modelo: str, zona: str) -> gpd.GeoDataFrame:
    malla = _malla(zona)
    xp = np.c_[malla.to_crs(EPSG_MEDIR).geometry.x, malla.to_crs(EPSG_MEDIR).geometry.y]
    prediccion, desviacion = _predecir(_krigeador_de(variable, modelo, zona), xp)
    prediccion, minimo, maximo = _rango_95(variable, prediccion, desviacion)
    xy, _ = _xy_z(variable, zona)
    distancia, _ = cKDTree(xy).query(xp)
    resultado = malla[["latitud", "longitud", "altura", "geometry"]].copy()
    resultado["prediccion"] = prediccion
    resultado["desviacion"] = desviacion
    resultado["minimo"] = minimo
    resultado["maximo"] = maximo
    resultado["distancia_estacion_km"] = distancia / 1000
    resultado.attrs = {"variable": variable, "metodo": "kriging ordinario", "modelo": modelo,
                       "zona": zona, "origen": "real (estaciones INAMHI)"}
    return resultado


def kriging(variable: Literal["lluvia", "temperatura"] = "lluvia",
            modelo: Literal["esferico", "exponencial", "gaussiano"] = "esferico",
            zona: Literal["pais", "quito"] = "pais") -> gpd.GeoDataFrame:
    """Kriging ordinario sobre la malla de puntos: predicción e incertidumbre en cada punto.

    Devuelve:
        GeoDataFrame en EPSG:4326 con ``prediccion``, ``desviacion`` (raíz de la varianza del
        kriging), ``minimo`` y ``maximo`` (intervalo aproximado de 95 %; en la lluvia no baja de
        0) y ``distancia_estacion_km``.

    Ejemplo:
        >>> resultado = kriging("lluvia")
        >>> bool(resultado.loc[resultado.distancia_estacion_km > 40, "desviacion"].mean()
        ...      > resultado.loc[resultado.distancia_estacion_km < 5, "desviacion"].mean())
        True
    """
    _validar(variable, modelo, zona)
    resultado = _kriging(variable, modelo, zona)
    copia = resultado.copy()
    copia.attrs = dict(resultado.attrs)
    return copia


def _validar_punto(latitud: float, longitud: float, zona: str) -> np.ndarray:
    try:
        latitud, longitud = float(latitud), float(longitud)
    except (TypeError, ValueError) as error:
        raise ErrorGeoIA("La latitud y la longitud deben ser números (grados).") from error
    punto = gpd.GeoSeries(gpd.points_from_xy([longitud], [latitud]), crs=EPSG_GUARDAR)
    en_metros = punto.to_crs(EPSG_MEDIR).iloc[0]
    if zona == "pais" and not _continente().buffer(10_000).contains(en_metros):
        raise ErrorGeoIA("El punto está fuera de Ecuador continental. Use una latitud entre "
                         "-5,0 y 1,5 y una longitud entre -81,1 y -75,2 (sin Galápagos).")
    if zona == "quito" and not _area_quito().contains(en_metros):
        raise ErrorGeoIA("El punto está fuera de la zona de Quito (cantón Quito y 15 km "
                         "alrededor). Use zona='pais'.")
    return np.array([[en_metros.x, en_metros.y]])


def predecir_en_punto(variable: Literal["lluvia", "temperatura"], latitud: float,
                      longitud: float,
                      modelo: Literal["esferico", "exponencial", "gaussiano"] = "esferico",
                      zona: Literal["pais", "quito"] = "pais") -> dict:
    """Estima la variable en un punto, con su incertidumbre y la estación más cercana.

    Devuelve:
        Dict con ``prediccion``, ``desviacion``, ``minimo``, ``maximo`` (95 % aproximado),
        ``estacion_cercana``, ``valor_estacion``, ``distancia_km``, ``advertencia`` (si la
        estación más cercana está a más de 50 km) e ``interpretacion``.

    Ejemplo:
        >>> 800 < predecir_en_punto("lluvia", -0.2105, -78.4889)["prediccion"] < 2000
        True
    """
    _validar(variable, modelo, zona)
    xp = _validar_punto(latitud, longitud, zona)
    prediccion, desviacion = _predecir(_krigeador_de(variable, modelo, zona), xp)
    prediccion, minimo, maximo = _rango_95(variable, prediccion, desviacion)
    xy, z = _xy_z(variable, zona)
    distancia, indice = cKDTree(xy).query(xp[0])
    estacion = _estaciones(variable, zona).iloc[int(indice)]
    unidad = VARIABLES[variable][1]
    decimales = 0 if variable == "lluvia" else 1
    texto = (f"Se estima {_coma(prediccion[0], decimales)} {unidad} de "
             f"{VARIABLES[variable][2]} en ({_coma(float(latitud), 4)}, "
             f"{_coma(float(longitud), 4)}), más o menos {_coma(desviacion[0], decimales)} "
             f"{unidad}: con 95 % de confianza, entre {_coma(minimo[0], decimales)} y "
             f"{_coma(maximo[0], decimales)} {unidad}. La estación más cercana es "
             f"{estacion['nombre']}, a {_coma(distancia / 1000, 1)} km, con "
             f"{_coma(estacion['valor'], decimales)} {unidad} medidos (INAMHI, normal 1981–2010).")
    advertencia = None
    if distancia / 1000 > LEJOS_KM:
        advertencia = (f"La estación más cercana está a más de {LEJOS_KM} km: la estimación es "
                       "poco segura.")
        texto += " " + advertencia
    if variable == "temperatura":
        texto += (" Para la temperatura manda la altura: la regresión kriging "
                  "(gg.regresion_kriging) estima mejor.")
    return {"variable": variable, "latitud": float(latitud), "longitud": float(longitud),
            "prediccion": float(prediccion[0]), "desviacion": float(desviacion[0]),
            "minimo": float(minimo[0]), "maximo": float(maximo[0]),
            "estacion_cercana": str(estacion["nombre"]),
            "codigo_estacion": str(estacion["codigo_estacion"]),
            "valor_estacion": float(estacion["valor"]), "distancia_km": float(distancia / 1000),
            "advertencia": advertencia, "interpretacion": texto}


# --- Validación cruzada dejando una estación fuera -------------------------


def _dejando_uno_fuera(xy: np.ndarray, z: np.ndarray, ajuste: dict) -> tuple[np.ndarray, np.ndarray]:
    """Predicción de cada estación con las demás: kriging y estación más cercana."""
    kriging_ = np.empty(len(z))
    cercana = np.empty(len(z))
    for i in range(len(z)):
        resto = np.arange(len(z)) != i
        kriging_[i] = _predecir(_krigeador(xy[resto], z[resto], ajuste), xy[i:i + 1])[0][0]
        cercana[i] = z[resto][cKDTree(xy[resto]).query(xy[i])[1]]
    return kriging_, cercana


def _resumen(tabla: pd.DataFrame) -> pd.DataFrame:
    return (tabla.assign(absoluto=tabla["error"].abs(), cuadrado=tabla["error"] ** 2)
            .groupby("metodo", sort=False)
            .agg(error_medio_absoluto=("absoluto", "mean"), cuadrado=("cuadrado", "mean"))
            .assign(raiz_error_cuadratico=lambda t: np.sqrt(t.pop("cuadrado")))
            .sort_values("error_medio_absoluto").reset_index())


@functools.lru_cache(maxsize=16)
def _validacion(variable: str, modelo: str, zona: str) -> pd.DataFrame:
    xy, z = _xy_z(variable, zona)
    ajuste = _variograma(variable, modelo, _clases(variable, zona, None), zona)
    kriging_, cercana = _dejando_uno_fuera(xy, z, ajuste)
    estaciones = _estaciones(variable, zona)
    partes = []
    for metodo, predicho in (("kriging", kriging_), ("estacion_cercana", cercana)):
        partes.append(pd.DataFrame({"codigo_estacion": estaciones["codigo_estacion"],
                                    "nombre": estaciones["nombre"], "metodo": metodo,
                                    "medido": z, "predicho": predicho, "error": predicho - z}))
    return pd.concat(partes, ignore_index=True)


def validacion_cruzada(variable: Literal["lluvia", "temperatura"] = "lluvia",
                       modelo: Literal["esferico", "exponencial", "gaussiano"] = "esferico",
                       zona: Literal["pais", "quito"] = "pais") -> pd.DataFrame:
    """Validación cruzada dejando una estación fuera: kriging frente a la estación más cercana.

    Se quita cada estación, se predice con las demás y se compara con lo medido.

    Devuelve:
        DataFrame con una fila por estación y método (``medido``, ``predicho``, ``error``).
        ``attrs["resumen"]`` trae el error medio absoluto y la raíz del error cuadrático medio
        por método, de menor a mayor.

    Ejemplo:
        >>> validacion_cruzada("lluvia").attrs["resumen"].iloc[0]["metodo"]
        'kriging'
    """
    _validar(variable, modelo, zona)
    tabla = _validacion(variable, modelo, zona).copy()
    tabla.attrs = {"resumen": _resumen(tabla), "variable": variable, "zona": zona}
    return tabla


# ---------------------------------------------------------------------------
# Mapas
# ---------------------------------------------------------------------------


def mapa_kriging(resultado: gpd.GeoDataFrame,
                 mostrar: Literal["prediccion", "incertidumbre"] = "prediccion") -> folium.Map:
    """Mapa de la predicción o de la incertidumbre, con las estaciones encima.

    Ejemplo:
        >>> mapa_kriging(kriging("lluvia"), "incertidumbre")  # doctest: +SKIP
    """
    if "prediccion" not in resultado:
        raise ErrorGeoIA("Pase el resultado de gg.kriging(...) o gg.regresion_kriging(...).")
    if mostrar not in ("prediccion", "incertidumbre"):
        raise ErrorGeoIA("mostrar debe ser 'prediccion' o 'incertidumbre'.")
    variable = resultado.attrs.get("variable", "lluvia")
    unidad = VARIABLES[variable][1]
    columna = "prediccion" if mostrar == "prediccion" else "desviacion"
    if columna == "desviacion" and resultado["desviacion"].isna().all():
        raise ErrorGeoIA(f"{resultado.attrs.get('metodo', 'Este modelo')} no da incertidumbre: "
                         "los modelos de árboles dan un solo número. Use el kriging o los "
                         "procesos gaussianos.")
    leyenda = (f"{VARIABLES[variable][2].capitalize()} estimada ({unidad})" if mostrar == "prediccion"
               else f"Incertidumbre: desviación del kriging ({unidad})")
    datos = resultado[["prediccion", "desviacion", "minimo", "maximo", "distancia_estacion_km",
                       "geometry"]].copy().round(1)
    radio = 5 if resultado.attrs.get("zona", "pais") == "pais" else 4
    mapa = datos.explore(column=columna, cmap=_COLORES[variable if mostrar == "prediccion"
                                                        else "incertidumbre"],
                         tiles="OpenStreetMap", marker_kwds={"radius": radio},
                         style_kwds={"stroke": False, "fillOpacity": 0.75},
                         legend_kwds={"caption": leyenda}, name=leyenda)
    estaciones = _estaciones(variable, resultado.attrs.get("zona", "pais"))
    estaciones[["codigo_estacion", "nombre", "altitud", "valor", "geometry"]].explore(
        m=mapa, color="#111", marker_kwds={"radius": 3}, name="Estaciones INAMHI",
        tooltip=["nombre", "valor", "altitud"])
    folium.LayerControl(collapsed=True).add_to(mapa)
    return mapa


# ---------------------------------------------------------------------------
# 8.4 Regresión kriging: la regresión hace lo grueso y el kriging los acabados
# ---------------------------------------------------------------------------


def _regresor(nombre: str):
    if nombre == "bosque":
        return RandomForestRegressor(n_estimators=200, min_samples_leaf=3,
                                     random_state=SEMILLA_CURSO, n_jobs=1)
    if nombre == "recta":
        return LinearRegression()
    raise ErrorGeoIA("El regresor debe ser 'bosque' (random forest) o 'recta' (regresión lineal).")


def _residuos_krigeados(xy, residuos, xp, clases=10):
    ajuste = _ajustar(xy, residuos, "esferico", clases)
    return _predecir(_krigeador(xy, residuos, ajuste), xp)


@functools.lru_cache(maxsize=4)
def _regresion_kriging(regresor: str) -> gpd.GeoDataFrame:
    estaciones = _estaciones("temperatura", "pais")
    xy, z = _xy_z("temperatura", "pais")
    altura = estaciones[["altitud"]].to_numpy(dtype=float)
    modelo = _regresor(regresor).fit(altura, z)
    residuos = z - modelo.predict(altura)
    malla = _malla("pais")
    xp = np.c_[malla.to_crs(EPSG_MEDIR).geometry.x, malla.to_crs(EPSG_MEDIR).geometry.y]
    tendencia_ = modelo.predict(malla[["altura"]].to_numpy(dtype=float))
    acabado, desviacion = _residuos_krigeados(xy, residuos, xp)
    resultado = malla[["latitud", "longitud", "altura", "geometry"]].copy()
    resultado["tendencia"] = tendencia_
    resultado["residuo_krigeado"] = acabado
    resultado["prediccion"] = tendencia_ + acabado
    resultado["desviacion"] = desviacion
    resultado["minimo"] = resultado["prediccion"] - 1.96 * desviacion
    resultado["maximo"] = resultado["prediccion"] + 1.96 * desviacion
    resultado["distancia_estacion_km"] = cKDTree(xy).query(xp)[0] / 1000
    resultado.attrs = {"variable": "temperatura", "metodo": f"regresión kriging ({regresor})",
                       "zona": "pais", "origen": "real (INAMHI y altura SRTM)"}
    return resultado


def regresion_kriging(regresor: Literal["bosque", "recta"] = "bosque") -> gpd.GeoDataFrame:
    """Regresión kriging de la temperatura con la altura real de cada punto de la malla.

    Paso 1: una regresión (random forest o recta) explica la parte que depende de la altura.
    Paso 2: el kriging interpola lo que la regresión no explicó (los residuos). Se suman.

    Devuelve:
        GeoDataFrame de la malla con ``tendencia``, ``residuo_krigeado``, ``prediccion`` y
        ``desviacion`` (la del kriging de los residuos).

    Ejemplo:
        >>> regresion_kriging("recta")["prediccion"].min() < 8
        True
    """
    _regresor(regresor)                                    # valida el nombre
    resultado = _regresion_kriging(regresor)
    copia = resultado.copy()
    copia.attrs = dict(resultado.attrs)
    return copia


@functools.lru_cache(maxsize=1)
def _comparar_temperatura() -> pd.DataFrame:
    estaciones = _estaciones("temperatura", "pais")
    xy, z = _xy_z("temperatura", "pais")
    altura = estaciones[["altitud"]].to_numpy(dtype=float)
    predichos = {m: np.empty(len(z)) for m in
                 ("kriging", "regresion_recta", "regresion_bosque",
                  "regresion_kriging_recta", "regresion_kriging_bosque")}
    ajuste_ok = _ajustar(xy, z, "esferico", 10)
    for i in range(len(z)):
        resto = np.arange(len(z)) != i
        predichos["kriging"][i] = _predecir(_krigeador(xy[resto], z[resto], ajuste_ok),
                                            xy[i:i + 1])[0][0]
        for nombre in ("recta", "bosque"):
            modelo = _regresor(nombre).fit(altura[resto], z[resto])
            grueso = modelo.predict(altura[i:i + 1])[0]
            residuos = z[resto] - modelo.predict(altura[resto])
            acabado = _residuos_krigeados(xy[resto], residuos, xy[i:i + 1])[0][0]
            predichos[f"regresion_{nombre}"][i] = grueso
            predichos[f"regresion_kriging_{nombre}"][i] = grueso + acabado
    tabla = pd.concat([pd.DataFrame({"codigo_estacion": estaciones["codigo_estacion"],
                                     "metodo": m, "medido": z, "predicho": p, "error": p - z})
                       for m, p in predichos.items()], ignore_index=True)
    return tabla


def comparar_metodos_temperatura() -> pd.DataFrame:
    """Compara 5 métodos para la temperatura en validación cruzada (dejando una estación fuera).

    Métodos: kriging solo, regresión con la altura (recta o random forest) y regresión kriging
    (recta o random forest + kriging de los residuos).

    Devuelve:
        Resumen por método (error medio absoluto y raíz del error cuadrático medio), de menor a
        mayor error. ``attrs["por_estacion"]`` trae el detalle y ``attrs["punto_mas_alto"]`` lo
        que predice cada regresión en el punto más alto de la malla (el bosque no extrapola).

    Ejemplo:
        >>> tabla = comparar_metodos_temperatura()
        >>> bool(tabla.set_index("metodo").loc["regresion_kriging_bosque", "error_medio_absoluto"]
        ...      < tabla.set_index("metodo").loc["kriging", "error_medio_absoluto"])
        True
    """
    detalle = _comparar_temperatura()
    resumen = _resumen(detalle)
    malla = _malla("pais")
    cima = malla.loc[malla["altura"].idxmax()]
    estaciones = _estaciones("temperatura", "pais")
    altura = estaciones[["altitud"]].to_numpy(dtype=float)
    z = estaciones["valor"].to_numpy(dtype=float)
    resumen.attrs = {
        "por_estacion": detalle.copy(),
        "punto_mas_alto": {
            "altura": float(cima["altura"]), "latitud": float(cima["latitud"]),
            "longitud": float(cima["longitud"]),
            "estacion_mas_alta": float(altura.max()),
            "bosque": float(_regresor("bosque").fit(altura, z).predict([[cima["altura"]]])[0]),
            "recta": float(_regresor("recta").fit(altura, z).predict([[cima["altura"]]])[0]),
        },
    }
    return resumen


# ---------------------------------------------------------------------------
# El dato real frente al modelo global y al satélite
# ---------------------------------------------------------------------------


def comparar_modelo_global() -> pd.DataFrame:
    """Compara, estación por estación, la lluvia medida (INAMHI) con NASA POWER y el kriging.

    NASA POWER es un **modelo** global (reanálisis, celdas de unos 50 km). El kriging se evalúa
    en validación cruzada (cada estación se predice sin ella), para que la comparación sea justa.

    Devuelve:
        DataFrame por estación con ``medido``, ``modelo_global``, ``kriging`` y sus errores.
        ``attrs["errores"]``: error medio absoluto de cada fuente; ``attrs["origen"]``.

    Ejemplo:
        >>> errores = comparar_modelo_global().attrs["errores"]
        >>> bool(errores["kriging"] < errores["modelo_global"])
        True
    """
    nasa = _leer(ARCHIVO_NASA, "scripts/descargar_nasa_power.py")
    validacion = _validacion("lluvia", "esferico", "pais")
    kriging_ = validacion[validacion["metodo"] == "kriging"]
    estaciones = _estaciones("lluvia", "pais")
    tabla = estaciones[["codigo_estacion", "nombre", "altitud", "latitud", "longitud"]].copy()
    tabla["medido"] = estaciones["valor"].to_numpy()
    tabla["kriging"] = kriging_["predicho"].to_numpy()
    tabla = tabla.merge(nasa[["codigo_estacion", "lluvia_modelo"]], on="codigo_estacion",
                        how="left").rename(columns={"lluvia_modelo": "modelo_global"})
    tabla["error_kriging"] = tabla["kriging"] - tabla["medido"]
    tabla["error_modelo_global"] = tabla["modelo_global"] - tabla["medido"]
    cercana = validacion[validacion["metodo"] == "estacion_cercana"]["error"].abs().mean()
    tabla.attrs = {
        "errores": {"kriging": float(tabla["error_kriging"].abs().mean()),
                    "estacion_cercana": float(cercana),
                    "modelo_global": float(tabla["error_modelo_global"].abs().mean())},
        "origen": "real (INAMHI) frente a modelo (NASA POWER, MERRA-2)",
        "fuente": "INAMHI (CC-BY) y NASA POWER (datos abiertos), climatología 1981–2010",
    }
    return tabla


@functools.lru_cache(maxsize=1)
def _quito() -> tuple[pd.DataFrame, pd.DataFrame]:
    chirps = _leer(ARCHIVO_CHIRPS, "scripts/descargar_chirps.py")
    estaciones = _estaciones("lluvia", "quito")
    tabla = estaciones[["codigo_estacion", "nombre", "altitud", "latitud", "longitud",
                        "valor"]].rename(columns={"valor": "medido"})
    tabla = tabla.merge(chirps[["codigo_estacion", "lluvia_satelite"]], on="codigo_estacion",
                        how="inner").reset_index(drop=True)
    puntos = gpd.GeoSeries(gpd.points_from_xy(tabla.longitud, tabla.latitud),
                           crs=EPSG_GUARDAR).to_crs(EPSG_MEDIR)
    xy = np.c_[puntos.x, puntos.y]
    z = tabla["medido"].to_numpy(dtype=float)
    satelite = tabla[["lluvia_satelite"]].to_numpy(dtype=float)
    ajuste = _ajustar(xy, z, "esferico", 8)
    kriging_, cercana = _dejando_uno_fuera(xy, z, ajuste)
    combinado = np.empty(len(z))
    for i in range(len(z)):
        resto = np.arange(len(z)) != i
        recta = LinearRegression().fit(satelite[resto], z[resto])
        residuos = z[resto] - recta.predict(satelite[resto])
        combinado[i] = (recta.predict(satelite[i:i + 1])[0]
                        + _residuos_krigeados(xy[resto], residuos, xy[i:i + 1], 8)[0][0])
    tabla["estacion_cercana"] = cercana
    tabla["kriging"] = kriging_
    tabla["kriging_satelite"] = combinado
    tabla["satelite"] = tabla["lluvia_satelite"]
    tabla["promedio"] = [z[np.arange(len(z)) != i].mean() for i in range(len(z))]
    metodos = ("estacion_cercana", "kriging", "kriging_satelite", "satelite", "promedio")
    largo = pd.concat([pd.DataFrame({"metodo": m, "error": tabla[m] - tabla["medido"]})
                       for m in metodos], ignore_index=True)
    return tabla, _resumen(largo)


def comparar_quito() -> pd.DataFrame:
    """Zoom a Quito: ¿qué método estima mejor la lluvia con pocas estaciones y microclimas?

    Compara en validación cruzada (dejando una estación fuera) la estación más cercana, el
    kriging, el kriging con CHIRPS como apoyo (recta + kriging de residuos), CHIRPS solo
    (satélite, celdas de unos 5 km) y el promedio de la zona.

    Devuelve:
        Resumen por método, de menor a mayor error. ``attrs["por_estacion"]`` trae el detalle;
        ``attrs["ganador"]`` el método con menor error.

    Ejemplo:
        >>> comparar_quito().attrs["ganador"]
        'estacion_cercana'
    """
    tabla, resumen = _quito()
    resumen = resumen.copy()
    resumen.attrs = {"por_estacion": tabla.copy(), "ganador": str(resumen.iloc[0]["metodo"]),
                     "estaciones": len(tabla),
                     "fuente": "INAMHI (CC-BY) y CHIRPS 2.0 (dominio público), 1981–2010"}
    return resumen


def grafico_medido_estimado(tabla: pd.DataFrame, columnas: list[str] | None = None,
                            titulo: str = "Medido frente a estimado") -> plt.Figure:
    """Dispersión de lo medido (INAMHI) frente a lo estimado por cada fuente o método.

    Ejemplo:
        >>> grafico_medido_estimado(comparar_modelo_global(), ["modelo_global", "kriging"])  # doctest: +SKIP
    """
    if "medido" not in tabla:
        raise ErrorGeoIA("Pase la tabla de gg.comparar_modelo_global() o el detalle de "
                         "gg.comparar_quito().attrs['por_estacion'].")
    columnas = columnas or [c for c in ("modelo_global", "satelite", "kriging") if c in tabla]
    colores = {"modelo_global": "#fdae61", "satelite": "#fdae61", "kriging": "#2c7bb6",
               "estacion_cercana": "#999", "kriging_satelite": "#7b3294"}
    nombres = {"modelo_global": "NASA POWER (modelo)", "satelite": "CHIRPS (satélite)",
               "kriging": "kriging (validación cruzada)", "estacion_cercana": "estación más cercana",
               "kriging_satelite": "kriging con CHIRPS"}
    figura, ejes = plt.subplots(figsize=(6, 6))
    tope = float(max(tabla["medido"].max(), *(tabla[c].max() for c in columnas))) * 1.05
    ejes.plot([0, tope], [0, tope], color="#555", lw=1, ls="--", label="estimado = medido")
    for columna in columnas:
        ejes.scatter(tabla["medido"], tabla[columna], s=16, alpha=0.7,
                     color=colores.get(columna, None), label=nombres.get(columna, columna))
    ejes.set_xlim(0, tope)
    ejes.set_ylim(0, tope)
    ejes.set_xlabel("Medido por la estación, INAMHI (mm/año)")
    ejes.set_ylabel("Estimado (mm/año)")
    ejes.set_title(titulo)
    ejes.legend(loc="upper left", fontsize=9)
    figura.tight_layout()
    plt.close(figura)
    return figura


# ---------------------------------------------------------------------------
# 9.1 y 9.2 · El espacio como variables y los primeros modelos de machine learning
# ---------------------------------------------------------------------------

#: Modelos de machine learning del día 8 (9.2).
MODELOS_ML = ("bosque", "xgboost", "procesos_gaussianos")
#: Cuántas estaciones vecinas promedia el rezago espacial.
VECINOS_REZAGO = 5
#: Nombres legibles de los métodos que compiten.
NOMBRES_METODOS = {
    "kriging": "Kriging ordinario", "estacion_cercana": "Estación más cercana",
    "regresion_kriging": "Regresión kriging (recta + kriging)", "bosque": "Random forest",
    "xgboost": "XGBoost", "procesos_gaussianos": "Procesos gaussianos",
}


def _rezago(xy_entrenamiento, z_entrenamiento, xy_destino, excluir_propio: bool):
    """Promedio de las ``VECINOS_REZAGO`` estaciones más cercanas (sin la propia si se pide).

    Solo usa las estaciones de entrenamiento: así el modelo no "ve" el valor que va a predecir
    (fuga de información, 9.1).
    """
    k = VECINOS_REZAGO + (1 if excluir_propio else 0)
    _, indices = cKDTree(xy_entrenamiento).query(xy_destino, k=k)
    if excluir_propio:
        indices = indices[:, 1:]
    return z_entrenamiento[indices].mean(axis=1)


def _matriz(xy, altura, rezago):
    """Columnas que ve el modelo: este y norte (km), altura (m) y rezago espacial."""
    return np.c_[xy / 1000, altura, rezago]


def _modelo_ml(nombre: str):
    if nombre == "bosque":
        return RandomForestRegressor(n_estimators=300, min_samples_leaf=2,
                                     random_state=SEMILLA_CURSO, n_jobs=1)
    if nombre == "xgboost":
        from xgboost import XGBRegressor

        return XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=4, subsample=0.8,
                            random_state=SEMILLA_CURSO, n_jobs=1)
    if nombre == "procesos_gaussianos":
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler

        nucleo = ConstantKernel(1.0) * RBF(length_scale=[1.0] * 4) + WhiteKernel()
        return make_pipeline(StandardScaler(), GaussianProcessRegressor(
            nucleo, normalize_y=True, random_state=SEMILLA_CURSO))
    raise ErrorGeoIA(f"Modelo '{nombre}' no válido. Use uno de: {', '.join(MODELOS_ML)}.")


def variables_espaciales(variable: Literal["lluvia", "temperatura"] = "lluvia") -> pd.DataFrame:
    """Traduce la ubicación de cada estación a columnas que un modelo entiende (9.1).

    Columnas: ``este_km`` y ``norte_km`` (EPSG:32717), ``altura`` (m) y ``rezago`` (promedio de
    la variable en las 5 estaciones vecinas, **sin** la propia, para no hacer trampa).

    Ejemplo:
        >>> list(variables_espaciales("lluvia").columns)[-4:]
        ['este_km', 'norte_km', 'altura', 'rezago']
    """
    _validar(variable)
    estaciones = _estaciones(variable, "pais")
    xy, z = _xy_z(variable, "pais")
    tabla = estaciones[["codigo_estacion", "nombre", "valor"]].copy()
    tabla["este_km"] = xy[:, 0] / 1000
    tabla["norte_km"] = xy[:, 1] / 1000
    tabla["altura"] = estaciones["altitud"].to_numpy(dtype=float)
    tabla["rezago"] = _rezago(xy, z, xy, excluir_propio=True)
    return tabla


@functools.lru_cache(maxsize=4)
def _competencia(variable: str, grupos: int) -> pd.DataFrame:
    from sklearn.model_selection import KFold

    estaciones = _estaciones(variable, "pais")
    xy, z = _xy_z(variable, "pais")
    altura = estaciones["altitud"].to_numpy(dtype=float)
    clases = _clases(variable, "pais", None)
    filas = []
    particion = KFold(grupos, shuffle=True, random_state=SEMILLA_CURSO)
    for entrenamiento, prueba in particion.split(z):
        xy_e, z_e = xy[entrenamiento], z[entrenamiento]
        predichos = {}
        ajuste = _ajustar(xy_e, z_e, "esferico", clases)
        predichos["kriging"] = _predecir(_krigeador(xy_e, z_e, ajuste), xy[prueba])[0]
        predichos["estacion_cercana"] = z_e[cKDTree(xy_e).query(xy[prueba])[1]]
        recta = LinearRegression().fit(altura[entrenamiento, None], z_e)
        residuos = z_e - recta.predict(altura[entrenamiento, None])
        predichos["regresion_kriging"] = (recta.predict(altura[prueba, None])
                                          + _residuos_krigeados(xy_e, residuos, xy[prueba],
                                                                clases)[0])
        x_e = _matriz(xy_e, altura[entrenamiento], _rezago(xy_e, z_e, xy_e, True))
        x_p = _matriz(xy[prueba], altura[prueba], _rezago(xy_e, z_e, xy[prueba], False))
        for nombre in MODELOS_ML:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                predichos[nombre] = _modelo_ml(nombre).fit(x_e, z_e).predict(x_p)
        for metodo, valores in predichos.items():
            filas.append(pd.DataFrame({"codigo_estacion": estaciones["codigo_estacion"].iloc[prueba].values,
                                       "metodo": metodo, "medido": z[prueba],
                                       "predicho": valores, "error": valores - z[prueba]}))
    return pd.concat(filas, ignore_index=True)


def comparar_modelos_ml(variable: Literal["lluvia", "temperatura"] = "lluvia",
                        grupos: int = 10) -> pd.DataFrame:
    """La gran comparación del día 8: kriging frente a machine learning, con la misma nota.

    Validación cruzada de ``grupos`` grupos al azar (semilla del curso). Compiten: kriging
    ordinario, estación más cercana, regresión kriging (recta con la altura + kriging),
    random forest, XGBoost y procesos gaussianos (estos tres con este, norte, altura y rezago).

    Devuelve:
        Resumen por método (error medio absoluto y raíz del error cuadrático), de menor a mayor
        error, con ``nombre`` legible. ``attrs["por_estacion"]`` trae el detalle y
        ``attrs["ganador"]`` el método con menor error.

    Ejemplo:
        >>> comparar_modelos_ml("lluvia").attrs["ganador"]
        'kriging'
    """
    _validar(variable)
    if not 3 <= int(grupos) <= 20:
        raise ErrorGeoIA("El número de grupos de la validación cruzada debe estar entre 3 y 20.")
    detalle = _competencia(variable, int(grupos))
    resumen = _resumen(detalle)
    resumen.insert(1, "nombre", resumen["metodo"].map(NOMBRES_METODOS))
    resumen.attrs = {"por_estacion": detalle.copy(), "ganador": str(resumen.iloc[0]["metodo"]),
                     "variable": variable, "grupos": int(grupos),
                     "nota": "Validación cruzada al azar: en el módulo 09 se compara con la "
                             "validación espacial, que es la nota honesta."}
    return resumen


@functools.lru_cache(maxsize=8)
def _malla_ml(variable: str, modelo: str) -> gpd.GeoDataFrame:
    estaciones = _estaciones(variable, "pais")
    xy, z = _xy_z(variable, "pais")
    altura = estaciones["altitud"].to_numpy(dtype=float)
    malla = _malla("pais")
    xp = np.c_[malla.to_crs(EPSG_MEDIR).geometry.x, malla.to_crs(EPSG_MEDIR).geometry.y]
    x_e = _matriz(xy, altura, _rezago(xy, z, xy, True))
    x_p = _matriz(xp, malla["altura"].to_numpy(dtype=float), _rezago(xy, z, xp, False))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ajustado = _modelo_ml(modelo).fit(x_e, z)
        if modelo == "procesos_gaussianos":
            prediccion, desviacion = ajustado.predict(x_p, return_std=True)
        else:
            prediccion, desviacion = ajustado.predict(x_p), np.full(len(x_p), np.nan)
    resultado = malla[["latitud", "longitud", "altura", "geometry"]].copy()
    resultado["prediccion"] = np.clip(prediccion, 0, None) if variable == "lluvia" else prediccion
    resultado["desviacion"] = desviacion
    resultado["minimo"] = resultado["prediccion"] - 1.96 * desviacion
    resultado["maximo"] = resultado["prediccion"] + 1.96 * desviacion
    if variable == "lluvia":
        resultado["minimo"] = resultado["minimo"].clip(lower=0)
    resultado["distancia_estacion_km"] = cKDTree(xy).query(xp)[0] / 1000
    resultado.attrs = {"variable": variable, "metodo": NOMBRES_METODOS[modelo], "zona": "pais",
                       "origen": "real (INAMHI y altura SRTM)"}
    return resultado


def predecir_malla_ml(variable: Literal["lluvia", "temperatura"] = "temperatura",
                      modelo: Literal["bosque", "xgboost", "procesos_gaussianos"] = "procesos_gaussianos"
                      ) -> gpd.GeoDataFrame:
    """Entrena un modelo de machine learning con todas las estaciones y predice en la malla.

    Solo los procesos gaussianos dan ``desviacion`` (incertidumbre); en los árboles queda vacía.

    Ejemplo:
        >>> predecir_malla_ml("temperatura", "procesos_gaussianos")["desviacion"].notna().all()
        True
    """
    _validar(variable)
    _modelo_ml(modelo)                                     # valida el nombre
    resultado = _malla_ml(variable, modelo)
    copia = resultado.copy()
    copia.attrs = dict(resultado.attrs)
    return copia


#: Cuándo sí y cuándo no usar kriging (sección 7 del cuaderno).
CUANDO_USAR_KRIGING = pd.DataFrame({
    "Sí se krigea (campo continuo)": ["Lluvia y temperatura", "Altura del terreno",
                                      "Contaminación del aire"],
    "No se krigea (eventos o lugares)": [
        "Delitos: patrón de puntos (densidad, HDBSCAN; módulos 02 y 07)",
        "Ventas por tienda: atributo de un lugar (machine learning; módulo 09)",
        "Emergencias del ECU 911: conteos por zona (Moran; módulo 07)"],
})


# ---------------------------------------------------------------------------
# Taller
# ---------------------------------------------------------------------------

#: Preguntas del taller (con revisión ✔/✘/pendiente, sin revelar el valor).
PREGUNTAS_TALLER = {
    "taller_1": "¿Cuál es el rango (en km) del variograma esférico de la lluvia del país?",
    "taller_2": "¿Cuántos °C baja la temperatura por cada 1 000 m de altura? (número positivo)",
    "taller_3": "¿Cuál es el error medio absoluto (mm) del kriging de la lluvia del país en "
                "validación cruzada?",
    "taller_4": "En Quito, ¿qué método gana? Responda: \"kriging\", \"estacion mas cercana\", "
                "\"kriging satelite\", \"satelite\" o \"promedio\".",
    "taller_5": "¿Cuánta lluvia anual (mm) se estima en la EPN (-0.2105, -78.4889) con kriging "
                "esférico?",
    "taller_6": "En la gran comparación de la temperatura, ¿qué método gana? Responda: \"kriging\", "
                "\"regresion kriging\", \"bosque\", \"xgboost\" o \"procesos gaussianos\".",
}
_TOLERANCIA_TALLER = {"taller_1": 3, "taller_2": 0.05, "taller_3": 3, "taller_5": 15}


@functools.lru_cache(maxsize=1)
def _respuestas_taller() -> dict:
    resumen = validacion_cruzada("lluvia").attrs["resumen"].set_index("metodo")
    return {
        "taller_1": variograma("lluvia")["rango_km"],
        "taller_2": -tendencia("temperatura", "altura")["pendiente"],
        "taller_3": float(resumen.loc["kriging", "error_medio_absoluto"]),
        "taller_4": {"estacion_cercana": "estacion mas cercana"}.get(
            comparar_quito().attrs["ganador"], comparar_quito().attrs["ganador"].replace("_", " ")),
        "taller_5": predecir_en_punto("lluvia", *EPN)["prediccion"],
        "taller_6": comparar_modelos_ml("temperatura").attrs["ganador"].replace("_", " "),
    }


def revisar(ejercicio: str, respuesta) -> bool | None:
    """Revisa una respuesta del taller: ✔, ✘ o "pendiente", sin revelar el valor.

    Ejemplo:
        >>> revisar("taller_1", None)  # doctest: +SKIP
    """
    return go._revisar_con(PREGUNTAS_TALLER, _respuestas_taller, _TOLERANCIA_TALLER,
                           ejercicio, respuesta)


__all__ = [
    "CUANDO_USAR_KRIGING", "EPN", "MODELOS", "MODELOS_ML", "NOMBRES_METODOS", "PREGUNTAS_TALLER",
    "VARIABLES", "ZONAS", "comparar_modelos_ml", "predecir_malla_ml", "variables_espaciales",
    "cargar_estaciones", "cargar_malla", "comparar_metodos_temperatura", "comparar_modelo_global",
    "comparar_modelos", "comparar_quito", "grafico_medido_estimado", "grafico_variograma",
    "kriging", "mapa_kriging", "nube_variograma", "predecir_en_punto", "regresion_kriging",
    "revisar", "tendencia", "validacion_cruzada", "variograma",
]
