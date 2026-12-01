# Contrato: funciones públicas de `geoia/tratamiento.py`

Se importa como `from geoia import tratamiento as gt`.

**Reglas para todas las funciones**:
- tienen docstring en español con qué hace, parámetros, qué devuelve, un ejemplo y el sistema
  de coordenadas;
- los errores se lanzan con `ErrorGeoIA` y dicen cómo corregirlos;
- cada una tiene su prueba en `tests/test_tratamiento.py`;
- las funciones de los módulos 01 y 02 se **importan** y no se duplican:
  - `gi.cargar_limites`, `gi._resolver_provincia`, `gi._normalizar_texto`, `gi.ErrorGeoIA`;
  - `go._exigir_data_points`, `go.cargar_subcircuitos`, `go.cargar_osm`,
    `go.reparar_coordenadas`, `go.cargar_incidentes`, `go.comparar_conteos`;
- si falta `Data Points`, el error dice: "Descargue Data Points desde el enlace de
  datos/LEEME.md".

## Constantes

| Nombre | Valor |
|---|---|
| `RANGO_CONTINENTAL` | `{"lat_min": -5.016, "lat_max": 1.682, "lon_min": -81.084, "lon_max": -75.187}` |
| `CALIDADES` | tupla ordenada de las 9 calidades del [modelo de datos](../data-model.md) |
| `SEMAFORO` | dict calidad → color, más `COLORES_SEMAFORO` (color → hex) |
| `ESCALA_SIMILITUD` | `((0.50, "aprueba"), (0.40, "semi aprueba"), (0.30, "revisar"), (0.20, "existen problemas"), (0.0, "problemas"))` |
| `PALABRAS_VACIAS_PROPIAS` | la lista corta de research R4 |
| `PREGUNTAS_TALLER` | dict con taller_1 a taller_5 y su enunciado |

## Datos y diagnóstico (§16)

| Firma | Comportamiento |
|---|---|
| `cargar_cajeros(validados: bool = True) -> GeoDataFrame \| DataFrame` | Lee y unifica los nombres de institución (R1), sin anonimizar, y resuelve provincia y cantón (R3). Con `validados=True` aplica `validar_coordenadas` y `asignar_subcircuito`, y usa la caché `cajeros_validados_v1.gpkg` |
| `unificar_instituciones(tabla) -> tuple[DataFrame, DataFrame]` | Unifica las variantes de cada nombre con la tabla genérica de abreviaturas; el reporte dice cuántos registros cambió cada reemplazo (FR-006) |
| `diagnosticar_calidad(tabla) -> DataFrame` | 5 filas (R2) y no modifica `tabla`. Prueba: `tabla.equals(copia)` |
| `revisar_provincia_ciudad(tabla) -> DataFrame` | Lista las combinaciones que no cuadran, con la corrección propuesta por código DPA |
| `convertir_coordenada(serie) -> Series` | Quita `\xa0`, espacios y coma final; cambia la coma decimal; "NO DEFINIDO" → `NaN` |

## Direcciones (§17)

| Firma | Comportamiento |
|---|---|
| `limpiar_direccion(texto: str) -> str` | `"Av. Amazonas N36-152 y NNUU, s/n"` → `"AV AMAZONAS N36 152 Y NNUU"`. "Rumiñahui" → `"RUMIÑAHUI"`. Con `None` devuelve `""` |
| `palabras_vacias() -> frozenset[str]` | Lista del curso + `PALABRAS_VACIAS_PROPIAS`, sin palabras con dígitos |
| `palabras_direccion(texto) -> list[str]` | Limpia, parte y quita las palabras vacías |
| `similitud_direcciones(a, b) -> float \| ndarray` | Coseno sobre conteos (scikit-learn). Idénticas → 1.0; sin palabras en común → 0.0 |
| `clasificar_similitud(valor) -> str \| Series` | Escala de 5 niveles, inclusiva por abajo; `NaN` → "sin dirección" |
| `par_mas_parecido(tabla, columna="direccion", grupo="codigo_subcircuito", excluir="id_cajero") -> DataFrame` | Agrega `par_mas_parecido`, `similitud` y `decision`; compara **solo dentro del grupo** |
| `estandarizar_direcciones(tabla, ...) -> DataFrame` | Combina los pasos anteriores y devuelve la "Dirección estandarizada" del modelo de datos |

