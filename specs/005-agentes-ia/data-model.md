# Modelo de datos: Módulo 05 · Agentes de IA para geoanalítica

## Llamada a herramienta (`Llamada`)

| Campo | Tipo | Regla |
|---|---|---|
| `herramienta` | texto | nombre de una de las 11 herramientas, o de un especialista |
| `parametros` | dict | los argumentos con que se llamó |
| `resumen` | texto | lo que la herramienta devolvió al modelo (sin el rótulo de seguridad) |
| `artefacto_id` | texto o None | referencia al mapa o tabla del almacén |
| `especialista` | texto o None | quién la llamó ("datos_y_mapas"); None si fue el agente único |

## Turno (almacén de una pregunta)

| Campo | Tipo | Regla |
|---|---|---|
| `llamadas` | lista de `Llamada` | en orden de ejecución, incluidas las del especialista |
| `artefactos` | dict id → objeto | `folium.Map` o `DataFrame`; vive solo en memoria, nunca en la base |
| `tokens_entrada`, `tokens_salida` | entero | suma de `usage_metadata` del coordinador y de los especialistas |

## Respuesta (`preguntar`)

| Campo | Tipo | Regla |
|---|---|---|
| `texto` | texto | último mensaje del agente |
| `llamadas` | lista de `Llamada` | del turno |
| `artefactos` | lista de objetos | mapas y tablas del turno, en orden |
| `conversacion` | texto | `thread_id` |
| `pregunta` | texto | |
| `segundos` | número | tiempo total |
| `tokens_entrada`, `tokens_salida` | entero | |
| `error` | texto o None | mensaje claro si algo falló (clave, límite de pasos, red) |

## Conversación (tabla `conversaciones` en `datos/generados/agente.sqlite`)

| Columna | Tipo | Regla |
|---|---|---|
| `id` | TEXT, clave primaria | uuid4; es el `thread_id` del checkpointer |
| `titulo` | TEXT | la primera pregunta, hasta 80 caracteres |
| `creada`, `actualizada` | TEXT ISO | `actualizada` cambia con cada pregunta |

Los mensajes los guarda el checkpointer de LangGraph en sus propias tablas del mismo archivo.

## Consulta (tabla `bitacora`)

| Columna | Tipo | Regla |
|---|---|---|
| `id` | INTEGER, clave primaria | autoincremental |
| `fecha` | TEXT ISO | |
| `conversacion` | TEXT | id de la conversación |
| `pregunta` | TEXT | |
| `herramientas` | TEXT (JSON) | lista de `{herramienta, parametros, especialista}`; sin resúmenes ni mapas |
| `segundos` | REAL | |
| `tokens_entrada`, `tokens_salida` | INTEGER | |
| `error` | TEXT o NULL | |

- **Prohibido guardar**: claves, variables de entorno ni datos de personas (FR-015).
- **Repositorio**: el archivo no se versiona.

## Resultado de evaluación (`evaluar_agente`)

| Campo | Tipo |
|---|---|
| `pregunta` | texto |
| `herramienta_esperada` | texto o None |
| `herramientas_usadas` | texto (separadas por coma) |
| `acierto` | "✔" o "✘" |

`attrs["porcentaje"]` lleva el total (0–100).

## Registro de especialistas (`ESPECIALISTAS`)

| Clave | Valor |
|---|---|
| nombre de la herramienta del coordinador ("datos_y_mapas") | `(descripcion, fabrica)`, donde la fábrica crea el especialista con sus herramientas |

Los módulos 07 y 09 agregan "estadistica_espacial" y "prediccion".
