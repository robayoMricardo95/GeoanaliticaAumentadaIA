---
description: "Lista de tareas del módulo 06 · Accesibilidad y cobertura"
---

# Tasks: Módulo 06 · Accesibilidad y cobertura

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/](contracts/) y [quickstart.md](quickstart.md).

**Tests**: SÍ (FR-023). Corren sin internet ni clave, con las redes y los sectores versionados.

### Requisito del autor (5 dic): insumos reutilizables

Cada descarga o preparación de datos queda como un **script reutilizable**:
- con opciones para **otra zona** (código de parroquia o cantón del INEC);
- con ayuda (`--help`) en español;
- con su `fuente.md` junto a los datos.

Además, un catálogo `datos/FUENTES.md` explica cada fuente:
- qué es y de qué página sale;
- con qué script se vuelve a generar y qué produce;
- su licencia y cómo adaptarla.

Es la "caja de herramientas" que los participantes se llevan.

## Phase 1: Setup y datos

- [X] T001 Fijar `pyarrow==26.0.1` en `requirements.txt` (regla 14).
- [X] T002 Crear `scripts/descargar_redes.py`, reutilizable:
  - `--parroquia` (por defecto 170150) o `--canton`;
  - `--modos a_pie auto`;
  - `--salida`, `--cache`.

  Descarga con osmnx y guarda en `datos/publicos/OSM/red_<modo>/` (nodos y aristas en parquet
  zstd) con `fuente.md`. **Ejecutarlo**.
- [X] T003 Crear `scripts/preparar_censo.py`, reutilizable:
  - `--codigo` (prefijo DPA: 170150, 0901, 17…);
  - `--zip` (si ya se descargó la base);
  - `--salida`.

  Descarga la base del Censo 2022 por sector a una carpeta temporal, suma `TOTPER` por sector,
  descarga los polígonos de la capa 7 del servicio de cartografía censal, une y guarda
  `datos/publicos/INEC_Censo2022/sectores_<codigo>.gpkg` con `fuente.md`. **Ejecutarlo** para
  170150.
- [X] T004 Crear `datos/FUENTES.md` con todas las fuentes del curso (INEC, OSM, Nominatim, Data
  Points, palabras vacías, Google opcional). Enlazarlo desde `datos/LEEME.md`.

## Phase 2: Funciones (`geoia/accesibilidad.py`)

- [X] T005 `cargar_red` y `resumen_red`, con caché de proceso y minutos por arista.
- [X] T006 `ubicar(punto)`: lat/lon, lugar de OSM por nombre o dirección del catálogo; error si
  está fuera de la zona.
- [X] T007 `ruta_mas_corta`, con la línea recta, el cociente y los mensajes claros.
- [X] T008 `isocrona` (tres métodos y anillos anidados) y `comparar_metodos_isocrona`.
- [X] T009 `cargar_poblacion_sectores`, `cobertura` (varios orígenes, polígono optimizado,
  caché respetando `solo_lectura`) y `zonas_desatendidas`.
- [X] T010 `mapa_cobertura`, `comparar_con_google` (opcional) y el taller (`revisar_propuesta`,
  `PREGUNTAS_TALLER` y `revisar`).
- [X] T011 `tests/test_accesibilidad.py`:
  - grafo pequeño hecho a mano;
  - redes reales;
  - anillos anidados;
  - red ≥ recta;
  - suma de la cobertura;
  - Google simulado;
  - taller.

## Phase 3: Agente

- [X] T012 `geoia/tools.py`: 4 herramientas, `HERRAMIENTAS_DATOS` (11) y
  `HERRAMIENTAS_ACCESIBILIDAD` (4). `geoia/agentes/especialistas.py`: especialista
  "accesibilidad" en `ESPECIALISTAS`; "datos y mapas" usa `HERRAMIENTAS_DATOS`.
- [X] T013 Agregar 4 preguntas a `preguntas.json`. Pruebas en `test_tools.py` (15 herramientas)
  y en `test_agentes.py` (dos especialistas).

## Phase 4: Tablero, cuaderno y presentación

- [X] T014 `app/pages/06_accesibilidad.py` y su registro en el menú (Análisis), con prueba de
  humo y revisión con la lista de chequeo.
- [X] T015 `scripts/construir_cuaderno_06.py`. Incluir una sección "Sus propios insumos": cómo
  volver a correr los scripts para otra zona. Generar los dos cuadernos y ejecutar nbmake.
- [X] T016 `presentaciones/06_accesibilidad/`, con estilo común; enlazarla en el índice.

## Phase 5: Cierre

- [X] T017 `CAMBIOS.md`, la suite completa, los valores de referencia y el commit con etiqueta
  `modulo-06` (con permiso del autor).
