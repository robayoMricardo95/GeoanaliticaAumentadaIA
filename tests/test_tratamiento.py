"""Pruebas de las funciones oficiales del módulo 03 (geoia.tratamiento).

Las pruebas marcadas con ``requiere_data_points`` se omiten si falta la carpeta
datos/publicos/Data Points (se descarga de Drive). El resto usa tablas pequeñas escritas aquí
y las capas oficiales del repositorio.
"""

import numpy as np
import pandas as pd
import pytest
import shapely
from conftest import requiere_data_points
from shapely.ops import nearest_points

from geoia import ErrorGeoIA
from geoia import operaciones as go
from geoia import tratamiento as gt

# ---------------------------------------------------------------- tablas pequeñas


def _cajero(id_cajero, lat, lon, provincia="17", mes="2020-01-01"):
    return {"id_cajero": id_cajero, "mes": pd.Timestamp(mes), "institucion": "BANCO X",
            "numero_cajero": id_cajero, "direccion": "AV AMAZONAS",
            "latitud_original": lat, "longitud_original": lon, "codigo_provincia": provincia}


def _punto_a_metros_del_borde(provincia: str, metros: float) -> tuple[float, float]:
    """Un punto fuera de la provincia, a ``metros`` de su borde (lat, lon en grados)."""
    poligono = gt._provincias_en_metros()[provincia]
    referencia = poligono.boundary.interpolate(0.37, normalized=True)
    afuera = poligono.buffer(metros, quad_segs=64).boundary
    punto = nearest_points(afuera, referencia)[0]
    lon, lat = go.gpd.GeoSeries([punto], crs=32717).to_crs(4326).iloc[0].coords[0]
    return lat, lon


@pytest.fixture(scope="module")
def tabla_semaforo():
    lat_borde, lon_borde = _punto_a_metros_del_borde("17", 120)
    filas = [
        _cajero("ALTA", "-0.18", "-78.48"),                       # Quito, bien escrito
        _cajero("SIGNO", "-0.18", "78.48"),                        # le falta el signo menos
        _cajero("DECIMAL", "-219000", "-79.9", provincia="09"),   # Guayaquil sin punto
        _cajero("AMBIGUO", "-180000", "-78.48"),                   # 2 versiones en Pichincha
        _cajero("HEREDA", "-0.200", "-78.49", mes="2020-01-01"),
        _cajero("HEREDA", "-0.201", "-78.49", mes="2020-02-01"),
        _cajero("HEREDA", "-0.300", "-78.49", mes="2020-03-01"),
        _cajero("HEREDA", "NO DEFINIDO", "NO DEFINIDO", mes="2020-04-01"),
        _cajero("BORDE", str(lat_borde), str(lon_borde)),
        _cajero("GALAPAGOS", "-0.7432", "-90.3137", provincia="20"),
        _cajero("VACIO", "NO DEFINIDO", "NO DEFINIDO"),
        _cajero("MAR", "-1.0", "-82.5", provincia="13"),           # en el Pacífico
    ]
    tabla = pd.DataFrame(filas)
    tabla["latitud_leida"] = gt.convertir_coordenada(tabla["latitud_original"])
    tabla["longitud_leida"] = gt.convertir_coordenada(tabla["longitud_original"])
    return tabla


# ---------------------------------------------------------------- base


def test_convertir_coordenada():
    valores = gt.convertir_coordenada(["-0,19 ", "-0.19,", "\xa0-78.5", "NO DEFINIDO", "", None,
                                       "-0.1.9"]).tolist()
    assert valores[:3] == [-0.19, -0.19, -78.5]
    assert all(np.isnan(v) for v in valores[3:])


def test_unificar_instituciones_con_tabla_visible():
    tabla = pd.DataFrame({"institucion_escrita": ["CACEZCH", "CACECH", "Bco. Andino",
                                                  "BANCO ANDINO", "BANCO DEL PACÍFICO"]})
    salida, reporte = gt.unificar_instituciones(tabla)
    assert salida["institucion"].tolist() == ["CACECH", "CACECH", "BANCO ANDINO",
                                              "BANCO ANDINO", "BANCO DEL PACIFICO"]
    assert reporte.iloc[0]["regla"] == "tabla de reemplazos"
    assert reporte["registros"].sum() == 3


