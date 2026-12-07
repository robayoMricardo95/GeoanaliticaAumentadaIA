# Contrato: `geoia/geoestadistica.py` (se importa como `gg`)

**Reglas comunes**:
- docstrings en español con ejemplo;
- errores con `ErrorGeoIA` y los valores válidos;
- pruebas en `tests/test_geoestadistica.py`;
- se reutilizan `gi.cargar_limites` y `go._revisar_con` sin duplicarlos;
- semilla del curso en el random forest;
- resultados pesados en la memoria del proceso; nada se escribe en `datos/`.

| Firma | Comportamiento |
|---|---|
| `cargar_estaciones(variable="lluvia")` | GeoDataFrame EPSG:4326 de la normal. Si falta: "genérela con scripts/descargar_inamhi.py --variable …" |
| `cargar_malla()` | GeoDataFrame de la malla con `altura`. Si falta: indica `scripts/descargar_elevacion.py` |
| `tendencia(variable="temperatura", eje="altura")` | Dict con `pendiente`, `r`, `interpretacion` y figura de matplotlib; eje "altura", "latitud" o "longitud" |
| `nube_variograma(variable="lluvia")` | DataFrame de pares (`distancia_km`, `semivarianza`) para la figura |
| `variograma(variable="lluvia", modelo="esferico", clases=15)` | Dict del modelo de datos |
| `comparar_modelos(variable="lluvia")` | Tabla con una fila por modelo (pepita, meseta, rango, error) |
| `grafico_variograma(resultado)` | Figura: puntos empíricos, curva, pepita, meseta y rango marcados |
| `kriging(variable="lluvia", modelo="esferico")` | Predicción en la malla (GeoDataFrame del modelo de datos) |
| `predecir_en_punto(variable, latitud, longitud, modelo="esferico")` | Dict: `prediccion`, `desviacion`, `minimo`, `maximo`, estación más cercana, `distancia_km`, `advertencia` (si está a más de 50 km), `interpretacion` |
| `validacion_cruzada(variable="lluvia", modelo="esferico")` | DataFrame de validación (kriging y estación más cercana) |
| `regresion_kriging(regresor="bosque")` | Predicción de la temperatura en la malla usando la altura; regresor "bosque" (random forest) o "recta" |
| `comparar_metodos_temperatura()` | Tabla de errores: kriging, regresión (recta y bosque) y regresión kriging (recta y bosque) |
| `comparar_modelo_global()` | Tabla por estación: INAMHI, NASA POWER y kriging en validación cruzada; `attrs` con los errores y `origen="real"` |
| `comparar_quito()` | Tabla de errores en Quito: kriging, estación más cercana, CHIRPS y kriging con CHIRPS; tabla por estación en `attrs` |
| `mapa_kriging(resultado, mostrar="prediccion")` | folium.Map con OpenStreetMap, malla coloreada, estaciones y leyenda; `mostrar` "prediccion" o "incertidumbre" |
| `PREGUNTAS_TALLER`, `revisar(ejercicio, respuesta)` | Mismo formato que los módulos anteriores |

Validaciones:
- `variable` en "lluvia" o "temperatura";
- `modelo` en "esferico", "exponencial" o "gaussiano";
- `zona` en "pais" o "quito": `cargar_estaciones`, `variograma`, `kriging`, `predecir_en_punto` y
  `validacion_cruzada` la aceptan; con menos de 50 estaciones agregan una advertencia;
- `clases` de 5 a 30;
- el punto debe caer en Ecuador continental, con margen de 10 km.

## Herramientas nuevas (`geoia/tools.py`) y especialista

- `variograma(variable="lluvia", modelo="esferico")` → texto + gráfico.
- `predecir_en_punto(variable, latitud, longitud)` → texto.
- `mapa_kriging(variable="lluvia", mostrar="prediccion")` → texto + mapa.
- Validación con pydantic usando `Literal`. Las tres son de solo lectura.
- `HERRAMIENTAS_GEOESTADISTICA` (3); `HERRAMIENTAS` pasa a 21 (las 18 anteriores sin cambios).
- `geoia/agentes/especialistas.py`: `crear_especialista_geoestadistica` y la entrada
  `"geoestadistica"` en `ESPECIALISTAS`; instrucciones en `instrucciones.py`.

## Scripts nuevos (reutilizables, `--help` en español)

| Script | Opciones | Produce |
|---|---|---|
| `scripts/descargar_inamhi.py` | `--variable`, `--desde`, `--hasta`, `--minimo-anios`, `--salida` | normal por estación + `fuente.md` |
| `scripts/descargar_elevacion.py` | `--paso` (km), `--zona` (código DPA de provincia, cantón o parroquia; por defecto el continente), `--puntos CSV`, `--servicio opentopodata\|open-meteo` | malla o puntos con altura + `fuente.md` |
| `scripts/descargar_chirps.py` | `--zona` (código DPA del cantón, por defecto 1701), `--margen-km`, `--desde`, `--hasta`, `--simultaneas` | lluvia satelital en las estaciones de la zona + `fuente.md` |
| `scripts/descargar_nasa_power.py` | `--estaciones CSV`, `--desde`, `--hasta`, `--parametro` | climatología del modelo en cada punto + `fuente.md` |

Todos usan el agente de usuario "GeoIA-curso/1.0", hacen pausas entre consultas, reintentan
ante el error 429 y escriben el archivo final solo al terminar.
