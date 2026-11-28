"""Pruebas de las funciones oficiales del módulo 01 (geoia.introduccion)."""

import warnings

import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely
from matplotlib.figure import Figure
from shapely.geometry import Point

from geoia import ErrorGeoIA
from geoia import introduccion as gi

# ---------------------------------------------------------------- Base: límites del INEC


def test_cargar_limites_cuenta_y_crs(provincias, cantones, parroquias):
    assert (len(provincias), len(cantones), len(parroquias)) == (25, 224, 1040)
    for capa in (provincias, cantones, parroquias):
        assert capa.crs.to_epsg() == 4326
        assert capa.is_valid.all()
        assert (capa["origen"] == "INEC 2012").all()


def test_codigos_unicos_y_jerarquicos(provincias, cantones, parroquias):
    assert provincias["codigo_provincia"].str.len().eq(2).all()
    assert cantones["codigo_canton"].str.len().eq(4).all()
    assert parroquias["codigo_parroquia"].str.len().eq(6).all()
    assert provincias["codigo_provincia"].is_unique
    assert cantones["codigo_canton"].is_unique
    assert parroquias["codigo_parroquia"].is_unique
    assert (cantones["codigo_canton"].str[:2] == cantones["codigo_provincia"]).all()
    assert (parroquias["codigo_parroquia"].str[:4] == parroquias["codigo_canton"]).all()


def test_limites_simplificados_tienen_menos_vertices(parroquias):
    simple = gi.cargar_limites("parroquias", simplificado=True)
    assert len(simple) == len(parroquias)
    assert simple.crs.to_epsg() == 4326
    assert shapely.get_num_coordinates(simple.geometry.values).sum() < (
        shapely.get_num_coordinates(parroquias.geometry.values).sum() / 5
    )


def test_nivel_invalido():
    with pytest.raises(ErrorGeoIA, match="provincias"):
        gi.cargar_limites("barrios")


def test_listar_provincias():
    tabla = gi.listar_provincias()
    assert len(tabla) == 24
    assert "90" not in set(tabla["codigo_provincia"])
    assert tabla.iloc[0].tolist() == ["01", "Azuay"]
    assert "Galápagos" in set(tabla["provincia"])


@pytest.mark.parametrize("texto", ["guayas", "GUAYAS", "Guayas", "09", 9, "  guayas "])
def test_resolver_provincia(texto):
    assert gi._resolver_provincia(texto) == "09"


def test_resolver_provincia_con_tildes():
    assert gi._resolver_provincia("Bolívar") == gi._resolver_provincia("BOLIVAR") == "02"


def test_resolver_provincia_invalida():
    with pytest.raises(ErrorGeoIA, match="Azuay"):
        gi._resolver_provincia("Atlantis")


# ---------------------------------------------------------------- US3: geometrías


def test_crear_cafeterias():
    a = gi.crear_cafeterias()
    b = gi.crear_cafeterias()
    assert a["nombre"].tolist() == list("ABCDEFGH")
    assert a["ganancia"].between(0, 1000).all()
    assert (a["origen"] == "simulado").all()
    assert a.crs.to_epsg() == 4326
    pd.testing.assert_frame_equal(pd.DataFrame(a), pd.DataFrame(b))


def test_geometrias_cafeterias():
    geometrias = gi.geometrias_cafeterias(gi.crear_cafeterias())
    assert geometrias["linea"].geom_type == "LineString"
    assert shapely.get_num_coordinates(geometrias["linea"]) == 8
    assert geometrias["multipunto"].geom_type == "MultiPoint"
    assert len(geometrias["multipunto"].geoms) == 8
    zona = geometrias["zona"]
    assert zona.geom_type == "Polygon" and zona.is_valid
    assert len(zona.exterior.coords) - 1 == 5


@pytest.mark.parametrize("forma", ["puntos", "linea", "multipunto", "zona"])
def test_dibujar_cafeterias(forma):
    fig = gi.dibujar_cafeterias(gi.crear_cafeterias(), forma)
    assert isinstance(fig, Figure)
    assert "simulado" in fig.axes[0].get_title()