def test_resolver_pertenencia_corrige_por_codigo():
    tabla = pd.DataFrame({"provincia_escrita": ["Los Ríos", "TUNGURAHUA", "PICHINCHA", "XX"],
                          "ciudad_escrita": ["COLIMES", "BAÑOS", "QUITO", "QUITO"]})
    salida = gt.resolver_pertenencia(tabla)
    assert salida["codigo_provincia"].tolist()[:3] == ["09", "18", "17"]
    assert salida["consistencia"].iloc[0] == "provincia corregida (de 12 a 09)"
    assert salida["consistencia"].iloc[1] == "ok"   # Baños de Agua Santa, no la de Azuay
    assert salida["consistencia"].iloc[3] == "provincia sin cruzar"
    assert salida["codigo_canton"].iloc[2] == "1701"


@requiere_data_points
def test_cargar_cajeros_sin_validar():
    cajeros = gt.cargar_cajeros(validados=False)
    assert len(cajeros) == 25028
    assert cajeros["mes"].dt.month.unique().tolist() == [1, 2, 3, 4]
    assert pd.api.types.is_string_dtype(cajeros["codigo_provincia"])
    assert cajeros["codigo_provincia"].notna().all()
    assert (cajeros["origen"] == gt.ROTULO_CAJEROS).all()
    assert not cajeros.duplicated(["id_cajero", "mes"]).any()


# ---------------------------------------------------------------- US1 diagnóstico


def test_diagnosticar_calidad_no_modifica(tabla_semaforo):
    tabla = tabla_semaforo.assign(
        nombre_cajero=["A"] * len(tabla_semaforo), provincia_escrita="P", ciudad_escrita="C",
        consistencia=["ok"] * (len(tabla_semaforo) - 1) + ["ciudad sin cruzar"])
    copia = tabla.copy()
    diagnostico = gt.diagnosticar_calidad(tabla)
    assert tabla.equals(copia)
    assert diagnostico["dimension"].tolist() == ["completitud", "validez", "unicidad",
                                                 "consistencia", "exactitud"]
    conteo = diagnostico.set_index("dimension")["registros"]
    assert conteo["completitud"] == 2          # HEREDA abril y VACIO
    assert conteo["validez"] == 2              # las dos latitudes sin punto decimal
    assert conteo["consistencia"] == 1
    assert conteo["exactitud"] >= 3            # SIGNO, BORDE y MAR


@requiere_data_points
def test_diagnostico_y_provincia_ciudad_reales():
    cajeros = gt.cargar_cajeros(validados=False)
    conteo = gt.diagnosticar_calidad(cajeros).set_index("dimension")["registros"]
    assert conteo["completitud"] == 92 and conteo["validez"] >= 100
    raros = gt.revisar_provincia_ciudad(cajeros)
    concordia = raros[raros["ciudad_escrita"] == "LA CONCORDIA"]
    assert concordia["codigo_provincia"].iloc[0] == "08"   # el "EMESRALDAS" del script 3.2


# ---------------------------------------------------------------- US2 direcciones


def test_limpiar_direccion():
    assert gt.limpiar_direccion("Av. Amazonas N36-152 y NNUU, s/n") == "AV AMAZONAS N36 152 Y NNUU"
    assert gt.limpiar_direccion("Rumiñahui S / N") == "RUMIÑAHUI"
    assert gt.limpiar_direccion(None) == "" and gt.limpiar_direccion(np.nan) == ""


def test_palabras_vacias_y_numeros():
    vacias = gt.palabras_vacias()
    assert "SECTOR" in vacias and "DE" in vacias
    assert not any(ch.isdigit() for p in vacias for ch in p)
    assert gt.palabras_direccion("Calle 10 de Agosto 152, sector La Y") == ["10", "AGOSTO", "152"]


def test_similitud_y_escala():
    assert gt.similitud_direcciones("Av. Amazonas y NNUU", "amazonas y nnuu s/n") == 1.0
    assert gt.similitud_direcciones("AMAZONAS", "SHYRIS") == 0.0
    assert np.isnan(gt.similitud_direcciones("sector", "AMAZONAS"))
    pares = gt.similitud_direcciones(["AMAZONAS COLON", "AMAZONAS COLON"],
                                     ["AMAZONAS COLON", "AMAZONAS SHYRIS"])
    assert pares[0] == 1.0 and pares[1] == pytest.approx(0.5)
    decisiones = gt.clasificar_similitud([0.5, 0.49, 0.3, 0.25, 0.2, 0.19, np.nan]).tolist()
    assert decisiones == ["aprueba", "semi aprueba", "revisar", "existen problemas",
                          "existen problemas", "problemas", "sin dirección"]
    assert gt.clasificar_similitud(0.25) == "existen problemas"
    with pytest.raises(ErrorGeoIA):
        gt.similitud_direcciones(["A"], ["A", "B"])


