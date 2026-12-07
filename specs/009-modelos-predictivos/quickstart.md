# Guía de validación: Módulo 09 · Machine learning, deep learning y cierre

## 0. Preparación (solo el autor, una vez, con internet)

```powershell
.venv\Scripts\python.exe scripts\descargar_iowa.py --anio 2025     # ≈ 1 min de descarga + ≈ 45 min de geocodificación
```

**Resultado**: `datos/publicos/Iowa/` con las ventas por tienda, la población por condado y
`fuente.md`. Se versionan.

## 1. Pruebas

```powershell
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m pytest --nbmake notebooks
```

**Esperado**: todo pasa sin internet ni clave (SC-007).

## 2. Escenarios

| # | Escenario | Esperado |
|---|---|---|
| 1 | `len(gm.tabla_parroquias())` | 1 023 |
| 2 | `gm.competencia()` | nota espacial peor que la aleatoria en todos (SC-002) |
| 3 | `gm.competencia().attrs["ganador_espacial"]` | red de grafos (GraphSAGE) o XGBoost |
| 4 | `gm.afinar("xgboost", pruebas=20)` | nota afinada ≤ nota por defecto (SC-004) en segundos |
| 5 | `gm.explicar_zona(...)` | aportes + valor base = predicción (SC-003) |
| 6 | `gm.red_de_grafos(manual=True)` | resultado parecido al de torch_geometric |
| 7 | `gm.competencia_tiendas()` | tabla con la validación por condado |
| 8 | Tablero → Análisis → Modelos predictivos | responde al cambiar la categoría |
| 9 | Con clave: evaluación | ≥ 85 % con las 3 preguntas nuevas (SC-006) |

## 3. Valores de referencia (medidos el 6 dic de 2026)

| Medida | Valor |
|---|---|
| Tasa de seguridad (por 1 000 hab.) | 1 023 parroquias; media 70,2; mediana 52,4; error de predecir la media: 46,6 |
| Aleatoria → espacial | XGBoost 30,9 → 36,0 · procesos gaussianos 31,2 → 36,4 · random forest 30,8 → 36,9 · red neuronal 32,9 → 38,8 · promedio de vecinas 42,2 → 49,5 |
| Red de grafos (espacial) | GraphSAGE 1 capa 35,4 · 2 capas 36,8 · GCN 54 |
| Optuna XGBoost (20 pruebas) | 35,8 → 35,5 en 9 s |
| SHAP (importancia media) | rezago 14,7 · densidad 12,2 · distancia a la cabecera 11,8 · población 9,8 |
| Iowa 2025 | 3 044 689 líneas · 2 243 tiendas · 99 condados · 520,7 M USD · mediana por tienda 82 959 USD |
