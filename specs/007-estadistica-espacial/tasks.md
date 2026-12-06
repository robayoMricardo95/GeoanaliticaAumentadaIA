---
description: "Lista de tareas del módulo 07 · Estadística espacial"
---

# Tasks: Módulo 07 · Estadística espacial

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/](contracts/) y [quickstart.md](quickstart.md).

**Tests**: SÍ (FR-023). Corren sin internet ni clave, con la población por parroquia versionada,
mallas hechas a mano y los incidentes del curso.

**Insumos reutilizables** (requisito del autor desde el módulo 06): toda preparación de datos
queda en un script con `--help` en español, opciones para otra zona y su `fuente.md`, y se
registra en `datos/FUENTES.md`.

## Phase 1: Setup y datos

- [X] T001 Ampliar `scripts/preparar_censo.py` con `--nivel parroquia`. Suma `TOTPER` por
  `I01+I02+I03`. `--codigo` es opcional (sin él, todo el país). Escribe
  `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv` (códigos de 6 dígitos como texto) y
  `fuente_parroquias.md`. `--nivel sector` (por defecto) no cambia. **Ejecutarlo** con la base
  ya descargada (`--zip`).
- [X] T002 [P] Registrar la población por parroquia en `datos/FUENTES.md` (qué es, cómo se
  regenera, otra zona) y en `datos/LEEME.md`.

## Phase 2: Foundational (base de `geoia/estadistica.py`)

- [X] T003 Crear `geoia/estadistica.py` (`ge`): `cargar_poblacion_parroquias`,
  `tasa_por_parroquia(tipo_delito=None)` (Ecuador continental, población > 0,
  `attrs["sin_unir"]`) y `pesos_espaciales(zonas, criterio, k=5, metros=10_000,
  tolerancia_m=10)` con su resumen (vecinos, islas, % no nulos), estandarizado por filas.
  Valida criterios con mensajes claros.

**Checkpoint**: la tasa y los pesos de las parroquias se calculan; base para US1 a US4.

## Phase 3: User Story 1 · Escala y autocorrelación (P1)

**Goal**: ver los tres tipos de autocorrelación y el efecto de la escala con un dato real.
**Independent Test**: los patrones simulados dan el signo esperado; la densidad por sector y por
zona dan valores distintos y positivos.

- [X] T004 [US1] En `geoia/estadistica.py`: `malla_ejemplo(patron, lado=10)` (agrupado, ajedrez,
  azar, con semilla del curso) y `densidad_quito(nivel="sector"|"zona")` (área en EPSG:32717).

## Phase 4: User Story 2 · Matriz de pesos (P1)

**Goal**: decidir quién es vecino y ver sus consecuencias.
**Independent Test**: en la malla de 3 × 3, torre/alfil/reina dan 4/4/8 vecinos en el centro y
2/1/3 en las esquinas; en las parroquias, las islas con tolerancia son Jambelí y Puná.

- [X] T005 [US2] En `geoia/estadistica.py`: criterio "alfil" para la malla (reina menos torre) y
  `comparar_criterios(zonas)` (una fila por criterio).

## Phase 5: User Story 3 · I de Moran (P1)

**Goal**: saber si hay patrón y si es significativo.
**Independent Test**: I de la tasa ≈ 0,16 (p = 0,001) y del conteo ≈ 0,01.

- [X] T006 [US3] En `geoia/estadistica.py`: `moran_global(zonas, variable="tasa",
  criterio="reina", permutaciones=999)` con p de una cola, islas excluidas e interpretación en
  español; atajo `zonas="parroquias"` con `tipo_delito`; caché de proceso.
- [X] T007 [US3] `diagrama_moran(...)`: valor estandarizado frente al rezago, cuadrantes
  rotulados y recta de pendiente I.

## Phase 6: User Story 4 · LISA y Getis-Ord (P1)

**Goal**: saber dónde están las zonas calientes, frías y atípicas.
**Independent Test**: cada parroquia cae en un solo grupo; con la corrección, las significativas
no aumentan.

- [X] T008 [US4] `lisa(...)` y `getis_ord(...)` con 9 999 permutaciones, nivel 0,05,
  `significativa_fdr` (`esda.fdr`) y `corregir=False|True`; caché de proceso.
- [X] T009 [US4] `mapa_local(resultado)` con colores fijos (Alto-Alto rojo, Bajo-Bajo azul,
  Alto-Bajo rosado, Bajo-Alto celeste, Caliente/Fría, No significativa gris) y leyenda.

## Phase 7: User Story 5 · HDBSCAN (P2)

**Goal**: encontrar grupos densos de puntos y recordar que no son una prueba.
**Independent Test**: tres grupos simulados más ruido dan tres grupos; en Quito, con tamaño
mínimo 100, ≈ 38 grupos en segundos.

- [X] T010 [US5] `incidentes_quito(tipo_delito=None)` (parroquia 170150, sin "sin reparar"),
  `clusters_puntos(tipo_delito=None, tamano_minimo=100)` (2 a 500, EPSG:32717) y
  `mapa_clusters(resultado)` (envolventes por grupo y muestra del ruido).

## Phase 8: Taller y pruebas de las funciones

