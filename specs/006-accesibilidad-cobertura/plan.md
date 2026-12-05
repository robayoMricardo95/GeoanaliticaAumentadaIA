# Implementation Plan: Módulo 06 · Accesibilidad y cobertura

**Branch**: `006-accesibilidad-cobertura` (trabajo en `master`) | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/modulos-06-10.md`, sección "Módulo 6";
- la constitución v4.3.0.

## Summary

Se pasa de las líneas del módulo 02 a una **red** de calles de Quito urbano, a pie y en auto,
para medir **cercanía real**:
- rutas más cortas y más rápidas, frente a la línea recta;
- isócronas, frente al buffer;
- **cobertura de población** con el Censo 2022 del INEC por sector censal.

La verificación de datos está hecha ([research.md](research.md)):

| Qué | Resultado |
|---|---|
| Población de Quito urbano | **1 776 364 habitantes** en 4 763 sectores, validada contra el conteo de personas |
| Redes guardadas | 11 MB (a pie) en formato compacto |
| Cobertura de las 182 UPC a 15 minutos a pie | **77,2 %**, en menos de 2 minutos |

El agente gana el especialista **"accesibilidad"** con 4 herramientas.

## Technical Context

**Language/Version**: Python 3.14.7 (Windows).

**Primary Dependencies**:
- ya fijadas: osmnx 2.1.1, networkx 3.7, shapely 2.2.0, scikit-learn (para `nearest_nodes`);
- **a fijar**: `pyarrow==26.0.1`. Ya está instalada como dependencia, pero hay que justificarla
  (regla 14) porque se usa para el parquet de las redes;
- Google Routes con `urllib`, de la biblioteca estándar.

**Storage**, todo versionado:
- `datos/publicos/OSM/red_a_pie/` y `red_auto/` (parquet, ≈ 11 MB y ≈ 5 MB);
- `datos/publicos/INEC_Censo2022/sectores_170150.gpkg` (≈ 1,6 MB);
- cobertura calculada con una rejilla de 50 m (≈ 4 s), en la memoria del proceso (ver research R5).

**Testing**: pytest + AppTest + nbmake, sin internet ni clave. Las pruebas usan las redes reales
(que ya están en el repositorio) y, para la lógica fina, grafos pequeños armados a mano.

**Performance Goals**:

| Operación | Meta |
|---|---|
| Cargar una red | menos de 30 s (medido: ≈ 11 s) |
| Ruta | menos de 1 s (medido: 0,2 s) |
| Isócrona | menos de 1 s (medido: 0,01 s) |
| Cobertura completa | menos de 2 min (medido: ≈ 73 s; se optimiza el polígono) |
| Tablero, con caché | menos de 5 s |

**Constraints**:
- nada se descarga en clase;
- Google es opcional y nunca se guarda ni se dibuja sobre OpenStreetMap;
- las herramientas son de solo lectura.

**Scale/Scope**:
- 68 mil nodos a pie y 30 mil en auto, y 4 758 sectores;
- unas 15 funciones, 4 herramientas, 1 especialista, 1 página, 2 cuadernos y 1 presentación.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.3.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 Cinco piezas | cuaderno `06_accesibilidad` (+ soluciones), `geoia/accesibilidad.py`, `app/pages/06_accesibilidad.py`, 4 herramientas + especialista, presentación | ✅ |
| 8 Fuentes | OSM (ODbL) y **población del INEC** (Censo 2022, agregada por sector, sin datos de personas); los servicios del curso son los de OSM del módulo 02 | ✅ |
| 8.2 Externos | Google Routes opcional, con clave propia; no se guarda ni se dibuja; las pruebas no lo usan | ✅ |
| 10 y 11 Vectorial y metros | redes y polígonos; áreas y distancias en 32717 | ✅ |
| 14 Librerías | `pyarrow` se fija y se justifica | ✅ |
| 16 ≤ 2 min | medido (research R2 a R5) | ✅ |
| 18, 19, 21 y 22.1 Agente | especialista nuevo; 4 herramientas de solo lectura con listas cerradas; 4 preguntas de evaluación | ✅ |
| 29 y 30 Anteriores | `HERRAMIENTAS` solo crece; el especialista "datos y mapas" conserva sus 11; pasan las pruebas de 01 a 05 | ✅ |
| 37 Publicación | redes y sectores versionados son públicos; la base del censo de 595 MB **no** se guarda | ✅ |

**Resultado del gate**: aprobado.

## Project Structure

```text
geoia/accesibilidad.py                 # NUEVO
geoia/tools.py                         # + 4 herramientas; HERRAMIENTAS_DATOS y HERRAMIENTAS_ACCESIBILIDAD
geoia/agentes/especialistas.py         # + especialista "accesibilidad"
scripts/descargar_redes.py             # NUEVO: redes a pie y en auto (parquet), reutilizable
scripts/preparar_censo.py              # NUEVO: población por sector, reutilizable
datos/publicos/OSM/red_a_pie/ · red_auto/
datos/publicos/INEC_Censo2022/ (sectores_170150.gpkg, fuente.md)
app/pages/06_accesibilidad.py · app/main.py (Análisis)
scripts/construir_cuaderno_06.py · notebooks/06_accesibilidad(_soluciones).ipynb
presentaciones/06_accesibilidad/ · index.html
tests/test_accesibilidad.py · test_tools.py · test_tablero.py · evaluacion_agente/preguntas.json
requirements.txt (+ pyarrow) · CAMBIOS.md
```

## Complexity Tracking

| Pieza | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Redes en parquet | `.graphml` pesa 117 MB, demasiado para GitHub | redes por Drive: un paso más para cada participante |
| C2 Script de preparación del censo | la población por sector no existe como archivo listo | población simulada: menos real; se deja solo como mensaje de error |
| C3 Caché de cobertura en memoria | con la rejilla tarda ≈ 4 s; `st.cache_data` en el tablero | caché en disco: ya no hace falta |

## Pendientes

- **Ejecutar las descargas de verdad**: el autor (o yo, con su visto bueno) ejecuta los dos
  scripts de preparación con internet y versiona el resultado. Las descargas de prueba de esta
  investigación quedaron en una carpeta temporal.
