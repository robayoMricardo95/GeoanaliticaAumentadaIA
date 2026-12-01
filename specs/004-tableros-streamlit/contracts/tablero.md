# Contrato: páginas del tablero del módulo 04

## Menú (`app/main.py`)

| Sección | Páginas |
|---|---|
| (sin título) | Inicio |
| Datos | 01 · Introducción · 03 · Tratamiento |
| Tablero | Resumen 📊 · Mapa 🗺️ · Taller: cajeros (solo si existe `app/pages/04_taller_cajeros.py`) |
| Asistente | Asistente 💬 |
| Análisis | 02 · Operaciones |

## `app/pages/04_resumen.py`

- **Control**: provincia (barra lateral, `key="provincia"`), por defecto Pichincha.
- **Contenido**:
  - 4 métricas de `gb.indicadores`, cada una con su rótulo de origen;
  - ranking de provincias por tasa;
  - tabla de tipos de delito.
- **Sin Data Points**: muestra el aviso con el enlace de `datos/LEEME.md`.
- **Prueba de humo**:
  - abre la página;
  - cambia a Guayas y compara la métrica de incidentes con `gb.indicadores("09")`;
  - cambia a Galápagos y comprueba que dice "sin población".

## `app/pages/04_mapa.py`

- **Controles** (barra lateral): provincia → cantón → parroquia en cadena, con `key` y
  `on_change`; tipo de delito; nivel (parroquias / subcircuitos / calor).
- **Vistas guardadas**:
  - un selector "Mis vistas" (`gb.listar_vistas`);
  - el campo "Nombre de la vista" con el botón "Guardar esta vista".
- **Contenido**:
  - `gb.mapa_tablero` con `st_folium(..., returned_objects=["last_active_drawing"])`;
  - el clic → `gb.parroquia_desde_clic` → `st.session_state["parroquia_clic"]`;
  - las métricas y la tabla de tipos de delito de la selección o de la parroquia tocada;
  - el botón "Ver todo".
- **Prueba de humo**:
  - cambia de provincia y comprueba que las opciones de cantón son de esa provincia;
  - simula el clic poniendo `parroquia_clic` en el estado de la sesión;
  - guarda una vista en una base temporal y la vuelve a cargar en una sesión nueva;
  - cada cambio tarda menos de 5 s.

## `app/pages/05_asistente.py`

- **Contenido**:
  - título "Asistente";
  - el aviso "El chat se activa en el módulo 05";
  - ejemplos de preguntas;
  - si no hay clave, cómo activarla (`.env.ejemplo`).
- **Comportamiento**: no importa ningún cliente de modelo ni hace consultas externas.
- **Prueba**: abre con y sin clave, sin excepción, y comprueba que el código no importa
  `langchain_anthropic`.

## `app/pages/inicio.py`

- **Contenido**: enlaces a todas las páginas, con "desde el módulo 05" para el chat.
- **Prueba**: arranca y muestra el rótulo "simulado" (prueba existente).

## Revisión

Todas las páginas oficiales pasan `gb.revisar_pagina` con los 6 puntos en ✔ (FR-016).
