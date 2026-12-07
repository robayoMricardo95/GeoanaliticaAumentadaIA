# Altura del terreno en puntos

## malla_ecuador_10km.csv

- **Preparado**: 2026-12-06, con `scripts/descargar_elevacion.py` (servicio `opentopodata`).
- **Fuente**: [OpenTopoData, SRTM de 90 m (NASA, dominio público)](https://www.opentopodata.org/datasets/srtm/); consultado sin clave.
- **Puntos**: 2483: una malla regular cada 10 km (EPSG:32717) dentro de Ecuador continental (provincias del INEC sin Galápagos).
- **Altura**: de -1 a 4672 m; los puntos sin dato (mar) quedan en 0 m.
- **Sin raster**: solo se guardan puntos con su altura (regla 10 del curso).
- **Volver a generar u otra zona**: `python scripts/descargar_elevacion.py --help`.
