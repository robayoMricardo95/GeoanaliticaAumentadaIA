# Contrato: funciones públicas de `geoia/introduccion.py`

Versión oficial del curso (regla 4). El cuaderno, el tablero y las herramientas solo usan estas
funciones (regla 5).

Cada función:
- tiene un docstring en español: qué hace, parámetros, qué devuelve, un ejemplo y el sistema de
  coordenadas que espera y devuelve;
- tiene al menos una prueba en `tests/test_introduccion.py`.

Los errores son `ErrorGeoIA` (subclase de `ValueError`) y dicen qué pasó y cómo corregirlo.

**Nombres en español frente a geopandas**: `asignar_crs` corresponde a `set_crs` y `cambiar_crs`
a `to_crs`. El cuaderno muestra primero el método de geopandas y después la función del curso.

## §4 Geometrías

| Firma | Comportamiento |
|---|---|
| `crear_cafeterias(semilla: int = 0) -> GeoDataFrame` | 8 cafeterías simuladas (4326) |
| `geometrias_cafeterias(cafeterias) -> dict` | `linea`, `multipunto` y `zona` (envolvente convexa) |
| `dibujar_cafeterias(cafeterias, forma: Literal["puntos","linea","multipunto","zona"] = "puntos") -> Figure` | puntos con tamaño según ganancia, con leyenda y rótulo "simulado" |
| `crear_geometria(tipo: Literal["punto","multipunto","linea","multilinea","poligono","poligono_con_huecos","multipoligono","coleccion"], coordenadas) -> BaseGeometry` | si las coordenadas no corresponden al tipo, error explicado |
| `crear_poligono(exterior, huecos=None) -> Polygon` | error si el primer y el último punto no coinciden |
| `ejemplos_geometrias() -> dict[str, BaseGeometry]` | un ejemplo de cada uno de los 8 tipos, incluido un polígono inválido en forma de "8" |
| `describir_geometria(geometria, crs=None) -> dict` | `tipo`, `numero_vertices`, `es_valida`, `motivo`, `longitud_m`, `area_m2` (en metros si se da `crs`; si no, aviso) |
| `reparar_geometria(geometria) -> BaseGeometry` | `make_valid`, más una explicación de qué cambió |
| `revisar_orden_coordenadas(lon: float, lat: float) -> None` | error "parece que invirtió el orden…" si las coordenadas están invertidas |

## §4 Archivos

| Firma | Comportamiento |
|---|---|
| `guardar_capa(capa, ruta, formato: Literal["gpkg","shp","geojson"] = "gpkg") -> Path` | crea la carpeta si no existe; con "shp", avisa de las columnas de más de 10 caracteres |
| `leer_capa(ruta) -> GeoDataFrame` | si el archivo no existe, el error muestra la ruta absoluta |

## §5 Mapa web

| Firma | Comportamiento |
|---|---|
| `crear_zona_epn() -> GeoDataFrame` | polígono de 10 vértices (4326) |
| `mapa_zona_epn() -> folium.Map` | zona verde semitransparente y marcador "Se venden Poliburgers" |
| `mapa_interactivo(poligonos=None, puntos=None, ventana=None, color=None, agrupar_puntos=False) -> folium.Map` | recibe capas, nunca pares de coordenadas sueltos, para evitar la trampa de [lat, lon]; atribución de OpenStreetMap |

## §6 Sistema de coordenadas

| Firma | Comportamiento |
|---|---|
| `describir_crs(capa) -> dict` | `codigo`, `tipo_sistema`, `unidades`, `explicacion`; error si la capa no tiene sistema |
| `asignar_crs(capa, epsg: int = 4326) -> GeoDataFrame` | equivale a `set_crs`; no mueve las coordenadas |
| `cambiar_crs(capa, epsg: Literal[4326, 32717]) -> GeoDataFrame` | equivale a `to_crs`; rechaza 32317, 32617 y otros con explicación |
| `medir_distancia(a, b) -> dict` | `metros` y `distorsion_pct`; calcula en 32717 |
| `medir_area(capa) -> DataFrame` | `area_m2` y `area_km2` por elemento; calcula en 32717 |
| `distorsion_utm(lon: float, lat: float) -> float` | porcentaje de distorsión de escala en 32717 |
| `verificar_superposicion(*capas) -> None` | error si falta o difiere el sistema de coordenadas |

## Ecuador en datos

