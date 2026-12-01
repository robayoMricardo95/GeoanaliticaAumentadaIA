# Contrato: funciones públicas de `geoia/tablero.py`

Se importa como `from geoia import tablero as gb`.

**Reglas comunes**:
- docstring en español;
- errores con `ErrorGeoIA`;
- prueba en `tests/test_tablero_funciones.py`;
- reutiliza `gi`, `go` y `gt` importándolos, sin duplicar cálculos (reglas 5 y 29).

## Filtros e indicadores

| Firma | Comportamiento |
|---|---|
| `opciones_cantones(provincia) -> DataFrame` | Columnas `codigo` y `nombre` de los cantones de la provincia (nombre o código) |
| `opciones_parroquias(canton) -> DataFrame` | Parroquias del cantón (código de 4 dígitos) |
| `indicadores(provincia, canton=None, parroquia=None, tipo_delito=None) -> dict` | Ver el [modelo de datos](../data-model.md). Las cifras son idénticas a las de los módulos 02 y 03 |
| `frecuencias_seleccion(provincia, canton=None, parroquia=None, cantidad=10) -> DataFrame` | Tabla de tipos de delito de la selección |

## Mapa y clic

| Firma | Comportamiento |
|---|---|
| `mapa_tablero(provincia, canton=None, tipo_delito=None, nivel="parroquias") -> folium.Map` | Coroplético de parroquias o de subcircuitos, o mapa de calor, acercado a la selección. Usa `go.mapa_coropletico` y `go.mapa_de_calor` |
| `parroquia_desde_clic(respuesta: dict \| None) -> str \| None` | Lee `last_active_drawing.properties.codigo_parroquia`; None si no hay clic válido |

## Vistas guardadas (SQLite)

| Firma | Comportamiento |
|---|---|
| `RUTA_VISTAS` | `datos/generados/vistas_tablero.sqlite` |
| `guardar_vista(nombre, filtros: dict, ruta=None) -> bool` | Crea la tabla si falta. Devuelve True si actualizó una vista existente. Nombre de 1 a 60 caracteres |
| `listar_vistas(ruta=None) -> DataFrame` | Todas, de la más reciente a la más antigua |
| `cargar_vista(nombre, ruta=None) -> dict` | Valida la coherencia provincia → cantón → parroquia. Si falta o es incoherente, `ErrorGeoIA` |

## Revisión de páginas (lista de chequeo)

| Firma | Comportamiento |
|---|---|
| `LISTA_DE_CHEQUEO` | Tupla de las 6 preguntas |
| `revisar_pagina(ruta, provincia_prueba="Azuay", ejecutar=True) -> DataFrame` | 6 filas ✔/✘/pendiente (research R6). Con `ejecutar=False` omite el punto 6 (queda "pendiente") |
| `mostrar_revision(ruta, ...) -> bool \| None` | Imprime la revisión. True si los 6 puntos dan ✔, False si alguno da ✘, None si el archivo no existe (taller pendiente) |

## Sin herramientas nuevas del agente

El módulo 04 no agrega herramientas: `HERRAMIENTAS` sigue con 11 (pensum; desvío explícito de
la regla 2, que se registra en `CAMBIOS.md`). Ninguna herramienta importa las funciones de
vistas (FR-029).
