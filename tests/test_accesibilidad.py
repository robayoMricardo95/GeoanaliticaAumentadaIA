"""Pruebas del módulo 06 · Accesibilidad y cobertura (geoia/accesibilidad.py).

Corren sin internet ni clave: usan las redes y los sectores censales que vienen con el
repositorio. Google se simula.
"""

from __future__ import annotations

import io
import json

import geopandas as gpd
import networkx as nx
import pandas as pd
import pytest
import shapely

from geoia import ErrorGeoIA
from geoia import accesibilidad as ga6
from geoia import tratamiento as gt
from geoia.tools import HERRAMIENTAS_ACCESIBILIDAD

POR_NOMBRE = {h.name: h for h in HERRAMIENTAS_ACCESIBILIDAD}


# ---------------------------------------------------------------- red hecha a mano


def _guardar_red_pequena(carpeta):
    """Cuatro esquinas en cuadrado (100 m por lado) y una diagonal larga pero rápida."""
    coordenadas = {1: (-78.50, -0.20), 2: (-78.4991, -0.20), 3: (-78.4991, -0.2009),
                   4: (-78.50, -0.2009)}
    nodos = gpd.GeoDataFrame(
        {"x": [c[0] for c in coordenadas.values()], "y": [c[1] for c in coordenadas.values()]},
        index=pd.Index(list(coordenadas), name="osmid"),
        geometry=[shapely.Point(c) for c in coordenadas.values()], crs="EPSG:4326")
    tramos = [(1, 2, 100, 2.0), (2, 3, 100, 2.0), (1, 4, 100, 2.0), (4, 3, 100, 2.0),
              (1, 3, 250, 1.0)]       # la diagonal: más larga, pero más rápida
    filas = []
    for u, v, largo, minutos in tramos:
        for a, b in ((u, v), (v, u)):
            filas.append({"u": a, "v": b, "key": 0, "length": float(largo), "minutos": minutos,
                          "highway": "residential",
                          "geometry": shapely.LineString([coordenadas[a], coordenadas[b]])})
    aristas = gpd.GeoDataFrame(filas, geometry="geometry", crs="EPSG:4326")
    destino = carpeta / "red_a_pie"
    destino.mkdir()
    nodos.to_parquet(destino / "nodos.parquet")
    aristas.to_parquet(destino / "aristas.parquet")


def test_red_pequena_corta_contra_rapida(tmp_path):
    _guardar_red_pequena(tmp_path)
    red = ga6.cargar_red("a_pie", carpeta=tmp_path)
    assert red.number_of_nodes() == 4 and red.number_of_edges() == 10
    assert nx.shortest_path_length(red, 1, 3, weight="length") == 200      # por el borde
    assert nx.shortest_path_length(red, 1, 3, weight="minutos") == 1.0     # por la diagonal


def test_sin_redes_da_un_mensaje_claro(tmp_path):
    with pytest.raises(ErrorGeoIA, match="descargar_redes.py"):
        ga6.cargar_red("a_pie", carpeta=tmp_path)


def test_modo_no_valido():
    with pytest.raises(ErrorGeoIA, match="a_pie"):
        ga6.cargar_red("bicicleta")


# ---------------------------------------------------------------- redes reales


def test_resumen_de_las_redes_del_curso():
    a_pie, auto = ga6.resumen_red("a_pie"), ga6.resumen_red("auto")
    assert a_pie["esquinas"] > 60_000 and a_pie["km_de_calle"] > 5_000
    assert auto["esquinas"] > 25_000
    assert a_pie["km_de_calle"] > auto["km_de_calle"]          # a pie hay más calles


def test_ubicar_coordenadas_lugar_y_fuera_de_zona():
    assert ga6.ubicar("-0.2203, -78.5126")[:2] == (-0.2203, -78.5126)
    assert ga6.ubicar((-0.2203, -78.5126))[:2] == (-0.2203, -78.5126)
    lat, lon, descripcion = ga6.ubicar("Hospital Eugenio Espejo")
    assert "OpenStreetMap" in descripcion and -0.3 < lat < -0.1
    with pytest.raises(ErrorGeoIA, match="fuera de Quito urbano"):
        ga6.ubicar("-2.19, -79.88")                            # Guayaquil
    with pytest.raises(ErrorGeoIA, match="No ubiqué"):
        ga6.ubicar("zzzz lugar que no existe zzzz")


