# Investigación (Fase 0): Módulo 02 · Datos y operaciones espaciales

Fecha: 2026-11-29. Pruebas hechas en Windows 11 con Python 3.14.7, en el entorno del curso y con
los datos reales de `datos/publicos/`.

## R1. Cómo leer las bases del curso anterior

- **Decisión**:
  - **Archivos `.RData`**: con **rdata 1.1.0** (Python puro), usando
    `convert(..., default_encoding="latin1", force_default_encoding=True)`. Los archivos marcan
    sus textos como UTF-8, pero en realidad están en Latin-1 ("98 y m\xe1s").
  - **Excel**: con **openpyxl 3.1.5**.
  - **Fijación**: ambas versiones se fijan en `requirements.txt`. rdata trae xarray como
    dependencia.
- **Tiempos**:

  | Archivo | Tiempo de lectura |
  |---|---|
  | `Data_Sociodemografica.RData` (110 283 filas) | ≈ 10 s |
  | `Delitos ECU.xlsx` (140 479 filas) | ≈ 5 s |
  | `Base_Delitos.RData` | < 1 s |
- **Alternativas rechazadas**:
  - pyreadr: falla con esta codificación;
  - usar el CSV de la encuesta: no trae `IdCanton`, y los scripts usan el `.RData`.

## R2. Pertenencia declarada y agregación estadística (espíritu de los scripts 2.1 y 2.2)

- **Cómo trabajan los scripts**:
  - cada delito trae su **pertenencia declarada**: provincia, cantón, parroquia y subcircuito;
  - los conteos se hacen **estadísticamente** por esa pertenencia (`group_by(Provincia)`,
    `group_by(subcircuito)`) y luego se unen a la capa de polígonos (provincias, parroquias o
    subcircuitos) para el mapa;
  - **no se agrega espacialmente**;
  - las coordenadas sirven para los mapas de puntos (Iñaquito) y para validar la pertenencia, que
    se enseña en el módulo 03.
- **Decisión (autor, 2026-11-29)**: el módulo 02 hace lo mismo, **siempre con códigos**.
  1. **Homologación de pertenencia**: `Delitos ECU` no trae códigos, así que una sola vez se
     asigna a cada delito el código de su pertenencia declarada, usando la propia tabla de las
     capas:
     - de la capa de **parroquias** salen provincia (2), cantón (4) y parroquia (6), por su
       jerarquía;
     - de la de **subcircuitos** sale `COD_SUBCIR`, buscando el nombre dentro de su provincia.

     Antes se reparan las tildes mal codificadas (`texto.encode("cp1252").decode("utf-8")`) y se
     normalizan los nombres.
  2. **Conteo estadístico**: los incidentes se agrupan por código de provincia, cantón, parroquia o
     subcircuito.
  3. **Unión con el shapefile por código**: el conteo se une a la capa correspondiente con la
     tabla espacial a la izquierda. La tasa por 100 000 se calcula por provincia con la población
     del INEC 2017.
- **Resultados medidos** (antes de reparar las tildes en cp1252):

  | Nivel | Sin código |
  |---|---|
  | Provincia | 0 % |
  | Cantón | 0,47 % |
  | Parroquia | 0,77 % |
  | Subcircuito | 26 %; el 23,3 % viene como "S/D" (sin dato) en la base y el resto son nombres que no aparecen en la capa |

  Después de reparar las tildes se espera menos del 0,3 % sin código en cantón y parroquia. La
  Concordia queda sin código, porque en la capa INEC 2012 no es cantón. Lo que no cruza se
  informa en el reporte y queda fuera del mapa, pero se cuenta en el total.
- **Unión espacial**: se enseña con el ejemplo del blog (polígono y cuatro puntos) y se usa en las
  **zonas de influencia** (incidentes a menos de 300 m de un colegio). **No** se usa para los
  conteos por zona.
- **Notas del expositor**: el script 2.2 unía por nombre ("Provincia" con `DPA_DESPRO`); aquí la
  homologación se hace una vez y todas las uniones son por código.

## R3. Reparar las coordenadas (caja negra; se explica en el módulo 03)

> La provincia declarada sale de la homologación de pertenencia de R2.

- **Hallazgo**: casi todas las longitudes y muchas latitudes perdieron el punto decimal; por
  ejemplo, `-7.854937e+13` debería ser `-78.54937`.
- **Algoritmo**: es la regla del script 2.1, sin bucles por provincia.
  1. Para cada coordenada se generan candidatos `valor / 10^k`, con k de 0 a 19, que caigan en el
     rectángulo del Ecuador.
  2. La longitud toma su primer candidato válido.
  3. Para la latitud se prueban los candidatos en orden y se elige el primero cuyo punto cae
     **dentro de la provincia declarada**.
  4. Si ninguno cae, el incidente queda como "sin reparar".
- **Resultado medido**: el **99,65 %** queda reparado dentro de su provincia, en unos 9 s.
- **Dónde se guarda**: la versión reparada va en `datos/generados/incidentes_reparados.gpkg`
  (caché). La base original no se toca.
- **Alternativa rechazada**: dividir siempre por la misma potencia de 10. Es ambiguo: una
  latitud de Quito (`-0.219`) y una de Guayaquil (`-2.19`) pueden quedar escritas igual.

## R4. Población y tasas

