# Modelo de datos: Módulo 08 · Geoestadística

Reglas comunes:
- los datos se guardan en EPSG:4326 y se mide en EPSG:32717;
- los códigos de estación del INAMHI son texto (por ejemplo, `M0024`);
- todos los insumos son tablas pequeñas de puntos, sin datos de personas, y se versionan.

## Normal por estación (insumo nuevo, versionado)

- **Archivos**:
  - `datos/publicos/INAMHI/normal_lluvia_1981_2010.csv`;
  - `datos/publicos/INAMHI/normal_temperatura_1981_2010.csv`;
  - `datos/publicos/INAMHI/fuente.md`.
- **Lo genera**: `python scripts/descargar_inamhi.py --variable lluvia|temperatura`.

| Campo | Tipo | Nota |
|---|---|---|
| `codigo_estacion` | texto | código INAMHI |
| `nombre` | texto | como lo publica el INAMHI |
| `latitud`, `longitud` | real | grados, EPSG:4326 |
| `altitud` | real | metros, declarada por el INAMHI |
| `valor` | real | lluvia: total anual medio en mm; temperatura: media anual en °C |
| `anios` | entero | años completos usados (≥ mínimo, por defecto 10) |
| `variable` | texto | "lluvia" o "temperatura" |

**Reglas**:
- un año entra solo con los 12 meses;
- se excluyen Galápagos, los puntos fuera de Ecuador continental y las coordenadas inválidas;
- si dos estaciones comparten coordenadas, se deja la de más años y se avisa;
- `attrs` al leer: `descartadas` (por pocos años, por fuera del continente y repetidas).

## Malla con altura (insumo nuevo, versionado)

- **Archivos**: `datos/publicos/Elevacion/malla_ecuador_10km.csv` y `fuente.md`.
- **Lo genera**: `python scripts/descargar_elevacion.py` (por defecto, Ecuador continental cada
  10 km).
- **Campos**: `latitud`, `longitud` y `altura` (metros, SRTM de 90 m). Son unos 2 500 puntos.

## Lluvia del modelo global en las estaciones (insumo nuevo, versionado)

- **Archivos**: `datos/publicos/NASA_POWER/lluvia_estaciones_1981_2010.csv` y `fuente.md`.
- **Lo genera**: `python scripts/descargar_nasa_power.py`.
- **Campos**: `codigo_estacion`, `latitud`, `longitud` y `lluvia_modelo` (mm/año, climatología
  1981–2010).

## Lluvia satelital en las estaciones de Quito (insumo nuevo, versionado)

- **Archivos**: `datos/publicos/CHIRPS/lluvia_estaciones_1701_1981_2010.csv` y `fuente.md`.
- **Lo genera**: `python scripts/descargar_chirps.py` (por defecto, cantón 1701 con 15 km de margen).
- **Campos**: `codigo_estacion`, `latitud`, `longitud` y `lluvia_satelite` (mm/año, 1981–2010).

## Zona

Texto `"pais"` (Ecuador continental, por defecto) o `"quito"` (DMQ más 15 km). Filtra las
estaciones y la malla. La malla de Quito es de 2 km.

## Variograma (en memoria)

Diccionario:

| Clave | Contenido |
|---|---|
| `variable`, `modelo` | "lluvia" o "temperatura"; "esferico", "exponencial" o "gaussiano" |
| `clases` | número de clases de distancia |
| `distancias_km`, `semivarianzas`, `pares` | variograma empírico por clase |
| `pepita`, `meseta_parcial`, `meseta_total` | en unidades² (mm² o °C²) |
| `rango_km` | distancia a la meseta |
| `error_ajuste` | error cuadrático medio del ajuste |
| `interpretacion` | texto en español |

## Predicción (en memoria)

GeoDataFrame de la malla (o de un punto), con estos campos:
- `prediccion`;
- `desviacion`: raíz de la varianza del kriging;
- `minimo` y `maximo`: intervalo de 95 % aproximado, recortado en 0 para la lluvia;
- `distancia_estacion_km`;
- `geometry` (punto).

`attrs`: `variable`, `metodo` y `variograma`.

## Validación cruzada (en memoria)

DataFrame con una fila por estación y método:
- `codigo_estacion`, `metodo`, `medido`, `predicho` y `error`;
- los métodos posibles son "kriging", "estacion_cercana", "regresion", "regresion_kriging",
  "modelo_global" (NASA POWER), "satelite" (CHIRPS) y "kriging_satelite".

Resumen por método: error medio absoluto y raíz del error cuadrático medio.
