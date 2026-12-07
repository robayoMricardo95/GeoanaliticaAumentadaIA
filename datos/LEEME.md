# Datos del curso GeoIA con Python

> **¿De dónde sale cada dato y cómo volver a generarlo (o llevarlo a otra ciudad)?** Vea
> [FUENTES.md](FUENTES.md).

## Qué viene en el repositorio

| Carpeta | Contenido |
|---|---|
| `publicos/Shape File/` | Límites del INEC (provincias, cantones, parroquias) y subcircuitos de policía |
| `publicos/StopWords/` | Palabras vacías para estandarizar direcciones (módulo 03) |
| `publicos/OSM/` | Vías, lugares de interés (módulo 02) y redes de calles a pie y en auto (módulo 06) de OpenStreetMap |
| `publicos/ECU911/` | Emergencias **reales** del ECU 911 por parroquia (2022, datos abiertos CC-BY; módulo 07) |
| `publicos/INEC_Censo2022/` | Población del Censo 2022 por sector censal de Quito urbano (módulo 06) y por parroquia de todo el país (módulo 07) |
| `publicos/INAMHI/` | Normales climatológicas 1981–2010 (lluvia y temperatura) de las estaciones **reales** del INAMHI (datos abiertos CC-BY; módulo 08) |
| `publicos/Elevacion/` | Altura del terreno (SRTM) en una malla de puntos cada 10 km de Ecuador continental (módulo 08) |
| `publicos/NASA_POWER/` | Lluvia de un **modelo** global (NASA POWER) en las estaciones del INAMHI (módulo 08) |
| `publicos/CHIRPS/` | Lluvia **satelital** (CHIRPS) en las estaciones de Quito (módulo 08) |
| `publicos/Iowa/` | Ventas **reales** de licor por tienda de Iowa, EE. UU. (2025, datos abiertos CC BY 4.0), ubicadas con Nominatim, y población por condado (módulo 09) |
| `publicos/Nominatim/` | Resultados guardados de la demo de geocodificación (módulo 03) |
| `generados/` | Copias de trabajo que crea `geoia` (no se suben; se regeneran solas) |

## Qué se descarga aparte: `publicos/Data Points/`

Por su peso, esta carpeta no está en el repositorio. Descárguela de Google Drive y póngala en
`datos/publicos/Data Points/`, con ese mismo nombre:

**Enlace:** [carpeta Data Points en Google Drive](https://drive.google.com/drive/folders/12sQCvPpMNFaI-VunedWx3f-ISzczlud8?usp=sharing)

| Archivo | Qué es | Origen |
|---|---|---|
| `Delitos ECU.xlsx` | Incidentes (fecha, hora, delito, zona y coordenadas) | Curso anterior, modificado por el autor con un factor de simulación (**simulado**) |
| `Base_Delitos.RData` | Indicadores por provincia; la columna `2017` es la población proyectada por el INEC | Conteos de delitos simulados; población e indicadores del INEC |
| `Data_Sociodemografica.RData` | Encuesta sociodemográfica de hogares | INEC (anonimizada); se usa solo agregada por zona |
| Otros archivos | Bases del curso anterior | Modificadas por el autor con un factor de simulación |

Cuando la carpeta está en su lugar, `python -m geoia.verificar` lo confirma.