def test_par_mas_parecido_solo_dentro_del_grupo():
    tabla = pd.DataFrame({
        "direccion": ["AV AMAZONAS Y COLON", "AMAZONAS Y COLON", "AV AMAZONAS Y COLON",
                      "AV AMAZONAS"],
        "codigo_subcircuito": ["Q1", "Q1", "LAGO", "LAGO"],
        "id_cajero": ["A-1", "A-1", "B-1", "C-1"],
    })
    salida = gt.par_mas_parecido(tabla)
    # A-1 aparece dos veces (dos meses): no se compara consigo mismo, así que no tiene par
    assert salida["decision"].iloc[0] == "sin par"
    # B-1 solo puede compararse con C-1 (mismo subcircuito), no con la de Quito
    assert salida["par_mas_parecido"].iloc[2] == "AV AMAZONAS"
    assert salida["similitud"].iloc[2] == pytest.approx(1 / np.sqrt(2), abs=1e-6)
    estandar = gt.estandarizar_direcciones(tabla)
    assert {"direccion_limpia", "palabras", "decision"} <= set(estandar.columns)


# ---------------------------------------------------------------- US3 semáforo


def test_corregir_latitud_y_longitud():
    lat = gt.corregir_latitud(["-1226826", "NO DEFINIDO"])
    assert list(lat.columns) == list(gt._VERSIONES_LATITUD)
    assert lat.loc[0, "-d.ddd"] == pytest.approx(-1.226826)
    assert lat.loc[0, "-0.d"] == pytest.approx(-0.1226826)
    assert lat.loc[0, "d.ddd"] == pytest.approx(1.226826)   # dentro del rango, sin signo
    assert lat.iloc[1].isna().all()
    lon = gt.corregir_longitud(["-7.989504", "-78.4", "-90.31"])
    assert lon.loc[0, "-dd.resto"] == pytest.approx(-79.89504)
    assert lon.loc[1, "original"] == pytest.approx(-78.4)
    assert lon.iloc[2].isna().all()          # Galápagos: la regla -7X/-8X no sirve


def test_validar_coordenadas_cada_caso(tabla_semaforo):
    v = gt.validar_coordenadas(tabla_semaforo).set_index(
        tabla_semaforo["id_cajero"] + "-" + tabla_semaforo["mes"].dt.month.astype(str))
    assert v["calidad"].notna().all() and v["calidad"].isin(gt.CALIDADES).all()
    assert v.loc["ALTA-1", "calidad"] == "alta" and v.loc["ALTA-1", "semaforo"] == "verde"
    assert v.loc["SIGNO-1", "calidad"] == "baja"
    assert v.loc["SIGNO-1", "longitud"] == pytest.approx(-78.48)
    assert v.loc["DECIMAL-1", "calidad"] == "baja"
    assert v.loc["DECIMAL-1", "latitud"] == pytest.approx(-2.19)
    assert v.loc["AMBIGUO-1", "calidad"] == "ambigua"
    assert np.isnan(v.loc["AMBIGUO-1", "latitud"])
    assert v.loc["HEREDA-4", "calidad"] == "media (herencia)"
    assert v.loc["HEREDA-4", "latitud"] == pytest.approx(-0.201)   # mediana, no promedio
    assert v.loc["HEREDA-4", "dispersion_m"] > 0
    assert v.loc["BORDE-1", "calidad"] == "media (distancia 150)"
    assert 100 < v.loc["BORDE-1", "distancia_borde_m"] <= 150
    assert v.loc["GALAPAGOS-1", "calidad"] == "alta"
    assert "Galápagos" in v.loc["GALAPAGOS-1", "nota"]
    assert v.loc["VACIO-1", "calidad"] == "sin corregir"
    assert v.loc["MAR-1", "semaforo"] == "rojo"
    assert v.crs.to_epsg() == 4326


def test_imputar_marca_y_excluye(tabla_semaforo):
    v = gt.validar_coordenadas(tabla_semaforo, imputar=True)
    imputados = v[v["calidad"] == "imputada"]
    assert len(imputados) == 1 and (imputados["semaforo"] == "gris").all()
    assert imputados.geometry.notna().all()
    assert "imputada" not in set(gt.puntos_para_analisis(v)["calidad"])
    assert "imputada" not in set(gt.validar_coordenadas(tabla_semaforo)["calidad"])