- **Decisión**: la población por provincia es `base_final_urbana["2017"] +
  base_final_rural["2017"]` de `Base_Delitos.RData`, por `cod_provincias` (2 dígitos, texto).
  Da **16 706 657** habitantes en 23 provincias; Galápagos (20) y la zona 90 quedan sin
  población.
- Las tasas se calculan **por provincia** con `geoia.introduccion.calcular_tasa`, que se
  reutiliza sin renombrar (regla 29). Para cantón, parroquia y subcircuito se muestran solo
  conteos.
- Los indicadores de `Base_Delitos` (pobreza, desempleo, Gini, porcentaje de 12 a 26 años,
  conteos por tipo de delito) se unen a las provincias para los mapas, rotulados según su origen.

## R5. Encuesta del INEC por cantón

- **Decisión**: se replica el script 2.1.
  - **Edades**: se quitan "98 y más" (42) y "No informa" (3) y se filtran las de 12 a 26 años
    (30 723 personas).
  - **Educación**: se agrupa en primaria, secundaria y universitaria.
  - **Conteos**: por cantón (`IdCanton`, 4 dígitos como texto) y por género.
  - **Cobertura**: 207 cantones; solo `2302` (La Concordia) no cruza con la capa del INEC.
- **Corrección al script**: el script mapeaba conteos con escala logarítmica. Aquí se muestra
  además el **porcentaje** de cada nivel en el cantón, porque los conteos dependen de cuántas
  personas se encuestaron. Nunca se muestran registros individuales (regla 8).

## R6. OpenStreetMap (descarga única)

- **Decisión**: el autor ejecuta una sola vez `scripts/descargar_osm.py`, que guarda en
  `datos/publicos/OSM/` lo que descarga osmnx 2.1.1 para el polígono de la parroquia urbana
  Quito (170150):

  | Archivo | Contenido | Tamaño |
  |---|---|---|
  | `colegios.gpkg` | `amenity=school` (540) | pequeño |
  | `hospitales.gpkg` | `amenity=hospital/clinic` (457) | pequeño |
  | `upc.gpkg` | `amenity=police` (195) | pequeño |
  | `vias.gpkg` | `network_type="drive"` (76 126 tramos) | 17 MB |

  Los polígonos de lugares se pasan a su punto representativo. También se guarda
  `fuente.md`, con "© colaboradores de OpenStreetMap", la licencia ODbL y la fecha de descarga.
- **Medición**: la descarga tarda ≈ 7 minutos. Por eso no se hace en clase.
- **Publicación**: estos archivos **sí** se suben al repositorio (≈ 18 MB). Son públicos.

## R7. Unión espacial (solo para enseñar y para zonas de influencia)

- **Decisión**: `gpd.sjoin(..., predicate="within")`, verificando que cada incidente aparezca una
  sola vez. Se usa en el ejemplo de clase y en las zonas de influencia, **no** para los conteos por
  zona (R2). El vecino más cercano y la distancia se calculan en EPSG:32717
  (`sjoin_nearest`, con `distance_col`).

## R8. Zonas de influencia y conteo sin dobles

- **Decisión**: el buffer se hace en EPSG:32717 y se entrega en EPSG:4326. Para contar los
  incidentes "a menos de X m de un colegio", se unen todos los buffers en una sola geometría y se
  cuentan los incidentes dentro de ella. Así un incidente cerca de dos colegios cuenta una vez.
  También se ofrece el conteo por colegio, que sí puede repetir.

## R9. Mapas

- **Coroplético**: `GeoDataFrame.explore(column=..., scheme="quantiles" | "equalinterval" |
  "naturalbreaks", k=5)`, con mapclassify 2.11.0. El nombre del corte va en la leyenda.
- **Grupos y calor**: `folium.plugins.FastMarkerCluster` y `HeatMap`, con los datos en [latitud,
  longitud]; una prueba verifica que el calor cae sobre el Ecuador.
- **Puntos**: `CircleMarker` sin desplazamiento. Con más de 5 000 puntos se muestra una muestra
  fija (semilla) y se avisa ("se muestran 5 000 de N").
- **Capas y etiquetas**: un `LayerControl` permite prender y apagar capas. Las etiquetas van en
  `representative_point()`.
- **Mapa base**: OpenStreetMap, sin clave (no se usa Stamen; CartoDB Positron ahora pide clave en folium).

## R10. Pruebas sin `Data Points`

- **Decisión**:
  - las pruebas que necesitan `Data Points` llevan una marca y se **omiten con un mensaje claro**
    ("descargue Data Points desde el enlace de datos/LEEME.md") si la carpeta no está;
  - la lógica (reparación, uniones, disolución, buffers, relaciones) también se prueba con
    **datos pequeños de prueba**, así que siempre se ejecuta;
  - en el equipo del autor, con `Data Points`, todas corren.
- `python -m geoia.verificar` agrega una prueba que dice si `Data Points` está en su lugar.

## R11. Página del tablero y herramientas

- **Página**: `app/pages/02_operaciones.py`, en la sección "Análisis" de `app/main.py`.
- **Herramientas nuevas** (nombres del pensum), todas de solo lectura:
  - `contar_por_zona`;
  - `calcular_tasa` (ranking de provincias por tasa);
  - `zona_de_influencia` (incidentes a menos de X m de colegios, hospitales o UPC en Quito);
  - `mostrar_mapa_incidentes` (`content_and_artifact`).
- La herramienta `calcular_tasa` tiene el mismo nombre que la función de `geoia.introduccion`,
  pero es otro objeto, del módulo `geoia.tools`; no hay choque.
