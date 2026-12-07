---
description: "Lista de tareas del módulo 09 · Machine learning, deep learning y cierre"
---

# Tasks: Módulo 09 · Machine learning, deep learning y cierre

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/](contracts/) y [quickstart.md](quickstart.md).

**Tests**: SÍ (FR-020). Corren sin internet ni clave:
- una tabla sintética pequeña para la lógica: pliegues sin fuga, rezago y suma de SHAP;
- los datos reales para las cifras;
- Iowa se salta si falta.

## Phase 1: Setup, constitución y datos

- [ ] T001 Enmendar `.specify/memory/constitution.md` a **v4.6.0** (regla 8 e historial). Se
  permiten datos abiertos oficiales de otros países sobre **establecimientos**, con estas
  condiciones:
  - licencia abierta;
  - agregados por establecimiento;
  - sin datos de personas;
  - script reutilizable con `fuente.md`;
  - rotulados "real".
- [ ] T002 `scripts/descargar_iowa.py`:
  - opciones `--anio` (2025), `--sin-geocodificar` y `--salida`;
  - baja `https://idh-be.iowa.gov/api/v1/datasets/<id>/rows.csv` a una carpeta temporal; el id
    del año se busca en el catálogo, con 1262 para 2025 y 1263 para 2026 por defecto;
  - resume por tienda en bloques: ventas en dólares, litros y líneas;
  - geocodifica con Nominatim (1,1 s, agente de usuario genérico): primero por dirección, luego
    por código postal;
  - es **reanudable**: guarda el avance en un CSV parcial;
  - baja la población por condado del Censo de EE. UU.;
  - escribe `datos/publicos/Iowa/ventas_tiendas_<anio>.csv`, `poblacion_condados.csv` y
    `fuente.md` (CC BY 4.0, con su cita).
  - **Ejecutarlo** en segundo plano (≈ 45 min).
- [ ] T003 [P] Registrar Iowa en `datos/FUENTES.md` y `datos/LEEME.md`.

## Phase 2: Foundational (`geoia/modelos.py`)

- [ ] T004 Crear `geoia/modelos.py` (`gm`) con:
  - `VARIABLES` y `MODELOS`;
  - `tabla_parroquias(categoria)`, con las variables de research R1 y `attrs["vecinas"]` (reina
    con 10 m);
  - `_rezago(y, vecinas, mascara)` sin la propia zona;
  - `pliegues(zonas, tipo, n)` aleatorios o por provincia;
  - semilla y `torch.set_num_threads(4)`.

## Phase 3: US 1 y US 2 · Tabla y competencia (P1)

- [ ] T005 [US2] Modelos internos (sin argumentos externos y con semilla):
  - referencia, random forest, XGBoost y procesos gaussianos;
  - red neuronal en torch (perceptrón 32-16, *dropout*, Adam, L1);
  - red de grafos GraphSAGE y GCN con torch_geometric (enmascarando la prueba) y su versión
    manual (`x·W₁ + Â·x·W₂`).
- [ ] T006 [US2] `competencia(categoria, modelos=None, afinados=False)` con las dos validaciones,
  la misma partición para todos y caché de proceso.

## Phase 4: US 3 · Optuna (P1)

- [ ] T007 [US3] `afinar(modelo, categoria, pruebas=20)`:
  - para random forest, XGBoost y la red neuronal;
  - la nota es la espacial;
  - la primera prueba es la configuración por defecto;
  - usa `TPESampler` con semilla;
  - devuelve la historia;
  - `competencia(afinados=True)` usa los ajustes ganadores.

## Phase 5: US 4 · SHAP (P1)

- [ ] T008 [US4]:
  - `explicar(modelo)` (importancia global);
  - `explicar_zona(codigo)`, con la cascada y la advertencia;
  - `mapa_shap(variable)`;
  - `comparar_shap()`;
  - gráficos con matplotlib.

## Phase 6: US 5 y US 6 · Redes neuronales (P1/P2)

- [ ] T009 [US5] `curva_aprendizaje()`: pérdida de entrenamiento y de prueba por época.
- [ ] T010 [US6]:
  - `red_de_grafos(capas, tipo, manual)`, con la predicción para todas las parroquias y su
    error espacial;
  - `riesgo_por_vecindad(codigo)`;
  - `mapa_prediccion(...)`.

