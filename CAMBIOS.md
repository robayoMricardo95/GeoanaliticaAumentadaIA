# Registro de cambios

Formato: **fecha · módulo · qué cambió · por qué** (constitución, regla 28).

## 2026-11-26 · Módulo 01 · Creación

- **Qué cambió**: se crea el módulo 01 "Introducción a la geoanalítica con Python" y la base común del curso (`requirements.txt`, `pyproject.toml`, `python -m geoia.verificar`, portada del tablero, índice de presentaciones).
- **Por qué**: primer módulo del curso.
- **Piezas**:
  - `notebooks/01_introduccion.ipynb`;
  - `geoia/introduccion.py`;
  - `app/pages/01_introduccion.py` y la portada `app/Inicio.py`;
  - `geoia/tools.py` con 5 herramientas: `listar_provincias`, `mostrar_mapa_provincia`,
    `describir_capa`, `tabla_frecuencias` y `zonas_con_mayor_tasa`;
  - `presentaciones/01_introduccion/index.html`;
  - el comando `python -m geoia.verificar`.
- **Librerías agregadas a la lista base** (regla 15):
  - `pyogrio`: lectura y escritura de shapefile y GeoPackage;
  - `mapclassify`: necesaria para `.explore()`;
  - `ipykernel`: ejecutar el cuaderno y nbmake.
- **Datos**:
  - límites del INEC 2012 leídos de la copia local, sin descargas;
  - Meuse desde scikit-gstat;
  - población, delitos, cafeterías, estaciones y patrones **simulados** con semilla fija;
  - las figuras de la tesis con datos reales de delitos se rehicieron con datos simulados.
- **Imágenes**: el retrato y el mapa del cólera de John Snow son de dominio público y vienen de
  Wikimedia Commons; están registrados en `referencias/r/1_Introduccion/fuentes_imagenes.md`
  (regla 31, constitución v2.2.0).
- **Corrección al guion**: con las coordenadas invertidas, Quito cae en la Antártida, no en el
  océano Índico.

## 2026-11-28 · Constitución · Enmienda a v3.0.0

- **Qué cambió**: se reescribió la regla 8.
  - Ahora permite OpenStreetMap para vías y lugares de interés, y capas públicas oficiales: límites y población del INEC y subcircuitos de policía.
  - Esas capas ya están descargadas en `datos/publicos/`, y el código las lee desde ahí.
  - Los cruces entre capas se hacen por el código DPA, leído como texto.
  - Ya no se pueden usar `datos/publicos/Data Points/` ni los distritos y circuitos de SEMPLADES; se agregaron a `.gitignore` para no publicarlos.
- **Por qué**: se precisan las fuentes públicas oficiales y se prohíben sin excepción los datos reales de personas o de empresas.
- **Efecto en módulos publicados**: ninguno. El módulo 01 no usa esos datos, su población es simulada y ya lee los códigos DPA como texto (regla 29).

## 2026-11-28 · Constitución · Enmienda a v4.0.0

- **Qué cambió**:
  - **Agente**:
    - usa solo Claude, con los modelos definidos en `.env` (regla 17);
    - se construye con `create_agent` y el patrón de subagentes (regla 18);
    - registra trazas en LangSmith y tiene un conjunto de evaluación (18.1);
    - sus herramientas devuelven un resumen y el resultado completo (19.1);
    - sus herramientas son de solo lectura (21.1);
    - cada módulo del 06 al 10 agrega una herramienta (22.1).
  - **Tablero**: entrada única `app/main.py` con `st.navigation` (2.1).
  - **Datos**: estructura de la carpeta de datos (8.1); `Data Points` no se sube (37).
  - **Librerías**: se agregan langsmith y mapclassify y se retira langchain-openai (14).
  - **Insumos**: nueva sección IX en `docs-MdRuta/`.
  - **Numeración**: las reglas siguen la numeración del autor; las antiguas reglas de imágenes y de material en R pasan a 25.1 y 39.1.
