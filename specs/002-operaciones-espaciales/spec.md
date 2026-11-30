# Feature Specification: Módulo 02 · Datos y operaciones espaciales

**Feature Branch**: `002-operaciones-espaciales` (no se creó rama; el trabajo sigue en `master`)

**Created**: 2026-11-28

**Status**: Draft

**Input**:
- Fuente oficial del contenido: `docs-MdRuta/modulos-01-03.md`, sección 8 (tres tipos de datos
  espaciales y tasas) y Parte II, secciones 10 a 15 (regla 39). Las correcciones al material en
  R que señala ese insumo son obligatorias.
- Material de inspiración: `referencias/r/2_DatosYOperaciones/` (scripts 2, 2.1 y 2.2) y el blog
  "Manipulación y tratamiento de datos" (regla 39.1).

**Hilo conductor**: "Un mapa es como una lasaña: la gracia no está en cada capa por separado,
sino en lo que pasa cuando las juntas." Se pasa de **puntos** (incidentes) a **zonas con un valor**
(provincias con su tasa y parroquias con su conteo): el puente entre el patrón de puntos y los
datos de áreas.

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: persona poco técnica que terminó el módulo 01.
- **Expositor**: el autor, que dicta la clase.

### User Story 1 - Reconocer los tres tipos de datos espaciales (Priority: P1)

El participante clasifica un dato con la pregunta "¿qué es lo que varía por azar?":
- **geoestadístico**: estaciones de lluvia simuladas, con una superficie estimada solo
  ilustrativa;
- **de áreas (lattice)**: robos simulados por parroquia;
- **patrón de puntos**: dónde ocurrió cada incidente.

Distingue patrones aleatorios, agrupados y regulares (insumo §8).

**Why this priority**: organiza todo el curso y justifica por qué este módulo pasa de puntos a
zonas.

**Independent Test**: el participante clasifica correctamente cinco ejemplos nuevos.

**Acceptance Scenarios**:

1. **Given** la tabla de los tres tipos, **When** se revisa, **Then** cada tipo dice qué es fijo,
   qué es aleatorio, su ejemplo, su pregunta típica y el módulo donde se analiza.
2. **Given** los tres patrones simulados, **When** se dibujan, **Then** se distinguen el
   aleatorio, el agrupado y el regular, rotulados "simulado".
3. **Given** las correcciones del insumo, **When** se revisa el material, **Then** "fijo"
   significa "dado de antemano", y en un patrón de puntos no se seleccionan sitios.

---

### User Story 2 - Conocer las capas de la clase y trabajar con sus atributos (Priority: P1)

El participante entiende los tres pisos de un dato espacial: geometría suelta, geometrías con su
sistema y tabla completa. Carga las tres capas de la clase:
- **incidentes simulados**, con la estructura de la base de delitos del curso anterior;
- **vías** de OpenStreetMap;
- **parroquias** del INEC con su población.

Sobre ellas filtra, crea columnas, ordena, saca una tabla de frecuencias y une tablas **por código
DPA leído como texto**, verificando qué filas no encontraron pareja (insumo §10 y §11).

**Why this priority**: sin las capas y sin uniones correctas no hay conteos ni tasas.

**Independent Test**: unir la población a las parroquias por código DPA y obtener 0 filas sin
pareja; unir con la tabla espacial a la derecha y comprobar que se pierde el mapa.

**Acceptance Scenarios**:

1. **Given** la base de incidentes del curso (`Delitos ECU.xlsx`, simulada por el autor), **When**
   se carga, **Then** se obtienen 140 479 incidentes de 2014, cada uno con fecha, hora, tipo de
   delito, provincia, cantón, parroquia y subcircuito declarados, latitud, longitud y el rótulo
   "simulado".
2. **Given** los incidentes, **When** se revisan sus coordenadas, **Then** se ve que casi todas
   perdieron el punto decimal. El módulo 02 usa una versión **reparada con una función del curso**
   (caja negra, que se explica a fondo en el módulo 03).
3. **Given** una unión por código con la tabla espacial a la izquierda, **When** se ejecuta,
   **Then** el resultado conserva el mapa. Con la tabla espacial a la derecha, el cuaderno muestra
   que el mapa se pierde.
4. **Given** una unión por código, **When** alguna fila no encuentra pareja, **Then** se informa
   cuántas y cuáles.
5. **Given** cualquier variable categórica, **When** se pide su tabla de frecuencias, **Then** se
   obtienen frecuencias absolutas, relativas y acumuladas, y la relativa acumulada termina en 100.

