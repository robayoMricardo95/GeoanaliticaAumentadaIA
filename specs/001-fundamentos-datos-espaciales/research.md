# Investigación (Fase 0): Módulo 01 · Fundamentos de datos espaciales

Fecha: 2026-11-03. Todas las pruebas se hicieron en Windows 11 con CPython 3.14.7.

## R1. ¿Instalan todas las librerías del curso en Windows con Python 3.14?

- **Decisión**: sí. Se fijan estas versiones en `requirements.txt` (resueltas juntas con
  `pip install --dry-run --only-binary=:all:`, es decir, solo instaladores ya compilados, sin
  compilar nada en la máquina del participante):

  | Librería | Versión | Librería | Versión |
  |---|---|---|---|
  | geopandas | 1.2.0 | scikit-learn | 1.9.1 |
  | shapely | 2.2.0 | xgboost | 3.4.1 |
  | pyproj | 3.8.0 | optuna | 5.0.0 |
  | pyogrio | 0.13.0 | shap | 0.54.1 |
  | geodatasets | 2026.11.0 | torch | 2.15.0 |
  | matplotlib | 3.11.2 | torch_geometric | 2.8.1 |
  | mapclassify | 2.11.0 | langchain | 1.4.8 |
  | folium | 0.20.0 | langgraph | 1.2.19 |
  | streamlit | 1.66.1 | langchain-anthropic | 1.7.9 |
  | streamlit-folium | 0.27.4 | langchain-openai | 1.7.3 |
  | osmnx | 2.1.1 | python-dotenv | 1.2.4 |
  | networkx | 3.7 | pytest | 9.2.0 |
  | libpysal | 4.15.1 | nbmake | 1.5.5 |
  | esda | 2.10.0 | ipykernel | 7.4.0 |
  | scikit-gstat | 1.0.27 | numpy / pandas / scipy | 2.5.4 / 3.1.0 / 1.16.3 |
  | pykrige | 1.7.3 | | |

- **Justificación**: el resolvedor de pip encontró instaladores para Windows con Python 3.14 para
  las 160 dependencias (directas e indirectas), sin conflictos. En Windows, torch se instala desde
  PyPI en su versión para CPU, que cumple la regla 16 (laptop sin GPU).
- **Librerías agregadas a la lista base**: `pyogrio` (lectura y escritura rápida de shapefile y
  GeoPackage, la usa geopandas), `mapclassify` (la necesita `GeoDataFrame.explore`) e `ipykernel`
  (para ejecutar los cuadernos y nbmake). Se justifican aquí, como pide la regla 15.
- **Alternativas consideradas**: fijar solo las librerías directas. Se rechazó porque una
  dependencia indirecta nueva podría romper la instalación entre clases. Se fijan las directas
  con `==`, y el plan de tareas genera además un `requirements-bloqueado.txt` opcional con las
  160 versiones.

## R2. ¿De dónde sale Meuse para dibujar su mapa?

- **Decisión**: se usa la muestra que ya trae **scikit-gstat** (`skgstat/data/samples/meuse.txt`).
  Tiene los 155 puntos completos, con las columnas `x`, `y`, `cadmium`, `copper`, `lead`, `zinc`,
  `elev`, `dist`, `om`, `ffreq`, `soil`, `lime`, `landuse` y `dist.m`, y viene del paquete `sp`
  de R. Las coordenadas están en el sistema holandés RD New (EPSG:28992); la función las entrega
  en EPSG:4326. Como scikit-gstat ya está en la lista base, no hace falta ninguna librería nueva
  ni internet.
- **Contorno del río**: ninguna librería de Python trae `meuse.area` ni `meuse.riv`. Se dibuja
  la **zona de muestreo** como el polígono que envuelve los puntos (envolvente cóncava con
  `shapely.concave_hull`, `ratio=0.3`), rotulada "zona de muestreo aproximada", no "río".
- **Alternativas consideradas**:
  - geodatasets: no incluye Meuse (solo tiene `eea.large_rivers`, en otra escala).
  - Descargar el río Maas de OpenStreetMap con osmnx: requiere internet en clase. Queda como
    ejercicio opcional, no como parte del cuaderno.
  - Copiar `meuse.area` desde R: viola la regla 32.
- **Nota**: el dataset es de Stein, Países Bajos (no de Bélgica).

## R3. ¿Cómo se leen las capas del INEC de `datos/publicos/`?

- **Decisión**: se leen con geopandas y pyogrio usando `encoding="latin1"`. Los archivos `.dbf`
  no traen `.cpg` y guardan "CAÑAR" con el byte 0xD1, que es "Ñ" en latin1.
