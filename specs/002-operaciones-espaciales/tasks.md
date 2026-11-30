---
description: "Lista de tareas del módulo 02 · Datos y operaciones espaciales"
---

# Tasks: Módulo 02 · Datos y operaciones espaciales

**Input**: documentos de diseño en `specs/002-operaciones-espaciales/`:
- [plan.md](plan.md) y [spec.md](spec.md);
- [research.md](research.md) (R1–R11) y [data-model.md](data-model.md);
- [contracts/](contracts/) y [quickstart.md](quickstart.md).

Fuente del contenido: `docs-MdRuta/modulos-01-03.md`, §8 y §10 a §15 (regla 39).

**Tests**: SÍ se incluyen (FR-024, reglas 31 a 34). Las pruebas que necesitan
`datos/publicos/Data Points/` llevan la marca `requiere_data_points` y se omiten con un mensaje
claro si la carpeta falta. La lógica se prueba también con datos pequeños de prueba.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (archivo distinto, sin dependencias pendientes).
- **[USn]**: historia de usuario de [spec.md](spec.md).

### Reglas para quien implemente (aplican a TODAS las tareas)

- **Reutilizar el módulo 01 importándolo**, sin renombrar ni duplicar (regla 29):
  `geoia.introduccion` (`calcular_tasa`, `tabla_frecuencias`, `cargar_limites`,
  `_resolver_provincia`, `_normalizar_texto`, `graficar_patrones`, `graficar_geoestadistico`,
  `solo_lectura`, `_guardar_cache`).
- **Uniones siempre por código** (texto), con la tabla espacial a la izquierda. Los conteos por
  zona son **estadísticos por la pertenencia declarada**, nunca por unión espacial
  ([research.md § R2](research.md)).
- **Medidas en metros** en EPSG:32717; las capas se entregan en EPSG:4326.
- **Rótulos de origen**: "simulado" en incidentes y conteos de delitos; "INEC 2017" en población;
  "encuesta INEC" en las estadísticas de la encuesta (regla 9).
- **Docstrings** en español con qué hace, parámetros, qué devuelve, ejemplo y sistema de
  coordenadas. Los errores usan `ErrorGeoIA`, con qué pasó y cómo corregirlo.
- **Si falta `Data Points`**, el error dice: "Descargue Data Points desde el enlace de
  datos/LEEME.md y póngala en datos/publicos/Data Points/".
- **Texto visible** en español sencillo, a partir de las partes A y B del insumo.

---

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Agregar a `requirements.txt`, en una sección nueva "Bases del curso anterior",
  `rdata==1.1.0` y `openpyxl==3.1.5` (constitución v4.1.0, regla 14). Reinstalar con
  `.venv\Scripts\python -m pip install -r requirements.txt` y confirmar que termina sin compilar
  nada.
- [X] T002 [P] Crear `scripts/descargar_osm.py` (solo lo ejecuta el autor, una vez), según
  [research.md § R6](research.md):
  - polígono de la parroquia urbana Quito (`codigo_parroquia == "170150"`, con
    `gi.cargar_limites`);
  - `ox.settings.http_user_agent = "GeoIA-curso/1.0"`;
  - descarga `colegios` (`amenity=school`), `hospitales` (`amenity=hospital|clinic`), `upc`
    (`amenity=police`) y `vias` (`network_type="drive"`, simplificadas);
  - los polígonos de lugares pasan a su punto representativo;
  - columnas `osm_id`, `nombre`, `tipo`, `origen="OpenStreetMap"`; en vías, `tipo_via` y
    `longitud_m`;
  - guarda en `datos/publicos/OSM/<capa>.gpkg` (EPSG:4326) y escribe `datos/publicos/OSM/fuente.md`
    con "© colaboradores de OpenStreetMap", la licencia ODbL y la fecha.
- [X] T003 Ejecutar `.venv\Scripts\python scripts\descargar_osm.py` y verificar que hay unos 540
  colegios, 457 hospitales, 195 UPC y 76 126 tramos de vía, y que `vias.gpkg` pesa menos de
  25 MB.
