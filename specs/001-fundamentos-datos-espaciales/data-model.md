# Modelo de datos: Módulo 01 · Introducción a la geoanalítica con Python

Convenciones:
- Todas las capas se entregan como GeoDataFrame en **EPSG:4326**.
- Las columnas van en español, en snake_case y sin tildes (regla 7).
- Toda capa simulada lleva la columna `origen = "simulado"` (regla 9).
- Los textos visibles muestran tildes.

## Cafetería simulada (`crear_cafeterias`)

| Campo | Tipo | Regla |
|---|---|---|
| `nombre` | texto | "A" a "H" |
| `ganancia` | entero | `round((U(0,1) * 10) ** 3)` con semilla 0; entre 0 y 1000 |
| `origen` | texto | "simulado" |
| `geometry` | Point | ver la tabla de coordenadas |

| Nombre | Longitud | Latitud | Nombre | Longitud | Latitud |
|---|---|---|---|---|---|
| A | −78.493957 | −0.211751 | E | −78.4865284 | −0.2093347 |
| B | −78.492162 | −0.206055 | F | −78.4875284 | −0.2093347 |
| C | −78.488182 | −0.205250 | G | −78.490855 | −0.210689 |
| D | −78.485296 | −0.208694 | H | −78.4921097 | −0.2101194 |

Derivados:
- `linea_cafeterias`: LineString de A a H, en ese orden.
- `multipunto_cafeterias`: MultiPoint con las 8 cafeterías.
- `zona_cafeterias`: envolvente convexa del multipunto; Polygon de 5 vértices.

## Zona EPN (`crear_zona_epn`)

| Campo | Valor |
|---|---|
| `nombre` | "Zona EPN" |
| `geometry` | Polygon de 10 vértices: A–H y luego (−78.490337, −0.210937) y (−78.493629, −0.212509) |
| marcador | (latitud −0.208713, longitud −78.488945), ventana "Se venden Poliburgers" |

Área de referencia: ≈ 395 714 m² en EPSG:32717.

## Límite administrativo (`cargar_limites(nivel)`)

| Nivel | Columnas | Clave | Elementos |
|---|---|---|---|
| `provincias` | `codigo_provincia`, `provincia` | `codigo_provincia` (2) | 25 (24 + código 90) |
| `cantones` | `codigo_canton`, `canton`, `codigo_provincia`, `provincia` | `codigo_canton` (4) | 224 |
| `parroquias` | `codigo_parroquia`, `parroquia`, `codigo_canton`, `canton`, `codigo_provincia`, `provincia` | `codigo_parroquia` (6) | 1.040 |

- **Origen**: `datos/publicos/Shape File/Provincias_Cantones_Parroquias/nx*.shp` (INEC 2012,
  EPSG:32717, `encoding="latin1"`). Las columnas `DPA_*` se renombran.
- **Validaciones**:
  - los códigos son únicos y jerárquicos;
  - las geometrías se reparan con `make_valid`, y se informa cuántas se repararon.
- **Nombres**: los nombres visibles van con tildes (columna `nombre_visible`). La búsqueda
  normaliza los nombres: sin tildes, en mayúsculas y sin espacios repetidos.
- **`simplificado=True`**: usa la caché `datos/generados/limites_simplificados.gpkg`
  (simplificación de 200 m en EPSG:32717, conservando la topología).
- **Provincias elegibles**: los códigos 01 a 24.

## Población simulada (`simular_poblacion`)

| Campo | Tipo | Regla |
|---|---|---|
| `codigo_parroquia` … `provincia` | texto | como en la capa de parroquias |
| `poblacion` | entero | lognormal (σ = 0,7); cabeceras ×10; Guayaquil urbano (090150) 16 % y Quito urbano (170150) 14 % del peso; total ≈ 18 000 000; zona 90 = 0 |
| `origen` | texto | "simulado" |

Se agrega a cantón y provincia por suma. Guayas y Pichincha quedan como las provincias más
pobladas (se verifica en una prueba).

## Delito simulado (`simular_delitos`)

