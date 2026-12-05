# Guía de validación: Módulo 06 · Accesibilidad y cobertura

## 0. Preparación (solo el autor, una vez, con internet)

```powershell
.venv\Scripts\python.exe scripts\descargar_redes.py   # redes a pie y en auto (≈ 4 min)
.venv\Scripts\python.exe scripts\preparar_censo.py    # población por sector (≈ 2 min + 595 MB temporales)
```

**Resultado**:
- `datos/publicos/OSM/red_a_pie/` y `red_auto/` (parquet);
- `datos/publicos/INEC_Censo2022/sectores_170150.gpkg`.

Todo se versiona y los participantes lo reciben con el repositorio. Para otra zona:
`--parroquia` / `--canton` (redes) y `--codigo` (censo); ver `datos/FUENTES.md`.

## 1. Pruebas

```powershell
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m pytest --nbmake notebooks
```

**Esperado**: todo pasa sin internet ni clave (SC-006).

## 2. Escenarios

| # | Escenario | Esperado |
|---|---|---|
| 1 | `ga6.resumen_red("a_pie")` | 68 289 nodos · 193 802 aristas; carga en menos de 2 min |
| 2 | Ruta a pie entre dos UPC | metros por la red ≥ metros en línea recta (SC-004) |
| 3 | `ga6.isocrona(punto, [5, 10, 15])` | anillos anidados; área menor que la del buffer |
| 4 | `ga6.cobertura("upc", 15, "a_pie")` | ≈ 77 % de 1 775 989 personas (las de sectores con polígono); cubierta + no cubierta = total (SC-003); menos de 2 min (SC-002) |
| 5 | `ga6.zonas_desatendidas("upc", 15)` | 10 zonas con más población sin cobertura |
| 6 | Tablero → Análisis → Accesibilidad | mapa e indicadores; cambio de minutos en menos de 5 s con caché |
| 7 | Con clave de Claude: evaluación | ≥ 85 % con las 4 preguntas nuevas (SC-005) |
| 8 | Con clave de Google: `comparar_con_google` | tabla OSM frente a Google; sin clave, aviso |

## 3. Valores de referencia (medidos el 5 dic de 2026)

| Medida | Valor |
|---|---|
| Red a pie | 68 289 esquinas · 193 802 tramos · ≈ 5 748 km · 12,3 MB |
| Red en auto | 30 385 esquinas · 76 093 tramos · ≈ 3 916 km · 5,1 MB |
| Carga de una red desde el disco | ≈ 1,5 s |
| Población (sectores con polígono) | 1 775 989 en 4 758 sectores (7 sectores, 375 personas, sin polígono) |
| Ruta a pie Plaza Grande → La Carolina | 7 574 m por la red · 6 640 m en recta · cociente 1,14 · 101 min |
| Ruta en auto, corta / rápida | 8 206 m en 11,0 min / 8 278 m en 10,8 min |
| Isócrona cóncava 5 / 10 / 15 min (Plaza Grande) | 0,14 / 0,76 / 1,96 km² (círculo: 0,44 / 1,77 / 3,98 km²) |
| Cobertura UPC a pie 5 / 10 / 15 min | 24,5 % / 58,9 % / 77,1 % (182 puntos) |
| Cobertura salud a pie 15 min | 76,0 % (431 puntos) |
| Cobertura colegios a pie 15 min | 87,5 % (515 puntos) |
| Cobertura UPC en auto 15 min | 95,0 % |
| Personas a más de 15 min a pie de una UPC | 407 424 |
| Zona más desatendida (UPC, 15 min a pie) | 170150999 (área dispersa): 8 838 personas |
| Tiempo de `cobertura` | 1 a 4 s (rejilla de 50 m) |
| Mejor propuesta de UPC del taller | (-0.0892, -78.5048): ≈ 15 065 personas nuevas (umbral 10 000) |
| Google Routes con la clave del autor | responde (Routes API activada el 5 dic); sus cifras no se guardan (regla 8.2) |
