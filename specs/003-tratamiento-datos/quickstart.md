# Guía de validación: Módulo 03 · Tratamiento de datos

Los comandos son de PowerShell. Se ejecutan desde la carpeta raíz, en Windows con Python 3.14.

## 0. Requisitos previos

- **Módulos 01 y 02**: funcionan y sus pruebas pasan.
- **`datos/publicos/Data Points/`**: descargado desde el enlace de
  [datos/LEEME.md](../../datos/LEEME.md). Contiene `Cajeros_2020.xlsx` y
  `capa_competencia_1.csv`.
- **`datos/publicos/Nominatim/demo_nominatim.csv`**: ya viene en el repositorio. El autor lo
  generó una vez con `python scripts/demo_nominatim.py`, con internet.
- **Clave de IA (opcional)**: `.env` con `ANTHROPIC_API_KEY` y `MODELO_ESPECIALISTA`. Sin ella,
  todo funciona y solo §18 muestra un aviso.

## 1. Verificación

```powershell
pip install -r requirements.txt
python -m geoia.verificar
```

**Esperado**: `geopy` aparece en ✔, junto a las demás librerías.

## 2. Pruebas

```powershell
pytest tests
pytest --nbmake notebooks/01_introduccion.ipynb notebooks/02_operaciones.ipynb notebooks/02_operaciones_soluciones.ipynb notebooks/03_tratamiento.ipynb notebooks/03_tratamiento_soluciones.ipynb
```

**Esperado**:
- todo pasa (regla 30, SC-009);
- sin `Data Points`, las pruebas que lo necesitan se omiten con un mensaje;
- sin clave, el cuaderno pasa igual (FR-012).

## 3. Escenarios a comprobar

| # | Escenario | Comando o lugar | Resultado esperado |
|---|---|---|---|
| 1 | Unificación | `gt.unificar_instituciones(t)[1]` | reporte de variantes unificadas y registros cambiados |
| 2 | Diagnóstico | `gt.diagnosticar_calidad(gt.cargar_cajeros(validados=False))` | 5 filas, con validez ≥ 106 registros (latitud) y la tabla original sin cambios |
| 3 | Limpieza | `gt.limpiar_direccion("Av. Rumiñahui s/n, sector El Inca")` | `"AV RUMIÑAHUI SECTOR EL INCA"`: la Ñ se conserva |
| 4 | Escala | `gt.clasificar_similitud([0.5, 0.49, 0.25, 0.2, 0.19])` | aprueba, semi aprueba, existen problemas, existen problemas, problemas (SC-006) |
| 5 | Semáforo | `gt.resumen_semaforo(gt.cargar_cajeros())` | la suma es 25 028 (SC-001); verde + amarillo ≥ 95 % (SC-003) |
| 6 | Comparación con R | `gt.comparar_con_r()["coincidencia"]` | ≥ 0,95 sobre las filas emparejadas (medido: 98,6 % en 12 418) (SC-002) |
| 7 | Ambigüedad | prueba con un punto de dos versiones válidas | calidad "ambigua"; nunca se elige en silencio |
| 8 | Imputación | `gt.validar_coordenadas(t, imputar=True)` | "imputada" en gris, fuera de `puntos_para_analisis` |
| 9 | Caja negra | `gt.explicar_reparacion()` | 99,65 % "reparada", idéntico fila por fila al módulo 02 (SC-004) |
| 10 | Catálogo | `gt.geocodificar(["AV 10 DE AGOSTO Y CUERO Y CAICEDO"], "1701")` | "encontrado" con similitud ≥ 0,50; si la dirección es inventada, "sin resultado" |
| 11 | Nominatim | `gt.geocodificar_nominatim(muestra[:15])` sin internet | lee el archivo guardado y lo avisa |
| 12 | IA sin clave | §18 del cuaderno | aviso; la celda no falla |
| 13 | Tablero | `streamlit run app/main.py` → "03 · Tratamiento" | el mapa por semáforo cambia en < 5 s al elegir otra provincia |
| 14 | Agente | `pytest tests/test_tools.py` | 11 herramientas; las 3 nuevas responden y rechazan entradas inválidas |
| 15 | Presentación | abrir `presentaciones/03_tratamiento/index.html` sin internet | < 5 MB, enlazada desde el índice |
| 16 | Taller | ejecutar `03_tratamiento_soluciones.ipynb` | las 5 preguntas dicen ✔; en el cuaderno sin resolver dicen "pendiente" |

## 4. Valores de referencia

Medidos el 2026-11-30 con los datos del curso (Windows 11, Python 3.14.7):

| Qué | Valor |
|---|---|
| Diagnóstico (cajeros) | completitud 92 · validez 148 · unicidad 1 534 (clave institución + nombre) · consistencia 126 · exactitud 604 |
| Semáforo (25 028) | alta 24 286 · herencia 47 · distancia 100/150/200: 70/16/4 · baja 154 · ambigua 30 · sin corregir 421 |
| Colores | verde 97,04 % · amarillo 0,55 % · naranja 0,62 % · revisión 0,12 % · rojo 1,68 % |
| Comparación con R | 98,6 % de coincidencia en 12 418 registros emparejados (de 12 420) |
| Caja negra del 02 | 99,65 % reparadas, idéntica fila por fila · 421 incidentes serían ambiguos |
| Subcircuito | 99,9 % de los puntos confiables |
| Catálogo de geocodificación | 8 149 direcciones (cajeros de calidad alta) |
| Nominatim (15 cruces simulados) | cruce: 0 de 15 · solo la calle: 15 de 15, mediana ≈ 470 m del cruce real |
| Reglas en la muestra de §18 | 76,7 % de los campos (número y cantón 100 %, intersección 46,7 %) |
| IA en la muestra de §18 (claude-sonnet-5-5) | 100 % de los campos, 30 de 30 aceptadas (ninguna inventada), 53 s; cuaderno con IA ≈ 86 s |
| Taller (Guayas) | 40 · 1 524 · 1,34 % · BANCO DEL PACIFICO · 1 093 |
| Tiempos | validar 25 028 cajeros ≈ 2,5 s (7 s la primera vez con subcircuitos); cuaderno ≈ 27 s; tablero < 5 s por cambio |
| Presentación | 22 diapositivas, 0,31 MB |
