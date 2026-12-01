---
description: "Lista de tareas del módulo 04 · Tableros en Streamlit"
---

# Tasks: Módulo 04 · Tableros en Streamlit

**Input**: documentos de diseño en `specs/004-tableros-streamlit/`:
- [plan.md](plan.md) y [spec.md](spec.md);
- [research.md](research.md) (R1–R10) y [data-model.md](data-model.md);
- [contracts/](contracts/) y [quickstart.md](quickstart.md).

Fuente del contenido: `docs-MdRuta/modulos-04-05.md`, sección "Módulo 4" (regla 39).

**Tests**: SÍ se incluyen (FR-024, reglas 31 a 34).
- Las pruebas que necesitan Data Points usan `requiere_data_points`.
- Las vistas SQLite se prueban en `tmp_path`.
- El clic se prueba a través de `st.session_state["parroquia_clic"]`.

## Format: `[ID] [P?] [Story] Description`

### Reglas para quien implemente

- **Entorno**: `.venv\Scripts\python.exe` (Python 3.14.7).
- **Las páginas solo llaman a funciones de `geoia`**:
  - `gb = geoia.tablero`, `go`, `gt` y `gi`;
  - leen con `st.cache_data`;
  - códigos DPA como texto;
  - nada de `to_crs`, `32717`, `.distance`, `.area` ni `.buffer` en las páginas;
  - nunca claves.
- **Las páginas oficiales deben pasar `gb.revisar_pagina` con los 6 puntos en ✔** (FR-016).
- **Sin herramientas nuevas del agente**: siguen siendo 11.
- **Texto visible** en español sencillo, con los ganchos y las notas B del insumo.

---

## Phase 1: Setup

- [X] T001 Crear `geoia/tablero.py` con:
  - docstring del módulo;
  - imports (`gi`, `go`, `gt`, `sqlite3`, `ast`, `re`);
  - `RUTA_VISTAS = DATOS_GENERADOS / "vistas_tablero.sqlite"`;
  - `LISTA_DE_CHEQUEO` (6 preguntas);
  - `__all__`.
- [X] T002 [P] Crear `tests/test_tablero_funciones.py` con los fixtures (`tmp_path` para la
  base de vistas).
- [X] T003 [P] Crear la carpeta `app/ejemplos/` con un `LEEME.md` corto: "material de clase del
  módulo 04; no forma parte del menú".

## Phase 2: Foundational

- [X] T004 Implementar `opciones_cantones(provincia)` y `opciones_parroquias(canton)` en
  `geoia/tablero.py` (research R3), con capas simplificadas y `codigo` como texto.
- [X] T005 Implementar `indicadores(...)` y `frecuencias_seleccion(...)` en `geoia/tablero.py`
  (research R4). Galápagos da tasa `None`, que se muestra como "sin población".
- [X] T006 Pruebas de T004 y T005:
  - en las 24 provincias, los cantones empiezan con el código de su provincia;
  - los indicadores de cada provincia son iguales a los de `go.tasas_por_provincia`,
    `go.contar_por_zona` y `gt.resumen_semaforo` (SC-002);
  - Galápagos da `tasa` None.

---

## Phase 3: User Story 1 - Cómo funciona un tablero (P1) 🎯 MVP

- [X] T007 [US1] Crear `app/ejemplos/regla_de_oro.py`:
  - lee las parroquias con o sin `st.cache_data`, según
    `st.session_state.get("usar_cache")`;
  - lleva un contador de ejecuciones en `st.session_state`;
  - muestra el tiempo de la lectura.
- [X] T008 [US1] Crear `scripts/construir_cuaderno_04.py` con las utilidades del 03
  (`md`, `py`, `saber_mas`, `manos_a_la_obra`, `pregunta_taller`, `SOLUCIONES`) y escribir:
  - portada y gancho del mesero;
  - 4.1: las cuatro piezas;
  - la regla de oro con AppTest, midiendo los tiempos de 3 ejecuciones sin caché y 3 con
    caché;
  - `session_state` con el contador;
  - las notas B: errores comunes, carpeta `pages/` antigua, separar lógica de pantalla.

  Agregar el ✏️ de la regla de oro: `CAPA` = "provincias" / "cantones" / "parroquias", con los
  tiempos con y sin caché.
- [X] T009 [US1] Actualizar `app/main.py`:
  - secciones Tablero (Resumen, Mapa y `04_taller_cajeros.py` solo si existe) y Asistente;
  - sin quitar páginas.

---

