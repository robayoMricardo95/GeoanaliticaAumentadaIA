# Datos del curso GeoIA con Python

## Qué viene en el repositorio

| Carpeta | Contenido |
|---|---|
| `publicos/Shape File/` | Límites del INEC (provincias, cantones, parroquias) y subcircuitos de policía |
| `publicos/StopWords/` | Palabras vacías para estandarizar direcciones (módulo 03) |
| `publicos/OSM/` | Vías y lugares de interés de OpenStreetMap, descargados una sola vez (módulo 02) |
| `generados/` | Copias de trabajo que crea `geoia` (no se suben; se regeneran solas) |

## Qué se descarga aparte: `publicos/Data Points/`

Por su peso, esta carpeta no está en el repositorio. Descárguela de Google Drive y póngala en
`datos/publicos/Data Points/`, con ese mismo nombre:

**Enlace:** TODO(ENLACE_DRIVE): el autor agrega aquí el enlace de la carpeta de Google Drive.

| Archivo | Qué es | Origen |
|---|---|---|
| `Delitos ECU.xlsx` | Incidentes (fecha, hora, delito, zona y coordenadas) | Curso anterior, modificado por el autor con un factor de simulación (**simulado**) |
| `Base_Delitos.RData` | Indicadores por provincia; la columna `2017` es la población proyectada por el INEC | Conteos de delitos simulados; población e indicadores del INEC |
| `Data_Sociodemografica.RData` | Encuesta sociodemográfica de hogares | INEC (anonimizada); se usa solo agregada por zona |
| Otros archivos | Bases del curso anterior | Modificadas por el autor con un factor de simulación |

Cuando la carpeta está en su lugar, `python -m geoia.verificar` lo confirma.
