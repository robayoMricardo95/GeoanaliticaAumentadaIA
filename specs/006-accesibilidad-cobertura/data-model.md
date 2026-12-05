# Modelo de datos: Módulo 06 · Accesibilidad y cobertura

Convenciones del curso:
- se guarda en latitud y longitud (EPSG:4326) y se mide en metros (EPSG:32717);
- los códigos son texto.

## Sector censal (`cargar_poblacion_sectores`)

| Campo | Tipo | Regla |
|---|---|---|
| `codigo_sector` | texto (12) | provincia 2 + cantón 2 + parroquia 2 + zona 3 + sector 3; empieza con `170150` |
| `codigo_zona` | texto (9) | los 9 primeros dígitos |
| `poblacion` | entero | suma de `TOTPER` de la tabla Vivienda del Censo 2022; ≥ 0 |
| `origen` | texto | "INEC, Censo 2022" |
| `geometry` | Polygon | capa 7 del servicio de cartografía censal 2022 |

- **Archivo**: `datos/publicos/INEC_Censo2022/sectores_170150.gpkg`, que se versiona, con su
  `fuente.md`.
- **Total**: 1 776 364 habitantes. 375 están en sectores sin polígono: se informan como "sin
  ubicar".

## Red vial (`cargar_red(modo)`)

| Elemento | Campos | Regla |
|---|---|---|
| Nodo | `osmid`, `x`, `y`, `geometry` | una esquina |
| Arista | `u`, `v`, `key`, `length` (m), `highway`, `minutos`, `geometry` | `minutos` = length/75 a pie; en auto, según `travel_time` de osmnx |

- **`modo`**: "a_pie" o "auto".
- **Archivos**: `datos/publicos/OSM/red_a_pie/` y `red_auto/` (`nodos.parquet` y
  `aristas.parquet`, con zstd).

## Ruta (`ruta_mas_corta`)

| Campo | Tipo |
|---|---|
| `modo`, `criterio` | texto ("a_pie"/"auto"; "distancia"/"tiempo") |
| `metros_red`, `minutos`, `metros_recta`, `cociente` | número |
| `metros_a_esquina_origen`, `metros_a_esquina_destino` | número |
| `geometry` | LineString (EPSG:4326) |

## Isócrona (`isocrona`)

| Campo | Tipo |
|---|---|
| `minutos` | entero (1–60) |
| `modo` | texto |
| `metodo` | "concava", "convexa" o "calles" |
| `area_km2` | número |
| `area_buffer_km2` | número (círculo equivalente) |
| `geometry` | Polygon |

## Cobertura (`cobertura`)

| Campo | Tipo | Regla |
|---|---|---|
| `servicio` | texto | "upc", "hospitales" o "colegios" |
| `modo`, `minutos` | | |
| `poblacion_total` | entero | |
| `poblacion_cubierta` | número | |
| `poblacion_no_cubierta` | número | cubierta + no cubierta = total |
| `porcentaje` | número | 0–100 |
| `poligono` | MultiPolygon | el área cubierta |
| `sectores` | GeoDataFrame | sector con `fraccion_cubierta`, `poblacion_cubierta` y `poblacion_sin_cobertura` |

- **Caché**: en la memoria del proceso (≈ 4 s la primera vez); no se escriben archivos.