def test_resumen_semaforo_suma_total(tabla_semaforo):
    v = gt.validar_coordenadas(tabla_semaforo)
    resumen = gt.resumen_semaforo(v)
    assert resumen["semaforo"].tolist() == list(gt.COLORES_SEMAFORO)
    assert resumen["registros"].sum() == len(tabla_semaforo)


@requiere_data_points
def test_semaforo_real_y_comparacion_con_r():
    cajeros = gt.cargar_cajeros()
    resumen = gt.resumen_semaforo(cajeros).set_index("semaforo")
    assert resumen["registros"].sum() == 25028                      # SC-001
    assert resumen.loc[["verde", "amarillo"], "porcentaje"].sum() >= 95   # SC-003
    verdes = cajeros[cajeros["semaforo"] == "verde"]
    assert gt._dentro_de(verdes["codigo_provincia"], verdes.geometry.x, verdes.geometry.y).all()
    distancia = cajeros[cajeros["calidad"].str.startswith("media (distancia")]
    assert (distancia["distancia_borde_m"] <= 200).all()
    confiables = gt.puntos_para_analisis(cajeros)
    assert confiables["codigo_subcircuito"].notna().mean() > 0.95
    comparacion = gt.comparar_con_r(cajeros)
    assert comparacion["coincidencia"] >= 0.95                       # SC-002
    assert comparacion["filas_cruzadas"] > 10000


@requiere_data_points
def test_explicar_reparacion_reproduce_modulo_02():
    explicacion = gt.explicar_reparacion()
    incidentes = go.cargar_incidentes(reparados=True)
    assert (explicacion["estado_coordenadas"].to_numpy()
            == incidentes["estado_coordenadas"].to_numpy()).all()             # SC-004
    assert round(100 * (explicacion["estado_coordenadas"] == "reparada").mean(), 2) == 99.65
    reparadas = explicacion["estado_coordenadas"] == "reparada"
    assert np.allclose(explicacion.loc[reparadas, "latitud"],
                       incidentes.loc[reparadas.to_numpy()].geometry.y)


@requiere_data_points
def test_mapa_semaforo_y_filtros():
    cajeros = gt.cargar_cajeros()
    mapa = gt.mapa_semaforo(cajeros, "Guayas", mes="2020-04-01")
    assert "Semáforo" in mapa.get_root().render()
    with pytest.raises(ErrorGeoIA, match="institución"):
        gt.resumen_semaforo(cajeros, institucion="BANCO QUE NO EXISTE")


# ---------------------------------------------------------------- US4 geocodificación


def _catalogo_pequeno():
    return go.gpd.GeoDataFrame({
        "id_cajero": ["A-1", "B-1"], "institucion": ["X", "Y"],
        "direccion": ["AV 10 DE AGOSTO Y CUERO Y CAICEDO", "AV GUAYAS Y MALECON"],
        "codigo_canton": ["1701", "0901"],
        "direccion_limpia": ["AV 10 DE AGOSTO Y CUERO Y CAICEDO", "AV GUAYAS Y MALECON"],
        "documento": gt._documentos(["AV 10 DE AGOSTO Y CUERO Y CAICEDO", "AV GUAYAS Y MALECON"]),
    }, geometry=[shapely.Point(-78.49, -0.19), shapely.Point(-79.88, -2.19)], crs=4326)


def test_geocodificar_catalogo_mismo_canton_y_sin_centroide():
    catalogo = _catalogo_pequeno()
    r = gt.geocodificar(["10 de Agosto y Cuero y Caicedo", "Malecón y Guayas", "calle inventada"],
                        "Quito", catalogo=catalogo)
    assert r["resultado"].tolist() == ["encontrado", "sin resultado", "sin resultado"]
    assert r.geometry.iloc[0].equals(catalogo.geometry.iloc[0])
    assert r.geometry.iloc[1:].isna().all()                  # nunca el centro del cantón
    assert "1701" in r["motivo"].iloc[1]                     # Guayaquil no es de Quito
    assert gt.geocodificar("Malecón y Guayas", "0901", catalogo=catalogo)["resultado"].iloc[0] \
        == "encontrado"
    with pytest.raises(ErrorGeoIA, match="cantón"):
        gt.geocodificar("x", "Atlantis", catalogo=catalogo)


