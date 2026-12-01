"""Módulo 04 · Tableros en Streamlit.

Funciones de apoyo del tablero del curso. Las páginas de ``app/`` solo llaman a estas
funciones (y a las de los módulos 01 a 03): no calculan nada por su cuenta (regla 5).

- **Filtros en cadena**: provincia → cantón → parroquia, siempre por código DPA como texto.
- **Indicadores**: las mismas cifras de los módulos 02 y 03, juntas.
- **Mapa conectado**: el mapa que dibuja la selección y el clic que vuelve al tablero.
- **Memoria**: vistas guardadas en una base SQLite pequeña (antesala del módulo 05).
- **Revisión**: la lista de chequeo de 6 puntos para revisar una página generada con IA.

Regla del curso: se dibuja en grados (EPSG:4326); las medidas en metros (EPSG:32717) se hacen
solo dentro de ``geoia``.
"""

from __future__ import annotations

import ast
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import folium
import pandas as pd

from geoia import DATOS_GENERADOS, RAIZ, ErrorGeoIA
from geoia import introduccion as gi
from geoia import operaciones as go
from geoia import tratamiento as gt

#: Archivo de la base de vistas guardadas del tablero (no se sube al repositorio).
RUTA_VISTAS = DATOS_GENERADOS / "vistas_tablero.sqlite"

#: Niveles del mapa del tablero.
NIVELES_MAPA = ("parroquias", "subcircuitos", "calor")

#: Las 6 preguntas de la lista de chequeo para revisar una página generada con IA.
LISTA_DE_CHEQUEO = (
    "¿Lee los datos con memoria guardada (st.cache_data)?",
    "¿Usa las funciones del curso (geoia) en lugar de cálculos propios?",
    "¿Trata los códigos DPA como texto?",
    "¿Deja las distancias y áreas en metros (EPSG:32717) dentro de geoia?",
    "¿Está libre de claves escritas en el código?",
    "¿Se ejecuta sin errores y los filtros en cadena funcionan?",
)

_LARGO_NOMBRE_VISTA = 60


# ---------------------------------------------------------------------------
# Filtros en cadena
# ---------------------------------------------------------------------------


def _codigo_provincia(provincia) -> str:
    return gi._resolver_provincia(provincia)


def opciones_cantones(provincia) -> pd.DataFrame:
    """Lista los cantones de una provincia para el segundo filtro de la cadena.

    Parámetros:
        provincia: nombre o código de 2 dígitos.

    Devuelve:
        DataFrame con ``codigo`` (4 dígitos, texto) y ``nombre``, ordenado por nombre.

    Sistema de coordenadas: no aplica (tabla).

    Ejemplo:
        >>> opciones_cantones("Azuay")["codigo"].str[:2].unique().tolist()
        ['01']
    """
    codigo = _codigo_provincia(provincia)
    cantones = gi.cargar_limites("cantones", simplificado=True)
    tabla = cantones[cantones["codigo_provincia"] == codigo]
    return (pd.DataFrame({"codigo": tabla["codigo_canton"].astype(str).to_numpy(),
                          "nombre": tabla["nombre_visible"].to_numpy()})
            .sort_values("nombre", ignore_index=True))


def opciones_parroquias(canton: str) -> pd.DataFrame:
    """Lista las parroquias de un cantón para el tercer filtro de la cadena.

    Parámetros:
        canton: código de 4 dígitos (texto).

    Devuelve:
        DataFrame con ``codigo`` (6 dígitos, texto) y ``nombre``, ordenado por nombre.

    Sistema de coordenadas: no aplica (tabla).

    Ejemplo:
        >>> opciones_parroquias("1701")["codigo"].str[:4].unique().tolist()
        ['1701']
    """
    canton = str(canton).strip()
    if not re.fullmatch(r"\d{4}", canton):
        raise ErrorGeoIA(f"El cantón '{canton}' no es un código de 4 dígitos (por ejemplo "
                         "'1701'). Escríbalo como texto, entre comillas.")
    parroquias = gi.cargar_limites("parroquias", simplificado=True)
    tabla = parroquias[parroquias["codigo_canton"] == canton]
    return (pd.DataFrame({"codigo": tabla["codigo_parroquia"].astype(str).to_numpy(),
                          "nombre": tabla["nombre_visible"].to_numpy()})
            .sort_values("nombre", ignore_index=True))


