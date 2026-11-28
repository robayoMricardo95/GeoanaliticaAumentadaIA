# Feature Specification: Módulo 01 · Introducción a la geoanalítica con Python

**Feature Branch**: `001-fundamentos-datos-espaciales` (no se creó rama; el trabajo sigue en `master`)

**Created**: 2026-11-03 · **Revisada**: 2026-11-26 (fusión con el guion del autor)

**Status**: Draft

**Input**:
- Descripción original del módulo, entregada con `/speckit-specify` el 2026-11-03.
- Guion del autor "Módulo 01 — Introducción a la geoanalítica con Python" (2026-11-26), guardado
  como [contenido.md](contenido.md). Es la **fuente oficial del contenido**.

**Hilo conductor**: dato con ubicación → cómo se representa → cómo se mide → qué tipo de dato es.
El módulo termina mostrando que todo lo construido se podrá consultar con un agente de IA.

> **Cambio de alcance (2026-11-28, pensum vigente).** Las historias US6 (tres tipos de datos) y
> US7 (población y delitos simulados, tasas) y sus requisitos (FR-020 a FR-026) **pasan al módulo
> 02**. En el módulo 01 quedan solo como **adelanto** (una sección del cuaderno y una diapositiva).
> El módulo 01 se centra en geometrías, sistemas de coordenadas, **lectura y chequeo de capas** del
> INEC y primeros mapas. Las funciones de `geoia` que ya existen para tasas y delitos se conservan
> sin cambios, para que el módulo 02 las retome (regla 29). US8 y US9 se ajustaron (ver abajo).

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: persona poco técnica, con Windows y Python 3.14.
- **Expositor**: el autor, que dicta la clase con la presentación y el cuaderno.

### User Story 1 - Preparar el entorno del curso (Priority: P1)

El participante instala todo con `pip install -r requirements.txt` y comprueba con un solo
comando que las librerías del curso funcionan en Windows.

**Why this priority**: sin entorno no hay curso.

**Independent Test**: en una laptop Windows limpia con Python 3.14, instalar y ejecutar la
verificación.

**Acceptance Scenarios**:

1. **Given** Python 3.14 y el repositorio, **When** se ejecuta la instalación, **Then** todas las
   librerías quedan instaladas con sus versiones fijas, sin compilar nada.
2. **Given** la instalación, **When** se ejecuta el comando de verificación, **Then** se ve una
   línea por librería y el mensaje "Entorno listo".
3. **Given** una librería faltante, **When** se verifica, **Then** el mensaje dice cuál falta y
   cómo corregirlo.

---

### User Story 2 - Entender qué es un dato espacial y para qué sirve (Priority: P1)

Con la presentación y la primera parte del cuaderno, el participante entiende los temas del guion
([contenido.md](contenido.md)):
- **Apertura**: la pregunta "¿dónde estás?".
- **§1.1** Dato espacial = geometría + atributos (la factura, el pedido a domicilio).
- **§1.2** Dónde aparecen los datos espaciales.
- **§1.3** Para qué sirven y en qué áreas de Ecuador.
- **§1.4** Por qué Python: el motor compartido GDAL, PROJ y GEOS, y la tabla de equivalencias
  con R.
- **§1.5** Glosario de términos: análisis espacial, geoanalítica, SIG, geocomputación,
  geoestadística y GeoIA.
- **§2** John Snow (con los mitos corregidos) y la cronología hasta Tobler.
- **§3** Objetos discretos frente a fenómenos continuos, y vector frente a raster.

**Why this priority**: es el marco conceptual; el público no técnico necesita la intuición antes
del código (regla 24).

**Independent Test**: recorrer la presentación y la sección 1 del cuaderno y verificar que cada
tema del guion aparece con su parte A (charla) y su parte B (notas o recuadro "Para saber más").

**Acceptance Scenarios**:

1. **Given** la presentación, **When** se recorre, **Then** cada tema de las secciones 1 a 3 del
   guion tiene su diapositiva, su gancho y sus notas del expositor (tecla N).
2. **Given** la diapositiva de Snow, **When** se muestra, **Then** aparecen el retrato y el mapa
   original, ambos de dominio público y citados, y ninguna imagen de la serie de HBO.
