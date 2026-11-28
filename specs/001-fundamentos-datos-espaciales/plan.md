# Implementation Plan: Módulo 01 · Introducción a la geoanalítica con Python

**Branch**: `001-fundamentos-datos-espaciales` (trabajo en `master`) | **Date**: 2026-11-03, revisado 2026-11-26 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el guion oficial [contenido.md](contenido.md).

## Summary

Primer módulo del curso. Sigue el guion del autor:
- apertura;
- visión general;
- historia (Snow → Tobler);
- discretos y continuos;
- modelo vectorial con las cafeterías de Quito (multipunto y envolvente convexa);
- mapa web con la Zona EPN y las "Poliburgers";
- sistema de coordenadas ("se guarda en grados, se mide en metros");
- Ecuador en datos;
- los tres tipos de datos espaciales;
- cierre hacia el agente.

**Cambio de fondo respecto a la primera versión del plan**: los incidentes pasan a ser **delitos
simulados con población simulada**, para enseñar **tasas por 100 000 habitantes** ("el mapa de
conteos que miente"). Las figuras de la tesis con datos reales se rehacen con datos simulados.
La presentación usa imágenes de John Snow de dominio público y lleva notas del expositor.

**Entregables**:
- las cinco piezas (`01_introduccion`);
- la base común del curso: `requirements.txt` verificado, `python -m geoia.verificar`, la
  portada del tablero, `CAMBIOS.md` y el índice de presentaciones.

## Technical Context

**Language/Version**: Python 3.14 (probado con CPython 3.14.7 en Windows 11)

**Primary Dependencies**:
- geopandas 1.2.0, shapely 2.2.0, pyproj 3.8.0, pyogrio 0.13.0;
- matplotlib 3.11.2, mapclassify 2.11.0, folium 0.20.0;
- streamlit 1.66.1, streamlit-folium 0.27.4;
- scikit-gstat 1.0.27 (Meuse);
- langchain 1.4.8 (herramientas);
- Pillow (reducir imágenes; viene con matplotlib).

La lista completa está en [research.md § R1](research.md).

**Storage**: archivos.
- `datos/publicos/`: fuentes, solo lectura.
- `datos/generados/`: caché de límites simplificados y delitos simulados, ignorada por git.
- `referencias/r/1_Introduccion/`: imágenes de dominio público.

**Testing**: pytest 9.2.0 + nbmake 1.5.5 + `streamlit.testing.v1.AppTest`.

**Target Platform**: laptops con Windows y Python 3.14, sin GPU.

**Project Type**: paquete didáctico `geoia`, con cuaderno, tablero Streamlit y presentación HTML
estática.

**Performance Goals**:
- el mapa de una provincia aparece en el tablero en menos de 5 s;
- la verificación tarda menos de 1 minuto;
- ninguna celda del cuaderno tarda más de 2 minutos;
- generar los delitos simulados tarda menos de 30 s la primera vez (luego se usa la caché).

**Constraints**:
- presentación sin internet y de menos de 5 MB;
- no se descargan capas de límites;
- texto en español sencillo;
- EPSG:32317 y 32617 prohibidos;
- ninguna figura con datos reales de delitos.

**Scale/Scope**:
- datos: 1.040 parroquias, unos 18 millones de habitantes simulados, 10 000 delitos simulados,
  155 puntos de Meuse;
- piezas: unas 40 funciones públicas, 5 herramientas, 2 páginas del tablero y unas 45
  diapositivas.

No quedan NEEDS CLARIFICATION: todo se resolvió en [research.md](research.md) (R1–R16).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*
Evaluado contra la constitución **v2.2.0**.

| Regla | Cumplimiento en el diseño | Estado |
|---|---|---|
| 1–2 Cinco piezas | `notebooks/01_introduccion.ipynb`, `geoia/introduccion.py`, `app/pages/01_introduccion.py`, `geoia/tools.py`, `presentaciones/01_introduccion/index.html` | ✅ |
| 3–5 Cuaderno → geoia; tablero y agente solo usan geoia | el cuaderno cierra comparando con `geoia.introduccion` | ✅ |
| 6 Herramientas envuelven geoia | [herramientas.md](contracts/herramientas.md) | ✅ |
| 7 Nombres en español | `asignar_crs` / `cambiar_crs` junto a `set_crs` / `to_crs` | ✅ |
| 8 Fuentes permitidas | INEC local, Meuse (scikit-gstat), simulados, OSM de fondo; sin descargas de límites | ✅ |
| 9 "simulado" con semilla fija | población, delitos, cafeterías, estaciones y patrones | ✅ |
| 10 Solo vector | la superficie ilustrativa es una malla de **puntos**, no un raster | ✅ |
| 11 Sistemas de coordenadas | fuentes intactas; se entrega en 4326; se mide en 32717 con aviso de distorsión | ✅ |
| 12–16 Tecnología | versiones verificadas (R1); pathlib; CPU | ✅ |
| 17–22 Agente | 5 herramientas tipadas; chat en el módulo 04; tablero sin clave | ✅ |
| 23–27 Lenguaje y didáctica | guion A y B, glosario, docstrings y errores en español; presentación de un solo HTML | ✅ |
| 28–30 Módulos anteriores | no aplica | ✅ |
| 31 Imágenes | retrato y mapa de Snow de dominio público, citados; figuras de la tesis rehechas con datos simulados; sin imágenes de HBO | ✅ |
| 32 Material de R y RPubs | coordenadas del script; estilo del capítulo; texto reemplazado por el guion | ✅ |
| 33–36 Calidad | pruebas por función, prueba de humo, nbmake, `CAMBIOS.md` | ✅ |
| 37–39 Publicación | etiqueta `modulo-01`, índice de presentaciones, `.env` fuera del repositorio | ✅ |

**Resultado del gate**: aprobado, sin advertencias. La cita de la tesis ya no hace falta porque
sus figuras no se usan.

**Re-check después de la Fase 1**: el modelo de datos y los contratos cumplen. Las piezas
adicionales se justifican abajo.

## Project Structure

### Documentation (this feature)

```text
specs/001-fundamentos-datos-espaciales/
├── spec.md
├── contenido.md         # guion oficial del autor
├── plan.md              # este archivo
├── research.md          # Fase 0 (R1–R16)
├── data-model.md        # Fase 1
├── quickstart.md        # Fase 1
├── contracts/
│   ├── funciones_geoia.md
│   ├── herramientas.md
│   └── tablero.md
└── tasks.md             # Fase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
CursoSeeDatosGeoespaciales/
├── requirements.txt              # versiones fijas + "-e ." al final
├── pyproject.toml                # solo declara el paquete geoia
├── CAMBIOS.md
├── .env.ejemplo
├── geoia/
│   ├── __init__.py
│   ├── introduccion.py           # funciones oficiales del módulo 01
│   ├── tools.py                  # HERRAMIENTAS (5)
│   ├── verificar.py              # python -m geoia.verificar
│   └── agentes/__init__.py       # vacío hasta el módulo 04
├── notebooks/01_introduccion.ipynb
├── app/
│   ├── main.py                   # entrada única con st.navigation (regla 2.1, v4.0.0)
│   └── pages/
│       ├── inicio.py             # portada
│       └── 01_introduccion.py
├── presentaciones/
│   ├── index.html
│   ├── construir.py              # incrusta y reduce las imágenes
│   └── 01_introduccion/
│       ├── plantilla.html
│       └── index.html            # autocontenido (generado)
├── tests/
│   ├── conftest.py
│   ├── test_introduccion.py
│   ├── test_tools.py
│   ├── test_tablero.py
│   └── test_codigos_epsg.py      # ni 32317 ni 32617
├── datos/
│   ├── publicos/                 # fuentes (ya existen)
│   └── generados/                # caché (git la ignora)
└── referencias/r/1_Introduccion/
    ├── 1. Introducción.R          # ya existe
    ├── john_snow_retrato.jpg      # nuevo, dominio público
    ├── snow_mapa_colera_1854.jpg  # nuevo, dominio público
    └── fuentes_imagenes.md        # URL, licencia y fecha de descarga
```

**Structure Decision**: un proyecto con el paquete `geoia` en la raíz (regla 2).

## Complexity Tracking

| Pieza adicional | Por qué es necesaria | Alternativa más simple rechazada |
|---|---|---|
| C1 `geoia/verificar.py` | la especificación pide un comando único de verificación | un script suelto: más difícil de invocar igual en todos los equipos |
| C2 `pyproject.toml` mínimo + `-e .` | `import geoia` desde cuaderno, tablero y pruebas con un solo `pip install` | modificar `sys.path` en cada cuaderno |
| C3 `presentaciones/index.html` y `construir.py` | índice (regla 38); incrustar y reducir imágenes mantiene un solo HTML de menos de 5 MB | incrustar a mano: el mapa de Snow pesa 19 MB |
| C4 `app/main.py` y `app/pages/inicio.py` | entrada única (regla 2.1) y portada pedida en la especificación | ninguna |
| C5 `datos/generados/` | caché de límites y delitos para cumplir SC-004 | regenerar en cada carga: lento |

## Pendientes para la implementación

- Descargar una vez las dos imágenes de Snow desde Wikimedia Commons y registrar su licencia en
  `fuentes_imagenes.md`.
- `.gitignore`:
  - agregar `datos/generados/`;
  - cambiar `!.env.example` por `!.env.ejemplo`.
