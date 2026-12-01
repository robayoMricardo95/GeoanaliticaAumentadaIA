# Implementation Plan: Módulo 03 · Tratamiento de datos

**Branch**: `003-tratamiento-datos` (trabajo en `master`) | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/modulos-01-03.md`, Parte III (§16 a §20);
- los scripts de `referencias/r/3_Tratamiento de datos/`.

## Summary

El módulo enseña a **revisar antes de mapear**. Usa la base real del curso anterior,
`Cajeros_2020.xlsx` (25 028 registros mensuales). La base está modificada por el autor y aquí se
usa **tal como viene**, sin anonimizar (decisión del autor del 30 nov).

Al terminar, cada punto lleva un **semáforo de calidad** que dice de dónde salió y cuánto se le
puede creer.

Contenido:
- **Diagnóstico**: las cinco dimensiones DAMA.
- **Direcciones**: limpieza conservando la Ñ, palabras vacías y similitud del coseno con
  scikit-learn, comparando dentro del mismo subcircuito.
- **IA opcional**: Claude con salida estructurada y validación para no inventar, comparada con
  las reglas.
- **Geocodificación**: catálogo local, más una demo con Nominatim que deja guardados sus
  resultados.
- **Semáforo de coordenadas**: siete pasos vectorizados, comparado con la calidad que calculó R.
- **Caja negra**: se abre la reparación de coordenadas de los incidentes del módulo 02.
- **Práctica**: ejercicios "Manos a la obra" y un taller con revisión automática, igual que en
  el 02.

## Technical Context

**Language/Version**: Python 3.14 (Windows).

**Primary Dependencies**:
- las de los módulos 01 y 02;
- **scikit-learn 1.9.1**, que ya está, para `CountVectorizer` y `cosine_similarity`;
- **geopy 2.5.0**, nueva, solo para la demo de Nominatim. Se justifica en FR-033 y R9;
- **langchain-anthropic**, que ya está, solo para §18, que es opcional.

**Storage**:
- `datos/publicos/Data Points/`: se descarga de Drive y no se versiona;
- `datos/publicos/StopWords/`: ya está;
- `datos/publicos/Nominatim/demo_nominatim.csv`: es nuevo y **se versiona**; tiene un máximo de
  20 filas sobre direcciones simuladas;
- `datos/generados/cajeros_validados_v1.gpkg`: es caché y no se versiona.

**Testing**:
- pytest, nbmake y AppTest;
- las pruebas que necesitan `Data Points` se omiten si falta;
- la IA se prueba con un modelo falso inyectado, sin red.

**Target Platform**: laptops con Windows, sin GPU.

**Project Type**: paquete didáctico `geoia`, con cuaderno, tablero, presentación y herramientas
del agente.

**Performance Goals**:
- validar los 25 028 cajeros la primera vez en menos de 30 s; después, usar la caché;
- el par más parecido por subcircuito en menos de 5 s;
- §18 en menos de 2 minutos;
- el cuaderno completo en menos de 10 minutos;
- el tablero en menos de 5 s por cambio.

**Constraints**:
- en clase no se descarga nada: Nominatim usa lo guardado;
- las herramientas son de solo lectura;
- la clave de IA es opcional y va en `.env`.

**Scale/Scope**:
- datos: 25 028 cajeros, 12 434 filas de calidad en R, 1 174 palabras vacías y 140 479
  incidentes (puente);
- piezas: unas 30 funciones nuevas, 3 herramientas, 1 página, 2 cuadernos y 1 presentación.

No queda ningún NEEDS CLARIFICATION: todo se resolvió en [research.md](research.md), puntos R1
a R13.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.1.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 y 2.1 Cinco piezas | `notebooks/03_tratamiento.ipynb` (+ soluciones), `geoia/tratamiento.py`, `app/pages/03_tratamiento.py` (sección **Datos**), 3 herramientas en `geoia/tools.py`, `presentaciones/03_tratamiento/index.html` | ✅ |
| 4 y 5 Cuaderno → geoia; tablero con caché | el cuaderno explica paso a paso y cierra comparando con `geoia.tratamiento`; la página usa `st.cache_data` y solo funciones de `geoia` | ✅ |
| 7 Nombres | en español, en snake_case; las carpetas de origen conservan su nombre | ✅ |
| 8 y 8.1 Fuentes | cajeros e incidentes modificados por el autor, sin anonimizar por decisión del autor; OSM; INEC; direcciones simuladas con semilla | ✅ |
| 9 "simulado" | los cajeros, los incidentes y la muestra de direcciones llevan el rótulo | ✅ |
| 10 Solo vectorial | puntos y polígonos | ✅ |
| 11 Sistemas de coordenadas | distancia al borde y dispersión en 32717; se guarda en 4326 | ✅ |
| 14 y 15 Librerías | geopy es nueva: justificada en la spec (FR-033), fijada y en `CAMBIOS.md`; no se agrega rapidfuzz | ✅ |
| 16 ≤ 2 min por función | validación vectorizada con caché; IA con 30 direcciones | ✅ |
| 17 Claude y `.env` | `ChatAnthropic(model=MODELO_ESPECIALISTA)`, sin nombres de modelo en el código; se corrigió en la spec la mención a `PROVEEDOR_LLM` del insumo | ✅ |
| 19 a 21.1 Herramientas | nombres en español, pydantic, solo lectura y cifras de herramientas | ✅ |
| 22 Sin clave | §18 avisa y salta; el tablero y las pruebas funcionan | ✅ |
| 23 a 27 Didáctica | lenguaje sencillo; orden: definición, intuición, código y `geoia`; docstrings y errores con su arreglo | ✅ |
| 28 a 30 Módulos anteriores | solo se extrae `go._revisar_con`, privado; `go.revisar` no cambia; se registra en `CAMBIOS.md`; pasan las pruebas de 01, 02 y 03 | ✅ |
| 31 a 34 Calidad | prueba por función pública, AppTest y nbmake de los 5 cuadernos | ✅ |
| 37 Publicación | Data Points fuera de git; la clave de Google borrada del historial y revocada (30 nov); Nominatim con nombre genérico | ⚠️ falta el enlace de Drive |
| 39 Insumos | constitución, pensum y Parte III completa absorbida (§16 a §20, más las correcciones R13) | ✅ |

**Resultado del gate**: aprobado. Las advertencias son tareas del autor y no bloquean el diseño.

**Re-check después de la Fase 1**:
- el modelo de datos y los contratos cumplen;
- ninguna herramienta escribe.

## Project Structure

### Documentation (this feature)

```text
specs/003-tratamiento-datos/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── contracts/ (funciones_geoia.md, herramientas.md, tablero.md)
├── checklists/requirements.md
└── tasks.md   (/speckit-tasks)
```

### Source Code (repository root)

```text
geoia/
├── tratamiento.py                # NUEVO: funciones del módulo 03
├── operaciones.py                # + _revisar_con (privado); revisar sin cambios
├── tools.py                      # + 3 herramientas
└── verificar.py                  # + geopy en la lista
scripts/
├── construir_cuaderno_03.py      # NUEVO: genera el cuaderno y el de soluciones
└── demo_nominatim.py             # NUEVO: consulta única del autor (≤ 20, 1/s)
datos/publicos/Nominatim/         # NUEVO: demo_nominatim.csv + fuente.md (ODbL)
notebooks/
├── 03_tratamiento.ipynb
└── 03_tratamiento_soluciones.ipynb
app/
├── main.py                       # + página en la sección "Datos"
└── pages/03_tratamiento.py
presentaciones/
├── 03_tratamiento/ (plantilla.html, figuras/, index.html)
├── figuras_03.py
└── index.html                    # + enlace al módulo 03
tests/
├── test_tratamiento.py           # NUEVO
├── test_tools.py                 # + herramientas del 03
├── test_tablero.py               # + página del 03
└── evaluacion_agente/preguntas.json   # + 3 preguntas
requirements.txt                  # + geopy==2.5.0
CAMBIOS.md                        # módulo 03, geopy, _revisar_con
```

**Structure Decision**: es la misma estructura de los módulos 01 y 02. El módulo 03 agrega sus
cinco piezas y dos scripts del autor.

**Orden del cuaderno** (`notebooks/03_tratamiento.ipynb`):

| Bloque | Contenido |
|---|---|
| Portada e hilo conductor | |
| §16 Diagnóstico | ✏️ |
| §17 Direcciones con reglas | ✏️ |
| §18 IA, opcional | ✏️ |
| §19a Geocodificación | ✏️ |
| §19b Semáforo | ✏️; incluye la comparación con R |
| Puente 02: la caja negra | ✏️ |
| Taller final | |
| §20 Del material en R | correcciones de R13 |
| Comprobación con `geoia.tratamiento` | |
| Cierre y puente al módulo 04 | |

## Complexity Tracking

| Pieza adicional | Por qué | Alternativa rechazada |
|---|---|---|
| C2 `muestra_direcciones` simulada desde las vías de OSM | §18 exige una respuesta correcta conocida, y la demo de Nominatim necesita un punto real para medir | usar direcciones de Data Points: no hay verdad y no se pueden publicar |
| C3 Archivo de Nominatim versionado | en clase no se descarga nada y debe funcionar sin internet | consultar en vivo: depende de la red y rompe la política de uso con muchos participantes a la vez |
| C4 `go._revisar_con` | evita duplicar la lógica del ✔ / ✘ | copiar `revisar`: duplica código (regla 5) |

## Pendientes

- **Enlace de Drive**: va en `datos/LEEME.md` (`TODO(ENLACE_DRIVE)`).
- **Demo de Nominatim**: la consulta única se ejecuta con internet durante la implementación.