3. **Given** la cronología, **When** se muestra, **Then** Tobler aparece en 1970 (no 1969) y SIG
   significa "Sistema de Información Geográfica".

---

### User Story 3 - Construir puntos, líneas y polígonos (Priority: P1)

En el cuaderno, el participante sigue §4 con las 8 cafeterías simuladas de Quito:
1. las dibuja como **puntos** (tamaño según ganancia);
2. las une en una **línea**;
3. las agrupa en un **multipunto**;
4. obtiene la **zona de cafeterías** con la **envolvente convexa**.

Después crea los ocho tipos de geometría, consulta sus atributos y vértices, reconoce una
geometría **inválida** (borde en forma de "8") y la repara. También entiende por qué una línea
abierta no es un polígono y conoce la regla de oro **(longitud, latitud)**. Construye un
**GeoDataFrame** y lo guarda y lee en **GeoPackage**, **shapefile** y **GeoJSON**.

**Why this priority**: es el núcleo práctico del módulo.

**Independent Test**: ejecutar la sección 4 del cuaderno y comprobar cada resultado.

**Acceptance Scenarios**:

1. **Given** las cafeterías, **When** se agrupan, **Then** el resultado es un multipunto, y su
   envolvente convexa es un polígono válido de 5 vértices.
2. **Given** un borde en forma de "8", **When** se valida, **Then** se informa que es inválido y
   por qué, y la reparación produce una geometría válida.
3. **Given** puntos que no cierran, **When** se intenta crear un polígono con la función del
   curso, **Then** el error explica que el polígono debe cerrar donde empieza.
4. **Given** coordenadas invertidas (latitud, longitud), **When** se dibuja Quito, **Then** el
   cuaderno muestra que el punto cae fuera de Ecuador y explica el error.
5. **Given** una capa, **When** se guarda y se lee en los tres formatos, **Then** conserva sus
   elementos, atributos y sistema de coordenadas. Con shapefile, se avisa del límite de 10
   caracteres en los nombres de columna.

---

### User Story 4 - Ver datos en un mapa web y entender el sistema de coordenadas (Priority: P1)

El participante:
- muestra la **Zona EPN** (polígono de 10 vértices) con el marcador **"Se venden Poliburgers"**
  en un mapa interactivo (§5), y comprueba la trampa de folium: marcador en **[latitud,
  longitud]**;
- aprende la diferencia entre sistema geográfico y proyectado (§6);
- distingue `set_crs` (poner la etiqueta) de `to_crs` (transformar);
- mide distancias y áreas en metros con EPSG:32717 y ve la advertencia al medir en grados;
- conoce las zonas UTM de Ecuador y su distorsión.

**Why this priority**: "se guarda en grados, se mide en metros" es la regla central del curso.

**Independent Test**: ejecutar §5 y §6 del cuaderno; comparar la distancia A–B de las cafeterías
con el valor de referencia (661 m ± 1 m).

**Acceptance Scenarios**:

1. **Given** la Zona EPN, **When** se muestra, **Then** se ve el polígono verde semitransparente
   y el marcador con su ventana emergente sobre OpenStreetMap, con la atribución "© colaboradores
   de OpenStreetMap".
2. **Given** el marcador con las coordenadas invertidas, **When** se dibuja, **Then** aparece en
   otro continente y el cuaderno explica por qué.
3. **Given** una capa sin sistema, **When** se intenta superponer al mapa de provincias, **Then**
   el error lo explica. Después de `set_crs` funciona, y el cuaderno muestra que las
   coordenadas no cambiaron.
4. **Given** la Zona EPN, **When** se calcula su área en EPSG:4326, **Then** aparece la
   advertencia de geopandas. En EPSG:32717 el resultado es ≈ 395 700 m².
5. **Given** Quito, Esmeraldas, el extremo este amazónico y Galápagos, **When** se consulta la
   distorsión de EPSG:32717, **Then** se muestran ≈ 0,06 %, ≈ 0,01 %, ≈ 0,46 % y ≈ 1,36 %. Se
   muestra también que Esmeraldas tiene coordenada norte mayor a 10 000 000 m.