- **Medición** (lectura local, sin internet):

  | Capa | Elementos | Sistema | Inválidas | Vértices originales | Vértices simplificados (200 m) |
  |---|---|---|---|---|---|
  | `nxprovincias.shp` | 25 | EPSG:32717 | 0 | 545.885 | 18.563 |
  | `nxcantones.shp` | 224 | EPSG:32717 | 1 | 1.129.878 | 38.446 |
  | `nxparroquias.shp` | 1.040 | EPSG:32717 | 4 | 2.010.774 | 67.693 |

  Leer cada capa tarda menos de un segundo una vez cargadas las librerías.
- **Geometrías inválidas**: 1 cantón y 4 parroquias. Se reparan al leer con `make_valid` y se
  informa cuántas se repararon.
- **Simplificación**: se simplifica en EPSG:32717 con tolerancia de 200 m conservando la
  topología, y después se pasa a EPSG:4326. Así se reducen los vértices unas 30 veces, y el mapa
  de una provincia se dibuja en el tablero en menos de 5 segundos (SC-004).
- **Dónde se guardan los derivados**: las capas originales no se tocan (regla 11). Las
  simplificadas se generan la primera vez que se piden y se guardan como caché en
  `datos/generados/limites_simplificados.gpkg` (EPSG:4326, ignorado por git). Si el archivo no
  existe, se regenera solo.
- **Alternativas consideradas**: descargar de CONALI, geoBoundaries o HDX. Se descartaron por
  la decisión del autor y la regla 8: la fuente principal es la copia local.

## R4. ¿Cómo se generan la población y los delitos simulados? *(revisado 2026-11-26)*

El guion pide tasas por 100 000 habitantes, así que los "incidentes" pasan a ser **delitos
simulados con población simulada**.

**Población simulada** (`simular_poblacion`, semilla 2026):
- se genera por parroquia con una distribución lognormal;
- las parroquias cabecera (código terminado en "50") tienen una media 8 veces mayor;
- las parroquias de los cantones Quito (1701) y Guayaquil (0901) tienen un multiplicador
  adicional;
- al final se escala para que el total nacional sea de unos 18 millones;
- la zona 90 tiene población 0.

El resultado deja a Guayas y Pichincha como las provincias más pobladas, lo que hace visible
"el mapa de conteos que miente".

**Delitos simulados** (`simular_delitos`, n = 10 000, semilla 2026):
- **riesgo**: cada cantón recibe un riesgo simulado (lognormal, desviación 0,6);
- **cantón destacado** (ver ajustes abajo): un cantón pequeño se fija con el riesgo más alto,
  para garantizar que una tasa alta no coincida con un conteo alto (escenario 2 de US6);
- **reparto**: los delitos por parroquia salen de una multinomial proporcional a población ×
  riesgo, con un mínimo de 10 por provincia;
- **ubicación**: los puntos se generan dentro de cada parroquia con
  `GeoSeries.sample_points(size=array, rng=semilla)` en EPSG:32717;
- **categoría**: "contra la propiedad" (85 %) o "contra la vida" (15 %);
- **tipo**: lista cerrada dentro de cada categoría;
- **fecha**: al azar dentro de 2025.

**Ajustes al implementar (2026-11-26)**:
- Con la lognormal de desviación 1 salían parroquias rurales más pobladas que Quito urbano.
  Ahora la desviación es 0,7, las cabeceras se multiplican por 10, y Guayaquil urbano (090150)
  y Quito urbano (170150) reciben el 16 % y el 14 % del peso. Resultado: Guayas ≈ 3,7 M y
  Pichincha ≈ 2,4 M; Quito urbano ≈ 1,9 M y Guayaquil urbano ≈ 2,2 M.
- El cantón destacado se elige entre los de 5 000 a 20 000 habitantes, con riesgo máximo × 2
  (× 3 lo dejaba también entre los 10 conteos más altos). Con la semilla 2026 es Buena Fe
  (1210): 112 delitos y tasa de 578 por 100 000. Está entre las 10 tasas más altas, pero no
  entre los 10 conteos más altos (el décimo tiene 124).
- La caché lleva versión (`_VERSION_DATOS = "v2"`), para que un cambio de fórmula no reutilice
  datos viejos.

**Rendimiento**: muestrear 10 000 puntos en 1.040 parroquias tarda unos segundos; el resultado
se guarda en caché en `datos/generados/delitos_simulados.gpkg`.

