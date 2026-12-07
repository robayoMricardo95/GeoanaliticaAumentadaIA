# Modelo de datos: Módulo 09 · Machine learning, deep learning y cierre

Reglas comunes:
- los códigos DPA y FIPS son texto;
- los datos se guardan en EPSG:4326;
- se mide en EPSG:32717 (Ecuador) o EPSG:26915 (Iowa);
- hay semilla fija en todo.

## Tabla de parroquias (en memoria)

GeoDataFrame con una fila por parroquia de Ecuador continental con población.

| Campo | Tipo | Nota |
|---|---|---|
| `codigo_parroquia`, `nombre_visible`, `canton`, `provincia` | texto | `provincia` es el grupo de la validación espacial |
| `tasa` | real | emergencias del ECU 911 por 1 000 habitantes (categoría configurable) |
| `este_km`, `norte_km` | real | punto interior, EPSG:32717 |
| `log_poblacion`, `log_densidad` | real | Censo 2022 |
| `urbana` | 0/1 | código terminado en "50" |
| `altura` | real | malla SRTM del módulo 08 |
| `dist_cabecera_km` | real | a la cabecera del cantón |
| `rezago` | real | se calcula **dentro** de cada pliegue, solo con entrenamiento |

`attrs`: `categoria`, `fuente`, `origen="real"` y `vecinas` (lista de índices, reina con 10 m).

## Ventas por tienda de Iowa (insumo nuevo, versionado)

- **Archivos**: `datos/publicos/Iowa/ventas_tiendas_2025.csv` y `fuente.md`.
- **Lo genera**: `python scripts/descargar_iowa.py --anio 2025`.

| Campo | Tipo | Nota |
|---|---|---|
| `numero_tienda` | texto | `store_no` |
| `nombre`, `direccion`, `ciudad`, `codigo_postal`, `condado`, `fips` | texto | tal como los publica el estado |
| `ventas_usd`, `litros`, `lineas` | número | suma del año |
| `latitud`, `longitud` | real | geocodificadas |
| `ubicacion` | texto | "direccion", "codigo_postal" o "sin_ubicar" |

## Población por condado de Iowa (insumo nuevo, versionado)

- **Archivo**: `datos/publicos/Iowa/poblacion_condados.csv` (`fips` de 5 dígitos como texto,
  `condado`, `poblacion_2024`), con su sección en `fuente.md`.

## Resultado de la competencia (en memoria)

Hay una fila por modelo:
- `modelo` y `nombre`;
- `aleatoria` y `espacial` (error medio absoluto);
- `diferencia`;
- `afinado` (sí o no);
- `segundos`.

`attrs`: `ganador_espacial`, `ganador_aleatoria`, `pliegues` y `por_zona`.

## Estudio de Optuna (en memoria)

Dict con:
- `modelo` y `pruebas`;
- `nota_defecto` y `nota_afinada`;
- `mejores_ajustes`;
- `historia` (DataFrame con prueba y nota).

## Explicación SHAP (en memoria)

- **Global**: DataFrame `variable`, `importancia` (media de |SHAP|).
- **Una zona**: dict con `zona`, `prediccion`, `valor_base`, `aportes` (DataFrame `variable`,
  `valor`, `aporte`, ordenado por |aporte|) e `interpretacion`.
- **Mapa**: GeoDataFrame con el aporte de una variable por parroquia.
