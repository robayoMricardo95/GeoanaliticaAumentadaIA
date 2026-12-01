# Modelo de datos: Módulo 04 · Tableros en Streamlit

Convenciones del curso:
- los códigos DPA son **texto**: provincia 2 dígitos, cantón 4, parroquia 6;
- los mapas se dibujan en EPSG:4326;
- las medidas en metros se toman solo dentro de `geoia`, en EPSG:32717.

## Opción de filtro (`opciones_cantones`, `opciones_parroquias`)

| Campo | Tipo | Regla |
|---|---|---|
| `codigo` | texto | 4 o 6 dígitos y empieza con el código del nivel de arriba |
| `nombre` | texto | `nombre_visible` del INEC, con tildes |

Las opciones van ordenadas por `nombre`.

## Selección de filtros (estado de la sesión)

| Clave | Tipo | Regla |
|---|---|---|
| `provincia` | texto (2) | una de las 24 |
| `canton` | texto (4) o None | debe empezar con `provincia`; se borra al cambiar la provincia |
| `parroquia` | texto (6) o None | debe empezar con `canton`; se borra al cambiar el cantón |
| `tipo_delito` | texto o None | uno de los 29 tipos o None ("Todos") |
| `nivel` | texto | "parroquias", "subcircuitos" o "calor" |
| `parroquia_clic` | texto (6) o None | la parroquia elegida al hacer clic; "ver todo" la borra |

## Indicadores (`indicadores`)

| Campo | Tipo | Origen |
|---|---|---|
| `incidentes` | entero | conteo por pertenencia declarada (simulado) |
| `tasa` | número o None | solo por provincia; None si no hay población (simulado / INEC 2017) |
| `puesto` | entero o None | posición de la provincia por tasa (1 = la más alta) |
| `delito_mas_frecuente` | texto o None | tabla de frecuencias de la selección |
| `porcentaje_cajeros_verde` | número | cajeros de abril de 2020 en la provincia (modificados por el autor) |
| `zona` | texto | nombre visible de la selección ("Pichincha", "Quito", "Iñaquito") |
| `origen` | dict | campo → rótulo ("simulado", "INEC 2017", "simulado (modificado por el autor)") |

## Vista guardada (tabla `vistas` en `datos/generados/vistas_tablero.sqlite`)

| Columna | Tipo | Regla |
|---|---|---|
| `nombre` | TEXT, clave primaria | de 1 a 60 caracteres; sin espacios al inicio ni al final |
| `provincia` | TEXT | código de 2 dígitos |
| `canton` | TEXT o NULL | coherente con `provincia` al cargar |
| `parroquia` | TEXT o NULL | coherente con `canton` al cargar |
| `tipo_delito` | TEXT o NULL | |
| `nivel` | TEXT | "parroquias", "subcircuitos" o "calor" |
| `guardada_el` | TEXT | fecha y hora ISO de la última vez que se guardó |

- **Qué guarda**: solo filtros; nunca datos de personas ni claves.
- **Repositorio**: el archivo no se versiona.

## Resultado de revisión (`revisar_pagina`)

| Campo | Tipo | Regla |
|---|---|---|
| `punto` | entero | de 1 a 6 |
| `pregunta` | texto | la de la lista de chequeo |
| `estado` | texto | "✔", "✘" o "pendiente" |
| `explicacion` | texto | qué encontró y cómo corregirlo |
| `lineas` | texto | números de línea afectados ("12, 30"); vacío si no aplica |

`attrs["ruta"]` y `attrs["aprobada"]` (True si los 6 puntos dan ✔) acompañan la tabla.
