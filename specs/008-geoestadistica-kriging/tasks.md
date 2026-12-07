---
description: "Lista de tareas del módulo 08 · Geoestadística"
---

# Tasks: Módulo 08 · Geoestadística y machine learning espacial

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/](contracts/) y [quickstart.md](quickstart.md).

**Tests**: SÍ (FR-023). Corren sin internet ni clave: una tabla sintética pequeña con tendencia
conocida para la lógica y las tablas versionadas para las cifras. Si faltan, se saltan.

**Insumos reutilizables**: cada descarga queda en un script con `--help` en español, opciones
para otra zona o periodo y su `fuente.md`, y se registra en `datos/FUENTES.md`. Los scripts
usan el agente de usuario "GeoIA-curso/1.0", pausan entre consultas, reintentan ante el error
429 y escriben el archivo final solo al terminar.

## Phase 1: Setup, constitución y datos

- [X] T001 Enmendar `.specify/memory/constitution.md` a **v4.5.0** (regla 8 e historial). Se
  permiten datos abiertos internacionales de clima y relieve (NASA POWER, CHIRPS, SRTM u otros
  sin clave), consultados en puntos, sin datos de personas, con script reutilizable y
  `fuente.md`, y rotulados "real" o "modelo" con su fuente. La regla 10 no cambia.
- [X] T002 [P] `scripts/descargar_inamhi.py`:
  - opciones `--variable lluvia|temperatura`, `--desde 1981`, `--hasta 2010`, `--minimo-anios 10`
    y `--salida`;
  - lista los recursos del conjunto con la API CKAN de datosabiertos.gob.ec y baja el CSV a una
    carpeta temporal (`;`, decimal `,`, latin-1);
  - solo cuenta años con los 12 meses;
  - excluye lo que cae fuera de las provincias del INEC sin Galápagos y deja una sola estación
    por coordenada (la de más años);
  - escribe `datos/publicos/INAMHI/normal_{lluvia|temperatura}_{desde}_{hasta}.csv` (columnas del
    [data-model](data-model.md), códigos como texto) y `fuente.md`, e imprime cuántas estaciones
    descartó y por qué.
  - **Ejecutarlo** para lluvia y temperatura (≈ 312 y ≈ 73).
- [X] T003 [P] `scripts/descargar_elevacion.py`:
  - opciones `--paso` en km (10), `--zona` (código DPA; por defecto Ecuador continental),
    `--puntos CSV`, `--servicio opentopodata|open-meteo` y `--salida`;
  - arma la malla en EPSG:32717 dentro del polígono;
  - consulta en lotes de 100 puntos con 1,1 s de pausa (OpenTopoData, SRTM 90 m) y convierte las
    alturas nulas en 0 (mar);
  - escribe `datos/publicos/Elevacion/malla_ecuador_10km.csv` (`latitud`, `longitud`, `altura`) y
    `fuente.md`.
  - **Ejecutarlo** (≈ 2 494 puntos).
- [X] T004 `scripts/descargar_nasa_power.py`:
  - opciones `--estaciones CSV` (por defecto la normal de lluvia), `--desde`, `--hasta` y
    `--parametro PRECTOTCORR`;
  - hace una consulta de climatología por punto y convierte mm/día a mm/año;
  - escribe `datos/publicos/NASA_POWER/lluvia_estaciones_1981_2010.csv` y `fuente.md`.
  - **Ejecutarlo** (≈ 3 min). Depende de T002.
- [X] T005 `scripts/descargar_chirps.py`:
  - opciones `--zona 1701`, `--margen-km 15`, `--desde`, `--hasta` y `--simultaneas 4`;
  - consulta ClimateSERV (`datatype=0`, promedio diario en un polígono de 0,05° alrededor de
    cada estación), en tramos de 10 años como máximo, en paralelo, con espera del progreso;
  - escribe `datos/publicos/CHIRPS/lluvia_estaciones_1701_1981_2010.csv` y `fuente.md`.
  - **Ejecutarlo** (≈ 21 min, en segundo plano). Depende de T002.
