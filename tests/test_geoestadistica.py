"""Pruebas del módulo 08 · Geoestadística (geoia.geoestadistica).

Corren sin internet ni clave. La lógica se prueba con datos sintéticos de variograma conocido;
las cifras, con las tablas reales versionadas (INAMHI, altura, NASA POWER y CHIRPS). Si falta
alguna tabla, esas pruebas se saltan.
"""

import folium
import numpy as np
import pandas as pd
import pytest

from geoia import ErrorGeoIA, SEMILLA_CURSO
from geoia import geoestadistica as gg
from geoia.tools import HERRAMIENTAS

POR_NOMBRE = {h.name: h for h in HERRAMIENTAS}
HAY_INAMHI = (gg.CARPETA_INAMHI / gg.VARIABLES["lluvia"][0]).exists() and \
    (gg.CARPETA_INAMHI / gg.VARIABLES["temperatura"][0]).exists() and gg.ARCHIVO_MALLA.exists()
requiere_inamhi = pytest.mark.skipif(
    not HAY_INAMHI, reason="Genere los datos con scripts/descargar_inamhi.py y "
    "scripts/descargar_elevacion.py (ver datos/FUENTES.md)")
requiere_nasa = pytest.mark.skipif(not gg.ARCHIVO_NASA.exists(),
                                   reason="Genere scripts/descargar_nasa_power.py")
requiere_chirps = pytest.mark.skipif(not gg.ARCHIVO_CHIRPS.exists(),
                                     reason="Genere scripts/descargar_chirps.py")


def _campo_sintetico(n=150, rango_m=30_000):
    """Puntos al azar en 100 km × 100 km con un campo suave (sin y cos) y algo de ruido."""
    azar = np.random.default_rng(SEMILLA_CURSO)
    xy = azar.uniform(500_000, 600_000, size=(n, 2))
    z = (100 + 30 * np.sin(xy[:, 0] / rango_m) + 30 * np.cos(xy[:, 1] / rango_m)
         + azar.normal(0, 1, n))
    return xy, z


# ---------------------------------------------------------------- lógica (sin archivos)


def test_variograma_sintetico_meseta_total_y_rango():
    xy, z = _campo_sintetico()
    ajuste = gg._ajustar(xy, z, "esferico", 12)
    assert ajuste["meseta_total"] == pytest.approx(ajuste["meseta_parcial"] + ajuste["pepita"])
    assert 5 < ajuste["rango_km"] <= ajuste["distancia_maxima_km"] + 1e-6
    assert len(ajuste["distancias_km"]) == len(ajuste["semivarianzas"]) == 12
    # La semivarianza sube con la distancia: la primera clase es menor que la última.
    assert ajuste["semivarianzas"][0] < ajuste["semivarianzas"][-1]


def test_kriging_sintetico_incertidumbre_crece_lejos():
    xy, z = _campo_sintetico()
    ajuste = gg._ajustar(xy, z, "esferico", 12)
    krigeador = gg._krigeador(xy, z, ajuste)
    junto = xy[:1] + 10                                         # a 14 m de una estación
    lejos = np.array([[700_000.0, 700_000.0]])                  # fuera de la nube de estaciones
    _, desviacion_junto = gg._predecir(krigeador, junto)
    _, desviacion_lejos = gg._predecir(krigeador, lejos)
    assert desviacion_lejos[0] > 3 * desviacion_junto[0]


def test_validacion_sintetica_kriging_gana_al_vecino():
    xy, z = _campo_sintetico()
    ajuste = gg._ajustar(xy, z, "esferico", 12)
    kriging_, cercana = gg._dejando_uno_fuera(xy, z, ajuste)
    assert np.mean(np.abs(kriging_ - z)) < np.mean(np.abs(cercana - z))


def test_resumen_ordena_por_error():
    tabla = pd.DataFrame({"metodo": ["a", "a", "b", "b"], "error": [1.0, -1.0, 3.0, 3.0]})
    resumen = gg._resumen(tabla)
    assert resumen["metodo"].tolist() == ["a", "b"]
    assert resumen["error_medio_absoluto"].tolist() == [1.0, 3.0]


