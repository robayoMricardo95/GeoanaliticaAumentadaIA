# Contrato: página del tablero "03 · Tratamiento"

- **Archivo**: `app/pages/03_tratamiento.py`. Se registra en `app/main.py`, sección **Datos**,
  con el ícono 🧹.
- **Controles**:
  - provincia (24), por defecto Guayas;
  - institución ("Todas" + las instituciones de la provincia);
  - mes (enero a abril de 2020), por defecto abril.
- **Contenido**:
  - el mapa de `gt.mapa_semaforo`, con su leyenda de colores;
  - el resumen de `gt.resumen_semaforo`: métricas por color en número y porcentaje;
  - un expansor "¿Qué significa cada color?" con la tabla del semáforo;
  - un campo de texto "Escriba una dirección", que muestra:
    - la versión limpia (`gt.limpiar_direccion`);
    - las palabras útiles;
    - el par más parecido del catálogo del cantón elegido, con su similitud y decisión;
  - el rótulo "simulado (modificado por el autor)".
- **Sin `Data Points`**: muestra un aviso con el enlace de `datos/LEEME.md` y no falla. El campo
  de dirección sigue funcionando para limpiar, porque no necesita datos.
- **Caché**: los cajeros validados se leen con `st.cache_data`.
- **Velocidad**: un cambio de provincia tarda menos de 5 s (SC-008).
- **Prueba de humo** (`tests/test_tablero.py`):
  - navega a la página, cambia a Pichincha y escribe una dirección;
  - si falta `Data Points`, verifica el aviso.