# ---------------------------------------------------------------------------
# Indicadores
# ---------------------------------------------------------------------------


def _seleccion_incidentes(provincia, canton=None, parroquia=None, tipo_delito=None):
    codigo = _codigo_provincia(provincia)
    incidentes = go._filtrar_incidentes(go.cargar_incidentes(reparados=False), codigo,
                                        tipo_delito)
    if canton:
        incidentes = incidentes[incidentes["codigo_canton"] == str(canton)]
    if parroquia:
        incidentes = incidentes[incidentes["codigo_parroquia"] == str(parroquia)]
    return codigo, incidentes


def _nombre_zona(codigo, canton=None, parroquia=None) -> str:
    if parroquia:
        capa = gi.cargar_limites("parroquias", simplificado=True)
        fila = capa[capa["codigo_parroquia"] == str(parroquia)]
    elif canton:
        capa = gi.cargar_limites("cantones", simplificado=True)
        fila = capa[capa["codigo_canton"] == str(canton)]
    else:
        capa = gi.cargar_limites("provincias", simplificado=True)
        fila = capa[capa["codigo_provincia"] == codigo]
    return str(fila["nombre_visible"].iloc[0]) if len(fila) else "?"


def indicadores(provincia, canton=None, parroquia=None, tipo_delito=None) -> dict:
    """Reúne los indicadores del tablero para una selección de filtros.

    Las cifras son las mismas de los módulos anteriores: incidentes por **pertenencia
    declarada** (módulo 02), tasa por 100 000 habitantes y su puesto (solo por provincia,
    porque la población del INEC 2017 es provincial) y el porcentaje de cajeros en verde del
    semáforo de calidad (módulo 03, abril de 2020).

    Parámetros:
        provincia: nombre o código.
        canton: código de 4 dígitos (opcional).
        parroquia: código de 6 dígitos (opcional).
        tipo_delito: uno de ``go.tipos_de_delito()`` (opcional).

    Devuelve:
        Diccionario con ``zona``, ``incidentes``, ``tasa`` (None si no hay población),
        ``puesto``, ``delito_mas_frecuente``, ``porcentaje_cajeros_verde`` y ``origen``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> indicadores("Guayas")["incidentes"]  # doctest: +SKIP
    """
    codigo, seleccion = _seleccion_incidentes(provincia, canton, parroquia, tipo_delito)
    tasas = go.tasas_por_provincia(tipo_delito)
    validas = tasas.dropna(subset=["tasa"]).sort_values("tasa", ascending=False,
                                                        ignore_index=True)
    fila = validas[validas["codigo_provincia"] == codigo]
    tasa = float(fila["tasa"].iloc[0]) if len(fila) else None
    puesto = int(fila.index[0]) + 1 if len(fila) else None
    frecuencias = seleccion["delito"].value_counts()
    cajeros = gt.cargar_cajeros()
    abril = cajeros[cajeros["mes"] == "2020-04-01"]
    semaforo = gt.resumen_semaforo(abril[abril["codigo_provincia"] == codigo])
    verde = semaforo.set_index("semaforo").loc["verde", "porcentaje"]
    return {
        "zona": _nombre_zona(codigo, canton, parroquia),
        "incidentes": int(len(seleccion)),
        "tasa": tasa,
        "puesto": puesto,
        "provincias_con_tasa": int(len(validas)),
        "delito_mas_frecuente": str(frecuencias.index[0]) if len(frecuencias) else None,
        "porcentaje_cajeros_verde": float(verde) if semaforo["registros"].sum() else None,
        "origen": {
            "incidentes": "simulado",
            "tasa": "simulado / población INEC 2017",
            "delito_mas_frecuente": "simulado",
            "porcentaje_cajeros_verde": gt.ROTULO_CAJEROS,
        },
    }