def test_validaciones_con_mensajes_claros():
    with pytest.raises(ErrorGeoIA, match="lluvia"):
        gg.variograma("humedad")
    with pytest.raises(ErrorGeoIA, match="esferico"):
        gg.variograma("lluvia", "cubico")
    with pytest.raises(ErrorGeoIA, match="pais"):
        gg.kriging("lluvia", zona="guayaquil")
    with pytest.raises(ErrorGeoIA, match="entre 5 y 30"):
        gg.variograma("lluvia", clases=3)
    with pytest.raises(ErrorGeoIA, match="bosque"):
        gg.regresion_kriging("red_neuronal")
    with pytest.raises(ErrorGeoIA, match="gg.kriging"):
        gg.mapa_kriging(pd.DataFrame({"x": [1]}))
    with pytest.raises(ErrorGeoIA, match="gg.variograma"):
        gg.grafico_variograma({})


def test_cuando_usar_kriging():
    assert gg.CUANDO_USAR_KRIGING.shape == (3, 2)
    assert any("Delitos" in t for t in gg.CUANDO_USAR_KRIGING.iloc[:, 1])


# ---------------------------------------------------------------- datos reales


@requiere_inamhi
def test_estaciones_reales():
    lluvia = gg.cargar_estaciones("lluvia")
    temperatura = gg.cargar_estaciones("temperatura")
    assert len(lluvia) >= 250 and len(temperatura) >= 60              # SC-002
    assert lluvia.crs.to_epsg() == 4326
    assert lluvia["codigo_estacion"].map(type).eq(str).all()
    assert not lluvia.duplicated(["latitud", "longitud"]).any()
    assert lluvia["valor"].between(100, 6000).all()
    assert (lluvia["anios"] >= 10).all()
    assert "IÑAQUITO" in " ".join(lluvia["nombre"])                  # la Ñ se reparó
    quito = gg.cargar_estaciones("lluvia", "quito")
    assert 30 <= len(quito) < 50 and "advertencia" in quito.attrs
    assert len(gg.cargar_malla()) > 2000 and gg.cargar_malla()["altura"].max() > 4000
    assert len(gg.cargar_malla("quito")) > 200


@requiere_inamhi
def test_tendencia_temperatura_altura():
    r = gg.tendencia("temperatura", "altura")
    assert -5 < r["pendiente"] < -4 and r["r"] < -0.95
    assert "baja" in r["interpretacion"] and "estacionariedad" in r["interpretacion"]
    assert hasattr(r["figura"], "savefig")
    with pytest.raises(ErrorGeoIA, match="Eje"):
        gg.tendencia("temperatura", "tiempo")


@requiere_inamhi
def test_variograma_lluvia_y_modelos():
    r = gg.variograma("lluvia")
    assert 120 < r["rango_km"] < 160
    assert r["meseta_total"] == pytest.approx(r["meseta_parcial"] + r["pepita"])
    assert "rango" in r["interpretacion"]
    tabla = gg.comparar_modelos("lluvia")
    assert tabla.iloc[0]["modelo"] == "esferico" and len(tabla) == 3
    nube = gg.nube_variograma("lluvia")
    assert len(nube) <= 6000 and (nube["semivarianza"] >= 0).all()
    assert hasattr(gg.grafico_variograma(r, nube), "savefig")


@requiere_inamhi
def test_variograma_quito_avisa():
    r = gg.variograma("lluvia", zona="quito")
    assert "advertencia" in r and "aplanarse" in r["interpretacion"]


@requiere_inamhi
def test_kriging_incertidumbre_y_minimo():
    resultado = gg.kriging("lluvia")
    assert len(resultado) == len(gg.cargar_malla())
    cerca = resultado.loc[resultado["distancia_estacion_km"] < 5, "desviacion"].mean()
    lejos = resultado.loc[resultado["distancia_estacion_km"] > 40, "desviacion"].mean()
    assert lejos > 2 * cerca                                          # SC-005
    assert (resultado["minimo"] >= 0).all() and (resultado["prediccion"] >= 0).all()
    assert (resultado["maximo"] >= resultado["prediccion"]).all()
    assert isinstance(gg.mapa_kriging(resultado, "incertidumbre"), folium.Map)