def test_la_ruta_por_la_red_nunca_es_menor_que_la_recta():
    ruta = ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)
    fila = ruta.iloc[0]
    assert ruta.crs.to_epsg() == 4326 and ruta.geometry.iloc[0].geom_type == "LineString"
    assert fila["metros_red"] >= fila["metros_recta"] > 6_000
    assert 1.0 <= fila["cociente"] < 1.5


def test_la_mas_rapida_no_tarda_mas_que_la_mas_corta():
    corta = ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, "auto").iloc[0]
    rapida = ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, "auto", "tiempo").iloc[0]
    assert rapida["minutos"] <= corta["minutos"]
    assert corta["metros_red"] <= rapida["metros_red"]
    with pytest.raises(ErrorGeoIA, match="Criterio"):
        ga6.ruta_mas_corta(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA, criterio="bonita")


def test_isocronas_anidadas_y_mas_chicas_que_el_circulo():
    zonas = ga6.isocrona(ga6.PLAZA_GRANDE, [5, 10, 15], metodo="calles")
    assert list(zonas["minutos"]) == [15, 10, 5]
    assert zonas["area_km2"].is_monotonic_decreasing
    grande, chica = zonas.geometry.iloc[0], zonas.geometry.iloc[2]
    assert grande.buffer(1e-6).contains(chica)                 # 5 min queda dentro de 15 min
    assert (zonas["area_km2"] < zonas["area_buffer_km2"]).all()


def test_comparar_metodos_isocrona():
    tabla = ga6.comparar_metodos_isocrona(ga6.PLAZA_GRANDE, 10).set_index("metodo")
    assert list(tabla.index) == ["convexa", "concava", "calles", "buffer"]
    assert tabla.loc["convexa", "area_km2"] >= tabla.loc["concava", "area_km2"]


@pytest.mark.parametrize("minutos", [0, 61, "x"])
def test_minutos_fuera_de_rango(minutos):
    with pytest.raises(ErrorGeoIA, match="minutos"):
        ga6.isocrona(ga6.PLAZA_GRANDE, minutos)


# ---------------------------------------------------------------- cobertura


def test_poblacion_de_los_sectores():
    sectores = ga6.cargar_poblacion_sectores()
    assert len(sectores) > 4_700 and sectores.crs.to_epsg() == 4326
    assert sectores["codigo_sector"].str.fullmatch(r"170150\d{6}").all()
    assert int(sectores["poblacion"].sum()) == 1_775_989


def test_cobertura_suma_bien():
    resultado = ga6.cobertura("upc", 15, "a_pie")
    assert resultado["poblacion_cubierta"] + resultado["poblacion_no_cubierta"] == \
        resultado["poblacion_total"] == 1_775_989
    assert 60 < resultado["porcentaje"] < 90 and resultado["puntos"] > 150
    sectores = resultado["sectores"]
    assert sectores["fraccion_cubierta"].between(0, 1).all()
    assert resultado["poligono"].is_valid and not resultado["poligono"].is_empty
    en_auto = ga6.cobertura("upc", 15, "auto")
    assert en_auto["porcentaje"] >= resultado["porcentaje"]    # en auto se llega más lejos


def test_cobertura_no_cambia_si_se_modifica_la_copia():
    primera = ga6.cobertura("hospitales", 15)
    primera["sectores"]["poblacion_cubierta"] = 0
    assert ga6.cobertura("hospitales", 15)["poblacion_cubierta"] > 0


def test_zonas_desatendidas_ordenadas():
    zonas = ga6.zonas_desatendidas("upc", 15, cantidad=5)
    assert len(zonas) == 5 and zonas["codigo_zona"].str.len().eq(9).all()
    assert zonas["poblacion_sin_cobertura"].is_monotonic_decreasing
    sectores = ga6.zonas_desatendidas("upc", 15, cantidad=3, nivel="sector")
    assert sectores["codigo_sector"].str.len().eq(12).all()
    with pytest.raises(ErrorGeoIA, match="Servicio"):
        ga6.cobertura("bancos")


