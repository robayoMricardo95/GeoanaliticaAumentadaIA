# Contrato: `geoia/accesibilidad.py` (se importa como `ga6`)

**Reglas comunes**:
- docstrings en español;
- errores con `ErrorGeoIA`;
- pruebas en `tests/test_accesibilidad.py`;
- se reutilizan `gi`, `go` (`cargar_osm`, `mapa_coropletico`) y `gt` (`catalogo_geocodificacion`)
  sin duplicarlos;
- ninguna descarga en clase.

| Firma | Comportamiento |
|---|---|
| `cargar_red(modo="a_pie")` | Grafo de networkx desde parquet, con `minutos` en cada arista. En caché de proceso. Si falta: "vuelva a generarlas con scripts/descargar_redes.py"; `zona=` para otra zona |
| `resumen_red(modo)` | Nodos, aristas y km de calle |
| `ubicar(punto)` | Interpreta "lat, lon", un nombre de lugar OSM (hospital, UPC, colegio) o una dirección del catálogo del módulo 03. Devuelve (lat, lon, descripción). Fuera de Quito urbano → `ErrorGeoIA` |
| `ruta_mas_corta(origen, destino, modo="a_pie", criterio="distancia")` | GeoDataFrame de una fila (ver el modelo de datos) |
| `isocrona(punto, minutos=15, modo="a_pie", metodo="concava")` | GeoDataFrame de una fila. `minutos` puede ser una lista: anillos anidados |
| `comparar_metodos_isocrona(punto, minutos, modo)` | Las tres formas más el buffer, con su área |
| `cargar_poblacion_sectores()` | Sectores de Quito con su población (INEC 2022) |
| `cobertura(servicio="upc", minutos=15, modo="a_pie")` | Dict según el modelo de datos. Rejilla de 50 m; ≈ 4 s; queda en la memoria del proceso y no escribe archivos |
| `zonas_desatendidas(servicio, minutos, modo, cantidad=10, nivel="zona")` | GeoDataFrame ordenado por población sin cobertura |
| `mapa_cobertura(servicio, minutos, modo)` | folium.Map con los puntos, el área cubierta y el coroplético de desatendidas |
| `comparar_con_google(origen, destino)` | DataFrame OSM frente a Google (opcional; sin clave, aviso) |
| `revisar_propuesta(punto, servicio="upc", minutos=15, modo="a_pie")` | Taller: población nueva cubierta si se agrega el punto; ✔/✘/pendiente |
| `PREGUNTAS_TALLER`, `revisar(ejercicio, respuesta)` | Mismo formato que los módulos 02 y 03 (`go._revisar_con`) |

## Herramientas nuevas (`geoia/tools.py`) y especialista

- **Herramientas**: `ruta_mas_corta`, `isocrona`, `poblacion_cubierta` y `zonas_desatendidas`.
  Son de solo lectura, se validan con pydantic (servicio y modo como `Literal`; minutos de 1 a
  60), y las de mapa usan `content_and_artifact`.
- **Especialista**: `geoia/agentes/especialistas.py` agrega `crear_especialista_accesibilidad` y
  la entrada `"accesibilidad"` en `ESPECIALISTAS`.
- **Registro**: `HERRAMIENTAS` pasa a 15 (las 11 anteriores sin cambios) y
  `HERRAMIENTAS_ACCESIBILIDAD` lista las 4 nuevas.
- **Especialista "datos y mapas"**: debe seguir usando solo las 11 de antes, así que se define
  `HERRAMIENTAS_DATOS`.