@requiere_inamhi
def test_predecir_en_punto():
    r = gg.predecir_en_punto("lluvia", *gg.EPN)
    assert 900 < r["prediccion"] < 1500
    assert r["minimo"] < r["prediccion"] < r["maximo"]
    assert "IÑAQUITO" in r["estacion_cercana"] and r["distancia_km"] < 10
    assert r["advertencia"] is None and "95 %" in r["interpretacion"]
    with pytest.raises(ErrorGeoIA, match="fuera de Ecuador"):
        gg.predecir_en_punto("lluvia", -0.9, -90.5)                     # Galápagos
    with pytest.raises(ErrorGeoIA, match="fuera de Ecuador"):
        gg.predecir_en_punto("lluvia", -12.0, -77.0)                    # Lima
    with pytest.raises(ErrorGeoIA, match="Quito"):
        gg.predecir_en_punto("lluvia", -2.19, -79.89, zona="quito")    # Guayaquil


@requiere_inamhi
def test_validacion_cruzada_lluvia_kriging_gana():
    resumen = gg.validacion_cruzada("lluvia").attrs["resumen"].set_index("metodo")
    assert resumen.loc["kriging", "error_medio_absoluto"] < \
        resumen.loc["estacion_cercana", "error_medio_absoluto"]            # SC-003
    assert 300 < resumen.loc["kriging", "error_medio_absoluto"] < 380


@requiere_inamhi
def test_regresion_kriging_temperatura():
    tabla = gg.comparar_metodos_temperatura().set_index("metodo")["error_medio_absoluto"]
    assert tabla["regresion_kriging_bosque"] < tabla["kriging"]            # SC-004
    assert tabla["regresion_kriging_bosque"] < tabla["regresion_bosque"]
    assert tabla["regresion_kriging_recta"] < tabla["regresion_recta"]
    cima = gg.comparar_metodos_temperatura().attrs["punto_mas_alto"]
    assert cima["altura"] > cima["estacion_mas_alta"]
    assert cima["bosque"] > cima["recta"] + 3                         # el bosque no extrapola
    malla = gg.regresion_kriging("bosque")
    assert {"tendencia", "residuo_krigeado", "prediccion"} <= set(malla.columns)
    assert malla["prediccion"].between(0, 30).all()


@requiere_inamhi
@requiere_nasa
def test_modelo_global_pierde_con_el_kriging():
    tabla = gg.comparar_modelo_global()
    errores = tabla.attrs["errores"]
    assert errores["kriging"] < errores["modelo_global"]                   # SC-003
    assert tabla["modelo_global"].notna().all()
    puyo = tabla[tabla["nombre"] == "PUYO"].iloc[0]
    assert puyo["modelo_global"] < puyo["medido"] / 2                 # subestima la Amazonía
    assert hasattr(gg.grafico_medido_estimado(tabla, ["modelo_global", "kriging"]), "savefig")


@requiere_inamhi
@requiere_chirps
def test_quito_la_estacion_cercana_gana():
    resumen = gg.comparar_quito()
    assert resumen.attrs["ganador"] == "estacion_cercana"
    errores = resumen.set_index("metodo")["error_medio_absoluto"]
    assert errores["satelite"] > errores["kriging"]
    assert errores["promedio"] == errores.max()


@requiere_inamhi
@requiere_chirps
@requiere_nasa
def test_taller(capsys):
    assert gg.revisar("taller_1", None) is None and "pendiente" in capsys.readouterr().out
    assert gg.revisar("taller_1", gg.variograma("lluvia")["rango_km"]) is True
    assert gg.revisar("taller_2", 4.45) is True
    assert gg.revisar("taller_2", -4.45) is False
    assert gg.revisar("taller_4", "Estación más cercana") is True
    assert gg.revisar("taller_4", "kriging") is False
    assert gg.revisar("taller_6", "Regresión kriging") is True
    salida = capsys.readouterr().out
    assert "140" not in salida                                        # no revela el valor
    with pytest.raises(ErrorGeoIA):
        gg.revisar("taller_9", 1)


# ---------------------------------------------------------------- 9.1 y 9.2 · machine learning