- **Por qué**: definir el stack del agente y del tablero antes de los módulos 04 y 05, y fijar dónde están los insumos.

## 2026-11-28 · Módulo 01 · Ajustes a la constitución v4.0.0

- **Qué cambió**:
  - **Tablero**:
    - nueva entrada única `app/main.py`, con `st.navigation` y la sección "Datos";
    - la portada pasa de `app/Inicio.py` a `app/pages/inicio.py`;
    - se arranca con `streamlit run app/main.py`.
  - **`.env.ejemplo`**: ahora tiene `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR`, `MODELO_ESPECIALISTA` y las variables de LangSmith; se quitan `PROVEEDOR_LLM` y `OPENAI_API_KEY`.
  - **`requirements.txt`**: se quita `langchain-openai` y se fija `langsmith==0.16.2`.
  - **Solo lectura**: nuevo `geoia.introduccion.solo_lectura()`; las 5 herramientas trabajan dentro de él y ya no crean copias de trabajo en `datos/generados` (regla 21.1).
  - **Pruebas**:
    - nuevo conjunto de evaluación en `tests/evaluacion_agente/` (regla 18.1);
    - nueva prueba de que las herramientas no escriben archivos;
    - la prueba de humo del tablero ahora parte de `app/main.py`.
  - **Insumos**: se movieron de `datos/MdRuta/` a `docs-MdRuta/` con los nombres de la regla 38.
- **Por qué**: cumplir la constitución v4.0.0. No se renombró ni se eliminó ninguna función, herramienta ni parámetro (regla 29). Las 96 pruebas y el cuaderno pasan (regla 30).

## 2026-11-28 · Módulo 01 · Cambio de alcance según el pensum vigente

- **Qué cambió**:
  - **Contenido trasladado al módulo 02**: las tasas por 100 000 habitantes, los tres tipos de datos espaciales y la población y los delitos simulados (antes US6 y US7). En el módulo 01 quedan solo como adelanto.
  - **Nuevas funciones**: `chequear_capa` y `mapa_limites_provincia` (lectura y chequeo de capas).
  - **Herramientas del agente**: quedan 4 (`listar_provincias`, `mostrar_mapa_provincia`, `describir_capa` con chequeo, `tabla_frecuencias`). `zonas_con_mayor_tasa` pasa al módulo 02, y `mostrar_mapa_provincia` ahora dibuja cantones o parroquias (parámetro `nivel`).
  - **Tablero**: la página 01 muestra la lectura y el chequeo de capas del INEC.
  - **Cuaderno y presentación**: se reemplazaron las secciones de delitos, tasas y tres tipos por "Chequear una capa" y "Adelanto del módulo 02". Se quitaron 7 figuras que ya no se usan.
  - **Pensum**: el stack dice pip y `requirements.txt` (decisión del autor).
- **Por qué**: el pensum vigente pone las tasas y los tres tipos en el módulo 02, y la lectura y chequeo de capas en el 01.
- **Compatibilidad (regla 29)**: el módulo 01 aún no se publicó (no tiene etiqueta `modulo-01`). Las funciones de tasas, delitos y tres tipos se conservan en `geoia/introduccion.py` con sus pruebas, para que el módulo 02 las retome.

## 2026-11-29 · Constitución · Enmienda a v4.1.0

- **Qué cambió**:
  - **Regla 8**: se permiten la encuesta sociodemográfica del INEC (solo agregada) y las bases del curso anterior que el autor modificó con un factor de simulación.
  - **Regla 8.1**: `Data Points` pasa de "solo referencia" a "datos del curso" y se distribuye por Google Drive, con el enlace en `datos/LEEME.md`.
  - **Regla 14**: se agregan rdata y openpyxl para leer las bases `.RData` y `.xlsx`.
  - **Regla 37**: queda referenciado el enlace de Drive.
- **Por qué**: el módulo 02 usa las mismas bases que los scripts del curso anterior. Son datos simulados por el autor, salvo la encuesta y la población, que son del INEC. Por su peso no se suben al repositorio.
