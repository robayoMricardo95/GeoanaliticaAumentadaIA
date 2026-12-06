# Modelo de datos: Módulo 07 · Estadística espacial

Reglas comunes: códigos DPA como **texto**; se guarda en EPSG:4326 y se mide en EPSG:32717.

## Población por parroquia (nuevo insumo, versionado)

- **Archivo**: `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv`, con
  `fuente_parroquias.md`. Lo genera `python scripts/preparar_censo.py --nivel parroquia`.
- **Campos**: `codigo_parroquia` (6 dígitos, texto), `poblacion` (entero) y `origen`
  ("INEC, Censo 2022").
- **Reglas**: suma 16 938 986; solo totales por parroquia, ningún dato de personas.

## Tasa por parroquia

GeoDataFrame en EPSG:4326, una fila por parroquia de Ecuador continental con población > 0.

| Campo | Tipo | Nota |
|---|---|---|
| `codigo_parroquia` | texto | 6 dígitos |
| `nombre_visible`, `canton`, `provincia` | texto | de los límites del INEC |
| `incidentes` | entero | por pertenencia, filtrados por tipo de delito |
| `poblacion` | entero | Censo 2022 |
| `tasa` | real | incidentes / población × 100 000 |
| `geometry` | polígono | |

`attrs`: `sin_unir` (parroquias del censo sin polígono y su población) y `tipo_delito`.

## Densidad por sector o zona (dato real)

| Campo | Tipo | Nota |
|---|---|---|
| `codigo_sector` o `codigo_zona` | texto | 12 o 9 dígitos |
| `poblacion` | entero | Censo 2022 |
| `area_km2` | real | EPSG:32717 |
| `densidad` | real | personas por km² |

## Matriz de pesos

Objeto `libpysal.weights.W` estandarizado por filas, con `attrs`-equivalente en un resumen:

| Campo | Nota |
|---|---|
| `criterio` | "reina", "torre", "knn", "distancia" (y "alfil" solo en la malla) |
| `parametro` | tolerancia en m, k o metros |
| `zonas`, `vecinos_media`, `vecinos_min`, `vecinos_max` | |
| `pct_no_nulos` | porcentaje de pesos distintos de cero |
| `islas` | lista de códigos sin vecinos |

## Resultado de Moran

Diccionario: `variable`, `nivel`, `criterio`, `I`, `esperado`, `p_valor`, `permutaciones`,
`zonas`, `islas_excluidas`, `interpretacion` (frase en español).

## Resultado local (LISA o Getis-Ord)

GeoDataFrame de la tasa más:

| Campo | Nota |
|---|---|
| `grupo` | LISA: "Alto-Alto", "Bajo-Bajo", "Alto-Bajo", "Bajo-Alto", "No significativa". Getis-Ord: "Caliente", "Fría", "No significativa" |
| `p_valor` | por permutaciones (9 999 por defecto) |
| `significativa_fdr` | booleano: sigue significativa con la tasa de falsos descubrimientos |

`attrs`: `metodo`, `nivel` (0,05), `corregido` (bool) y conteo por grupo.

## Grupos de puntos (HDBSCAN)

GeoDataFrame de puntos (EPSG:4326) con `grupo` (entero; -1 = ruido). `attrs`: `grupos`,
`ruido`, `excluidos` (puntos sin reparar) y `tamano_minimo`. Un resumen por grupo con
`grupo`, `puntos` y la envolvente convexa.
