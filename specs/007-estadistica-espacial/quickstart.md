# Guía de validación: Módulo 07 · Estadística espacial

## 0. Preparación (solo el autor, una vez, con internet)

```powershell
.venv\Scripts\python.exe scripts\preparar_censo.py --nivel parroquia   # todo el país (≈ 2 min + 595 MB temporales)
```

**Resultado**: `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv` y
`fuente_parroquias.md`. Se versionan.

## 1. Pruebas

```powershell
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m pytest --nbmake notebooks
```

**Esperado**: todo pasa sin internet ni clave (SC-006).

## 2. Escenarios

| # | Escenario | Esperado |
|---|---|---|
| 1 | `ge.cargar_poblacion_parroquias()["poblacion"].sum()` | 16 938 986 (SC-004) |
| 2 | `ge.pesos_espaciales(ge.malla_ejemplo(lado=3), c)` con torre, alfil y reina | centro 4, 4 y 8; esquina 2, 1 y 3 (SC-003) |
| 3 | `ge.moran_global` sobre los tres patrones de la malla | signo +, - y ≈ 0 (SC-002) |
| 4 | `ge.moran_global("parroquias")` | I ≈ 0,18, p = 0,001; con conteos, I ≈ 0,01 |
| 5 | `ge.lisa("parroquias", corregir=True)` | menos o igual zonas significativas que sin corregir; menos de 2 min (SC-001) |
| 6 | `ge.clusters_puntos(tamano_minimo=100)` | ≈ 38 grupos en ≈ 4 s |
| 7 | Tablero → Análisis → Estadística espacial | cambia I y los mapas al cambiar el criterio |
| 8 | Con clave de Claude: evaluación | ≥ 85 % con las 3 preguntas nuevas (SC-005) |

## 3. Valores de referencia (medidos el 5 dic de 2026)

| Medida | Valor |
|---|---|
| Población por parroquia | 16 938 986 en 1 042 parroquias; 11 sin polígono (89 377 personas) |
| Parroquias analizadas | 1 023 de Ecuador continental con población; 1 021 sin las islas |
| Islas | reina estricta: 4 (Huaquillas, Jambelí, Puná, Cuenca); reina con 10 m: 2 (Jambelí, Puná); 10 km: 381 |
| Malla 10 × 10 (torre) | agrupado 0,901 · ajedrez -1,000 · azar 0,002 |
| Moran, tasa de todos (reina 10 m, 999) | I = 0,176 · p = 0,001 |
| Moran, conteo de todos | I = 0,008 (no significativo) |
| Moran, tasa de robos a personas | I = 0,259 |
| Densidad real de Quito | sector 0,501 · zona 0,452 |
| LISA (9 999, p < 0,05) | 76 Alto-Alto · 70 Bajo-Bajo · 36 Bajo-Alto · 11 Alto-Bajo · 828 no significativas |
| LISA con falsos descubrimientos | 10 significativas (de 193) |
| Getis-Ord Gi* (9 999) | 113 calientes · 80 frías |
| HDBSCAN Quito (29 451 puntos) | tamaño 100: 38 grupos, 19 637 de ruido · tamaño 50: 86 grupos |
| Tiempos | tasa 7 s · Moran 3 s · LISA 15 s · Getis-Ord 5 s · HDBSCAN 5 s |
| ECU 911 2022 (real) | 3 629 882 emergencias · I: violencia 0,401 · robos 0,283 · seguridad 0,247 · tránsito 0,231 · sanitaria 0,125 |
| Taller (soluciones) | 0,259 · 76 · 4 · 86 · 0,401 → ✔ ✔ ✔ ✔ ✔ |
