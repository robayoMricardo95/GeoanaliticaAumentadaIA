# Modelo de datos: Módulo 02 · Datos y operaciones espaciales

Convenciones del curso:
- las capas se entregan en EPSG:4326 y se mide en EPSG:32717;
- los códigos DPA se tratan siempre como **texto**;
- `origen` indica de dónde viene cada dato: "simulado" (modificado por el autor), "INEC 2012",
  "INEC 2017", "encuesta INEC" o "OpenStreetMap".

## Incidente (`cargar_incidentes`)

| Campo | Tipo | Regla |
|---|---|---|
| `id_incidente` | entero | 1 a 140 479, en el orden del archivo |
| `fecha` | fecha | 2014 |
| `hora` | texto `HH:MM` | de la columna `Hora` |
| `delito` | texto | uno de los 29 tipos de la base (lista cerrada) |
| `provincia`, `canton`, `parroquia`, `subcircuito` | texto | nombres declarados, con la codificación reparada |
| `codigo_provincia`, `codigo_canton`, `codigo_parroquia` | texto (2, 4, 6) | pertenencia declarada, homologada con la tabla de la capa de parroquias; vacío si no cruza |
| `codigo_subcircuito` | texto | pertenencia declarada, homologada con la capa de subcircuitos (nombre dentro de su provincia); vacío si es "S/D" o no cruza |
| `latitud_original`, `longitud_original` | número | tal como vienen en la base |
| `estado_coordenadas` | texto | "reparada" o "sin reparar" |
| `origen` | texto | "simulado" |
| `geometry` | Point | coordenadas reparadas (vacía si están sin reparar) |

- **Fuente**: `datos/publicos/Data Points/Delitos ECU.xlsx`, que se descarga de Drive.
- **Caché**: `datos/generados/incidentes_reparados.gpkg`.
- **Validación**: al menos el 99 % debe quedar como "reparada" (medido: 99,65 %).

## Provincia con población (`cargar_poblacion_provincias`)

| Campo | Regla |
|---|---|
| `codigo_provincia` | 2 dígitos, texto |
| `poblacion_urbana`, `poblacion_rural`, `poblacion` | INEC, proyección 2017; `poblacion` = urbana + rural |
| `pobreza_pct`, `desempleo_pct`, `gini`, `jovenes_12_26_pct` | promedio ponderado por población urbana y rural |
| `delitos_base` y uno por tipo (`hurto`, `robo_personas`, …) | conteos de `Base_Delitos` (simulados), urbana + rural |
| `origen_poblacion` | "INEC 2017" |

Galápagos (20) y la zona 90 no están: su población queda vacía y lleva un aviso.

## Cantón con estadísticas de la encuesta (`agregar_encuesta_por_canton`)

| Campo | Regla |
|---|---|
| `codigo_canton` | `IdCanton` de la encuesta (4 dígitos, texto) |
| `primaria`, `secundaria`, `universitario` | conteos de personas de 12 a 26 años |
| `hombre`, `mujer` | conteos por género (12 a 26 años) |
| `encuestados` | total de personas de 12 a 26 años encuestadas |
| `primaria_pct`, `secundaria_pct`, `universitario_pct` | porcentajes sobre `encuestados` |
| `origen_estadisticas` | "encuesta INEC" (la capa conserva `origen` = "INEC 2012") |
| `geometry` | polígono del cantón (INEC 2012) |

Unidos a las 224 capas de cantones: 207 tienen datos y `2302` no cruza (se informa).

## Lugares y vías de OpenStreetMap (`cargar_osm`)

| Capa | Geometría | Campos |
|---|---|---|
| `colegios`, `hospitales`, `upc` | Point (punto representativo) | `osm_id`, `nombre`, `tipo`, `origen` = "OpenStreetMap" |
| `vias` | LineString | `osm_id`, `nombre`, `tipo_via` (highway), `longitud_m` |

- **Zona**: parroquia urbana Quito (170150).
- **Archivos**: `datos/publicos/OSM/*.gpkg`, en EPSG:4326.

## Subcircuito de policía (`cargar_subcircuitos`)

| Campo | Regla |
|---|---|
| `codigo_subcircuito`, `subcircuito`, `codigo_circuito`, `circuito`, `codigo_distrito`, `distrito` | de la capa de SEMPLADES |
| `provincia`, `canton` | nombres |
| `geometry` | Polygon; 1 871 en total; EPSG:32717 → 4326 |

## Resultados de operaciones

- **Reporte de unión** (`unir_por_codigo`, `unir_por_ubicacion`): `filas`, `con_pareja`,
  `sin_pareja` (lista de códigos), `duplicados`.
- **Conteo por zona** (`contar_por_zona`): columnas de la zona, `incidentes`, y para provincias
  también `poblacion`, `tasa`, `aviso` y `geometry`.
- **Zona de influencia** (`zona_de_influencia`): un polígono por lugar más la unión de todos;
  `metros` y `origen`.
- **Conteo cerca de lugares** (`contar_cerca_de`): `lugar`, `metros`, `incidentes_unicos`,
  `incidentes_por_lugar` (tabla).