- [X] T006 [P] Registrar los cuatro productos en `datos/FUENTES.md` (qué es, enlace a la fuente,
  licencia, cómo se regenera y cómo usarlo para otra zona) y en `datos/LEEME.md`.

## Phase 2: Foundational (base de `geoia/geoestadistica.py`)

- [X] T007 Crear `geoia/geoestadistica.py` (`gg`):
  - constantes `VARIABLES`, `MODELOS` (esférico, exponencial y gaussiano, con su nombre en
    scikit-gstat) y `ZONAS` ("pais", "quito");
  - `cargar_estaciones(variable, zona="pais")`: EPSG:4326, `attrs` con la fuente; si falta el
    archivo, el mensaje dice qué script lo genera;
  - `cargar_malla(zona="pais")`: la de 10 km con altura para el país y una de 2 km sin altura
    para Quito (cantón 1701 más 15 km);
  - validaciones con `ErrorGeoIA`, incluido el punto fuera de Ecuador continental;
  - advertencia cuando hay menos de 50 estaciones.

**Checkpoint**: las estaciones y la malla se cargan.

## Phase 3: User Story 2 · Tendencia y estacionariedad (P1)

**Goal**: ver la tendencia antes de interpolar.
**Independent Test**: la temperatura frente a la altura da ≈ -4,45 °C por 1 000 m y r ≈ -0,98.

- [X] T008 [US2] `tendencia(variable="temperatura", eje="altura"|"latitud"|"longitud")`: devuelve
  la pendiente (por 1 000 m o por grado), r, la interpretación y la figura con la recta.

## Phase 4: User Story 3 · Variograma (P1)

**Goal**: medir hasta dónde se parecen los vecinos.
**Independent Test**: el esférico de la lluvia tiene el menor error y un rango ≈ 140 km.

- [X] T009 [US3]
  - `nube_variograma(variable, zona)`: pares en km, con una muestra si son demasiados;
  - `variograma(variable, modelo, clases=15, zona)`: diccionario del modelo de datos, con meseta
    total = parcial + pepita, en km, y la interpretación;
  - `comparar_modelos(variable, zona)`;
  - `grafico_variograma(resultado)`: pepita, meseta y rango marcados.

## Phase 5: User Story 4 · Kriging e incertidumbre (P1)

**Goal**: estimar donde no se midió y decir qué tan seguro es.
**Independent Test**: la desviación es mayor lejos de las estaciones; la validación da kriging
≈ 338 mm frente a ≈ 390 mm de la estación más cercana.

- [X] T010 [US4] `kriging(variable, modelo, zona)`: kriging ordinario de pykrige con los
  parámetros del variograma, en modo puntos, sobre la malla. Devuelve un GeoDataFrame con
  `prediccion`, `desviacion`, `minimo`, `maximo` (95 %, recortado en 0 para la lluvia) y
  `distancia_estacion_km`. Caché de proceso.
- [X] T011 [US4] `predecir_en_punto(variable, latitud, longitud, modelo, zona)`: estación más
  cercana con `cKDTree`, advertencia a más de 50 km e interpretación en español.
- [X] T012 [US4] `validacion_cruzada(variable, modelo, zona)` (dejando una estación fuera;
  kriging y estación más cercana) y su resumen por método.
- [X] T013 [US4] `mapa_kriging(resultado, mostrar="prediccion"|"incertidumbre")`: folium con
  OpenStreetMap, círculos de la malla coloreados, estaciones encima y leyenda con unidades.

## Phase 6: User Story 5 · Regresión kriging (P2)

**Goal**: sumar lo que se sabe (la altura) al kriging.
**Independent Test**: regresión kriging < kriging y < regresión sola en validación cruzada.

