# Investigación (Fase 0): Módulo 08 · Geoestadística

Fecha: 2026-12-06. Medido en Windows 11 con Python 3.14.7, scikit-gstat 1.0.27, pykrige 1.7.3 y
scikit-learn 1.9.1, con los datos reales descargados. Los scripts de medición quedaron en una
carpeta temporal; las cifras están aquí.

## R1. Estaciones del INAMHI (✔ viable)

- **Fuente**: portal de datos abiertos del Ecuador, Instituto Nacional de Meteorología e
  Hidrología (licencia CC-BY):
  - [Precipitación Total Mensual](https://www.datosabiertos.gob.ec/dataset/precipitacion-total-mensual);
  - [Temperatura Media Mensual](https://www.datosabiertos.gob.ec/dataset/temperatura-media-mensual).
  - Se consultan con la API CKAN (`package_show`), como el ECU 911 del módulo 07.
- **Formato**: CSV con separador `;`, decimal `,` y codificación latin-1. Columnas: `Estacion`,
  `NombreEstacion`, `longitud2`, `latitud2`, `altitud`, `anio` y `ene` a `dic`. Hay una fila por
  estación y año, de 1960 a 2019. La última actualización del portal es de 2021.
- **Normal 1981–2010**: promedio de los años con los 12 meses completos; solo estaciones con al
  menos 10 de esos años.

| Variable | Estaciones | Con ≥ 10 años | Ecuador continental | Rango de la normal |
|---|---|---|---|---|
| Lluvia (total anual) | 947 | 323 | **313** (1 par repetido → 312) | 172 a 4 982 mm, mediana 1 099 |
| Temperatura (media anual) | 360 | 81 | **73** | 8,4 a 26,4 °C |

- **Filtro continental**: se cruzan los puntos con las provincias del INEC sin Galápagos (código
  20). Esto quita Galápagos y las coordenadas inválidas (hay longitudes en 0).
- **Tiempo**: lectura y normal en 0,3 s; la descarga de los dos CSV tarda segundos.
- **Decisión**: `scripts/descargar_inamhi.py` baja el CSV a una carpeta temporal y guarda solo la
  normal por estación (unos 25 KB), con `fuente.md`. Se versiona.

## R2. Tendencia: temperatura y altura (✔)

- Pendiente **-4,45 °C por cada 1 000 m**, con correlación **r = -0,984**. La tendencia es
  casi perfecta y sirve de ejemplo de libro para 8.1.
- La lluvia frente a la longitud muestra la Costa seca del sur (Manta, unos 460 mm), la Sierra
  intermedia y la Amazonía húmeda (Puyo, unos 4 600 mm).

## R3. Variograma de la lluvia (✔)

`skgstat.Variogram` con 15 clases, distancia máxima igual a la mediana de las distancias, en
EPSG:32717 y con pepita:

| Modelo | Rango | Meseta parcial | Pepita | Error de ajuste | Tiempo |
|---|---|---|---|---|---|
| Esférico | **140 km** | 796 347 mm² | 0 | **66 778** | 0,4 s |
| Exponencial | 193 km | 850 879 mm² | 0 | 93 910 | 0,1 s |
| Gaussiano | 137 km | 702 317 mm² | 97 442 mm² | 68 388 | 0,2 s |

- **Decisión**: el modelo por defecto es el **esférico** (el de menor error, y el mismo del
  script de R, `vgm(1, "Sph", 700, 1)`).
- **Lectura para la clase**: dos estaciones a más de unos 140 km ya no se parecen más que dos al
  azar. La pepita es casi cero porque las estaciones están separadas por kilómetros: no hay
  pares lo bastante cerca para ver el error de medición.
- **Nombres**: `skgstat` devuelve `[rango, meseta parcial, pepita]`. La meseta total (la suma) se
  calcula y se dice, como pide el insumo.

## R4. Kriging ordinario y validación cruzada (✔)

- `pykrige.OrdinaryKriging` con los parámetros del variograma de R3 (meseta total, rango y
  pepita), ejecutado en modo `"points"`, sin raster.
- **Malla**: Ecuador continental cada **10 km**, con **2 494 puntos**; el kriging tarda **0,1 s**.
  Con 15 km quedan 1 106 puntos. Se elige 10 km.
- **Incertidumbre**: desviación media de 204 mm a menos de 5 km de una estación y de **840 mm** a
  más de 40 km. Se cumple SC-005.
- **Validación cruzada dejando una estación fuera** (312 estaciones, 4,1 s):

| Método | Error medio absoluto |
|---|---|
| Kriging ordinario | **338 mm** |
| Estación más cercana | 390 mm |
| Promedio nacional (referencia) | 617 mm |

- **Decisión**: se compara con la estación más cercana, el método ingenuo, y no con el
  promedio. Se cumple SC-003 para la primera comparación.

## R5. El modelo global: ERA5 no es viable, NASA POWER sí (cambio sobre el spec)

- **ERA5 por Open-Meteo**: 30 años de lluvia diaria cuentan como cientos de consultas por
  punto. Con 313 estaciones se supera la cuota diaria y horaria del servicio: el 6 dic devolvió
  429, "Hourly API request limit exceeded". Un participante que corra el script en clase
  tendría el mismo problema. ERA5-Land, además, no devuelve datos para Ecuador.
- **NASA POWER** ([API de climatología](https://power.larc.nasa.gov/docs/services/api/temporal/climatology/),
  sin clave, datos abiertos de la NASA):
  - entrega la **climatología 1981–2010 exacta** en una sola consulta por punto;
  - usa el parámetro `PRECTOTCORR` (lluvia corregida, en mm/día), que viene del reanálisis
    MERRA-2 (unos 50 km);
  - 313 estaciones en **173 s**.

| Estación | INAMHI | NASA POWER | ERA5 (1991–2010, R5 del spec) |
|---|---|---|---|
| Izobamba | 1 486 | 1 282 | 2 795 |
| Puyo | 4 593 | 1 790 | 1 937 |
| Guayaquil aeropuerto | 1 315 | 993 | 2 351 |
| Esmeraldas-Tachina | 789 | 1 633 | 2 259 |
| Cuenca aeropuerto | 852 | 953 | 1 435 |

- **Error medio absoluto** sobre las 312 estaciones: **NASA POWER 580 mm** frente a **kriging
  338 mm**. El mensaje se mantiene: el modelo global no reemplaza a la estación (subestima la
  Amazonía por más de la mitad).
- **Decisión (aprobada por el autor el 6 dic)**: el apartado real usa **NASA POWER** en todas las
  estaciones (`scripts/descargar_nasa_power.py`). Los cinco valores de ERA5 medidos el 6 dic se
  citan en la presentación como "otro modelo global, el mismo problema".
- **Google**: la Weather API de Maps Platform no tiene climatología (pronóstico y 24 h de
  historia); la Elevation API no permite guardar resultados (regla 8.2); Earth Engine tiene CHIRPS
  y ERA5-Land, pero exige cuenta, proyecto de Cloud y una librería nueva. No hace falta: CHIRPS se
  obtiene sin clave por ClimateSERV (R11).

## R6. Altura de la malla (✔, con servicio de respaldo)

- **Open-Meteo Elevation** (Copernicus 90 m): funciona, pero comparte la cuota con el archivo
  histórico y quedó bloqueado una hora tras las pruebas de ERA5.
- **OpenTopoData** (`api.opentopodata.org/v1/srtm90m`, SRTM 90 m, sin clave): acepta 100 puntos
  por consulta, una consulta por segundo y 1 000 por día. La malla de 2 494 puntos tardó **38 s**.
  Alturas de -1 a 4 990 m. Inguincho da 3 275 m, frente a 3 140 m declarados.
- **Decisión**: `scripts/descargar_elevacion.py --servicio opentopodata` por defecto, con
  `open-meteo` como alternativa. Se guarda como CSV de puntos (regla 10: no se baja ni se guarda
  ningún raster).

## R7. Regresión kriging de la temperatura (✔, con hallazgo)

Validación cruzada dejando una estación fuera, sobre 73 estaciones (8,4 s en total):

| Método | Error medio absoluto |
|---|---|
| Kriging ordinario | 1,95 °C |
| Regresión: random forest con la altura | 0,80 °C |
| **Regresión kriging (random forest + kriging de residuos)** | **0,70 °C** |
| Regresión lineal con la altura | 0,77 °C |
| Regresión lineal + kriging de residuos | **0,54 °C** |

- Se cumple SC-004: la regresión kriging gana al kriging solo y a la regresión sola.
- **Hallazgo 1**: con una sola variable y una relación física casi lineal, **la recta gana al
  random forest**. El bosque brilla con muchas variables, que es lo que viene en el módulo 09.
- **Hallazgo 2**: el random forest **no extrapola**. En el punto más alto de la malla (prototipo:
  4 990 m → bosque 8,6 °C, recta unos 4 °C; malla definitiva alineada: 4 672 m → bosque 10,4 °C,
  recta 5,2 °C; la estación más alta está a 3 510 m). Es el puente perfecto al módulo 09.
- **Decisión**: `regresion_kriging(regresor="bosque" | "recta")`, con el bosque por defecto
  porque lo pide el insumo. La tabla compara los cinco métodos. La malla tarda 0,5 s.

## R8. Cuándo no usar kriging (✔)

| Sí se krigea (campo continuo) | No se krigea (eventos o lugares) |
|---|---|
| Lluvia, temperatura | Delitos (patrón de puntos: densidad, HDBSCAN) |
| Altura del terreno | Ventas por tienda (atributo de un lugar: machine learning, módulo 09) |
| Contaminación del aire | Emergencias del ECU 911 (conteos por zona: Moran, módulo 07) |

## R9. Correcciones al script de R

El script de R está en `referencias/r/6_7_8_9_10_analitica/`. Se verifican al construir el
cuaderno, contra el texto del script:
1. El comentario de la pepita describe lo que pasa **después del rango**.
2. `log(lead) ~ x + y` es **kriging universal**, no ordinario.
3. `dist` en *meuse* es la distancia al río.
4. La validación cruzada quedó pendiente; aquí se hace.

## R10. Constitución

- La regla 8 permite datos abiertos oficiales **del Ecuador**. INAMHI entra en ella.
- **NASA POWER, CHIRPS y SRTM no son de una entidad del Ecuador.** Son datos abiertos
  internacionales, sin datos de personas, que se guardan como tablas de puntos.
- **Decisión (aprobada por el autor el 6 dic)**: enmienda **v4.5.0** de la regla 8. Permite datos
  abiertos internacionales de clima y relieve (NASA POWER, CHIRPS, SRTM u otros sin clave)
  consultados en puntos, con un script reutilizable y su `fuente.md`, rotulados "real" o
  "modelo" con su fuente. La regla 10 no cambia: nunca se baja ni se guarda un raster.

## R11. CHIRPS por ClimateSERV (✔, lento)

- **Fuente**: CHIRPS 2.0 (Climate Hazards Center, UC Santa Bárbara; dominio público), lluvia diaria
  desde 1981 en celdas de 0,05° (unos 5 km). Se consulta con la
  [API de ClimateSERV](https://climateserv.servirglobal.net/) (NASA SERVIR), sin clave:
  `submitDataRequest` (`datatype=0`, `operationtype=5` promedio, `intervaltype=0` diario, un
  polígono de 0,05° alrededor del punto), luego `getDataRequestProgress` y `getDataFromRequest`.
- **Límite**: las consultas de 30 años, mensuales o anuales devuelven error (progreso -1). Las de
  10 años funcionan, en unos 30 s cada una. Por eso hay 3 tramos por estación.
- **Tiempo**: las 41 estaciones de Quito, con 4 consultas simultáneas, tardaron **21 min**, sin
  reintentos. Es para el autor una vez, no para la clase.
- **Decisión**: `scripts/descargar_chirps.py` con `--zona` (código DPA del cantón, por defecto
  1701), `--margen-km` (15), `--desde`, `--hasta` y `--simultaneas` (4).

## R12. Zoom a Quito (✔, con hallazgo honesto)

- **Estaciones**: el DMQ (cantón 1701) más 15 km alrededor tiene **41** estaciones de lluvia con
  la normal (20 dentro del DMQ). Hay solo 4 a 9 de temperatura, que no alcanzan para un
  variograma: la regresión kriging se queda en el país.
- **Lluvia**: de 343 mm (El Quinche) a 3 656 mm (Chiriboga). No se correlaciona con la latitud
  (r = 0,0) ni con la altura (r = -0,19): manda la ladera (el valle interandino seco frente a la
  vertiente occidental húmeda).
- **Variograma**: el rango queda pegado en el límite de ajuste (38,6 km) con los tres modelos, es
  decir, no se aplana dentro de la zona. El gaussiano es el de menor error.
- **Validación cruzada dejando una estación fuera**:

| Método | Error medio absoluto |
|---|---|
| **Estación más cercana** | **242 mm** |
| Kriging ordinario | 280 mm |
| Kriging con CHIRPS como apoyo (recta + kriging de residuos) | 295 mm |
| CHIRPS solo | 391 mm (r = 0,62 con lo medido) |
| Promedio de la zona | 491 mm |

- **CHIRPS en Quito**: sobreestima el norte seco (El Quinche 343 frente a 920; Calderón 551
  frente a 969), subestima la ladera occidental (Chiriboga 3 656 frente a 1 784; Nanegalito
  2 498 frente a 1 312) y acierta en el centro (Papallacta 1 256 frente a 1 268).
- **Decisión**: el zoom se presenta como **lección de límites**. Las funciones aceptan
  `zona="quito"` y avisan cuando hay menos de 50 estaciones. El taller pide al participante
  decidir con la tabla qué método usaría en Quito.
