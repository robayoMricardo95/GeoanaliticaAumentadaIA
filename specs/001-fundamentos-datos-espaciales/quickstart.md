# Guía de validación: Módulo 01 · Introducción a la geoanalítica con Python

Escenarios para comprobar, de principio a fin, que el módulo cumple la especificación. Todos los
comandos se ejecutan en PowerShell desde la carpeta raíz `CursoSeeDatosGeoespaciales`, en Windows
con Python 3.14.

## 0. Requisitos previos

- Python 3.14 instalado.
- Repositorio descargado, con `datos/publicos/Shape File/Provincias_Cantones_Parroquias/`.

## 1. Instalación y verificación (US1, FR-001 a FR-003, SC-001)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m geoia.verificar
```

**Esperado**: la instalación termina sin errores. La verificación muestra ✔ en cada librería, las
3 pruebas mínimas en verde y "Entorno listo", con código de salida 0, en menos de 1 minuto.

**Caso de error**: `pip uninstall -y folium` y repetir la verificación. Debe aparecer ✘ folium
con la instrucción para corregirlo, y el código de salida debe ser 1.

## 2. Pruebas automáticas (FR-033, SC-003)

```powershell
pytest tests
```

**Esperado**: todas pasan. Cubren cada función de
[funciones_geoia.md](contracts/funciones_geoia.md), las herramientas de
[herramientas.md](contracts/herramientas.md) y la prueba de humo de [tablero.md](contracts/tablero.md).

## 3. Cuaderno de principio a fin (FR-004, FR-035, SC-002)

```powershell
pytest --nbmake notebooks/01_introduccion.ipynb
```

**Esperado**: se ejecuta sin errores, y ninguna celda tarda más de 2 minutos. La última sección
importa `geoia.introduccion` y confirma que da los mismos resultados que las funciones escritas
en clase.

## 4. Tablero (US8, FR-027 a FR-029, SC-004)

```powershell
streamlit run app/Inicio.py
```

**Esperado**:
1. La portada muestra el propósito y el enlace a "01 · Introducción".
2. En la página del módulo, al elegir "Galápagos" y luego "Pichincha", el mapa aparece en menos
   de 5 s con delitos rotulados "simulado" y la explicación del sistema de coordenadas.
3. Sin `.env`, no aparece ningún error.

## 5. Herramientas (US9, FR-030, SC-005)

```powershell
python -c "from geoia.tools import HERRAMIENTAS as H; print([h.name for h in H]); print(H[0].invoke({}))"
```

**Esperado**: los cinco nombres y la lista de 24 provincias.

## 6. Presentación (US10, FR-031 y FR-032, SC-006)

Desconectarse de internet y abrir `presentaciones/01_introduccion/index.html` con doble clic.

**Esperado**:
- se ven todas las diapositivas, en el orden del guion ([contenido.md](contenido.md));
- el retrato y el mapa de John Snow aparecen con fuente y licencia (dominio público);
- no aparece ninguna imagen de la serie ni ningún mapa con datos reales de delitos;
- la tecla N muestra las notas del expositor (parte B de cada tema);
- los conceptos van antes de cualquier diapositiva con código;
- el archivo pesa menos de 5 MB;
- `presentaciones/index.html` enlaza al módulo.

## 6b. Datos de referencia del guion (US3, US4, US6)

En el cuaderno o con `python -c`, se comprueban estos valores:

| Comprobación | Valor esperado |
|---|---|
| Distancia entre las cafeterías A y B | 661 m ± 1 m |
| Envolvente convexa de las cafeterías | 5 vértices |
| Área de la Zona EPN | ≈ 395 700 m² |
| Distorsión de EPSG:32717 | Quito ≈ 0,06 %, Galápagos ≈ 1,36 % |
| `calcular_tasa(60, 40_000)` | 150 |
| `calcular_tasa(1_000, 2_000_000)` | 50 |
| Cantón pequeño destacado | entre las 10 tasas más altas, pero fuera de los 10 conteos más altos |

## 7. Revisión de EPSG:32317 (FR-014, SC-007)

```powershell
Select-String -Path geoia\*.py,app\**\*.py,notebooks\*.ipynb,presentaciones\**\*.html -Pattern "32317|32617"
```

**Esperado**: ningún resultado. También hay una prueba automática equivalente en `tests/`.

## 8. Cierre del módulo (regla 36)

- Existen las cinco piezas del módulo.
- `CAMBIOS.md` tiene la entrada del módulo 01.
- Los pasos 1 a 7 pasan.