---

### User Story 3 - Relaciones espaciales, unión espacial, conteo y tasa (Priority: P1)

El participante:
- pregunta al mapa si dos geometrías se intersectan, son disjuntas, una está dentro de otra, se
  tocan o están a menos de X metros, con el ejemplo del polígono y los cuatro puntos;
- entiende la unión espacial con el ejemplo del blog;
- cuenta los incidentes **por su pertenencia declarada** (provincia, parroquia o subcircuito) y une
  el conteo a la capa por código;
- calcula la **tasa por 100 000 habitantes** por provincia (donde hay población del INEC);
- compara el mapa de conteos con el de tasas (insumo §8.3 y §12).

**Why this priority**: es el corazón del módulo: de puntos a zonas, y "tasas, no conteos".

**Independent Test**: en el ejemplo del polígono y los cuatro puntos, el punto 1 está dentro y el
punto 2 toca el borde pero no está dentro. Al contar, ningún incidente se cuenta dos veces.

**Acceptance Scenarios**:

1. **Given** el polígono, la línea y los cuatro puntos del blog, **When** se evalúan las
   relaciones, **Then** los resultados coinciden con los del material en R.
2. **Given** los incidentes, **When** se cuentan por parroquia y por subcircuito, **Then** el
   conteo sale de la pertenencia declarada y se une a la capa por código. Se informan los que no
   tienen código (por ejemplo, los subcircuitos "S/D").
3. **Given** la pertenencia declarada y la ubicación reparada, **When** se comparan, **Then** solo
   se menciona que el módulo 03 lo revisa a fondo.
4. **Given** el conteo por provincia, **When** se calcula la tasa, **Then** "Grande: 1 000 en
   2 000 000" da 50 y "Pequeño: 60 en 40 000" da 150. Las zonas con menos de 5 000 habitantes
   llevan aviso.
5. **Given** "a menos de X metros", **When** se calcula, **Then** la distancia se mide en
   EPSG:32717, nunca en grados.
6. **Given** la UPC más cercana a cada incidente, **When** se calcula, **Then** se obtiene la
   distancia en metros.

---

### User Story 4 - Geoprocesos: buffer, intersección, recorte y disolución (Priority: P2)

El participante:
- dibuja una **zona de influencia** de 300 m alrededor de los colegios y cuenta los incidentes
  que caen dentro;
- obtiene la parte de una parroquia que cae dentro de ese radio;
- recorta las vías a una parroquia;
- **disuelve** las parroquias en cantones y los cantones en provincias, sumando conteos y
  recalculando la tasa con la población de la provincia
  (insumo §13).

**Why this priority**: responde la pregunta de negocio del módulo: "¿cuántos delitos hay a menos
de 300 m de un colegio en Quito?".

**Independent Test**: un buffer de 300 m en EPSG:32717 tiene un área cercana a π·300² m². La tasa
del cantón disuelto es igual a sus delitos totales entre su población total, no al promedio de
las tasas.

**Acceptance Scenarios**:

1. **Given** una distancia en metros, **When** se dibuja la zona de influencia, **Then** se
   calcula en EPSG:32717 y se entrega en EPSG:4326. Si se intenta en grados, se rechaza con
   explicación.
2. **Given** los colegios de Quito y los incidentes, **When** se cuenta a menos de 300 m, **Then**
   se obtiene un número, y cada incidente se cuenta una vez aunque esté cerca de dos colegios.
3. **Given** las parroquias de una provincia, **When** se disuelven por cantón, **Then** los
   conteos y la población se suman y la tasa se recalcula con los totales.
4. **Given** las vías y una parroquia, **When** se recortan, **Then** quedan solo las vías dentro
   de la parroquia.

---

### User Story 5 - Mapas coropléticos, de puntos, de grupos y de calor (Priority: P2)

El participante dibuja:
- un **coroplético** de tasas, con cortes por cuantiles, intervalos iguales o cortes naturales,
  indicados en la leyenda;
- un mapa de **puntos** por tipo de delito;
- un mapa de **grupos**;
- un mapa de **calor**.

Las capas se pueden prender y apagar (insumo §14).

**Why this priority**: cada tipo de dato tiene su mapa, y elegir mal el mapa engaña.

**Independent Test**: el mismo dato con tres cortes distintos produce tres leyendas distintas. El
mapa de calor se calcula desde los puntos, no desde las parroquias.

