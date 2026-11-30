# Contrato: funciones públicas de `geoia/operaciones.py`

Reglas para todas las funciones:
- docstring en español con qué hace, parámetros, qué devuelve, un ejemplo y el sistema de
  coordenadas;
- errores con `ErrorGeoIA`;
- prueba en `tests/test_operaciones.py`;
- las funciones del módulo 01 se **reutilizan importándolas** (regla 29): `calcular_tasa`,
  `tabla_frecuencias`, `cargar_limites`, `_resolver_provincia`, `graficar_patrones` y
  `graficar_geoestadistico`;
- si falta `Data Points`, el error dice: "Descargue Data Points desde el enlace de
  datos/LEEME.md".

## Datos de la clase

| Firma | Devuelve |
|---|---|
| `cargar_incidentes(reparados: bool = True) -> GeoDataFrame` | incidentes de `Delitos ECU` con los códigos de su **pertenencia declarada** (ver el [modelo de datos](../data-model.md)); con `reparados=False`, sin geometría |
| `homologar_pertenencia(tabla) -> tuple[DataFrame, dict]` | asigna los códigos de provincia, cantón, parroquia y subcircuito desde las tablas de las capas; devuelve el reporte de lo que no cruzó |
| `reparar_coordenadas(tabla) -> DataFrame` | agrega `latitud`, `longitud` y `estado_coordenadas` (caja negra; se explica en el módulo 03) |
| `cargar_poblacion_provincias() -> GeoDataFrame` | provincias del INEC con la población 2017 y los indicadores de `Base_Delitos` |
| `agregar_encuesta_por_canton() -> GeoDataFrame` | cantones con los conteos y porcentajes de la encuesta (como el script 2.1) |
| `cargar_osm(capa: Literal["vias","colegios","hospitales","upc"]) -> GeoDataFrame` | capa de OpenStreetMap guardada en `datos/publicos/OSM/` |
| `cargar_subcircuitos() -> GeoDataFrame` | subcircuitos de policía |
| `tipos_de_delito() -> list[str]` | los 29 tipos de la base, ordenados |

## Atributos y uniones (§11)

| Firma | Comportamiento |
|---|---|
| `unir_por_codigo(espacial, tabla, columna: str, como: Literal["left","inner"] = "left") -> tuple[GeoDataFrame, dict]` | la tabla espacial siempre va a la izquierda; exige el código como texto; devuelve el reporte (con pareja, sin pareja) |

## Relaciones y unión espacial (§12)

| Firma | Comportamiento |
|---|---|
| `ejemplo_relaciones() -> dict` | el polígono, la línea y los cuatro puntos del blog |
| `relaciones_espaciales(a, b, metros: float \| None = None) -> dict` | `intersecta`, `disjunto`, `dentro_de`, `toca` y, si se dan metros, `a_menos_de` (en 32717) |
| `unir_por_ubicacion(puntos, zonas, columnas=None) -> tuple[GeoDataFrame, dict]` | "dentro de", sin duplicados; para enseñar y para zonas de influencia, no para conteos por zona |
| `comparar_zona_declarada(incidentes, nivel="provincia") -> DataFrame` | detectada frente a declarada, con conteo de discordantes (solo se informa) |
| `contar_por_zona(nivel: Literal["provincias","cantones","parroquias","subcircuitos"], provincia=None, tipo_delito=None) -> GeoDataFrame` | **conteo estadístico** por el código de pertenencia, unido por código a la capa (tabla espacial a la izquierda); en "provincias" agrega `poblacion`, `tasa` y `aviso`; incluye el reporte de incidentes sin código |
| `tasas_por_provincia(tipo_delito=None) -> GeoDataFrame` | atajo de `contar_por_zona("provincias")`, ordenado por tasa |
| `mas_cercano(puntos, lugares, columna_nombre="nombre") -> GeoDataFrame` | `sjoin_nearest` en 32717 con `distancia_m` |

## Geoprocesos (§13)

| Firma | Comportamiento |
|---|---|
| `zona_de_influencia(capa, metros: float) -> GeoDataFrame` | buffer calculado en 32717 y devuelto en 4326; rechaza metros ≤ 0 |
| `contar_cerca_de(lugar: Literal["colegios","hospitales","upc"], metros: float = 300, tipo_delito=None) -> dict` | incidentes únicos a menos de X m (unión de buffers) y tabla por lugar |
| `interseccion(a, b) -> GeoDataFrame` | `overlay(how="intersection")` |
| `recortar(capa, mascara) -> GeoDataFrame` | `gpd.clip` |
| `disolver_por(capa, columna, sumar: list[str]) -> GeoDataFrame` | `dissolve` con suma; si hay `incidentes` y `poblacion`, recalcula `tasa` |

## Mapas (§14)

| Firma | Comportamiento |
|---|---|
| `mapa_coropletico(capa, columna, corte: Literal["quantiles","equalinterval","naturalbreaks"] = "quantiles", clases: int = 5, etiquetas: str \| None = None) -> folium.Map` | leyenda con el corte y las clases; etiquetas en el punto representativo |
| `mapa_de_puntos(incidentes, color_por="delito", maximo: int = 5000) -> folium.Map` | sin desplazamiento; si hay más puntos que el máximo, toma una muestra fija con aviso |
| `mapa_de_grupos(incidentes) -> folium.Map` | FastMarkerCluster |
| `mapa_de_calor(incidentes) -> folium.Map` | HeatMap con [latitud, longitud] |
| `mapa_incidentes(provincia, tipo_delito=None, tipo_mapa: Literal["coropletico","puntos","grupos","calor"] = "coropletico") -> folium.Map` | el mapa del tablero y de la herramienta; capas con LayerControl |
| `graficar_conteo_vs_tasa_provincias(tipo_delito=None) -> Figure` | figura estática para la presentación |
| `revisar(ejercicio: str, respuesta) -> bool \| None` | taller final: ✔ / ✘ / pendiente, sin revelar el valor; `PREGUNTAS_TALLER` lista las 5 preguntas |
