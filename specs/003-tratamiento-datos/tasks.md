---
description: "Lista de tareas del módulo 03 · Tratamiento de datos"
---

# Tasks: Módulo 03 · Tratamiento de datos

**Input**: documentos de diseño en `specs/003-tratamiento-datos/`:
- [plan.md](plan.md) y [spec.md](spec.md);
- [research.md](research.md) (R1–R13) y [data-model.md](data-model.md);
- [contracts/](contracts/) y [quickstart.md](quickstart.md).

Fuente del contenido: `docs-MdRuta/modulos-01-03.md`, Parte III, §16 a §20 (regla 39), y los
scripts de `referencias/r/3_Tratamiento de datos/`.

**Tests**: SÍ se incluyen (FR-032, reglas 31 a 34).
- Las pruebas que necesitan `datos/publicos/Data Points/` llevan la marca `requiere_data_points`
  y se omiten con un mensaje si falta.
- La lógica se prueba también con tablas pequeñas escritas en la prueba.
- La IA se prueba con un modelo falso inyectado, sin red ni clave.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (archivo distinto, sin dependencias pendientes).
- **[USn]**: historia de usuario de [spec.md](spec.md).

### Reglas para quien implemente (aplican a TODAS las tareas)

- **Entorno**: se ejecuta con `.venv\Scripts\python.exe` (recreado con uv el 30 nov, Python
  3.14.7).
- **Reutilizar importando**, sin renombrar ni duplicar (regla 29):
  - `geoia.introduccion` (`gi`): `cargar_limites`, `_resolver_provincia`, `_normalizar_texto`,
    `ErrorGeoIA`, `solo_lectura`, `ATRIBUCION_OSM`;
  - `geoia.operaciones` (`go`): `_exigir_data_points`, `cargar_subcircuitos`, `cargar_osm`,
    `reparar_coordenadas`, `cargar_incidentes`, `homologar_pertenencia`, `_leer_delitos_ecu`,
    `comparar_conteos`, `revisar`.
- **Datos de cajeros**: se usan **sin anonimizar** (decisión del autor, 30 nov). Siempre llevan
  el rótulo "simulado (modificado por el autor)".
- **Sin bucles por provincia ni por subcircuito**: se usan `sjoin`, `shapely` vectorizado y
  matrices de versiones.
- **Medidas en metros**: en EPSG:32717; se entrega en EPSG:4326.
- **Docstrings** en español con qué hace, parámetros, qué devuelve, ejemplo y sistema de
  coordenadas. Los errores usan `ErrorGeoIA`, con qué pasó y cómo corregirlo.
- **IA**: solo Claude (`ChatAnthropic`, modelo de `MODELO_ESPECIALISTA`). Ningún nombre de modelo
  en el código.
- **Texto visible** en español sencillo, a partir de las partes A y B del insumo.