| Firma | Comportamiento |
|---|---|
| `cargar_limites(nivel: Literal["provincias","cantones","parroquias"] = "provincias", simplificado: bool = False) -> GeoDataFrame` | ver el [modelo de datos](../data-model.md) |
| `listar_provincias() -> DataFrame` | 24 filas: `codigo_provincia`, `provincia` (nombre visible) |
| `filtrar_provincias(provincias: str \| list[str], nivel="provincias") -> GeoDataFrame` | por nombre o código; error con la lista válida |
| `mapa_estatico(capa, columna=None, titulo="", puntos=None) -> Figure` | figura de matplotlib |
| `simular_poblacion(semilla: int = 2026) -> GeoDataFrame` | población por parroquia |
| `simular_delitos(n: int = 10_000, semilla: int = 2026) -> GeoDataFrame` | delitos simulados (usa caché) |
| `canton_destacado(semilla: int = 2026) -> str` | código del cantón pequeño con el riesgo simulado más alto (para mostrar "el mapa de conteos que miente") |
| `calcular_tasa(casos, poblacion, por: int = 100_000) -> float \| Series` | `casos / poblacion * por`; error si la población es ≤ 0 |
| `tasas_por_zona(nivel: Literal["provincias","cantones","parroquias"] = "cantones", provincia: str \| None = None, por: int = 100_000) -> GeoDataFrame` | ver el [modelo de datos](../data-model.md) |
| `zonas_con_mayor_tasa(nivel, provincia=None, cantidad: int = 5) -> DataFrame` | ordenadas por tasa, con aviso |
| `tabla_frecuencias(capa, variable: str) -> DataFrame` | ver el [modelo de datos](../data-model.md) |
| `describir_capa(capa) -> dict` | ver el [modelo de datos](../data-model.md) |
| `capas_disponibles() -> dict[str, Callable]` | nombre → función que carga la capa |
| `mapa_provincia(provincia: str, color_por: Literal["conteo","tasa"] = "tasa", con_delitos: bool = True) -> folium.Map` | cantones coloreados y delitos agrupados |

## Lectura y chequeo de capas (agregado el 2026-11-28)

| Firma | Comportamiento |
|---|---|
| `chequear_capa(capa, columna_codigo=None) -> dict` | sistema, geometrías vacías e inválidas, celdas vacías, código único y como texto; `problemas` y `lista_para_usar` |
| `mapa_limites_provincia(provincia, nivel: Literal["cantones","parroquias"] = "cantones") -> folium.Map` | mapa de la provincia con sus zonas del INEC |
| `solo_lectura()` | administrador de contexto: dentro de él no se escribe nada en `datos/` (regla 21.1) |

> Las funciones de población y delitos simulados, tasas y los tres tipos de datos siguen en
> `geoia/introduccion.py` (regla 29), pero su enseñanza pasa al módulo 02.

## §7 Tres tipos de datos (se enseña en el módulo 02)

| Firma | Comportamiento |
|---|---|
| `simular_estaciones_lluvia(n: int = 25, semilla: int = 2026) -> GeoDataFrame` | estaciones en el cantón Quito |
| `superficie_ilustrativa(estaciones, tamano_celda_m: int = 500, potencia: float = 2) -> GeoDataFrame` | malla estimada con inverso de la distancia |
| `graficar_geoestadistico(semilla: int = 2026) -> Figure` | estaciones simuladas y superficie ilustrativa lado a lado |
| `cargar_meuse() -> tuple[GeoDataFrame, GeoDataFrame]` | (puntos, zona de muestreo aproximada) |
| `graficar_tendencia_meuse(variable: Literal["plomo","zinc","cobre","cadmio"] = "plomo") -> Figure` | dos paneles: la variable frente a cada coordenada, con escala logarítmica y tendencia |
| `mapa_conteo_vs_tasa(nivel: Literal["provincias","cantones"] = "provincias") -> Figure` | dos mapas lado a lado (rehace los gráficos 3.3 y 3.4), rotulados "simulado" |
| `mapa_patron_delitos(canton: Literal["QUITO","GUAYAQUIL"]) -> Figure` | parroquias y delitos por categoría (rehace los gráficos 3.5 y 3.6) |
| `simular_patron(tipo: Literal["aleatorio","agrupado","regular"], n: int = 200, semilla: int = 2026) -> GeoDataFrame` | patrón de ejemplo |
| `graficar_patrones(semilla: int = 2026) -> Figure` | los tres patrones lado a lado |

## Comando de verificación (`python -m geoia.verificar`)

- **Salida**: una línea por librería ("✔ geopandas 1.2.0" o "✘ folium: no instalada → ejecute pip
  install -r requirements.txt"), tres pruebas mínimas (leer `nxprovincias.shp`, transformar a
  32717 y crear un mapa folium) y el mensaje final.
- **Código de salida**: 0 si todo está listo y 1 si algo falla.