**Alternativas rechazadas**:
- población del censo del INEC: la regla 8 no la incluye entre las fuentes y obligaría a
  enmendar la constitución;
- 1.000 delitos: con 1.040 parroquias, casi todas las tasas serían 0.

## R5. ¿Una "línea abierta no puede ser polígono"?

- **Hallazgo**: shapely cierra el anillo automáticamente (`Polygon([(0,0),(1,0),(1,1)])`
  funciona). Si se usara directamente, no se podría mostrar el error del tema 4.
- **Decisión**: la función del curso `crear_poligono` exige que el primer y el último punto
  coincidan y, si no coinciden, lanza un error en español que explica cómo cerrarlo. El cuaderno
  muestra además que shapely lo cierra solo, como dato curioso.

## R6. Tablero

- **Decisión**: Streamlit multipágina. La portada es `app/Inicio.py` y la página del módulo es
  `app/pages/01_introduccion.py`. El mapa se dibuja con folium y `streamlit-folium`. Los datos
  se cargan con `st.cache_data`.
- **Prueba de humo**: `streamlit.testing.v1.AppTest` ejecuta la portada y la página, elige una
  provincia y comprueba que no hay excepciones y que aparece el mapa.
- **Chat**: no se crea en este módulo. Si no hay clave configurada, nada cambia (regla 22).

## R7. Herramientas del agente

- **Decisión**: `geoia/tools.py` define herramientas con el decorador `@tool` de
  `langchain_core.tools`. Los argumentos se tipan con pydantic y se usa `Literal` para las
  listas cerradas (las 24 provincias, las capas disponibles). La herramienta del mapa usa
  `response_format="content_and_artifact"`: el texto va al modelo y el mapa folium va como
  artefacto para el tablero, lo que cumple la regla 20 y FR-028. Todas se reúnen en la lista
  `HERRAMIENTAS`, que es lo que cargarán los agentes de `geoia/agentes/` en el módulo 04.
- **Prueba**: se llama a cada herramienta con `.invoke({...})` con entradas válidas e
  inválidas. No hace falta ningún modelo de IA ni clave.

## R8. Cómo importan `geoia/` el cuaderno, el tablero y las pruebas

- **Decisión**: `requirements.txt` termina con la línea `-e .`, y un `pyproject.toml` mínimo
  declara solo el paquete `geoia` (sin dependencias, que siguen en `requirements.txt`). Así
  `pip install -r requirements.txt` deja `import geoia` disponible desde `notebooks/`, `app/`
  y `tests/`.
- **Alternativa rechazada**: modificar `sys.path` en cada cuaderno. Es frágil y confunde a un
  público no técnico.

## R9. Presentación autocontenida

- **Decisión** *(revisada 2026-11-26)*: un único `presentaciones/01_introduccion/index.html`
  con CSS y JS internos. Las figuras de la tesis no se usan, porque tienen datos reales de
  delitos. Las imágenes incrustadas son:
  - el **retrato de John Snow** (Wikimedia Commons, `File:John_Snow.jpg`, dominio público, 1712 ×
    2516 px);
  - su **mapa del cólera** (`File:Snow-cholera-map-1.jpg`, dominio público, 20124 × 18877 px,
    19 MB);
  - las figuras del curso generadas con datos simulados (conteo frente a tasa, patrones,
    estaciones).

  Antes de incrustarlas se reducen con Pillow (dependencia de matplotlib) a un máximo de
  1600 px y JPEG de calidad 80, para que la presentación pese menos de 5 MB.
- **Notas del expositor**: cada diapositiva guarda en un `<aside class="notas">` la parte B del
  guion; la tecla N las muestra u oculta. No usa CDN, así que
  abre sin internet. El estilo se basa en el capítulo de RPubs: cabecera con título, autor y
  "Sociedad Ecuatoriana de Estadística", secciones numeradas, letra Helvetica o Arial y fondo
  blanco. La navegación es con flechas del teclado.
- Un script de apoyo (`presentaciones/construir.py`) toma la plantilla
  `presentaciones/01_introduccion/plantilla.html`, que enlaza las imágenes por ruta relativa, y
  produce `index.html` con las imágenes incrustadas, para que se pueda regenerar si cambian las
  figuras. No forma parte de `geoia/` porque no es una función del curso.
- **Índice**: `presentaciones/index.html` enlaza a todos los módulos (regla 38).

## R10. Comando de verificación