---

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Agregar `geopy==2.5.0` a `requirements.txt` en una sección "Geocodificación (demo
  Nominatim, módulo 03)". Instalar con `uv pip install --python .venv\Scripts\python.exe -r
  requirements.txt`. Agregar `geopy` a la lista de librerías de `geoia/verificar.py`.
- [X] T002 [P] Crear `geoia/tratamiento.py` con:
  - docstring del módulo;
  - imports (`gi`, `go`, numpy, pandas, geopandas, shapely, folium, sklearn);
  - las constantes de [contracts/funciones_geoia.md](contracts/funciones_geoia.md):
    `RANGO_CONTINENTAL`, `CALIDADES`, `SEMAFORO`, `COLORES_SEMAFORO`, `ESCALA_SIMILITUD` y
    `PALABRAS_VACIAS_PROPIAS`;
  - `__all__` vacío, que se llena en cada tarea.
- [X] T003 [P] Crear `tests/test_tratamiento.py` con:
  - los fixtures de tablas pequeñas: cajeros de prueba con los errores de R2;
  - el uso de las marcas `requiere_data_points` y `requiere_osm` de `tests/conftest.py`.

---

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T004 Extraer de `go.revisar` el ayudante privado `go._revisar_con(respuestas, tolerancias,
  ejercicio, respuesta)` en `geoia/operaciones.py`:
  - `go.revisar` queda llamándolo, con la misma firma y la misma salida;
  - las pruebas del 02 siguen pasando sin cambios (regla 29).
- [X] T005 Implementar `convertir_coordenada(serie)` en `geoia/tratamiento.py` (research R7,
  paso 0):
  1. quita `\xa0` y los espacios;
  2. quita la coma final;
  3. cambia la coma decimal por punto;
  4. "NO DEFINIDO" o vacío → `NaN`;
  5. el resto, `to_numeric(errors="coerce")`.
- [X] T006 Implementar `unificar_instituciones(tabla)` en `geoia/tratamiento.py`:
  - normaliza el nombre y aplica la tabla genérica de abreviaturas (BCO, COOP, COAC…);
  - devuelve la tabla y un reporte de "variante → nombre unificado → registros cambiados"
    (FR-006, research R1).
- [X] T007 Implementar en `geoia/tratamiento.py` la lectura de `Cajeros_2020.xlsx` con
  `go._exigir_data_points`, con `dtype=str` y las columnas renombradas como en research R1:
  - `mes` como fecha;
  - `id_registro`;
  - `id_cajero` = institución unificada + "-" + `numero_cajero`;
  - `latitud_leida` y `longitud_leida` (T005);
  - `origen`.
- [X] T008 Implementar en `geoia/tratamiento.py` la resolución de provincia y cantón (research
  R3) y la columna `consistencia` ("ok", "provincia inconsistente (propuesta: XX)" o "ciudad sin
  cruzar"):
  - `codigo_provincia` con `gi._resolver_provincia`, sin fallar si no resuelve;
  - `codigo_canton` buscando la ciudad dentro de su provincia y luego en todo el país;
  - el diccionario corto de sinónimos de ciudad.
- [X] T009 Implementar `cargar_cajeros(validados=True)`:
  - con `validados=False` devuelve la tabla de T007 + T008;
  - con `True`, usa la caché `datos/generados/cajeros_validados_v1.gpkg` (con
    `gi._guardar_cache`); si no existe, la calcula con T019 y T021. Con `validados=True` se
    termina en la Phase 5.
- [X] T010 [P] Crear `scripts/construir_cuaderno_03.py`, copiando la estructura de
  `scripts/construir_cuaderno_02.py`:
  - `md`, `py`, `saber_mas`, `manos_a_la_obra`, `pregunta_taller`, `SOLUCIONES`;
  - destino `notebooks/03_tratamiento.ipynb` o `03_tratamiento_soluciones.ipynb`;
  - portada con el hilo conductor ("la ropa del fin de semana") y la advertencia "simulado
    (modificado por el autor)";
  - celda de imports (`gi`, `go`, `gt`).
- [X] T011 Pruebas de la base en `tests/test_tratamiento.py`:
  - `convertir_coordenada` con `"-0,19 "`, `"-0.19,"`, `"\xa0-78.5"`, `"NO DEFINIDO"` y `""`;
  - `unificar_instituciones` junta "BCO X" y "BANCO X";
  - `cargar_cajeros(False)` tiene 25 028 filas, los códigos son texto y el 100 % tiene
    `codigo_provincia` resuelto o marcado (`requiere_data_points`);
  - `go.revisar` no cambió.

**Checkpoint**: los cajeros se leen y su pertenencia está resuelta. Pasan las pruebas de los
módulos 01 y 02.

---

## Phase 3: User Story 1 - Diagnóstico de calidad (Priority: P1) 🎯 MVP

**Goal**: las cinco dimensiones DAMA sobre la base de cajeros, sin modificarla.

**Independent Test**: `diagnosticar_calidad` entrega 5 filas con conteo, % y ejemplo; la tabla
de entrada queda igual.

### Tests for User Story 1

- [X] T012 [P] [US1] En `tests/test_tratamiento.py`:
  - `diagnosticar_calidad` sobre la tabla pequeña: 5 filas, los conteos esperados y `tabla`
    sin cambios (`equals` con una copia);
  - `revisar_provincia_ciudad` detecta Cayambe en Imbabura y propone 17;
  - con Data Points: validez de la latitud ≥ 106 registros.

### Implementation for User Story 1

- [X] T013 [US1] Implementar `diagnosticar_calidad(tabla)` en `geoia/tratamiento.py`, con las
  reglas de research R2:
  - unicidad: registros repetidos frente a cajeros repetidos entre meses, que no son error;
  - exactitud: rango continental y provincia; si todavía no hay validación, se calcula con un
    `sjoin` simple;
  - Galápagos aparte.
- [X] T014 [US1] Implementar `revisar_provincia_ciudad(tabla)` en `geoia/tratamiento.py`: tabla
  de combinaciones que no cuadran, con su conteo y la propuesta por código DPA.
- [X] T015 [US1] Escribir §16 en `scripts/construir_cuaderno_03.py`, con las partes A y B del
  insumo:
  - las 5 preguntas y el gancho del cajero en el Pacífico;
  - las tres líneas de diagnóstico del insumo;
  - `diagnosticar_calidad` explicada paso a paso;
  - unificar nombres (con el reporte);
  - provincia y ciudad contra la tabla oficial, con el ejemplo "EMESRALDAS";
  - duplicados que no son error;
  - fechas con `to_datetime`, filtrando por fecha.
- [X] T016 [US1] Agregar el ✏️ "Manos a la obra" de §16 en `scripts/construir_cuaderno_03.py`:
  - `PROVINCIA` y `DIMENSION`;
  - muestra la tabla de esa provincia y 5 ejemplos reales de registros afectados.

**Checkpoint**: US1 funciona por sí sola.

---

## Phase 4: User Story 2 - Direcciones con reglas y similitud (Priority: P1)

**Goal**: limpiar, quitar palabras vacías, comparar y clasificar con la escala del script 3.3,
solo dentro del mismo subcircuito.

**Independent Test**: los pares de prueba dan la decisión esperada (SC-006).

### Tests for User Story 2

- [X] T017 [P] [US2] En `tests/test_tratamiento.py`:
  - `limpiar_direccion("Av. Amazonas N36-152 y NNUU, s/n")` → `"AV AMAZONAS N36 152 Y NNUU"`;
  - "Rumiñahui" conserva la Ñ;
  - `None` → `""`;
  - las palabras vacías no tienen dígitos y contienen "SECTOR";
  - los números de casa se conservan;
  - similitud: idénticas = 1, sin palabras en común = 0;
  - `clasificar_similitud([0.5, 0.49, 0.3, 0.25, 0.2, 0.19, nan])` → aprueba, semi aprueba,
    revisar, existen problemas, existen problemas, problemas, sin dirección;
  - `par_mas_parecido` no compara entre grupos distintos ni con el mismo `id_cajero`.

### Implementation for User Story 2

- [X] T018 [US2] Implementar en `geoia/tratamiento.py` (research R4 y R5):
  - `limpiar_direccion`;
  - `palabras_vacias()`, con `lru_cache`, desde `datos/publicos/StopWords/CustomStopWords.xlsx`
    (columna `Palabra`) + `PALABRAS_VACIAS_PROPIAS`, sin palabras con dígitos;
  - `palabras_direccion`;
  - `similitud_direcciones`, con `CountVectorizer(token_pattern=r"(?u)\b\w+\b",
    lowercase=False)` y `cosine_similarity`;
  - `clasificar_similitud`, con `pd.cut(right=False)`;
  - `par_mas_parecido(tabla, columna, grupo, excluir)`: una matriz por grupo, con `codigo_canton`
    si falta el subcircuito;
  - `estandarizar_direcciones`.
- [X] T019 [US2] Escribir §17 en `scripts/construir_cuaderno_03.py`:
  - los cuatro pasos y el gancho de las referencias en Quito;
  - la función del insumo explicada línea a línea;
  - palabras vacías (las del curso + las propias, conservando dígitos);
  - la similitud del coseno con una figura de dos vectores de conteo;
  - la escala;
  - comparar solo dentro del subcircuito ("AV. AMAZONAS" de Quito frente a la de Lago Agrio);
  - `dir_clean` de `Agencias_competencia.xlsx` como ejemplo de lo que hacía R;
  - las cuatro correcciones al script 3.3 (doble `chartr`, valores fijos, `2:n-1` y `which`).
- [X] T020 [US2] Agregar el ✏️ de §17 en `scripts/construir_cuaderno_03.py`:
  - `DIRECCION_1`, `DIRECCION_2` → limpieza, palabras, similitud y decisión;
  - `SUBCIRCUITO` → tabla de pares más parecidos de ese subcircuito, con su decisión.

**Checkpoint**: US2 funciona por sí sola.

---

## Phase 5: User Story 3 - Semáforo de coordenadas y puente con el 02 (Priority: P1)

**Goal**: cada cajero con una sola calidad y su color, comparado con R, con subcircuito por
ubicación; y la caja negra del módulo 02 abierta.

**Independent Test**: suma por color = 25 028; verde + amarillo ≥ 95 %; coincidencia con R
≥ 95 % sobre los emparejados; la caja negra reproduce el 99,65 %.

### Tests for User Story 3

- [X] T021 [P] [US3] En `tests/test_tratamiento.py`, con tablas pequeñas:
  - latitud sin punto decimal → "baja", con la única versión en la provincia;
  - dos versiones válidas en la misma provincia → "ambigua";
  - 3 meses buenos + 1 malo → "media (herencia)" con la **mediana**;
  - punto a 120 m del borde → "media (distancia 150)";
  - sin coordenadas con `imputar=True` → "imputada", fuera de `puntos_para_analisis`;
  - Galápagos → nota de caso especial;
  - cada fila tiene exactamente una calidad.
- [X] T022 [P] [US3] En `tests/test_tratamiento.py`, con `requiere_data_points`:
  - `resumen_semaforo(cargar_cajeros())` suma 25 028 (SC-001);
  - verde + amarillo ≥ 95 %, y ningún verde ni amarillo cae fuera de su provincia (SC-003);
  - `comparar_con_r()["coincidencia"] >= 0.95` sobre las filas emparejadas (SC-002);
  - `explicar_reparacion()` tiene `estado_coordenadas` idéntico, fila por fila, al de
    `go.cargar_incidentes(reparados=True)` (SC-004).

### Implementation for User Story 3

- [X] T023 [US3] Implementar en `geoia/tratamiento.py`:
  - `corregir_latitud(valores)`: las 10 versiones en columnas nombradas; fuera de rango → `NaN`;
  - `corregir_longitud(valores)`: la versión "original" y "-dd.resto".
- [X] T024 [US3] Implementar `validar_coordenadas(tabla, imputar=False)` en
  `geoia/tratamiento.py`, con los pasos 0–7 de research R7, vectorizado:
  - `sjoin within` con las provincias;
  - herencia con la mediana de los "alta" del mismo `id_cajero`, comprobando la provincia, y
    `dispersion_m` en 32717;
  - distancia al polígono declarado en 32717, con el menor umbral entre 100, 150 y 200;
  - matriz de versiones *n × 20* con `shapely.contains`, que da "baja" o "ambigua";
  - "sin corregir";
  - imputación opcional con `representative_point`;
  - columnas del [modelo de datos](data-model.md): `calidad`, `semaforo`, `paso`,
    `version_elegida`, `versiones_validas`, `provincia_detectada`, `distancia_borde_m`,
    `dispersion_m`, `nota`.
- [X] T025 [US3] Implementar en `geoia/tratamiento.py`:
  - `asignar_subcircuito(validados)`: un solo `sjoin(predicate="within")` con
    `go.cargar_subcircuitos()` para verde, amarillo y naranja;
  - `puntos_para_analisis`;
  - `resumen_semaforo(validados, provincia, institucion)`.

  Con esto se completa `cargar_cajeros(validados=True)` con caché (T009).
- [X] T026 [US3] Implementar `comparar_con_r()` en `geoia/tratamiento.py` (research R8):
  - cruza `capa_competencia_1.csv` por (`mes`, `institucion` unificada, `numero_cajero`);
  - aplica la tabla de equivalencias;
  - devuelve la matriz de confusión, la coincidencia y las filas cruzadas.

  Anotar las cifras reales en [quickstart.md](quickstart.md), §4.
- [X] T027 [US3] Implementar `explicar_reparacion(provincia=None)` en `geoia/tratamiento.py`
  (research R10):
  - usa `go._leer_delitos_ecu` y `go.homologar_pertenencia`;
  - calcula `divisor_latitud`, `divisor_longitud`, `versiones_validas_latitud`,
    `versiones_en_provincia`, `seria_ambiguo` y `estado_coordenadas`, con la misma lógica que
    `go.reparar_coordenadas`.
- [X] T028 [US3] Implementar `mapa_semaforo(validados, provincia, institucion, mes)` en
  `geoia/tratamiento.py`:
  - `CircleMarker` vía `GeoJson`, con el color de `COLORES_SEMAFORO`;
  - tooltip con institución, dirección, calidad y nota;
  - leyenda HTML y `gi.ATRIBUCION_OSM`.
- [X] T029 [US3] Escribir §19b en `scripts/construir_cuaderno_03.py`:
  - los 6 filtros y el gancho de los chismes;
  - el rango continental y por qué Galápagos queda fuera;
  - la corrección de longitud ("-7X / -8X", que no sirve para Galápagos);
  - la matriz de versiones de latitud frente a los 10 bloques de R;
  - el aviso "PELIGRO: existen cruces" del script, que aquí es "ambigua";
  - `sjoin` sin bucles;
  - 100, 150 y 200 m en 32717 (en R `sf` medía en la esfera);
  - mediana frente a promedio, y la dispersión;
  - imputar al centroide crea clusters falsos;
  - subcircuito con `within`;
  - la tabla del semáforo, el mapa y la comparación con R (matriz y explicación de las
    diferencias y de los pocos sin emparejar).
- [X] T030 [US3] Escribir el "Puente con el módulo 02" en `scripts/construir_cuaderno_03.py`:
  - `explicar_reparacion` sobre Quito;
  - qué divisor se eligió y por qué;
  - cuántos serían ambiguos con el semáforo;
  - por qué hay incidentes sin subcircuito (S/D o nombre que no cruza);
  - pertenencia frente a ubicación con `go.comparar_conteos`.
- [X] T031 [US3] Agregar los ✏️ en `scripts/construir_cuaderno_03.py`:
  - §19b: `PROVINCIA`, `INSTITUCION` y `MES` → `mapa_semaforo` + resumen;
  - puente: `PARROQUIA` → incidentes por divisor elegido, con tabla y mapa.

**Checkpoint**: US1 a US3 funcionan; es el núcleo de la clase.

---

## Phase 6: User Story 4 - Geocodificación (Priority: P2)

**Goal**: catálogo local determinista y demo con Nominatim que funciona sin internet.

**Independent Test**: una dirección del catálogo da siempre el mismo punto; una inventada da
"sin resultado" con su motivo.

### Tests for User Story 4

- [X] T032 [P] [US4] En `tests/test_tratamiento.py`:
  - con un catálogo pequeño: similitud ≥ 0,50 en el mismo cantón → "encontrado"; otro cantón o
    similitud baja → "sin resultado" con motivo y sin geometría;
  - nunca devuelve un centroide;
  - `geocodificar_nominatim` con `usar_guardado=True` lee el CSV, avisa y no toca la red
    (parchear `geopy` para que falle si se llama);
  - más de 20 direcciones → `ErrorGeoIA`;
  - `muestra_direcciones(30)` es determinista con semilla 2026 y cada `punto_real` está sobre
    ambas vías (`requiere_osm`).

### Implementation for User Story 4

- [X] T033 [US4] Implementar `muestra_direcciones(n=30, semilla=2026)` en
  `geoia/tratamiento.py` (research R6):
  - pares de vías OSM con nombre que se cruzan en Quito urbano;
  - el punto de cruce;
  - número, intersección, referencia y cantón;
  - el texto desordenado;
  - el rótulo "simulado".
- [X] T034 [US4] Implementar en `geoia/tratamiento.py`:
  - `catalogo_geocodificacion()`: calidad alta, una fila por `id_cajero`, el mes más reciente;
  - `geocodificar(direcciones, codigo_canton, umbral=0.50)`.
- [X] T035 [US4] Implementar `geocodificar_nominatim(direcciones, usar_guardado=True)` en
  `geoia/tratamiento.py`:
  - `Nominatim(user_agent="curso-geoia-python")`;
  - `RateLimiter(min_delay_seconds=1)`;
  - `country_codes="ec"`, como máximo 20;
  - si falla la red, usa lo guardado y avisa;
  - calcula `distancia_al_real_m` en 32717.
- [X] T036 [US4] Crear `scripts/demo_nominatim.py`: consulta única del autor con 15 direcciones
  de `muestra_direcciones`. Guarda `datos/publicos/Nominatim/demo_nominatim.csv` y `fuente.md`
  (© colaboradores de OpenStreetMap, ODbL, fecha). **Ejecutarlo una vez, con internet**, y
  versionar el resultado.
- [X] T037 [US4] Escribir §19a en `scripts/construir_cuaderno_03.py`:
  - qué es geocodificar;
  - Google frente a Nominatim frente al catálogo, y por qué se descarta Google (pago, clave,
    términos; la clave del script 3.1 nunca se copia);
  - el catálogo;
  - la demo de Nominatim desde lo guardado, con mapa de resultado frente a punto real;
  - el aviso de la política de 1 consulta por segundo.
- [X] T038 [US4] Agregar el ✏️ de §19a en `scripts/construir_cuaderno_03.py`: `DIRECCION` y
  `CANTON` → resultado del catálogo con su similitud, y un mapa con el punto y el cajero
  encontrado.

---

## Phase 7: User Story 5 - Estandarización con IA, opcional (Priority: P3)

**Goal**: campos fijos validados con Claude; sin clave, se salta con aviso.

**Independent Test**: sin clave, el cuaderno pasa; con un modelo falso, la validación marca "para
revisión" lo inventado.

### Tests for User Story 5

- [X] T039 [P] [US5] En `tests/test_tratamiento.py`:
  - `separar_campos("AV AMAZONAS N36-152 Y NACIONES UNIDAS FRENTE AL CC")` da los 5 campos;
  - `hay_clave_ia()` es `False` con las variables borradas (`monkeypatch`);
  - `estandarizar_direccion_ia` sin clave → `ErrorGeoIA` con el aviso;
  - con un modelo falso que inventa un número → "para revisión";
  - con un modelo falso correcto → "aceptada";
  - si el modelo lanza una excepción → "para revisión";
  - `comparar_metodos` sin clave devuelve solo reglas, con aviso.

### Implementation for User Story 5

- [X] T040 [US5] Implementar en `geoia/tratamiento.py`:
  - `hay_clave_ia()`, con python-dotenv y sin imprimir la clave;
  - `separar_campos(texto)`, con las reglas de research R6;
  - el modelo pydantic `DireccionPorCampos`;
  - `estandarizar_direccion_ia(texto, modelo=None)`:
    - `ChatAnthropic(model=os.environ["MODELO_ESPECIALISTA"], temperature=0)` con
      `.with_structured_output`;
    - la instrucción de no inventar;
    - la validación por palabras contenidas;
    - el `timeout`;
  - `comparar_metodos(muestra, usar_ia=None)`, que también mide la duración.
- [X] T041 [US5] Escribir §18 en `scripts/construir_cuaderno_03.py`:
  - reglas primero, IA después; el gancho del pana que sabe llegar;
  - la tabla de campos;
  - salida estructurada y validación;
  - no inventar;
  - costo y tiempo;
  - medir, no creer, con la tabla de acierto;
  - la celda con `try/except ErrorGeoIA` que, sin clave, muestra el aviso y sigue.
- [X] T042 [US5] Agregar el ✏️ de §18 en `scripts/construir_cuaderno_03.py`: `DIRECCION` →
  campos por reglas y, si hay clave, por IA, uno al lado del otro.

---

## Phase 8: User Story 6 - Taller final y cuaderno completo (Priority: P1)

**Goal**: el taller "¿Cuánto le creemos a los cajeros de Guayas?", con revisión ✔ / ✘ /
pendiente, y el cuaderno de soluciones.

**Independent Test**: en el cuaderno sin resolver, todo dice "pendiente"; en el de soluciones,
todo dice ✔; los dos pasan nbmake.

- [X] T043 [US6] Implementar en `geoia/tratamiento.py`:
  - `PREGUNTAS_TALLER` (taller_1 a taller_5, research R11);
  - `_respuestas_taller()` con `lru_cache`;
  - `revisar(ejercicio, respuesta)` con `go._revisar_con`.

  Agregar sus pruebas: pendiente, ejercicio inválido, correcta e incorrecta
  (`requiere_data_points`).
- [X] T044 [US6] Escribir el taller en `scripts/construir_cuaderno_03.py` con `pregunta_taller`:
  5 preguntas con pista y solución, y la pregunta 6 abierta (mapa + recomendación). Agregar un
  `saber_mas` con los valores de referencia para el expositor.
- [X] T045 [US6] Escribir en `scripts/construir_cuaderno_03.py`:
  - §20 "Del material en R": la tabla de research R13;
  - la "Comprobación con `geoia.tratamiento`": cada función del cuaderno frente a la de
    `geoia`, con `assert`;
  - el cierre y el puente al módulo 04.
- [X] T046 [US6] Generar los cuadernos:

  ```powershell
  .venv\Scripts\python.exe scripts/construir_cuaderno_03.py .
  .venv\Scripts\python.exe scripts/construir_cuaderno_03.py . soluciones
  ```

  Ejecutar nbmake de los dos. Comprobar que:
  - ninguna celda pasa de 2 minutos;
  - el total es menor de 10 minutos (SC-007), sin internet y sin clave.

  Anotar las respuestas del taller y los tiempos en [quickstart.md](quickstart.md), §4.

---

## Phase 9: User Story 7 - Página del tablero (Priority: P2)

**Goal**: el mapa por semáforo, el resumen y la estandarización de una dirección, sin código.

**Independent Test**: la página carga; al elegir Guayas cambian el mapa y el resumen; una
dirección escrita devuelve su versión limpia.

- [X] T047 [US7] Crear `app/pages/03_tratamiento.py` según
  [contracts/tablero.md](contracts/tablero.md):
  - controles: provincia, institución y mes;
  - `gt.mapa_semaforo` con `st_folium`;
  - métricas de `gt.resumen_semaforo`;
  - el expansor del semáforo;
  - el campo de dirección;
  - `st.cache_data`;
  - el aviso si falta Data Points.
- [X] T048 [US7] Registrar la página en `app/main.py`, sección **Datos**: "03 · Tratamiento",
  ícono 🧹.
- [X] T049 [US7] Agregar la prueba de humo en `tests/test_tablero.py`:
  - navega, cambia a Pichincha y escribe una dirección;
  - sin Data Points, comprueba el aviso;
  - comprueba que el cambio tarda menos de 5 s (SC-008).

---

## Phase 10: User Story 8 - Herramientas del agente (Priority: P3)

**Goal**: 3 herramientas de solo lectura, validadas.

**Independent Test**: responden con datos válidos y dan un mensaje claro con datos inválidos;
no escriben archivos.

- [X] T050 [US8] Agregar a `geoia/tools.py`, según
  [contracts/herramientas.md](contracts/herramientas.md), con esquemas pydantic y
  `_de_solo_lectura`:
  - `contar_calidad_coordenadas`;
  - `estandarizar_direccion`;
  - `geocodificar_direccion`.

  Se agregan a `HERRAMIENTAS` después de las 8 existentes.
- [X] T051 [US8] Agregar pruebas en `tests/test_tools.py`:
  - hay 11 herramientas;
  - cada una responde;
  - cada una rechaza una provincia, un cantón o una dirección inválidos;
  - ninguna escribe (dentro de `solo_lectura`).

  Agregar las 3 preguntas a `tests/evaluacion_agente/preguntas.json` con `"modulo": "03"`.

---

## Phase 11: User Story 9 - Presentación web (Priority: P3)

**Goal**: la presentación del módulo 03 con el mismo estilo, ejercicios y taller.

**Independent Test**: se abre sin internet, pesa menos de 5 MB y aparece en el índice.

- [X] T052 [P] [US9] Crear `presentaciones/figuras_03.py`, que guarda JPEG en
  `presentaciones/03_tratamiento/figuras/`:
  - las cinco dimensiones (barras);
  - el semáforo nacional (mapa);
  - la matriz Python frente a R;
  - las versiones de latitud de un punto;
  - dos vectores de similitud;
  - el resultado de Nominatim frente al real.
- [X] T053 [US9] Crear `presentaciones/03_tratamiento/plantilla.html` e `index.html`, copiando
  la estructura de `presentaciones/02_operaciones/`:
  - unas 20 diapositivas con §16 a §19 y el puente;
  - 6 de "Manos a la obra" y 1 del taller;
  - notas del expositor con las correcciones al material en R (R13);
  - meta: < 5 MB.
- [X] T054 [US9] Agregar el enlace al módulo 03 en `presentaciones/index.html`.

---

## Phase 12: Polish & Cross-Cutting Concerns

- [X] T055 Registrar en `CAMBIOS.md` la entrada "2026-11-30 · Módulo 03 · Creación":
  - las piezas;
  - geopy y su justificación (regla 14);
  - `go._revisar_con` (regla 28);
  - los datos de cajeros sin anonimizar (decisión del autor);
  - la clave de Google borrada del historial y revocada;
  - el `.venv` recreado por el bloqueo de Windows;
  - las desviaciones respecto al insumo (solo Claude; muestra simulada).
- [X] T056 Ejecutar la suite completa:
  `.venv\Scripts\python.exe -m pytest tests` y `pytest --nbmake notebooks`, con los 5
  cuadernos. Todo debe pasar (SC-009, regla 30).
- [X] T057 Recorrer [quickstart.md](quickstart.md) escenario por escenario y completar sus
  valores de referencia.
- [X] T058 Marcar todas las tareas [X] y revisar `git status`: que no haya `.env` ni Data
  Points, y que estén `datos/publicos/Nominatim/`. Proponer el commit y la etiqueta `modulo-03`
  al autor, sin hacer push.

---

## Dependencies & Execution Order

- **F1 → F2**: T004 a T009 dependen de T002. T010 es independiente.
- **US1 (F3)**: depende de F2.
- **US2 (F4)**: depende de F2. Puede ir en paralelo con US1, pero los dos escriben en
  `geoia/tratamiento.py` y en el generador, así que van en serie.
- **US3 (F5)**: depende de F2. `par_mas_parecido` sobre cajeros reales necesita el subcircuito
  de T025.
- **US4 (F6)**: depende de US2 (similitud) y US3 (catálogo de calidad alta). T036 necesita
  internet una sola vez.
- **US5 (F7)**: depende de US2 (`separar_campos` usa `limpiar_direccion`) y de T033 (muestra).
- **US6 (F8)**: depende de US1 a US5, porque el cuaderno completo y el taller usan todo.
- **US7 (F9) y US8 (F10)**: dependen de US2 a US4.
- **US9 (F11)**: depende de US1 a US4. Puede ir en paralelo con F9 y F10.
- **F12**: al final.

### Parallel Opportunities

- F1: T002 y T003.
- Pruebas por historia: T012, T017, T021, T022, T032 y T039, que son bloques independientes en
  el mismo archivo y se escriben antes de cada implementación.
- T052 (figuras) en paralelo con F9 y F10.

## Implementation Strategy

1. **MVP**: F1 + F2 + US1 a US3. Con eso hay diagnóstico, direcciones, semáforo comparado con R
   y la caja negra abierta: es el núcleo de la clase.
2. Luego: US4 (geocodificación), US5 (IA opcional), US6 (taller y cuadernos), US7 (tablero),
   US8 (agente), US9 (presentación) y F12.
3. Cada incremento se valida con su "Independent Test" y con las pruebas de los módulos 01 y 02
   (regla 30).
