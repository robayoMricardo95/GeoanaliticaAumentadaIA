# Fuente de las capas de OpenStreetMap

- **Datos**: © colaboradores de OpenStreetMap, licencia [ODbL](https://opendatacommons.org/licenses/odbl/).
- **Zona**: parroquia urbana Quito (INEC 170150).
- **Capas**: colegios (amenity=school), hospitales (amenity=hospital|clinic), upc (amenity=police) y vias (red para vehículos, osmnx network_type='drive').
- **Descarga**: 2026-11-29, con osmnx 2.1.1, mediante `scripts/descargar_osm.py`.
- **Comercios** (supermercados shop=supermarket, centros comerciales shop=mall y mercados amenity=marketplace): 2026-12-11, API Overpass, recortados a la parroquia urbana Quito; script `scripts/descargar_comercios.py`.
