---
description: "Lista de tareas del módulo 01 · Introducción a la geoanalítica con Python"
---

# Tasks: Módulo 01 · Introducción a la geoanalítica con Python

**Input**: documentos de diseño en `specs/001-fundamentos-datos-espaciales/`:
- [plan.md](plan.md) y [spec.md](spec.md);
- [contenido.md](contenido.md) (guion oficial);
- [research.md](research.md) y [data-model.md](data-model.md);
- [contracts/](contracts/) y [quickstart.md](quickstart.md).

**Tests**: SÍ se incluyen. Los piden FR-033 y FR-034 y las reglas 31 a 36 de la constitución:
cada función pública tiene prueba, hay una prueba de humo del tablero y el cuaderno se ejecuta
con nbmake.

**Organization**: por historia de usuario. US7 (datos simulados) se implementa antes que US6
(tres tipos), porque US6, US8 y US9 usan sus datos.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (archivo distinto, sin dependencias pendientes).
- **[USn]**: historia de usuario de [spec.md](spec.md).

## Path Conventions

Proyecto único con el paquete `geoia/` en la raíz del repositorio:
- `geoia/`, `notebooks/`, `app/`, `presentaciones/`, `tests/`;
- `datos/publicos/` (solo lectura) y `datos/generados/` (caché);
- `referencias/r/1_Introduccion/`.

### Reglas para quien implemente (aplican a TODAS las tareas)

- **Nombres** en español, snake_case, sin tildes (regla 7).
- **Rutas** siempre con `pathlib` a partir de `geoia.RAIZ` (regla 13).
- **Docstrings** en español en cada función pública: qué hace, parámetros, qué devuelve, un
  ejemplo, y el sistema de coordenadas que espera y que devuelve (reglas 11 y 26).
- **Errores**: lanzar `ErrorGeoIA` con un mensaje que diga qué pasó y cómo corregirlo (regla 27).
- **Datos simulados**: columna `origen = "simulado"` y semilla fija (regla 9).
- **Sistemas de coordenadas**: se entrega en EPSG:4326 y se mide en EPSG:32717. Nunca escribir
  los códigos 32317 ni 32617 salvo dentro de la lista de rechazo de `cambiar_crs` (FR-014).
- **Contenido**: el texto visible sale de [contenido.md](contenido.md). La parte A va en las
  celdas y diapositivas; la parte B, en "Para saber más" o en las notas del expositor.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: estructura del repositorio y dependencias verificadas.

- [X] T001 Crear las carpetas `geoia/agentes/`, `notebooks/`, `app/pages/`,
  `presentaciones/01_introduccion/`, `tests/` y `datos/generados/`, con un `.gitkeep` en
  `datos/generados/`.
- [X] T002 Crear `requirements.txt` en la raíz con cada librería fijada con `==` según la tabla
  de [research.md § R1](research.md):
  - geopandas==1.2.0, shapely==2.2.0, pyproj==3.8.0, pyogrio==0.13.0, geodatasets==2026.11.0;
  - matplotlib==3.11.2, mapclassify==2.11.0, folium==0.20.0, streamlit==1.66.1,
    streamlit-folium==0.27.4;
  - osmnx==2.1.1, networkx==3.7, libpysal==4.15.1, esda==2.10.0, scikit-gstat==1.0.27,
    pykrige==1.7.3;
  - scikit-learn==1.9.1, xgboost==3.4.1, optuna==5.0.0, shap==0.54.1, torch==2.15.0,
    torch_geometric==2.8.1;
  - langchain==1.4.8, langgraph==1.2.19, langchain-anthropic==1.7.9, langchain-openai==1.7.3,
    python-dotenv==1.2.4;
  - pytest==9.2.0, nbmake==1.5.5, ipykernel==7.4.0;
  - una última línea `-e .`.
- [X] T003 [P] Crear `pyproject.toml` mínimo:
  - `[build-system]` con setuptools;
  - `[project]` con `name = "geoia"`, `version = "0.1.0"`, `requires-python = ">=3.14"` y SIN
    `dependencies` (las dependencias viven solo en `requirements.txt`, regla 12);
  - `[tool.setuptools] packages = ["geoia", "geoia.agentes"]`.
- [X] T004 [P] Actualizar `.gitignore`:
  - agregar `datos/generados/*` y `!datos/generados/.gitkeep`;
  - reemplazar `!.env.example` por `!.env.ejemplo`;
  - quitar la línea `.claude` que ignora toda la carpeta, dejando solo
    `.claude/settings.local.json` y `.claude/*.local.*`, como dice su propio comentario.
- [X] T005 [P] Crear `.env.ejemplo` con `PROVEEDOR_LLM=claude`, `ANTHROPIC_API_KEY=` y
  `OPENAI_API_KEY=`, cada línea con un comentario en español (regla 17).
- [X] T006 [P] Crear `CAMBIOS.md` con el formato "fecha · módulo · qué cambió · por qué" y la
  primera entrada: 2026-11-26 · 01 · creación del módulo 01 y de la base común del curso.
- [X] T007 Instalar el entorno con `python -m venv .venv` y luego
  `.venv\Scripts\python -m pip install -r requirements.txt`. Confirmar que termina sin compilar
  nada.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: utilidades del paquete y carga de límites del INEC, que usan casi todas las
historias.

**⚠️ CRITICAL**: ninguna historia empieza hasta terminar esta fase.

- [X] T008 Crear `geoia/__init__.py` con:
  - `RAIZ = Path(__file__).resolve().parent.parent`;
  - las rutas `DATOS_PUBLICOS`, `DATOS_GENERADOS`, `CARPETA_INEC` (`datos/publicos/Shape File/Provincias_Cantones_Parroquias`) y `REFERENCIAS_01`
    (`referencias/r/1_Introduccion`);
  - las constantes `EPSG_GUARDAR = 4326`, `EPSG_MEDIR = 32717`, `SEMILLA_CURSO = 2026` y
    `ROTULO_SIMULADO = "simulado"`;
  - la clase `ErrorGeoIA(ValueError)`.
- [X] T009 Crear `geoia/agentes/__init__.py` vacío, con un docstring que diga que los agentes
  llegan en el módulo 04.