---

### User Story 5 - Mapas oficiales de Ecuador (Priority: P2)

El participante carga los límites del INEC desde la copia local (provincias, cantones y
parroquias), entiende sus códigos (2, 4 y 6 dígitos), filtra una o varias provincias y dibuja
mapas estáticos e interactivos.

**Why this priority**: es la base de todos los módulos siguientes.

**Independent Test**: filtrar "Guayas" y "Zamora Chinchipe" y obtener un mapa con solo esas dos.

**Acceptance Scenarios**:

1. **Given** las capas, **When** se consultan los códigos, **Then** son únicos y jerárquicos
   (cantón empieza con el código de su provincia; parroquia, con el de su cantón).
2. **Given** "guayas", "GUAYAS" o "09", **When** se filtra, **Then** el resultado es el mismo.
3. **Given** "Atlantis", **When** se filtra, **Then** el error lista las provincias válidas.

---

### User Story 6 - Reconocer los tres tipos de datos espaciales (Priority: P2) · TRASLADADA AL MÓDULO 02

Siguiendo §7, el participante clasifica un dato con la pregunta "¿qué es lo que varía por azar?":

- **Geoestadístico**:
  - estaciones de lluvia **simuladas** en Quito y, al lado, una superficie estimada (malla de
    puntos coloreada, solo ilustrativa);
  - el dataset clásico **Meuse**, con su mapa y la tendencia del plomo según cada coordenada.
- **Áreas (lattice)**: el mapa de **conteos** frente al mapa de **tasas por 100 000 habitantes**
  de delitos simulados por provincia y por cantón. Rehace los gráficos 3.3 y 3.4 de la tesis
  con datos simulados.
- **Patrón de puntos**: delitos simulados sobre las parroquias de Quito y de Guayaquil,
  coloreados por categoría. Rehace los gráficos 3.5 y 3.6 de la tesis. Se ilustran los
  patrones aleatorio, agrupado y regular.

**Why this priority**: organiza todo el curso; cada tipo se analiza en su propio módulo.

**Independent Test**: revisar §7 del cuaderno y la presentación.

**Acceptance Scenarios**:

1. **Given** la tabla de los tres tipos, **When** se revisa, **Then** cada tipo tiene qué es
   fijo y qué es aleatorio, un ejemplo cotidiano, su pregunta típica y el módulo donde se
   analiza.
2. **Given** los delitos simulados, **When** se comparan los mapas de conteo y de tasa por
   cantón, **Then** al menos un cantón pequeño queda entre las 10 tasas más altas aunque no esté
   entre los 10 conteos más altos (demuestra "el mapa de conteos que miente").
3. **Given** la tabla del ejemplo "Grande frente a Pequeño", **When** se calcula con la función
   de tasas, **Then** da 50 y 150 por 100 000.
4. **Given** una zona con menos de 5 000 habitantes, **When** se calcula su tasa, **Then** el
   resultado lleva el aviso "población pequeña: la tasa puede saltar por azar".
5. **Given** los tres patrones, **When** se dibujan, **Then** se ven el aleatorio, el agrupado y
   el regular generados con semilla fija, rotulados "simulado".
6. **Given** cualquier figura con delitos, **When** se muestra, **Then** dice "simulado" y no usa
   ningún dato real de delitos.

---

### User Story 7 - Generar los datos simulados del curso (Priority: P2) · TRASLADADA AL MÓDULO 02

El participante genera los primeros conjuntos simulados, que se reutilizarán en los módulos
siguientes:
- **población simulada** por parroquia;
- **delitos simulados** en todo Ecuador, cada uno con categoría, tipo, fecha y la parroquia,
  el cantón y la provincia donde ocurrió.

Además resume cualquier variable con la **tabla de frecuencias** y calcula **tasas por zona**.

**Why this priority**: son la base del tablero, del agente y de módulos posteriores.

**Independent Test**: generar dos veces con la misma semilla y comparar; verificar que cada
delito cae dentro de su parroquia.

**Acceptance Scenarios**:

1. **Given** la semilla fija, **When** se generan los datos, **Then** son idénticos en cada
   ejecución.
2. **Given** los delitos, **When** se revisan, **Then** cada uno está dentro de su parroquia y
   cada provincia tiene al menos 10.
3. **Given** cualquier variable categórica, **When** se pide su tabla de frecuencias, **Then**
   tiene frecuencias absolutas, relativas y acumuladas, y la relativa acumulada termina en 100 %.

---

### User Story 8 - Explorar el tablero: lectura y chequeo de capas (Priority: P2)

El participante abre el tablero (`app/main.py`), ve la portada y entra en la página
"01 · Introducción" (sección Datos). Ahí elige una provincia y si quiere ver cantones o
parroquias. El tablero le muestra:
- el mapa interactivo de la provincia;
- la explicación del sistema de coordenadas;
- el área de la provincia en km²;
- el chequeo de la capa: si está lista para usarse;
- cuántas parroquias tiene cada cantón.

**Why this priority**: muestra a un público no técnico lo construido y crea la estructura del tablero.

**Independent Test**: arrancar el tablero, elegir "Pichincha" y luego "Galápagos" con "Parroquias".

**Acceptance Scenarios**:

1. **Given** la portada, **When** se abre, **Then** muestra el propósito, el aviso sobre datos
   simulados y el enlace al módulo.
2. **Given** la página del módulo, **When** se elige una provincia y un nivel, **Then** se ven el
   mapa, el área, el chequeo ("lista para usarse") y la tabla de parroquias por cantón.
3. **Given** que no hay clave de IA, **When** se usa el tablero, **Then** todo funciona sin errores.

---

### User Story 9 - Herramientas del agente listas para el módulo 05 (Priority: P3)

Quedan registradas y probadas cuatro herramientas de lectura y chequeo de capas, que responden
preguntas como "muéstrame el mapa de Manabí con sus parroquias" o "¿cuántas parroquias tiene cada
cantón de Loja?":
- `listar_provincias`;
- `mostrar_mapa_provincia` (cantones o parroquias);
- `describir_capa` (incluye el chequeo);
- `tabla_frecuencias`.

`zonas_con_mayor_tasa` pasa al módulo 02.

**Why this priority**: el chat se activa en el módulo 05.

**Independent Test**: llamar cada herramienta con entradas válidas e inválidas.

**Acceptance Scenarios**:

1. **Given** cada herramienta, **When** se llama con una entrada válida, **Then** responde con
   datos de `geoia`, sin crear archivos (regla 21.1).
2. **Given** una entrada inválida, **When** se llama, **Then** responde con un mensaje claro y los
   valores permitidos.

---

### User Story 10 - Presentación web del módulo (Priority: P3)

El expositor abre la presentación sin servidor ni internet. Sigue el guion de apertura a
cierre: los conceptos van antes que el código, el gancho de cada tema va en la diapositiva y la
parte B va en las notas del expositor. Termina con el glosario y la bibliografía.

**Why this priority**: material de clase; el aprendizaje práctico ocurre en el cuaderno.

**Independent Test**: abrir con doble clic, sin internet, y recorrer todas las diapositivas.

**Acceptance Scenarios**:

1. **Given** el archivo, **When** se abre sin internet, **Then** se ven todas las diapositivas e
   imágenes.
2. **Given** cualquier diapositiva, **When** se presiona N, **Then** aparecen las notas del
   expositor de ese tema.
3. **Given** las imágenes, **When** aparecen, **Then** cada una muestra su fuente y su licencia.

### Edge Cases

- **Línea abierta como polígono**: la función del curso la rechaza, aunque shapely cerraría el
  anillo solo. El cuaderno muestra ambas cosas.
- **Polígono en forma de "8"**: se detecta con `is_valid`, se explica el motivo y se repara con
  `make_valid`.
- **Coordenadas invertidas**: si un punto que debería estar en Ecuador cae fuera de los límites
  del país, la función avisa que tal vez se invirtió (latitud, longitud).
- **Geometría sin sistema de coordenadas**: nunca se asume uno en silencio; el error explica
  `set_crs`.