- [X] T014 [US5]
  - `regresion_kriging(regresor="bosque"|"recta")`: random forest con la semilla del curso o
    regresión lineal sobre la altura, más kriging de los residuos, predicho sobre la malla con su
    altura real;
  - `comparar_metodos_temperatura()`: tabla de 5 métodos en validación cruzada;
  - la nota del Chimborazo (el bosque no extrapola) se calcula, no se escribe a mano.

## Phase 7: User Story 6 · El dato real frente al modelo global (P1)

**Goal**: ver que el modelo y el satélite no reemplazan a la estación.
**Independent Test**: NASA POWER ≈ 580 mm de error > kriging ≈ 338; en Quito, la estación más
cercana ≈ 242 < kriging ≈ 280 < CHIRPS ≈ 391.

- [X] T015 [US6]
  - `comparar_modelo_global()`: INAMHI, NASA POWER y kriging en validación cruzada por estación,
    con `attrs` de errores y origen;
  - `comparar_quito()`: kriging, estación más cercana, CHIRPS y kriging con CHIRPS (recta + kriging
    de residuos) en validación cruzada, con la tabla por estación en `attrs`;
  - `grafico_medido_estimado(tabla)`.

## Phase 8: Taller y pruebas de las funciones

- [X] T016 `PREGUNTAS_TALLER` y `revisar(ejercicio, respuesta)` (vía `go._revisar_con`) con 5
  preguntas:
  - rango del variograma esférico de la lluvia en km;
  - °C que baja la temperatura por cada 1 000 m;
  - error de validación cruzada del kriging de la lluvia;
  - qué método gana en Quito (texto);
  - lluvia estimada en la EPN.
- [X] T017 `tests/test_geoestadistica.py`:
  - tabla sintética con tendencia y variograma conocidos (sin archivos);
  - validaciones y mensajes de error;
  - meseta total = parcial + pepita;
  - desviación mayor lejos que cerca;
  - mínimo ≥ 0 en la lluvia;
  - punto fuera del país;
  - cifras reales (estaciones, pendiente, ganadores de cada validación) que se saltan si faltan
    los CSV;
  - taller.

## Phase 9: User Story 8 · Agente (P1)

**Goal**: el coordinador delega en un especialista nuevo.
**Independent Test**: sin clave, las 3 herramientas responden; el coordinador de ensayo delega
en "geoestadistica".

- [X] T018 [US8] `geoia/tools.py`: `variograma` (texto + gráfico), `predecir_en_punto` (texto) y
  `mapa_kriging` (texto + mapa), de solo lectura, con pydantic y `Literal`;
  `HERRAMIENTAS_GEOESTADISTICA` (3) y `HERRAMIENTAS` (21).
- [X] T019 [US8] `geoia/agentes/instrucciones.py` y `especialistas.py`: instrucciones,
  `crear_especialista_geoestadistica` y la entrada `"geoestadistica"` en `ESPECIALISTAS`; exportar
  en `geoia/agentes/__init__.py`; doctest de `almacen` (21).
- [X] T020 [US8] 3 preguntas en `tests/evaluacion_agente/preguntas.json` ("modulo": "08"), entre
  ellas la de la EPN. Actualizar `tests/test_tools.py` (nombres 18 a 20), `tests/test_tablero.py`
  (21), `tests/test_agentes.py` (cuatro especialistas y delegación en "geoestadistica") y
  `tests/test_conjunto_evaluacion.py` si aplica.

## Phase 10: User Stories 7 y 9 · Tablero, cuaderno y presentación (P1)

**Goal**: las piezas de clase.
**Independent Test**: la página responde al cambiar la variable y el modelo; los cuadernos corren
sin clave; el taller da ✔ en soluciones.

- [X] T021 [US9] `app/pages/08_geoestadistica.py`:
  - selectores de zona, variable y modelo;
  - pestaña Variograma;
  - pestaña Kriging (mapa de predicción o de incertidumbre y validación);
  - pestaña Punto (latitud y longitud, con la EPN por defecto);
  - pestaña Dato real (NASA POWER y Quito con CHIRPS).

  Registrarla en Análisis de `app/main.py`; pruebas de humo en `tests/test_tablero.py` y
  `gb.revisar_pagina`.