- [X] T010 En `geoia/introduccion.py` crear las utilidades internas:
  - `_normalizar_texto(texto)`: sin tildes (salvo Ñ → N), en mayúsculas y sin espacios
    repetidos;
  - el diccionario `NOMBRES_VISIBLES`, que mapea los nombres del INEC a nombres con tildes
    ("BOLIVAR" → "Bolívar", "MANABI" → "Manabí", "LOS RIOS" → "Los Ríos", "GALAPAGOS" →
    "Galápagos", "SUCUMBIOS" → "Sucumbíos", "SANTO DOMINGO DE LOS TSACHILAS" → "Santo Domingo
    de los Tsáchilas", "CAÑAR" → "Cañar"; el resto con capitalización de título);
  - `_exigir_crs(capa)`: lanza `ErrorGeoIA` si la capa no tiene sistema y explica `set_crs` /
    `asignar_crs`.
- [X] T011 En `geoia/introduccion.py` implementar
  `cargar_limites(nivel="provincias", simplificado=False)`, según
  [data-model.md](data-model.md) "Límite administrativo":
  - leer `nxprovincias.shp`, `nxcantones.shp` o `nxparroquias.shp` desde `CARPETA_INEC` con
    `encoding="latin1"`;
  - renombrar `DPA_PROVIN` → `codigo_provincia`, `DPA_DESPRO` → `provincia`, `DPA_CANTON` →
    `codigo_canton`, `DPA_DESCAN` → `canton`, `DPA_PARROQ` → `codigo_parroquia` y
    `DPA_DESPAR` → `parroquia`, y descartar las demás columnas `DPA_*`;
  - agregar `nombre_visible` y `origen = "INEC 2012"`;
  - reparar con `make_valid` e informar con `warnings.warn` cuántas geometrías se repararon
    (se esperan 1 cantón y 4 parroquias);
  - transformar a EPSG:4326 sin modificar los archivos fuente;
  - con `simplificado=True`: leer o crear `DATOS_GENERADOS/limites_simplificados.gpkg` (una
    capa por nivel), simplificando con 200 m en EPSG:32717 y `preserve_topology=True` antes de
    pasar a 4326;
  - cachear en memoria con `functools.lru_cache` y devolver copias;
  - si `nivel` no es válido, lanzar `ErrorGeoIA` con la lista de niveles.
- [X] T012 En `geoia/introduccion.py` implementar `listar_provincias()`: 24 filas (códigos 01 a
  24; el código 90 queda excluido) con `codigo_provincia` y `provincia` (nombre visible),
  ordenadas por código. Implementar también `_resolver_provincia(texto)`: acepta nombre
  normalizado o código, devuelve el código y, si no existe, lanza `ErrorGeoIA` con la lista
  de las 24 provincias.
- [X] T013 [P] Crear `tests/conftest.py` con fixtures de sesión: `provincias`, `cantones`,
  `parroquias` (vía `cargar_limites`) y `semilla` = 2026. Configurar `matplotlib.use("Agg")`.
- [X] T014 Crear `tests/test_introduccion.py` con las pruebas de la base. Comprobar que:
  - `cargar_limites` da 25, 224 y 1.040 elementos;
  - los códigos tienen 2, 4 y 6 dígitos y son únicos;
  - `codigo_canton[:2] == codigo_provincia` y `codigo_parroquia[:4] == codigo_canton`;
  - el sistema es EPSG:4326 y todas las geometrías son válidas;
  - la versión simplificada tiene menos vértices;
  - `listar_provincias` da 24 filas sin el código 90;
  - `_resolver_provincia` da "09" para "guayas", "GUAYAS", "Guayas" y "09", y para "Atlantis"
    lanza `ErrorGeoIA` con "Azuay" en el mensaje.

**Checkpoint**: `pytest tests/test_introduccion.py` pasa. Los límites del INEC cargan en
EPSG:4326.

---

## Phase 3: User Story 1 - Preparar el entorno del curso (Priority: P1) 🎯 MVP

**Goal**: instalación con un comando y verificación con otro (FR-001 a FR-003).

**Independent Test**: [quickstart.md § 1](quickstart.md). `python -m geoia.verificar`
termina con "Entorno listo" y código 0; sin folium, termina con código 1 y la instrucción para
corregirlo.

### Tests for User Story 1

- [X] T015 [P] [US1] Crear `tests/test_verificar.py`. Comprobar que:
  - `geoia.verificar.revisar_librerias()` devuelve una entrada por cada librería de
    `requirements.txt` (sin la línea `-e .`), con `nombre`, `version_esperada`,
    `version_instalada` y `ok`;
  - `main()` devuelve 0 en el entorno completo;
  - simulando con `monkeypatch` que `importlib.metadata.version("folium")` lanza
    `PackageNotFoundError`, `main()` devuelve 1 y la salida contiene "folium" y
    "pip install -r requirements.txt".

### Implementation for User Story 1

- [X] T016 [US1] Crear `geoia/verificar.py`:
  - **`leer_requisitos()`**: lee `RAIZ/requirements.txt` e ignora comentarios y la línea `-e .`.
  - **`revisar_librerias()`**: usa `importlib.metadata.version` para cada librería y compara
    con la versión fijada.
  - **`pruebas_minimas()`**: hace tres pruebas: (1) `cargar_limites("provincias")` tiene 25
    filas; (2) transformar el punto (−78.49, −0.21) a EPSG:32717 da una coordenada norte
    cercana a 9 976 766; (3) se crea un `folium.Map`.
  - **`main()`**: imprime "✔ nombre versión" o "✘ nombre: motivo → cómo corregirlo", luego las
    tres pruebas y al final "Entorno listo" o "Hay N problemas: …". Devuelve 0 o 1.
  - **Ejecución**: incluye `if __name__ == "__main__": raise SystemExit(main())`.
  - **Consola de Windows**: reconfigura `sys.stdout` a UTF-8, para que ✔ y ✘ no fallen en
    cp1252.
- [X] T017 [US1] Ejecutar `.venv\Scripts\python -m geoia.verificar` y
  `.venv\Scripts\python -m pytest tests/test_verificar.py`. Ambos deben pasar en Windows.

**Checkpoint**: entorno listo y verificable (MVP mínimo del curso).

---

## Phase 4: User Story 2 - Entender qué es un dato espacial (Priority: P1)

**Goal**: secciones conceptuales del cuaderno (Apertura y §1 a §3 del guion), con las
correcciones de FR-006.

**Independent Test**: el cuaderno tiene las secciones Apertura, 1.1 a 1.5, 2.1, 2.2 y 3, cada
una con la parte A y un recuadro "Para saber más" con la parte B. Se ejecuta con nbmake.

### Implementation for User Story 2

- [X] T018 [US2] Crear `notebooks/01_introduccion.ipynb` con kernel Python 3:
  - una celda de título "Módulo 01 · Introducción a la geoanalítica con Python";
  - un índice con las secciones del guion (FR-004);
  - la sección "Ecuador en datos" entre §6 y §7;
  - una celda de código inicial con los imports y `from geoia import introduccion as gi`.
- [X] T019 [US2] Agregar al cuaderno las celdas Markdown de **Apertura** y **§1.1 a §1.5**.
  Cada tema tiene:
  - el texto A de [contenido.md](contenido.md), con su gancho en una cita `>`;
  - las tablas del guion;
  - un recuadro `<details><summary>Para saber más</summary>` con la parte B y sus referencias.

  Agregar una celda de código pequeña que construya un GeoDataFrame de un pedido a domicilio
  simulado (geometría y atributos) para ilustrar §1.1.
- [X] T020 [US2] Agregar las celdas de **§2.1 John Snow** y **§2.2 Cronología**, con la tabla
  "lo que suele contarse / lo que dicen las fuentes", la cita de Tobler y el año 1970. Mostrar
  la imagen del retrato con `IPython.display.Image` desde
  `REFERENCIAS_01/john_snow_retrato.jpg` y su pie de fuente y licencia. Depende de T080 (descarga
  de las imágenes).
- [X] T021 [US2] Agregar la sección **§3 Discretos y continuos**, con las dos tablas del guion y
  la nota "el curso usa solo vector".
- [X] T022 [US2] Revisar que las secciones del cuaderno incluyan cada corrección de la tabla
  FR-006 de [spec.md](spec.md) que corresponda a §1 a §3: SIG = Información Geográfica, ESRI
  1969 y ARC/INFO 1982, Snow médico en el Soho y Broad Street, dos mapas, Tobler 1970 y
  "continuos sin límites definidos".

**Checkpoint**: la parte conceptual del cuaderno está completa y se ejecuta.

---

## Phase 5: User Story 3 - Construir puntos, líneas y polígonos (Priority: P1)

**Goal**: §4 del guion con las cafeterías, los ocho tipos de geometría, validez y archivos
(FR-009 a FR-012).

**Independent Test**: [quickstart.md § 6b](quickstart.md). La envolvente da 5 vértices, el
polígono abierto da error, el "8" es inválido y se repara, y los tres formatos conservan los
datos.

### Tests for User Story 3

- [X] T023 [P] [US3] Agregar a `tests/test_introduccion.py` las pruebas de geometrías.
  Comprobar que:
  - `crear_cafeterias()` da 8 filas A a H, con `ganancia` entre 0 y 1000, `origen` "simulado"
    y resultado idéntico en dos llamadas;
  - `geometrias_cafeterias` da una `LineString` de 8 vértices, un `MultiPoint` de 8 y una
    `zona` `Polygon` válida de 5 vértices;
  - `crear_geometria` produce los 8 tipos con su `geom_type` correcto;
  - `crear_poligono` con un anillo abierto lanza `ErrorGeoIA` con "cerrar";
  - el "8" de `ejemplos_geometrias()` da `describir_geometria(...)["es_valida"] is False`, y
    `reparar_geometria` da una geometría válida;
  - `revisar_orden_coordenadas(-0.21, -78.49)` lanza "invirtió" y
    `revisar_orden_coordenadas(-78.49, -0.21)` no lanza nada.
- [X] T024 [P] [US3] Agregar a `tests/test_introduccion.py` las pruebas de archivos, con
  `tmp_path`:
  - `guardar_capa` y `leer_capa` en "gpkg", "shp" y "geojson" conservan el número de filas, las
    columnas y EPSG:4326;
  - con "shp" y una columna de 12 caracteres se emite un `UserWarning` que menciona 10
    caracteres;
  - `leer_capa` de un archivo inexistente lanza `ErrorGeoIA` con la ruta absoluta.

### Implementation for User Story 3

- [X] T025 [US3] En `geoia/introduccion.py` implementar `crear_cafeterias(semilla=0)` con las
  coordenadas exactas de [data-model.md](data-model.md):
  - `ganancia = round((rng.random() * 10) ** 3)` con `numpy.random.default_rng(semilla)`;
  - columnas `nombre`, `ganancia` y `origen`;
  - EPSG:4326.

  Implementar también `geometrias_cafeterias(cafeterias)`, que devuelve un `dict` con
  `linea` (LineString de A a H), `multipunto` (MultiPoint) y `zona` (`multipunto.convex_hull`).
- [X] T026 [US3] En `geoia/introduccion.py` implementar
  `dibujar_cafeterias(cafeterias, forma="puntos")` con matplotlib:
  - **"puntos"**: tamaño `20 * (1 + ganancia / 500)`, etiquetas A a H y leyenda con los cortes
    100, 250, 500 y 1000;
  - **"linea"**: la línea con los puntos;
  - **"multipunto"**: el multipunto;
  - **"zona"**: la envolvente convexa sombreada, con los puntos.

  Título con "(simulado)". Si `forma` no es válida, lanzar `ErrorGeoIA`. Devuelve una `Figure`.
- [X] T027 [US3] En `geoia/introduccion.py` implementar:
  - `crear_geometria(tipo, coordenadas)` para los 8 tipos del contrato;
  - `crear_poligono(exterior, huecos=None)`, que exige `exterior[0] == exterior[-1]` y cada hueco
    cerrado, y si no, lanza "Un polígono debe cerrar donde empieza: repita el primer punto al
    final.";
  - `ejemplos_geometrias()`, con un ejemplo por tipo más `"poligono_invalido"` en forma de "8":
    `[(0,0),(2,2),(2,0),(0,2),(0,0)]`.
- [X] T028 [US3] En `geoia/introduccion.py` implementar:
  - `describir_geometria(geometria, crs=None)`, con `tipo`, `numero_vertices`
    (`shapely.get_num_coordinates`), `es_valida`, `motivo` (`shapely.is_valid_reason`),
    `longitud_m` y `area_m2` calculadas en 32717 si se da `crs`. Sin `crs`, devuelve `None` y un
    `aviso`;
  - `reparar_geometria(geometria)` con `shapely.make_valid` y una explicación del cambio;
  - `revisar_orden_coordenadas(lon, lat)` con el rectángulo de Ecuador de
    [research.md § R13](research.md): longitud −92,1 a −75,1 y latitud −5,1 a 1,7.
- [X] T029 [US3] En `geoia/introduccion.py` implementar
  `guardar_capa(capa, ruta, formato="gpkg")` y `leer_capa(ruta)` con pyogrio:
  - extensiones `.gpkg`, `.shp` y `.geojson`;
  - crear la carpeta si falta;
  - con "shp", avisar (`warnings.warn`) si alguna columna tiene más de 10 caracteres y
    recomendar GeoPackage;
  - devolver un `Path`;
  - si el archivo no existe, mostrar en el error la ruta absoluta buscada.
- [X] T030 [US3] Agregar al cuaderno la sección **§4 El modelo vectorial**:
  1. texto A y tabla Lego;
  2. regla de oro (longitud, latitud), con una celda que dibuja Quito invertido y lo explica;
  3. cafeterías dibujadas en las cuatro formas;
  4. multipunto frente a envolvente convexa, con el código del guion y las 8 cafeterías;
  5. los ocho tipos;
  6. el "8" inválido y su reparación;
  7. GeoDataFrame;
  8. tabla de formatos, y guardar y leer en `datos/generados/ejemplos/` en los tres formatos.

  En cada paso, primero se escribe la función "de clase" en el cuaderno y luego se usa la de
  `gi`.

**Checkpoint**: `pytest tests/test_introduccion.py -k "cafeter or geometr or capa"` pasa.

---

## Phase 6: User Story 4 - Mapa web y sistema de coordenadas (Priority: P1)

**Goal**: §5 (Zona EPN y Poliburgers) y §6 (sistema de coordenadas) del guion (FR-013 a FR-016).

**Independent Test**: distancia A–B de 661 m ± 1 m; área EPN ≈ 395 700 m²; distorsión en
Quito ≈ 0,06 % y en Galápagos ≈ 1,36 %; 32317 y 32617 rechazados.

### Tests for User Story 4

- [X] T031 [P] [US4] Agregar a `tests/test_introduccion.py` las pruebas de sistema de
  coordenadas. Comprobar que:
  - `crear_zona_epn()` es válida y tiene 10 vértices, y `medir_area` da `area_m2` entre 395 000
    y 396 500;
  - `mapa_zona_epn()` es un `folium.Map` cuyo HTML contiene "Se venden Poliburgers" y
    "OpenStreetMap";
  - `medir_distancia` entre las cafeterías A y B da `metros` entre 660 y 662;
  - `distorsion_utm(-78.49, -0.21)` está entre 0,04 y 0,08, y `distorsion_utm(-90.5, -0.5)`
    está entre 1,3 y 1,45;
  - `cambiar_crs(capa, 32317)` y `cambiar_crs(capa, 32617)` lanzan `ErrorGeoIA` con "32717";
  - `asignar_crs` no cambia las coordenadas y `cambiar_crs(…, 32717)` sí;
  - `describir_crs` de una capa sin sistema lanza `ErrorGeoIA` con "asignar_crs";
  - `verificar_superposicion` con una capa sin sistema o con sistemas distintos lanza un error,
    y con dos capas en 4326 no lanza nada.
- [X] T032 [P] [US4] Crear `tests/test_codigos_epsg.py`, que recorra `geoia/**/*.py`,
  `app/**/*.py` y `notebooks/*.ipynb`. Comprobar que "32317" y "32617" solo aparecen dentro de
  la constante `EPSG_RECHAZADOS` de `geoia/introduccion.py` y en ningún otro archivo (SC-007).

### Implementation for User Story 4

- [X] T033 [US4] En `geoia/introduccion.py` implementar:
  - `crear_zona_epn()`: los 10 vértices de [data-model.md](data-model.md), `nombre` "Zona
    EPN", EPSG:4326;
  - `mapa_zona_epn()`: `zona.explore(color="green", style_kwds={"fillOpacity": 0.08})` más
    `folium.Marker([-0.208713, -78.488945], popup="Se venden Poliburgers")`, exactamente como
    el guion §5.
- [X] T034 [US4] En `geoia/introduccion.py` implementar
  `mapa_interactivo(poligonos=None, puntos=None, ventana=None, color=None, agrupar_puntos=False)`:
  - recibe GeoDataFrames y los exige con sistema;
  - pasa los polígonos con `folium.GeoJson` y tooltip;
  - pasa los puntos como `CircleMarker`, o con `folium.plugins.FastMarkerCluster` si
    `agrupar_puntos`;
  - `ventana` indica las columnas que van en el popup;
  - el mapa base es OpenStreetMap con atribución "© colaboradores de OpenStreetMap";
  - nunca recibe pares sueltos de latitud y longitud.
- [X] T035 [US4] En `geoia/introduccion.py` implementar:
  - la constante `EPSG_RECHAZADOS = {32317: "…", 32617: "zona 17 Norte…"}`;
  - `describir_crs(capa)`: `codigo`, `tipo_sistema` (geográfico/proyectado), `unidades`
    (grados/metros) y `explicacion` en una frase ("Se guarda en grados, se mide en metros");
  - `asignar_crs(capa, epsg=4326)`: equivale a `set_crs`, con docstring sobre la etiqueta;
  - `cambiar_crs(capa, epsg)`: solo acepta 4326 y 32717, y rechaza los códigos de
    `EPSG_RECHAZADOS` con explicación;
  - `verificar_superposicion(*capas)`.
- [X] T036 [US4] En `geoia/introduccion.py` implementar:
  - `distorsion_utm(lon, lat)` con `pyproj.Proj(32717).get_factors(lon, lat).meridional_scale`,
    en porcentaje con 2 decimales;
  - `medir_distancia(a, b)`: acepta geometrías en 4326 o capas de una fila; transforma a 32717
    y devuelve `{"metros", "distorsion_pct", "aviso"}`, con aviso si la distorsión supera
    0,3 %;
  - `medir_area(capa)`: devuelve un DataFrame con `area_m2` y `area_km2`, calculados en 32717.
- [X] T037 [US4] Agregar al cuaderno la sección **§5 Ver los datos en un mapa web**:
  - el código del guion tal cual, con los 10 vértices;
  - el marcador invertido `[-78.488945, -0.208713]` y la explicación de la trampa
    [latitud, longitud];
  - la tabla de librerías;
  - el uso de `gi.mapa_zona_epn()`.
- [X] T038 [US4] Agregar al cuaderno la sección **§6 Sistema de coordenadas**:
  - tablas geográfico/proyectado, elipsoide, datum y zonas UTM;
  - una celda con `set_crs` frente a `to_crs` que muestra los números antes y después;
  - el área de la Zona EPN en 4326 (mostrar la advertencia) y en 32717;
  - la distancia A–B;
  - la tabla de distorsión para Quito, Esmeraldas, Amazonía este y Galápagos con
    `gi.distorsion_utm`;
  - las coordenadas UTM de Quito y Esmeraldas (mayor a 10 000 000);
  - la superposición fallida de una geometría sin sistema y su corrección.

**Checkpoint**: las historias US1 a US4 funcionan: el núcleo práctico P1 está completo.

---

## Phase 7: User Story 5 - Mapas oficiales de Ecuador (Priority: P2)

**Goal**: filtrar y dibujar provincias, cantones y parroquias del INEC (FR-017 a FR-019).

**Independent Test**: filtrar "Guayas" y "Zamora Chinchipe" da 2 provincias; con "Atlantis",
el error lista las válidas.

### Tests for User Story 5

- [X] T039 [P] [US5] Agregar a `tests/test_introduccion.py`:
  - `filtrar_provincias(["guayas", "19"])` devuelve 2 filas;
  - `filtrar_provincias("Pichincha", nivel="cantones")` devuelve solo cantones con código que
    empieza con "17";
  - `mapa_estatico` devuelve una `Figure`.

### Implementation for User Story 5

- [X] T040 [US5] En `geoia/introduccion.py` implementar
  `filtrar_provincias(provincias, nivel="provincias")` con `_resolver_provincia`. Implementar
  también `mapa_estatico(capa, columna=None, titulo="", puntos=None)` con `capa.plot`: leyenda
  si hay `columna`, ejes en grados, y "(simulado)" en el título si `capa["origen"]` es
  "simulado".
- [X] T041 [US5] Agregar al cuaderno la sección **Ecuador en datos (parte 1)**:
  - cargar los tres niveles;
  - tabla de códigos (2, 4 y 6 dígitos) y comprobación de la jerarquía;
  - mapa de Ecuador;
  - mapa de Guayas y Zamora Chinchipe;
  - mapa de los cantones de Guayas;
  - mapa interactivo de una provincia con `gi.mapa_interactivo`;
  - nota sobre la zona 90 y sobre Galápagos como multipolígono (gancho §4).

---

## Phase 8: User Story 7 - Datos simulados del curso (Priority: P2)

**Goal**: población simulada, delitos simulados, tasas y tabla de frecuencias (FR-020 a FR-023).
Se implementa antes que US6.

**Independent Test**:
- generar dos veces da resultados idénticos;
- cada delito está dentro de su parroquia y cada provincia tiene al menos 10;
- `calcular_tasa(60, 40_000)` da 150;
- Guayas y Pichincha son las provincias más pobladas;
- el cantón pequeño destacado está entre las 10 tasas más altas pero fuera de los 10 conteos
  más altos.

### Tests for User Story 7

- [X] T042 [P] [US7] Agregar a `tests/test_introduccion.py` las pruebas de población y delitos.
  Comprobar que:
  - `simular_poblacion()` es idéntica con la misma semilla, el total está entre 17 500 000 y
    18 500 000, la zona 90 tiene 0 y las dos provincias más pobladas son Guayas ("09") y
    Pichincha ("17");
  - `simular_delitos()` tiene 10 000 filas y columnas según [data-model.md](data-model.md);
  - `categoria` solo toma "contra la propiedad" y "contra la vida";
  - `tipo` pertenece a la lista cerrada;
  - las fechas son de 2025;
  - cada provincia 01 a 24 tiene al menos 10 delitos y la 90 tiene 0;
  - un `sjoin` con las parroquias confirma que el 100 % de los puntos cae en su
    `codigo_parroquia`;
  - el resultado es idéntico con la misma semilla.
- [X] T043 [P] [US7] Agregar a `tests/test_introduccion.py` las pruebas de tasas y frecuencias.
  Comprobar que:
  - `calcular_tasa(60, 40_000) == 150` y `calcular_tasa(1000, 2_000_000) == 50`;
  - `calcular_tasa(1, 0)` lanza `ErrorGeoIA`;
  - `tasas_por_zona("cantones")` da 224 filas con `aviso` no vacío cuando la población es menor
    a 5 000;
  - existe un cantón con población menor a 50 000 que está entre las 10 tasas más altas y no
    entre los 10 conteos más altos;
  - `zonas_con_mayor_tasa("parroquias", "Pichincha", 5)` da 5 filas ordenadas por tasa
    descendente;
  - en `tabla_frecuencias(delitos, "categoria")` la última fila tiene
    `frecuencia_relativa_acumulada == 100.0` y la suma de absolutas es 10 000;
  - los vacíos se agrupan como "Sin dato";
  - una variable inexistente da un error que lista las columnas;
  - una variable numérica con más de 50 valores da un error que sugiere intervalos.

### Implementation for User Story 7

- [X] T044 [US7] En `geoia/introduccion.py` implementar `simular_poblacion(semilla=2026)`,
  según [research.md § R4](research.md):
  - lognormal por parroquia (`mean=8`, `sigma=1`);
  - parroquias con código terminado en "50" multiplicadas por 8;
  - cantones "1701" (Quito) y "0901" (Guayaquil) multiplicados por 6;
  - zona 90 = 0;
  - escalar para que el total nacional sea 18 000 000, redondeado a entero;
  - columnas de la parroquia más `poblacion` y `origen`.

  Si después de escalar Guayas y Pichincha no son las dos más pobladas, ajustar los
  multiplicadores; la prueba T042 lo verifica.
- [X] T045 [US7] En `geoia/introduccion.py` implementar
  `simular_delitos(n=10_000, semilla=2026)`, según [research.md § R4](research.md):
  - riesgo lognormal por cantón (`sigma=0.6`);
  - elegir con la semilla un cantón con población menor a 50 000 y fijarle el riesgo máximo
    × 3;
  - multinomial por parroquia proporcional a `poblacion * riesgo`;
  - garantizar al menos 10 por provincia, moviendo delitos desde la parroquia con más casos;
  - puntos con `GeoSeries.sample_points(size=conteos, rng=semilla)` en EPSG:32717 y luego a
    4326;
  - `categoria` con p = [0.85, 0.15];
  - `tipo` por categoría: propiedad ["robo a personas", "robo a domicilio",
    "robo de vehiculos", "hurto"]; vida ["lesiones", "homicidio"];
  - `fecha` uniforme en 2025;
  - `id_delito` de 1 a n y `origen`.

  Caché en `DATOS_GENERADOS/delitos_simulados_{n}_{semilla}.gpkg`: si existe, se lee.
- [X] T046 [US7] En `geoia/introduccion.py` implementar:
  - `calcular_tasa(casos, poblacion, por=100_000)`: escalar o Series, 2 decimales, error si
    la población es ≤ 0;
  - `tasas_por_zona(nivel="cantones", provincia=None, por=100_000)`: agrega delitos y
    población por nivel, con columnas `delitos`, `poblacion`, `tasa` y `aviso` ("población
    pequeña: la tasa puede saltar por azar" si es menor a 5 000; tasa vacía si es 0) y la
    geometría de la zona;
  - `zonas_con_mayor_tasa(nivel, provincia=None, cantidad=5)`: `cantidad` entre 1 y 20, sin
    geometría.
- [X] T047 [US7] En `geoia/introduccion.py` implementar
  `tabla_frecuencias(capa, variable)`, según [data-model.md](data-model.md):
  - vacíos como "Sin dato";
  - orden descendente con empates alfabéticos;
  - relativa con 2 decimales y acumuladas.

  Errores:
  - variable inexistente: lista las columnas disponibles;
  - capa vacía;
  - numérica con más de 50 valores distintos: sugiere intervalos.

  Implementar también `describir_capa(capa)` y `capas_disponibles()`, este con las claves
  "provincias", "cantones", "parroquias", "delitos_simulados", "poblacion_simulada",
  "cafeterias_simuladas", "estaciones_lluvia_simuladas" y "meuse".
- [X] T048 [US7] Agregar al cuaderno la sección **Ecuador en datos (parte 2)**:
  - generar la población y los delitos simulados, con la advertencia "simulado";
  - `describir_capa` de los delitos;
  - tabla de frecuencias por `categoria` y por `tipo`;
  - fórmula de la tasa en LaTeX;
  - tabla "Grande frente a Pequeño" calculada con `gi.calcular_tasa`;
  - las 5 parroquias con mayor tasa en Pichincha.

**Checkpoint**: los datos simulados son reproducibles y están probados; ya se pueden hacer US6,
US8 y US9.

---

## Phase 9: User Story 6 - Reconocer los tres tipos de datos espaciales (Priority: P2)

**Goal**: §7 del guion con geoestadístico (estaciones y Meuse), lattice (conteo frente a tasa) y
patrones de puntos (Quito, Guayaquil y los tres patrones) (FR-024 a FR-026).

**Independent Test**: las figuras se generan sin errores, dicen "simulado" y el mapa de tasas
destaca al cantón pequeño.

### Tests for User Story 6

- [X] T049 [P] [US6] Agregar a `tests/test_introduccion.py`. Comprobar que:
  - `simular_estaciones_lluvia()` da 25 puntos dentro del cantón Quito, con `lluvia_mm` entre
    600 y 1800;
  - `superficie_ilustrativa` devuelve una malla de puntos con `lluvia_estimada_mm` dentro del
    rango de las estaciones;
  - `cargar_meuse()` da 155 puntos en EPSG:4326, con longitudes entre 5,7 y 5,8, columnas
    `plomo`, `zinc`, `cobre`, `cadmio`, `elevacion` y `distancia_rio_m`, y una zona `Polygon`;
  - `graficar_tendencia_meuse("plomo")`, `mapa_conteo_vs_tasa("cantones")`,
    `mapa_patron_delitos("QUITO")` y `graficar_patrones()` devuelven `Figure`, y sus títulos
    contienen "simulado", salvo Meuse;
  - `simular_patron` devuelve 200 puntos para cada tipo;
  - `mapa_patron_delitos("CUENCA")` lanza `ErrorGeoIA`.

### Implementation for User Story 6

- [X] T050 [US6] En `geoia/introduccion.py` implementar, según
  [research.md § R14](research.md):
  - `simular_estaciones_lluvia(n=25, semilla=2026)`: puntos dentro del cantón "1701"; lluvia =
    1000 + 400·(norma de la latitud) + ruido normal (σ = 80), recortada a [600, 1800]; columnas
    `id_estacion` (E01…), `lluvia_mm` y `origen`;
  - `superficie_ilustrativa(estaciones, tamano_celda_m=500, potencia=2)`: malla de puntos en
    32717 dentro del cantón, promedio ponderado por el inverso de la distancia con numpy, y
    devolución en 4326.
- [X] T051 [US6] En `geoia/introduccion.py` implementar `cargar_meuse()`:
  - leer `meuse.txt` desde `Path(skgstat.data.__file__).parent / "samples" / "meuse.txt"`;
  - renombrar `lead` → `plomo`, `zinc` → `zinc`, `copper` → `cobre`, `cadmium` → `cadmio`,
    `elev` → `elevacion` y `dist.m` → `distancia_rio_m`;
  - EPSG:28992 → 4326;
  - `fuente` = "Meuse (paquete sp de R, vía scikit-gstat)";
  - zona = `shapely.concave_hull(union, ratio=0.3)`, rotulada "zona de muestreo aproximada".

  Implementar también `graficar_tendencia_meuse(variable="plomo")`: dos paneles (variable
  frente a longitud y variable frente a latitud), escala logarítmica y tendencia con
  `numpy.polyfit` de grado 2.
- [X] T052 [US6] En `geoia/introduccion.py` implementar
  `mapa_conteo_vs_tasa(nivel="provincias")`: dos mapas coropléticos lado a lado con
  `tasas_por_zona`, "Número de delitos (simulado)" y "Tasa por 100 000 hab. (simulado)", con
  paleta viridis y leyenda, en el estilo de los gráficos 3.3 y 3.4.
- [X] T053 [US6] En `geoia/introduccion.py` implementar `mapa_patron_delitos(canton)` con
  `Literal["QUITO", "GUAYAQUIL"]`: parroquias del cantón en gris y delitos simulados coloreados
  por `categoria`, con el título "Delitos simulados por parroquias de Quito" (estilo de los
  gráficos 3.5 y 3.6). Implementar también `simular_patron(tipo, n=200, semilla=2026)` y
  `graficar_patrones(semilla=2026)`, según [research.md § R15](research.md).
- [X] T054 [US6] Agregar al cuaderno la sección **§7 Los tres tipos**:
  - 7.1: tabla y pregunta "¿qué varía por azar?";
  - 7.2: estaciones y superficie ilustrativa, y Meuse con su mapa y tendencia;
  - 7.3: conteo frente a tasa por provincia y por cantón, la tabla del guion, señalar el cantón
    pequeño destacado y las dos advertencias;
  - 7.4: Quito, Guayaquil y los tres patrones.

  Cada subsección lleva la parte B en "Para saber más", y se incluyen las correcciones de FR-006
  de §7. Agregar un mini-ejercicio: cinco ejemplos para clasificar (SC-010).

---

## Phase 10: User Story 8 - Explorar el tablero (Priority: P2)

**Goal**: portada y página "01 · Introducción" (FR-027 a FR-029, [contracts/tablero.md](contracts/tablero.md)).

**Independent Test**: [quickstart.md § 4](quickstart.md) y la prueba de humo.

### Tests for User Story 8

- [X] T055 [P] [US8] Agregar a `tests/test_introduccion.py` la prueba de
  `mapa_provincia("Pichincha", color_por="tasa")` y de `color_por="conteo"`: devuelve un
  `folium.Map`, su HTML contiene "simulado", y una provincia inválida lanza `ErrorGeoIA`.
- [X] T056 [P] [US8] Crear `tests/test_tablero.py` con
  `streamlit.testing.v1.AppTest.from_file`. Comprobar que:
  - `app/Inicio.py` corre sin excepciones y contiene "simulado";
  - `app/pages/01_introduccion.py` corre sin excepciones con la provincia por defecto, luego
    con "Galápagos" y con la opción "Número de delitos";
  - `geoia.tools.HERRAMIENTAS` tiene 5 elementos (FR-034).

  Usar `timeout=60` en `AppTest.run`.

### Implementation for User Story 8

- [X] T057 [US8] En `geoia/introduccion.py` implementar
  `mapa_provincia(provincia, color_por="tasa", con_delitos=True)`:
  - cantones simplificados de la provincia coloreados con `folium.Choropleth` según la tasa o
    el conteo de `tasas_por_zona`;
  - delitos con `FastMarkerCluster`;
  - leyenda con "(simulado)";
  - encuadre ajustado a la provincia.
- [X] T058 [US8] Crear `app/Inicio.py`:
  - `st.set_page_config(page_title="GeoIA con Python")`;
  - título y propósito del curso (apertura del guion, dos o tres frases);
  - aviso "Los datos marcados como *simulado* no son reales";
  - lista de módulos con `st.page_link("pages/01_introduccion.py", label="01 · Introducción a la geoanalítica")`;
  - sin errores si no existe `.env`.
- [X] T059 [US8] Crear `app/pages/01_introduccion.py`, según
  [contracts/tablero.md](contracts/tablero.md):
  - **Controles**: `st.selectbox` con `listar_provincias()` (por defecto Pichincha),
    `st.radio` "Colorear por" y `st.checkbox` "Mostrar delitos simulados".
  - **Mapa**: `st_folium(gi.mapa_provincia(...), height=550, returned_objects=[])`.
  - **Columna lateral**: `describir_crs`, área con `medir_area`, `zonas_con_mayor_tasa` en
    parroquias y `tabla_frecuencias` por categoría.
  - **Recuadro "¿Conteo o tasa?"**: el gancho del guion.
  - **Caché**: los datos con `st.cache_data`.
  - Solo usa funciones de `geoia.introduccion`.
- [X] T060 [US8] Ejecutar `streamlit run app/Inicio.py` y medir que el cambio de provincia
  tarde menos de 5 s (SC-004). Si no se cumple, reducir la tolerancia de simplificación o
  agrupar los puntos.

---

## Phase 11: User Story 9 - Herramientas del agente (Priority: P3)

**Goal**: cinco herramientas registradas y probadas (FR-030, [contracts/herramientas.md](contracts/herramientas.md)).

**Independent Test**: [quickstart.md § 5](quickstart.md) y `pytest tests/test_tools.py`.

### Tests for User Story 9

- [X] T061 [P] [US9] Crear `tests/test_tools.py`. Comprobar que:
  - los nombres de `HERRAMIENTAS` son exactamente {"listar_provincias",
    "mostrar_mapa_provincia", "describir_capa", "tabla_frecuencias", "zonas_con_mayor_tasa"};
  - cada una tiene `description` no vacía y `args_schema`;
  - con `.invoke`:
    - `listar_provincias` contiene "01 · Azuay";
    - `mostrar_mapa_provincia` con {"provincia": "Manabí"} responde con texto que contiene
      "simulado" y un artefacto `folium.Map` (con `invoke` sobre un `ToolCall`);
    - `describir_capa` con {"capa": "delitos_simulados"} contiene "EPSG:4326";
    - `tabla_frecuencias` con {"capa": "delitos_simulados", "variable": "categoria"}
      contiene "contra la propiedad";
    - `zonas_con_mayor_tasa` con {"nivel": "parroquias", "provincia": "Pichincha"} devuelve
      5 filas;
  - con entradas inválidas ("Atlantis", variable "color", cantidad 0) responden un mensaje con
    los valores permitidos y no lanzan excepciones.

### Implementation for User Story 9

- [X] T062 [US9] Crear `geoia/tools.py` con `langchain_core.tools.tool` y modelos pydantic:
  - **`listar_provincias`**: sin parámetros.
  - **`mostrar_mapa_provincia`**: `response_format="content_and_artifact"`; parámetros
    `provincia: str` (validada con `_resolver_provincia`), `color_por: Literal["conteo","tasa"]`
    y `con_delitos: bool`.
  - **`describir_capa`**: parámetro `capa: Literal[...]` con las 8 capas de
    `capas_disponibles()`.
  - **`tabla_frecuencias`**: parámetros `capa`, `variable: str` y `provincia: str | None`;
    devuelve Markdown.
  - **`zonas_con_mayor_tasa`**: parámetros `nivel`, `provincia` y `cantidad`
    (`Field(ge=1, le=20)`).

  Requisitos comunes:
  - cada herramienta captura `ErrorGeoIA` y `pydantic.ValidationError` y devuelve el mensaje
    con los valores permitidos (`handle_validation_error` / `handle_tool_error`);
  - las descripciones son las de [contracts/herramientas.md](contracts/herramientas.md);
  - al final se declara `HERRAMIENTAS = [...]`.
- [X] T063 [US9] Agregar al final de cada sección del cuaderno la celda "¿Cómo se lo pedirás al
  agente?" (regla 24), con la pregunta en español y la llamada equivalente
  `HERRAMIENTAS[i].invoke({...})` (por ejemplo, §7.3: "¿qué parroquia tiene la tasa más alta en
  Pichincha?").

---

## Phase 12: User Story 10 - Presentación web (Priority: P3)

**Goal**: un HTML autocontenido con el guion: parte A en diapositivas, parte B en notas,
imágenes de dominio público y figuras simuladas (FR-031 y FR-032).

**Independent Test**: [quickstart.md § 6](quickstart.md): abrir sin internet, la tecla N
funciona y el archivo pesa menos de 5 MB.

### Implementation for User Story 10

- [X] T064 [P] [US10] Descargar una sola vez desde Wikimedia Commons (User-Agent genérico
  "GeoIA-curso/1.0", sin datos personales):
  - `File:John_Snow.jpg` → `referencias/r/1_Introduccion/john_snow_retrato.jpg`;
  - `File:Snow-cholera-map-1.jpg` → `referencias/r/1_Introduccion/snow_mapa_colera_1854.jpg`.

  Reducir ambas con Pillow a un máximo de 1600 px y JPEG de calidad 80. Crear
  `referencias/r/1_Introduccion/fuentes_imagenes.md` con, para cada imagen: título, autor o
  fecha, URL de la página en Commons, licencia ("Dominio público", confirmada en la API de
  Commons el 2026-11-03) y fecha de descarga.
- [X] T065 [P] [US10] Crear `presentaciones/figuras_01.py`, un script que use
  `geoia.introduccion` para guardar en `presentaciones/01_introduccion/figuras/` los PNG de:
  - las cafeterías (4 formas);
  - la envolvente;
  - el conteo frente a la tasa por provincia y por cantón;
  - los delitos simulados de Quito y de Guayaquil;
  - los tres patrones;
  - las estaciones y la superficie;
  - la tendencia de Meuse.

  Las figuras se guardan a 150 dpi.
- [X] T066 [US10] Crear `presentaciones/01_introduccion/plantilla.html`, con una diapositiva
  por bloque del guion (Apertura, 1.1 … 8):
  - **Estilo** del capítulo de RPubs: cabecera "GeoIA con Python · Sociedad Ecuatoriana de
    Estadística · Ricardo Robayo Martínez", Helvetica o Arial, fondo blanco, secciones
    numeradas. Colores definidos en `:root`.
  - **Diapositivas**: texto A, tablas y gancho destacado.
  - **Notas**: `<aside class="notas">` con la parte B y sus referencias.
  - **Snow**: dos diapositivas de la broma (texto, sin imágenes de la serie) y luego el retrato
    y el mapa, con pie de fuente y licencia.
  - **Figuras**: las de T065, cada una con el rótulo "simulado".
  - **Orden**: el código (§5 y §6) va después de los conceptos.
  - **Cierre**: glosario y bibliografía al final.
  - **JavaScript interno**: flechas para avanzar o retroceder, N para notas, contador de
    diapositivas.
  - **Diseño**: legible desde 360 px de ancho.
  - **Sin dependencias externas**: ni CDN ni fuentes externas.
- [X] T067 [US10] Crear `presentaciones/construir.py`. Lee `plantilla.html`, reemplaza cada
  `src` de imagen local por un data URI en base64 (JPEG o PNG) y escribe
  `presentaciones/01_introduccion/index.html`. Avisa si el resultado supera 5 MB.
- [X] T068 [US10] Crear `presentaciones/index.html`, el índice del curso con un enlace a
  `01_introduccion/index.html` y el mismo estilo (regla 38).
- [X] T069 [US10] Ejecutar `python presentaciones/figuras_01.py` y
  `python presentaciones/construir.py`. Abrir `index.html` sin internet y verificar las
  imágenes, la tecla N, el peso menor a 5 MB y que todos los temas del guion estén presentes
  (SC-006).

---

## Phase 13: Polish & Cross-Cutting Concerns

**Purpose**: cierre del cuaderno, validación completa y cierre del módulo (regla 36).

- [X] T070 Agregar al cuaderno la sección **§8 Cierre**: texto A, las cinco ideas para llevar y
  el ejercicio final de SC-009 (crear un polígono, asignar y transformar su sistema, medir su
  área, guardarlo en GeoPackage y calcular una tasa), con su solución oculta en `<details>`.
- [X] T071 Agregar al cuaderno la sección **"Comprobación con geoia"**: para cada función escrita
  en clase (cafeterías, polígono, distancia, tasa, tabla de frecuencias), comparar su resultado
  con el de `gi.*` mediante `assert` e imprimir "✔ igual a la versión oficial" (regla 4).
- [X] T072 Agregar al cuaderno el **glosario** y la **bibliografía** del guion (FR-007) al
  final, y revisar que cada término técnico tenga su definición en una frase la primera vez
  que aparece (FR-008, regla 23).
- [X] T073 Revisar `geoia/introduccion.py` con estos criterios:
  - todas las funciones públicas del contrato
    [funciones_geoia.md](contracts/funciones_geoia.md) existen con su firma exacta;
  - cada una tiene docstring completo con su sistema de coordenadas;
  - no quedan textos visibles en inglés.
- [X] T074 Ejecutar
  `.venv\Scripts\python -m pytest tests --nbmake notebooks/01_introduccion.ipynb` y corregir
  hasta que todo pase en Windows. Medir que ninguna celda tarde más de 2 minutos (SC-002).
- [X] T075 Ejecutar todos los pasos de [quickstart.md](quickstart.md), del 1 al 8, incluida la
  tabla § 6b, y anotar los resultados.
- [X] T076 Actualizar `CAMBIOS.md` con el resumen final del módulo 01: piezas, librerías
  agregadas (pyogrio, mapclassify, ipykernel; regla 15) e imágenes de dominio público.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (F1)** → **Foundational (F2)** → historias.
- **US1 (F3)**: solo depende de F2.
- **US2 (F4)**: crea el cuaderno. Las secciones de las demás historias se agregan después en el
  mismo archivo (cambios en serie). T020 necesita las imágenes de T064.
- **US3 (F5)** y **US4 (F6)**: dependen de F2. US4 usa `crear_cafeterias` (T025) para la
  distancia A–B.
- **US5 (F7)**: depende de F2.
- **US7 (F8)**: depende de F2 y de US5 (`filtrar_provincias`).
- **US6 (F9)**: depende de US7 (delitos y tasas) y de US4 (medir en 32717).
- **US8 (F10)**: depende de US7 y de US4 (`mapa_interactivo`, `describir_crs`, `medir_area`).
- **US9 (F11)**: depende de US7 y de US8 (`mapa_provincia`).
- **US10 (F12)**: T064 puede empezar en cualquier momento; T065 depende de US6; T066 a T069
  dependen de T065.
- **Polish (F13)**: al final.

### Within Each User Story

- Las pruebas [P] se escriben primero y deben fallar; luego se implementa.
- `geoia/introduccion.py` y `notebooks/01_introduccion.ipynb` son archivos únicos: sus tareas
  van en serie.

### Parallel Opportunities

- F1: T003, T004, T005 y T006 en paralelo.
- F2: T013 en paralelo con T010 a T012.
- Pruebas: T015, T023, T024, T031, T032, T039, T042, T043, T049, T055, T056 y T061 se escriben en
  paralelo con la implementación de otra historia, porque van en archivos distintos o en
  bloques independientes.
- US10: T064 y T065 en paralelo con las fases 10 y 11.

### Parallel Example: User Story 7

```text
Tarea: "T042 [P] [US7] Pruebas de población y delitos en tests/test_introduccion.py"
Tarea: "T043 [P] [US7] Pruebas de tasas y frecuencias en tests/test_introduccion.py"
Luego, en serie: T044 → T045 → T046 → T047 → T048
```

---

## Implementation Strategy

### MVP First

1. F1 + F2 + **US1**: el entorno se instala y se verifica. Es el primer entregable para los
   participantes.
2. **US2 a US4** (P1): el cuaderno con todo el núcleo conceptual y práctico (geometrías, mapa
   web y sistema de coordenadas). Con esto ya se puede dictar la mitad de la clase.

### Incremental Delivery

3. US5 + US7: Ecuador y los datos simulados.
4. US6: los tres tipos.
5. US8: el tablero.
6. US9: las herramientas.
7. US10: la presentación.
8. F13: cierre, validación y etiqueta `modulo-01`.

Cada incremento se valida con su "Independent Test" antes de seguir.

---

## Phase 14: Ajustes del 2026-11-28 (constitución v4.0.0 y cambio de alcance)

**Purpose**:
- cumplir la constitución v4.0.0;
- trasladar al módulo 02 las tasas, los tres tipos de datos y los delitos simulados (pensum
  vigente). En el módulo 01 quedan solo como adelanto.

- [X] T077 Crear `app/main.py` con `st.Page` y `st.navigation` (regla 2.1); mover la portada a `app/pages/inicio.py`.
- [X] T078 Actualizar `.env.ejemplo` (reglas 17 y 18.1) y `requirements.txt` (sin langchain-openai, con langsmith==0.16.2).
- [X] T079 Agregar `solo_lectura()` en `geoia/introduccion.py` y usarlo en todas las herramientas de `geoia/tools.py` (regla 21.1), con su prueba en `tests/test_tools.py`.
- [X] T080 Crear `tests/evaluacion_agente/` con `preguntas.json` y su prueba (regla 18.1).
- [X] T081 Mover los insumos a `docs-MdRuta/` con los nombres de la regla 38.
- [X] T082 Agregar `chequear_capa` y `mapa_limites_provincia` en `geoia/introduccion.py`, con pruebas.
- [X] T083 Reducir `HERRAMIENTAS` a 4 herramientas de lectura y chequeo; `zonas_con_mayor_tasa` pasa al módulo 02.
- [X] T084 Rehacer `app/pages/01_introduccion.py` como "lectura y chequeo de capas".
- [X] T085 Cuaderno: reemplazar población, delitos, tasas y tres tipos por "7.2 Chequear una capa" y "8. Adelanto del módulo 02".
- [X] T086 Presentación: reemplazar las diapositivas de §7 por "Ecuador en datos" y "Adelanto del módulo 02"; quitar las figuras que ya no se usan.
- [X] T087 Actualizar la especificación, los contratos, la guía de validación y `CAMBIOS.md`; ejecutar todas las pruebas y el cuaderno.
