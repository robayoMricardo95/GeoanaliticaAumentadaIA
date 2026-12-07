# Lluvia satelital CHIRPS en estaciones del INAMHI

## lluvia_estaciones_1701_1981_2010.csv

- **Preparado**: 2026-12-06, con `scripts/descargar_chirps.py --zona 1701 --margen-km 15 --desde 1981 --hasta 2010`.
- **Fuente**: CHIRPS 2.0, Climate Hazards Center, Universidad de California en Santa Bárbara ([chc.ucsb.edu/data/chirps](https://www.chc.ucsb.edu/data/chirps)); dominio público. Consultado con la API de [ClimateSERV](https://climateserv.servirglobal.net/) (NASA SERVIR), sin clave.
- **Variable**: lluvia media anual 1981–2010 (mm/año): suma de la lluvia diaria promedio de la celda de 0,05° (unos 5 km) que rodea cada estación, dividida para el número de años.
- **Estaciones**: 41 de la normal del INAMHI dentro de la zona 1701 y 15 km alrededor.
- **Qué es**: una estimación satelital corregida con estaciones (rotular "satélite"), no una medición. Suaviza los microclimas de montaña.
- **Volver a generar u otra zona**: `python scripts/descargar_chirps.py --help` (lento: unos 30 s por tramo de 10 años y estación).