| Campo | Tipo | Regla |
|---|---|---|
| `id_delito` | entero | 1 a n |
| `categoria` | texto | "contra la propiedad" (85 %) / "contra la vida" (15 %) |
| `tipo` | texto (lista cerrada) | propiedad: "robo a personas", "robo a domicilio", "robo de vehiculos", "hurto"; vida: "lesiones", "homicidio" |
| `fecha` | fecha | 2025-01-01 a 2025-12-31 |
| `codigo_parroquia`, `parroquia`, `codigo_canton`, `canton`, `codigo_provincia`, `provincia` | texto | dónde ocurrió |
| `origen` | texto | "simulado" |
| `geometry` | Point | dentro de su parroquia |

Reglas:
- `n = 10 000` y `semilla = 2026` por defecto;
- reparto proporcional a población × riesgo simulado por cantón;
- al menos 10 por provincia;
- un cantón de 5 000 a 20 000 habitantes (`canton_destacado()`) tiene el riesgo más alto;
- el resultado es idéntico con la misma semilla.

## Tasa por zona (`tasas_por_zona`)

| Campo | Regla |
|---|---|
| código y nombre de la zona | según el nivel (provincia, cantón o parroquia) |
| `delitos` | conteo (0 si no hay) |
| `poblacion` | población simulada |
| `tasa` | `delitos / poblacion * por`, con `por = 100 000` por defecto; 2 decimales; vacía si la población es 0 |
| `aviso` | "población pequeña: la tasa puede saltar por azar" si la población es menor a 5 000 |
| `geometry` | polígono de la zona |

## Estación de lluvia simulada (`simular_estaciones_lluvia`)

| Campo | Regla |
|---|---|
| `id_estacion` | E01 a E25 |
| `lluvia_mm` | lluvia anual simulada (tendencia suave más ruido), entre 600 y 1 800 |
| `origen` | "simulado" |
| `geometry` | Point dentro del cantón Quito |

`superficie_ilustrativa` devuelve una malla de puntos cada 500 m con `lluvia_estimada_mm`.

## Patrón de puntos de ejemplo (`simular_patron`)

| Campo | Regla |
|---|---|
| `patron` | "aleatorio", "agrupado" o "regular" |
| `origen` | "simulado" |
| `geometry` | Point dentro de un cuadrado de 1 km |

## Muestra Meuse (`cargar_meuse`)

| Campo | Nota |
|---|---|
| `cadmio`, `cobre`, `plomo`, `zinc` | ppm |
| `elevacion` | m |
| `distancia_rio_m` | m |
| `fuente` | "Meuse (paquete sp de R, vía scikit-gstat)" |
| `geometry` | EPSG:28992 → EPSG:4326 |

Devuelve los puntos (155) y la zona de muestreo aproximada (envolvente cóncava con `ratio=0.3`).

## Imagen de dominio público

| Archivo en `referencias/r/1_Introduccion/` | Fuente | Licencia |
|---|---|---|
| `john_snow_retrato.jpg` | Wikimedia Commons, `File:John_Snow.jpg` | Dominio público |
| `snow_mapa_colera_1854.jpg` | Wikimedia Commons, `File:Snow-cholera-map-1.jpg` | Dominio público |

Cada imagen va con una ficha `fuentes_imagenes.md` que registra la URL, la licencia y la fecha de
descarga.

## Tabla de frecuencias (`tabla_frecuencias`)

| Columna | Regla |
|---|---|
| `categoria` | los vacíos se agrupan como "Sin dato" |
| `frecuencia_absoluta` | entero |
| `frecuencia_relativa` | %, 2 decimales |
| `frecuencia_absoluta_acumulada` | la última fila es igual al total |
| `frecuencia_relativa_acumulada` | la última fila es 100,00 |

Orden: de mayor a menor; los empates se ordenan alfabéticamente.

## Descripción de capa (`describir_capa`)

Devuelve un `dict` con:
- `tipo_geometria`;
- `numero_elementos`;
- `sistema_coordenadas`;
- `tipo_sistema` (geográfico o proyectado);
- `unidades`;
- `explicacion`;
- `origen` ("simulado", "INEC 2012", etc.).

## Herramienta del agente

Ver [contracts/herramientas.md](contracts/herramientas.md).
