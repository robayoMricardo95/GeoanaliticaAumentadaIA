# Contrato: página del tablero "02 · Operaciones"

- **Archivo**: `app/pages/02_operaciones.py`, registrado en `app/main.py`, sección **Análisis**.
- **Controles**:
  - provincia (24), por defecto Pichincha;
  - tipo de delito ("Todos" + 15);
  - tipo de mapa: coroplético de tasas por provincia, puntos, grupos o calor;
  - corte del coroplético: cuantiles, intervalos iguales o cortes naturales.
- **Contenido**:
  - el mapa de `geoia.operaciones.mapa_incidentes`;
  - el ranking de provincias por tasa;
  - las 10 parroquias de la provincia con más incidentes;
  - la tabla de frecuencias por tipo de delito;
  - el rótulo "simulado" y la fuente de la población (INEC 2017).
- **Sin `Data Points`**: la página muestra un aviso con el enlace de `datos/LEEME.md` y no falla.
- **Caché**: las capas se leen con `st.cache_data`.
- **Velocidad**: cada cambio tarda menos de 5 s.
- **Prueba de humo**: `tests/test_tablero.py` navega a la página y prueba los cuatro tipos de
  mapa. Si falta `Data Points`, verifica que aparezca el aviso.
