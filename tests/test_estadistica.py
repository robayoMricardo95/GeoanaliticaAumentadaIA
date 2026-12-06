"""Pruebas del módulo 07 · Estadística espacial (geoia/estadistica.py).

Corren sin internet ni clave: usan la población por parroquia versionada, los incidentes del
curso y mallas hechas a mano.
"""

from __future__ import annotations

import geopandas as gpd
import numpy as np
import pytest
import shapely
from conftest import HAY_DATA_POINTS

from geoia import ErrorGeoIA
from geoia import estadistica as ge

requiere_data_points = pytest.mark.skipif(
    not HAY_DATA_POINTS, reason="Descargue Data Points desde el enlace de datos/LEEME.md")


# ---------------------------------------------------------------- malla hecha a mano


@pytest.mark.parametrize("criterio, centro, esquina", [("torre", 4, 2), ("alfil", 4, 1),
                                                        ("reina", 8, 3)])
def test_vecinos_en_la_malla(criterio, centro, esquina):
    w, resumen = ge.pesos_espaciales(ge.malla_ejemplo(lado=3), criterio, tolerancia_m=0)
    assert w.cardinalities[4] == centro and w.cardinalities[0] == esquina
    assert resumen["islas"] == []


def test_pesos_estandarizados_por_filas():
    w, _ = ge.pesos_espaciales(ge.malla_ejemplo(lado=4), "reina")
    assert all(np.isclose(sum(fila), 1) for fila in w.weights.values())


@pytest.mark.parametrize("patron, signo", [("agrupado", 1), ("ajedrez", -1)])
def test_signo_de_moran_segun_el_patron(patron, signo):
    resultado = ge.moran_global(ge.malla_ejemplo(patron), "valor", "torre")
    assert np.sign(resultado["I"]) == signo and resultado["p_valor"] <= 0.01


def test_patron_al_azar_no_es_significativo():
    resultado = ge.moran_global(ge.malla_ejemplo("azar"), "valor", "torre")
    assert abs(resultado["I"]) < 0.15 and resultado["p_valor"] > 0.05
    assert "no significativo" in resultado["interpretacion"]


def test_errores_claros():
    malla = ge.malla_ejemplo(lado=3)
    with pytest.raises(ErrorGeoIA, match="Criterio"):
        ge.pesos_espaciales(malla, "caballo")
    with pytest.raises(ErrorGeoIA, match="k debe"):
        ge.pesos_espaciales(malla, "knn", k=0)
    with pytest.raises(ErrorGeoIA, match="Patrón"):
        ge.malla_ejemplo("espiral")
    with pytest.raises(ErrorGeoIA, match="variable"):
        ge.moran_global(malla, "altura")
    with pytest.raises(ErrorGeoIA, match="mismo valor"):
        ge.moran_global(malla.assign(valor=1.0), "valor", "torre")


def test_lisa_en_una_malla_agrupada():
    resultado = ge.lisa(ge.malla_ejemplo("agrupado"), "valor", "reina", permutaciones=999)
    assert set(resultado["grupo"]) <= {"Alto-Alto", "Bajo-Bajo", "Alto-Bajo", "Bajo-Alto",
                                       "No significativa"}
    assert resultado.attrs["conteo"].get("Alto-Alto", 0) > 0
    assert resultado.attrs["conteo"].get("Bajo-Bajo", 0) > 0


# ---------------------------------------------------------------- datos reales


def test_poblacion_por_parroquia():
    poblacion = ge.cargar_poblacion_parroquias()
    assert int(poblacion["poblacion"].sum()) == 16_938_986
    assert poblacion["codigo_parroquia"].str.fullmatch(r"\d{6}").all()


@requiere_data_points
def test_tasa_por_parroquia():
    zonas = ge.tasa_por_parroquia()
    assert len(zonas) > 1_000 and zonas.crs.to_epsg() == 4326
    assert not zonas["codigo_parroquia"].str.startswith("20").any()       # sin Galápagos
    assert zonas.attrs["sin_unir"] == {"parroquias": 11, "poblacion": 89_377}
    fila = zonas.iloc[0]
    assert fila["tasa"] == pytest.approx(fila["incidentes"] / fila["poblacion"] * 100_000)


@requiere_data_points
def test_islas_con_y_sin_tolerancia():
    zonas = ge.tasa_por_parroquia()
    _, estricta = ge.pesos_espaciales(zonas, "reina", tolerancia_m=0)
    _, tolerante = ge.pesos_espaciales(zonas, "reina")
    assert len(estricta["islas"]) == 4
    assert sorted(i[:6] for i in tolerante["islas"]) == ["071252", "090157"]   # Jambelí y Puná


@requiere_data_points
def test_moran_tasa_frente_a_conteo():
    tasa = ge.moran_global()
    conteo = ge.moran_global(variable="incidentes")
    assert tasa["I"] > 0.1 and tasa["p_valor"] <= 0.01
    assert conteo["I"] < tasa["I"] / 5
    assert len(tasa["islas_excluidas"]) == 2 and "significativo" in tasa["interpretacion"]
    assert "," in tasa["interpretacion"]                                    # 0,176


@requiere_data_points
def test_moran_cambia_con_el_criterio_y_el_delito():
    reina = ge.moran_global()["I"]
    knn = ge.moran_global(criterio="knn")["I"]
    robos = ge.moran_global(tipo_delito="ROBO A PERSONAS")["I"]
    assert len({reina, knn, robos}) == 3
    with pytest.raises(ErrorGeoIA, match="Tipo de delito"):
        ge.moran_global(tipo_delito="ROBO DE NUBES")


