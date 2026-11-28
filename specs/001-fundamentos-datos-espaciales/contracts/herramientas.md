# Contrato: herramientas del agente (`geoia/tools.py`)

Las herramientas se registran en `HERRAMIENTAS: list[BaseTool]`. Reglas comunes:
- cada una envuelve funciones de `geoia.introduccion` (regla 6);
- valida con pydantic y, si la entrada no es válida, devuelve un mensaje en español con los
  valores permitidos, sin lanzar excepciones hacia el agente (reglas 19 y 27);
- no necesita clave de IA;
- toda respuesta con delitos dice "simulado".

Preguntas de ejemplo del guion que deben poder responderse en el módulo 04:
- "muéstrame los delitos simulados de una provincia";
- "¿qué parroquia tiene la tasa más alta?".

## `listar_provincias`

- **Descripción**: "Muestra las 24 provincias del Ecuador con su código de dos dígitos."
- **Parámetros**: ninguno.
- **Respuesta**: una línea por provincia ("01 · Azuay"…).

## `mostrar_mapa_provincia`

- **Descripción**: "Dibuja el mapa de una provincia con sus cantones coloreados por número de
  delitos simulados o por tasa por 100 000 habitantes."
- **Parámetros**:
  - `provincia`: `str` (nombre con o sin tildes, o código), validado contra las 24 provincias. Se
    usa `str` en vez de `Literal` para aceptar las tres formas; si no existe, el mensaje lista las
    24;
  - `color_por`: `Literal["conteo","tasa"]`, por defecto "tasa";
  - `con_delitos`: `bool`, por defecto `True`.
- **Formato**: `content_and_artifact`.
  - **Contenido**: (cifras de ejemplo) "Mapa de Pichincha (simulado): 8 cantones, 2 310 delitos simulados, tasa
    provincial 72,4 por 100 000. Sistema EPSG:4326."
  - **Artefacto**: `folium.Map`.

## `describir_capa`

- **Descripción**: "Indica el tipo de geometría, cuántos elementos tiene, su sistema de
  coordenadas y de dónde vienen los datos."
- **Parámetros**: `capa`, con `Literal["provincias","cantones","parroquias","delitos_simulados",
  "poblacion_simulada","cafeterias_simuladas","estaciones_lluvia_simuladas","meuse"]`.

## `tabla_frecuencias`

- **Descripción**: "Cuenta cuántas veces aparece cada valor de una variable y su porcentaje."
- **Parámetros**:
  - `capa`: la misma lista que en `describir_capa`;
  - `variable`: `str`;
  - `provincia`: `str | None`, para filtrar.
- **Respuesta**: la tabla en Markdown. Si la variable no existe, lista las disponibles.

## `zonas_con_mayor_tasa`

- **Descripción**: "Ordena las provincias, cantones o parroquias por tasa de delitos simulados
  por cada 100 000 habitantes."
- **Parámetros**:
  - `nivel`: `Literal["provincias","cantones","parroquias"]`, por defecto "parroquias";
  - `provincia`: `str | None`;
  - `cantidad`: `int`, entre 1 y 20, por defecto 5.
- **Respuesta**: una tabla con zona, delitos, población simulada, tasa y aviso, y la frase "Las
  tasas permiten comparar zonas de distinto tamaño".

## Pruebas (`tests/test_tools.py`)

- `HERRAMIENTAS` contiene exactamente estos 5 nombres, con descripción y parámetros tipados.
- Cada herramienta responde bien a una entrada válida.
- Cada herramienta da un mensaje con los valores permitidos ante entradas inválidas ("Atlantis",
  variable "color", cantidad 0).