**Acceptance Scenarios**:

1. **Given** las tasas por provincia (o los conteos por parroquia), **When** se dibuja el
   coroplético, **Then** la leyenda dice
   el tipo de corte y el número de clases.
2. **Given** los incidentes, **When** se dibuja el mapa de puntos, **Then** cada punto está en su
   lugar exacto, sin desplazamiento aleatorio.
3. **Given** los incidentes, **When** se dibuja el mapa de calor, **Then** se usa [latitud,
   longitud] correctamente y el mapa cae sobre el Ecuador.
4. **Given** un mapa con varias capas, **When** se abre, **Then** cada capa se puede prender y
   apagar, y el mapa base no pide clave.
5. **Given** las etiquetas de cada zona, **When** se dibujan, **Then** van en el punto
   representativo (siempre dentro del polígono), no en el centroide.

---

### User Story 6 - Página del tablero del módulo 02 (Priority: P2)

En el tablero (`app/main.py`), el participante abre la página "02 · Operaciones". Elige provincia,
tipo de delito y tipo de mapa (coroplético de tasas, puntos, grupos o calor) y ve el resultado,
con el ranking de provincias por tasa, el conteo por parroquia y el rótulo "simulado".

**Why this priority**: muestra el producto a un público no técnico.

**Independent Test**: prueba de humo del tablero con la página nueva y los cuatro tipos de mapa.

**Acceptance Scenarios**:

1. **Given** el menú del tablero, **When** se abre, **Then** la página aparece en su sección.
2. **Given** una provincia, un tipo de delito y un tipo de mapa, **When** se eligen, **Then** el
   mapa aparece en menos de 5 s con su leyenda y el ranking de tasas.
3. **Given** que no hay clave de IA, **When** se usa la página, **Then** todo funciona.

---

### User Story 7 - Herramientas del agente del módulo 02 (Priority: P3)

Quedan registradas y probadas las herramientas del módulo 02, todas de solo lectura, que
responden preguntas como:
- "¿qué provincia tiene la tasa más alta de robos simulados?" (y qué parroquia tiene más
  robos);
- "¿cuántos delitos simulados hay a menos de 300 m de un colegio en Quito?".

Cada pregunta queda en el conjunto de evaluación.

**Why this priority**: el chat se activa en el módulo 05.

**Independent Test**: llamar cada herramienta con entradas válidas e inválidas. Las preguntas del
conjunto de evaluación indican la herramienta esperada.

**Acceptance Scenarios**:

1. **Given** las herramientas nuevas, **When** se llaman con entradas válidas, **Then** responden
   con cifras de `geoia`, rotuladas "simulado", sin escribir archivos.
2. **Given** una herramienta que produce datos para el tablero, **When** se llama, **Then**
   devuelve un resumen corto y el resultado completo (regla 19.1).
3. **Given** una entrada inválida, **When** se llama, **Then** responde con un mensaje claro y los
   valores permitidos.

---

### User Story 8 - Presentación web del módulo 02 (Priority: P3)

El expositor presenta el módulo con una página autocontenida que sigue el insumo:
- la parte A de cada tema en las diapositivas y la parte B en las notas (tecla N);
- los conceptos antes del código;
- figuras rehechas con datos simulados (conteo frente a tasa; delitos por parroquia en Quito y
  Guayaquil).

**Why this priority**: material de clase.

**Independent Test**: abrir sin internet y recorrer todas las diapositivas.

**Acceptance Scenarios**:

1. **Given** la presentación, **When** se abre sin internet, **Then** se ven todas las
   diapositivas y las figuras, rotuladas "simulado".
2. **Given** cada tema del insumo, **When** se recorre, **Then** su gancho está en la diapositiva y
   su parte B en las notas.

### Edge Cases

- **Incidente en el borde entre dos parroquias**: con "dentro de" no se asigna a ninguna; con
  "intersecta" se asignaría a las dos. La función del curso usa "dentro de", verifica que no haya
  duplicados e informa los que quedaron sin parroquia.
- **Incidentes con coordenadas erróneas** (los sembrados): quedan sin parroquia o en una parroquia
  distinta de la declarada. Se informan, pero no se corrigen (eso es del módulo 03).
- **Zona sin población o con menos de 5 000 habitantes**: no se calcula la tasa o se calcula con
  aviso.
- **Buffer con la capa en grados**: se rechaza con un mensaje que explica que hay que medir en
  metros (EPSG:32717).