@requiere_data_points
def test_delito_con_pocos_casos_avisa():
    resultado = ge.moran_global(tipo_delito="OCUPACIÓN, USO ILEGAL DE SUELO O TRÁFICO DE TIERRAS")
    assert resultado["interpretacion"].startswith("Pocos datos")
    assert "Pocos datos" not in ge.moran_global(tipo_delito="ROBO A PERSONAS")["interpretacion"]


@requiere_data_points
def test_lisa_un_grupo_por_zona_y_la_correccion_no_aumenta():
    sin_corregir = ge.lisa()
    corregido = ge.lisa(corregir=True)
    assert sin_corregir["grupo"].notna().all() and len(sin_corregir) == len(corregido)
    significativas = (sin_corregir["grupo"] != "No significativa").sum()
    assert (corregido["grupo"] != "No significativa").sum() <= significativas
    assert sin_corregir.attrs["significativas_fdr"] >= 1                   # 9 999 permutaciones


@requiere_data_points
def test_getis_ord_y_mapa():
    resultado = ge.getis_ord()
    assert set(resultado["grupo"]) <= {"Caliente", "Fría", "No significativa"}
    calientes = set(resultado.loc[resultado["grupo"] == "Caliente", "codigo_parroquia"])
    alto_alto = set(ge.lisa().query("grupo == 'Alto-Alto'")["codigo_parroquia"])
    assert len(calientes & alto_alto) >= len(alto_alto) / 2                # coinciden en lo caliente
    assert "Caliente" in ge.mapa_local(resultado).get_root().render()


def test_densidad_real_por_sector_y_zona():
    sector = ge.moran_global(ge.densidad_quito("sector"), "densidad")
    zona = ge.moran_global(ge.densidad_quito("zona"), "densidad")
    assert sector["I"] > 0.3 and zona["I"] > 0.3 and sector["I"] != zona["I"]


def test_diagrama_de_moran():
    figura = ge.diagrama_moran(ge.malla_ejemplo(), "valor", "torre")
    assert "Moran" in figura.axes[0].get_title()


# ---------------------------------------------------------------- HDBSCAN


def test_hdbscan_encuentra_grupos_simulados(monkeypatch):
    rng = np.random.default_rng(1)
    centros = [(-78.50, -0.20), (-78.48, -0.15), (-78.52, -0.25)]
    puntos = [shapely.Point(x + rng.normal(0, 0.001), y + rng.normal(0, 0.001))
              for x, y in centros for _ in range(60)]
    puntos += [shapely.Point(-78.55 + rng.uniform(0, 0.1), -0.30 + rng.uniform(0, 0.2))
               for _ in range(20)]
    falsos = gpd.GeoDataFrame({"id_incidente": range(len(puntos)), "fecha": None, "hora": None,
                               "delito": "X"}, geometry=puntos, crs=4326)
    falsos.attrs = {"excluidos": 0}
    monkeypatch.setattr(ge, "incidentes_quito", lambda tipo_delito=None: falsos)
    ge._clusters.cache_clear()
    resultado = ge.clusters_puntos(tamano_minimo=30)
    ge._clusters.cache_clear()
    assert resultado.attrs["grupos"] == 3 and resultado.attrs["ruido"] >= 1
    assert len(ge.resumen_clusters(resultado)) == 3


@requiere_data_points
def test_hdbscan_en_quito():
    resultado = ge.clusters_puntos(tamano_minimo=100)
    assert resultado.attrs["grupos"] > 10 and resultado.attrs["excluidos"] >= 0
    assert resultado.attrs["grupos"] < ge.clusters_puntos(tamano_minimo=50).attrs["grupos"]
    assert "Grupos" in ge.mapa_clusters(resultado).get_root().render()
    with pytest.raises(ErrorGeoIA, match="entre 2 y 500"):
        ge.clusters_puntos(tamano_minimo=1)


# ---------------------------------------------------------------- datos reales: ECU 911


def test_emergencias_ecu911_reales():
    tabla = ge.cargar_emergencias_ecu911()
    assert int(tabla["emergencias"].sum()) == 3_629_882
    assert tabla["codigo_parroquia"].str.fullmatch(r"\d{6}").all()
    with pytest.raises(ErrorGeoIA, match="descargar_ecu911"):
        ge.cargar_emergencias_ecu911(1999)


@pytest.mark.parametrize("categoria", list(ge.CATEGORIAS_ECU911))
def test_tasa_ecu911_por_categoria(categoria):
    zonas = ge.tasa_ecu911(categoria)
    assert zonas.attrs["origen"] == "real" and "ECU 911" in zonas.attrs["fuente"]
    assert len(zonas) > 1_000 and (zonas["tasa"] >= 0).all()
    fila = zonas.iloc[0]
    assert fila["tasa"] == pytest.approx(fila["emergencias"] / fila["poblacion"] * 1_000)


def test_moran_real_de_la_violencia():
    resultado = ge.moran_global(ge.tasa_ecu911("violencia"), "tasa")
    assert resultado["I"] > 0.3 and resultado["p_valor"] <= 0.01
    with pytest.raises(ErrorGeoIA, match="Categoría"):
        ge.tasa_ecu911("incendios")


@requiere_data_points
def test_comparar_simulado_real():
    tabla = ge.comparar_simulado_real("robos")
    assert tabla["datos"].str.contains("reales").any() and (tabla["I"] > 0).all()


# ---------------------------------------------------------------- taller


@requiere_data_points
def test_taller(capsys):
    assert ge.revisar("taller_1", None) is None
    for ejercicio, valor in ge._respuestas_taller().items():
        assert ge.revisar(ejercicio, valor) is True
    assert ge.revisar("taller_3", 99) is False
    assert "✔ taller_1" in capsys.readouterr().out
