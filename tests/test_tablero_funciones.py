"""Pruebas de las funciones del módulo 04 (geoia.tablero).

Las que necesitan Data Points llevan ``requiere_data_points``. Las vistas SQLite se prueban en
archivos temporales.
"""

import sqlite3

import folium
import pytest
from conftest import requiere_data_points

from geoia import ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tablero as gb
from geoia import tratamiento as gt

# ---------------------------------------------------------------- filtros en cadena


def test_cadena_de_filtros_en_las_24_provincias():
    for codigo in gi.listar_provincias()["codigo_provincia"]:
        cantones = gb.opciones_cantones(codigo)
        assert len(cantones) and cantones["codigo"].str.startswith(codigo).all(), codigo
    parroquias = gb.opciones_parroquias("1701")
    assert parroquias["codigo"].str.startswith("1701").all()
    assert gb.opciones_cantones("Azuay")["nombre"].is_monotonic_increasing
    with pytest.raises(ErrorGeoIA, match="4 dígitos"):
        gb.opciones_parroquias(1701.0)


# ---------------------------------------------------------------- indicadores


@requiere_data_points
def test_indicadores_iguales_a_los_modulos_02_y_03():
    tasas = go.tasas_por_provincia().set_index("codigo_provincia")
    conteos = go.contar_por_zona("provincias").set_index("codigo_provincia")["incidentes"]
    cajeros = gt.cargar_cajeros()
    abril = cajeros[cajeros["mes"] == "2020-04-01"]
    for codigo in gi.listar_provincias()["codigo_provincia"]:
        datos = gb.indicadores(codigo)
        assert datos["incidentes"] == conteos[codigo], codigo
        if datos["tasa"] is not None:
            assert datos["tasa"] == pytest.approx(tasas.loc[codigo, "tasa"]), codigo
        verde = gt.resumen_semaforo(abril, codigo).set_index("semaforo").loc["verde", "porcentaje"]
        assert datos["porcentaje_cajeros_verde"] == pytest.approx(verde), codigo
    assert gb.indicadores("Galápagos")["tasa"] is None
    quito = gb.indicadores("17", "1701", "170150")
    assert quito["zona"] == "Quito" and quito["incidentes"] > 0
    assert set(quito["origen"]) == {"incidentes", "tasa", "delito_mas_frecuente",
                                    "porcentaje_cajeros_verde"}


@requiere_data_points
def test_frecuencias_y_ranking():
    tabla = gb.frecuencias_seleccion("17", "1701", cantidad=3)
    assert len(tabla) == 3 and tabla["frecuencia_absoluta"].is_monotonic_decreasing
    ranking = gb.ranking_tasas()
    assert ranking["tasa"].is_monotonic_decreasing and len(ranking) == 23


# ---------------------------------------------------------------- mapa y clic


@requiere_data_points
@pytest.mark.parametrize("nivel", gb.NIVELES_MAPA)
def test_mapa_tablero_los_tres_niveles(nivel):
    mapa = gb.mapa_tablero("Pichincha", "1701", nivel=nivel)
    assert isinstance(mapa, folium.Map)
    if nivel == "parroquias":
        assert "codigo_parroquia" in mapa.get_root().render()   # el clic sabe qué se tocó


def test_mapa_tablero_nivel_invalido():
    with pytest.raises(ErrorGeoIA, match="Nivel"):
        gb.mapa_tablero("17", nivel="barras")


def test_parroquia_desde_clic():
    clic = {"last_active_drawing": {"properties": {"codigo_parroquia": "170150",
                                                   "incidentes": 10}}}
    assert gb.parroquia_desde_clic(clic) == "170150"
    assert gb.parroquia_desde_clic({"last_active_drawing": None}) is None
    assert gb.parroquia_desde_clic({"last_active_drawing": {"properties": {"subcircuito": "X"}}}) \
        is None
    assert gb.parroquia_desde_clic(None) is None


# ---------------------------------------------------------------- vistas (SQLite)