- **Unión por nombre** ("Sto. Domingo" frente a "Santo Domingo"): no se hace nunca. Las notas del
  expositor explican por qué el script 2.2 fallaba al unir por nombre; todas las uniones usan
  código o ubicación.
- **Código DPA leído como número**: se pierde el cero inicial ("01" → 1) y la unión falla. Las
  funciones exigen texto y lo explican.
- **Promediar tasas al disolver**: el cuaderno muestra que el promedio de tasas no es la tasa de la
  región.
- **Mapa de calor con el orden invertido**: aparece fuera del Ecuador; se explica la trampa
  [latitud, longitud].
- **Sin internet en clase**: los mapas base no cargan, pero las capas se siguen mostrando.
- **Tipo de delito o provincia inexistente**: el mensaje lista los valores válidos.

## Requirements *(mandatory)*

### Functional Requirements

**Tres tipos de datos (insumo §8)**

- **FR-001**: El cuaderno y la presentación MUST explicar los tres tipos de datos espaciales (qué
  es fijo, qué es aleatorio, ejemplo, pregunta, módulo donde se analiza) y los tres patrones de
  puntos, con las correcciones del insumo.

**Capas de la clase (insumo §10)**

- **FR-002**: El sistema MUST cargar los **incidentes** desde `Delitos ECU.xlsx` (base del curso
  anterior modificada por el autor con un factor de simulación; regla 8). Cada incidente tiene:
  - identificador, fecha, hora y tipo de delito;
  - provincia, cantón, parroquia y subcircuito declarados: su **pertenencia**;
  - los códigos de esa pertenencia (provincia, cantón, parroquia y subcircuito), homologados una
    sola vez con las tablas de las capas de parroquias y subcircuitos. Después, todas las uniones
    se hacen por código;
  - latitud, longitud y el rótulo "simulado".
- **FR-003**: El sistema MUST ofrecer una versión de los incidentes con **coordenadas reparadas**:
  - reescala cada coordenada que perdió el punto decimal;
  - comprueba que el punto caiga en la provincia declarada;
  - marca los que no se pudieron reparar.

  La versión reparada se guarda en `datos/generados/`. El módulo 02 la usa como caja negra; el
  módulo 03 enseña cómo funciona (decisión del autor, 2026-11-29). La base original no se modifica.
- **FR-004**: El sistema MUST tomar la **población por provincia** de `Base_Delitos.RData`
  (columna `2017`, proyección del INEC, sumando la parte urbana y la rural) y calcular las tasas
  por 100 000 habitantes **a nivel de provincia**. Galápagos y la zona no delimitada no tienen
  población en la base y se informan como "sin población". Los conteos de delitos por tipo de esa
  base también se usan, rotulados "simulado".
- **FR-004b**: El sistema MUST agregar la **encuesta sociodemográfica del INEC**
  (`Data_Sociodemografica.RData`) por cantón, como lo hacía el script 2.1: limpieza de edad,
  etnia, educación e integrante familiar; edades de 12 a 26; educación agrupada en primaria,
  secundaria y universitaria; conteos por género. Los cantones se unen por código DPA
  (`IdCanton`, 4 dígitos como texto). Nunca se muestran registros individuales.
- **FR-005**: El sistema MUST cargar las **vías**, los **colegios**, los **hospitales** y las
  **UPC** de OpenStreetMap para la zona de estudio (Quito). El autor las **descarga una sola
  vez** y las guarda en `datos/publicos/OSM/` con su fuente ("© colaboradores de OpenStreetMap",
  licencia ODbL) y su fecha de descarga. El cuaderno, el tablero y las herramientas solo leen esa
  copia; en clase no se descarga nada (decisión del autor, 2026-11-29).
- **FR-006**: El sistema MUST leer los **subcircuitos de policía** de `datos/publicos/Shape File/`
  tal como están, y entregarlos en EPSG:4326.

**Atributos y uniones (insumo §11)**

- **FR-007**: El sistema MUST unir tablas por código DPA como texto, con la tabla espacial a la
  izquierda, e informar las filas que no encontraron pareja.
- **FR-008**: El sistema MUST producir tablas de frecuencias (reutilizando la del módulo 01).

**Relaciones y unión espacial (insumo §12)**

- **FR-009**: El sistema MUST evaluar las relaciones intersecta, disjunto, dentro de, toca y a
  menos de X metros. Las distancias se miden en EPSG:32717.