- **Área o distancia en grados**: las funciones del curso siempre miden en EPSG:32717 y lo dicen
  en la respuesta.
- **Galápagos y Amazonía oriental**: se miden en EPSG:32717, como manda la regla 11, y la
  respuesta advierte la distorsión aproximada (1,4 % y 0,5 %).
- **Provincia escrita de distintas formas** ("Bolívar", "BOLIVAR", "02"): se reconoce igual.
  Una provincia inexistente lista las válidas.
- **Zona no delimitada (código 90)**: no se puede elegir, no tiene población simulada y no
  recibe delitos.
- **Zona con población pequeña**: la tasa lleva aviso; si la población es 0, la tasa no se
  calcula y se explica por qué.
- **Shapefile con nombres de columna largos**: se avisa que se recortan a 10 caracteres y se
  recomienda GeoPackage.
- **Archivo inexistente**: el error muestra la ruta buscada.
- **Variable vacía o no categórica en la tabla de frecuencias**: los vacíos se cuentan como
  "Sin dato"; si la variable es numérica continua, se sugiere agruparla en intervalos.
- **Sin internet**: el mapa base no carga, pero los polígonos y puntos sí, con un aviso.
- **EPSG:32317 o EPSG:32617**: ninguna función los acepta; el mensaje explica que para Ecuador
  se usa EPSG:32717.

## Requirements *(mandatory)*

### Functional Requirements

**Entorno**

- **FR-001**: `requirements.txt` MUST fijar con `==` todas las librerías base del curso (regla 14).
- **FR-002**: La instalación MUST funcionar en Windows con Python 3.14 usando solo
  `pip install -r requirements.txt`.
- **FR-003**: MUST existir un comando único de verificación con salida en español sencillo.

**Contenido** (fuente: [contenido.md](contenido.md))

- **FR-004**: El cuaderno y la presentación MUST seguir el orden del guion:
  - Apertura;
  - §1 Visión general (1.1–1.5);
  - §2 Historia (Snow y cronología);
  - §3 Discretos y continuos;
  - §4 Modelo vectorial;
  - §5 Mapa web;
  - §6 Sistema de coordenadas;
  - §7 Tres tipos de datos (7.1–7.4);
  - §8 Cierre.

  Entre §6 y §7 se agrega "Ecuador en datos" (INEC, códigos, población simulada, delitos
  simulados y tabla de frecuencias), que se necesita para §7.
- **FR-005**: Cada tema MUST mostrar su parte A en la diapositiva o celda explicativa (con su
  gancho) y su parte B en las notas del expositor y en un recuadro "Para saber más" del
  cuaderno.
- **FR-006**: El material MUST incluir las correcciones del guion al capítulo anterior:

  | Tema | Corrección |
  |---|---|
  | Tobler | 1970, no 1969 |
  | SIG | Sistema de Información **Geográfica** |
  | Primer SIG masivo | ESRI (1969) y ARC/INFO (1982); QGIS masificó el SIG libre |
  | John Snow | médico; Soho, Broad Street; dos mapas; la junta retiró la manija el 8-sep-1854 |
  | Continuos | **sin** límites definidos |
  | Multipunto | agrupar puntos da un multipunto; el área sale de la envolvente convexa |
  | Vértice | vértices, no nodos |
  | Polígono | anillo exterior más huecos |
  | Mapa web | §5 no es "proyección" |
  | Sistema de coordenadas | 32717, no 32617 ni 32317 |
  | Tipos de datos | "fijo" significa dado de antemano |
  | Ubicaciones | en patrones de puntos no se seleccionan sitios |
  | Zonas lattice | vienen dadas, no las elige el investigador |
- **FR-007**: El cuaderno y la presentación MUST incluir el glosario y la bibliografía del guion.
- **FR-008**: Todo término técnico MUST definirse en una frase la primera vez que aparece
  (regla 23).

**Geometrías y archivos**

- **FR-009**: El sistema MUST crear las 8 cafeterías simuladas (A–H, coordenadas del script de
  referencia, ganancia simulada con semilla fija) y dibujarlas como puntos (tamaño según
  ganancia, con leyenda), como línea, como multipunto y como zona con envolvente convexa.
