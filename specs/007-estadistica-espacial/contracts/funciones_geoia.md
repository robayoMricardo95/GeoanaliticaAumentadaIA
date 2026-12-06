# Contrato: `geoia/estadistica.py` (se importa como `ge`)

**Reglas comunes**:
- docstrings en español con ejemplo;
- errores con `ErrorGeoIA` y los valores válidos;
- pruebas en `tests/test_estadistica.py`;
- se reutilizan `gi.cargar_limites`, `go.cargar_incidentes`, `go.TIPOS_DE_DELITO`,
  `ga6.cargar_poblacion_sectores` y `go._revisar_con` sin duplicarlos;
- semilla del curso (`go.SEMILLA_CURSO`) en todas las permutaciones;
- resultados pesados en la memoria del proceso; nada se escribe en `datos/`.

| Firma | Comportamiento |
|---|---|
| `cargar_poblacion_parroquias()` | DataFrame del CSV (códigos como texto). Si falta: "vuelva a generarla con scripts/preparar_censo.py --nivel parroquia" |
| `tasa_por_parroquia(tipo_delito=None)` | GeoDataFrame de Ecuador continental con incidentes, población y tasa. `attrs["sin_unir"]` |
| `densidad_quito(nivel="sector")` | Densidad por "sector" o "zona" censal de Quito urbano |
| `malla_ejemplo(patron="agrupado", lado=10)` | GeoDataFrame de celdas cuadradas con `valor`; patrones "agrupado", "ajedrez", "azar" |
| `pesos_espaciales(zonas, criterio="reina", k=5, metros=10_000, tolerancia_m=10)` | `(W, resumen)`; W estandarizado por filas. "alfil" solo para la malla |
| `comparar_criterios(zonas)` | Tabla con una fila por criterio (vecinos, islas, % no nulos) |
| `moran_global(zonas, variable="tasa", criterio="reina", permutaciones=999)` | Dict del modelo de datos, con `interpretacion` |
| `diagrama_moran(zonas, variable="tasa", criterio="reina")` | Figura de matplotlib: valor estandarizado frente al rezago, cuadrantes y recta de pendiente I |
| `lisa(zonas, variable="tasa", criterio="reina", permutaciones=9_999, nivel=0.05, corregir=False)` | GeoDataFrame con `grupo`, `p_valor`, `significativa_fdr` |
| `getis_ord(zonas, ...)` | Igual, con grupos "Caliente", "Fría", "No significativa" |
| `mapa_local(resultado)` | folium.Map con colores fijos por grupo y leyenda |
| `incidentes_quito(tipo_delito=None)` | Puntos de la parroquia 170150, sin los "sin reparar" |
| `clusters_puntos(tipo_delito=None, tamano_minimo=100)` | GeoDataFrame de puntos con `grupo` (-1 = ruido) y `attrs` |
| `mapa_clusters(resultado)` | folium.Map: envolventes por grupo y muestra del ruido |
| `PREGUNTAS_TALLER`, `revisar(ejercicio, respuesta)` | Mismo formato que los módulos 02, 03 y 06 |

## Atajos para el agente y el tablero

`moran_global`, `lisa` y `getis_ord` aceptan `zonas="parroquias"` (o un GeoDataFrame). Con el
texto, arman la tasa por parroquia con el `tipo_delito` dado y guardan el resultado en la
memoria del proceso.

## Herramientas nuevas (`geoia/tools.py`) y especialista

- `moran_global(tipo_delito=None, criterio="reina")` → texto.
- `zonas_calientes(tipo_delito=None, metodo="lisa", criterio="reina")` → texto + mapa.
- `clusters_puntos(tipo_delito=None, tamano_minimo=100)` → texto + mapa.
- Validación con pydantic: `tipo_delito` como `Literal` de los 29 tipos; `criterio` en
  "reina", "torre", "knn", "distancia"; `metodo` en "lisa", "getis"; `tamano_minimo` de 2 a 500.
- `HERRAMIENTAS_ESTADISTICA` (3); `HERRAMIENTAS` pasa a 18 (las 15 anteriores sin cambios).
- `geoia/agentes/especialistas.py`: `crear_especialista_estadistica` y la entrada
  `"estadistica_espacial"` en `ESPECIALISTAS`.

## Script ampliado

`scripts/preparar_censo.py --nivel parroquia [--codigo PREFIJO] [--zip ...]`: suma `TOTPER` por
parroquia; sin `--codigo`, todo el país. `--nivel sector` (por defecto) no cambia.