def test_rezago_sin_fuga_de_informacion():
    xy = np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [3.0, 0.0], [4.0, 0.0], [5.0, 0.0],
                   [100.0, 0.0]])
    z = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 1000.0])
    propio = gg._rezago(xy, z, xy, excluir_propio=True)
    assert propio[0] == pytest.approx(np.mean([2, 3, 4, 5, 6]))       # no usa su propio valor
    ajeno = gg._rezago(xy, z, np.array([[0.0, 0.0]]), excluir_propio=False)
    assert ajeno[0] == pytest.approx(np.mean([1, 2, 3, 4, 5]))
    with pytest.raises(ErrorGeoIA, match="xgboost"):
        gg._modelo_ml("lightgbm")


@requiere_inamhi
def test_variables_espaciales():
    tabla = gg.variables_espaciales("temperatura")
    assert {"este_km", "norte_km", "altura", "rezago"} <= set(tabla.columns)
    assert tabla["rezago"].notna().all() and len(tabla) == len(gg.cargar_estaciones("temperatura"))


@requiere_inamhi
def test_gran_comparacion_lluvia_y_temperatura():
    lluvia = gg.comparar_modelos_ml("lluvia")
    assert lluvia.attrs["ganador"] == "kriging"                       # solo importa dónde
    assert set(lluvia["metodo"]) == {"kriging", "estacion_cercana", "regresion_kriging",
                                     "bosque", "xgboost", "procesos_gaussianos"}
    temperatura = gg.comparar_modelos_ml("temperatura").set_index("metodo")["error_medio_absoluto"]
    for modelo in gg.MODELOS_ML:                                       # la altura manda
        assert temperatura[modelo] < temperatura["kriging"] / 2
    with pytest.raises(ErrorGeoIA, match="entre 3 y 20"):
        gg.comparar_modelos_ml("lluvia", grupos=50)


@requiere_inamhi
def test_malla_ml_y_extrapolacion():
    gaussiano = gg.predecir_malla_ml("temperatura", "procesos_gaussianos")
    bosque = gg.predecir_malla_ml("temperatura", "bosque")
    assert gaussiano["desviacion"].notna().all() and bosque["desviacion"].isna().all()
    assert gaussiano["prediccion"].min() < bosque["prediccion"].min() - 2   # el bosque no extrapola
    assert isinstance(gg.mapa_kriging(gaussiano, "incertidumbre"), folium.Map)


# ---------------------------------------------------------------- herramientas del agente


@requiere_inamhi
def test_herramienta_variograma():
    mensaje = POR_NOMBRE["variograma"].invoke(
        {"type": "tool_call", "id": "1", "name": "variograma", "args": {"variable": "lluvia"}})
    assert "rango" in mensaje.content and "INAMHI" in mensaje.content
    assert hasattr(mensaje.artifact, "savefig")


@requiere_inamhi
def test_herramienta_predecir_en_punto():
    texto = POR_NOMBRE["predecir_en_punto"].invoke(
        {"variable": "lluvia", "latitud": -0.2105, "longitud": -78.4889})
    assert "IÑAQUITO" in texto and "más o menos" in texto
    fuera = POR_NOMBRE["predecir_en_punto"].invoke(
        {"variable": "lluvia", "latitud": -0.9, "longitud": -78.0 - 12.5})
    assert "no es válido" in fuera or "fuera" in fuera
    mal = POR_NOMBRE["predecir_en_punto"].invoke(
        {"variable": "nieve", "latitud": -0.2, "longitud": -78.5})
    assert "lluvia" in mal


@requiere_inamhi
def test_herramienta_comparar_modelos():
    mensaje = POR_NOMBRE["comparar_modelos"].invoke(
        {"type": "tool_call", "id": "1", "name": "comparar_modelos",
         "args": {"variable": "temperatura"}})
    assert "Gana" in mensaje.content and "altura" in mensaje.content
    assert isinstance(mensaje.artifact, pd.DataFrame) and len(mensaje.artifact) == 6


@requiere_inamhi
def test_herramienta_mapa_kriging():
    mensaje = POR_NOMBRE["mapa_kriging"].invoke(
        {"type": "tool_call", "id": "1", "name": "mapa_kriging",
         "args": {"variable": "temperatura", "mostrar": "incertidumbre"}})
    assert isinstance(mensaje.artifact, folium.Map)
    assert "validación cruzada" in mensaje.content
