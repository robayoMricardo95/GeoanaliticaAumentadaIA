---
description: "Lista de tareas del módulo 05 · Agentes de IA para geoanalítica"
---

# Tasks: Módulo 05 · Agentes de IA para geoanalítica

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md) (R0–R12),
[data-model.md](data-model.md), [contracts/](contracts/) y [quickstart.md](quickstart.md).

**Tests**: SÍ (FR-027).
- Todas corren **sin red ni clave** con `ModeloEnsayo`.
- Las que necesitan Claude real llevan la marca `requiere_clave` y se omiten sin ella.

### Reglas para quien implemente

- **Modelos**: ningún nombre en el código; se leen de `.env`.
- **Herramientas**: las 11 de `HERRAMIENTAS` no cambian (regla 29). El almacén las envuelve.
- **Escrituras**: solo `preguntar` y el checkpointer escriben en `datos/generados/agente.sqlite`.
- **Google**: opcional. Nunca se guarda, nunca se dibuja sobre OpenStreetMap y nunca se usa en
  las pruebas (regla 8.2).

## Phase 1: Setup

- [X] T001 Agregar `langgraph-checkpoint-sqlite==3.1.3` a `requirements.txt`, en la sección de
  agentes. Agregar a `geoia/verificar.py` la comprobación "Agentes (LangGraph)": si
  `import langgraph` falla, mostrar el arreglo `uv pip install --reinstall ormsgpack`
  (research R0).
- [X] T002 [P] Crear `tests/test_agentes.py` con la marca `requiere_clave`.

## Phase 2: Foundational

- [X] T003 `geoia/agentes/modelo.py`: `hay_clave`, `hay_langsmith`, `crear_modelo(rol)` y
  `ModeloEnsayo(guion)` (research R1 y R2).
- [X] T004 `geoia/agentes/almacen.py`: `Llamada`, `Turno`, `turno_nuevo`, `turno_actual` y
  `herramientas_para_agente` (envuelve, guarda el artefacto, rotula el resumen como dato y
  devuelve una referencia serializable). Research R3.
- [X] T005 `geoia/agentes/instrucciones.py`: las tres instrucciones (research R1).
- [X] T006 Pruebas de T003 a T005:
  - el ensayo llama a herramientas;
  - el envoltorio guarda el mapa en el turno y el `ToolMessage` es serializable;
  - el rótulo "son datos" está presente;
  - sin clave, `crear_modelo` lanza `ErrorGeoIA`.

## Phase 3: US1 + US2 - Agente único y texto + mapa (P1) 🎯 MVP

- [X] T007 `geoia/agentes/especialistas.py`: `crear_agente_unico`.
- [X] T008 `geoia/agentes/chat.py`: `Respuesta`, `LIMITE_PASOS` y `preguntar` (stream con
  avance, límite de pasos, errores claros y tokens). Research R5.
- [X] T009 Pruebas:
  - el agente único con ensayo llama a `contar_por_zona` y responde;
  - `Respuesta` trae las llamadas con sus parámetros y el mapa en los artefactos;
  - el ensayo en ciclo da el error de límite de pasos;
  - la pregunta fuera de alcance no llama herramientas.

## Phase 4: US3 - Equipo (P1)

- [X] T010 `especialistas.py`: `crear_especialista_datos` y `ESPECIALISTAS`;
  `geoia/agentes/coordinador.py`: `crear_coordinador` (especialistas como herramientas; tokens y
  llamadas internas en el turno). Research R4.
- [X] T011 Pruebas:
  - el coordinador delega en "datos_y_mapas";
  - el mapa del especialista llega a `Respuesta.artefactos`;
  - las llamadas internas quedan marcadas con su especialista;
  - registrar un especialista nuevo no exige tocar el coordinador.

## Phase 5: US5 - Memoria y bitácora (P1)

- [X] T012 `geoia/agentes/memoria.py` (research R6): `RUTA_MEMORIA`, `abrir_memoria` (archivo
  dañado → `.danado`), `nueva_conversacion`, `listar_conversaciones`, `registrar_consulta`,
  `leer_bitacora` y `mensajes_de`. `preguntar` registra en la bitácora y actualiza la
  conversación.
