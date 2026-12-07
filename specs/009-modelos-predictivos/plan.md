# Implementation Plan: Módulo 09 · Machine learning, deep learning y cierre

**Branch**: `009-modelos-predictivos` (trabajo en `master`) | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo "Módulos 6 a 10", secciones 9.3 a 9.9;
- la constitución v4.5.1.

## Summary

Se responde **"¿qué modelo gana con una nota honesta, por qué, y cómo queda el producto?"** con la
tasa real de emergencias del ECU 911 por parroquia:
- la competencia con validación aleatoria frente a espacial por provincia;
- Optuna;
- SHAP;
- la red neuronal y la red de grafos;
- la demo final con el agente.

El caso de negocio son las ventas reales de 2 243 tiendas de Iowa.

Verificado ([research.md](research.md)):

| Qué | Resultado |
|---|---|
| Nota espacial frente a aleatoria | peor en **todos** los modelos (5 a 15 puntos) |
| Ganador con la nota honesta | **GraphSAGE de 1 capa, 35,4** · XGBoost 36,0 · procesos gaussianos 36,4 |
| Red de grafos GCN | 54 (peor que la media, 46,6): diluye la propia zona |
| Optuna (XGBoost, 20 pruebas) | 35,8 → 35,5 en 9 s; elige el modelo más simple |
| SHAP | 0,3 s; suma exacta; rezago y densidad pesan más |
| Iowa 2025 | 3 044 689 líneas, 2 243 tiendas, 99 condados, 520,7 M USD; geocodificación 100 % en la muestra |

El agente gana el especialista **"modelos predictivos"**.

## Technical Context

**Language/Version**: Python 3.14 (python.org), Windows.

**Primary Dependencies** (ya fijadas, ninguna nueva):
- scikit-learn 1.9.1 (random forest, procesos gaussianos, `KFold`, `GroupKFold`);
- xgboost 3.4.1;
- optuna 5.0.0;
- shap 0.54.1;
- torch 2.15.0 (red neuronal y plan B de la red de grafos);
- torch_geometric 2.8.1 (`SAGEConv`, `GCNConv`);
- libpysal (vecindad reina del módulo 07);
- geopy (Nominatim).

**Storage** (versionado, pocos cientos de KB):
- `datos/publicos/Iowa/ventas_tiendas_2025.csv` (resumen por tienda con su ubicación);
- `poblacion_condados.csv`;
- `fuente.md`.

Los resultados de los modelos quedan en la memoria del proceso; nada se escribe en `datos/`.

**Testing**: pytest + AppTest + nbmake, sin internet ni clave (el `conftest.py` de la raíz vacía
las claves). Hay una tabla sintética pequeña para la lógica (pliegues sin fuga, rezago, suma de
SHAP) y los datos reales para las cifras. Las pruebas que necesitan Iowa se saltan si falta.

**Performance Goals**: ver research R7; todo por debajo de 2 minutos, con caché de proceso.

**Constraints**:
- semilla fija en todos los modelos, incluido torch;
- CPU con 4 hilos como máximo;
- herramientas de solo lectura;
- nada se descarga en clase.

**Scale/Scope**: 1 023 parroquias y 2 243 tiendas. Se construyen unas 18 funciones, 3
herramientas, 1 especialista, 2 scripts, 1 página, 2 cuadernos y 1 presentación con el cierre del
curso.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.5.1**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 Cinco piezas | cuaderno `09_modelos` (+ soluciones), `geoia/modelos.py`, `app/pages/09_modelos.py`, 3 herramientas + especialista, presentación | ✅ |
| 8 Fuentes | ECU 911 y Censo 2022 (datos abiertos oficiales del Ecuador); Censo de EE. UU. (dominio público); Nominatim (8.2) | ✅ |
| 8 Fuentes | **Iowa: establecimientos reales de otro país** | ⚠️ enmienda v4.6.0 (C1), pedida por el autor |
| 10 y 11 | solo vectorial; distancias en EPSG:32717 (Ecuador) y EPSG:26915, UTM 15 N (Iowa) | ✅ |
| 14 Librerías | ninguna nueva | ✅ |
| 16 ≤ 2 min | medido (R7); la geocodificación es preparación única | ✅ |
| 18, 19, 21 y 22.1 Agente | especialista nuevo; 3 herramientas de solo lectura; 3 preguntas de evaluación | ✅ |
| 29 y 30 Anteriores | `HERRAMIENTAS` solo crece (25); los otros especialistas no cambian | ✅ |

**Resultado del gate**: aprobado con la enmienda C1 (se aplica en la primera tarea).

## Project Structure

```text
geoia/modelos.py                     # NUEVO (gm)
geoia/tools.py                       # + 3 herramientas; HERRAMIENTAS_MODELOS
geoia/agentes/especialistas.py       # + especialista "modelos_predictivos"
geoia/agentes/instrucciones.py
scripts/descargar_iowa.py            # NUEVO: ventas por tienda + geocodificación
scripts/descargar_poblacion_eeuu.py  # NUEVO: población por condado (o dentro de descargar_iowa.py)
datos/publicos/Iowa/                 # CSV + fuente.md
datos/FUENTES.md · datos/LEEME.md
app/pages/09_modelos.py · app/main.py (Análisis)
scripts/construir_cuaderno_09.py · notebooks/09_modelos(_soluciones).ipynb
presentaciones/09_modelos/ · index.html
tests/test_modelos.py · test_tools.py · test_tablero.py · test_agentes.py · evaluacion_agente/preguntas.json
.specify/memory/constitution.md (v4.6.0) · CAMBIOS.md
```

## Complexity Tracking

| Pieza | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Enmienda de la regla 8 | Iowa son establecimientos reales; el autor pidió un caso de negocio con ventas reales | ventas simuladas sobre lugares reales |
| C2 GraphSAGE en lugar de GCN | GCN sale peor que la media (diluye la propia zona); GraphSAGE gana | solo GCN, como el insumo: se muestra como el intento ingenuo |
| C3 Variables nacionales sin OSM | las capas OSM cubren solo Quito | bajar OSM de todo el país: horas y cientos de MB |
| C4 Geocodificación de 45 min | Iowa 2025 no trae coordenadas | código postal solamente: ubicación pobre para contar competidores |

## Pendientes

- Geocodificar las 2 243 tiendas (≈ 45 min, en segundo plano durante la implementación).
- Medir el modelo de Iowa con las tiendas ya ubicadas.
