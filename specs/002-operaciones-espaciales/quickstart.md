# Guía de validación: Módulo 02 · Datos y operaciones espaciales

Comandos en PowerShell, desde la carpeta raíz, en Windows con Python 3.14.

## 0. Requisitos previos

- El módulo 01 está instalado y funciona (`python -m geoia.verificar` dice "Entorno listo").
- `datos/publicos/Data Points/` descargada desde el enlace de [datos/LEEME.md](../../datos/LEEME.md).
- `datos/publicos/OSM/` ya viene en el repositorio; el autor la generó una vez con
  `python scripts/descargar_osm.py`.

## 1. Verificación

```powershell
pip install -r requirements.txt
python -m geoia.verificar
```

**Esperado**: rdata y openpyxl en ✔, y una línea más: "✔ Data Points en su lugar". Si falta,
aparece ✘ con el enlace.

## 2. Pruebas

```powershell
pytest tests
pytest --nbmake notebooks/01_introduccion.ipynb notebooks/02_operaciones.ipynb notebooks/02_operaciones_soluciones.ipynb
```

**Esperado**: todo pasa (regla 30). Sin `Data Points`, las pruebas que lo necesitan se omiten
con un mensaje que lo explica.

## 3. Valores de referencia

| Comprobación | Valor esperado |
|---|---|
| `cargar_incidentes()` | 140 479 filas; al menos 99 % "reparada" (medido: 99,65 %) |
| Población total 2017 (`cargar_poblacion_provincias`) | 16 706 657 habitantes en 23 provincias |
| `calcular_tasa(60, 40_000)` / `calcular_tasa(1_000, 2_000_000)` | 150 / 50 |
| `unir_por_ubicacion` | 0 duplicados |
| `agregar_encuesta_por_canton()` | 207 cantones con datos; `2302` no cruza |
| `ejemplo_relaciones()` | punto 1 dentro; punto 2 toca pero no está dentro |
| Área de `zona_de_influencia` de un punto con 300 m | ≈ 282 700 m² (π·300²) |
| `disolver_por` | la tasa del grupo es igual a la suma de incidentes entre la suma de población |
| `cargar_osm("colegios")` | ≈ 540 puntos en Quito urbano |
| Taller final (`02_operaciones_soluciones.ipynb`) | las 5 preguntas en ✔: 29 451 incidentes; robo a personas; ≈ 413 m; osm_id 425420060; 843 a más de 1 km |
| Taller sin resolver (`02_operaciones.ipynb`) | las 5 preguntas en "pendiente", sin errores |

## 4. Tablero

```powershell
streamlit run app/main.py
```

Abrir **Análisis → 02 · Operaciones**, elegir Guayas y los cuatro tipos de mapa. **Esperado**:
cada mapa aparece en menos de 5 s, con la leyenda y el rótulo "simulado".

## 5. Herramientas

```powershell
python -c "from geoia.tools import HERRAMIENTAS as H; print([h.name for h in H])"
```

**Esperado**: las 4 herramientas del módulo 01 más `contar_por_zona`, `calcular_tasa`,
`zona_de_influencia` y `mostrar_mapa_incidentes`.

## 6. Presentación

Abrir `presentaciones/02_operaciones/index.html` sin internet. **Esperado**:
- conceptos antes del código;
- notas del expositor con la tecla N;
- figuras rotuladas "simulado";
- `presentaciones/index.html` enlaza el módulo 02.