## Phase 7: US 7 · Caso de negocio Iowa (P2)

- [ ] T011 [US7] Funciones de Iowa:
  - `cargar_tiendas_iowa()`;
  - `tabla_tiendas()`, con estas variables:
    - población del condado;
    - competidores a menos de 5 km;
    - rezago de 5 vecinas sin la propia;
    - cadena según el nombre;
    - ciudad grande;
    - log de las ventas;
    - medidas en EPSG:26915;
  - `competencia_tiendas()`, validada por condado;
  - `explicar_tienda(numero)`;
  - `mapa_tiendas()`.

## Phase 8: Taller y pruebas

- [ ] T012 `PREGUNTAS_TALLER` y `revisar` con 5 preguntas:
  - el ganador con la nota espacial;
  - cuánto empeora XGBoost de la aleatoria a la espacial;
  - la variable más importante de SHAP;
  - capas de GraphSAGE que dan menor error;
  - la cadena de Iowa con más ventas en total.
- [ ] T013 `tests/test_modelos.py`:
  - sintéticos: pliegues sin provincias compartidas, rezago sin la propia, suma de SHAP, Optuna
    que no empeora, red de grafos manual frente a la de la librería;
  - reales: nota espacial ≥ aleatoria, ganador, tiempos;
  - Iowa (si están los datos);
  - errores claros y taller.

## Phase 9: US 8 · Agente y demo (P1)

- [ ] T014 [US8] `geoia/tools.py`: `competencia_modelos` (texto + tabla), `explicar_prediccion`
  (texto) y `riesgo_por_vecindad` (texto + mapa), de solo lectura; `HERRAMIENTAS_MODELOS` (3);
  `HERRAMIENTAS` (25).
- [ ] T015 [US8] Agentes:
  - instrucciones, `crear_especialista_modelos` y `"modelos_predictivos"` en `ESPECIALISTAS`;
  - exportar el especialista;
  - doctest del almacén (25).
- [ ] T016 [US8] Evaluación y pruebas:
  - 3 preguntas de evaluación (módulo "09");
  - actualizar `tests/test_tools.py`, `test_tablero.py` y `test_agentes.py` (cinco
    especialistas y delegación);
  - demo de ensayo encadenada en las pruebas.

## Phase 10: US 9 · Tablero, cuaderno, presentación y cierre (P1)

- [ ] T017 [US9] `app/pages/09_modelos.py`, con selector de categoría y estas pestañas:
  - Competencia;
  - Optuna;
  - SHAP (con mapa);
  - Redes;
  - Iowa.

  Registrarla en Análisis de `app/main.py`; pruebas de humo y `gb.revisar_pagina`.
- [ ] T018 [US9] `scripts/construir_cuaderno_09.py`, con "Manos a la obra" por sección:
  - §0 librerías;
  - §1 la tabla de parroquias;
  - §2 la nota honesta;
  - §3 Optuna;
  - §4 SHAP;
  - §5 red neuronal;
  - §6 red de grafos;
  - §7 Iowa;
  - §8 el especialista y la demo final;
  - §9 tablero;
  - §10 taller;
  - cierre del curso.

  Generar los dos cuadernos y correr nbmake.
- [ ] T019 [P] [US9] `presentaciones/09_modelos/plantilla.html`:
  - estilo común y chip de cuaderno por lámina;
  - ganchos;
  - cierre del curso con el arco de los 9 módulos;
  - índice en `presentaciones/index.html`.

## Phase 11: Polish

- [ ] T020 `CAMBIOS.md`, valores de referencia en `quickstart.md`, suite completa y nbmake de
  todos los cuadernos. Commit y etiqueta `modulo-09` solo con permiso del autor.

## Dependencies & Execution Order

- T001 → T002 (en segundo plano) · T003 en paralelo.
- T004 → T005 → T006 → T007 → T008 → T009–T010.
- T011 necesita T002.
- T012–T013 → T014–T016 → T017–T018.
- T019 en paralelo.
- **MVP**: T001, T004–T008 (competencia con la nota honesta, Optuna y SHAP sobre las
  parroquias).