def frecuencias_seleccion(provincia, canton=None, parroquia=None, tipo_delito=None,
                          cantidad: int = 10) -> pd.DataFrame:
    """Tabla de los tipos de delito más frecuentes de la selección.

    Parámetros:
        provincia, canton, parroquia, tipo_delito: los filtros del tablero.
        cantidad: cuántas filas mostrar.

    Devuelve:
        La tabla de frecuencias del módulo 01 (``categoria``, ``frecuencia_absoluta``…).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> frecuencias_seleccion("17", "1701").head(3)  # doctest: +SKIP
    """
    _, seleccion = _seleccion_incidentes(provincia, canton, parroquia, tipo_delito)
    if seleccion.empty:
        return pd.DataFrame(columns=["categoria", "frecuencia_absoluta", "frecuencia_relativa"])
    return go.tabla_frecuencias(seleccion, "delito").head(int(cantidad))


def ranking_tasas(tipo_delito=None) -> pd.DataFrame:
    """Provincias ordenadas por tasa de incidentes simulados por 100 000 habitantes.

    Parámetros:
        tipo_delito: opcional.

    Devuelve:
        DataFrame con ``provincia``, ``incidentes``, ``poblacion`` y ``tasa``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> ranking_tasas().head(3)  # doctest: +SKIP
    """
    tabla = go.tasas_por_provincia(tipo_delito).dropna(subset=["tasa"])
    return (pd.DataFrame(tabla.drop(columns="geometry"))
            .sort_values("tasa", ascending=False)[["nombre_visible", "incidentes", "poblacion",
                                                   "tasa"]]
            .rename(columns={"nombre_visible": "provincia"}).reset_index(drop=True))


# ---------------------------------------------------------------------------
# Mapa conectado a los filtros y clic de vuelta
# ---------------------------------------------------------------------------


def mapa_tablero(provincia, canton=None, tipo_delito=None,
                 nivel: str = "parroquias") -> folium.Map:
    """Dibuja el mapa del tablero para la selección: coroplético o calor, acercado a la zona.

    Reutiliza los mapas del módulo 02. En el coroplético de parroquias cada zona lleva su
    ``codigo_parroquia``: al hacer clic, el tablero sabe qué parroquia se tocó.

    Parámetros:
        provincia: nombre o código.
        canton: código de 4 dígitos (opcional; acerca el mapa al cantón).
        tipo_delito: opcional.
        nivel: "parroquias", "subcircuitos" o "calor".

    Devuelve:
        Mapa de folium.

    Sistema de coordenadas: dibuja en EPSG:4326.

    Ejemplo:
        >>> mapa_tablero("Pichincha", "1701")  # doctest: +SKIP
    """
    if nivel not in NIVELES_MAPA:
        raise ErrorGeoIA(f"Nivel '{nivel}' no válido. Use: {', '.join(NIVELES_MAPA)}.")
    codigo = _codigo_provincia(provincia)
    if nivel == "calor":
        incidentes = go._filtrar_incidentes(go.cargar_incidentes(), codigo, tipo_delito)
        if canton:
            incidentes = incidentes[incidentes["codigo_canton"] == str(canton)]
        return go.mapa_de_calor(incidentes)
    capa = go.contar_por_zona(nivel, codigo, tipo_delito)
    if canton and nivel == "parroquias":
        capa = capa[capa["codigo_canton"] == str(canton)]
    elif canton:
        limite = gi.cargar_limites("cantones", simplificado=True)
        limite = limite[limite["codigo_canton"] == str(canton)]
        capa = capa[capa.representative_point().within(limite.union_all())]
    if capa.empty:
        raise ErrorGeoIA("No hay zonas para dibujar con esos filtros.")
    etiquetas = "nombre_visible" if nivel == "parroquias" and canton else None
    try:
        return go.mapa_coropletico(capa, "incidentes", etiquetas=etiquetas)
    except (ValueError, ErrorGeoIA):
        # Muy pocos valores distintos para cortar en 5 clases: se pinta en un solo color.
        return capa.explore(color="#e6550d", tiles="OpenStreetMap",
                            tooltip=["nombre_visible" if "nombre_visible" in capa else
                                     "subcircuito", "incidentes"])