- **FR-010**: El sistema MUST contar los incidentes **estadísticamente por su pertenencia
  declarada** (código de provincia, cantón, parroquia o subcircuito) y unir el conteo a la capa
  correspondiente por código, como los scripts 2.1 y 2.2. **No** se agregan conteos por unión
  espacial. La unión espacial ("dentro de", sin duplicados) se enseña con el ejemplo del blog y se
  usa en las zonas de influencia.
- **FR-011**: El sistema MUST contar incidentes por zona (provincia, cantón, parroquia o
  subcircuito), con filtro opcional por tipo de delito, y calcular la tasa por 100 000 habitantes
  con aviso de población pequeña. Reutiliza `calcular_tasa` del módulo 01 sin renombrarla
  (regla 29).
- **FR-011b**: El cuaderno MUST comparar en Quito los dos caminos para pasar de puntos a zonas
  (insumo §12):
  - conteo por **pertenencia declarada** (el que se usa en el curso);
  - conteo por **unión espacial** con las coordenadas reparadas.

  Muestra cuántas parroquias coinciden y deja la explicación de las diferencias al módulo 03.
- **FR-012**: El sistema MUST encontrar el elemento más cercano (por ejemplo, la UPC) para cada
  incidente, con la distancia en metros.

**Geoprocesos (insumo §13)**

- **FR-013**: El sistema MUST crear zonas de influencia en metros (calculadas en EPSG:32717) y
  rechazar el cálculo en grados.
- **FR-014**: El sistema MUST contar los incidentes dentro de una zona de influencia, sin contar
  dos veces un incidente cercano a varios colegios.
- **FR-015**: El sistema MUST hacer intersección, recorte y disolución. Al disolver, los conteos y
  la población se suman y las tasas se recalculan, nunca se promedian.

**Mapas (insumo §14)**

- **FR-016**: El sistema MUST dibujar coropléticos con cortes por cuantiles, intervalos iguales o
  cortes naturales, con el corte y el número de clases en la leyenda.
- **FR-017**: El sistema MUST dibujar mapas de puntos (sin desplazamiento aleatorio), de grupos y
  de calor (desde los puntos), con capas que se prenden y apagan y un mapa base sin clave.
- **FR-018**: Las etiquetas de zonas MUST ubicarse en el punto representativo.

**Piezas del módulo (regla 2)**

- **FR-019**: El cuaderno MUST seguir el orden del insumo y la regla 24, y terminar comparando las
  funciones de clase con las oficiales.
- **FR-020**: La página del tablero MUST registrarse en `app/main.py`, con selector de provincia,
  tipo de delito y tipo de mapa, y ranking de tasas.
- **FR-021**: Las herramientas nuevas del agente MUST ser de solo lectura, tener nombre y
  descripción en español, parámetros tipados con listas cerradas y mensajes claros. Las que
  producen datos para el tablero devuelven resumen y resultado. Cada una tiene al menos una
  pregunta en `tests/evaluacion_agente/`.
- **FR-022**: La presentación MUST ser un único HTML autocontenido, con notas del expositor y
  figuras simuladas.
- **FR-023**: El material MUST incluir todas las correcciones del insumo al material en R:

  | Tema | Corrección |
  |---|---|
  | `sfg` | significa *simple feature geometry* |
  | Sistema de coordenadas | 4326, no 4236 |
  | Paquetes de R | se quitan `sp`, `rgdal` y `rgeos` |
  | Uniones | por código DPA, no por nombre |
  | Disolución | sumar y recalcular, no promediar |
  | Mapa de calor | el del script era un coroplético |
  | Puntos | sin jitter |
  | Mapa base | sin Stamen |
  | Etiquetas | punto representativo, no centroide |

**Calidad**

- **FR-024**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01 y
  02 y ambos cuadernos MUST pasar (regla 30).
- **FR-025**: `CAMBIOS.md` MUST registrar el módulo 02 y la justificación de `mapclassify` (regla
  15). La librería ya está en la lista base de la versión 4.0.0.

- **FR-026** *(agregado tras la implementación, a pedido del autor)*: cada sección §10–§14 del
  cuaderno MUST terminar con un ejercicio en clase "Manos a la obra" que use los datos
  descargados (OpenStreetMap, encuesta e incidentes). El ejercicio se ejecuta tal como viene y
  muestra un mapa o una tabla; el estudiante cambia los valores en MAYÚSCULAS. La presentación
  MUST tener una diapositiva con la consigna de cada uno.
