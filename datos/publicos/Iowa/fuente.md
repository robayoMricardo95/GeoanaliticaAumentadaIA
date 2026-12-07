# Ventas de licor por tienda · Iowa (EE. UU.)

- **Preparado**: 2026-12-07, con `scripts/descargar_iowa.py --anio 2025`.
- **Fuente**: Iowa Department of Revenue, Alcoholic Beverages Division, "Iowa Liquor Sales, 2025" ([Iowa Data Hub](https://data.iowa.gov/catalog/dataset/1262)). Licencia Creative Commons Atribución 4.0 (CC BY 4.0).
- **Qué es**: compras de licor de las tiendas con licencia al estado (el mayorista), sumadas por tienda en el año: 2243 tiendas, 520 698 319 dólares, a partir de 3044689 líneas de factura.
- **Ubicación**: dirección geocodificada con Nominatim (© colaboradores de OpenStreetMap, ODbL); si no se encuentra, el centro del código postal. Conteo: {'direccion': 1961, 'codigo_postal': 281, 'sin_ubicar': 1}.
- **Población por condado**: U.S. Census Bureau, estimaciones 2024 ([co-est2024-alldata.csv](https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv)), dominio público.
- **Privacidad**: no hay datos de personas; son establecimientos con licencia (constitución v4.6.0, regla 8). Rotular "real".
- **Volver a generar u otro año**: `python scripts/descargar_iowa.py --help`.
