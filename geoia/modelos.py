"""Módulo 09 · Machine learning, deep learning y cierre.

¿Qué modelo gana con una nota honesta, por qué, y cómo queda el producto?

- Hilo principal con datos **reales** de Ecuador: la tasa de emergencias del ECU 911 por
  parroquia (módulo 07) explicada con variables espaciales (censo, coordenadas, altura del
  módulo 08, distancia a la cabecera y rezago espacial).
- Caso de negocio con ventas **reales**: las tiendas de licor de Iowa (EE. UU.), preparadas con
  ``scripts/descargar_iowa.py``.

Compiten la referencia (promedio de las vecinas), random forest, XGBoost, procesos gaussianos,
una red neuronal y dos redes de grafos, con validación cruzada **aleatoria** y **espacial** (por
provincia o por condado). Optuna los afina con la nota espacial y SHAP explica a los árboles.

Regla del curso: se guarda en EPSG:4326 y se mide en metros (EPSG:32717 en Ecuador, EPSG:26915
en Iowa). Todo con la semilla del curso y en CPU.
"""

from __future__ import annotations

import functools
import time
import warnings
from dataclasses import dataclass, field
from typing import Literal

import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold, KFold
from sklearn.preprocessing import StandardScaler

from geoia import DATOS_PUBLICOS, EPSG_GUARDAR, EPSG_MEDIR, SEMILLA_CURSO, ErrorGeoIA
from geoia import operaciones as go

#: Nombres legibles de los modelos que compiten.
MODELOS = {
    "referencia": "Promedio de las vecinas",
    "bosque": "Random forest",
    "xgboost": "XGBoost",
    "procesos_gaussianos": "Procesos gaussianos",
    "red_neuronal": "Red neuronal",
    "grafo_gcn": "Red de grafos GCN",
    "grafo_sage": "Red de grafos GraphSAGE",
}
#: Variables de las parroquias (el rezago se calcula dentro de cada pliegue).
VARIABLES = ["este_km", "norte_km", "log_poblacion", "log_densidad", "urbana", "altura",
             "dist_cabecera_km"]
#: Nombres en español sencillo para tablas, SHAP y el agente.
NOMBRES_VARIABLES = {
    "este_km": "este (km)", "norte_km": "norte (km)", "log_poblacion": "población (log)",
    "log_densidad": "densidad (log)", "urbana": "es urbana", "altura": "altura (m)",
    "dist_cabecera_km": "distancia a la cabecera (km)", "rezago": "tasa de las vecinas",
    "log_poblacion_condado": "población del condado (log)",
    "competidores_5km": "competidores a menos de 5 km", "es_cadena": "pertenece a una cadena",
    "tiendas_en_ciudad": "tiendas en la misma ciudad",
}
CATEGORIAS = ("seguridad", "robos", "violencia", "transito", "sanitaria")
ARBOLES = ("bosque", "xgboost")
AFINABLES = ("bosque", "xgboost", "red_neuronal")
PLIEGUES = 5
EPOCAS = 300
CARPETA_IOWA = DATOS_PUBLICOS / "Iowa"
EPSG_IOWA = 26915
ADVERTENCIA_SHAP = ("SHAP explica el modelo, no la realidad: que una variable pese mucho no "
                    "prueba que la cause.")
#: Cadenas de Iowa que se reconocen por el nombre de la tienda.
CADENAS = ("HY-VEE", "CASEY'S", "FAREWAY", "WAL-MART", "WALMART", "SAM'S CLUB", "KUM & GO",
           "QUIK TRIP", "QUIKTRIP", "WALGREENS", "TARGET", "COSTCO", "CVS", "SMOKIN' JOE'S",
           "HAPPY'S", "DOLLAR GENERAL", "BP", "KWIK STAR", "KWIK TRIP", "MAVERIK", "ALDI")

_AJUSTES_AFINADOS: dict[tuple[str, str], dict] = {}


def _n(numero: float, decimales: int = 1) -> str:
    """234.5 -> '234,5' (decimales con coma, como en la clase)."""
    return f"{numero:,.{decimales}f}".replace(",", " ").replace(".", ",")


def _semilla():
    import torch

    np.random.seed(SEMILLA_CURSO)
    torch.manual_seed(SEMILLA_CURSO)
    torch.set_num_threads(4)


# ---------------------------------------------------------------------------
# El problema: tabla, objetivo, vecinas y grupos para la validación espacial
# ---------------------------------------------------------------------------


@dataclass
class Problema:
    """Lo que necesita la competencia, sea de parroquias o de tiendas."""

    nombre: str
    zonas: gpd.GeoDataFrame
    columnas: list[str]
    objetivo: str
    vecinas: list[list[int]]
    grupos: np.ndarray
    unidad: str
    clave: str
    extra: dict = field(default_factory=dict)

    @property
    def x(self) -> np.ndarray:
        return self.zonas[self.columnas].to_numpy(dtype=float)

    @property
    def y(self) -> np.ndarray:
        return self.zonas[self.objetivo].to_numpy(dtype=float)


def _validar_categoria(categoria: str) -> None:
    if categoria not in CATEGORIAS:
        raise ErrorGeoIA(f"Categoría '{categoria}' no válida. Use una de: {', '.join(CATEGORIAS)}.")