- [X] T022 [US7][US9] `scripts/construir_cuaderno_08.py`, con "Manos a la obra" por sección:
  - §0 librerías;
  - §1 datos del INAMHI;
  - §2 tendencia;
  - §3 variograma;
  - §4 kriging e incertidumbre;
  - §5 regresión kriging;
  - §6 el dato real (país y Quito);
  - §7 cuándo no usar kriging;
  - §8 agente;
  - §9 tablero;
  - §10 correcciones al script de R (verificadas contra el texto del script);
  - §11 taller.

  Generar los dos cuadernos y nbmake.
- [X] T023 [P] [US7][US9] `presentaciones/08_geoestadistica/plantilla.html`:
  - estilo común y chip de cuaderno por lámina;
  - ganchos del insumo, el dato real con la tabla de NASA POWER y ERA5, y el zoom a Quito;
  - "cuándo no usar kriging";
  - fuera de alcance: bloques, cokriging y simulación.

  Además `construir.py` e índice en `presentaciones/index.html`.

## Phase 11: Polish

- [X] T024 `CAMBIOS.md` (módulo 08, cuatro scripts y enmienda v4.5.0), valores de referencia en
  `quickstart.md`, suite completa y nbmake de todos los cuadernos. Commit y etiqueta `modulo-08`
  solo con permiso del autor.

## Phase 12: User Stories 10 y 11 · Machine learning espacial (P1, agregadas el 6 dic)

**Goal**: cerrar el día 8 con random forest, XGBoost y procesos gaussianos frente al kriging.
**Independent Test**: lluvia → gana el kriging; temperatura → los modelos con altura bajan el
error a menos de la mitad.

- [X] T025 Actualizar el insumo "Módulos 6 a 10": 9 módulos (uno por día), calendario del día 8 y
  del día 9, procesos gaussianos en 9.2, el antiguo módulo 10 como 9.6 a 9.9.
- [X] T026 [US10][US11] `geoia/geoestadistica.py`: `variables_espaciales`, `comparar_modelos_ml`,
  `predecir_malla_ml`, `MODELOS_ML`, `NOMBRES_METODOS`; `mapa_kriging` avisa si un modelo no da
  incertidumbre; pregunta `taller_6`.
- [X] T027 [US11] Herramienta `comparar_modelos` (texto + tabla) en `HERRAMIENTAS_GEOESTADISTICA`
  (4) y `HERRAMIENTAS` (22); instrucciones del especialista; pregunta de evaluación.
- [X] T028 [US11] Pestaña "Machine learning" en `app/pages/08_geoestadistica.py` y su prueba.
- [X] T029 Cuaderno: §5 variables, §6 tres modelos, §7 gran comparación (se renumeran §8 a §13);
  presentación: láminas 12 a 14 y ajustes de portada, agenda, agente, cierre, glosario y
  bibliografía.
- [X] T030 Pruebas nuevas en `tests/test_geoestadistica.py`, CAMBIOS.md, suite completa y nbmake.

## Dependencies & Execution Order

- T001 → T002 → (T004, T005 en segundo plano); T003 y T006 en paralelo.
- T007 (necesita T002 y T003) → US2 → US3 → US4 → US5 → US6 (necesita T004 y T005) → T016–T017 →
  US8 → US9 → Polish.
- **Paralelas**: T003 con T002; T006 con todo el resto de la fase 1; T023 con T021–T022.
- **MVP**: Phase 1 (T001–T003), Phase 2 y US3–US4 (variograma y kriging de la lluvia con su
  incertidumbre).

## Implementation Strategy

Primero la enmienda y los datos (el script de CHIRPS corre en segundo plano mientras se construye
lo demás). Después las funciones en el orden de la clase, las pruebas, el agente y, al final, las
piezas de clase con las cifras ya medidas.