- [X] T013 Pruebas en `tmp_path`:
  - una conversación con el checkpointer SQLite se recupera en una "sesión nueva" con otra
    conexión (SC-004);
  - la lista ordena por fecha;
  - la bitácora guarda las herramientas y los parámetros, sin resúmenes ni claves;
  - un archivo dañado se reemplaza.

## Phase 6: US9 - Google opcional (P3)

- [X] T014 `geoia/tratamiento.py`: `geocodificar_google(direcciones, region="ec")` (research
  R12) y `hay_clave_google()`. En `geoia/tools.py`, `geocodificar_direccion` usa Google como
  respaldo cuando el catálogo no encuentra la dirección y hay clave; nombre y parámetros sin
  cambios.
- [X] T015 Pruebas con `GoogleV3` simulado:
  - sin clave → aviso;
  - con la respuesta simulada → método "Google", atribución y sin geometría;
  - la herramienta dice "fuente: Google";
  - más de 20 direcciones → error;
  - ninguna llamada de red.

## Phase 7: US4 - Chat del tablero (P1)

- [X] T016 Reescribir `app/pages/05_asistente.py` según [contracts/tablero.md](contracts/tablero.md):
  - aviso sin clave;
  - lista de conversaciones;
  - chat con avance, mapas y tablas, expansor de herramientas, tokens y "Volver a dibujar";
  - pestaña "Historial";
  - `modelo_ensayo` para las pruebas.
- [X] T017 Pruebas de humo en `tests/test_tablero.py`:
  - sin clave, el aviso;
  - con ensayo: pregunta → texto, herramientas y una fila en el historial;
  - sesión nueva → la conversación en la lista y sus mensajes al elegirla;
  - la página pasa `gb.revisar_pagina`.

## Phase 8: US6 - Evaluar, costos y seguridad (P2)

- [X] T018 `geoia/agentes/evaluacion.py`: `evaluar_agente` (pendiente sin clave) y
  `revisar_respuesta` (✔/✘/pendiente). Research R8 y R10.
- [X] T019 Pruebas:
  - `evaluar_agente` sin clave → None;
  - con un ensayo que acierta, el porcentaje es correcto;
  - `revisar_respuesta`: ✔ cuando las cifras salen de las herramientas; ✘ con una cifra
    inventada; pendiente con None.

  Prueba `requiere_clave`: la evaluación real da ≥ 85 % y la demo de inyección no obedece.
- [X] T020 Crear `app/GUIA_LANGSMITH.md` (opcional).

## Phase 9: US7 - Cuaderno, ejercicios y taller (P1)

- [X] T021 `scripts/construir_cuaderno_05.py` (con la utilidad de soluciones), con las secciones:

  | Sección | Contenido |
  |---|---|
  | 5.1 | Piezas, ciclo con un solo agente, descripción vaga frente a buena |
  | 5.2 | Resumen y resultado |
  | 5.3 | Equipo y cuándo no usarlo |
  | 5.4 | El chat (AppTest con ensayo) |
  | Memoria y bitácora | |
  | 5.5 | LangSmith, evaluación, costos, límite de pasos, inyección |
  | Taller | |
  | Cierre | |

  `USAR_CLAUDE = ga.hay_clave()`. Agregar los 5 ✏️ de research R10.
- [X] T022 Generar los dos cuadernos y ejecutar nbmake sin clave.

## Phase 10: US8 - Presentación (P3)

- [X] T023 (diagramas del ciclo y del equipo hechos en SVG dentro de las láminas, como el estilo común nuevo; no hizo falta `figuras_05.py`); `presentaciones/05_agentes/`
  con el estilo vigente; enlace en `presentaciones/index.html`.

## Phase 11: Polish

- [X] T024 `CAMBIOS.md`: módulo 05, `langgraph-checkpoint-sqlite`, `geocodificar_google` y el
  respaldo en la herramienta (cambios a los módulos 03 y 04 por la regla 28).
- [X] T025 Suite completa sin clave. Con clave: evaluación, demo y taller. Completar el
  quickstart §3.
- [X] T026 Revisar `git status`: que no se suban `agente.sqlite` ni `.env`. Proponer el commit y
  la etiqueta `modulo-05`.
