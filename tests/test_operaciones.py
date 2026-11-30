"""Pruebas de las funciones oficiales del módulo 02 (geoia.operaciones).

Las pruebas marcadas con ``requiere_data_points`` se omiten si falta la carpeta
datos/publicos/Data Points (se descarga de Drive). El resto usa datos pequeños o las capas del
repositorio.
"""

import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from conftest import requiere_data_points
from matplotlib.figure import Figure
from shapely.geometry import Point, Polygon

from geoia import ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go

HAY_OSM = (go.CARPETA_OSM / "colegios.gpkg").exists()
requiere_osm = pytest.mark.skipif(not HAY_OSM, reason="Faltan las capas de datos/publicos/OSM")


# ---------------------------------------------------------------- Base (datos pequeños)


def test_arreglar_texto_repara_tildes():
    assert go._arreglar_texto("BAÃ‘OS") == "BANOS"
    assert go._reparar_codificacion("AMAGUAÃ‘A") == "AMAGUAÑA"
    assert go._arreglar_texto("Bolívar") == "BOLIVAR"


def test_tipos_de_delito():
    tipos = go.tipos_de_delito()
    assert len(tipos) == 29 and "HURTO" in tipos and tipos == sorted(tipos)


def test_homologar_pertenencia_datos_pequenos():
    tabla = pd.DataFrame(
        {
            "provincia": ["PICHINCHA", "TUNGURAHUA", "ATLANTIS"],
            "canton": ["QUITO", "BAÃ‘OS DE AGUA SANTA", "X"],
            "parroquia": ["QUITO", "BAÃ‘OS DE AGUA SANTA", "X"],
            "subcircuito": ["S/D", "S/D", "S/D"],
        }
    )
    salida, reporte = go.homologar_pertenencia(tabla)
    assert salida["codigo_parroquia"].tolist()[:2] == ["170150", "180250"]
    assert pd.isna(salida["codigo_provincia"].iloc[2])
    assert reporte["provincias"]["sin_codigo"] == 1
    assert reporte["subcircuitos"]["sin_dato"] == 3
    with pytest.raises(ErrorGeoIA, match="columnas"):
        go.homologar_pertenencia(tabla.drop(columns="canton"))


def test_reparar_coordenadas_datos_pequenos():
    tabla = pd.DataFrame(
        {
            # Quito con el punto perdido, Guayaquil, un valor ya correcto y uno imposible
            "latitud_original": [-2.19e12, -2.17e13, -0.21, 5e30],
            "longitud_original": [-7.851e13, -7.99e14, -78.49, -7.85e13],
            "codigo_provincia": ["17", "09", "17", "17"],
        }
    )
    salida = go.reparar_coordenadas(tabla)
    assert salida["estado_coordenadas"].tolist() == ["reparada", "reparada", "reparada",
                                                     "sin reparar"]
    assert salida["latitud"].iloc[0] == pytest.approx(-0.219)
    assert salida["latitud"].iloc[1] == pytest.approx(-2.17)
    assert salida["longitud"].iloc[0] == pytest.approx(-78.51)


def test_cargar_subcircuitos():
    sub = go.cargar_subcircuitos()
    assert len(sub) == 1871 and sub.crs.to_epsg() == 4326
    assert sub["codigo_subcircuito"].is_unique


@requiere_osm
@pytest.mark.parametrize("capa", ["colegios", "hospitales", "upc", "vias"])
def test_cargar_osm(capa):
    datos = go.cargar_osm(capa)
    assert len(datos) > 100 and datos.crs.to_epsg() == 4326
    assert (datos["origen"] == "OpenStreetMap").all()


def test_cargar_osm_invalida():
    with pytest.raises(ErrorGeoIA):
        go.cargar_osm("piscinas")


# ---------------------------------------------------------------- Base (Data Points)


@requiere_data_points
def test_cargar_incidentes():
    incidentes = go.cargar_incidentes()
    assert len(incidentes) == 140_479
    assert (incidentes["origen"] == "simulado").all()
    assert incidentes["codigo_parroquia"].notna().mean() >= 0.99
    assert (incidentes["estado_coordenadas"] == "reparada").mean() >= 0.99
    assert incidentes.crs.to_epsg() == 4326
    sin_geometria = go.cargar_incidentes(reparados=False)
    assert "geometry" not in sin_geometria.columns


@requiere_data_points
def test_cargar_poblacion_provincias():
    provincias = go.cargar_poblacion_provincias()
    assert int(provincias["poblacion"].sum()) == 16_706_657
    sin = provincias[provincias["poblacion"].isna()]["codigo_provincia"].tolist()
    assert set(sin) == {"20", "90"}
    assert (provincias.loc[provincias["poblacion"].isna(), "aviso"] != "").all()