def parroquia_desde_clic(respuesta: dict | None) -> str | None:
    """Lee qué parroquia tocó el usuario en el mapa (el "clic de vuelta").

    ``st_folium`` devuelve un diccionario; con ``returned_objects=["last_active_drawing"]``
    trae la zona tocada con sus propiedades.

    Parámetros:
        respuesta: lo que devolvió ``st_folium`` (o None).

    Devuelve:
        El código de 6 dígitos de la parroquia, o None si el clic no fue sobre una parroquia.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> parroquia_desde_clic({"last_active_drawing": {"properties":
        ...     {"codigo_parroquia": "170150"}}})
        '170150'
    """
    if not isinstance(respuesta, dict):
        return None
    zona = respuesta.get("last_active_drawing") or {}
    codigo = (zona.get("properties") or {}).get("codigo_parroquia") if isinstance(zona, dict) \
        else None
    codigo = str(codigo) if codigo is not None else ""
    return codigo if re.fullmatch(r"\d{6}", codigo) else None


# ---------------------------------------------------------------------------
# Memoria: vistas guardadas en SQLite (antesala del módulo 05)
# ---------------------------------------------------------------------------

_CREAR_TABLA = """
CREATE TABLE IF NOT EXISTS vistas (
    nombre TEXT PRIMARY KEY,
    provincia TEXT NOT NULL,
    canton TEXT,
    parroquia TEXT,
    tipo_delito TEXT,
    nivel TEXT NOT NULL,
    guardada_el TEXT NOT NULL
)
"""


def _conectar(ruta=None) -> sqlite3.Connection:
    ruta = Path(ruta) if ruta else RUTA_VISTAS
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(ruta)
    try:
        conexion.execute(_CREAR_TABLA)
        return conexion
    except sqlite3.DatabaseError:
        conexion.close()  # en Windows no se puede renombrar un archivo abierto
        danado = ruta.with_suffix(".sqlite.danado")
        ruta.replace(danado)
        print(f"⚠️ La base {ruta.name} estaba dañada: se guardó como {danado.name} y se creó "
              "una nueva vacía.")
        conexion = sqlite3.connect(ruta)
        conexion.execute(_CREAR_TABLA)
        return conexion


def _validar_nombre(nombre) -> str:
    nombre = str(nombre or "").strip()
    if not 1 <= len(nombre) <= _LARGO_NOMBRE_VISTA:
        raise ErrorGeoIA(f"El nombre de la vista debe tener entre 1 y {_LARGO_NOMBRE_VISTA} "
                         "caracteres.")
    return nombre


def guardar_vista(nombre: str, filtros: dict, ruta=None) -> bool:
    """Guarda (o actualiza) una vista del tablero con un nombre, en la base SQLite.

    Una vista son solo filtros: provincia, cantón, parroquia, tipo de delito y nivel del mapa.
    Nunca se guardan datos de personas ni claves. La consulta usa parámetros ``?`` (nunca se
    arma el texto a mano): así se evita la inyección SQL.

    Parámetros:
        nombre: de 1 a 60 caracteres; si ya existe, se actualiza.
        filtros: diccionario con ``provincia`` y, opcionales, ``canton``, ``parroquia``,
            ``tipo_delito`` y ``nivel``.
        ruta: archivo de la base (por defecto ``datos/generados/vistas_tablero.sqlite``).

    Devuelve:
        True si actualizó una vista que ya existía; False si es nueva.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> guardar_vista("Hurtos en Quito", {"provincia": "17", "canton": "1701"})  # doctest: +SKIP
        False
    """
    nombre = _validar_nombre(nombre)
    provincia = _codigo_provincia(filtros.get("provincia"))
    nivel = filtros.get("nivel") or "parroquias"
    if nivel not in NIVELES_MAPA:
        raise ErrorGeoIA(f"Nivel '{nivel}' no válido. Use: {', '.join(NIVELES_MAPA)}.")
    with _conectar(ruta) as conexion:
        existia = conexion.execute("SELECT 1 FROM vistas WHERE nombre = ?",
                                   (nombre,)).fetchone() is not None
        conexion.execute(
            "INSERT INTO vistas (nombre, provincia, canton, parroquia, tipo_delito, nivel, "
            "guardada_el) VALUES (?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(nombre) DO UPDATE SET provincia = excluded.provincia, "
            "canton = excluded.canton, parroquia = excluded.parroquia, "
            "tipo_delito = excluded.tipo_delito, nivel = excluded.nivel, "
            "guardada_el = excluded.guardada_el",
            (nombre, provincia, filtros.get("canton"), filtros.get("parroquia"),
             filtros.get("tipo_delito"), nivel, datetime.now().isoformat(timespec="seconds")),
        )
    conexion.close()
    return existia


