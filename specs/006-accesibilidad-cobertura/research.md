# Investigación (Fase 0): Módulo 06 · Accesibilidad y cobertura

Fecha: 2026-12-05. Medido en Windows 11 con Python 3.14.7, osmnx 2.1.1, networkx 3.7,
shapely 2.2.0 y pyarrow 26.0.1. Las descargas de prueba se hicieron en una carpeta temporal; en
el curso las hace el autor una sola vez con un script.

## R1. Población: Censo 2022 del INEC por sector censal (✔ viable)

### Fuentes y enlaces revisados

**1. Página de origen de las bases del censo**: [Data – Censo Ecuador](https://www.censoecuador.gob.ec/data-censo-ecuador/).
Ofrece las bases de los censos 2001, 2010 y 2022 en tres niveles (cantón, manzana/localidad y
sector) y tres formatos (CSV, SPSS y REDATAM). Subpáginas y archivos revisados:

| Enlace | Qué es | Uso |
|---|---|---|
| [BDD_CPV2022_SECT_CSV.zip](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECT_CSV.zip) | Base 2022 a nivel de sector, CSV separado por `;`. 595 MB comprimido; trae 5 tablas: Población (4 386 MB), Vivienda (653 MB), Hogar (783 MB), Mortalidad y Emigración | **Se usa** la tabla Vivienda (`TOTPER`) |
| [BDD_CPV2022_SECTOR_SAV.zip](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECTOR_SAV.zip) · [2022_CPV_SECTOR_REDATAM.zip](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/2022_CPV_SECTOR_REDATAM.zip) | La misma base en SPSS y REDATAM | No (CSV es más simple) |
| [BDD_CPV2022_MANLOC_CSV.zip](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/manzana/BDD_CPV2022_MANLOC_CSV.zip) | Base a nivel de manzana/localidad, 597 MB | No: el sector basta para la cobertura |
| [BDD_CPV2022_CANT_CSV.zip](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/cantonal/BDD_CPV2022_CANT_CSV.zip) | Base a nivel cantonal | No |
| [CapaSectores.zip](https://www.ecuadorencifras.gob.ec/documentos/web-inec/capa/CapaSectores.zip) | Capa nacional de sectores (shapefile), 423 MB | No: se usa el servicio de mapas (abajo), que entrega solo Quito |
| [Guía de la base CPV 2022](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf) | Describe las variables. `I01` a `I05` son los códigos de provincia, cantón, parroquia, zona y sector, que coinciden con la cartografía 2022 | Referencia |
| [Metodología del CPV 2022](https://www.censoecuador.gob.ec/wp-content/uploads/2024/12/METODOLOGIA_CPV_2022.pdf) · [Metodología de actualización cartográfica](https://www.censoecuador.gob.ec/wp-content/uploads/2023/09/Metodologia-actualización_cartografica_septiembre.pdf) · [Reporte técnico](https://www.censoecuador.gob.ec/wp-content/uploads/2026/11/CPV_2022_REPORTE_TECNICO.pdf) | Documentos de método | Referencia para la presentación |
| [REDATAM INEC](https://redatam.inec.gob.ec/) | Consulta en línea de la base | No |
| `DICCIONARIO_BDD_SECTOR.xlsx` | Diccionario por sector | **Enlace roto (404)**; se usa la guía |

**2. Página de origen de la cartografía**: [Información geográfica – Censo Ecuador](https://www.censoecuador.gob.ec/informacion-geografica/).
Enlaza al geoportal y a las metodologías. Su subpágina "Data y resultados" responde 404.

**3. Geoportal del INEC**: [Micrositio del geoportal](https://www.ecuadorencifras.gob.ec/documentos/web-inec/Geografia_Estadistica/Micrositio_geoportal/index.html).
Lleva a la [cartografía digital (SBI)](https://aplicaciones3.ecuadorencifras.gob.ec/sbi-war/paginas/cartografia.xhtml)
y a la cartografía histórica (1974), que no se usan.

**4. Servicio de mapas de la cartografía censal 2022**:
[Cartografia_Censal_WMS_2022/MapServer](https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/MapServer)
(ArcGIS REST, EPSG:3857).
- **Capas**: 0 a 11 (límites provincial, cantonal, parroquial y zonal; sectores amanzanado y
  disperso; manzanas; **7 · Sector censal**; localidades; edificios).
- **[Capa 7 · Sector censal](https://idgn.ecuadorencifras.gob.ec/server/rest/services/Cartografia_Censal_WMS_2022/MapServer/7)**:
  - campo `sec`, código de 12 dígitos: provincia 2, cantón 2, parroquia 2, zona 3 y sector 3;
  - máximo 2 000 registros por consulta;
  - entrega GeoJSON con `outSR=4326`.

### Resultado medido

| Qué | Valor |
|---|---|
| Sectores de Quito urbano (`sec LIKE '170150%'`) | 4 758 polígonos, todos válidos; 3 consultas; 2 s |
| Área | 364 km² |
| Población por sector | Suma de `TOTPER` de la tabla Vivienda: **1 776 364 habitantes en 4 763 sectores**, en 11 s |
| Validación | Coincide **exactamente, sector por sector**, con el conteo de personas de la tabla Población (4,4 GB, 17 s) |
| Cruce polígonos × población | 4 756 sectores cruzan. 7 sectores con 375 personas (0,02 %) no tienen polígono; 2 polígonos no tienen población |

### Decisión

- **Script**: `scripts/preparar_censo.py` (reutilizable: `--codigo` para otra zona).
  1. Descarga la base por sector a una carpeta temporal (no se guarda).
  2. Suma `TOTPER` por sector de Quito urbano.
  3. Descarga los polígonos de la capa 7.
  4. Guarda solo el resultado en `datos/publicos/INEC_Censo2022/sectores_170150.gpkg`
     (≈ 1,6 MB) con `codigo_sector` (texto, 12 dígitos), `poblacion` y `origen = "INEC, Censo
     2022"`, más su `fuente.md`.
- **Repositorio**: se versiona; es pequeño, público y agregado (regla 8).
- **Sectores sin polígono**: se informan en `fuente.md`. Su población (375) se cuenta en el
  total y aparece como "sin ubicar".
- **Respaldo simulado**: ya no hace falta, pero `cargar_poblacion_sectores` da un error claro si
  falta el archivo.

## R2. Redes viales de OpenStreetMap (✔ viable, formato compacto)

### Fuentes

- [osmnx, referencia](https://osmnx.readthedocs.io/en/stable/user-reference.html) (2.1.1):
  - `graph_from_polygon`;
  - `routing.add_edge_speeds` y `routing.add_edge_travel_times`;
  - `distance.nearest_nodes`, que con el grafo sin proyectar usa scikit-learn (ya en la lista);
  - `routing.shortest_path`.

  Las funciones de rutas pasaron a `ox.routing` en la versión 2.0, como anticipaba el insumo.
- Boeing, G. (2017). *OSMnx: New methods for acquiring, constructing, analyzing, and visualizing
  complex street networks*. [DOI 10.1016/j.compenvurbsys.2017.05.004](https://doi.org/10.1016/j.compenvurbsys.2017.05.004).
- Datos: © colaboradores de OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright).

### Medido (parroquia 170150 completa)

| Red | Nodos | Aristas | Descarga | `.graphml` | Carga `.graphml` |
|---|---|---|---|---|---|
| A pie (`walk`) | 68 289 | 193 802 | 126 s | 83,4 MB | 5,8 s |
| En auto (`drive`) | 30 385 | 76 093 | 124 s | 33,8 MB | 7,4 s |

- **Problema**: `.graphml` es muy pesado para GitHub (advierte desde 50 MB y rechaza más de
  100 MB).
- **Decisión**: guardar nodos y aristas como **GeoParquet comprimido (zstd)**.
  - Columnas de aristas: `u`, `v`, `key`, `length`, `highway` y geometría; de nodos: `x`, `y`.
  - Medido para la red a pie: **11,2 MB**; la red en auto pesa menos de la mitad.
  - El grafo se rearma con `ox.graph_from_gdfs` en ≈ 11 s y queda en caché.
  - Se versiona en `datos/publicos/OSM/red_a_pie/` y `red_auto/`, junto a las capas del
    módulo 02.
- **Librería**: `pyarrow` (26.0.1) ya está instalada como dependencia, pero hay que **fijarla**
  en `requirements.txt` y justificarla (regla 14). Es la que permite leer y escribir parquet.
- **Velocidades**:
  - a pie: `length / 75` minutos (4,5 km/h);
  - en auto: `add_edge_speeds` (por tipo de vía, con valores de OSM o promedios) y
    `add_edge_travel_times`.

  Se advierte que no hay tráfico.
- **Script**: se crea `scripts/descargar_redes.py` (reutilizable: `--parroquia`, `--canton`, `--modos`). El autor lo ejecuta una
  vez (≈ 4 min).

## R3. Rutas

- **Cálculo**:
  1. esquinas más cercanas a cada punto (`nearest_nodes`), con la distancia en metros de cada
     punto a su esquina;
  2. `nx.shortest_path` (Dijkstra), con `weight="length"` (la más corta) o `"minutos"` (la más
     rápida);
  3. la ruta como línea con `ox.routing.route_to_gdf`.
- **Medido**: 0,19 s por ruta con la red en memoria.
- **Línea recta**: distancia en EPSG:32717 entre los dos puntos.
- **Sin camino**: `NetworkXNoPath` → mensaje claro. Un punto a más de 500 m de toda esquina →
  aviso.
- **Puntos fuera de la zona**: se comprueba que estén dentro del polígono de la parroquia
  170150.

## R4. Isócronas

- **Desde un punto**: `nx.single_source_dijkstra_path_length(cutoff=minutos)`. Medido: 0,01 s
  para 15 minutos a pie (1 029 nodos).
- **Polígono**, tres métodos:

  | Método | Cómo | Uso |
  |---|---|---|
  | `concava` (por defecto) | `shapely.concave_hull(nodos, ratio=0.3)` | Por defecto |
  | `convexa` | `convex_hull` | Para mostrar que exagera |
  | `calles` | Buffer de 40 m alrededor de las aristas alcanzadas, en EPSG:32717 | El más fiel; es el que usa la cobertura |

- **Anillos**: se calculan los nodos una vez con el mayor tiempo y se filtran por cada tiempo
  menor, así los anillos quedan anidados por construcción.
- **Buffer equivalente**: radio = velocidad × minutos (a pie, 75 m/min; en auto, la mediana de
  velocidad de la red). Se informa el área "prometida" por el círculo y que no se alcanza.

## R5. Cobertura y zonas desatendidas

- **Varios orígenes a la vez**: `nx.multi_source_dijkstra_path_length` desde las esquinas de
  todos los puntos del servicio. Medido: 0,6 s para 182 UPC a 15 minutos a pie (55 680 nodos
  alcanzados).
- **Polígono de cobertura**: buffer de 60 m (a pie) alrededor de las aristas alcanzadas.
  - Medido: 58 s con la unión de buffers uno por uno.
  - Al implementar se prueba el buffer de una sola `MultiLineString`, que debería ser varias
    veces más rápido.
  - Meta: menos de 2 minutos (regla 16).
- **Reparto de población**: fracción del área de cada sector dentro de la cobertura, en
  EPSG:32717 (14 s). Población cubierta = Σ población × fracción. Se dice el supuesto.
- **Resultado medido** (UPC, 15 min a pie): **77,2 %** (1 371 823 de 1 775 989 personas en
  sectores con polígono).
- **Zonas desatendidas**: sectores ordenados por población sin cobertura. Para el coroplético,
  agregadas por **zona censal** (`codigo_sector[:9]`), con un dato curioso: 4 758 sectores son
  demasiado chicos para un mapa legible.
- **Caché**: los resultados por (servicio, modo, minutos) se guardan en
  `datos/generados/cobertura/` (fuera de git). El tablero y el agente responden en segundos
  después de la primera vez; con `gi.solo_lectura()`, se calcula sin guardar.
- **Ajuste en la implementación (5 dic)**: unir los buffers de las calles alcanzadas tardaba
  más de un minuto (y más de 10 minutos con un solo `MultiLineString`). Se cambió por una
  **rejilla de puntos cada 50 m** dentro de los sectores (más un punto interior por sector):
  un punto está cubierto si queda a menos de 60 m de una calle alcanzada (`STRtree.query` con
  `dwithin`). La fracción de cada sector es la de sus puntos cubiertos, y el polígono se arma
  uniendo celdas que no se superponen (`coverage_union_all`). Resultado: **77,1 %** (frente a
  77,2 %) en **≈ 4 s**. Con ese tiempo ya no hace falta caché en disco: queda en la memoria
  del proceso (`functools.lru_cache`) y no escribe archivos (así cumple la regla 21.1 sin casos
  especiales).

## R6. Google Routes (opcional, regla 8.2)

- **API**: [Routes API – computeRoutes](https://developers.google.com/maps/documentation/routes/compute_route_directions)
  con `routingPreference: TRAFFIC_AWARE`. Se llama con `urllib` de la biblioteca estándar, sin
  librería nueva.
- **Costos y términos**: [uso y facturación](https://developers.google.com/maps/documentation/routes/usage-and-billing)
  y [términos de Google Maps Platform](https://cloud.google.com/maps-platform/terms).
- **Uso**: `comparar_con_google(origen, destino)` devuelve una tabla con los minutos y metros de
  OpenStreetMap (sin tráfico) y de Google (con tráfico). La ruta de Google no se dibuja ni se
  guarda.
  - Sin clave: "opcional: sin clave".
  - Pruebas: respuesta simulada, sin red.

## R7. Agente

- **Especialista nuevo**: "accesibilidad", con 4 herramientas de solo lectura.

  | Herramienta | Parámetros | Devuelve |
  |---|---|---|
  | `ruta_mas_corta` | origen y destino (texto: dirección del catálogo o "lat, lon"); modo (`a_pie`/`auto`); criterio (`distancia`/`tiempo`) | resumen y mapa |
  | `isocrona` | punto (texto); minutos (1–60); modo | resumen y mapa |
  | `poblacion_cubierta` | servicio (`upc`/`hospitales`/`colegios`); minutos; modo | texto con cifras y fuente |
  | `zonas_desatendidas` | servicio; minutos; modo; cantidad | tabla y mapa |

- **Registro**: se agrega la entrada en `ESPECIALISTAS`; el coordinador no cambia (módulo 05).
- **Ubicar el punto**: "lat, lon" se interpreta directamente. Un texto se busca en el catálogo
  de direcciones del módulo 03 o entre los lugares de OSM por nombre (hospitales, UPC,
  colegios).
- **Evaluación**: 4 preguntas nuevas en `preguntas.json`, con `"modulo": "06"`.
- **Total**: `HERRAMIENTAS` pasa a 15. "Datos y mapas" conserva sus 11 y "accesibilidad" tiene 4.

## R8. Cuaderno, tablero y presentación

- **Cuaderno**: `scripts/construir_cuaderno_06.py`, con la convención vigente.

  | § | Contenido |
  |---|---|
  | 0 | Librerías |
  | 1 | La red |
  | 2 | Rutas, con Google opcional |
  | 3 | Isócronas |
  | 4 | Cobertura |
  | 5 | Zonas desatendidas |
  | 6 | Desde el agente |
  | 7 | 🧩 Taller "¿Dónde pondría la próxima UPC?" |

  El taller pide un punto, y `revisar_propuesta` mide cuánta población nueva cubriría: ✔ si
  supera un umbral, ✘ si no. El cuaderno de soluciones propone un buen punto.
- **Página**: `app/pages/06_accesibilidad.py`, en la sección Análisis.
- **Presentación**: `presentaciones/06_accesibilidad/`, con el estilo común. Lleva la línea de
  igual distancia de John Snow, el buffer frente a la isócrona, y lo que queda fuera de alcance
  (el problema del viajante).
