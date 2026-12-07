"""Pruebas del módulo 09 · Machine learning, deep learning y cierre (geoia.modelos).

Corren sin internet ni clave. La lógica (pliegues, rezago sin fuga, red de grafos manual) se
prueba con un problema sintético; las cifras, con los datos reales del ECU 911 y del censo. Las
de Iowa se saltan si faltan las ventas ubicadas.
"""

import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

from geoia import ErrorGeoIA, SEMILLA_CURSO
from geoia import modelos as gm
from geoia.tools import HERRAMIENTAS

POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}
_VENTAS = gm.CARPETA_IOWA / "ventas_tiendas_2025.csv"
HAY_IOWA = _VENTAS.exists() and "latitud" in _VENTAS.read_text(encoding="utf-8").splitlines()[0]
requiere_iowa = pytest.mark.skipif(not HAY_IOWA,
                                   reason="Genere las tiendas con scripts/descargar_iowa.py")


def _sintetico(lado=8, grupos=4):
    """Malla de lado × lado con un valor que depende de la posición y de las vecinas."""
    azar = np.random.default_rng(SEMILLA_CURSO)
    celdas = [box(c, f, c + 1, f + 1) for f in range(lado) for c in range(lado)]
    x = np.array([[c, f] for f in range(lado) for c in range(lado)], dtype=float)
    y = 10 + 2 * x[:, 0] + x[:, 1] + azar.normal(0, 0.5, len(x))
    zonas = gpd.GeoDataFrame({"codigo": [str(i) for i in range(len(x))], "c": x[:, 0],
                              "f": x[:, 1], "valor": y}, geometry=celdas, crs="EPSG:32717")
    vecinas = [[j for j in range(len(x)) if abs(x[j] - x[i]).sum() == 1] for i in range(len(x))]
    grupo = (x[:, 0] // (lado / grupos)).astype(int).astype(str)
    return gm.Problema("sintético", zonas, ["c", "f"], "valor", vecinas, grupo, "u", "codigo")


# ---------------------------------------------------------------- lógica (sin archivos)


def test_rezago_sin_la_propia_zona():
    y = np.array([1.0, 100.0, 3.0])
    vecinas = [[1, 2, 0], [0], [1]]                      # la 0 se nombra a sí misma: se ignora
    mascara = np.array([True, True, False])
    rezago = gm._rezago(y, vecinas, mascara)
    assert rezago[0] == 100.0                            # solo la 1 (la 2 no es de entrenamiento)
    assert rezago[1] == 1.0
    assert rezago[2] == 100.0


def test_pliegues_espaciales_no_comparten_grupos():
    problema = _sintetico()
    for entrenamiento, prueba in gm.pliegues(problema, "espacial", n=4):
        assert not set(problema.grupos[entrenamiento]) & set(problema.grupos[prueba])
    aleatorios = gm.pliegues(problema, "aleatoria", n=4)
    assert sum(len(p) for _, p in aleatorios) == len(problema.zonas)
    with pytest.raises(ErrorGeoIA, match="espacial"):
        gm.pliegues(problema, "temporal")


def test_competencia_sintetica_y_grafos():
    problema = _sintetico()
    tabla = gm._competencia(problema, ("referencia", "xgboost", "grafo_sage"), False)
    assert set(tabla["modelo"]) == {"referencia", "xgboost", "grafo_sage"}
    assert tabla.attrs["ganador_espacial"] in tabla["modelo"].tolist()
    entrenamiento = np.arange(len(problema.zonas))[: len(problema.zonas) // 2]
    libreria = gm._red_de_grafos(problema, entrenamiento, "sage", 1)
    manual = gm._red_de_grafos(problema, entrenamiento, "sage", 1, manual=True)
    assert libreria.shape == manual.shape == (len(problema.zonas),)
    assert np.isfinite(manual).all()


def test_validaciones_con_mensajes_claros():
    with pytest.raises(ErrorGeoIA, match="seguridad"):
        gm.competencia("incendios")
    with pytest.raises(ErrorGeoIA, match="Solo se afinan"):
        gm.afinar("referencia")
    with pytest.raises(ErrorGeoIA, match="entre 2 y 100"):
        gm.afinar("xgboost", pruebas=500)
    with pytest.raises(ErrorGeoIA, match="capas"):
        gm.red_de_grafos(capas=7)
    with pytest.raises(ErrorGeoIA, match="GraphSAGE"):
        gm.red_de_grafos(tipo="gcn", manual=True)


# ---------------------------------------------------------------- datos reales


def test_tabla_parroquias():
    tabla = gm.tabla_parroquias()
    assert len(tabla) > 1000 and tabla.crs.to_epsg() == 4326
    assert tabla[gm.VARIABLES + ["tasa"]].notna().all().all()
    assert tabla["codigo_parroquia"].map(type).eq(str).all()
    assert tabla.attrs["origen"] == "real"


def test_la_nota_espacial_es_la_honesta():
    tabla = gm.competencia()
    assert (tabla["espacial"] > tabla["aleatoria"]).all()                       # SC-002
    assert tabla.attrs["ganador_espacial"] in gm.MODELOS
    referencia = tabla.set_index("modelo").loc["referencia", "espacial"]
    assert tabla.iloc[0]["espacial"] < referencia                               # aprender sirve
    assert tabla["espacial"].min() < tabla.attrs["error_media"]


def test_optuna_no_empeora():
    resultado = gm.afinar("xgboost", pruebas=8)
    assert resultado["nota_afinada"] <= resultado["nota_defecto"] + 1e-9         # SC-004
    assert len(resultado["historia"]) == 8
    assert hasattr(gm.grafico_optuna(resultado), "savefig")


def test_shap_suma_exacta_y_advertencia():
    resultado = gm.explicar_zona("170150")
    suma = resultado["valor_base"] + resultado["aportes"]["aporte"].sum()
    assert suma == pytest.approx(resultado["prediccion"], rel=0.01)              # SC-003
    assert "no la realidad" in resultado["interpretacion"]
    assert "," in resultado["interpretacion"].split("predice")[1][:12]           # coma decimal
    assert gm.explicar().iloc[0]["importancia"] > 0
    assert {"Random forest", "XGBoost"} <= set(gm.comparar_shap().columns)
    assert isinstance(gm.mapa_shap("rezago"), folium.Map)
    assert hasattr(gm.grafico_explicacion(resultado), "savefig")
    assert gm.explicar_zona("Tababela")["nombre"] == "Tababela"
    with pytest.raises(ErrorGeoIA, match="No encontré"):
        gm.explicar_zona("Atlantis")


def test_redes_neuronales():
    assert hasattr(gm.curva_aprendizaje(epocas=30), "savefig")
    sage = gm.red_de_grafos()
    gcn = gm.red_de_grafos(tipo="gcn")
    assert sage.attrs["error_espacial"] < gcn.attrs["error_espacial"]           # GCN diluye
    assert sage["prediccion_honesta"].notna().all()
    assert isinstance(gm.mapa_prediccion(sage), folium.Map)
    riesgo = gm.riesgo_por_vecindad("Tababela")
    assert riesgo["tasa"] > riesgo["tasa_vecinas"] and riesgo["vecinas"]


# ---------------------------------------------------------------- Iowa


@requiere_iowa
def test_tiendas_de_iowa():
    tiendas = gm.tabla_tiendas()
    assert len(tiendas) > 2000
    assert {"competidores_5km", "es_cadena", "log_poblacion_condado"} <= set(tiendas.columns)
    tabla = gm.competencia_tiendas()
    assert (tabla["espacial"] >= tabla["aleatoria"] - 0.02).all()
    numero = tiendas.sort_values("ventas_usd").iloc[-1]["numero_tienda"]
    explicacion = gm.explicar_tienda(numero)
    assert explicacion["ventas_usd"] > 1_000_000
    cadenas = gm.ventas_por_cadena()
    assert cadenas.iloc[0]["ventas_usd"] >= cadenas.iloc[-1]["ventas_usd"]
    assert isinstance(gm.mapa_tiendas(), folium.Map)


@requiere_iowa
def test_taller(capsys):
    assert gm.revisar("taller_1", None) is None and "pendiente" in capsys.readouterr().out
    assert gm.revisar("taller_1", gm.competencia().attrs["ganador_espacial"]) is True
    assert gm.revisar("taller_3", "nada") is False
    with pytest.raises(ErrorGeoIA):
        gm.revisar("taller_9", 1)


# ---------------------------------------------------------------- herramientas del agente


def test_herramienta_competencia_modelos():
    mensaje = POR_NOMBRE["competencia_modelos"].invoke(
        {"type": "tool_call", "id": "1", "name": "competencia_modelos",
         "args": {"categoria": "seguridad"}})
    assert "nota honesta" in mensaje.content and isinstance(mensaje.artifact, pd.DataFrame)


def test_herramientas_explicar_y_vecindad():
    texto = POR_NOMBRE["explicar_prediccion"].invoke({"parroquia": "Tababela"})
    assert "Tababela" in texto and "no la realidad" in texto
    mensaje = POR_NOMBRE["riesgo_por_vecindad"].invoke(
        {"type": "tool_call", "id": "1", "name": "riesgo_por_vecindad",
         "args": {"parroquia": "Tababela"}})
    assert "vecinas" in mensaje.content and isinstance(mensaje.artifact, folium.Map)
    malo = POR_NOMBRE["explicar_prediccion"].invoke({"parroquia": "Atlantis"})
    assert "No encontré" in malo