def listar_vistas(ruta=None) -> pd.DataFrame:
    """Lista las vistas guardadas, de la más reciente a la más antigua.

    Parámetros:
        ruta: archivo de la base (por defecto ``datos/generados/vistas_tablero.sqlite``).

    Devuelve:
        DataFrame con las columnas de la tabla ``vistas`` (vacío si no hay ninguna).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> listar_vistas()["nombre"].tolist()  # doctest: +SKIP
    """
    conexion = _conectar(ruta)
    try:
        return pd.read_sql_query("SELECT * FROM vistas ORDER BY guardada_el DESC, nombre",
                                 conexion)
    finally:
        conexion.close()


def cargar_vista(nombre: str, ruta=None) -> dict:
    """Recupera los filtros de una vista guardada y revisa que sigan siendo coherentes.

    Parámetros:
        nombre: el nombre de la vista.
        ruta: archivo de la base (por defecto ``datos/generados/vistas_tablero.sqlite``).

    Devuelve:
        Diccionario con ``provincia``, ``canton``, ``parroquia``, ``tipo_delito`` y ``nivel``.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> cargar_vista("Hurtos en Quito")["canton"]  # doctest: +SKIP
        '1701'
    """
    nombre = _validar_nombre(nombre)
    conexion = _conectar(ruta)
    try:
        fila = conexion.execute(
            "SELECT provincia, canton, parroquia, tipo_delito, nivel FROM vistas "
            "WHERE nombre = ?", (nombre,)).fetchone()
    finally:
        conexion.close()
    if fila is None:
        raise ErrorGeoIA(f"No hay ninguna vista llamada '{nombre}'.")
    vista = dict(zip(["provincia", "canton", "parroquia", "tipo_delito", "nivel"], fila))
    if vista["canton"] and not str(vista["canton"]).startswith(vista["provincia"]):
        raise ErrorGeoIA(f"La vista '{nombre}' está dañada: el cantón {vista['canton']} no es "
                         f"de la provincia {vista['provincia']}. Se usan los filtros por defecto.")
    if vista["parroquia"] and not str(vista["parroquia"]).startswith(str(vista["canton"])):
        raise ErrorGeoIA(f"La vista '{nombre}' está dañada: la parroquia no es del cantón. Se "
                         "usan los filtros por defecto.")
    return vista


# ---------------------------------------------------------------------------
# Revisión de páginas generadas con IA (lista de chequeo)
# ---------------------------------------------------------------------------

_PATRON_CLAVE = re.compile(  # Anthropic, LangSmith y Google
    r"sk-ant-[A-Za-z0-9_\-]{6,}|lsv2_[A-Za-z0-9_]{6,}|AIza[0-9A-Za-z_\-]{20,}")
_PATRON_ASIGNACION = re.compile(
    r"(?:api_key|API_KEY|apikey|token|password)\s*=\s*['\"]([^'\"]{8,})['\"]")
_LEE_DATOS = re.compile(r"\b(read_file|read_excel|read_csv|read_parquet|cargar_\w+|"
                        r"indicadores|contar_por_zona|tasas_por_provincia|mapa_\w+|"
                        r"opciones_\w+|ranking_tasas|frecuencias_seleccion|resumen_semaforo)\s*\(")
_GEOPROCESO_PROPIO = {"read_file", "read_excel", "read_csv", "read_parquet", "sjoin",
                      "overlay", "dissolve", "buffer"}
_CODIGO_NUMERO = re.compile(
    r"codigo_\w+.*(astype\(\s*['\"]?(int|float)|==\s*\d)|int\(\s*\w*codigo|"
    r"dtype\s*=\s*\{[^}]*codigo[^}]*:\s*(int|float)")
_MEDIDA_PROPIA = re.compile(r"to_crs\(|32717|\.distance\(|\.area\b|\.length\b|\.buffer\(")


