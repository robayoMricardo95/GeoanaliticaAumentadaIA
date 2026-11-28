# Contrato: tablero (Streamlit)

Se arranca con `streamlit run app/Inicio.py`.

## Portada (`app/Inicio.py`)

- Muestra el título "GeoIA con Python" y el propósito del curso en dos o tres frases ("un
  producto de datos que cualquiera pueda consultar con una pregunta en español").
- Muestra la lista de módulos disponibles, con un enlace a cada página.
- Muestra un aviso fijo: "Los datos marcados como *simulado* no son reales."
- Si no hay `.env`, no hay error; el chat llega en el módulo 04.

## Página "01 · Introducción" (`app/pages/01_introduccion.py`)

- **Controles**:
  - selector de provincia, con las 24 por nombre visible; por defecto, Pichincha;
  - opción "Colorear por: Tasa por 100 000 hab. / Número de delitos", por defecto Tasa;
  - casilla "Mostrar delitos simulados", activada por defecto.
- **Mapa interactivo**:
  - cantones coloreados según la opción;
  - delitos agrupados (ventana al hacer clic: categoría, tipo, fecha y "simulado");
  - atribución de OpenStreetMap.
- **Panel lateral**:
  - "¿Qué sistema de coordenadas usa este mapa?" (EPSG:4326, geográfico, grados; "se guarda en
    grados, se mide en metros");
  - el área de la provincia en km², calculada en EPSG:32717;
  - las 5 parroquias con mayor tasa;
  - la tabla de frecuencias por categoría.
- **Recuadro "¿Conteo o tasa?"**: el gancho del guion ("una familia de diez come más arroz…").
- **Reglas**: solo llama a funciones de `geoia.introduccion` (regla 5). El mapa aparece en menos
  de 5 s (SC-004).

## Prueba de humo (`tests/test_tablero.py`)

Con `AppTest.from_file`, se comprueba que:
- la portada se ejecuta sin excepciones;
- la página se ejecuta sin excepciones con "Pichincha", con "Galápagos" y con ambas opciones de
  color;
- `geoia.tools.HERRAMIENTAS` tiene las 5 herramientas (regla 34 / FR-034).
