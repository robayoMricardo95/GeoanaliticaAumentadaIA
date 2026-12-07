# Fuentes de datos del curso: de dónde sale cada insumo y cómo volver a generarlo

Este catálogo es su **caja de herramientas**. Para cada fuente dice:
- qué es y de qué página sale;
- con qué script se vuelve a generar y qué produce;
- su licencia;
- cómo usarla para **otra ciudad o zona** del Ecuador.

Todos los scripts tienen ayuda: `python scripts/<script>.py --help`.

> Los datos que ya vienen en el repositorio están listos para clase: **no hace falta
> descargar nada**. Los scripts sirven para actualizarlos o para llevarlos a su propio trabajo.

## 1. Límites oficiales del INEC

| | |
|---|---|
| **Qué** | Provincias, cantones y parroquias (INEC 2012) y subcircuitos de policía (SEMPLADES) |
| **Dónde está** | `datos/publicos/Shape File/` |
| **Origen** | [Geoportal del INEC](https://www.ecuadorencifras.gob.ec/documentos/web-inec/Geografia_Estadistica/Micrositio_geoportal/index.html) |
| **Cómo se usa** | `gi.cargar_limites("parroquias")` · `go.cargar_subcircuitos()` |
| **Clave** | Los códigos DPA son **texto**: provincia 2 dígitos, cantón 4 y parroquia 6 |

## 2. Población del Censo 2022 por sector censal (INEC) · módulo 06

| | |
|---|---|
| **Qué** | Población total de cada sector censal (unas 400 personas por sector), con su polígono |
| **Dónde está** | `datos/publicos/INEC_Censo2022/sectores_170150.gpkg` (Quito urbano: 4 758 sectores, 1 776 364 habitantes) |
| **Página de origen** | [Data – Censo Ecuador](https://www.censoecuador.gob.ec/data-censo-ecuador/): bases 2001, 2010 y 2022 por cantón, manzana y sector, en CSV, SPSS y REDATAM |
| **Archivos que usa el script** | [Base 2022 por sector, CSV](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECT_CSV.zip) (595 MB; tablas Población, Vivienda, Hogar, Mortalidad y Emigración) y la [capa 7 «Sector censal»](https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/MapServer/7) del [servicio de cartografía censal 2022](https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/MapServer) |
| **Para entender las variables** | [Guía de la base CPV 2022](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf) · [Metodología](https://www.censoecuador.gob.ec/wp-content/uploads/2024/12/METODOLOGIA_CPV_2022.pdf) · [Cartografía censal](https://www.censoecuador.gob.ec/wp-content/uploads/2023/09/Metodologia-actualización_cartografica_septiembre.pdf) |
| **Volver a generar** | `python scripts/preparar_censo.py` (≈ 2 min de descarga y 10 s de cálculo) |
| **Otra zona** | `--codigo 0901` (Guayaquil), `--codigo 010150` (Cuenca urbano), `--codigo 17` (toda Pichincha) |
| **Cómo se usa** | `ga6.cargar_poblacion_sectores()` |
| **Otras variables** | Las tablas Hogar y Vivienda traen más información (NBI, materiales, servicios): se suman por sector igual que `TOTPER`. Solo se guardan totales por sector, nunca datos de personas |
| **Alternativas del INEC** | Misma base en [SPSS](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECTOR_SAV.zip) o [REDATAM](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/2022_CPV_SECTOR_REDATAM.zip); nivel de [manzana](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/manzana/BDD_CPV2022_MANLOC_CSV.zip); consulta en línea en [REDATAM](https://redatam.inec.gob.ec/) |

### 2.1 Población del Censo 2022 por parroquia (INEC) · módulo 07

| | |
|---|---|
| **Qué** | Población total de cada parroquia del país (6 dígitos), sin polígonos |
| **Dónde está** | `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv` (1 042 parroquias, 16 938 986 habitantes) |
| **Origen** | La misma base del Censo 2022 por sector de arriba, sumando `TOTPER` por provincia + cantón + parroquia |
| **Volver a generar** | `python scripts/preparar_censo.py --nivel parroquia` (≈ 2 min de descarga y 5 s de cálculo) |
| **Otra zona** | `--nivel parroquia --codigo 09` (solo Guayas) |
| **Cómo se usa** | `ge.cargar_poblacion_parroquias()` · `ge.tasa_por_parroquia()` |
| **Ojo** | Se une por código con los límites del INEC 2012 del curso: 11 parroquias creadas después (89 377 personas) no tienen polígono y se informan como "sin unir" |

### 2.2 Emergencias del ECU 911 por parroquia (datos **reales**) · módulo 07

| | |
|---|---|
| **Qué** | Emergencias coordinadas por el ECU 911 en 2022, contadas por parroquia, servicio (seguridad, tránsito, salud…) y subtipo (robo, violencia intrafamiliar…). Sin datos de personas ni coordenadas |
| **Dónde está** | `datos/publicos/ECU911/emergencias_2022_parroquias.csv` (3 629 882 emergencias, ≈ 5 MB) |
| **Página de origen** | [ECU911_Base de Emergencias](https://www.datosabiertos.gob.ec/dataset/base-de-emergencias), portal de datos abiertos del Ecuador. Archivos mensuales desde julio de 2021, con su diccionario de datos |
| **Licencia** | Creative Commons Atribución (CC-BY): se puede usar citando "ECU 911" |
| **Volver a generar** | `python scripts/descargar_ecu911.py` (≈ 420 MB temporales, ≈ 3 min); lista los meses con la [API del portal](https://www.datosabiertos.gob.ec/api/3/action/package_show?id=00c650e7-42a9-4f3c-9f29-45000091f8b3) |
| **Otro año** | `--anio 2024` |
| **Cómo se usa** | `ge.cargar_emergencias_ecu911()` · `ge.tasa_ecu911("robos")` |
| **Ojo** | Son alertas **atendidas**, contadas donde se generó la alerta: no son delitos denunciados. Dependen de quién llama, de la cobertura y de dónde pasa la gente (el aeropuerto de Tababela, por ejemplo) |

## 2.3 Clima y relieve en puntos · módulo 08

Todo se guarda como **tablas de puntos** (nunca imágenes raster, regla 10), con su `fuente.md` en
la misma carpeta. Los scripts usan un agente de usuario genérico, pausan entre consultas y
reintentan si el servicio pide esperar.

### 2.3.1 Estaciones del INAMHI (datos **reales**)

| | |
|---|---|
| **Qué** | Normal climatológica 1981–2010 por estación: lluvia total anual (mm) y temperatura media anual (°C). Promedio de los años con los 12 meses completos; solo estaciones con al menos 10 de esos años, en Ecuador continental |
| **Dónde está** | `datos/publicos/INAMHI/normal_lluvia_1981_2010.csv` (312 estaciones) y `normal_temperatura_1981_2010.csv` (73) |
| **Página de origen** | INAMHI en el portal de datos abiertos del Ecuador: [Precipitación Total Mensual](https://www.datosabiertos.gob.ec/dataset/precipitacion-total-mensual) (947 estaciones) y [Temperatura Media Mensual](https://www.datosabiertos.gob.ec/dataset/temperatura-media-mensual) (360), de 1960 a 2019 |
| **Licencia** | Creative Commons Atribución (CC-BY): citar "INAMHI" |
| **Volver a generar** | `python scripts/descargar_inamhi.py --variable lluvia` y `--variable temperatura` (segundos) |
| **Otro periodo** | `--desde 1991 --hasta 2019 --minimo-anios 15` |
| **Cómo se usa** | `gg.cargar_estaciones("lluvia")` · `gg.kriging("lluvia")` |
| **Ojo** | El portal llega hasta 2019 y no se actualiza desde 2021: es una normal, no el clima de hoy. El CSV trae la Ñ como "¥"; el script la repara |

### 2.3.2 Altura del terreno en una malla de puntos

| | |
|---|---|
| **Qué** | Altura (m) en 2 483 puntos cada 10 km dentro de Ecuador continental |
| **Dónde está** | `datos/publicos/Elevacion/malla_ecuador_10km.csv` |
| **Página de origen** | SRTM de 90 m (NASA, dominio público) vía [OpenTopoData](https://www.opentopodata.org/datasets/srtm/); alternativa: Copernicus DEM vía [Open-Meteo](https://open-meteo.com/en/docs/elevation-api) |
| **Volver a generar** | `python scripts/descargar_elevacion.py` (≈ 45 s) |
| **Otra zona** | `--zona 1701 --paso 1` (Quito cada 1 km); `--puntos mis_puntos.csv` para puntos propios; `--servicio open-meteo` |
| **Cómo se usa** | `gg.cargar_malla()` · `gg.regresion_kriging()` |
| **Ojo** | OpenTopoData permite 1 000 consultas de 100 puntos por día |

### 2.3.3 NASA POWER: lluvia de un **modelo** global en las estaciones

| | |
|---|---|
| **Qué** | Climatología 1981–2010 de la lluvia corregida (`PRECTOTCORR`, reanálisis MERRA-2, celdas de unos 50 km) en cada estación de lluvia del INAMHI |
| **Dónde está** | `datos/publicos/NASA_POWER/lluvia_estaciones_1981_2010.csv` |
| **Página de origen** | [API de climatología de NASA POWER](https://power.larc.nasa.gov/docs/services/api/temporal/climatology/), sin clave |
| **Volver a generar** | `python scripts/descargar_nasa_power.py` (≈ 4 min, una consulta por estación) |
| **Otros puntos u otra variable** | `--estaciones mis_puntos.csv --parametro T2M` |
| **Cómo se usa** | `gg.comparar_modelo_global()` |
| **Ojo** | Es un modelo, no una medición: se rotula "modelo". ERA5 (Open-Meteo) se descartó porque 30 años diarios por estación agotan la cuota del servicio |

### 2.3.4 CHIRPS: lluvia **satelital** en las estaciones de Quito

| | |
|---|---|
| **Qué** | Lluvia media anual 1981–2010 de CHIRPS 2.0 (satélite infrarrojo corregido con estaciones, celdas de 0,05°, unos 5 km) en las 41 estaciones del cantón Quito y 15 km alrededor |
| **Dónde está** | `datos/publicos/CHIRPS/lluvia_estaciones_1701_1981_2010.csv` |
| **Página de origen** | [CHIRPS](https://www.chc.ucsb.edu/data/chirps) (Climate Hazards Center, UC Santa Bárbara; dominio público), consultado con la API de [ClimateSERV](https://climateserv.servirglobal.net/) (NASA SERVIR), sin clave |
| **Volver a generar** | `python scripts/descargar_chirps.py` (≈ 20 min: tramos de 10 años por estación) |
| **Otra zona** | `--zona 0101 --margen-km 10` (Cuenca) |
| **Cómo se usa** | `gg.comparar_quito()` |
| **Ojo** | La API no acepta más de unos 10 años por consulta. No hace falta Google Earth Engine |

## 2.4 Ventas de licor por tienda de Iowa (datos **reales**, EE. UU.) · módulo 09

| | |
|---|---|
| **Qué** | Compras de licor de las tiendas con licencia al estado de Iowa (el mayorista), sumadas por tienda en 2025: ventas en dólares, litros y líneas de factura. 2 243 tiendas en 99 condados, 520,7 millones de dólares, a partir de 3 044 689 líneas. Sin datos de personas |
| **Dónde está** | `datos/publicos/Iowa/ventas_tiendas_2025.csv` (con latitud y longitud) y `poblacion_condados.csv` |
| **Página de origen** | Iowa Department of Revenue, Alcoholic Beverages Division, "Iowa Liquor Sales, 2025", [Iowa Data Hub](https://data.iowa.gov/catalog/dataset/1262) |
| **Licencia** | Creative Commons Atribución 4.0 (CC BY 4.0). Población: U.S. Census Bureau ([co-est2024-alldata.csv](https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv)), dominio público. Ubicaciones: © colaboradores de OpenStreetMap (ODbL) |
| **Volver a generar** | `python scripts/descargar_iowa.py` (≈ 1 min de descarga de unos 650 MB a una carpeta temporal + ≈ 1 h de geocodificación con Nominatim, reanudable) |
| **Otro año** | `--anio 2026` (o `--id` con el número del conjunto en el catálogo) |
| **Cómo se usa** | `gm.tabla_tiendas()` · `gm.competencia_tiendas()` · `gm.explicar_tienda("2633")` |
| **Ojo** | Desde 2025 el formato no trae coordenadas: se geocodifica la dirección y, si falla, el código postal. Constitución v4.6.0: datos abiertos oficiales de establecimientos de otro país |

## 3. OpenStreetMap

| | |
|---|---|
| **Qué** | Lugares (colegios, hospitales, UPC), vías para dibujar (módulo 02) y **redes de calles** para rutas e isócronas (módulo 06) |
| **Dónde está** | `datos/publicos/OSM/` (`*.gpkg`, `red_a_pie/` y `red_auto/`) |
| **Origen y licencia** | © colaboradores de OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright), mediante [osmnx](https://osmnx.readthedocs.io/en/stable/user-reference.html) |
| **Volver a generar** | Lugares y vías: `python scripts/descargar_osm.py` (≈ 7 min) · Redes: `python scripts/descargar_redes.py` (≈ 4 min) |
| **Otra zona** | `python scripts/descargar_redes.py --parroquia 090150` o `--canton 0101`; también `--modos bicicleta` |
| **Cómo se usa** | `go.cargar_osm("upc")` · `ga6.cargar_red("a_pie")` |

## 4. Nominatim (geocodificación de OpenStreetMap) · módulo 03

| | |
|---|---|
| **Qué** | Resultados guardados de la demo de geocodificación |
| **Dónde está** | `datos/publicos/Nominatim/demo_nominatim.csv` |
| **Reglas del servicio** | Máximo una consulta por segundo, nombre de cliente propio y nada de cargas masivas |
| **Volver a generar** | `python scripts/demo_nominatim.py` |
| **Cómo se usa** | `gt.geocodificar_nominatim(...)` |

## 5. Bases del curso anterior (Data Points) · módulos 02 y 03

| | |
|---|---|
| **Qué** | Incidentes (simulados), cajeros (modificados por el autor), población 2017 e indicadores del INEC, encuesta sociodemográfica |
| **Dónde está** | `datos/publicos/Data Points/`: se descarga de la [carpeta de Google Drive](https://drive.google.com/drive/folders/12sQCvPpMNFaI-VunedWx3f-ISzczlud8?usp=sharing) (ver `datos/LEEME.md`) |
| **Cómo se usa** | `go.cargar_incidentes()` · `gt.cargar_cajeros()` |

## 6. Palabras vacías · módulo 03

| | |
|---|---|
| **Qué** | Lista de palabras que no ayudan a ubicar una dirección |
| **Dónde está** | `datos/publicos/StopWords/CustomStopWords.xlsx` |
| **Origen** | [stopwords-iso](https://github.com/stopwords-iso/stopwords-es) y [countwordsfree](https://countwordsfree.com/stopwords/spanish) |

## 7. Servicios opcionales con clave propia (regla 8.2)

| Servicio | Para qué | Clave en `.env` | Condiciones |
|---|---|---|---|
| Claude (Anthropic) | El agente (módulo 05) | `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR`, `MODELO_ESPECIALISTA` | De pago por uso |
| Google Maps: geocodificación | Respaldo del catálogo (módulo 03) | `GOOGLE_MAPS_API_KEY` | No se guarda ni se dibuja sobre OpenStreetMap |
| Google Maps: Routes API | Ruta con tráfico (módulo 06) · [documentación](https://developers.google.com/maps/documentation/routes/compute_route_directions) · [costos](https://developers.google.com/maps/documentation/routes/usage-and-billing) · [términos](https://cloud.google.com/maps-platform/terms) | `GOOGLE_MAPS_API_KEY` | Igual que arriba |
| LangSmith | Trazas del agente | `LANGSMITH_*` (ver `app/GUIA_LANGSMITH.md`) | Opcional |

## Qué se genera solo (no se sube)

`datos/generados/`: cachés de trabajo (incidentes reparados, cajeros validados,
memoria del agente). Se pueden borrar: `geoia` los vuelve a crear.