- **FR-027** *(agregado tras la implementación)*: el cuaderno MUST cerrar con un taller final:
  "¿Están las UPC donde ocurren los incidentes?" (Quito urbano). Tiene 5 preguntas revisadas con
  `go.revisar(ejercicio, respuesta)`, que responde ✔, ✘ o "pendiente" sin revelar el valor, y un
  mapa final que se comenta en clase. Las soluciones van en
  `notebooks/02_operaciones_soluciones.ipynb`, que también MUST pasar con nbmake.

### Key Entities *(include if feature involves data)*

- **Incidente** (`Delitos ECU`, simulado): punto con fecha, hora, tipo de delito, zona declarada
  (nombres, DPA y subcircuito), latitud y longitud originales, coordenadas reparadas, marca de
  reparación y rótulo "simulado".
- **Provincia con población**: polígono del INEC con su población 2017 (INEC) e indicadores de
  `Base_Delitos`.
- **Cantón con estadísticas de la encuesta**: polígono del INEC con conteos por nivel educativo y
  género (encuesta del INEC, agregada).
- **Subcircuito de policía**: polígono con sus códigos de distrito, circuito y subcircuito.
- **Vía**: línea de OpenStreetMap, con nombre y tipo.
- **Lugar de interés**: punto de OpenStreetMap (colegio, hospital o UPC).
- **Zona de influencia**: polígono a X metros de un lugar.
- **Conteo por zona**: zona, número de incidentes, población, tasa y aviso.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Al menos el 99 % de los incidentes tiene código de provincia, cantón y parroquia de
  su pertenencia declarada. Los conteos por zona suman exactamente el total de incidentes con
  código, y lo que no cruza (incluidos los subcircuitos "S/D") se informa. Al menos el 95 % queda
  con coordenadas reparadas para los mapas de puntos y las zonas de influencia.
- **SC-002**: La unión por código DPA entre las provincias del INEC y la población 2017 deja sin
  pareja solo a Galápagos y a la zona no delimitada, y se informa.
- **SC-003**: Las tasas de referencia del insumo se reproducen exactamente (50 y 150 por 100 000).
- **SC-004**: El tablero muestra cualquier provincia con cualquier tipo de mapa en menos de 5 s.
- **SC-005**: El cuaderno del módulo 02 se ejecuta completo en menos de 10 minutos, sin celdas de
  más de 2 minutos y sin internet si las capas de OpenStreetMap están guardadas.
- **SC-006**: El 100 % de las pruebas de los módulos 01 y 02 pasa en Windows.
- **SC-007**: Al terminar la clase, al menos el 80 % de los participantes responde sin ayuda:
  "¿cuántos incidentes hay a menos de 300 m de un colegio de una parroquia?" y "¿qué parroquia
  tiene la tasa más alta?".
- **SC-008**: Ninguna figura ni respuesta usa datos reales de delitos; el 100 % dice "simulado".

## Assumptions

- **Zona de estudio de OpenStreetMap**: Quito (cantón 1701); con todo el país, la descarga sería
  muy pesada. Los geoprocesos con vías y colegios se hacen sobre parroquias de Quito.
- **Datos de `Data Points/`** (constitución v4.1.0):
  - el autor los modificó con un factor de simulación, salvo la encuesta y la población, que son
    del INEC;
  - no se suben al repositorio: se descargan de Google Drive (enlace en `datos/LEEME.md`);
  - los delitos simulados del módulo 01 se conservan (regla 29), pero el módulo 02 usa
    `Delitos ECU`.
- **Nivel de las tasas**: provincia, que es donde hay población real. Para cantón y parroquia se
  muestran conteos y las estadísticas de la encuesta.
- **Funciones**: van en `geoia/operaciones.py`. `calcular_tasa`, `tabla_frecuencias` y las
  funciones de tres tipos del módulo 01 se reutilizan importándolas, sin renombrar ni duplicar.
- **Herramientas**: se agregan a `geoia/tools.py` junto a las 4 del módulo 01.
- **Página del tablero**: va en la sección "Análisis" del menú.
- **Mapa base**: OpenStreetMap, sin clave (CartoDB Positron ahora pide clave).
- **Módulo 03**: la corrección de coordenadas (comparar provincia declarada y detectada) se
  enseña allí; aquí solo se detecta e informa.
- **Subcircuitos**: 1 871 polígonos en EPSG:32717, sin código DPA. Se usan como otra forma de
  agrupar, no para cruzar con la población.