def test_guardar_listar_y_cargar_vista(tmp_path):
    base = tmp_path / "vistas.sqlite"
    filtros = {"provincia": "Pichincha", "canton": "1701", "parroquia": "170150",
               "tipo_delito": "HURTO", "nivel": "parroquias"}
    assert gb.guardar_vista("Hurtos en Quito", filtros, base) is False
    assert gb.guardar_vista("  Hurtos en Quito ", {**filtros, "nivel": "calor"}, base) is True
    vistas = gb.listar_vistas(base)
    assert vistas["nombre"].tolist() == ["Hurtos en Quito"]           # no se duplica
    # "sesión nueva": otra conexión al mismo archivo
    vista = gb.cargar_vista("Hurtos en Quito", base)
    assert vista == {"provincia": "17", "canton": "1701", "parroquia": "170150",
                     "tipo_delito": "HURTO", "nivel": "calor"}


def test_vistas_validan_nombre_y_coherencia(tmp_path):
    base = tmp_path / "vistas.sqlite"
    with pytest.raises(ErrorGeoIA, match="entre 1 y 60"):
        gb.guardar_vista("", {"provincia": "17"}, base)
    with pytest.raises(ErrorGeoIA, match="entre 1 y 60"):
        gb.guardar_vista("x" * 61, {"provincia": "17"}, base)
    with pytest.raises(ErrorGeoIA, match="No hay ninguna vista"):
        gb.cargar_vista("no existe", base)
    gb.guardar_vista("dañada", {"provincia": "17"}, base)
    with sqlite3.connect(base) as conexion:              # alguien la editó a mano
        conexion.execute("UPDATE vistas SET canton = '0901' WHERE nombre = 'dañada'")
    with pytest.raises(ErrorGeoIA, match="dañada"):
        gb.cargar_vista("dañada", base)


def test_vistas_archivo_corrupto_se_reemplaza(tmp_path, capsys):
    base = tmp_path / "vistas.sqlite"
    base.write_bytes(b"esto no es una base de datos" * 20)
    assert gb.listar_vistas(base).empty
    assert (tmp_path / "vistas.sqlite.danado").exists()
    assert "dañada" in capsys.readouterr().out


def test_las_herramientas_no_tocan_las_vistas():
    import inspect

    from geoia import tools

    texto = inspect.getsource(tools)
    assert "import tablero" not in texto and "guardar_vista" not in texto   # FR-029
    assert len(tools.HERRAMIENTAS_DATOS) == 11                              # el módulo 04 no agregó herramientas


# ---------------------------------------------------------------- revisión de páginas


def test_revision_detecta_la_pagina_mala_sin_mostrar_la_clave(capsys):
    revision = gb.revisar_pagina("app/ejemplos/pagina_mala.py")
    assert revision["estado"].tolist() == ["✘", "✘", "✘", "✘", "✘", "✔"]
    assert revision.attrs["aprobada"] is False
    assert "EJEMPLOFALSO123" not in revision.to_string()
    assert gb.mostrar_revision("app/ejemplos/pagina_mala.py") is False
    assert "EJEMPLOFALSO123" not in capsys.readouterr().out


def test_revision_pendiente_si_no_existe():
    revision = gb.revisar_pagina("app/pages/no_existe.py")
    assert (revision["estado"] == "pendiente").all()
    assert gb.mostrar_revision("app/pages/no_existe.py") is None


def test_revision_sin_ejecutar_y_con_error_de_sintaxis(tmp_path):
    rota = tmp_path / "rota.py"
    rota.write_text("import streamlit as st\nst.title('x'\n", encoding="utf-8")
    revision = gb.revisar_pagina(rota, ejecutar=False)
    assert revision["estado"].iloc[0] == "✘" and revision["estado"].iloc[5] == "pendiente"


@requiere_data_points
@pytest.mark.parametrize("pagina", ["app/pages/04_resumen.py", "app/pages/04_mapa.py",
                                    "app/pages/05_asistente.py", "app/pages/03_tratamiento.py",
                                    "app/ejemplos/cajeros_por_institucion.py"])
def test_paginas_oficiales_pasan_la_lista(pagina):
    revision = gb.revisar_pagina(pagina)
    assert revision.attrs["aprobada"], revision.to_string()
