# NASA POWER en puntos

## lluvia_estaciones_1981_2010.csv

- **Preparado**: 2026-12-06, con `scripts/descargar_nasa_power.py --parametro PRECTOTCORR --desde 1981 --hasta 2010` sobre `normal_lluvia_1981_2010.csv`.
- **Fuente**: NASA POWER, NASA Langley Research Center ([API de climatología](https://power.larc.nasa.gov/docs/services/api/temporal/climatology/)); datos abiertos, sin clave.
- **Variable**: `PRECTOTCORR`, valor anual de la climatología 1981–2010, en mm/año (mm/día × 365,25).
- **Puntos**: 312.
- **Qué es**: un **modelo** (reanálisis MERRA-2, celdas de unos 50 km), no una medición. Rotular "modelo".
- **Volver a generar u otros puntos**: `python scripts/descargar_nasa_power.py --help`.
