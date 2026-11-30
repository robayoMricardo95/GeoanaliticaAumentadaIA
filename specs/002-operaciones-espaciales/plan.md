# Implementation Plan: Módulo 02 · Datos y operaciones espaciales

**Branch**: `002-operaciones-espaciales` (trabajo en `master`) | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/modulos-01-03.md`: §8 y Parte II, §10 a §15.

## Summary

El módulo pasa de **puntos** a **zonas con un valor**. Usa las mismas bases que los scripts 2,
2.1 y 2.2 del curso anterior:
- **Incidentes**: `Delitos ECU.xlsx`, simulado por el autor, con las coordenadas reparadas por
  una caja negra que se explica en el módulo 03.
- **Población**: la del INEC 2017 por provincia, de `Base_Delitos.RData`.
- **Encuesta**: la sociodemográfica del INEC, agregada por cantón.
- **Lugares**: vías y lugares de interés de OpenStreetMap, descargados una sola vez.

Enseña:
- los tres tipos de datos espaciales;
- los tres pisos del dato espacial;
- uniones por código DPA;
- relaciones espaciales y unión espacial;
- conteo y tasa por provincia;
- zonas de influencia, intersección, recorte y disolución;
- mapas coropléticos, de puntos, de grupos y de calor.

## Technical Context

**Language/Version**: Python 3.14 (Windows).

**Primary Dependencies**:
- las del módulo 01;
- **rdata 1.1.0** y **openpyxl 3.1.5**, nuevas (constitución v4.1.0, regla 14);
- mapclassify (ya está), osmnx 2.1.1 (solo para la descarga única) y folium.plugins (HeatMap,
  FastMarkerCluster).

**Storage**:
- `datos/publicos/Data Points/`: se descarga de Drive y no se versiona;
- `datos/publicos/OSM/`: sí se versiona (≈ 18 MB);
- `datos/generados/`: cachés de incidentes reparados y de la encuesta agregada.

**Testing**: pytest + nbmake + AppTest. Las pruebas que necesitan `Data Points` se omiten con un
mensaje si falta.

**Target Platform**: laptops con Windows, sin GPU.

**Project Type**: paquete didáctico `geoia`, con cuaderno, tablero, presentación y herramientas
del agente.

**Performance Goals**:
- cargar y reparar los incidentes la primera vez en menos de 30 s (luego se usa la caché);
- cambiar de mapa en el tablero en menos de 5 s;
- ninguna celda de más de 2 minutos.

**Constraints**:
- en clase no se descarga nada;
- la encuesta se muestra solo agregada;
- las tasas solo se calculan por provincia;
- las herramientas son de solo lectura.

**Scale/Scope**:
- datos: 140 479 incidentes, 110 283 registros de encuesta, 76 126 tramos de vía, unos 1 200
  lugares de OpenStreetMap;
- piezas: unas 25 funciones nuevas, 4 herramientas nuevas y 1 página nueva.

Sin NEEDS CLARIFICATION: todo se resolvió en [research.md](research.md) (R1–R11).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.1.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 y 2.1 Cinco piezas; página en `app/main.py` | `notebooks/02_operaciones.ipynb`, `geoia/operaciones.py`, `app/pages/02_operaciones.py` (sección Análisis), herramientas en `geoia/tools.py`, `presentaciones/02_operaciones/index.html` | ✅ |
| 4 y 5 Cuaderno → geoia; tablero con caché | el cuaderno cierra comparando con `geoia.operaciones`; la página usa `st.cache_data` | ✅ |
| 7 Nombres | en español; las carpetas de origen ("Data Points", "Shape File") conservan su nombre (8.1) | ✅ |
| 8 y 8.1 Fuentes | Delitos ECU y Base_Delitos (simulados por el autor), encuesta y población del INEC, OSM y capas del INEC; nada se descarga en clase | ✅ |
| 9 "simulado" | incidentes y conteos rotulados; población y encuesta con su origen INEC | ✅ |
| 11 Sistemas de coordenadas | buffers, distancias y vecino más cercano en 32717; se entrega en 4326 | ✅ |
| 12 a 16 Tecnología | rdata y openpyxl fijadas; sin GPU; la descarga de OSM (7 min) es solo del autor | ✅ |
| 18.1 Evaluación | 4 preguntas nuevas en `tests/evaluacion_agente/` | ✅ |
| 19.1 Resumen y resultado | `zona_de_influencia` y `mostrar_mapa_incidentes` usan `content_and_artifact` | ✅ |
| 21.1 Solo lectura | las herramientas nuevas usan `solo_lectura()`; si falta la caché, calculan en memoria | ✅ |
| 23 a 27 Didáctica | insumo §8, §10 a §14 con sus partes A y B; correcciones de FR-023 | ✅ |
| 29 y 30 Módulos anteriores | no se renombra nada del 01; `calcular_tasa` y `tabla_frecuencias` se importan; pasan las pruebas de los dos módulos | ✅ |
| 31 a 34 Calidad | pruebas con datos pequeños más pruebas con `Data Points` (se omiten si falta) | ✅ (ver C1) |
| 37 Publicación | `Data Points` en `.gitignore`, distribuido por Drive con el enlace en `datos/LEEME.md` | ⚠️ falta el enlace (TODO) |
| 39 Insumos | se leyeron la constitución, el pensum y §8 y §10 a §15 | ✅ |

**Resultado del gate**: aprobado. La advertencia (enlace de Drive) no bloquea el diseño.

**Re-check después de la Fase 1**: los contratos y el modelo de datos cumplen.

## Project Structure

### Documentation (this feature)

```text
specs/002-operaciones-espaciales/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── contracts/ (funciones_geoia.md, herramientas.md, tablero.md)
└── tasks.md   (/speckit-tasks)
```

### Source Code (repository root)

```text
geoia/
├── operaciones.py                # NUEVO: funciones del módulo 02
├── introduccion.py               # sin cambios (se importan sus funciones)
├── tools.py                      # + 4 herramientas
└── verificar.py                  # + prueba "Data Points en su lugar"
scripts/
└── descargar_osm.py              # NUEVO: descarga única del autor
datos/
├── LEEME.md                      # enlace de Drive (TODO)
└── publicos/OSM/                 # NUEVO: vias, colegios, hospitales, upc (.gpkg) + fuente.md
notebooks/02_operaciones.ipynb
app/
├── main.py                       # + página en la sección "Análisis"
└── pages/02_operaciones.py
presentaciones/
├── 02_operaciones/ (plantilla.html, figuras/, index.html)
├── figuras_02.py
└── index.html                    # + enlace al módulo 02
tests/
├── conftest.py                   # + marca "requiere_data_points"
├── test_operaciones.py
├── test_tools.py                 # + herramientas del 02
├── test_tablero.py               # + página del 02
└── evaluacion_agente/preguntas.json   # + 4 preguntas
requirements.txt                  # + rdata==1.1.0, openpyxl==3.1.5
```

**Structure Decision**: es la misma estructura del módulo 01; el módulo 02 agrega sus cinco
piezas.

## Complexity Tracking

| Pieza adicional | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Pruebas que se omiten sin `Data Points` | los datos se distribuyen por Drive y no están en el repositorio (regla 37) | datos falsos para todo: no probaría la lectura real |
| C2 `scripts/descargar_osm.py` | descarga única del autor (7 min) | descargar en clase: lento y dependiente de internet |
| C3 Reparación de coordenadas en el 02 | sin ella no hay unión espacial; se marca como caja negra y se enseña en el 03 | pasar las operaciones con puntos al 03: rompe el pensum |

## Pendientes

- **Enlace de Drive**: el autor lo agrega en `datos/LEEME.md`.
- **Descarga única de OpenStreetMap**: se ejecuta `scripts/descargar_osm.py` durante la
  implementación (requiere internet una sola vez).