# ---------------------------------------------------------------- US2 atributos y uniones


def test_unir_por_codigo():
    provincias = gi.cargar_limites("provincias")
    tabla = pd.DataFrame({"codigo_provincia": ["17", "99"], "dato": [1, 2]})
    capa, reporte = go.unir_por_codigo(provincias, tabla, "codigo_provincia")
    assert isinstance(capa, gpd.GeoDataFrame) and len(capa) == len(provincias)
    assert reporte["con_pareja"] == 1 and reporte["sin_pareja"] == ["99"]
    with pytest.raises(ErrorGeoIA, match="texto"):
        go.unir_por_codigo(provincias, pd.DataFrame({"codigo_provincia": [17]}),
                           "codigo_provincia")


@requiere_data_points
def test_agregar_encuesta_por_canton():
    encuesta = go.agregar_encuesta_por_canton()
    con_datos = encuesta[encuesta["encuestados"].notna()]
    assert len(con_datos) == 206
    assert "2302" in encuesta.attrs["reporte"]["sin_pareja"]
    suma = con_datos[["primaria_pct", "secundaria_pct", "universitario_pct"]].sum(axis=1)
    assert (suma <= 100.01).all()
    assert (con_datos["origen_estadisticas"] == "encuesta INEC").all()


# ---------------------------------------------------------------- US3 relaciones y conteos


def test_ejemplo_relaciones():
    e = go.ejemplo_relaciones()
    r1 = go.relaciones_espaciales(e["puntos"][0], e["poligono"])
    r2 = go.relaciones_espaciales(e["puntos"][1], e["poligono"])
    assert r1["dentro_de"] and r1["intersecta"]
    assert r2["toca"] and r2["intersecta"] and not r2["dentro_de"]
    assert go.relaciones_espaciales(e["puntos"][2], e["poligono"])["disjunto"]


def test_relaciones_con_metros():
    a, b = Point(-78.493957, -0.211751), Point(-78.492162, -0.206055)  # ≈ 661 m
    assert go.relaciones_espaciales(a, b, metros=700)["a_menos_de"]
    assert not go.relaciones_espaciales(a, b, metros=600)["a_menos_de"]


def test_unir_por_ubicacion_sin_duplicados():
    zonas = gpd.GeoDataFrame(
        {"z": ["A", "B"]},
        geometry=[Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]),
                  Polygon([(1, 0), (2, 0), (2, 1), (1, 1)])],
        crs=4326,
    )
    puntos = gpd.GeoDataFrame(geometry=[Point(0.5, 0.5), Point(1, 0.5), Point(5, 5)], crs=4326)
    unida, reporte = go.unir_por_ubicacion(puntos, zonas)
    assert reporte["duplicados"] == 0 and len(unida) == 3
    assert reporte["fuera"] == 2  # el del borde y el de afuera no están "dentro de"


@requiere_data_points
def test_contar_por_zona_y_tasas():
    provincias = go.contar_por_zona("provincias")
    assert provincias["incidentes"].sum() == 140_479
    assert provincias["tasa"].notna().sum() == 23
    assert (provincias["origen"] == "simulado").all()
    sub = go.contar_por_zona("subcircuitos")
    assert sub.attrs["reporte"]["sin_codigo"] > 0  # los "S/D"
    ranking = go.tasas_por_provincia("HURTO")
    assert ranking["tasa"].dropna().is_monotonic_decreasing
    with pytest.raises(ErrorGeoIA, match="no existe"):
        go.contar_por_zona("provincias", tipo_delito="VOLAR")


@requiere_data_points
def test_comparar_conteos():
    tabla = go.comparar_conteos("1701")
    assert {"por_pertenencia", "por_ubicacion", "coinciden"} <= set(tabla.columns)
    assert 0 <= tabla.attrs["porcentaje_coinciden"] <= 100


@requiere_osm
def test_mas_cercano():
    cerca = go.mas_cercano(gi.crear_cafeterias(), go.cargar_osm("upc"))
    assert len(cerca) == 8 and (cerca["distancia_m"] >= 0).all()
    assert cerca["lugar_mas_cercano"].notna().all()


# ---------------------------------------------------------------- US4 geoprocesos


def test_zona_de_influencia():
    zona = go.zona_de_influencia(Point(-78.49, -0.21), 300)
    area = gi.medir_area(zona)["area_m2"].iloc[0]
    assert 282_000 < area < 283_500
    assert zona.crs.to_epsg() == 4326
    with pytest.raises(ErrorGeoIA):
        go.zona_de_influencia(Point(-78.49, -0.21), 0)


