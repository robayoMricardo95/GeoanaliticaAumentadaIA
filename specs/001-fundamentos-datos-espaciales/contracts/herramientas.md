# Contrato: herramientas del agente (`geoia/tools.py`)

> Actualizado el 2026-11-28 por el cambio de alcance: el módulo 01 trae herramientas de
> **lectura y chequeo de capas**. `zonas_con_mayor_tasa` pasa al módulo 02.

Las herramientas se registran en `HERRAMIENTAS: list[BaseTool]`. Reglas comunes:
- cada una envuelve funciones de `geoia.introduccion` (regla 6);
- funciona dentro de `gi.solo_lectura()`, así que nunca crea ni modifica archivos de `datos/`
  (regla 21.1);
- valida con pydantic y, si la entrada no es válida, responde con un mensaje en español y los
  valores permitidos;
- no necesita clave de IA.

Las preguntas de ejemplo están en `tests/evaluacion_agente/preguntas.json` (regla 18.1).

## `listar_provincias`

- **Descripción**: "Muestra las 24 provincias del Ecuador con su código de dos dígitos."
- **Parámetros**: ninguno.

## `mostrar_mapa_provincia`

- **Descripción**: "Dibuja el mapa de una provincia del Ecuador con sus cantones o parroquias
  (INEC)."
- **Parámetros**:
  - `provincia: str`: nombre con o sin tildes, o código; se valida contra las 24 provincias;
  - `nivel: Literal["cantones", "parroquias"] = "cantones"`.
- **Formato**: `content_and_artifact` (regla 19.1).
  - **Contenido**: provincia, número de zonas y área en km² (EPSG:32717).
  - **Artefacto**: `folium.Map` de `gi.mapa_limites_provincia`.

## `describir_capa`

- **Descripción**: lee una capa y dice qué tiene y si está lista para usarse.
- **Parámetros**: `capa: Literal["provincias", "cantones", "parroquias", "cafeterias_simuladas"]`.
- **Respuesta**: une `gi.describir_capa` y `gi.chequear_capa`. Incluye tipo de geometría,
  elementos, sistema, origen, código único y los problemas encontrados.

## `tabla_frecuencias`

- **Descripción**: "Cuenta cuántas veces aparece cada valor de una variable y su porcentaje."
- **Parámetros**:
  - `capa`: la misma lista que en `describir_capa`;
  - `variable: str`;
  - `provincia: str | None`.
- **Ejemplo**: cuántas parroquias tiene cada cantón de Loja.

## Pruebas

- `tests/test_tools.py`:
  - nombres y esquemas de las herramientas;
  - respuestas válidas;
  - mensajes ante entradas inválidas;
  - que no se escriba ningún archivo.
- `tests/evaluacion_agente/`: conjunto de evaluación con una pregunta por herramienta.