## Phase 4: User Story 2 - Resumen (P1)

- [X] T010 [US2] Crear `app/pages/04_resumen.py` según
  [contracts/tablero.md](contracts/tablero.md):
  - provincia;
  - 4 `st.metric` con su origen;
  - ranking de tasas;
  - tabla de delitos;
  - aviso si faltan los datos;
  - `st.cache_data`.
- [X] T011 [US2] Agregar en `scripts/construir_cuaderno_04.py`: filtros en cadena con
  `gb.opciones_cantones` y `gb.opciones_parroquias`, e indicadores con `gb.indicadores`.
  Agregar el ✏️ `PROVINCIA`: la cadena de filtros y los indicadores de esa provincia.

## Phase 5: User Story 3 - Mapa con filtros en cadena y clic (P1)

- [X] T012 [US3] Implementar en `geoia/tablero.py` (research R5):
  - `mapa_tablero(provincia, canton=None, tipo_delito=None, nivel="parroquias")`;
  - `parroquia_desde_clic(respuesta)`.

  Pruebas:
  - los 3 niveles devuelven un mapa;
  - el clic armado a mano da el código;
  - clic vacío o fuera de toda parroquia → None.
- [X] T013 [US3] Crear `app/pages/04_mapa.py`:
  - filtros en cadena con `key` y `on_change`, que borra lo de abajo;
  - `st_folium(..., returned_objects=["last_active_drawing"])`;
  - `parroquia_clic` en el estado de la sesión;
  - métricas y tabla de la selección;
  - botón "Ver todo".
- [X] T014 [US3] Agregar en `scripts/construir_cuaderno_04.py`:
  - 4.2 con el gancho del póster;
  - del filtro al mapa;
  - del clic al tablero, con un clic armado;
  - las notas B: `returned_objects`, simplificar geometrías, EPSG y pydeck mencionado.

  Agregar los ✏️:
  - `PROVINCIA`, `CANTON` y `NIVEL`: el mapa;
  - `PARROQUIA`: simular el clic y ver los indicadores.

## Phase 6: User Story 7 - Vistas guardadas en SQLite (P2)

- [X] T015 [US7] Implementar en `geoia/tablero.py` (research R7):
  - `guardar_vista`, `listar_vistas` y `cargar_vista`;
  - consultas con `?`;
  - nombre de 1 a 60 caracteres;
  - archivo dañado → se renombra a `.danado` y se avisa;
  - vista incoherente → `ErrorGeoIA`.

  Pruebas en `tmp_path`:
  - guardar y listar;
  - actualizar sin duplicar;
  - cargar en una "sesión nueva" (otra conexión);
  - nombre inválido;
  - vista dañada;
  - archivo corrupto.
- [X] T016 [US7] En `app/pages/04_mapa.py`, agregar "Mis vistas" y "Guardar esta vista".
- [X] T017 [US7] Agregar en `scripts/construir_cuaderno_04.py` la sección corta "Memoria que
  sobrevive": `sqlite3` paso a paso (crear tabla, insertar, consultar con `?`), el estado de la
  sesión frente a la base, y luego `gb.guardar_vista` / `gb.cargar_vista`. Debe decir que en el
  módulo 05 se profundiza.

  Agregar el ✏️ `NOMBRE_VISTA` y `PROVINCIA`: guardar, listar y cargar.

## Phase 7: User Story 4 - Revisión automática de páginas (P1)

- [X] T018 [US4] Implementar en `geoia/tablero.py` (research R6):
  - `revisar_pagina(ruta, provincia_prueba="Azuay", ejecutar=True)`, con los puntos 1–5 por
    análisis del código (`ast` + regex) y el 6 con AppTest;
  - `mostrar_revision(ruta, ...)`;
  - las claves se muestran cortadas.
- [X] T019 [P] [US4] Crear `app/ejemplos/pagina_mala.py` con:
  - la clave falsa `sk-ant-EJEMPLOFALSO123`;
  - `gpd.read_file` sin caché;
  - `.to_crs(32717).buffer(500)`;
  - `codigo_provincia` con `astype(int)` y `== 17`.

  Debe ejecutarse sin excepción, para que solo fallen los puntos 1–5.
- [X] T020 [US4] Pruebas:
  - páginas oficiales (`04_resumen`, `04_mapa`, `05_asistente`, `03_tratamiento`) → 6 ✔;
  - página mala → ✘ en 1, 2, 3, 4 y 5, y ✔ en el 6;
  - la salida nunca contiene `EJEMPLOFALSO123` completo;
  - archivo inexistente → "pendiente".