## IA, opcional (§18)

| Firma | Comportamiento |
|---|---|
| `hay_clave_ia() -> bool` | `True` si `.env` tiene `ANTHROPIC_API_KEY` y `MODELO_ESPECIALISTA` |
| `separar_campos(texto) -> dict` | Separa los 5 campos con reglas (R6), con `metodo="reglas"` |
| `estandarizar_direccion_ia(texto, modelo=None) -> dict` | Pide los 5 campos con salida estructurada y los valida para no inventar. Sin clave y sin `modelo`: `ErrorGeoIA` con el aviso de la regla 22. Si falla o tarda, devuelve `estado="para revisión"` |
| `muestra_direcciones(n=30, semilla=2026) -> GeoDataFrame` | Direcciones **simuladas** con respuesta conocida y `punto_real` (R6) |
| `comparar_metodos(muestra, usar_ia: bool \| None = None) -> DataFrame` | Porcentaje de acierto por campo y método. Sin clave, solo reglas, con aviso |

## Coordenadas (§19)

| Firma | Comportamiento |
|---|---|
| `corregir_latitud(valores) -> DataFrame` | Las 10 versiones por fila, con columnas nombradas (`"d.ddd"`, `"0.d"`…, `"-0.000d"`). Fuera de rango → `NaN` |
| `corregir_longitud(valores) -> DataFrame` | Las versiones "original" y "-dd.resto" |
| `validar_coordenadas(tabla, imputar: bool = False) -> GeoDataFrame` | Pasos 0–7 de R7. Exactamente una `calidad` por fila. Sin bucles por provincia |
| `resumen_semaforo(validados, provincia=None, institucion=None) -> DataFrame` | Conteo y porcentaje por color, en el orden verde → gris |
| `puntos_para_analisis(validados) -> GeoDataFrame` | Excluye rojo, revisión y gris |
| `asignar_subcircuito(validados) -> GeoDataFrame` | Un solo `sjoin(predicate="within")` |
| `comparar_con_r() -> dict` | `{"matriz": DataFrame, "coincidencia": float, "filas_cruzadas": int}` (R8) |
| `mapa_semaforo(validados, provincia=None, institucion=None, mes=None) -> folium.Map` | Puntos coloreados por semáforo, con leyenda y atribución de OSM |

## Geocodificación (§19)

| Firma | Comportamiento |
|---|---|
| `catalogo_geocodificacion() -> GeoDataFrame` | Cajeros de calidad alta, una fila por cajero |
| `geocodificar(direcciones, codigo_canton, umbral=0.50) -> GeoDataFrame` | Busca en el catálogo del mismo cantón. Por debajo del umbral: "sin resultado" con su motivo. Nunca usa el centroide |
| `geocodificar_nominatim(direcciones, usar_guardado: bool = True) -> GeoDataFrame` | Máximo 20 direcciones, 1 consulta/s y `user_agent` genérico. Lee el archivo guardado si `usar_guardado` o si no hay internet, y avisa |

## Puente con el módulo 02

| Firma | Comportamiento |
|---|---|
| `explicar_reparacion(provincia=None) -> DataFrame` | La caja negra paso a paso (R10). Su `estado_coordenadas` es idéntico al del módulo 02 |

## Taller

| Firma | Comportamiento |
|---|---|
| `revisar(ejercicio, respuesta) -> bool \| None` | Igual que `go.revisar`: ⏳ pendiente, ✔ o ✘, sin revelar el valor. Usa `go._revisar_con` |

## Cambio en el módulo 02 (regla 29)

- **`go._revisar_con(respuestas, tolerancias, ejercicio, respuesta)`**: es un ayudante privado
  nuevo que sale de `go.revisar`.
- **`go.revisar`**: conserva su firma y su comportamiento, y sus pruebas siguen pasando.
- **Registro**: el cambio se anota en `CAMBIOS.md`.