- **Decisión**: `python -m geoia.verificar`. Importa cada librería de la lista base, muestra su
  versión, la compara con `requirements.txt` y hace tres pruebas mínimas: leer
  `nxprovincias.shp`, transformar un punto a EPSG:32717 y crear un mapa folium. Termina con
  "Entorno listo" o con la lista de lo que falla y cómo corregirlo. Tarda menos de un minuto.

## R11. Ejemplos del guion verificados *(2026-11-26)*

Se ejecutaron con shapely 2.2.0, geopandas 1.2.0, folium 0.20.0 y mapclassify 2.11.0 en Windows
con Python 3.14:

| Ejemplo | Resultado |
|---|---|
| Recorrido cerrado A→H de las cafeterías | polígono válido |
| `MultiPoint(cafeterías).convex_hull` | polígono de 5 vértices |
| Zona EPN (10 vértices) | válida; área ≈ 395 714 m² en EPSG:32717 |
| `.area` en EPSG:4326 | advertencia "Geometry is in a geographic CRS" |
| `zona.explore(...)` + `folium.Marker([lat, lon])` | funciona; devuelve `folium.Map` |
| Distancia A–B | 661,1 m |
| Coordenadas UTM | Quito (779 388; 9 976 766); Esmeraldas (650 214; 10 106 139) |

- **Decisión**: el borrador del polígono EPN ("# … completar") se reemplaza por los 10 vértices
  del script de referencia. El resto del código del guion se usa tal cual.

## R12. ¿Cómo se informa la distorsión de EPSG:32717?

- **Decisión**: `pyproj.Proj(32717).get_factors(lon, lat).meridional_scale`. Las funciones de
  medida devuelven la distorsión del lugar como porcentaje.

  | Lugar | Distorsión medida |
  |---|---|
  | Quito | 0,057 % |
  | Esmeraldas | 0,012 % |
  | Amazonía este (−75,3°) | 0,46 % |
  | Galápagos (−90,5°) | 1,36 % |

  Si supera el 0,3 %, se agrega un aviso en la respuesta.
- **Alternativa rechazada**: usar la zona UTM de cada lugar (15, 16, 17 o 18). Contradice la
  regla 11 y complica el curso; se menciona como dato para el expositor.

## R13. Coordenadas invertidas

- **Decisión**: las funciones que reciben coordenadas de Ecuador comprueban que estén dentro del
  rectángulo del país, Galápagos incluido:

  | Coordenada | Rango |
  |---|---|
  | Longitud | −92,1 a −75,1 |
  | Latitud | −5,1 a 1,7 |

  Si el punto cae fuera del rectángulo, pero queda dentro al invertir el orden, el error dice:
  "Parece que invirtió el orden: en Python va (longitud, latitud)". Si sigue fuera, el mensaje
  solo dice que está fuera del Ecuador.

## R14. Estaciones de lluvia simuladas y superficie ilustrativa

- **Decisión**:
  - `simular_estaciones_lluvia(n=25, semilla=2026)` genera puntos dentro del cantón Quito con
    una lluvia anual simulada (tendencia suave más ruido, en mm);
  - `superficie_ilustrativa(estaciones, tamano_celda_m=500)` estima una malla de puntos con
    **promedio ponderado por el inverso de la distancia** (potencia 2), usando solo numpy.

  La figura se rotula "superficie ilustrativa — el kriging se verá en el módulo de
  geoestadística".
- **Alternativa rechazada**: kriging con pykrige. Obliga a explicar el variograma antes de su
  módulo.

## R15. Los tres patrones de puntos de ejemplo

- **Decisión**: `simular_patron(tipo, n=200, semilla=2026)` genera los tres patrones dentro de
  un cuadrado de 1 km en EPSG:32717 y los entrega en EPSG:4326:

  | Patrón | Cómo se genera |
  |---|---|
  | Aleatorio | uniforme (proceso de Poisson) |
  | Agrupado | 5 centros con dispersión normal de 60 m (tipo Thomas) |
  | Regular | malla con pequeñas perturbaciones |

  Solo se dibujan; las pruebas estadísticas van en su módulo.

## R16. Nombre de los archivos del módulo

- **Decisión**: el módulo se llama "Introducción a la geoanalítica con Python". Sus piezas usan
  `01_introduccion`:
  - `notebooks/01_introduccion.ipynb`;
  - `app/pages/01_introduccion.py`;
  - `presentaciones/01_introduccion/`;
  - `geoia/introduccion.py`.

  La carpeta `specs/001-fundamentos-datos-espaciales/` conserva su nombre para no romper
  `.specify/feature.json`.