@functools.lru_cache(maxsize=8)
def _problema_parroquias(categoria: str) -> Problema:
    from geoia import estadistica as ge
    from geoia import geoestadistica as gg

    _validar_categoria(categoria)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        zonas = ge.tasa_ecu911(categoria).to_crs(EPSG_MEDIR).reset_index(drop=True)
        w, resumen = ge.pesos_espaciales(zonas, "reina")
    punto = zonas.geometry.representative_point()
    zonas["este_km"] = punto.x / 1000
    zonas["norte_km"] = punto.y / 1000
    zonas["log_poblacion"] = np.log1p(zonas["poblacion"])
    zonas["log_densidad"] = np.log1p(zonas["poblacion"] / (zonas.area / 1e6))
    zonas["urbana"] = zonas["codigo_parroquia"].str[-2:].eq("50").astype(int)
    malla = gg.cargar_malla().to_crs(EPSG_MEDIR)
    dentro = gpd.sjoin(malla[["altura", "geometry"]], zonas[["codigo_parroquia", "geometry"]],
                       predicate="within").groupby("codigo_parroquia")["altura"].mean()
    _, cercano = cKDTree(np.c_[malla.geometry.x, malla.geometry.y]).query(np.c_[punto.x, punto.y])
    zonas["altura"] = zonas["codigo_parroquia"].map(dentro).fillna(
        pd.Series(malla["altura"].to_numpy()[cercano], index=zonas.index))
    urbanas = zonas[zonas["urbana"] == 1]
    cabecera = {codigo[:4]: (p.x, p.y) for codigo, p in
                zip(urbanas["codigo_parroquia"], urbanas.geometry.representative_point())}
    zonas["dist_cabecera_km"] = [
        np.hypot(x - cabecera[c][0], y - cabecera[c][1]) / 1000 if c in cabecera else np.nan
        for c, x, y in zip(zonas["codigo_parroquia"].str[:4], punto.x, punto.y)]
    zonas["dist_cabecera_km"] = zonas["dist_cabecera_km"].fillna(zonas["dist_cabecera_km"].median())
    posicion = {k: i for i, k in enumerate(w.id_order)}
    vecinas = [[posicion[n] for n in w.neighbors[k]] for k in w.id_order]
    zonas = zonas.to_crs(EPSG_GUARDAR)
    zonas.attrs = {"categoria": categoria, "origen": "real",
                   "fuente": "ECU 911 (CC-BY), INEC Censo 2022 y altura SRTM",
                   "islas": resumen.get("islas", [])}
    return Problema(f"parroquias · {categoria}", zonas, list(VARIABLES), "tasa", vecinas,
                    zonas["provincia"].to_numpy(), "emergencias por 1 000 hab.",
                    "codigo_parroquia")


def tabla_parroquias(categoria: Literal["seguridad", "robos", "violencia", "transito",
                                        "sanitaria"] = "seguridad") -> gpd.GeoDataFrame:
    """La tabla de parroquias que ven los modelos: la tasa real del ECU 911 y sus variables.

    Una fila por parroquia de Ecuador continental con población. La variable a predecir es
    ``tasa`` (emergencias por 1 000 habitantes, 2022). El rezago no está aquí: se calcula dentro
    de cada pliegue, solo con las parroquias de entrenamiento (sin fuga de información).

    Ejemplo:
        >>> len(tabla_parroquias()) > 1000
        True
    """
    problema = _problema_parroquias(categoria)
    copia = problema.zonas.copy()
    copia.attrs = dict(problema.zonas.attrs)
    return copia


# ---------------------------------------------------------------------------
# Rezago y pliegues (9.1 y 9.3)
# ---------------------------------------------------------------------------


def _rezago(y: np.ndarray, vecinas: list[list[int]], mascara: np.ndarray) -> np.ndarray:
    """Promedio de las vecinas que están en ``mascara`` (entrenamiento), sin la propia zona."""
    respaldo = float(y[mascara].mean())
    rezago = np.empty(len(y))
    for i, lista in enumerate(vecinas):
        valores = [y[j] for j in lista if mascara[j] and j != i]
        rezago[i] = np.mean(valores) if valores else respaldo
    return rezago


def pliegues(problema: Problema, tipo: Literal["espacial", "aleatoria"] = "espacial",
             n: int = PLIEGUES) -> list[tuple[np.ndarray, np.ndarray]]:
    """Particiones de la validación cruzada.

    - "aleatoria": las zonas se reparten al azar (semilla del curso).
    - "espacial": se agrupan por provincia (o por condado en Iowa); ningún grupo aparece a la
      vez en entrenamiento y prueba.
    """
    if tipo not in ("espacial", "aleatoria"):
        raise ErrorGeoIA("El tipo de validación debe ser 'espacial' o 'aleatoria'.")
    indices = np.arange(len(problema.zonas))
    if tipo == "aleatoria":
        return list(KFold(n, shuffle=True, random_state=SEMILLA_CURSO).split(indices))
    n = min(n, len(set(problema.grupos)))             # no más pliegues que grupos
    return list(GroupKFold(n).split(indices, groups=problema.grupos))


# ---------------------------------------------------------------------------
# Los modelos
# ---------------------------------------------------------------------------


def _ajustes_defecto(modelo: str) -> dict:
    return {
        "bosque": {"n_estimators": 300, "min_samples_leaf": 3, "max_features": 1.0},
        "xgboost": {"n_estimators": 300, "learning_rate": 0.05, "max_depth": 4, "subsample": 0.8,
                    "min_child_weight": 1},
        "red_neuronal": {"neuronas": 32, "tasa_aprendizaje": 0.01, "epocas": EPOCAS,
                         "dropout": 0.1},
    }.get(modelo, {})