def test_interseccion_y_recorte():
    a = gpd.GeoDataFrame({"a": [1]}, geometry=[Polygon([(0, 0), (2, 0), (2, 2), (0, 2)])],
                         crs=32717)
    b = gpd.GeoDataFrame({"b": [1]}, geometry=[Polygon([(1, 1), (3, 1), (3, 3), (1, 3)])],
                         crs=32717)
    assert go.interseccion(a, b).area.iloc[0] == pytest.approx(1.0)
    assert go.recortar(a, b).area.iloc[0] == pytest.approx(1.0)


def test_disolver_recalcula_tasa():
    cuadros = [Polygon([(i, 0), (i + 1, 0), (i + 1, 1), (i, 1)]) for i in range(3)]
    capa = gpd.GeoDataFrame(
        {"grupo": ["A", "A", "B"], "incidentes": [10, 90, 5], "poblacion": [1000, 9000, 500]},
        geometry=cuadros, crs=32717,
    )
    disuelta = go.disolver_por(capa, "grupo", ["incidentes", "poblacion"])
    tasa_a = disuelta.set_index("grupo").loc["A", "tasa"]
    assert tasa_a == pytest.approx(100 / 10_000 * 100_000)  # no el promedio de las tasas
    with pytest.raises(ErrorGeoIA):
        go.disolver_por(capa, "region", ["incidentes"])


@requiere_data_points
@requiere_osm
def test_contar_cerca_de():
    resultado = go.contar_cerca_de("colegios", 300)
    assert resultado["incidentes_unicos"] <= resultado["por_lugar"]["incidentes"].sum()
    assert resultado["incidentes_unicos"] > 0


# ---------------------------------------------------------------- US5 mapas


@pytest.mark.parametrize("corte", ["quantiles", "equalinterval", "naturalbreaks"])
def test_mapa_coropletico(corte):
    capa = gi.cargar_limites("provincias", simplificado=True).assign(
        valor=np.arange(25, dtype=float))
    mapa = go.mapa_coropletico(capa, "valor", corte=corte)
    assert isinstance(mapa, folium.Map)
    assert go._CORTES[corte] in mapa.get_root().render()
    with pytest.raises(ErrorGeoIA):
        go.mapa_coropletico(capa, "valor", corte="raro")


def test_mapa_de_puntos_calor_y_grupos():
    puntos = gpd.GeoDataFrame(
        {"delito": ["HURTO"] * 10},
        geometry=[Point(-78.49 + i / 1000, -0.21) for i in range(10)], crs=4326,
    )
    mapa = go.mapa_de_puntos(puntos, maximo=5)
    assert "Se muestran 5 de 10" in mapa.aviso
    completo = go.mapa_de_puntos(puntos)
    assert "-78.49" in completo.get_root().render()
    calor = go.mapa_de_calor(puntos).get_root().render()
    assert "-0.21" in calor  # [latitud, longitud]: la latitud va primero
    assert isinstance(go.mapa_de_grupos(puntos), folium.Map)


@requiere_data_points
@pytest.mark.parametrize("tipo", ["coropletico", "puntos", "grupos", "calor"])
def test_mapa_incidentes(tipo):
    assert isinstance(go.mapa_incidentes("Pichincha", "HURTO", tipo), folium.Map)


@requiere_data_points
def test_graficar_conteo_vs_tasa():
    fig = go.graficar_conteo_vs_tasa_provincias()
    assert isinstance(fig, Figure)
    assert "simulado" in " ".join(ax.get_title() for ax in fig.axes)


# ---------------------------------------------------------------- Taller final


def test_revisar_pendiente_y_ejercicio_invalido(capsys):
    assert go.revisar("taller_1", None) is None
    assert go.revisar("taller_2", ...) is None
    assert "pendiente" in capsys.readouterr().out
    with pytest.raises(ErrorGeoIA, match="no existe"):
        go.revisar("taller_9", 1)


@requiere_data_points
@requiere_osm
def test_revisar_acepta_correctas_y_rechaza_incorrectas(capsys):
    respuestas = go._respuestas_taller()
    assert set(respuestas) == set(go.PREGUNTAS_TALLER)
    assert go.revisar("taller_1", respuestas["taller_1"]) is True
    assert go.revisar("taller_1", respuestas["taller_1"] + 10) is False
    assert go.revisar("taller_2", respuestas["taller_2"].lower()) is True
    assert go.revisar("taller_3", round(respuestas["taller_3"])) is True
    assert go.revisar("taller_4", int(respuestas["taller_4"])) is True
    assert go.revisar("taller_5", "no sé") is False
    salida = capsys.readouterr().out
    assert str(respuestas["taller_1"]) not in salida  # nunca revela la respuesta
