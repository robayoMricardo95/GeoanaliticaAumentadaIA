# Investigación (Fase 0): Módulo 07 · Estadística espacial

Fecha: 2026-12-05. Medido en Windows 11 con Python 3.14.7, libpysal 4.15.1, esda 2.10.0 y
scikit-learn 1.9.1, sobre los datos del curso. Los scripts de medición quedaron en una carpeta
temporal; las cifras están aquí.

## R1. Población del Censo 2022 por parroquia (✔ viable)

- **Fuente**: la misma [base del Censo 2022 por sector, CSV](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECT_CSV.zip)
  del módulo 06 (página de origen: [Data – Censo Ecuador](https://www.censoecuador.gob.ec/data-censo-ecuador/);
  variables en la [guía de la base CPV 2022](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf)).
- **Método**: tabla Vivienda, suma de `TOTPER` por `I01 + I02 + I03` (provincia, cantón y
  parroquia, 6 dígitos). **4,6 s** para todo el país.
- **Resultado**: 1 042 parroquias, **16 938 986 personas** (total oficial del censo).
- **Unión con los límites del INEC 2012** (los del curso, 1 040 polígonos):
  - 11 parroquias del censo sin polígono, con **89 377 personas** (0,5 %). Son parroquias
    creadas después de 2012 (por ejemplo 230250, 130453, 130454);
  - 9 polígonos sin población (por ejemplo 080850 a 080853, 220254 y las zonas no delimitadas
    900151, 900351 y 900451).
  - Se informan como "sin unir"; no entran en la tasa.
- **Decisión**: ampliar `scripts/preparar_censo.py` con `--nivel parroquia` (por defecto sigue
  `sector`). Con `--nivel parroquia` no hacen falta polígonos (se usan los del curso) y
  `--codigo` es opcional: sin código, todo el país.
- **Producto**: `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv` (≈ 30 KB: código de 6
  dígitos como texto, población y origen) más `fuente_parroquias.md`. Se versiona.
- **Alternativa rechazada**: la población 2017 proyectada del curso anterior, porque solo existe
  por provincia.

## R2. La tasa por parroquia (✔)

- **Incidentes**: 140 479 simulados de 2014 (`go.cargar_incidentes()`), con código de parroquia.
  Se cuentan por **pertenencia** (el código de cada incidente), como en el módulo 02.
- **Zonas**: parroquias de Ecuador continental (sin Galápagos, código 20) con población > 0:
  **1 023 parroquias**, con 139 940 incidentes.
- **Tasa por 100 000 habitantes**: mediana 238, media 335, máximo 4 051.
- **Tasas inestables**: 128 parroquias tienen menos de 1 000 habitantes. Se dice en clase (un
  solo incidente mueve mucho la tasa). No se suaviza: queda como pregunta abierta en la
  presentación (suavizado empírico bayesiano, fuera de alcance).

## R3. Matriz de pesos (✔)

| Criterio | Tiempo | Vecinos (media) | Islas | % pesos no nulos |
|---|---|---|---|---|
| Reina estricta | 2,4 s | 5,6 | 4 | 0,55 |
| Torre estricta | 2,7 s | 5,6 | 4 | 0,54 |
| Reina con tolerancia de 10 m | 1,3 s | 5,7 | **2** | ≈ 0,56 |
| 5 vecinos más cercanos | < 0,1 s | 5,0 | 0 | 0,49 |
| Distancia 10 km | < 0,1 s | 2,4 | **381** | 0,23 |

- **Hallazgo**: con contigüidad estricta, **Cuenca urbana (010150)** y **Huaquillas (070750)**
  salen como islas por **rendijas** entre polígonos de los límites de 2012. Con una tolerancia
  de 10 m (`fuzzy_contiguity` con `buffer=10` en EPSG:32717) quedan solo las islas reales:
  **Jambelí (071252)** y **Puná (090157)**. Es un buen momento de clase: "el mapa tiene rendijas
  que no se ven".
- **Decisión**:
  - criterio `"reina"` = contigüidad con tolerancia de 10 m (parámetro `tolerancia_m`, 0 =
    estricta);
  - criterio `"torre"` = contigüidad estricta por lados (libpysal no ofrece torre con
    tolerancia; se dice);
  - `"knn"` con `k` (por defecto 5) y `"distancia"` con `metros` (por defecto 10 000);
  - **alfil** solo en la malla de ejemplo (reina menos torre).
- **Islas**: se informan por código y nombre y se **excluyen** de Moran, LISA y Getis-Ord (las
  pruebas no están definidas para zonas sin vecinos).
- **Distancia en metros**: corrige el script de R, donde `dnearneigh(..., 0.0007)` estaba en
  grados aunque el comentario decía km.
- **Torre y reina por fronteras**: corrige el script de R, que las armaba con KNN (k = 4 en una
  malla regular da la torre, pero no en un mapa real).

## R4. I de Moran global (✔)

- `esda.Moran(y, w, permutations=999)`, semilla fija del curso. Instantáneo.
- **Tasa de todos los incidentes, reina 10 m**: **I = 0,157**, E[I] = -0,001, **p = 0,001**.
- **Conteo** (en vez de tasa): **I = 0,008**, p = 0,092. Con conteos el patrón casi desaparece
  (y lo que queda refleja la población). Es el ejemplo de clase de "tasa, no conteo".
- **Robos a personas**: I = 0,244.
- **Una cola**: `p_sim` de esda compara con la cola del lado observado; para buscar
  agrupamiento se informa la cola superior (si I < E[I] se dice "no hay agrupamiento"). Corrige
  el comentario "dos colas" del script de R.
- **Interpretación en español**: plantilla según I y p: "positiva y significativa: las
  parroquias vecinas se parecen", "cercana a cero: no hay patrón", "negativa: tablero de
  ajedrez".

## R5. LISA, Getis-Ord y falsos descubrimientos (✔ con un ajuste)

- **Tiempos** (1 023 parroquias):
  - LISA con 999 permutaciones: 11,7 s la primera vez (compila numba);
  - LISA con **9 999** permutaciones: **12 s** en un solo hilo; en paralelo, 23 s (el arranque de
    procesos en Windows lo hace más lento, así que se usa un hilo);
  - Getis-Ord Gi* con 999: 22,8 s la primera vez.
- **Resultado (999, sin corrección, p < 0,05)**: 174 parroquias significativas: 67 Alto-Alto,
  28 Bajo-Alto, 68 Bajo-Bajo y 11 Alto-Bajo. Getis-Ord: 96 calientes y 75 frías.
- **Hallazgo**: con 999 permutaciones el p mínimo posible es 0,001, y el umbral de **tasa de
  falsos descubrimientos** (`esda.fdr`) para 1 023 pruebas sale 0,00005: **ninguna** zona
  sobrevive. No es que no haya patrón, sino que faltan permutaciones.
- **Decisión**: los indicadores locales usan **9 999 permutaciones** por defecto (mismo tiempo);
  así la corrección tiene sentido. Moran global sigue con 999. En clase se cuenta el hallazgo.
- **Colores fijos**: Alto-Alto rojo, Bajo-Bajo azul, Alto-Bajo rosado, Bajo-Alto celeste, no
  significativa gris (convención de GeoDa).

## R6. Dato real: densidad de población de Quito urbano (✔)

- `sectores_170150.gpkg` (módulo 06): densidad = población / área en km² (EPSG:32717).
- **Sectores (4 758), reina**: I = **0,557**. **Zonas censales (504)**, disolviendo sectores:
  I = **0,492**. Mismo fenómeno, otro número: la escala se elige y se dice.
- **Patrones simulados**: malla de 10 × 10 con semilla fija: agrupado (gradiente más ruido),
  ajedrez (alterna 1 y 0) y al azar. Dan I positivo, negativo y cercano a cero.

## R7. HDBSCAN en Quito urbano (✔)

- **Puntos**: incidentes con `codigo_parroquia == "170150"`: **29 454**. Se excluyen los de
  `estado_coordenadas == "sin reparar"` (3 en Quito; 492 en el país). Los incidentes no tienen
  puntos imputados al centroide (eso fue con los cajeros del módulo 03); se dice en clase y la
  función excluye igual cualquier estado distinto de "reparada"/"original".
- `sklearn.cluster.HDBSCAN` en EPSG:32717: **4 s** por corrida.

| Tamaño mínimo | Grupos | Ruido |
|---|---|---|
| 25 | 226 | 15 022 (51 %) |
| 50 | 86 | 17 553 (60 %) |
| 100 | 38 | 19 637 (67 %) |

- **Decisión**: por defecto `tamano_minimo=100` (grupos legibles en el mapa). Rango 2 a 500.
- **Dibujo**: cada grupo como envolvente convexa coloreada y el ruido en gris claro (solo una
  muestra de hasta 3 000 puntos, como en el módulo 02).

## R8. Agente

- **Especialista**: "estadistica_espacial" en `ESPECIALISTAS` (nombre de herramienta del
  coordinador, sin tildes), con 3 herramientas. `HERRAMIENTAS` pasa de 15 a 18;
  `HERRAMIENTAS_ESTADISTICA` lista las 3.
- `moran_global(tipo_delito=None, criterio="reina")`: texto con I, p y la frase.
- `zonas_calientes(tipo_delito=None, metodo="lisa"|"getis", criterio="reina")`: texto con el
  conteo por grupo y el mapa (artefacto).
- `clusters_puntos(tipo_delito=None, tamano_minimo=100)`: texto y mapa.
- **Tiempo en el chat**: las herramientas corren en modo solo lectura; los resultados quedan en
  la memoria del proceso (`functools.lru_cache`) para no repetir los 12 s.

## R10. Datos reales: emergencias del ECU 911 (✔, agregado el 5 dic)

- **Fuente**: [ECU911_Base de Emergencias](https://www.datosabiertos.gob.ec/dataset/base-de-emergencias),
  portal de datos abiertos del Ecuador; organización "Servicio Integrado de Seguridad ECU 911";
  licencia **CC-BY**. Archivos mensuales desde julio de 2021 (2021 a 2026), más un diccionario
  de datos. La [API del portal](https://www.datosabiertos.gob.ec/api/3/action/package_show?id=00c650e7-42a9-4f3c-9f29-45000091f8b3)
  lista los archivos, así que el script sirve para cualquier año.
- **Campos**: `Fecha`, `provincia`, `Canton`, `Cod_Parroquia` (DPA del INEC, 6 dígitos),
  `Parroquia`, `Servicio`, `Subtipo`. Sin datos de personas ni coordenadas.
- **2022**: 12 archivos (≈ 35 MB cada uno; septiembre rotulado XLSX pero es CSV), 140 s en total.
  **3 629 882 emergencias** con código válido; la prensa reportó 3 630 978 (diferencia de
  0,03 %). Producto: `datos/publicos/ECU911/emergencias_2022_parroquias.csv` (88 914 filas,
  4,9 MB).
- **Servicios**: Seguridad Ciudadana (≈ 70 %), Gestión Sanitaria, Tránsito y Movilidad, Servicios
  Municipales, Gestión de Siniestros, Servicio Militar y Gestión de Riesgos; unos 200 subtipos.
- **Resultados (tasa por 1 000 hab., reina 10 m, 999 permutaciones, p = 0,001 en todas)**:
  violencia intrafamiliar y contra la mujer I = 0,401; robos, asaltos y hurtos 0,283; seguridad
  0,247; tránsito 0,231; sanitaria 0,125. Calientes de violencia: Morona Santiago (33 parroquias).
  Robo simulado del curso: 0,259.
- **Sesgos para la clase**: Tababela (aeropuerto) caliente por el denominador; parroquias sobre
  vías principales calientes en tránsito; zonas frías que pueden ser falta de llamadas.
- **Constitución**: se enmendó a v4.4.0 (reglas 8 y 25.1).

## R9. Fuentes para la presentación

- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika*, 37(1/2).
- Anselin, L. (1995). Local indicators of spatial association — LISA. *Geographical Analysis*, 27(2).
- Getis, A. y Ord, J. K. (1992). The analysis of spatial association by use of distance
  statistics. *Geographical Analysis*, 24(3).
- Campello, R., Moulavi, D. y Sander, J. (2013). Density-based clustering based on hierarchical
  density estimates. *PAKDD*.
- Rey, S., Arribas-Bel, D. y Wolf, L. (2023). *Geographic Data Science with Python*. CRC Press.
- Benjamini, Y. y Hochberg, Y. (1995). Controlling the false discovery rate. *JRSS B*, 57(1).
- Blogs del autor: RPubs 875554 ("Análisis exploratorio") y 875556 ("Autocorrelación espacial").
- Documentación: [libpysal weights](https://pysal.org/libpysal/api.html),
  [esda](https://pysal.org/esda/api.html),
  [HDBSCAN en scikit-learn](https://scikit-learn.org/stable/modules/clustering.html#hdbscan).