- **FR-010**: El sistema MUST crear los ocho tipos de geometría (punto, multipunto, línea,
  multilínea, polígono, polígono con huecos, multipolígono y colección). Para cada uno MUST
  informar tipo, vértices, validez y su motivo, longitud y área (en metros si tiene sistema de
  coordenadas).
- **FR-011**: El sistema MUST rechazar un polígono abierto y MUST detectar y reparar geometrías
  inválidas.
- **FR-012**: El sistema MUST guardar y leer capas en GeoPackage (recomendado), shapefile y
  GeoJSON, conservando elementos, atributos y sistema de coordenadas.

**Mapa web y sistema de coordenadas**

- **FR-013**: El sistema MUST crear la Zona EPN (10 vértices) y mostrarla con el marcador
  "Se venden Poliburgers" en un mapa interactivo con atribución de OpenStreetMap.
- **FR-014**: El sistema MUST describir el sistema de coordenadas de una capa (código, tipo,
  unidades y explicación sencilla), asignarlo (`set_crs`) y transformarlo (`to_crs`) solo entre
  EPSG:4326 y EPSG:32717, y rechazar 32317 y 32617 con explicación.
- **FR-015**: El sistema MUST medir distancias y áreas en metros calculando en EPSG:32717 e
  informar la distorsión aproximada de la escala en el lugar medido.
- **FR-016**: El sistema MUST detectar capas sin sistema de coordenadas o con sistemas distintos
  antes de superponerlas.

**Ecuador**

- **FR-017**: El sistema MUST leer provincias, cantones y parroquias del INEC desde
  `datos/publicos/Shape File/Provincias_Cantones_Parroquias/` sin descargar nada, conservar las
  fuentes intactas y entregarlas en EPSG:4326.
- **FR-018**: El sistema MUST ofrecer una versión simplificada de los límites para el tablero y
  los mapas interactivos.
- **FR-019**: El sistema MUST filtrar provincias por nombre (sin distinguir tildes ni
  mayúsculas) o código, y dibujar mapas estáticos e interactivos.

**Datos simulados y tasas** · *trasladados al módulo 02 (FR-020 a FR-023)*

- **FR-020**: El sistema MUST generar con semilla fija una **población simulada** por parroquia
  (total nacional cercano a 18 millones), en la que Guayas y Pichincha son las provincias más
  pobladas. Se rotula "simulado".
- **FR-021**: El sistema MUST generar con semilla fija **delitos simulados**:
  - cada uno con categoría ("contra la propiedad" / "contra la vida"), tipo, fecha de 2025,
    parroquia, cantón y provincia;
  - cada uno dentro de su parroquia y al menos 10 por provincia;
  - repartidos según la población y un **riesgo simulado** por cantón, para que algunos
    cantones pequeños tengan tasas altas;
  - rotulados "simulado".
- **FR-022**: El sistema MUST calcular tasas por 100 000 habitantes (o por otra base), por zona y
  nivel, con aviso de población pequeña (menos de 5 000 habitantes).
- **FR-023**: El sistema MUST producir la tabla de frecuencias (absoluta, relativa, absoluta
  acumulada y relativa acumulada) de cualquier variable categórica.

**Tres tipos de datos** · *trasladados al módulo 02 (FR-024 a FR-026)*

- **FR-024**: Para el tipo geoestadístico, el sistema MUST:
  - generar estaciones de lluvia simuladas en Quito;
  - dibujar una superficie estimada ilustrativa (promedio ponderado por distancia, aclarando que
    el kriging se ve en el módulo de geoestadística);
  - cargar Meuse desde scikit-gstat y graficar su mapa y su tendencia por coordenada.
- **FR-025**: Para el tipo lattice, el sistema MUST dibujar conteo y tasa lado a lado, por
  provincia y por cantón.
- **FR-026**: Para el tipo patrón de puntos, el sistema MUST:
  - dibujar los delitos simulados sobre las parroquias de Quito y de Guayaquil;
  - generar los tres patrones de ejemplo (aleatorio, agrupado y regular).