def test_mapa_de_cobertura():
    mapa = ga6.mapa_cobertura("colegios", 10, cantidad=5)
    assert "Zonas desatendidas" in mapa.get_root().render()


# ---------------------------------------------------------------- Google (simulado)


def test_google_sin_clave(monkeypatch):
    monkeypatch.setattr(gt, "hay_clave_google", lambda: False)
    tabla = ga6.comparar_con_google(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)
    assert list(tabla["fuente"]) == ["OpenStreetMap", "Google"]
    assert pd.isna(tabla.loc[1, "minutos"]) and "opcional" in tabla.loc[1, "nota"]


def test_google_simulado(monkeypatch):
    monkeypatch.setattr(gt, "hay_clave_google", lambda: True)
    monkeypatch.setenv("GOOGLE_MAPS_API_KEY", "clave-de-prueba")
    pedidos = []

    def falso_urlopen(pedido, timeout):
        pedidos.append(json.loads(pedido.data))
        respuesta = io.BytesIO(json.dumps(
            {"routes": [{"duration": "1260s", "distanceMeters": 8100}]}).encode())
        respuesta.__enter__ = lambda: respuesta
        respuesta.__exit__ = lambda *a: None
        return respuesta

    monkeypatch.setattr(ga6.urllib.request, "urlopen", falso_urlopen)
    tabla = ga6.comparar_con_google(ga6.PLAZA_GRANDE, ga6.PARQUE_LA_CAROLINA)
    assert tabla.loc[1, "minutos"] == 21.0 and tabla.loc[1, "metros"] == 8100
    assert "Google" in tabla.loc[1, "nota"]
    assert pedidos[0]["routingPreference"] == "TRAFFIC_AWARE"


# ---------------------------------------------------------------- taller


def test_taller_pendiente_correcto_e_incorrecto(capsys):
    assert ga6.revisar("taller_1", None) is None
    respuestas = ga6._respuestas_taller()
    for ejercicio, valor in respuestas.items():
        assert ga6.revisar(ejercicio, valor) is True
    assert ga6.revisar("taller_2", 1.0) is False
    assert ga6.revisar("taller_3", "170150000") is False
    salida = capsys.readouterr().out
    assert str(respuestas["taller_1"]) not in salida           # no revela la respuesta
    with pytest.raises(ErrorGeoIA):
        ga6.revisar("taller_9", 1)


def test_revisar_propuesta(capsys):
    assert ga6.revisar_propuesta(None) is None
    assert ga6.revisar_propuesta("Hospital Eugenio Espejo") is False   # zona ya cubierta
    assert ga6.revisar_propuesta("-0.0892, -78.5048") is True          # norte desatendido
    assert "✔ propuesta" in capsys.readouterr().out


# ---------------------------------------------------------------- herramientas del agente


def _llamar(nombre, argumentos):
    return POR_NOMBRE[nombre].invoke({"type": "tool_call", "id": "1", "name": nombre,
                                      "args": argumentos})


def test_herramientas_de_accesibilidad():
    ruta = _llamar("ruta_mas_corta", {"origen": ga6.PLAZA_GRANDE,
                                      "destino": ga6.PARQUE_LA_CAROLINA})
    assert "línea recta" in ruta.content and ruta.artifact is not None
    zona = _llamar("isocrona", {"punto": ga6.PLAZA_GRANDE, "minutos": 10})
    assert "km²" in zona.content and zona.artifact is not None
    cubierta = POR_NOMBRE["poblacion_cubierta"].invoke({"servicio": "upc"})
    assert "Censo 2022" in cubierta and "1 775 989" in cubierta
    desatendidas = _llamar("zonas_desatendidas", {"cantidad": 3})
    assert desatendidas.content.count("| 170150") == 3


def test_herramientas_responden_sin_fallar():
    fuera = POR_NOMBRE["ruta_mas_corta"].invoke({"origen": "-2.19, -79.88",
                                                "destino": ga6.PLAZA_GRANDE})
    assert "fuera de Quito urbano" in fuera
    malo = POR_NOMBRE["poblacion_cubierta"].invoke({"servicio": "bancos"})
    assert "no es válido" in malo