- [X] T004 [P] En `tests/conftest.py`, agregar la marca `requiere_data_points`: un `skipif` que
  revisa si existe `DATOS_PUBLICOS / "Data Points" / "Delitos ECU.xlsx"`, con el motivo
  "Descargue Data Points desde el enlace de datos/LEEME.md". Registrar la marca en
  `pyproject.toml` (`[tool.pytest.ini_options] markers`).
- [X] T005 [P] En `geoia/verificar.py`, agregar a `pruebas_minimas()` la prueba "Data Points en
  su lugar". Comprueba que existen `Delitos ECU.xlsx`, `Base_Delitos.RData` y
  `Data_Sociodemografica.RData`; si falta alguno, el detalle dice cuál y da el enlace de
  `datos/LEEME.md`. Ajustar `tests/test_verificar.py` para que la prueba de entorno completo
  admita que esta línea falle en equipos sin `Data Points`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: lectura de las bases, homologación de pertenencia y reparación de coordenadas, que
usan todas las historias.

- [X] T006 Crear `geoia/operaciones.py` con:
  - un docstring del módulo y sus imports, incluido `from geoia import introduccion as gi`;
  - las constantes `CARPETA_DATA_POINTS = DATOS_PUBLICOS / "Data Points"`,
    `CARPETA_OSM = DATOS_PUBLICOS / "OSM"` y la ruta de `SUBCIRCUITOS.shp`;
  - `_exigir_data_points(archivo)`, que lanza `ErrorGeoIA` con el mensaje del enlace;
  - `_arreglar_texto(texto)`: si contiene "Ã", intenta
    `texto.encode("cp1252").decode("utf-8")` y, si falla, con "latin1"; luego aplica
    `gi._normalizar_texto`;
  - `_leer_rdata(ruta)`: `rdata.conversion.convert(rdata.parser.parse_file(ruta, extension="rda"),
    default_encoding="latin1", force_default_encoding=True)`, silenciando los avisos de
    decodificación.
- [X] T007 En `geoia/operaciones.py`, implementar `tipos_de_delito()`, que devuelve los 29 tipos de
  `Delitos ECU` ordenados (constante calculada una vez y guardada en el módulo), y
  `homologar_pertenencia(tabla)`, según [research.md § R2](research.md):
  - de `gi.cargar_limites("parroquias")` construir los diccionarios (provincia) → código de 2
    dígitos, (provincia, cantón) → 4 dígitos y (provincia, cantón, parroquia) → 6 dígitos, con
    nombres pasados por `_arreglar_texto`;
  - de `SUBCIRCUITOS.shp`, el diccionario (provincia, subcircuito) → `COD_SUBCIR`;
  - asignar `codigo_provincia`, `codigo_canton`, `codigo_parroquia` y `codigo_subcircuito` (texto
    o vacío);
  - devolver `(tabla, reporte)`, donde `reporte` da, para cada nivel, el total, los que no tienen
    código y los 10 nombres más frecuentes que no cruzaron. "S/D" cuenta aparte, como "sin dato".
- [X] T008 En `geoia/operaciones.py`, implementar `reparar_coordenadas(tabla)`, la caja negra de
  [research.md § R3](research.md):
  - candidatos `valor / 10**k` para k de 0 a 19 dentro del rectángulo del Ecuador
    (`gi.LIMITES_ECUADOR`);
  - la longitud toma su primer candidato válido;
  - para la latitud se prueba en orden y se elige el primer candidato cuyo punto
    (`shapely.contains`, vectorizado) cae en el polígono de `codigo_provincia`;
  - agrega `latitud`, `longitud` y `estado_coordenadas` ("reparada" o "sin reparar").

  Incluir en el docstring: "Caja negra: se explica a fondo en el módulo 03".
- [X] T009 En `geoia/operaciones.py`, implementar `cargar_incidentes(reparados=True)`, según
  [data-model.md](data-model.md) "Incidente":
  - lee `Delitos ECU.xlsx` con openpyxl;
  - renombra a `fecha`, `hora` (texto `HH:MM`), `delito`, `provincia`, `canton`, `parroquia`,
    `subcircuito`, `latitud_original` y `longitud_original`;
  - agrega `id_incidente` y `origen="simulado"`;
  - aplica `homologar_pertenencia` y, si `reparados`, `reparar_coordenadas`, y arma la geometría
    (vacía si está "sin reparar") en EPSG:4326;
  - guarda la caché en `datos/generados/incidentes_reparados.gpkg` con `gi._guardar_cache`
    (respeta `gi.solo_lectura()`) y la lee si existe;
  - con `reparados=False` devuelve un DataFrame sin geometría.