- **FR-037** *(nuevo)*: El sistema MUST chequear una capa (sistema de coordenadas, geometrías
  vacías o inválidas, celdas vacías, código único y leído como texto) y decir si está lista para
  usarse (`chequear_capa`).

**Tablero** · *FR-028 ajustado: lectura y chequeo de capas (ver US8)*

- **FR-027**: MUST existir una portada con el propósito del curso, el aviso sobre datos simulados
  y el acceso a cada módulo.
- **FR-028**: La página "01 · Introducción" MUST mostrar:
  - un selector de provincia;
  - la opción conteo o tasa;
  - el mapa interactivo con cantones coloreados y delitos simulados;
  - la explicación del sistema de coordenadas;
  - las 5 zonas con mayor tasa.
- **FR-029**: El tablero MUST usar solo funciones de `geoia` y funcionar sin clave de IA.

**Herramientas del agente** · *FR-030 ajustado: 4 herramientas (ver US9)*

- **FR-030**: MUST registrarse cinco herramientas:
  - `listar_provincias`;
  - `mostrar_mapa_provincia`;
  - `describir_capa`;
  - `tabla_frecuencias`;
  - `zonas_con_mayor_tasa`.

  Cada una tiene nombre en español, descripción sencilla, parámetros tipados con listas
  cerradas, validación y mensajes claros.

**Presentación**

- **FR-031**: La presentación MUST ser un único HTML, sin servidor ni internet, con el estilo del
  capítulo de RPubs. MUST incluir notas del expositor (tecla N), las imágenes incrustadas con
  fuente y licencia, y los conceptos antes del código.
- **FR-032**: Las imágenes MUST ser de dominio público (retrato y mapa de Snow, de Wikimedia
  Commons) o generadas por el curso con datos simulados. No se usan imágenes de la serie ni
  figuras con datos reales de delitos (regla 31).

**Calidad**

- **FR-033**: Cada función pública MUST tener prueba, y todas MUST pasar en Windows.
- **FR-034**: Una prueba de humo MUST verificar el tablero (portada y página) y que estén
  registradas las cinco herramientas.
- **FR-035**: El cuaderno MUST ejecutarse de principio a fin sin errores, sin GPU, con ninguna
  celda de más de 2 minutos, y MUST cerrar comparando las funciones de clase con `geoia`.
- **FR-036**: `CAMBIOS.md` MUST registrar la creación del módulo 01.

### Ajustes de código respecto al borrador del guion

Ejemplos verificados en Windows con Python 3.14 (shapely 2.2, geopandas 1.2, folium 0.20).

| Borrador | Ajuste | Motivo |
|---|---|---|
| Polígono EPN con 4 vértices y "# … completar" | Polígono completo de 10 vértices del script de referencia | El borrador no corría tal cual. El polígono completo es válido y mide ≈ 395 700 m² |
| `MultiPoint` de 3 cafeterías aproximadas | Las 8 cafeterías exactas; la envolvente convexa da 5 vértices | Coherencia con el ejemplo guía |
| "Una línea abierta no puede ser polígono" | Función del curso `crear_poligono` que exige el cierre | shapely cierra el anillo solo y no habría error que mostrar |
| Distorsión "del orden de medio por ciento" | Medida con pyproj: 0,06 % (Quito), 0,46 % (Amazonía este), 1,36 % (Galápagos) | Dato exacto, y Galápagos no estaba en el guion |
| `zona.explore(...)` + `folium.Marker([lat, lon])` | Sin cambios: funciona | Verificado |
| `set_crs` y `to_crs` | En el paquete se llaman `asignar_crs` y `cambiar_crs` (regla 7); el cuaderno muestra ambos nombres | Nombres en español |
| Mapas de delitos y burbujas de Argentina | Rehechos con delitos y estaciones simuladas | Regla 31 y guion §7 |

### Key Entities *(include if feature involves data)*

- **Cafetería simulada**: nombre A–H, ubicación, ganancia simulada.
- **Zona EPN**: polígono de 10 vértices y marcador "Se venden Poliburgers".
- **Límite administrativo del INEC**: provincia, cantón o parroquia, con código jerárquico y
  polígono.