def _red_neuronal(x_e, y_e, x_p, ajustes):
    import torch

    _semilla()
    escala = StandardScaler().fit(x_e)
    media, desvio = y_e.mean(), y_e.std() or 1.0
    xt = torch.tensor(escala.transform(x_e), dtype=torch.float32)
    yt = torch.tensor((y_e - media) / desvio, dtype=torch.float32)[:, None]
    neuronas = int(ajustes["neuronas"])
    red = torch.nn.Sequential(
        torch.nn.Linear(xt.shape[1], neuronas), torch.nn.ReLU(), torch.nn.Dropout(ajustes["dropout"]),
        torch.nn.Linear(neuronas, max(neuronas // 2, 4)), torch.nn.ReLU(),
        torch.nn.Linear(max(neuronas // 2, 4), 1))
    optimizador = torch.optim.Adam(red.parameters(), lr=ajustes["tasa_aprendizaje"],
                                   weight_decay=1e-4)
    xp = torch.tensor(escala.transform(x_p), dtype=torch.float32)
    for _ in range(int(ajustes["epocas"])):
        red.train()
        optimizador.zero_grad()
        perdida = torch.nn.functional.l1_loss(red(xt), yt)
        perdida.backward()
        optimizador.step()
    red.eval()
    with torch.no_grad():
        return red(xp).numpy().ravel() * desvio + media


def _aristas(vecinas):
    import torch

    origen = [i for i, lista in enumerate(vecinas) for _ in lista]
    destino = [j for lista in vecinas for j in lista]
    return torch.tensor([origen, destino], dtype=torch.long)


class _SageManual:
    """GraphSAGE escrito a mano: cada zona combina sus datos (W₁) con el promedio de sus vecinas (W₂)."""

    @staticmethod
    def construir(entrada, ocultas, capas, vecinas):
        import torch

        n = len(vecinas)
        filas = [i for i, lista in enumerate(vecinas) for _ in lista]
        columnas = [j for lista in vecinas for j in lista]
        grado = np.array([max(len(lista), 1) for lista in vecinas], dtype=np.float32)
        valores = torch.tensor(1.0 / grado[filas], dtype=torch.float32)
        promedio = torch.sparse_coo_tensor(torch.tensor([filas, columnas]), valores, (n, n),
                                           check_invariants=True)

        class Red(torch.nn.Module):
            def __init__(self):
                super().__init__()
                tamanos = [entrada] + [ocultas] * capas
                self.propio = torch.nn.ModuleList(
                    torch.nn.Linear(a, b) for a, b in zip(tamanos[:-1], tamanos[1:]))
                self.vecinas = torch.nn.ModuleList(
                    torch.nn.Linear(a, b, bias=False) for a, b in zip(tamanos[:-1], tamanos[1:]))
                self.salida = torch.nn.Linear(ocultas, 1)
                self.apagado = torch.nn.Dropout(0.1)

            def forward(self, x, _aristas=None):
                for propio, de_vecinas in zip(self.propio, self.vecinas):
                    x = self.apagado(torch.relu(propio(x) + de_vecinas(torch.sparse.mm(promedio, x))))
                return self.salida(x)

        return Red()


def _red_de_grafos(problema: Problema, entrenamiento: np.ndarray, tipo: str, capas: int,
                   manual: bool = False, epocas: int = 400) -> np.ndarray:
    """Entrena la red de grafos con las zonas de entrenamiento y predice todas las zonas."""
    import torch

    _semilla()
    x_base = problema.x
    escala = StandardScaler().fit(x_base[entrenamiento])
    x = torch.tensor(escala.transform(x_base), dtype=torch.float32)
    y = problema.y
    media, desvio = y[entrenamiento].mean(), y[entrenamiento].std() or 1.0
    yt = torch.tensor((y - media) / desvio, dtype=torch.float32)[:, None]
    mascara = torch.zeros(len(y), dtype=torch.bool)
    mascara[entrenamiento] = True
    aristas = _aristas(problema.vecinas)
    if manual:
        red = _SageManual.construir(x.shape[1], 32, capas, problema.vecinas)
    else:
        from torch_geometric.nn import GCNConv, SAGEConv

        capa = SAGEConv if tipo == "sage" else GCNConv

        class Red(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.capas = torch.nn.ModuleList(
                    capa(x.shape[1] if k == 0 else 32, 32) for k in range(capas))
                self.salida = torch.nn.Linear(32, 1)
                self.apagado = torch.nn.Dropout(0.1)

            def forward(self, entrada, e):
                for c in self.capas:
                    entrada = self.apagado(torch.relu(c(entrada, e)))
                return self.salida(entrada)

        red = Red()
    optimizador = torch.optim.Adam(red.parameters(), lr=0.01, weight_decay=5e-4)
    for _ in range(epocas):
        red.train()
        optimizador.zero_grad()
        perdida = torch.nn.functional.l1_loss(red(x, aristas)[mascara], yt[mascara])
        perdida.backward()
        optimizador.step()
    red.eval()
    with torch.no_grad():
        return red(x, aristas).numpy().ravel() * desvio + media


def _predecir(modelo: str, problema: Problema, entrenamiento: np.ndarray, prueba: np.ndarray,
              ajustes: dict | None = None) -> np.ndarray:
    y = problema.y
    mascara = np.zeros(len(y), bool)
    mascara[entrenamiento] = True
    rezago = _rezago(y, problema.vecinas, mascara)
    x = np.c_[problema.x, rezago]
    ajustes = {**_ajustes_defecto(modelo), **(ajustes or {})}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if modelo == "referencia":
            return rezago[prueba]
        if modelo == "bosque":
            return RandomForestRegressor(**ajustes, random_state=SEMILLA_CURSO, n_jobs=-1).fit(
                x[entrenamiento], y[entrenamiento]).predict(x[prueba])
        if modelo == "xgboost":
            from xgboost import XGBRegressor

            return XGBRegressor(**ajustes, random_state=SEMILLA_CURSO, n_jobs=4).fit(
                x[entrenamiento], y[entrenamiento]).predict(x[prueba])
        if modelo == "procesos_gaussianos":
            from sklearn.gaussian_process import GaussianProcessRegressor
            from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
            from sklearn.pipeline import make_pipeline

            nucleo = ConstantKernel(1.0) * RBF([1.0] * x.shape[1]) + WhiteKernel()
            return make_pipeline(StandardScaler(), GaussianProcessRegressor(
                nucleo, normalize_y=True, random_state=SEMILLA_CURSO)).fit(
                x[entrenamiento], y[entrenamiento]).predict(x[prueba])
        if modelo == "red_neuronal":
            return _red_neuronal(x[entrenamiento], y[entrenamiento], x[prueba], ajustes)
        if modelo in ("grafo_gcn", "grafo_sage"):
            tipo = "gcn" if modelo == "grafo_gcn" else "sage"
            return _red_de_grafos(problema, entrenamiento, tipo, 1)[prueba]
    raise ErrorGeoIA(f"Modelo '{modelo}' no válido. Use uno de: {', '.join(MODELOS)}.")


def _nota(modelo, problema, particion, ajustes=None) -> tuple[float, np.ndarray]:
    """Error medio absoluto en la validación y la predicción fuera de pliegue de cada zona."""
    fuera = np.full(len(problema.zonas), np.nan)
    for entrenamiento, prueba in particion:
        fuera[prueba] = _predecir(modelo, problema, entrenamiento, prueba, ajustes)
    return float(np.mean(np.abs(fuera - problema.y))), fuera


# ---------------------------------------------------------------------------
# 9.3 · La competencia con la nota honesta
# ---------------------------------------------------------------------------


def _competencia(problema: Problema, modelos: tuple[str, ...], afinados: bool) -> pd.DataFrame:
    filas, fuera_espacial = [], {}
    particiones = {t: pliegues(problema, t) for t in ("aleatoria", "espacial")}
    for modelo in modelos:
        if modelo not in MODELOS:
            raise ErrorGeoIA(f"Modelo '{modelo}' no válido. Use uno de: {', '.join(MODELOS)}.")
        ajustes = _AJUSTES_AFINADOS.get((modelo, problema.nombre)) if afinados else None
        inicio = time.perf_counter()
        aleatoria, _ = _nota(modelo, problema, particiones["aleatoria"], ajustes)
        espacial, fuera = _nota(modelo, problema, particiones["espacial"], ajustes)
        fuera_espacial[modelo] = fuera
        filas.append({"modelo": modelo, "nombre": MODELOS[modelo], "aleatoria": aleatoria,
                      "espacial": espacial, "diferencia": espacial - aleatoria,
                      "afinado": ajustes is not None,
                      "segundos": time.perf_counter() - inicio})
    tabla = pd.DataFrame(filas).sort_values("espacial").reset_index(drop=True)
    tabla.attrs = {
        "ganador_espacial": str(tabla.iloc[0]["modelo"]),
        "ganador_aleatoria": str(tabla.sort_values("aleatoria").iloc[0]["modelo"]),
        "pliegues": PLIEGUES, "unidad": problema.unidad, "problema": problema.nombre,
        "fuera_de_pliegue": fuera_espacial,
        "error_media": float(np.mean(np.abs(problema.y - problema.y.mean()))),
    }
    return tabla


@functools.lru_cache(maxsize=16)
def _competencia_parroquias(categoria, modelos, afinados):
    return _competencia(_problema_parroquias(categoria), modelos, afinados)


def competencia(categoria: str = "seguridad", modelos: list[str] | None = None,
                afinados: bool = False) -> pd.DataFrame:
    """La competencia: todos los modelos con la nota aleatoria y con la nota honesta (espacial).

    Validación cruzada de 5 pliegues: al azar, y agrupando por provincia (ninguna provincia está
    a la vez en entrenamiento y prueba). Misma partición para todos los modelos.

    Devuelve:
        Una fila por modelo con ``aleatoria``, ``espacial`` (error medio absoluto, en
        emergencias por 1 000 habitantes), ``diferencia`` y ``segundos``, ordenada por la nota
        espacial. ``attrs``: ``ganador_espacial``, ``ganador_aleatoria`` y ``error_media`` (el
        error de predecir siempre el promedio).

    Ejemplo:
        >>> tabla = competencia(modelos=["referencia", "xgboost"])
        >>> bool((tabla["espacial"] >= tabla["aleatoria"]).all())
        True
    """
    _validar_categoria(categoria)
    elegidos = tuple(modelos) if modelos else tuple(MODELOS)
    tabla = _competencia_parroquias(categoria, elegidos, bool(afinados)).copy()
    tabla.attrs = dict(_competencia_parroquias(categoria, elegidos, bool(afinados)).attrs)
    return tabla


# ---------------------------------------------------------------------------
# 9.4 · Optuna
# ---------------------------------------------------------------------------


def _espacio(prueba, modelo: str) -> dict:
    if modelo == "bosque":
        return {"n_estimators": prueba.suggest_int("n_estimators", 100, 500, step=50),
                "min_samples_leaf": prueba.suggest_int("min_samples_leaf", 1, 20),
                "max_features": prueba.suggest_float("max_features", 0.3, 1.0)}
    if modelo == "xgboost":
        return {"n_estimators": prueba.suggest_int("n_estimators", 100, 600, step=50),
                "learning_rate": prueba.suggest_float("learning_rate", 0.01, 0.2, log=True),
                "max_depth": prueba.suggest_int("max_depth", 2, 8),
                "subsample": prueba.suggest_float("subsample", 0.5, 1.0),
                "min_child_weight": prueba.suggest_int("min_child_weight", 1, 20)}
    return {"neuronas": prueba.suggest_categorical("neuronas", [16, 32, 64]),
            "tasa_aprendizaje": prueba.suggest_float("tasa_aprendizaje", 0.001, 0.05, log=True),
            "epocas": prueba.suggest_int("epocas", 100, 500, step=50),
            "dropout": prueba.suggest_float("dropout", 0.0, 0.4)}


@functools.lru_cache(maxsize=16)
def _afinar(modelo: str, categoria: str, pruebas: int) -> dict:
    import optuna

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    problema = _problema_parroquias(categoria)
    particion = pliegues(problema, "espacial")
    defecto = _ajustes_defecto(modelo)
    nota_defecto, _ = _nota(modelo, problema, particion, defecto)
    estudio = optuna.create_study(direction="minimize",
                                  sampler=optuna.samplers.TPESampler(seed=SEMILLA_CURSO))
    estudio.enqueue_trial(defecto)                        # la primera prueba: nunca empeora
    inicio = time.perf_counter()
    estudio.optimize(lambda p: _nota(modelo, problema, particion, _espacio(p, modelo))[0],
                     n_trials=pruebas)
    mejores = {**defecto, **estudio.best_params}
    _AJUSTES_AFINADOS[(modelo, problema.nombre)] = mejores
    historia = pd.DataFrame({"prueba": [t.number + 1 for t in estudio.trials],
                             "nota": [t.value for t in estudio.trials]})
    historia["mejor_hasta_aqui"] = historia["nota"].cummin()
    return {"modelo": modelo, "nombre": MODELOS[modelo], "pruebas": pruebas,
            "nota_defecto": nota_defecto, "nota_afinada": float(estudio.best_value),
            "mejores_ajustes": mejores, "historia": historia,
            "segundos": time.perf_counter() - inicio}


def afinar(modelo: Literal["bosque", "xgboost", "red_neuronal"] = "xgboost",
           categoria: str = "seguridad", pruebas: int = 20) -> dict:
    """Afina un modelo con Optuna usando la nota **espacial** (la honesta).

    La primera prueba es la configuración por defecto, así que el resultado nunca empeora.
    Después, ``competencia(afinados=True)`` usa los ajustes ganadores.

    Devuelve:
        Dict con ``nota_defecto``, ``nota_afinada``, ``mejores_ajustes``, ``historia`` (nota de
        cada prueba y la mejor hasta ese momento) y ``segundos``.

    Ejemplo:
        >>> r = afinar("xgboost", pruebas=5)
        >>> r["nota_afinada"] <= r["nota_defecto"]
        True
    """
    if modelo not in AFINABLES:
        raise ErrorGeoIA(f"Solo se afinan: {', '.join(AFINABLES)}.")
    if not 2 <= int(pruebas) <= 100:
        raise ErrorGeoIA("El número de pruebas debe estar entre 2 y 100.")
    _validar_categoria(categoria)
    resultado = _afinar(modelo, categoria, int(pruebas))
    _AJUSTES_AFINADOS[(modelo, _problema_parroquias(categoria).nombre)] = resultado["mejores_ajustes"]
    return {**resultado, "historia": resultado["historia"].copy()}


def grafico_optuna(resultado: dict) -> plt.Figure:
    """La historia de Optuna: la nota de cada prueba y la mejor hasta ese momento."""
    historia = resultado["historia"]
    figura, ejes = plt.subplots(figsize=(7, 4))
    ejes.scatter(historia["prueba"], historia["nota"], s=18, color="#999", label="cada prueba")
    ejes.step(historia["prueba"], historia["mejor_hasta_aqui"], where="post", color="#d7191c",
              lw=2, label="la mejor hasta aquí")
    ejes.axhline(resultado["nota_defecto"], ls="--", color="#2c7bb6", lw=1,
                 label="configuración por defecto")
    ejes.set_xlabel("Prueba de Optuna")
    ejes.set_ylabel("Error con la nota espacial")
    ejes.set_title(f"Optuna afina {resultado['nombre']}")
    ejes.legend()
    figura.tight_layout()
    plt.close(figura)
    return figura


# ---------------------------------------------------------------------------
# 9.5 · SHAP
# ---------------------------------------------------------------------------


@functools.lru_cache(maxsize=16)
def _shap(problema_nombre: str, modelo: str):
    import shap

    problema = _PROBLEMAS[problema_nombre]()
    if modelo not in ARBOLES:
        raise ErrorGeoIA("SHAP con árboles: use 'bosque' o 'xgboost'.")
    y = problema.y
    todos = np.ones(len(y), bool)
    x = np.c_[problema.x, _rezago(y, problema.vecinas, todos)]
    ajustes = _ajustes_defecto(modelo)          # SHAP con la configuración por defecto: estable
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if modelo == "bosque":
            ajustado = RandomForestRegressor(**ajustes, random_state=SEMILLA_CURSO, n_jobs=-1).fit(x, y)
        else:
            from xgboost import XGBRegressor

            ajustado = XGBRegressor(**ajustes, random_state=SEMILLA_CURSO, n_jobs=4).fit(x, y)
        explicacion = shap.TreeExplainer(ajustado)(x)
    columnas = [*problema.columnas, "rezago"]
    return problema, ajustado, x, explicacion, columnas


_PROBLEMAS: dict = {}


def _registrar(problema: Problema) -> Problema:
    _PROBLEMAS.setdefault(problema.nombre, lambda p=problema: p)
    return problema


def _explicacion(categoria: str, modelo: str):
    problema = _registrar(_problema_parroquias(categoria))
    return _shap(problema.nombre, modelo)


def explicar(modelo: Literal["bosque", "xgboost"] = "xgboost",
             categoria: str = "seguridad") -> pd.DataFrame:
    """Importancia global con SHAP: cuánto mueve cada variable la predicción, en promedio.

    Ejemplo:
        >>> explicar().iloc[0]["variable"] in NOMBRES_VARIABLES.values()
        True
    """
    _validar_categoria(categoria)
    _, _, _, explicacion, columnas = _explicacion(categoria, modelo)
    tabla = pd.DataFrame({"variable": [NOMBRES_VARIABLES[c] for c in columnas],
                          "importancia": np.abs(explicacion.values).mean(axis=0)})
    tabla = tabla.sort_values("importancia", ascending=False).reset_index(drop=True)
    tabla.attrs = {"advertencia": ADVERTENCIA_SHAP, "modelo": MODELOS[modelo]}
    return tabla


def _buscar_zona(problema: Problema, zona: str) -> int:
    zonas = problema.zonas
    texto = str(zona).strip()
    coincide = zonas.index[zonas[problema.clave].astype(str) == texto]
    if len(coincide) == 0 and "nombre_visible" in zonas:
        normalizado = go._normalizar(texto)
        nombres = zonas["nombre_visible"].astype(str).map(go._normalizar)
        coincide = zonas.index[nombres == normalizado]
        if len(coincide) == 0:
            coincide = zonas.index[nombres.str.contains(normalizado, regex=False)]
    if len(coincide) == 0:
        raise ErrorGeoIA(f"No encontré '{zona}'. Use el código ({problema.clave}) o el nombre.")
    return int(coincide[0])


def _explicar_fila(problema, ajustado, x, explicacion, columnas, i, modelo) -> dict:
    aportes = pd.DataFrame({"variable": [NOMBRES_VARIABLES[c] for c in columnas],
                            "valor": x[i], "aporte": explicacion.values[i]})
    aportes = aportes.reindex(aportes["aporte"].abs().sort_values(ascending=False).index)
    base = float(np.ravel(explicacion.base_values)[i])
    prediccion = float(ajustado.predict(x[i:i + 1])[0])
    sube = aportes[aportes["aporte"] > 0].head(2)["variable"].tolist()
    baja = aportes[aportes["aporte"] < 0].head(2)["variable"].tolist()
    nombre = problema.zonas.iloc[i].get("nombre_visible", problema.zonas.iloc[i].get("nombre", ""))
    texto = (f"{nombre}: el modelo ({MODELOS[modelo]}) predice {_n(prediccion)} "
             f"{problema.unidad} (el promedio es {_n(base)}). Lo que más la sube: "
             f"{', '.join(sube) or 'nada'}; lo que más la baja: {', '.join(baja) or 'nada'}. "
             + ADVERTENCIA_SHAP)
    return {"zona": str(problema.zonas.iloc[i][problema.clave]), "nombre": str(nombre),
            "real": float(problema.y[i]), "prediccion": prediccion, "valor_base": base,
            "aportes": aportes.reset_index(drop=True), "interpretacion": texto}


def explicar_zona(zona: str, modelo: Literal["bosque", "xgboost"] = "xgboost",
                  categoria: str = "seguridad") -> dict:
    """Explica con SHAP la predicción de una parroquia: qué variables la suben y cuáles la bajan.

    Parámetros:
        zona: código DPA de 6 dígitos o nombre de la parroquia.

    Devuelve:
        Dict con ``prediccion``, ``valor_base``, ``real``, ``aportes`` (variable, valor y aporte,
        de mayor a menor) e ``interpretacion``. ``valor_base`` + la suma de los aportes =
        ``prediccion``.

    Ejemplo:
        >>> r = explicar_zona("170150")
        >>> abs(r["valor_base"] + r["aportes"]["aporte"].sum() - r["prediccion"]) < 0.01
        True
    """
    _validar_categoria(categoria)
    problema, ajustado, x, explicacion, columnas = _explicacion(categoria, modelo)
    return _explicar_fila(problema, ajustado, x, explicacion, columnas,
                          _buscar_zona(problema, zona), modelo)


def grafico_explicacion(resultado: dict) -> plt.Figure:
    """Cascada de SHAP: del valor base a la predicción, variable por variable."""
    aportes = resultado["aportes"].iloc[::-1]
    figura, ejes = plt.subplots(figsize=(7.5, 4.5))
    colores = np.where(aportes["aporte"] >= 0, "#d7191c", "#2c7bb6")
    ejes.barh(aportes["variable"], aportes["aporte"], color=colores)
    ejes.axvline(0, color="#555", lw=1)
    ejes.set_xlabel("Aporte a la predicción (sube en rojo, baja en azul)")
    ejes.set_title(f"{resultado['nombre']}: base {resultado['valor_base']:.1f} → "
                   f"predicción {resultado['prediccion']:.1f}")
    figura.tight_layout()
    plt.close(figura)
    return figura


def comparar_shap(categoria: str = "seguridad") -> pd.DataFrame:
    """Importancia SHAP de random forest y XGBoost, lado a lado: ¿explican lo mismo?"""
    bosque = explicar("bosque", categoria).set_index("variable")["importancia"]
    xgb = explicar("xgboost", categoria).set_index("variable")["importancia"]
    tabla = pd.DataFrame({"Random forest": bosque, "XGBoost": xgb})
    tabla["puesto random forest"] = tabla["Random forest"].rank(ascending=False).astype(int)
    tabla["puesto XGBoost"] = tabla["XGBoost"].rank(ascending=False).astype(int)
    return tabla.sort_values("XGBoost", ascending=False)


def mapa_shap(variable: str = "rezago", modelo: Literal["bosque", "xgboost"] = "xgboost",
              categoria: str = "seguridad") -> folium.Map:
    """Mapa del aporte SHAP de una variable en cada parroquia (rojo sube, azul baja)."""
    _validar_categoria(categoria)
    problema, _, _, explicacion, columnas = _explicacion(categoria, modelo)
    if variable not in columnas:
        raise ErrorGeoIA(f"Variable '{variable}' no válida. Use una de: {', '.join(columnas)}.")
    zonas = problema.zonas[["codigo_parroquia", "nombre_visible", "canton", "tasa",
                            "geometry"]].copy()
    zonas["aporte"] = explicacion.values[:, columnas.index(variable)].round(2)
    limite = float(np.abs(zonas["aporte"]).max()) or 1.0
    return zonas.explore(column="aporte", cmap="RdBu_r", vmin=-limite, vmax=limite,
                         tiles="OpenStreetMap", style_kwds={"weight": 0.2, "color": "#666"},
                         legend_kwds={"caption": f"Aporte SHAP de «{NOMBRES_VARIABLES[variable]}»"},
                         tooltip=["nombre_visible", "canton", "tasa", "aporte"])


# ---------------------------------------------------------------------------
# 9.6 y 9.7 · Redes neuronales
# ---------------------------------------------------------------------------


def curva_aprendizaje(categoria: str = "seguridad", epocas: int = EPOCAS) -> plt.Figure:
    """La red neuronal aprendiendo: error de entrenamiento y de prueba (espacial) por época."""
    import torch

    _validar_categoria(categoria)
    problema = _problema_parroquias(categoria)
    entrenamiento, prueba = pliegues(problema, "espacial")[0]
    y = problema.y
    mascara = np.zeros(len(y), bool)
    mascara[entrenamiento] = True
    x = np.c_[problema.x, _rezago(y, problema.vecinas, mascara)]
    _semilla()
    escala = StandardScaler().fit(x[entrenamiento])
    media, desvio = y[entrenamiento].mean(), y[entrenamiento].std()
    xe = torch.tensor(escala.transform(x[entrenamiento]), dtype=torch.float32)
    xp = torch.tensor(escala.transform(x[prueba]), dtype=torch.float32)
    ye = torch.tensor((y[entrenamiento] - media) / desvio, dtype=torch.float32)[:, None]
    red = torch.nn.Sequential(torch.nn.Linear(xe.shape[1], 32), torch.nn.ReLU(),
                              torch.nn.Dropout(0.1), torch.nn.Linear(32, 16), torch.nn.ReLU(),
                              torch.nn.Linear(16, 1))
    optimizador = torch.optim.Adam(red.parameters(), lr=0.01, weight_decay=1e-4)
    errores_e, errores_p = [], []
    for _ in range(epocas):
        red.train()
        optimizador.zero_grad()
        perdida = torch.nn.functional.l1_loss(red(xe), ye)
        perdida.backward()
        optimizador.step()
        red.eval()
        with torch.no_grad():
            errores_e.append(float(perdida) * desvio)
            errores_p.append(float(np.mean(np.abs(red(xp).numpy().ravel() * desvio + media
                                                  - y[prueba]))))
    figura, ejes = plt.subplots(figsize=(7, 4))
    ejes.plot(errores_e, label="entrenamiento", color="#2c7bb6")
    ejes.plot(errores_p, label="prueba (provincias que no vio)", color="#d7191c")
    ejes.set_xlabel("Época (vueltas completas a los datos)")
    ejes.set_ylabel(f"Error medio ({problema.unidad})")
    ejes.set_title("Red neuronal: cómo aprende")
    ejes.legend()
    figura.tight_layout()
    plt.close(figura)
    return figura


@functools.lru_cache(maxsize=16)
def _grafos(categoria: str, capas: int, tipo: str, manual: bool):
    problema = _problema_parroquias(categoria)
    inicio = time.perf_counter()
    fuera = np.full(len(problema.zonas), np.nan)
    for entrenamiento, prueba in pliegues(problema, "espacial"):
        fuera[prueba] = _red_de_grafos(problema, entrenamiento, tipo, capas, manual)[prueba]
    completa = _red_de_grafos(problema, np.arange(len(problema.zonas)), tipo, capas, manual)
    return problema, fuera, completa, time.perf_counter() - inicio


def red_de_grafos(capas: int = 1, tipo: Literal["sage", "gcn"] = "sage", manual: bool = False,
                  categoria: str = "seguridad") -> gpd.GeoDataFrame:
    """Red neuronal de grafos sobre las parroquias: cada una "escucha" a sus vecinas.

    - ``tipo="sage"`` (GraphSAGE): combina los datos propios con el promedio de las vecinas.
    - ``tipo="gcn"``: promedia la parroquia con sus vecinas (diluye los datos propios).
    - ``manual=True``: la versión de GraphSAGE escrita a mano en torch (sin torch_geometric).

    Devuelve:
        GeoDataFrame de parroquias con ``prediccion`` (entrenada con todas) y
        ``prediccion_honesta`` (fuera de pliegue, con la validación espacial). ``attrs``:
        ``error_espacial`` y ``segundos``.

    Ejemplo:
        >>> red_de_grafos().attrs["error_espacial"] < 45
        True
    """
    _validar_categoria(categoria)
    if capas not in (1, 2, 3):
        raise ErrorGeoIA("Las capas deben ser 1, 2 o 3.")
    if tipo not in ("sage", "gcn"):
        raise ErrorGeoIA("El tipo debe ser 'sage' (GraphSAGE) o 'gcn'.")
    if manual and tipo != "sage":
        raise ErrorGeoIA("La versión manual es GraphSAGE: use tipo='sage'.")
    problema, fuera, completa, segundos = _grafos(categoria, int(capas), tipo, bool(manual))
    zonas = problema.zonas[["codigo_parroquia", "nombre_visible", "canton", "provincia", "tasa",
                            "geometry"]].copy()
    zonas["prediccion"] = completa
    zonas["prediccion_honesta"] = fuera
    zonas.attrs = {"error_espacial": float(np.mean(np.abs(fuera - problema.y))),
                   "segundos": segundos, "capas": capas, "tipo": tipo, "manual": manual}
    return zonas


def riesgo_por_vecindad(zona: str, categoria: str = "seguridad") -> dict:
    """La tasa de una parroquia frente a la de sus vecinas y lo que predice la red de grafos.

    Ejemplo:
        >>> "vecinas" in riesgo_por_vecindad("170150")["interpretacion"]
        True
    """
    _validar_categoria(categoria)
    problema = _problema_parroquias(categoria)
    i = _buscar_zona(problema, zona)
    grafos = red_de_grafos(categoria=categoria)
    vecinas = problema.vecinas[i]
    tasa_vecinas = float(np.mean(problema.y[vecinas])) if vecinas else float("nan")
    fila = problema.zonas.iloc[i]
    honesta = float(grafos["prediccion_honesta"].iloc[i])
    nivel = ("más alta" if fila["tasa"] > tasa_vecinas * 1.2 else
             "más baja" if fila["tasa"] < tasa_vecinas * 0.8 else "parecida")
    texto = (f"{fila['nombre_visible']} ({fila['canton']}): tasa real de {_n(fila['tasa'])} "
             f"{problema.unidad}; sus {len(vecinas)} vecinas promedian {_n(tasa_vecinas)}, así "
             f"que está {nivel} que su vecindario. La red de grafos, sin haber visto su "
             f"provincia, estima {_n(honesta)}. Datos reales del ECU 911 (2022) y del Censo 2022.")
    return {"zona": str(fila["codigo_parroquia"]), "nombre": str(fila["nombre_visible"]),
            "tasa": float(fila["tasa"]), "tasa_vecinas": tasa_vecinas,
            "vecinas": [str(problema.zonas.iloc[j]["nombre_visible"]) for j in vecinas],
            "prediccion_red_grafos": honesta, "interpretacion": texto}


def mapa_prediccion(resultado: gpd.GeoDataFrame,
                    columna: Literal["prediccion", "prediccion_honesta", "tasa"] = "prediccion_honesta"
                    ) -> folium.Map:
    """Mapa de la tasa real o de una predicción por parroquia."""
    if columna not in resultado:
        raise ErrorGeoIA(f"La columna '{columna}' no está en el resultado.")
    datos = resultado[[c for c in ("nombre_visible", "canton", "tasa", "prediccion",
                                   "prediccion_honesta") if c in resultado] + ["geometry"]].copy()
    for c in ("tasa", "prediccion", "prediccion_honesta"):
        if c in datos:
            datos[c] = datos[c].round(1)
    return datos.explore(column=columna, scheme="quantiles", k=5, cmap="YlOrRd",
                         tiles="OpenStreetMap", style_kwds={"weight": 0.2, "color": "#666"},
                         legend_kwds={"caption": columna.replace("_", " ")})


# ---------------------------------------------------------------------------
# Caso de negocio: ventas reales por tienda en Iowa
# ---------------------------------------------------------------------------


def _leer_iowa(anio: int = 2025) -> tuple[pd.DataFrame, pd.DataFrame]:
    ventas = CARPETA_IOWA / f"ventas_tiendas_{anio}.csv"
    poblacion = CARPETA_IOWA / "poblacion_condados.csv"
    if not ventas.exists() or not poblacion.exists():
        raise ErrorGeoIA("Faltan las ventas de Iowa. Vienen con el repositorio; si las borró, "
                         "vuelva a generarlas con: python scripts/descargar_iowa.py")
    tiendas = pd.read_csv(ventas, dtype={"numero_tienda": str, "codigo_postal": str, "fips": str})
    if "latitud" not in tiendas:
        raise ErrorGeoIA("Las tiendas de Iowa no están ubicadas: corra "
                         "python scripts/descargar_iowa.py (sin --sin-geocodificar).")
    return tiendas, pd.read_csv(poblacion, dtype={"fips": str})


def cargar_tiendas_iowa(anio: int = 2025) -> gpd.GeoDataFrame:
    """Las tiendas de licor de Iowa con sus ventas anuales reales y su ubicación (EPSG:4326).

    Ejemplo:
        >>> len(cargar_tiendas_iowa()) > 2000  # doctest: +SKIP
        True
    """
    tiendas, _ = _leer_iowa(anio)
    tiendas = tiendas.dropna(subset=["latitud", "longitud"])
    tiendas = tiendas[tiendas["ventas_usd"] > 0]
    capa = gpd.GeoDataFrame(tiendas, geometry=gpd.points_from_xy(tiendas.longitud, tiendas.latitud),
                            crs=EPSG_GUARDAR).reset_index(drop=True)
    capa.attrs = {"origen": "real", "fuente": "Iowa Data Hub (CC BY 4.0) y Censo de EE. UU."}
    return capa


def _cadena(nombre: str) -> str:
    texto = str(nombre).upper()
    for cadena in CADENAS:
        if cadena in texto:
            return {"WALMART": "WAL-MART", "QUIKTRIP": "QUIK TRIP"}.get(cadena, cadena)
    return "independiente"


@functools.lru_cache(maxsize=2)
def _problema_tiendas(anio: int = 2025) -> Problema:
    tiendas = cargar_tiendas_iowa(anio)
    _, poblacion = _leer_iowa(anio)
    en_metros = tiendas.to_crs(EPSG_IOWA)
    xy = np.c_[en_metros.geometry.x, en_metros.geometry.y]
    arbol = cKDTree(xy)
    tiendas["este_km"] = xy[:, 0] / 1000
    tiendas["norte_km"] = xy[:, 1] / 1000
    pob = poblacion.set_index("fips")["poblacion_2024"]
    tiendas["log_poblacion_condado"] = np.log1p(tiendas["fips"].map(pob).fillna(pob.median()))
    tiendas["competidores_5km"] = [len(v) - 1 for v in arbol.query_ball_point(xy, 5000)]
    tiendas["cadena"] = tiendas["nombre"].map(_cadena)
    tiendas["es_cadena"] = (tiendas["cadena"] != "independiente").astype(int)
    tiendas["tiendas_en_ciudad"] = tiendas.groupby("ciudad")["numero_tienda"].transform("count")
    tiendas["log_ventas"] = np.log10(tiendas["ventas_usd"])
    _, cercanas = arbol.query(xy, k=6)
    vecinas = [list(fila[1:]) for fila in cercanas]
    columnas = ["este_km", "norte_km", "log_poblacion_condado", "competidores_5km", "es_cadena",
                "tiendas_en_ciudad"]
    tiendas.attrs = {"origen": "real", "fuente": "Iowa Data Hub (CC BY 4.0), Censo de EE. UU."}
    problema = Problema(f"tiendas de Iowa · {anio}", tiendas, columnas, "log_ventas", vecinas,
                        tiendas["fips"].to_numpy(), "log10 de las ventas en USD", "numero_tienda")
    return _registrar(problema)


def tabla_tiendas(anio: int = 2025) -> gpd.GeoDataFrame:
    """Las tiendas de Iowa con sus variables: población del condado, competidores a menos de 5 km,
    cadena y tiendas en la misma ciudad. El objetivo es el log10 de las ventas anuales."""
    return _problema_tiendas(anio).zonas.copy()


@functools.lru_cache(maxsize=2)
def _competencia_tiendas_cache(anio: int):
    modelos = ("referencia", "bosque", "xgboost", "procesos_gaussianos", "red_neuronal",
               "grafo_sage")
    return _competencia(_problema_tiendas(anio), modelos, False)


def competencia_tiendas(anio: int = 2025) -> pd.DataFrame:
    """La competencia con las tiendas de Iowa: validación aleatoria frente a espacial por condado."""
    tabla = _competencia_tiendas_cache(anio)
    copia = tabla.copy()
    copia.attrs = dict(tabla.attrs)
    return copia


def explicar_tienda(numero_tienda: str, modelo: Literal["bosque", "xgboost"] = "xgboost",
                    anio: int = 2025) -> dict:
    """Explica con SHAP por qué una tienda de Iowa vende lo que vende (según el modelo)."""
    problema = _problema_tiendas(anio)
    _, ajustado, x, explicacion, columnas = _shap(problema.nombre, modelo)
    resultado = _explicar_fila(problema, ajustado, x, explicacion, columnas,
                               _buscar_zona(problema, numero_tienda), modelo)
    resultado["ventas_usd"] = float(10 ** resultado["real"])
    resultado["ventas_predichas_usd"] = float(10 ** resultado["prediccion"])
    return resultado


def ventas_por_cadena(anio: int = 2025) -> pd.DataFrame:
    """Tiendas y ventas totales por cadena (las independientes juntas)."""
    tiendas = tabla_tiendas(anio)
    tabla = (tiendas.groupby("cadena").agg(tiendas=("numero_tienda", "count"),
                                           ventas_usd=("ventas_usd", "sum"),
                                           mediana_por_tienda=("ventas_usd", "median"))
             .sort_values("ventas_usd", ascending=False).reset_index())
    return tabla


def mapa_tiendas(anio: int = 2025) -> folium.Map:
    """Las tiendas de Iowa en el mapa, con el tamaño y el color según sus ventas."""
    tiendas = tabla_tiendas(anio)
    datos = tiendas[["numero_tienda", "nombre", "ciudad", "cadena", "ventas_usd", "log_ventas",
                     "geometry"]].copy()
    datos["ventas_usd"] = datos["ventas_usd"].round(0)
    return datos.explore(column="log_ventas", cmap="viridis", tiles="OpenStreetMap",
                         marker_kwds={"radius": 4}, style_kwds={"stroke": False,
                                                                "fillOpacity": 0.8},
                         legend_kwds={"caption": "Ventas 2025 (log10 de USD)"},
                         tooltip=["nombre", "ciudad", "cadena", "ventas_usd"])


# ---------------------------------------------------------------------------
# Taller
# ---------------------------------------------------------------------------

#: Preguntas del taller (con revisión ✔/✘/pendiente, sin revelar el valor).
PREGUNTAS_TALLER = {
    "taller_1": "Con la nota espacial (categoría seguridad), ¿qué modelo gana? Responda con su "
                "clave: \"referencia\", \"bosque\", \"xgboost\", \"procesos_gaussianos\", "
                "\"red_neuronal\", \"grafo_gcn\" o \"grafo_sage\".",
    "taller_2": "¿Cuántos puntos empeora XGBoost al pasar de la nota aleatoria a la espacial?",
    "taller_3": "Según SHAP (XGBoost), ¿cuál es la variable más importante? Escríbala como aparece "
                "en la tabla de gm.explicar().",
    "taller_4": "¿Con cuántas capas (1, 2 o 3) la red GraphSAGE tiene el menor error espacial?",
    "taller_5": "En Iowa, ¿qué cadena suma más ventas en 2025? (no cuente las independientes)",
}
_TOLERANCIA_TALLER = {"taller_2": 0.3, "taller_4": 0}


@functools.lru_cache(maxsize=1)
def _respuestas_taller() -> dict:
    tabla = competencia().set_index("modelo")
    capas = {k: red_de_grafos(capas=k).attrs["error_espacial"] for k in (1, 2, 3)}
    cadenas = ventas_por_cadena()
    return {
        "taller_1": competencia().attrs["ganador_espacial"],
        "taller_2": float(tabla.loc["xgboost", "diferencia"]),
        "taller_3": explicar().iloc[0]["variable"],
        "taller_4": min(capas, key=capas.get),
        "taller_5": cadenas[cadenas["cadena"] != "independiente"].iloc[0]["cadena"],
    }


def revisar(ejercicio: str, respuesta) -> bool | None:
    """Revisa una respuesta del taller: ✔, ✘ o "pendiente", sin revelar el valor.

    Ejemplo:
        >>> revisar("taller_1", None)  # doctest: +SKIP
    """
    return go._revisar_con(PREGUNTAS_TALLER, _respuestas_taller, _TOLERANCIA_TALLER,
                           ejercicio, respuesta)


__all__ = [
    "ADVERTENCIA_SHAP", "CATEGORIAS", "MODELOS", "NOMBRES_VARIABLES", "PREGUNTAS_TALLER",
    "Problema", "VARIABLES", "afinar", "cargar_tiendas_iowa", "comparar_shap", "competencia",
    "competencia_tiendas", "curva_aprendizaje", "explicar", "explicar_tienda", "explicar_zona",
    "grafico_explicacion", "grafico_optuna", "mapa_prediccion", "mapa_shap", "mapa_tiendas",
    "pliegues", "red_de_grafos", "revisar", "riesgo_por_vecindad", "tabla_parroquias",
    "tabla_tiendas", "ventas_por_cadena",
]
