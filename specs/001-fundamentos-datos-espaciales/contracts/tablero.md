# Contrato: tablero (Streamlit)

Se arranca con `streamlit run app/main.py`.

## Entrada única (`app/main.py`)

- Arma el menú con `st.Page` y `st.navigation` (constitución v4.0.0, regla 2.1), con las
  secciones Datos, Tablero, Asistente y Análisis; una sección sin páginas no se muestra.
- La página del módulo 01 va en la sección **Datos**.

## Portada (`app/pages/inicio.py`)

- Muestra el título "GeoIA con Python" y el propósito del curso en dos o tres frases ("un
  producto de datos que cualquiera pueda consultar con una pregunta en español").
- Muestra la lista de módulos disponibles, con un enlace a cada página.
- Muestra un aviso fijo: "Los datos marcados como *simulado* no son reales."
- Si no hay `.env`, no hay error; el chat llega en el módulo 04.

## Página "01 · Introducción" (`app/pages/01_introduccion.py`, sección Datos)

Lectura y chequeo de capas (alcance ajustado el 2026-11-28).

- **Controles**:
  - selector de provincia, con las 24; por defecto, Pichincha;
  - opción "Dibujar": Cantones o Parroquias.
- **Mapa**: interactivo, con `gi.mapa_limites_provincia`, y atribución de OpenStreetMap.
- **Panel lateral**:
  - explicación del sistema de coordenadas;
  - área de la provincia en km² (EPSG:32717);
  - chequeo de la capa con `gi.chequear_capa` (mensaje "lista para usarse" o lista de problemas);
  - tabla de parroquias por cantón.
- **Recuadro**: "¿Por qué se lee el código como texto?".
- **Reglas**: solo usa funciones de `geoia.introduccion` (regla 5), con `st.cache_data`.

## Prueba de humo (`tests/test_tablero.py`)

Con `AppTest.from_file`, se comprueba que:
- la portada se ejecuta sin excepciones;
- la página se ejecuta sin excepciones con "Pichincha", con "Galápagos" y con ambos niveles;
- `geoia.tools.HERRAMIENTAS` tiene las 4 herramientas (regla 34 / FR-034).
