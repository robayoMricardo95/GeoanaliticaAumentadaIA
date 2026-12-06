# Implementation Plan: Módulo 07 · Estadística espacial

**Branch**: `007-estadistica-espacial` (trabajo en `master`) | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/Módulos 6 a 10 — Análisis espacial avanzado con Python.md`, "Módulo 7"
  y §11.1;
- `referencias/r/6_7_8_9_10_analitica/Estadistica espacial.R`;
- la constitución v4.3.0.

## Summary

Se responde **"¿los delitos se agrupan de verdad o es casualidad?"** con la tasa de incidentes
simulados por parroquia (población del Censo 2022) y un dato real (densidad de población de
Quito urbano):
- escala y autocorrelación;
- matriz de pesos (torre, reina, k vecinos, distancia; alfil en una malla);
- I de Moran global, LISA y Getis-Ord, con corrección por falsos descubrimientos;
- grupos de puntos con HDBSCAN en Quito urbano.

La verificación está hecha ([research.md](research.md)):

| Qué | Resultado |
|---|---|
| Población por parroquia | **16 938 986** en 1 042 parroquias; 11 sin polígono (89 377 personas) |
| Moran de la tasa / del conteo | **0,157** (p = 0,001) / **0,008** (p = 0,092): tasa, no conteo |
| LISA con 9 999 permutaciones | 12 s; con 999 la corrección no deja ninguna zona |
| Rendijas en los límites 2012 | Cuenca urbana y Huaquillas salen como islas; con 10 m de tolerancia, solo Jambelí y Puná |
| HDBSCAN en Quito (29 454 puntos) | 4 s; 38 grupos con tamaño mínimo 100 |

El agente gana el especialista **"estadística espacial"** con 3 herramientas.

## Technical Context

**Language/Version**: Python 3.14.7 (Windows).

**Primary Dependencies** (todas ya fijadas, ninguna nueva):
- libpysal 4.15.1 (pesos);
- esda 2.10.0 (Moran, LISA, Getis-Ord, `fdr`);
- scikit-learn 1.9.1 (`HDBSCAN`);
- matplotlib (diagrama de Moran) y folium (mapas).

**Storage**: `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv` (≈ 30 KB, versionado).
Resultados en la memoria del proceso; nada se escribe en `datos/`.

**Testing**: pytest + AppTest + nbmake, sin internet ni clave. Mallas hechas a mano para la
lógica (vecinos y signos), datos reales para cifras y tiempos.

**Performance Goals**:

| Operación | Meta | Medido |
|---|---|---|
| Tasa por parroquia | < 30 s | ≈ 10 s (lectura de incidentes) |
| Pesos de las parroquias | < 10 s | 1,3 a 2,7 s |
| Moran global (999) | < 5 s | instantáneo |
| LISA (9 999) | < 2 min | 12 s |
| Getis-Ord (9 999) | < 2 min | se mide; con 999 fueron 23 s la primera vez |
| HDBSCAN Quito | < 30 s | 4 s |
| Tablero, con caché | < 10 s | — |

**Constraints**: nada se descarga en clase; herramientas de solo lectura; Galápagos fuera del
análisis por parroquia.

**Scale/Scope**: 1 023 parroquias, 4 758 sectores, 29 454 puntos; unas 15 funciones, 3
herramientas, 1 especialista, 1 página, 2 cuadernos y 1 presentación.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.3.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 Cinco piezas | cuaderno `07_estadistica` (+ soluciones), `geoia/estadistica.py`, `app/pages/07_estadistica.py`, 3 herramientas + especialista, presentación | ✅ |
| 8 Fuentes | incidentes **simulados**; población **INEC** (Censo 2022, total por parroquia y por sector, sin datos de personas); límites del INEC | ✅ |
| 10 y 11 Vectorial y metros | polígonos y puntos; áreas, distancias, tolerancia y HDBSCAN en 32717 | ✅ |
| 14 Librerías | ninguna nueva | ✅ |
| 16 ≤ 2 min | medido (research R3 a R7) | ✅ |
| 18, 19, 21 y 22.1 Agente | especialista nuevo; 3 herramientas de solo lectura con listas cerradas; 3 preguntas de evaluación | ✅ |
| 29 y 30 Anteriores | `HERRAMIENTAS` solo crece (18); los otros especialistas no cambian; `preparar_censo.py` conserva su uso por sector | ✅ |
| 37 Publicación | el CSV por parroquia es público y pequeño; la base de 595 MB **no** se guarda | ✅ |

**Resultado del gate**: aprobado. Re-chequeo tras el diseño: sin cambios.

## Project Structure

```text
geoia/estadistica.py                   # NUEVO (ge)
geoia/tools.py                         # + 3 herramientas; HERRAMIENTAS_ESTADISTICA
geoia/agentes/especialistas.py         # + especialista "estadistica_espacial"
geoia/agentes/instrucciones.py         # + instrucciones del especialista
scripts/preparar_censo.py              # + --nivel parroquia (reutilizable)
datos/publicos/INEC_Censo2022/poblacion_parroquias.csv · fuente_parroquias.md
datos/FUENTES.md                       # + población por parroquia
app/pages/07_estadistica.py · app/main.py (Análisis)
scripts/construir_cuaderno_07.py · notebooks/07_estadistica(_soluciones).ipynb
presentaciones/07_estadistica/ · index.html
tests/test_estadistica.py · test_tools.py · test_tablero.py · test_agentes.py · evaluacion_agente/preguntas.json
CAMBIOS.md
```

## Complexity Tracking

| Pieza | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Reina con tolerancia de 10 m | las rendijas de los límites de 2012 dejan a Cuenca y Huaquillas sin vecinos | reina estricta: dos islas falsas; se muestra como ejemplo |
| C2 9 999 permutaciones en lo local | con 999 la corrección por falsos descubrimientos no deja ninguna zona; cuesta lo mismo | 999: la corrección pierde sentido |
| C3 Caché de proceso | LISA y Getis-Ord tardan 12 a 25 s; el tablero y el chat deben responder rápido | caché en disco: escribe en `datos/` y complica el modo solo lectura |

## Pendientes

- Generar `poblacion_parroquias.csv` con el script ampliado (la base ya está en la carpeta
  temporal de esta sesión; si se borró, se descarga de nuevo).
