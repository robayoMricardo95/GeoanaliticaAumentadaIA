# Estaciones del INAMHI · normales climatológicas

## normal_lluvia_1981_2010.csv

- **Preparado**: 2026-12-06, con `scripts/descargar_inamhi.py --variable lluvia --desde 1981 --hasta 2010 --minimo-anios 10`.
- **Fuente**: INAMHI, [precipitacion-total-mensual](https://www.datosabiertos.gob.ec/dataset/precipitacion-total-mensual), portal de datos abiertos del Ecuador. Licencia Creative Commons Atribución (CC-BY).
- **Variable**: normal 1981–2010 en mm al año (total anual medio): promedio de los años con los 12 meses completos; solo estaciones con al menos 10 de esos años.
- **Estaciones**: 312 en Ecuador continental (de 947 publicadas; 624 con pocos años, 10 fuera del continente o con coordenadas inválidas, 1 repetidas en el mismo punto).
- **Rango**: 172.4 a 4982.4; mediana 1098.8.
- **Cuidado**: el portal publica datos hasta 2019 y no se actualiza desde 2021; es una normal climatológica, no el clima de hoy.

## normal_temperatura_1981_2010.csv

- **Preparado**: 2026-12-06, con `scripts/descargar_inamhi.py --variable temperatura --desde 1981 --hasta 2010 --minimo-anios 10`.
- **Fuente**: INAMHI, [temperatura-media-mensual](https://www.datosabiertos.gob.ec/dataset/temperatura-media-mensual), portal de datos abiertos del Ecuador. Licencia Creative Commons Atribución (CC-BY).
- **Variable**: normal 1981–2010 en °C (media anual): promedio de los años con los 12 meses completos; solo estaciones con al menos 10 de esos años.
- **Estaciones**: 73 en Ecuador continental (de 360 publicadas; 279 con pocos años, 8 fuera del continente o con coordenadas inválidas, 0 repetidas en el mismo punto).
- **Rango**: 8.4 a 26.4; mediana 20.8.
- **Cuidado**: el portal publica datos hasta 2019 y no se actualiza desde 2021; es una normal climatológica, no el clima de hoy.
