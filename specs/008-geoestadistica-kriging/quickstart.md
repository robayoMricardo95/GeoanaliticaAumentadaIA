# Guía de validación: Módulo 08 · Geoestadística

## 0. Preparación (solo el autor, una vez, con internet)

```powershell
.venv\Scripts\python.exe scripts\descargar_inamhi.py --variable lluvia          # segundos
.venv\Scripts\python.exe scripts\descargar_inamhi.py --variable temperatura     # segundos
.venv\Scripts\python.exe scripts\descargar_elevacion.py                         # ≈ 40 s (2 494 puntos)
.venv\Scripts\python.exe scripts\descargar_nasa_power.py                        # ≈ 3 min (312 estaciones)
.venv\Scripts\python.exe scripts\descargar_chirps.py                             # ≈ 21 min (41 estaciones de Quito)
```

**Resultado**: CSV y `fuente.md` en `datos/publicos/INAMHI/`, `Elevacion/`, `NASA_POWER/` y `CHIRPS/`. Se
versionan. Cada script responde a `--help` en español.

## 1. Pruebas

```powershell
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m pytest --nbmake notebooks
```

**Esperado**: todo pasa sin internet ni clave (SC-007).

## 2. Escenarios

| # | Escenario | Esperado |
|---|---|---|
| 1 | `len(gg.cargar_estaciones("lluvia"))` y `("temperatura")` | ≈ 312 y ≈ 73 (SC-002) |
| 2 | `gg.tendencia("temperatura", "altura")` | pendiente ≈ -4,5 °C por 1 000 m, r ≈ -0,98 |
| 3 | `gg.comparar_modelos("lluvia")` | el esférico tiene el menor error; rango ≈ 140 km |
| 4 | `gg.kriging("lluvia")` | 2 483 puntos; desviación mayor lejos de las estaciones (SC-005) |
| 5 | `gg.validacion_cruzada("lluvia")` | kriging ≈ 338 mm < estación más cercana ≈ 390 mm (SC-003) |
| 6 | `gg.comparar_modelo_global()` | NASA POWER ≈ 580 mm > kriging (SC-003) |
| 7 | `gg.comparar_metodos_temperatura()` | regresión kriging < kriging y < regresión sola (SC-004) |
| 7b | `gg.comparar_quito()` | estación más cercana ≈ 242 < kriging ≈ 280 < CHIRPS ≈ 391 (mm) |
| 8 | `gg.predecir_en_punto("lluvia", -0.2105, -78.4889)` (EPN) | valor, intervalo y estación más cercana |
| 9 | Un punto en Galápagos o en Perú | mensaje claro con el rango válido |
| 10 | Tablero → Análisis → Geoestadística | cambian el variograma y los mapas al cambiar la variable o el modelo |
| 11 | Con clave de Claude: evaluación | ≥ 85 % con las 3 preguntas nuevas (SC-006) |

## 3. Valores de referencia (medidos el 6 dic de 2026)

| Medida | Valor |
|---|---|
| Estaciones de lluvia | 947 publicadas; 323 con ≥ 10 años completos 1981–2010; 313 en el continente; 1 par repetido |
| Estaciones de temperatura | 360 publicadas; 81 con ≥ 10 años; 73 en el continente |
| Lluvia normal | 172 a 4 982 mm, mediana 1 099 |
| Temperatura frente a altura | -4,45 °C por 1 000 m, r = -0,984 |
| Variograma de la lluvia (15 clases) | esférico: rango 140 km, error 66 778 · exponencial 193 km · gaussiano 137 km |
| Kriging de la malla de 10 km | 2 483 puntos (malla alineada a múltiplos de 10 km), 0,1 s; desviación 202 mm (< 5 km) y 839 mm (> 40 km) |
| Validación cruzada de la lluvia | kriging 338 · estación más cercana 390 · NASA POWER 580 · promedio 617 (mm) |
| Validación cruzada de la temperatura | kriging 1,91 · bosque 0,80 · regresión kriging con bosque 0,71 · recta 0,77 · recta + kriging 0,54 (°C) |
| Quito (41 estaciones) | lluvia 343 a 3 656 mm; cercana 242 · kriging 280 · kriging con CHIRPS 295 · CHIRPS 391 · promedio 491 (mm) |
| Punto más alto de la malla (4 672 m; estación más alta: 3 510 m) | bosque 10,4 °C (no extrapola) frente a la recta, 5,2 °C |