- [X] T011 `PREGUNTAS_TALLER`, `revisar(ejercicio, respuesta)` (vía `go._revisar_con`) con 4
  preguntas: I de Moran de robos a personas, número de parroquias Alto-Alto, número de islas
  con reina estricta, grupos de HDBSCAN con tamaño mínimo 50.
- [X] T012 `tests/test_estadistica.py`: malla 3 × 3 (vecinos), signos de los tres patrones,
  suma de la población (16 938 986 con los sin unir), islas con y sin tolerancia, Moran tasa
  frente a conteo, LISA un grupo por zona y corrección que no aumenta, Getis-Ord, HDBSCAN con
  puntos simulados, errores claros y taller.

## Phase 9: User Story 6 · Agente (P1)

**Goal**: el coordinador delega en un especialista nuevo.
**Independent Test**: sin clave, las 3 herramientas responden; el coordinador de ensayo delega
en "estadistica_espacial".

- [X] T013 [US6] `geoia/tools.py`: `moran_global`, `zonas_calientes` (texto + mapa) y
  `clusters_puntos` (texto + mapa), de solo lectura, con pydantic; `HERRAMIENTAS_ESTADISTICA`
  (3) y `HERRAMIENTAS` (18).
- [X] T014 [US6] `geoia/agentes/instrucciones.py` e `especialistas.py`: instrucciones,
  `crear_especialista_estadistica` y la entrada `"estadistica_espacial"` en `ESPECIALISTAS`;
  exportar en `geoia/agentes/__init__.py`.
- [X] T015 [US6] 3 preguntas en `tests/evaluacion_agente/preguntas.json` ("modulo": "07");
  actualizar `tests/test_tools.py` (nombres 15 a 17), `tests/test_tablero.py` (18) y
  `tests/test_agentes.py` (tres especialistas y delegación en "estadistica_espacial").

## Phase 10: User Story 7 · Tablero, cuaderno y presentación (P1)

**Goal**: las piezas de clase.
**Independent Test**: la página responde al cambiar el criterio; los cuadernos corren sin clave;
el taller da ✔ en soluciones.

- [X] T016 [US7] `app/pages/07_estadistica.py` (tipo de delito, criterio, método; I de Moran,
  diagrama, mapa LISA o Getis-Ord; pestaña HDBSCAN) y su registro en Análisis de `app/main.py`;
  pruebas de humo en `tests/test_tablero.py` y `gb.revisar_pagina`.
- [X] T017 [US7] `scripts/construir_cuaderno_07.py`: §0 librerías; §1 escala y autocorrelación;
  §2 vecinos; §3 Moran; §4 LISA y Getis-Ord; §5 HDBSCAN; §6 agente; §7 tablero; §8 correcciones
  al script de R; §9 taller. "Manos a la obra" por sección. Generar los dos cuadernos y nbmake.
- [X] T018 [P] [US7] `presentaciones/07_estadistica/plantilla.html` (estilo común, chip de
  cuaderno, regresión espacial fuera de alcance), `construir.py` e índice.

## Phase 11: Polish

- [X] T019 `CAMBIOS.md` (módulo 07 y ampliación del script del censo), valores de referencia en
  `quickstart.md`, suite completa y nbmake de todos los cuadernos; commit y etiqueta
  `modulo-07` solo con permiso del autor.

## Phase 12: User Story 8 · El Ecuador real (P1, agregada el 5 dic)

**Goal**: probar el método con datos reales y abiertos del ECU 911.
**Independent Test**: 3 629 882 emergencias en 2022; violencia I ≈ 0,40.

- [X] T020 Enmendar la constitución a v4.4.0 (reglas 8 y 25.1): datos abiertos oficiales
  agregados, sin datos de personas, rotulados "real".
- [X] T021 [US8] `scripts/descargar_ecu911.py` reutilizable (`--anio`; lista los meses con la API
  del portal; CSV o XLSX; guarda el conteo por parroquia, servicio y subtipo y `fuente.md`).
  **Ejecutarlo** para 2022. Registrar en `datos/FUENTES.md` y `datos/LEEME.md`.
- [X] T022 [US8] `geoia/estadistica.py`: `cargar_emergencias_ecu911`, `tasa_ecu911` (5 categorías,
  por 1 000 habitantes), `comparar_simulado_real` y la pregunta `taller_5`; pruebas en
  `tests/test_estadistica.py`.
- [X] T023 [US8] Cuaderno: nueva §6 "El Ecuador real" con su "Manos a la obra" (se renumeran §7 a
  §10). Presentación: láminas 13 a 15 y ajustes de separadores, mapa de la clase, cierre,
  glosario y bibliografía.
- [X] T024 CAMBIOS.md, valores de referencia, suite completa y nbmake.

## Dependencies & Execution Order

- Phase 1 → Phase 2 → US1 a US5 (en orden; comparten `geoia/estadistica.py`) → T011–T012 →
  US6 → US7 → Polish.
- **Paralelas**: T002 con T003; T018 con T016–T017.
- **MVP**: Phases 1, 2 y US3 (Moran sobre la tasa por parroquia).

## Implementation Strategy

Primero los datos y la base (tasa y pesos), después las funciones en el orden de la clase, las
pruebas, el agente y, al final, las piezas de clase con las cifras ya medidas.