- [X] T010 [P] En `geoia/operaciones.py`, implementar `cargar_poblacion_provincias()`, según
  [data-model.md](data-model.md) "Provincia con población":
  - lee `Base_Delitos.RData` (`base_final_urbana` y `base_final_rural`) por `cod_provincias`
    (texto);
  - `poblacion = urbana["2017"] + rural["2017"]`;
  - indicadores ponderados por población (`prop_pobreza` → `pobreza_pct`, `tasa_desem` →
    `desempleo_pct`, `gini_ingresos` → `gini`, `prop_edad_delinquir` → `jovenes_12_26_pct`);
  - conteos por tipo sumando urbana y rural, con `origen_conteos="simulado"`;
  - se une **por código** a `gi.cargar_limites("provincias")` (espacial a la izquierda);
  - Galápagos y la zona 90 quedan con la población vacía y el aviso "sin población en la base".
- [X] T011 [P] En `geoia/operaciones.py`, implementar `cargar_osm(capa)` (`Literal["vias",
  "colegios","hospitales","upc"]`), que lee `datos/publicos/OSM/<capa>.gpkg` y da un error claro
  si falta, y `cargar_subcircuitos()`, que lee `SUBCIRCUITOS.shp` con `encoding="latin1"`,
  renombra `COD_SUBCIR` → `codigo_subcircuito`, `SUBCIRCUIT` → `subcircuito`, etc., y lo entrega
  en EPSG:4326.
- [X] T012 [P] Crear `tests/test_operaciones.py` con las pruebas de la base:
  - **datos pequeños**: `_arreglar_texto("BAÃ‘OS")` da "BANOS";
  - **datos pequeños**: `reparar_coordenadas` con un DataFrame de 4 filas (Quito con
    `-2.19e12`, que debe dar −0.219…; Guayaquil; un valor ya correcto; uno imposible) da los
    estados esperados;
  - **datos pequeños**: `homologar_pertenencia` con 3 filas inventadas da los códigos esperados
    y el reporte;
  - **`requiere_data_points`**: `cargar_incidentes()` tiene 140 479 filas, al menos 99 % con
    `codigo_parroquia` y al menos 99 % "reparada";
  - **`requiere_data_points`**: `cargar_poblacion_provincias()` suma 16 706 657 y la provincia
    20 tiene la población vacía;
  - `cargar_osm("colegios")` tiene más de 400 puntos en EPSG:4326, y `cargar_subcircuitos()`
    tiene 1 871.
- [X] T013 Crear `notebooks/02_operaciones.ipynb` con un script generador, en el mismo estilo
  que el del módulo 01 (título, índice §8 y §10 a §15, celda de imports con `from geoia import
  operaciones as go` y `herramienta = {...}`), y una celda que revisa si está `Data Points` y,
  si no, muestra el enlace.

**Checkpoint**: `pytest tests/test_operaciones.py` pasa (o se omite lo que necesita `Data Points`).

---

## Phase 3: User Story 1 - Tres tipos de datos espaciales (Priority: P1) 🎯 MVP

**Goal**: §8 del insumo (FR-001).

**Independent Test**: la sección del cuaderno se ejecuta y presenta los tres tipos con su tabla,
sus figuras y el mini-ejercicio.