- **Población simulada**: habitantes por parroquia; se agrega a cantón y provincia.
- **Delito simulado**: punto con categoría, tipo, fecha y parroquia, cantón y provincia.
- **Tasa por zona**: zona, delitos, población, tasa por 100 000 y aviso.
- **Estación de lluvia simulada**: punto y lluvia medida.
- **Muestra Meuse**: punto con concentraciones de metales, elevación y distancia al río.
- **Imagen de dominio público**: archivo, descripción, fuente y licencia.
- **Herramienta del agente**: nombre, descripción, parámetros y función que envuelve.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: La instalación y la verificación terminan sin errores en menos de 15 minutos; la
  verificación sola tarda menos de 1 minuto.
- **SC-002**: El cuaderno se ejecuta completo sin errores, sin celdas de más de 2 minutos.
- **SC-003**: El 100 % de las funciones públicas tienen prueba y el 100 % de las pruebas pasan
  en Windows.
- **SC-004**: El mapa de una provincia aparece en el tablero en menos de 5 segundos.
- **SC-005**: Las cinco herramientas responden bien al 100 % de los casos válidos y con un
  mensaje claro al 100 % de los inválidos.
- **SC-006**: La presentación abre sin servidor ni internet; el 100 % de las imágenes muestra su
  fuente y licencia, y el 100 % de los temas del guion tiene notas del expositor.
- **SC-007**: Ninguna aparición de EPSG:32317 ni EPSG:32617 en el código del módulo.
- **SC-008**: Ninguna figura del módulo usa datos reales de delitos; el 100 % de las figuras
  con datos simulados dice "simulado".
- **SC-009**: Al terminar la clase, al menos el 80 % de los participantes resuelve sin ayuda un
  ejercicio final:
  - crear un polígono;
  - asignar y transformar su sistema de coordenadas;
  - medir su área en metros;
  - guardarlo en GeoPackage;
  - calcular una tasa por 100 000.
- **SC-010**: Al terminar la clase, al menos el 80 % de los participantes clasifica
  correctamente cinco ejemplos nuevos en los tres tipos de datos espaciales.

## Assumptions

- **Nombre del módulo**: pasa a ser "Introducción a la geoanalítica con Python", como en el
  guion. Los archivos usan `01_introduccion` (cuaderno, página, presentación) y el paquete
  `geoia/introduccion.py`. La carpeta de la especificación conserva su nombre.
- **Referencias**: el script de R está en `referencias/r/1_Introduccion/1. Introducción.R` (solo
  inspiración); de ahí salen las coordenadas de las cafeterías y de la Zona EPN. El capítulo de
  RPubs da el estilo visual; el guion corrige y reemplaza su texto.
- **Figuras de la tesis**: `Mapa ecuador poligonos.jpg` y `mapa quito puntos.jpg` usan datos
  reales de delitos. No se muestran; se rehacen con datos simulados en el mismo estilo. Por eso
  ya no hace falta la cita completa de la tesis para este módulo.
- **Imágenes de Snow**: el retrato y el mapa del cólera se descargan una vez desde Wikimedia
  Commons (dominio público), se guardan en `referencias/r/1_Introduccion/` con su ficha de fuente
  y licencia, y se incrustan en la presentación.
- **Población simulada**: es simulada, no del censo, para cumplir la regla 8. Usa más población
  en las parroquias cabecera (código terminado en 50) y en los cantones Quito y Guayaquil.
- **Volumen de delitos**: 10 000 delitos simulados, para que haya tasas significativas por
  cantón. El mapa del tablero agrupa los puntos para mantenerse rápido.
- **Datos de `Data Points/`**: la constitución los permite (recolectados manualmente por el
  autor), pero este módulo no los usa: el guion pide datos simulados.
- **Capas de SEMPLADES**: disponibles para módulos posteriores; no se usan aquí.
- **Mapa base**: OpenStreetMap requiere internet; la presentación no depende de él.
- **Chat**: se activa en el módulo 04; aquí las herramientas se prueban llamándolas
  directamente.
- **Piezas comunes creadas por este módulo**: `requirements.txt`, comando de verificación,
  portada del tablero, `CAMBIOS.md` e índice de presentaciones.
