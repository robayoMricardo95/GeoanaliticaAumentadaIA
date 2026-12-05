# Implementation Plan: Módulo 05 · Agentes de IA para geoanalítica

**Branch**: `005-agentes-ia` (trabajo en `master`) | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/modulos-04-05.md`, sección "Módulo 5";
- la constitución v4.2.0, reglas 17 a 22.1.

## Summary

La página Asistente se vuelve un **chat con un equipo de agentes** que responde solo con las
funciones del curso.

| Etapa | Qué se construye |
|---|---|
| 1. Un solo agente | `create_agent` con las 11 herramientas, para entender el ciclo pensar → herramienta → observar |
| 2. El equipo | Coordinador más especialista "datos y mapas" como subagente |
| Almacén por turno | Resuelve dos problemas con una sola pieza: los mapas no se pueden guardar en la memoria, y los mapas del especialista se perderían en el camino. Además registra qué herramientas se usaron y con qué parámetros |
| Memoria | Las conversaciones se guardan en SQLite y sobreviven al cerrar el tablero |
| Bitácora | Pregunta, herramientas, tiempo y tokens de cada consulta |
| Evaluación y seguridad | La evaluación mide el acierto; la demo de inyección enseña a tratar los datos como datos |

Todo funciona sin clave, con un modelo de ensayo, en las pruebas y en el cuaderno.

## Technical Context

**Language/Version**: Python 3.14.7 (Windows).

**Primary Dependencies**:
- ya instaladas: langchain 1.4.8 (`create_agent`), langgraph 1.2.19, langchain-anthropic 1.7.9,
  langsmith 0.16.2, streamlit y streamlit-folium;
- **nueva**: `langgraph-checkpoint-sqlite==3.1.3` (regla 14; research R6).

**Storage**: `datos/generados/agente.sqlite`, con el checkpointer, `conversaciones` y
`bitacora`. No se versiona.

**Testing**:
- pytest + AppTest + nbmake, con `ModeloEnsayo` (sin red ni clave);
- pruebas `requiere_clave`, que se omiten sin clave.

**Target Platform**: laptops con Windows. Ojo: el control de aplicaciones puede bloquear
`ormsgpack`; se arregla reinstalándolo (research R0).

**Performance Goals**:
- respuesta típica en menos de 30 s;
- avance visible antes de 3 s;
- cuaderno sin clave en menos de 2 minutos.

**Constraints**:
- ningún nombre de modelo en el código;
- herramientas de solo lectura;
- límite de pasos;
- las claves solo en `.env`;
- sin herramientas de análisis nuevas.

**Scale/Scope**:
- unas 20 funciones nuevas en `geoia/agentes/`;
- 1 página reescrita;
- 2 cuadernos, 1 presentación y 1 guía opcional.

No queda ningún NEEDS CLARIFICATION: todo se resolvió en [research.md](research.md), puntos R0
a R11.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.3.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 Cinco piezas | cuaderno `05_agentes` (+ soluciones), `geoia/agentes/`, página Asistente, herramientas (las 11 se reúnen en el especialista; el pensum no agrega herramientas de análisis) y presentación | ✅ |
| 5 Mismas funciones | el agente solo usa `HERRAMIENTAS`, que envuelven `geoia` | ✅ |
| 14 Librerías | `langgraph-checkpoint-sqlite`, justificada (memoria persistente pedida por el autor) | ✅ |
| 17 Claude y `.env` | `MODELO_COORDINADOR` y `MODELO_ESPECIALISTA`, sin nombres en el código | ✅ |
| 18 `create_agent` + subagentes + checkpointer | coordinador con especialistas como herramientas; `thread_id` por sesión; sin `create_react_agent` ni `langgraph-supervisor` | ✅ |
| 18.1 LangSmith y evaluación | variables en `.env`; `evaluar_agente` con `preguntas.json` | ✅ |
| 19 y 19.1 Herramientas | sin cambios; el almacén conserva el resultado completo para el tablero | ✅ |
| 20 Muestra herramienta y parámetros | expansor "Herramientas usadas", también para las llamadas del especialista | ✅ |
| 21 y 21.1 Solo herramientas, solo lectura, datos como datos, `recursion_limit` | instrucciones, rótulo del almacén y límite de pasos; las escrituras las hace el chat, no las herramientas | ✅ |
| 22 Sin clave | aviso; el tablero, el cuaderno y las pruebas funcionan | ✅ |
| 29 y 30 Anteriores | las herramientas no cambian; la página Asistente del 04 se completa; pasan las pruebas de 01 a 04 | ✅ |
| 37 Claves | nunca en la bitácora ni en el código; trazas solo con datos simulados o del INEC | ✅ |
| 8.2 Servicios externos | Google solo con clave propia; resultados sin guardar ni dibujar sobre OpenStreetMap; las pruebas no lo consultan | ✅ |

**Resultado del gate**: aprobado.

**Re-check después de la Fase 1**:
- el almacén por turno mantiene las herramientas intactas (regla 29);
- la página del chat pasa la revisión automática del módulo 04.

## Project Structure

```text
geoia/agentes/
├── __init__.py          # reexporta la API (ga)
├── modelo.py            # hay_clave, hay_langsmith, crear_modelo, ModeloEnsayo
├── almacen.py           # Turno, Llamada, herramientas_para_agente
├── instrucciones.py     # instrucciones del agente, del coordinador y del especialista
├── especialistas.py     # crear_agente_unico, crear_especialista_datos, ESPECIALISTAS
├── coordinador.py       # crear_coordinador
├── chat.py              # preguntar, Respuesta, LIMITE_PASOS
├── memoria.py           # SQLite: checkpointer, conversaciones, bitácora
└── evaluacion.py        # evaluar_agente, revisar_respuesta
geoia/verificar.py       # + comprobación "Agentes (LangGraph)"
app/pages/05_asistente.py      # el chat
app/GUIA_LANGSMITH.md          # opcional
scripts/construir_cuaderno_05.py
notebooks/05_agentes.ipynb · 05_agentes_soluciones.ipynb
presentaciones/05_agentes/ · figuras_05.py · index.html (+ enlace)
tests/test_agentes.py · test_tablero.py (+ chat)
requirements.txt (+ langgraph-checkpoint-sqlite) · CAMBIOS.md
```

## Complexity Tracking

| Pieza | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Almacén por turno con herramientas envueltas | los mapas no se pueden guardar en el checkpointer, y los del especialista se perderían | guardar mapas en la memoria: falla; devolver los mapas como texto: imposible |
| C2 `ModeloEnsayo` propio | el modelo de ensayo de LangChain no acepta herramientas, y las pruebas deben correr sin red ni clave | pruebas solo con clave: se romperían para quien no la tiene |
| C3 Librería nueva `langgraph-checkpoint-sqlite` | memoria que sobrevive al cierre, pedida por el autor | checkpointer en memoria: se pierde al cerrar |

## Pendientes

- **Estilo común de presentaciones**: el chat de los cuadernos está adoptando reveal.js. Se usa
  si ya está listo al implementar.
- **Google Maps** (decisión del autor, constitución v4.3.0): `GOOGLE_MAPS_API_KEY` en
  `.env.ejemplo` (ya la agregó el otro chat), `gt.geocodificar_google` y el respaldo en
  `geocodificar_direccion` (research R12). Las celdas del cuaderno 03 las escribe el chat de
  pulido.