- [X] T014 [US1] En el cuaderno, sección **§8 Los tres tipos de datos espaciales** (8.1–8.4):
  - texto A y gancho, y parte B en "Para saber más", con las correcciones del insumo ("fijo" es
    "dado de antemano", no se seleccionan sitios, las zonas vienen dadas, "accidentalidad por
    parroquia urbana", las burbujas de Argentina);
  - figuras `gi.graficar_geoestadistico()` y `gi.graficar_patrones()`, y el adelanto de conteo
    frente a tasa (que se desarrolla en US3);
  - mini-ejercicio de 5 ejemplos con las respuestas ocultas.

---

## Phase 4: User Story 2 - Capas de la clase y atributos (Priority: P1)

**Goal**: §10 y §11 (FR-002, FR-004b, FR-006 a FR-008).

**Independent Test**: la unión de la población a las provincias deja sin pareja solo a 20 y 90;
la unión con la espacial a la derecha pierde el mapa; la encuesta da 207 cantones.

### Tests for User Story 2

- [X] T015 [P] [US2] En `tests/test_operaciones.py`, agregar pruebas:
  - `unir_por_codigo` con datos pequeños: la espacial a la izquierda da un GeoDataFrame; el reporte
    cuenta las filas sin pareja; un código numérico lanza `ErrorGeoIA` con "texto";
  - `requiere_data_points`: `agregar_encuesta_por_canton()` tiene datos en 207 cantones, `2302`
    está en el reporte de sin pareja, y los porcentajes de cada fila suman 100 o menos.

### Implementation for User Story 2

- [X] T016 [US2] En `geoia/operaciones.py`, implementar
  `unir_por_codigo(espacial, tabla, columna, como="left")`:
  - exige que la columna sea texto en ambas tablas y, si no, explica el problema del cero
    inicial;
  - usa `merge(..., indicator=True)` con la espacial a la izquierda;
  - devuelve `(GeoDataFrame, reporte)`, con `filas`, `con_pareja` y `sin_pareja` (lista de
    códigos de la tabla que no encontraron polígono).
- [X] T017 [US2] En `geoia/operaciones.py`, implementar `agregar_encuesta_por_canton()`, según
  [research.md § R5](research.md):
  - lee `Data_Sociodemografica.RData`;
  - quita "98 y más" y "No informa" de `Edad` y filtra las edades de 12 a 26;
  - agrupa la educación como el script 2.1 (`Educación Básica`/`Primaria` → primaria;
    `Educación  Media`/`Secundaria` → secundaria; `Superior Universitario`/`Superior no
    universitario`/`Post-grado` → universitario);
  - cuenta por `IdCanton` y por género, y calcula `encuestados` y los porcentajes;
  - une a `gi.cargar_limites("cantones")` con `unir_por_codigo`;
  - `origen="encuesta INEC"`;
  - caché en `datos/generados/encuesta_canton.gpkg`.
- [X] T018 [US2] En el cuaderno, sección **§10 Anatomía y capas**: los tres pisos (`shapely` →
  `GeoSeries` → `GeoDataFrame`) con un ejemplo, la tabla de la lasaña, la carga de incidentes
  (mostrando 5 filas originales con la longitud sin punto y la nota "se repara con una caja
  negra; se explica en el módulo 03"), el reporte de `homologar_pertenencia`, las vías y los
  colegios de OSM, y los subcircuitos. Notas B con las correcciones `sfg`, 4236→4326 y
  sp/rgdal/rgeos.
- [X] T019 [US2] En el cuaderno, sección **§11 Atributos sin romper el mapa**:
  - la tabla R → pandas con un ejemplo por fila sobre provincias con población;
  - el chiste del matrimonio: unir con la espacial a la derecha y mostrar que se pierde el mapa;
  - `unir_por_codigo` con su reporte;
  - el código como número que pierde el cero;
  - la jerarquía `codigo.str[:2]` y `str[:4]`;
  - la tabla de frecuencias de `delito` (versión de clase como en el insumo y `gi.tabla_frecuencias`);
  - `agregar_encuesta_por_canton()`.

---

## Phase 5: User Story 3 - Relaciones, unión espacial, conteo y tasa (Priority: P1)

**Goal**: §12 y §8.3 (FR-009 a FR-012, FR-011b).

**Independent Test**:
- en el ejemplo del blog, el punto 1 está dentro y el punto 2 toca;
- el conteo por provincia suma el total con código;
- `calcular_tasa(60, 40_000) == 150`;
- la comparación en Quito muestra cuántas parroquias coinciden.

### Tests for User Story 3

- [X] T020 [P] [US3] En `tests/test_operaciones.py`, agregar pruebas:
  - `ejemplo_relaciones()`: punto 1 `dentro_de` y `intersecta`; punto 2 `toca` y `intersecta`
    pero no `dentro_de`;
  - `relaciones_espaciales` con `metros` usa EPSG:32717 (dos puntos a ≈ 661 m: `a_menos_de` es
    True con 700 y False con 600);
  - `unir_por_ubicacion` con datos pequeños, incluido un punto en el borde: 0 duplicados;
  - `requiere_data_points`: `contar_por_zona("provincias")` suma los incidentes con
    `codigo_provincia` y tiene `tasa` en 23 provincias; `contar_por_zona("subcircuitos")` informa
    los "S/D"; `tasas_por_provincia()` está ordenada de mayor a menor; `mas_cercano(incidentes de
    Quito, cargar_osm("upc"))` tiene `distancia_m > 0`.

### Implementation for User Story 3

- [X] T021 [US3] En `geoia/operaciones.py`, implementar:
  - `ejemplo_relaciones()`: el polígono, la línea y los 4 puntos del blog, rehechos con shapely
    a partir de `referencias/r/2_DatosYOperaciones`;
  - `relaciones_espaciales(a, b, metros=None)`;
  - `unir_por_ubicacion(puntos, zonas, columnas=None)`: `sjoin` "within", verifica que no haya
    duplicados y devuelve el reporte.
- [X] T022 [US3] En `geoia/operaciones.py`, implementar
  `contar_por_zona(nivel, provincia=None, tipo_delito=None)`:
  - conteo **estadístico** por `codigo_provincia`, `codigo_canton`, `codigo_parroquia` o
    `codigo_subcircuito`;
  - unión por código a la capa (`gi.cargar_limites(nivel, simplificado=True)` o
    `cargar_subcircuitos()`);
  - en "provincias" agrega `poblacion` (de `cargar_poblacion_provincias`), `tasa` con
    `gi.calcular_tasa` y `aviso`;
  - columna `incidentes` con 0 donde no hay;
  - atributo `attrs["reporte"]` con los incidentes sin código;
  - valida `tipo_delito` contra `tipos_de_delito()`.

  Implementar también `tasas_por_provincia(tipo_delito=None)`, ordenada por tasa.
- [X] T023 [US3] En `geoia/operaciones.py`, implementar `mas_cercano(puntos, lugares,
  columna_nombre="nombre")` (`sjoin_nearest` en 32717, con `distancia_m`) y
  `comparar_conteos(canton="1701")` (FR-011b): conteo por pertenencia declarada frente a conteo
  por unión espacial con las coordenadas reparadas, por parroquia del cantón; devuelve la tabla y
  el porcentaje de parroquias con igual conteo.
- [X] T024 [US3] En el cuaderno, sección **§12 Relaciones espaciales**:
  - la tabla de relaciones con su chiste;
  - el ejemplo del blog;
  - unión espacial con datos de clase;
  - el **conteo por pertenencia declarada** y la tasa por provincia ("Grande frente a Pequeño" con
    `gi.calcular_tasa`, aviso de poca población);
  - el mapa de conteo frente a tasa;
  - `comparar_conteos("1701")`;
  - la UPC más cercana con `mas_cercano`.

  Notas B: trampa del borde, distancias en grados, vecino más cercano.

---

## Phase 6: User Story 4 - Geoprocesos (Priority: P2)

**Goal**: §13 (FR-013 a FR-015).

**Independent Test**:
- el buffer de 300 m de un punto mide ≈ 282 700 m²;
- `contar_cerca_de` cuenta cada incidente una vez;
- la tasa disuelta es igual a la suma de incidentes entre la suma de población.

### Tests for User Story 4

- [X] T025 [P] [US4] En `tests/test_operaciones.py`, agregar pruebas:
  - `zona_de_influencia` de un punto en Quito con 300 m da un área entre 282 000 y 283 500 m², y
    `metros=0` lanza un error;
  - `interseccion` y `recortar` con datos pequeños;
  - `disolver_por` sobre 3 zonas de prueba recalcula la tasa con los totales (no el promedio);
  - `requiere_data_points`: `contar_cerca_de("colegios", 300)` da `incidentes_unicos` menor o
    igual a la suma de `incidentes_por_lugar`.

### Implementation for User Story 4

- [X] T026 [US4] En `geoia/operaciones.py`, implementar:
  - `zona_de_influencia(capa, metros)`: 32717 → buffer → 4326;
  - `contar_cerca_de(lugar, metros=300, tipo_delito=None)`: incidentes reparados dentro de la
    unión de buffers en Quito urbano, con `incidentes_unicos` y una tabla por lugar;
  - `interseccion(a, b)` con `overlay`;
  - `recortar(capa, mascara)` con `clip`;
  - `disolver_por(capa, columna, sumar)`: `dissolve` con suma y `tasa` recalculada si hay
    `incidentes` y `poblacion`.
- [X] T027 [US4] En el cuaderno, sección **§13 Geoprocesos**:
  - la tabla y el gancho de la distancia social;
  - el buffer en grados (mostrar que cubre el planeta) frente a metros;
  - delitos a menos de 300 m de un colegio;
  - intersección de una parroquia con los radios;
  - recorte de vías a una parroquia;
  - disolución de parroquias en cantones y de provincias en regiones (`REN_CODIGO`), sumando y
    recalculando la tasa.

  Notas B: el promedio del script 2 y las opciones de `overlay`.

---

## Phase 7: User Story 5 - Mapas (Priority: P2)

**Goal**: §14 (FR-016 a FR-018).

**Independent Test**:
- tres cortes dan tres leyendas distintas;
- el calor cae sobre el Ecuador;
- los puntos no se desplazan.

### Tests for User Story 5

- [X] T028 [P] [US5] En `tests/test_operaciones.py`, agregar pruebas:
  - `mapa_coropletico` con cada corte devuelve un `folium.Map` cuyo HTML contiene el nombre del
    corte;
  - `mapa_de_calor` con 3 puntos de Quito tiene latitudes negativas cercanas a −0.2 en el HTML;
  - `mapa_de_puntos` con 10 puntos conserva las coordenadas exactas, y con `maximo=5` avisa
    "se muestran 5 de 10";
  - `requiere_data_points`: `mapa_incidentes("Pichincha", tipo_mapa=t)` funciona para los 4
    tipos.

### Implementation for User Story 5

- [X] T029 [US5] En `geoia/operaciones.py`, implementar:
  - `mapa_coropletico(capa, columna, corte="quantiles", clases=5, etiquetas=None)` con
    `explore(scheme=..., k=...)`, leyenda "columna · corte · k clases" y etiquetas en
    `representative_point()`;
  - `mapa_de_puntos(incidentes, color_por="delito", maximo=5000)`: CircleMarker sin
    desplazamiento, con una muestra con semilla 2026 y aviso;
  - `mapa_de_grupos(incidentes)` (FastMarkerCluster);
  - `mapa_de_calor(incidentes)` (HeatMap con [lat, lon]);
  - `mapa_incidentes(provincia, tipo_delito=None, tipo_mapa="coropletico")`: coroplético de tasa
    por provincia (resaltando la elegida) o puntos, grupos o calor de esa provincia, con
    LayerControl y mapa base OpenStreetMap (CartoDB pide clave);
  - `graficar_conteo_vs_tasa_provincias(tipo_delito=None)` (matplotlib, sin Galápagos, rotulado
    "simulado").
- [X] T030 [US5] En el cuaderno, sección **§14 Mapas**:
  - la tabla de mapas y el chiste del chisme;
  - el mismo coroplético con tres cortes;
  - puntos por tipo de delito (Iñaquito, como en el script);
  - grupos, calor y capas con LayerControl;
  - la trampa [lat, lon] en HeatMap.

  Notas B: el "mapa de calor" del script era un coroplético, la escala log, el jitter, Stamen y el
  punto representativo.

---

## Phase 8: User Story 6 - Página del tablero (Priority: P2)

**Goal**: [contracts/tablero.md](contracts/tablero.md) (FR-020).

**Independent Test**: la prueba de humo navega a la página y prueba los 4 tipos de mapa.

- [X] T031 [P] [US6] En `tests/test_tablero.py`, agregar:
  - navegación con `switch_page("pages/02_operaciones.py")` sin excepciones;
  - con `Data Points`, recorrer los 4 tipos de mapa;
  - sin `Data Points`, verificar que aparece el aviso con "LEEME".
- [X] T032 [US6] Crear `app/pages/02_operaciones.py` según
  [contracts/tablero.md](contracts/tablero.md):
  - controles de provincia, tipo de delito, tipo de mapa y corte;
  - `st_folium` del mapa de `go.mapa_incidentes`;
  - ranking de `go.tasas_por_provincia`, las 10 parroquias con más incidentes de la provincia y
    la tabla de frecuencias por delito;
  - caché con `st.cache_data`;
  - aviso y `st.stop()` si falta `Data Points`.
- [X] T033 [US6] Registrar la página en `app/main.py`, sección "Análisis" (`st.Page(PAGINAS /
  "02_operaciones.py", title="02 · Operaciones", icon="🗺️")`), y agregar su enlace en
  `app/pages/inicio.py`.

---

## Phase 9: User Story 7 - Herramientas del agente (Priority: P3)

**Goal**: [contracts/herramientas.md](contracts/herramientas.md) (FR-021).

**Independent Test**: `tests/test_tools.py` y `tests/evaluacion_agente/` pasan; las herramientas
no escriben archivos.

- [X] T034 [P] [US7] En `tests/test_tools.py`, agregar:
  - los 8 nombres esperados;
  - con `requiere_data_points`, respuestas válidas de las 4 herramientas nuevas;
  - mensajes ante entradas inválidas (tipo de delito "volar", metros 5, cantidad 0);
  - que no escriben archivos, ampliando la prueba existente.
- [X] T035 [US7] En `geoia/tools.py`, agregar las 4 herramientas, cada una con
  `@_de_solo_lectura` y pydantic:
  - `contar_por_zona`;
  - `calcular_tasa` (ranking de provincias);
  - `zona_de_influencia` (`content_and_artifact`, con un mapa de los radios y los incidentes);
  - `mostrar_mapa_incidentes` (`content_and_artifact`).

  `tipo_delito` usa `Literal` con los 29 tipos. Si falta `Data Points`, responden con el
  mensaje del enlace. Agregarlas a `HERRAMIENTAS` después de las 4 del módulo 01, sin
  reordenarlas.
- [X] T036 [US7] En `tests/evaluacion_agente/preguntas.json`, agregar las 4 preguntas del
  contrato con `"modulo": "02"`. Hacer que la prueba de evaluación omita (con
  `requiere_data_points`) las preguntas del módulo 02 si falta la carpeta.
- [X] T037 [US7] Agregar al final de cada sección del cuaderno la celda "¿Cómo se lo pedirás al
  agente?" con la herramienta correspondiente.

---

## Phase 10: User Story 8 - Presentación (Priority: P3)

**Goal**: FR-022.

**Independent Test**: abre sin internet, la tecla N funciona, las figuras dicen "simulado" y pesa
menos de 5 MB.

- [X] T038 [P] [US8] Crear `presentaciones/figuras_02.py`. Guarda en
  `presentaciones/02_operaciones/figuras/` (JPEG, 100 dpi):
  - patrones y geoestadístico (del módulo 01);
  - conteo frente a tasa por provincia;
  - coroplético con tres cortes;
  - delitos simulados en Quito y Guayaquil por subcircuito, rehechos como los gráficos de la
    tesis;
  - buffers de colegios;
  - disolución.
- [X] T039 [US8] Crear `presentaciones/02_operaciones/plantilla.html`, en el mismo estilo y con
  el mismo JavaScript que `01_introduccion/plantilla.html`:
  - una diapositiva por tema de §8 y §10 a §14, con su gancho y la parte B en
    `<aside class="notas">`;
  - los conceptos antes del código;
  - figuras con "simulado";
  - cierre con el puente al módulo 03 ("¿la pertenencia declarada coincide con el lugar?").
- [X] T040 [US8] Ejecutar `presentaciones/figuras_02.py` y
  `presentaciones/construir.py 02_operaciones`, agregar el enlace del módulo 02 en
  `presentaciones/index.html` y verificar sin internet que pesa menos de 5 MB.

---

## Phase 11: Polish & Cross-Cutting Concerns

- [X] T041 En el cuaderno, sección **§15 y cierre**:
  - qué se tomó de cada script y qué pasa al módulo 03;
  - comprobación de las funciones de clase (tasa, frecuencias, unión por código) contra
    `geoia.operaciones` (regla 4);
  - glosario de los términos nuevos;
  - bibliografía del insumo.
- [X] T042 Revisar que cada función pública de `geoia/operaciones.py` cumpla el contrato
  [contracts/funciones_geoia.md](contracts/funciones_geoia.md) (firma, docstring con sistema de
  coordenadas, prueba) y que ningún texto visible quede en inglés.
- [X] T043 Ejecutar `.venv\Scripts\python -m pytest tests --nbmake
  notebooks/01_introduccion.ipynb notebooks/02_operaciones.ipynb` y corregir hasta que todo pase
  (regla 30). Medir que ninguna celda tarde más de 2 minutos.
- [X] T044 Ejecutar [quickstart.md](quickstart.md) completo y anotar los valores de referencia.
- [X] T045 Actualizar `CAMBIOS.md` con el módulo 02:
  - piezas;
  - librerías rdata, openpyxl y mapclassify (regla 15);
  - datos usados y su origen;
  - descarga única de OSM;
  - las tres diferencias con el insumo aprobadas por el autor (tasas por provincia, conteo por
    pertenencia, `Delitos ECU`).

---

## Phase 12: Ejercicios en clase y taller final (FR-026, FR-027)

**Origen**: pedido del autor después de implementar: los datos descargados casi no se usaban y
no había ejercicios aplicados.

- [X] T046 En `geoia/operaciones.py`, agregar `PREGUNTAS_TALLER` y `revisar(ejercicio,
  respuesta)`: responde ✔, ✘ o "pendiente" (con `None` o `...`), nunca muestra el valor
  correcto; tolerancia de ±5 m en la distancia promedio y de ±0,5 en los conteos.
- [X] T047 [P] En `tests/test_operaciones.py`, probar `revisar`: pendiente, ejercicio inválido,
  respuestas correctas e incorrectas y que la salida no revele la respuesta.
- [X] T048 En el generador del cuaderno, agregar "Manos a la obra" al final de §10 (capa OSM
  sobre Quito), §11 (encuesta por cantón), §12 (líneas al lugar más cercano), §13 (incidentes a
  varias distancias) y §14 (el mismo dato en cuatro mapas).
- [X] T049 En el generador, agregar el taller final antes de §15, con las preguntas 1–5 revisadas
  y la pregunta 6 (mapa y recomendación) sin revisión automática.
- [X] T050 Generar `notebooks/02_operaciones_soluciones.ipynb` con el mismo generador
  (argumento `soluciones`) y verificar que las 5 respuestas den ✔.
- [X] T051 [P] En `presentaciones/02_operaciones/plantilla.html`, agregar 5 diapositivas "Manos
  a la obra" y una del taller final; reconstruir `index.html` (menos de 5 MB).
- [X] T052 Actualizar `quickstart.md`, `contracts/funciones_geoia.md` y `CAMBIOS.md`; ejecutar la
  suite completa con los tres cuadernos.

## Dependencies & Execution Order

- **F1 (preparación) → F2 (base)**: T003 necesita internet una sola vez; T006 a T011 dependen de
  T001.
- **US1 (F3)**: depende de T013 (el cuaderno).
- **US2 (F4)**: depende de F2.
- **US3 (F5)**: depende de US2 (`unir_por_codigo`, población).
- **US4 (F6) y US5 (F7)**: dependen de F2 y de US3 (`contar_por_zona`); entre sí son
  independientes, salvo que las dos escriben en `geoia/operaciones.py` y en el cuaderno, así que
  van en serie.
- **US6 (F8)**: depende de US3 y US5.
- **US7 (F9)**: depende de US3 a US5.
- **US8 (F10)**: T038 depende de US3 a US5; puede ir en paralelo con F8 y F9.
- **F11 (cierre)**: al final.

### Parallel Opportunities

- F1: T002, T004 y T005.
- F2: T010, T011 y T012.
- Pruebas por historia: T015, T020, T025, T028, T031 y T034 (bloques independientes).
- US8: T038 en paralelo con F8 y F9.

## Implementation Strategy

1. **MVP**: F1 + F2 + US1 a US3. Con eso hay datos, uniones, conteo por pertenencia y tasa por
   provincia: es el núcleo de la clase.
2. Luego, en orden: US4 (geoprocesos), US5 (mapas), US6 (tablero), US7 (agente), US8
   (presentación) y F11 (cierre).
3. Cada incremento se valida con su "Independent Test" y con la suite completa del módulo 01
   (regla 30).