def _sin_comentario(linea: str) -> str:
    return linea.split("#", 1)[0]


def _cortar_clave(texto: str) -> str:
    return texto[:4] + "…"


def _revisar_codigo(texto: str) -> list[tuple[str, str, str]]:
    lineas = texto.splitlines()
    arbol = ast.parse(texto)
    usa_cache = any(
        isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef))
        and any("cache_data" in ast.unparse(d) for d in nodo.decorator_list)
        for nodo in ast.walk(arbol))
    importa_geoia = any(
        (isinstance(n, ast.ImportFrom) and (n.module or "").startswith("geoia"))
        or (isinstance(n, ast.Import) and any(a.name.startswith("geoia") for a in n.names))
        for n in ast.walk(arbol))
    propios = sorted({n.lineno for n in ast.walk(arbol) if isinstance(n, ast.Call)
                      and isinstance(n.func, (ast.Attribute, ast.Name))
                      and (n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id)
                      in _GEOPROCESO_PROPIO})
    lee = [i for i, l in enumerate(lineas, 1) if _LEE_DATOS.search(_sin_comentario(l))]
    codigos = [i for i, l in enumerate(lineas, 1) if _CODIGO_NUMERO.search(_sin_comentario(l))]
    medidas = [i for i, l in enumerate(lineas, 1) if _MEDIDA_PROPIA.search(_sin_comentario(l))]
    claves = []
    for i, linea in enumerate(lineas, 1):
        encontradas = [m.group() for m in _PATRON_CLAVE.finditer(linea)]
        if not encontradas:  # un valor largo asignado a api_key, token o password
            encontradas = [m.group(1) for m in _PATRON_ASIGNACION.finditer(linea)]
        claves.extend((i, c) for c in encontradas)

    def fila(ok, si, no, numeros=()):
        return ("✔" if ok else "✘", si if ok else no, ", ".join(map(str, numeros)))

    return [
        fila(usa_cache or not lee, "Lee los datos con @st.cache_data (o no lee datos).",
             "Lee datos sin memoria guardada: envuelva la lectura en una función con "
             "@st.cache_data.", [] if usa_cache else lee),
        fila((importa_geoia or not lee) and not propios,
             "Usa las funciones de geoia (o no hace cálculos).",
             ("No importa geoia." if not importa_geoia else
              "Hace lecturas o geoprocesos por su cuenta: use las funciones de geoia."),
             propios),
        fila(not codigos, "Los códigos DPA quedan como texto.",
             "Convierte o compara un código DPA como número: use texto ('17', no 17).",
             codigos),
        fila(not medidas, "No mide en metros por su cuenta.",
             "Cambia de sistema de coordenadas o mide en la página: eso va dentro de geoia.",
             medidas),
        fila(not claves, "No hay claves escritas en el código.",
             "Hay una clave escrita (" + ", ".join(_cortar_clave(c) for _, c in claves)
             + "): bórrela, revóquela y póngala en .env.", [i for i, _ in claves]),
    ]


def _revisar_ejecucion(ruta: Path, provincia_prueba) -> tuple[str, str, str]:
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ruta), default_timeout=180).run()
    if app.exception:
        return "✘", f"La página falla al abrirse: {app.exception[0].message}", ""
    provincias = [s for s in app.selectbox if "provincia" in str(s.label).lower()]
    if not provincias:
        return "✔", "Se ejecuta sin errores (no tiene filtro de provincia).", ""
    nombre = gi.listar_provincias().set_index("codigo_provincia").loc[
        _codigo_provincia(provincia_prueba), "provincia"]
    provincias[0].set_value(nombre).run()
    if app.exception:
        return "✘", f"Falla al cambiar a {nombre}: {app.exception[0].message}", ""
    cantones = [s for s in app.selectbox if "cant" in str(s.label).lower()]
    if cantones:
        validos = set(opciones_cantones(nombre)["nombre"]) | set(opciones_cantones(nombre)["codigo"])
        ajenos = [o for o in cantones[0].options if o not in validos and o not in ("Todos", "")]
        if ajenos:
            return "✘", (f"El filtro de cantón muestra opciones que no son de {nombre}: "
                         f"{', '.join(map(str, ajenos[:3]))}."), ""
    return "✔", f"Se ejecuta sin errores y los filtros responden al cambiar a {nombre}.", ""


