# Modelo de datos: Módulo 03 · Tratamiento de datos

Convenciones del curso (iguales a las del módulo 02):
- **Sistema de coordenadas**: las capas se entregan en EPSG:4326 y se mide en EPSG:32717.
- **Códigos DPA**: siempre son **texto**.
- **`origen`**: "simulado (modificado por el autor)" para cajeros e incidentes; "simulado" para
  las direcciones generadas; "OpenStreetMap" para Nominatim y las vías.
- **Instituciones**: se usan sin anonimizar (decisión del autor, 30 nov).

## Cajero (`cargar_cajeros(validados=True)`)

Un registro por cajero y mes.

| Campo | Tipo | Regla |
|---|---|---|
| `id_registro` | entero | 1 a 25 028, en el orden del archivo |
| `mes` | fecha | primer día del mes, de 2020-01 a 2020-04 |
| `institucion` | texto | nombre unificado (research R1), sin anonimizar |
| `id_cajero` | texto | `institucion` + "-" + `numero_cajero`; identifica al mismo cajero entre meses |
| `numero_cajero` | texto | `N. Atmás` |
| `nombre_cajero`, `direccion` | texto | como vienen |
| `region`, `zona`, `ubicacion`, `marca` | texto | como vienen, sin espacios sobrantes |
| `provincia_escrita`, `ciudad_escrita` | texto | como vienen |
| `codigo_provincia` | texto (2) | provincia escrita resuelta contra la tabla oficial; vacío si no cruza |
| `codigo_canton` | texto (4) | ciudad resuelta dentro de su provincia; vacío si no cruza |
| `consistencia` | texto | "ok", "provincia inconsistente (propuesta: XX)" o "ciudad sin cruzar" |
| `latitud_original`, `longitud_original` | texto | tal como vienen, con espacios invisibles, comas y "NO DEFINIDO" |
| `latitud_leida`, `longitud_leida` | número | después de `convertir_coordenada`; `NaN` si no es número |
| `origen` | texto | "simulado (modificado por el autor)" |

- **Fuente**: `datos/publicos/Data Points/Cajeros_2020.xlsx`, que se descarga de Drive.

## Punto validado (`validar_coordenadas`)

Es el cajero más estos campos:

| Campo | Tipo | Regla |
|---|---|---|
| `latitud`, `longitud` | número | coordenada final; vacía si queda "sin corregir" |
| `calidad` | texto | **exactamente una** de `CALIDADES` (ver abajo) |
| `semaforo` | texto | "verde", "amarillo", "naranja", "revisión", "rojo" o "gris" |
| `paso` | entero | 0–7, el paso de R7 que asignó la calidad |
| `version_elegida` | texto | p. ej. "lat: -0.d · lon: original"; vacío si no se corrigió |
| `versiones_validas` | entero | cuántas versiones cayeron en la provincia declarada (paso 5) |
| `provincia_detectada` | texto (2) | código de la provincia donde cae el punto leído; vacío si cae fuera |
| `distancia_borde_m` | número | distancia en EPSG:32717 al polígono declarado, solo para los puntos fuera de él |
| `dispersion_m` | número | desvío de los puntos "alta" del mismo cajero (paso 3) |
| `nota` | texto | Galápagos, ambigüedad u otros avisos |
| `codigo_subcircuito`, `nombre_subcircuito` | texto | por ubicación (`sjoin within`); vacío para rojo, revisión y gris |
| `geometry` | Point | vacía si no hay coordenada final |

**Calidades y semáforo** (constantes `CALIDADES` y `SEMAFORO`):

| Calidad | Semáforo | ¿Entra al análisis de puntos? |
|---|---|---|
| alta | verde | sí |
| media (herencia) | amarillo | sí, con aviso |
| media (distancia 100) / (distancia 150) / (distancia 200) | amarillo | sí, con aviso |
| baja | naranja | con cuidado |
| ambigua | revisión | no |
| sin corregir | rojo | no |
| imputada | gris | **no, nunca** (FR-020) |

**Reglas de validación**:
- la suma por semáforo es igual al número de registros (SC-001);
- ningún verde ni amarillo cae fuera de su provincia declarada (SC-003);
- "imputada" solo existe si se llamó con `imputar=True`.

**Caché**: `datos/generados/cajeros_validados_v1.gpkg`.

## Diagnóstico de calidad (`diagnosticar_calidad`)

| Campo | Tipo |
|---|---|
| `dimension` | "completitud", "validez", "unicidad", "consistencia" o "exactitud" |
| `pregunta` | la pregunta en lenguaje sencillo (US1) |
| `registros` | entero |
| `porcentaje` | número, 0–100, con 2 decimales |
| `ejemplo` | texto: un valor real afectado |

## Dirección estandarizada (`estandarizar_direcciones`)

| Campo | Tipo | Regla |
|---|---|---|
| `direccion` | texto | original |
| `direccion_limpia` | texto | `limpiar_direccion`: mayúsculas, sin tildes y con Ñ |
| `palabras` | lista de texto | sin palabras vacías; los números se conservan |
| `par_mas_parecido` | texto | dirección limpia más parecida del mismo grupo |
| `similitud` | número 0–1 | coseno sobre conteos de palabras |
| `decision` | texto | "aprueba", "semi aprueba", "revisar", "existen problemas", "problemas" o "sin dirección" |

## Dirección por campos (`separar_campos` y `estandarizar_direccion_ia`)

| Campo | Tipo | Regla |
|---|---|---|
| `calle_principal`, `numero`, `interseccion`, `referencia`, `canton` | texto | vacío si no está en el texto; nunca inventado |
| `metodo` | texto | "reglas" o "IA" |
| `estado` | texto | "aceptada" o "para revisión", con el motivo en `nota` |

## Muestra de direcciones (`muestra_direcciones`)

- **Qué es**: 30 filas, semilla 2026, rotuladas "simulado".
- **Campos de la respuesta correcta**: `calle_principal`, `numero`, `interseccion`,
  `referencia` y `canton`.
- **`direccion_desordenada`**: el texto que recibe cada método.
- **`punto_real`**: la intersección real de las dos vías de OpenStreetMap.

## Catálogo y resultado de geocodificación

- **Catálogo** (`catalogo_geocodificacion`):
  - una fila por `id_cajero` de calidad alta;
  - columnas: `direccion_limpia`, `codigo_canton` y `geometry`.
- **Resultado** (`geocodificar`, `geocodificar_nominatim`):

  | Campo | Tipo | Regla |
  |---|---|---|
  | `direccion` | texto | |
  | `metodo` | texto | "catálogo" o "Nominatim" |
  | `resultado` | texto | "encontrado" o "sin resultado" |
  | `motivo` | texto | p. ej. "similitud máxima 0,32 < 0,50 en el cantón 1701" |
  | `similitud` | número | |
  | `direccion_encontrada` | texto | |
  | `geometry` | Point | vacía si no hay resultado |
  | `distancia_al_real_m` | número | solo en la demo |
  | `guardado` | booleano | si salió del archivo guardado |

- **Archivo versionado**: `datos/publicos/Nominatim/demo_nominatim.csv`, con un máximo de 20
  filas y los mismos campos más `consultado_el`.

## Explicación de la caja negra (`explicar_reparacion`)

Es el incidente del módulo 02 más estos campos:
- `divisor_latitud` y `divisor_longitud` (10^k, o vacío);
- `versiones_validas_latitud`;
- `versiones_en_provincia`;
- `seria_ambiguo` (booleano).

`estado_coordenadas` es idéntico, fila por fila, al de `go.cargar_incidentes` (SC-004).