- [X] T021 [US4] Crear `app/ejemplos/especificacion_taller.md` (research R8) y agregar en
  `scripts/construir_cuaderno_04.py`:
  - 4.3: especificar, generar, revisar y ajustar, con el gancho del practicante;
  - la lista de chequeo;
  - revisión de la página mala frente a la buena;
  - la conexión con Spec Kit;
  - la nota "demo en vivo".

  Agregar el ✏️ `PAGINA`: revisar otra página del tablero.

## Phase 8: User Story 5 - Taller (P1)

- [X] T022 [US5] Crear `app/ejemplos/cajeros_por_institucion.py` (referencia):
  - provincia y, en cadena, institución;
  - métricas;
  - `gt.mapa_semaforo`;
  - tabla.

  Debe pasar los 6 puntos.
- [X] T023 [US5] Agregar en `scripts/construir_cuaderno_04.py` el taller:
  - la especificación;
  - cómo pedirla a Claude Code (texto del pedido);
  - `gb.mostrar_revision("app/pages/04_taller_cajeros.py")`, que da pendiente si no existe;
  - en el cuaderno de soluciones, la revisión de la referencia;
  - la pregunta abierta: ¿qué pidió cambiar y por qué?
- [X] T024 [US5] Generar `notebooks/04_tableros.ipynb` y `04_tableros_soluciones.ipynb` y
  ejecutar nbmake de los dos.

## Phase 9: User Story 6 - Asistente y portada (P2)

- [X] T025 [US6] Crear `app/pages/05_asistente.py`:
  - aviso del módulo 05;
  - ejemplos de preguntas;
  - cómo activar la clave;
  - sin importar ningún cliente de modelo.
- [X] T026 [US6] Actualizar `app/pages/inicio.py`: enlaces a 01–03, Resumen, Mapa y Asistente,
  y "desde el módulo 05".
- [X] T027 [US6] Agregar en `scripts/construir_cuaderno_04.py` la sección 4.4 y el cierre "Cómo
  abrir el tablero".
- [X] T028 [US1] [US2] [US3] [US6] Pruebas de humo en `tests/test_tablero.py`:
  - Resumen: Guayas y Galápagos;
  - Mapa: cambio de provincia, clic simulado, vista en una base temporal, menos de 5 s;
  - Asistente: con y sin clave, sin `langchain_anthropic`;
  - menú: secciones;
  - 11 herramientas;
  - ninguna herramienta importa las funciones de vistas.

## Phase 10: User Story 8 - Nube (opcional) (P3)

- [X] T029 [US8] Crear `app/PUBLICAR_EN_LA_NUBE.md` (research R9), marcado OPCIONAL.

## Phase 11: User Story 9 - Presentación (P3)

- [X] T030 [P] [US9] Crear `presentaciones/figuras_04.py` con:
  - tiempos con y sin caché (AppTest);
  - el esquema del menú;
  - la tabla de la revisión de la página mala.
- [X] T031 [US9] Crear `presentaciones/04_tableros/plantilla.html` (unas 18 diapositivas: 4.1–4.4,
  SQLite, nube opcional, ✏️ y taller) y construir `index.html` (< 5 MB).
- [X] T032 [US9] Agregar el enlace en `presentaciones/index.html`.

## Phase 12: Polish

- [X] T033 `CAMBIOS.md`: entrada del módulo 04, con:
  - las piezas;
  - el desvío "sin herramientas";
  - SQLite (biblioteca estándar);
  - el cambio de la portada;
  - la nube opcional.
- [X] T034 Suite completa `pytest tests` + `pytest --nbmake notebooks`. Completar
  [quickstart.md](quickstart.md) §5.
- [X] T035 Marcar las tareas y revisar `git status`: que no se suba el `.sqlite`. Proponer el
  commit y la etiqueta `modulo-04`.

## Dependencies & Execution Order

- **F1 → F2**: la base. Después vienen US1, US2 y US3 en orden: comparten el generador del
  cuaderno.
- **US7**: depende de US3 (la página Mapa).
- **US4**: independiente de las páginas, pero sus pruebas de "páginas oficiales" van después de
  US2, US3 y US6.
- **US5**: depende de US4.
- **US6**: independiente.
- **US8 y US9**: al final.

## Implementation Strategy

MVP = F1 + F2 + US1–US3. Después: US7, US4, US5, US6, US8, US9 y el cierre.
