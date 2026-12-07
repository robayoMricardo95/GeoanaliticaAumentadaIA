# Implementation Plan: Módulo 08 · Geoestadística

**Branch**: `008-geoestadistica-kriging` (trabajo en `master`) | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/Módulos 6 a 10 — Análisis espacial avanzado con Python.md`, "Módulo 8";
- el script de R de variograma y kriging en `referencias/r/6_7_8_9_10_analitica/`;
- la constitución v4.4.0.

## Summary

Se responde **"¿cuánto vale algo donde no se midió?"** con datos reales del INAMHI:
- tendencia de la temperatura con la altura;
- variograma de la lluvia anual;
- kriging ordinario sobre una malla de 10 km, con mapa de incertidumbre y validación cruzada;
- regresión kriging de la temperatura con la altura real;
- comparación con un modelo global.

La verificación está hecha ([research.md](research.md)):

| Qué | Resultado |
|---|---|
| Estaciones con normal 1981–2010 | **312** de lluvia y **73** de temperatura en Ecuador continental |
| Temperatura frente a altura | **-4,45 °C por 1 000 m**, r = -0,984 |
| Variograma esférico de la lluvia | rango **140 km**, el de menor error |
| Kriging de la malla (2 494 puntos) | 0,1 s; incertidumbre de 204 mm cerca de una estación y 840 mm lejos |
| Validación cruzada de la lluvia | kriging **338 mm**, estación más cercana 390, NASA POWER **580** |
| Zoom a Quito (41 estaciones) | estación más cercana **242 mm**, kriging 280, CHIRPS 391: lección de límites |
| Validación cruzada de la temperatura | kriging 1,95 °C, bosque 0,80, regresión kriging **0,70** (recta + kriging 0,54) |

**Ajustes aprobados por el autor (6 dic)**: el modelo global del país es **NASA POWER** (ERA5 agota
la cuota del servicio, R5); se agrega el **zoom a Quito** con **CHIRPS** (R11 y R12); enmienda
**v4.5.0** de la regla 8 (R10).

El agente gana el especialista **"geoestadística"** con 3 herramientas.

## Technical Context

**Language/Version**: Python 3.14.7 (Windows).

**Primary Dependencies** (todas ya fijadas, ninguna nueva):
- scikit-gstat 1.0.27 (variograma);
- pykrige 1.7.3 (kriging ordinario);
- scikit-learn 1.9.1 (random forest y regresión lineal);
- scipy (`cKDTree` para la estación más cercana), matplotlib (gráficos) y folium (mapas).

**Storage** (tablas pequeñas versionadas, unos 150 KB en total):
- `datos/publicos/INAMHI/` (normales);
- `datos/publicos/Elevacion/` (malla con altura);
- `datos/publicos/NASA_POWER/` (modelo en las estaciones del país);
- `datos/publicos/CHIRPS/` (satélite en las estaciones de Quito).

Los resultados quedan en la memoria del proceso.

**Testing**: pytest + AppTest + nbmake, sin internet ni clave. Una tabla de prueba pequeña (unas
30 estaciones sintéticas con tendencia conocida) para la lógica; los datos reales para cifras y
tiempos, saltando la prueba si faltan.

**Performance Goals**:

| Operación | Meta | Medido |
|---|---|---|
| Cargar la normal | < 2 s | 0,3 s |
| Variograma | < 5 s | 0,1 a 0,4 s |
| Kriging de la malla | < 10 s | 0,1 s |
| Validación cruzada de la lluvia | < 30 s | 4,1 s |
| Comparación de los 5 métodos de temperatura | < 60 s | 8,4 s |
| Tablero, con caché | < 10 s | — |
| Scripts: INAMHI · altura · NASA POWER | < 2 min · < 2 min · < 5 min | segundos · 38 s · 173 s |
| Script CHIRPS (solo el autor, una vez) | < 30 min | 21 min (41 estaciones) |
| Kriging y validación de Quito | < 10 s | < 2 s |

**Constraints**:
- nada se descarga en clase;
- herramientas de solo lectura;
- se predice en puntos (regla 10);
- los scripts respetan los límites de cada servicio.

**Scale/Scope**: 312 + 73 estaciones (41 en Quito) y 2 494 puntos de malla. Se construyen unas 18
funciones, 3 herramientas, 1 especialista, 4 scripts, 1 página, 2 cuadernos y 1 presentación.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.4.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 Cinco piezas | cuaderno `08_geoestadistica` (+ soluciones), `geoia/geoestadistica.py`, `app/pages/08_geoestadistica.py`, 3 herramientas + especialista, presentación | ✅ |
| 8 Fuentes | INAMHI: dato abierto oficial del Ecuador (CC-BY), sin datos de personas, con script y `fuente.md` | ✅ |
| 8 Fuentes | NASA POWER, CHIRPS y SRTM son abiertos pero **internacionales** | ✅ con la enmienda v4.5.0 aprobada (C1) |
| 10 y 11 Vectorial y metros | malla de **puntos**; ningún raster; distancias y variograma en 32717 | ✅ |
| 14 Librerías | ninguna nueva | ✅ |
| 16 ≤ 2 min | medido (R1 a R7) | ✅ |
| 18, 19, 21 y 22.1 Agente | especialista nuevo; 3 herramientas de solo lectura con listas cerradas; 3 preguntas de evaluación | ✅ |
| 29 y 30 Anteriores | `HERRAMIENTAS` solo crece (21); los otros especialistas no cambian | ✅ |
| 37 Publicación | tablas pequeñas y públicas; los CSV crudos no se guardan | ✅ |

**Resultado del gate**: aprobado (la enmienda C1 se aprobó el 6 dic y se aplica en la primera tarea).
Re-chequeo tras el diseño: sin cambios.

## Project Structure

```text
geoia/geoestadistica.py                # NUEVO (gg)
geoia/tools.py                         # + 3 herramientas; HERRAMIENTAS_GEOESTADISTICA
geoia/agentes/especialistas.py         # + especialista "geoestadistica"
geoia/agentes/instrucciones.py         # + instrucciones del especialista
scripts/descargar_inamhi.py            # NUEVO
scripts/descargar_elevacion.py         # NUEVO
scripts/descargar_nasa_power.py        # NUEVO
scripts/descargar_chirps.py            # NUEVO
datos/publicos/INAMHI/ · Elevacion/ · NASA_POWER/ · CHIRPS/   (CSV + fuente.md)
datos/FUENTES.md · datos/LEEME.md
app/pages/08_geoestadistica.py · app/main.py (Análisis)
scripts/construir_cuaderno_08.py · notebooks/08_geoestadistica(_soluciones).ipynb
presentaciones/08_geoestadistica/ · index.html
tests/test_geoestadistica.py · test_tools.py · test_tablero.py · test_agentes.py · evaluacion_agente/preguntas.json
.specify/memory/constitution.md (v4.5.0) · CAMBIOS.md
```

## Complexity Tracking

| Pieza | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Enmienda de la regla 8 | NASA POWER y SRTM son datos abiertos internacionales; sin ellos no hay altura en la malla ni modelo global | datos simulados: el autor pidió datos reales |
| C2 NASA POWER en lugar de ERA5 | ERA5 diario por Open-Meteo agota la cuota con 313 estaciones × 30 años | ERA5: solo los 5 valores ya medidos, como anécdota |
| C3 Dos servicios de altura | Open-Meteo comparte la cuota con el clima; OpenTopoData limita a 1 000 consultas por día | un solo servicio: el script falla si se agota |
| C5 CHIRPS solo en Quito | 30 s por tramo de 10 años: el país entero tardaría horas | CHIRPS nacional: NASA POWER cumple el mismo papel |
| C4 Recta además del bosque | con una sola variable la recta gana y el bosque no extrapola; ocultarlo enseña mal | solo el bosque, como el insumo |

## Pendientes

- Generar los cuatro CSV con los scripts nuevos. La normal, NASA POWER y CHIRPS de Quito ya se
  calcularon en la carpeta temporal y se regeneran con los scripts.