def revisar_pagina(ruta, provincia_prueba="Azuay", ejecutar: bool = True) -> pd.DataFrame:
    """Revisa una página del tablero con la lista de chequeo de 6 puntos.

    Los puntos 1 a 5 se revisan leyendo el código (memoria guardada, uso de geoia, códigos
    como texto, medidas en metros y claves). El 6 ejecuta la página sin navegador (AppTest),
    cambia la provincia y revisa que los cantones correspondan. Las claves encontradas nunca
    se muestran completas.

    Parámetros:
        ruta: archivo .py de la página.
        provincia_prueba: provincia a la que se cambia el filtro en el punto 6.
        ejecutar: False para omitir el punto 6 (queda "pendiente").

    Devuelve:
        DataFrame de 6 filas con ``punto``, ``pregunta``, ``estado`` (✔, ✘ o "pendiente"),
        ``explicacion`` y ``lineas``. ``attrs["aprobada"]`` es True si los 6 dan ✔.

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> revisar_pagina("app/pages/04_mapa.py").attrs["aprobada"]  # doctest: +SKIP
        True
    """
    ruta = Path(ruta)
    if not ruta.is_absolute():
        ruta = RAIZ / ruta
    if not ruta.exists():
        filas = [("pendiente", f"Todavía no existe {ruta.name}.", "")] * 6
    else:
        try:
            filas = _revisar_codigo(ruta.read_text(encoding="utf-8"))
        except SyntaxError as error:
            filas = [("✘", f"El archivo tiene un error de sintaxis (línea {error.lineno}).",
                      str(error.lineno))] * 5
        filas.append(_revisar_ejecucion(ruta, provincia_prueba) if ejecutar
                     else ("pendiente", "No se ejecutó la página.", ""))
    tabla = pd.DataFrame([
        {"punto": i, "pregunta": pregunta, "estado": estado, "explicacion": explicacion,
         "lineas": lineas}
        for i, (pregunta, (estado, explicacion, lineas)) in enumerate(
            zip(LISTA_DE_CHEQUEO, filas), start=1)
    ])
    tabla.attrs["ruta"] = str(ruta)
    tabla.attrs["aprobada"] = bool((tabla["estado"] == "✔").all())
    return tabla


def mostrar_revision(ruta, provincia_prueba="Azuay", ejecutar: bool = True) -> bool | None:
    """Imprime la revisión de una página, punto por punto, y dice si quedó aprobada.

    Parámetros:
        ruta, provincia_prueba, ejecutar: como en ``revisar_pagina``.

    Devuelve:
        True si los 6 puntos dan ✔, False si alguno da ✘, None si la página no existe
        (taller pendiente).

    Sistema de coordenadas: no aplica.

    Ejemplo:
        >>> mostrar_revision("app/pages/04_resumen.py")  # doctest: +SKIP
    """
    tabla = revisar_pagina(ruta, provincia_prueba, ejecutar)
    print(f"Revisión de {Path(tabla.attrs['ruta']).name}")
    for fila in tabla.itertuples():
        lineas = f" (líneas {fila.lineas})" if fila.lineas else ""
        print(f"  {fila.estado} {fila.punto}. {fila.pregunta}\n      {fila.explicacion}{lineas}")
    if (tabla["estado"] == "pendiente").all():
        print("⏳ Pendiente: la página todavía no existe.")
        return None
    print("✔ Aprobada: cumple la lista de chequeo." if tabla.attrs["aprobada"]
          else "✘ Todavía no: corrija los puntos marcados y vuelva a revisar.")
    return tabla.attrs["aprobada"]


__all__ = [
    "LISTA_DE_CHEQUEO",
    "NIVELES_MAPA",
    "RUTA_VISTAS",
    "cargar_vista",
    "frecuencias_seleccion",
    "guardar_vista",
    "indicadores",
    "listar_vistas",
    "mapa_tablero",
    "mostrar_revision",
    "opciones_cantones",
    "opciones_parroquias",
    "parroquia_desde_clic",
    "ranking_tasas",
    "revisar_pagina",
]