def test_dibujar_cafeterias_forma_invalida():
    with pytest.raises(ErrorGeoIA):
        gi.dibujar_cafeterias(gi.crear_cafeterias(), "circulo")


def test_crear_geometria_ocho_tipos():
    ejemplos = gi.ejemplos_geometrias()
    cuadrado = [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
    hueco = [(0.2, 0.2), (0.4, 0.2), (0.4, 0.4), (0.2, 0.4), (0.2, 0.2)]
    casos = {
        "punto": ((0, 0), "Point"),
        "multipunto": ([(0, 0), (1, 1)], "MultiPoint"),
        "linea": ([(0, 0), (1, 1)], "LineString"),
        "multilinea": ([[(0, 0), (1, 1)], [(2, 2), (3, 3)]], "MultiLineString"),
        "poligono": (cuadrado, "Polygon"),
        "poligono_con_huecos": ((cuadrado, [hueco]), "Polygon"),
        "multipoligono": ([cuadrado, [(x + 2, y) for x, y in cuadrado]], "MultiPolygon"),
        "coleccion": ([Point(0, 0), ejemplos["linea"]], "GeometryCollection"),
    }
    for tipo, (coordenadas, esperado) in casos.items():
        assert gi.crear_geometria(tipo, coordenadas).geom_type == esperado
    assert len(gi.crear_geometria("poligono_con_huecos", (cuadrado, [hueco])).interiors) == 1


def test_crear_geometria_errores():
    with pytest.raises(ErrorGeoIA, match="no válido"):
        gi.crear_geometria("circulo", [(0, 0)])
    with pytest.raises(ErrorGeoIA):
        gi.crear_geometria("linea", [(0, 0)])


def test_poligono_abierto_da_error():
    with pytest.raises(ErrorGeoIA, match="cerrar"):
        gi.crear_poligono([(0, 0), (1, 0), (1, 1)])


def test_ejemplos_geometrias_tipos():
    ejemplos = gi.ejemplos_geometrias()
    assert {"punto", "multipunto", "linea", "multilinea", "poligono", "poligono_con_huecos",
            "multipoligono", "coleccion", "poligono_invalido"} == set(ejemplos)
    assert len(ejemplos["poligono_con_huecos"].interiors) == 2
    assert ejemplos["multipoligono"].geom_type == "MultiPolygon"


def test_geometria_invalida_y_reparacion():
    ocho = gi.ejemplos_geometrias()["poligono_invalido"]
    descripcion = gi.describir_geometria(ocho)
    assert descripcion["es_valida"] is False
    assert "Self-intersection" in descripcion["motivo"]
    with pytest.warns(UserWarning, match="inválida"):
        reparada = gi.reparar_geometria(ocho)
    assert reparada.is_valid


def test_describir_geometria_mide_en_metros():
    con_crs = gi.describir_geometria(gi.crear_zona_epn().geometry.iloc[0], crs=4326)
    assert 395_000 < con_crs["area_m2"] < 396_500
    assert con_crs["numero_vertices"] == 11
    sin_crs = gi.describir_geometria(Point(0, 0))
    assert sin_crs["area_m2"] is None and "crs=4326" in sin_crs["aviso"]


def test_revisar_orden_coordenadas():
    gi.revisar_orden_coordenadas(-78.49, -0.21)
    with pytest.raises(ErrorGeoIA, match="invirtió"):
        gi.revisar_orden_coordenadas(-0.21, -78.49)
    with pytest.raises(ErrorGeoIA, match="fuera del Ecuador"):
        gi.revisar_orden_coordenadas(10.0, 50.0)


# ---------------------------------------------------------------- US3: archivos


@pytest.mark.parametrize("formato", ["gpkg", "shp", "geojson"])
def test_guardar_y_leer_capa(tmp_path, formato):
    capa = gi.crear_cafeterias()
    ruta = gi.guardar_capa(capa, tmp_path / "sub" / "cafeterias", formato)
    leida = gi.leer_capa(ruta)
    assert len(leida) == 8
    assert {"nombre", "ganancia", "origen"} <= set(leida.columns)
    assert leida.crs.to_epsg() == 4326


def test_shapefile_avisa_columnas_largas(tmp_path):
    capa = gi.crear_cafeterias().rename(columns={"ganancia": "ganancia_mensual"})
    with pytest.warns(UserWarning, match="10 caracteres"):
        gi.guardar_capa(capa, tmp_path / "largas", "shp")


def test_leer_capa_inexistente(tmp_path):
    with pytest.raises(ErrorGeoIA, match="no_existe"):
        gi.leer_capa(tmp_path / "no_existe.gpkg")


# ---------------------------------------------------------------- US4: mapa web y CRS


def test_zona_epn_y_mapa():
    zona = gi.crear_zona_epn()
    assert zona.geometry.iloc[0].is_valid
    assert len(zona.geometry.iloc[0].exterior.coords) - 1 == 10
    assert 395_000 < gi.medir_area(zona)["area_m2"].iloc[0] < 396_500
    mapa = gi.mapa_zona_epn()
    assert isinstance(mapa, folium.Map)
    html = mapa.get_root().render()
    assert "Se venden Poliburgers" in html and "OpenStreetMap" in html


def test_mapa_interactivo():
    mapa = gi.mapa_interactivo(
        poligonos=gi.crear_zona_epn(), puntos=gi.crear_cafeterias(), ventana="nombre"
    )
    html = mapa.get_root().render()
    assert "colaboradores de" in html
    agrupado = gi.mapa_interactivo(puntos=gi.crear_cafeterias(), agrupar_puntos=True)
    assert isinstance(agrupado, folium.Map)
    with pytest.raises(ErrorGeoIA):
        gi.mapa_interactivo()
    with pytest.raises(ErrorGeoIA, match="no existen"):
        gi.mapa_interactivo(puntos=gi.crear_cafeterias(), ventana="color")


def test_medir_distancia_cafeterias():
    cafeterias = gi.crear_cafeterias()
    resultado = gi.medir_distancia(cafeterias.iloc[[0]], cafeterias.iloc[[1]])
    assert 660 <= resultado["metros"] <= 662
    assert resultado["aviso"] == ""
    sueltos = gi.medir_distancia(Point(-78.493957, -0.211751), Point(-78.492162, -0.206055))
    assert 660 <= sueltos["metros"] <= 662


def test_distorsion_utm():
    assert 0.04 <= gi.distorsion_utm(-78.49, -0.21) <= 0.08
    assert 1.3 <= gi.distorsion_utm(-90.5, -0.5) <= 1.45
    lejos = gi.medir_distancia(Point(-90.5, -0.5), Point(-90.4, -0.5))
    assert "Aviso" in lejos["aviso"]


@pytest.mark.parametrize("codigo", [32317, 32617, 3857])
def test_cambiar_crs_rechaza_otros(codigo):
    with pytest.raises(ErrorGeoIA, match="32717"):
        gi.cambiar_crs(gi.crear_cafeterias(), codigo)


def test_asignar_frente_a_cambiar():
    sin_crs = gpd.GeoDataFrame(geometry=[Point(-78.49, -0.21)])
    asignada = gi.asignar_crs(sin_crs, 4326)
    assert asignada.crs.to_epsg() == 4326
    assert asignada.geometry.iloc[0].equals(Point(-78.49, -0.21))
    cambiada = gi.cambiar_crs(asignada, 32717)
    assert cambiada.geometry.iloc[0].y > 9_000_000


def test_describir_crs():
    geografico = gi.describir_crs(gi.crear_cafeterias())
    assert geografico["codigo"] == "EPSG:4326"
    assert geografico["tipo_sistema"] == "geográfico" and geografico["unidades"] == "grados"
    proyectado = gi.describir_crs(gi.cambiar_crs(gi.crear_cafeterias(), 32717))
    assert proyectado["tipo_sistema"] == "proyectado" and proyectado["unidades"] == "metros"
    with pytest.raises(ErrorGeoIA, match="asignar_crs"):
        gi.describir_crs(gpd.GeoDataFrame(geometry=[Point(0, 0)]))


def test_verificar_superposicion():
    gi.verificar_superposicion(gi.crear_cafeterias(), gi.crear_zona_epn())
    with pytest.raises(ErrorGeoIA, match="no tiene sistema"):
        gi.verificar_superposicion(gi.crear_cafeterias(),
                                   gpd.GeoDataFrame(geometry=[Point(0, 0)]))
    with pytest.raises(ErrorGeoIA, match="distintos"):
        gi.verificar_superposicion(gi.crear_cafeterias(),
                                   gi.cambiar_crs(gi.crear_zona_epn(), 32717))


def test_area_en_grados_advierte():
    zona = gi.crear_zona_epn()
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        _ = zona.area
    assert any("geographic CRS" in str(a.message) for a in avisos)


# ---------------------------------------------------------------- US5: Ecuador


def test_filtrar_provincias():
    assert len(gi.filtrar_provincias(["guayas", "19"])) == 2
    cantones = gi.filtrar_provincias("Pichincha", nivel="cantones")
    assert len(cantones) > 0 and cantones["codigo_canton"].str.startswith("17").all()
    with pytest.raises(ErrorGeoIA):
        gi.filtrar_provincias("Atlantis")


def test_mapa_estatico(provincias):
    fig = gi.mapa_estatico(provincias, titulo="Ecuador")
    assert isinstance(fig, Figure)
    fig2 = gi.mapa_estatico(provincias, puntos=gi.crear_cafeterias(), titulo="Quito")
    assert "simulado" in fig2.axes[0].get_title()


# ---------------------------------------------------------------- US7: datos simulados


def test_simular_poblacion(poblacion):
    assert 17_500_000 <= poblacion["poblacion"].sum() <= 18_500_000
    assert poblacion.loc[poblacion["codigo_provincia"] == "90", "poblacion"].sum() == 0
    por_provincia = poblacion.groupby("codigo_provincia")["poblacion"].sum()
    assert set(por_provincia.nlargest(2).index) == {"09", "17"}
    assert (poblacion["origen"] == "simulado").all()
    pd.testing.assert_series_equal(poblacion["poblacion"], gi.simular_poblacion()["poblacion"])


def test_simular_delitos(delitos):
    assert len(delitos) == 10_000
    esperadas = {"id_delito", "categoria", "tipo", "fecha", "codigo_parroquia", "parroquia",
                 "codigo_canton", "canton", "codigo_provincia", "provincia", "origen"}
    assert esperadas <= set(delitos.columns)
    assert set(delitos["categoria"]) == {"contra la propiedad", "contra la vida"}
    tipos_validos = {t for lista in gi.TIPOS_DELITO.values() for t in lista}
    assert set(delitos["tipo"]) <= tipos_validos
    for categoria, tipos in gi.TIPOS_DELITO.items():
        assert set(delitos.loc[delitos["categoria"] == categoria, "tipo"]) <= set(tipos)
    assert (delitos["fecha"].dt.year == 2025).all()
    por_provincia = delitos.groupby("codigo_provincia").size()
    for codigo in [f"{i:02d}" for i in range(1, 25)]:
        assert por_provincia.get(codigo, 0) >= 10
    assert "90" not in por_provincia.index
    assert (delitos["origen"] == "simulado").all()
    assert delitos.crs.to_epsg() == 4326


def test_delitos_dentro_de_su_parroquia(delitos, parroquias):
    union = gpd.sjoin(delitos, parroquias[["codigo_parroquia", "geometry"]], predicate="within",
                      lsuffix="delito", rsuffix="zona")
    propios = union[union["codigo_parroquia_delito"] == union["codigo_parroquia_zona"]]
    assert propios["id_delito"].nunique() == len(delitos)


def test_delitos_reproducibles(delitos):
    otra = gi.simular_delitos()
    assert delitos["codigo_parroquia"].tolist() == otra["codigo_parroquia"].tolist()
    assert delitos.geometry.equals(otra.geometry)


def test_calcular_tasa():
    assert gi.calcular_tasa(60, 40_000) == 150
    assert gi.calcular_tasa(1000, 2_000_000) == 50
    serie = gi.calcular_tasa(pd.Series([10, 10]), pd.Series([50_000, 40_000]))
    assert serie.tolist() == [20.0, 25.0]
    with pytest.raises(ErrorGeoIA, match="cero"):
        gi.calcular_tasa(1, 0)


def test_tasas_por_zona():
    zonas = gi.tasas_por_zona("cantones")
    assert len(zonas) == 224
    pequenas = zonas[(zonas["poblacion"] > 0) & (zonas["poblacion"] < 5_000)]
    assert (pequenas["aviso"].str.contains("población pequeña")).all()
    assert zonas["delitos"].sum() == 10_000
    assert (zonas["origen"] == "simulado").all()


def test_conteo_que_miente():
    zonas = gi.tasas_por_zona("cantones")
    destacado = gi.canton_destacado()
    fila = zonas[zonas["codigo_canton"] == destacado].iloc[0]
    assert fila["poblacion"] < 50_000
    assert destacado in zonas.nlargest(10, "tasa")["codigo_canton"].tolist()
    assert destacado not in zonas.nlargest(10, "delitos")["codigo_canton"].tolist()


def test_zonas_con_mayor_tasa():
    tabla = gi.zonas_con_mayor_tasa("parroquias", "Pichincha", 5)
    assert len(tabla) == 5
    assert tabla["tasa"].is_monotonic_decreasing
    assert (tabla["codigo_provincia"] == "17").all()
    with pytest.raises(ErrorGeoIA):
        gi.zonas_con_mayor_tasa("parroquias", None, 0)


def test_tabla_frecuencias(delitos):
    tabla = gi.tabla_frecuencias(delitos, "categoria")
    assert tabla["frecuencia_absoluta"].sum() == 10_000
    assert tabla["frecuencia_relativa_acumulada"].iloc[-1] == 100.0
    assert tabla["frecuencia_absoluta"].is_monotonic_decreasing
    assert list(tabla.columns) == ["categoria", "frecuencia_absoluta", "frecuencia_relativa",
                                   "frecuencia_absoluta_acumulada",
                                   "frecuencia_relativa_acumulada"]


def test_tabla_frecuencias_casos_borde():
    datos = pd.DataFrame({"color": ["rojo", None, "azul", "", "rojo"]})
    tabla = gi.tabla_frecuencias(datos, "color")
    assert dict(zip(tabla["categoria"], tabla["frecuencia_absoluta"])) == {
        "Sin dato": 2, "rojo": 2, "azul": 1}
    assert tabla["categoria"].tolist()[:2] == ["Sin dato", "rojo"]  # empate: alfabético
    with pytest.raises(ErrorGeoIA, match="disponibles"):
        gi.tabla_frecuencias(datos, "talla")
    with pytest.raises(ErrorGeoIA, match="intervalos"):
        gi.tabla_frecuencias(pd.DataFrame({"x": np.arange(100.0)}), "x")
    with pytest.raises(ErrorGeoIA, match="vacía"):
        gi.tabla_frecuencias(datos.iloc[0:0], "color")


def test_describir_capa_y_disponibles():
    descripcion = gi.describir_capa("delitos_simulados")
    assert descripcion["numero_elementos"] == 10_000
    assert descripcion["tipo_geometria"] == "Point"
    assert descripcion["sistema_coordenadas"] == "EPSG:4326"
    assert descripcion["origen"] == "simulado"
    assert set(gi.capas_disponibles()) == {
        "provincias", "cantones", "parroquias", "delitos_simulados", "poblacion_simulada",
        "cafeterias_simuladas", "estaciones_lluvia_simuladas", "meuse"}
    with pytest.raises(ErrorGeoIA, match="Capas disponibles"):
        gi.describir_capa("barrios")


# ---------------------------------------------------------------- US6: tres tipos


def test_estaciones_y_superficie(cantones):
    estaciones = gi.simular_estaciones_lluvia()
    assert len(estaciones) == 25
    assert estaciones["lluvia_mm"].between(600, 1800).all()
    quito = cantones[cantones["codigo_canton"] == "1701"].geometry.iloc[0]
    assert estaciones.within(quito.buffer(1e-9)).all()
    malla = gi.superficie_ilustrativa(estaciones)
    assert len(malla) > 100
    assert malla["lluvia_estimada_mm"].min() >= estaciones["lluvia_mm"].min() - 0.1
    assert malla["lluvia_estimada_mm"].max() <= estaciones["lluvia_mm"].max() + 0.1
    assert (malla["origen"] == "simulado").all()


def test_cargar_meuse():
    puntos, zona = gi.cargar_meuse()
    assert len(puntos) == 155
    assert puntos.crs.to_epsg() == 4326
    assert puntos.geometry.x.between(5.7, 5.8).all()
    assert {"plomo", "zinc", "cobre", "cadmio", "elevacion", "distancia_rio_m"} <= set(
        puntos.columns)
    assert zona.geometry.iloc[0].geom_type == "Polygon"


def test_figuras_tres_tipos():
    figuras = {
        "meuse": gi.graficar_tendencia_meuse("plomo"),
        "conteo_tasa": gi.mapa_conteo_vs_tasa("cantones"),
        "quito": gi.mapa_patron_delitos("QUITO"),
        "guayaquil": gi.mapa_patron_delitos("Guayaquil"),
        "patrones": gi.graficar_patrones(),
        "geoestadistico": gi.graficar_geoestadistico(),
    }
    for nombre, fig in figuras.items():
        assert isinstance(fig, Figure)
        textos = " ".join([fig._suptitle.get_text() if fig._suptitle else ""]
                          + [ax.get_title() for ax in fig.axes])
        if nombre != "meuse":
            assert "simulado" in textos, nombre
    with pytest.raises(ErrorGeoIA):
        gi.mapa_patron_delitos("CUENCA")
    with pytest.raises(ErrorGeoIA):
        gi.graficar_tendencia_meuse("oro")


@pytest.mark.parametrize("tipo", ["aleatorio", "agrupado", "regular"])
def test_simular_patron(tipo):
    capa = gi.simular_patron(tipo)
    assert len(capa) == 200
    assert (capa["patron"] == tipo).all() and (capa["origen"] == "simulado").all()


def test_simular_patron_invalido():
    with pytest.raises(ErrorGeoIA):
        gi.simular_patron("caotico")


# ---------------------------------------------------------------- US8: mapa del tablero


@pytest.mark.parametrize("color", ["tasa", "conteo"])
def test_mapa_provincia(color):
    mapa = gi.mapa_provincia("Pichincha", color_por=color)
    assert isinstance(mapa, folium.Map)
    assert "simulado" in mapa.get_root().render()


def test_mapa_provincia_invalida():
    with pytest.raises(ErrorGeoIA):
        gi.mapa_provincia("Atlantis")
    with pytest.raises(ErrorGeoIA):
        gi.mapa_provincia("Pichincha", color_por="color")


# ---------------------------------------------------------------- Lectura y chequeo de capas


@pytest.mark.parametrize(
    ("nivel", "codigo"),
    [("provincias", "codigo_provincia"), ("cantones", "codigo_canton"),
     ("parroquias", "codigo_parroquia")],
)
def test_chequear_capa_inec(nivel, codigo):
    resultado = gi.chequear_capa(nivel)
    assert resultado["lista_para_usar"], resultado["problemas"]
    assert resultado["columna_codigo"] == codigo
    assert resultado["codigos_duplicados"] == 0 and resultado["codigos_como_texto"]
    assert resultado["sistema_coordenadas"] == "EPSG:4326"


def test_chequear_capa_detecta_problemas():
    capa = gpd.GeoDataFrame({"codigo_zona": [1, 1], "nombre": ["a", None]},
                            geometry=[Point(0, 0), None])
    resultado = gi.chequear_capa(capa)
    assert not resultado["lista_para_usar"]
    texto = " ".join(resultado["problemas"])
    for frase in ("sistema de coordenadas", "vacías", "se repite", "como texto", "vacíos"):
        assert frase in texto
    with pytest.raises(ErrorGeoIA, match="vacía"):
        gi.chequear_capa(capa.iloc[0:0])
    with pytest.raises(ErrorGeoIA, match="no existe"):
        gi.chequear_capa(capa, columna_codigo="codigo_x")


@pytest.mark.parametrize("nivel", ["cantones", "parroquias"])
def test_mapa_limites_provincia(nivel):
    mapa = gi.mapa_limites_provincia("Loja", nivel)
    assert isinstance(mapa, folium.Map)
    assert "Loja" in mapa.get_root().render()
    with pytest.raises(ErrorGeoIA):
        gi.mapa_limites_provincia("Loja", "barrios")