def test_nominatim_usa_lo_guardado_sin_red(monkeypatch):
    import geopy.geocoders

    def prohibido(*args, **kwargs):
        raise AssertionError("no debe consultar internet")

    monkeypatch.setattr(geopy.geocoders, "Nominatim", prohibido)
    r = gt.geocodificar_nominatim()
    assert len(r) == 30 and r["guardado"].all()
    assert set(r["intento"]) == {"cruce", "solo la calle"}
    with pytest.raises(ErrorGeoIA, match="20"):
        gt.geocodificar_nominatim([f"calle {i}" for i in range(21)])


def test_nominatim_sin_red_vuelve_a_lo_guardado(monkeypatch):
    import geopy.geocoders

    class SinRed:
        def __init__(self, *args, **kwargs):
            pass

        def geocode(self, *args, **kwargs):
            raise OSError("sin internet")

    monkeypatch.setattr(geopy.geocoders, "Nominatim", SinRed)
    r = gt.geocodificar_nominatim(["Avenida Patria, Quito, Ecuador"], usar_guardado=False)
    assert r["guardado"].all() and r["resultado"].iloc[0] == "encontrado"


def test_muestra_direcciones_determinista_y_sobre_las_vias():
    a, b = gt.muestra_direcciones(10), gt.muestra_direcciones(10)
    assert a["direccion_desordenada"].tolist() == b["direccion_desordenada"].tolist()
    assert (a["origen"] == "simulado").all()
    vias = go.cargar_osm("vias").to_crs(32717)
    reales = a.geometry.to_crs(32717)
    assert all(vias.distance(p).min() < 1 for p in reales)


# ---------------------------------------------------------------- US5 IA opcional


class _ModeloFalso:
    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, mensajes):
        if isinstance(self.respuesta, Exception):
            raise self.respuesta
        return self.respuesta


def test_separar_campos_con_reglas():
    campos = gt.separar_campos("Av. Amazonas N36-152 y Naciones Unidas, frente al CC, Quito")
    assert campos["calle_principal"] == "AV AMAZONAS" and campos["numero"] == "N36 152"
    assert campos["interseccion"] == "NACIONES UNIDAS"
    assert campos["referencia"] == "FRENTE AL CC" and campos["canton"] == "QUITO"
    assert gt.separar_campos(None)["calle_principal"] == ""


def test_ia_sin_clave_avisa(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    monkeypatch.setenv("MODELO_ESPECIALISTA", "")
    assert gt.hay_clave_ia() is False
    with pytest.raises(ErrorGeoIA, match="clave"):
        gt.estandarizar_direccion_ia("av amazonas y colon")
    tabla = gt.comparar_metodos(gt.muestra_direcciones(5))
    assert list(tabla.index) == ["reglas"]


def test_ia_valida_que_no_invente():
    texto = "av amazonas y colon, frente al parque"
    correcta = {"calle_principal": "Avenida Amazonas", "numero": "", "interseccion": "Colón",
                "referencia": "frente al parque", "canton": ""}
    r = gt.estandarizar_direccion_ia(texto, modelo=_ModeloFalso(correcta))
    assert r["estado"] == "aceptada" and r["interseccion"] == "COLON"
    inventa = {**correcta, "numero": "N24-55", "canton": "Quito"}
    r = gt.estandarizar_direccion_ia(texto, modelo=_ModeloFalso(inventa))
    assert r["estado"] == "para revisión" and r["numero"] == "" and "N24" in r["nota"]
    r = gt.estandarizar_direccion_ia(texto, modelo=_ModeloFalso(TimeoutError()))
    assert r["estado"] == "para revisión"
    r = gt.estandarizar_direccion_ia(texto, modelo=_ModeloFalso({"calle_principal": "X"}))
    assert r["estado"] == "para revisión"


# ---------------------------------------------------------------- US6 taller


def test_revisar_pendiente_y_ejercicio_invalido(capsys):
    assert gt.revisar("taller_1", None) is None
    assert gt.revisar("taller_2", ...) is None
    assert "pendiente" in capsys.readouterr().out
    with pytest.raises(ErrorGeoIA, match="no existe"):
        gt.revisar("taller_9", 1)


@requiere_data_points
def test_revisar_acepta_correctas_y_rechaza_incorrectas(capsys):
    correctas = gt._respuestas_taller()
    for ejercicio, valor in correctas.items():
        assert gt.revisar(ejercicio, valor) is True
    assert gt.revisar("taller_4", correctas["taller_4"].lower()) is True
    assert gt.revisar("taller_3", correctas["taller_3"] + 1) is False
    salida = capsys.readouterr().out
    assert "✔" in salida and str(correctas["taller_2"]) not in salida
