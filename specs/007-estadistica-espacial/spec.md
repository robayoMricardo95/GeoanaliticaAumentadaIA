# Feature Specification: Módulo 07 · Estadística espacial

**Feature Branch**: `007-estadistica-espacial` (no se crea rama; el trabajo sigue en `master`)

**Created**: 2026-12-05

**Status**: Draft

**Input**:
- **Contenido oficial**: `docs-MdRuta/Módulos 6 a 10 — Análisis espacial avanzado con Python.md`,
  sección "Módulo 7", puntos 7.1 a 7.6, y el calendario del día 7 (2 h 30). Se absorbe
  completo, incluidas las notas para el expositor (regla 39).
- **Pensum**: escala y autocorrelación, matriz de pesos espaciales, I de Moran, LISA y
  Getis-Ord, y grupos de puntos con HDBSCAN. Herramientas nuevas: `moran_global`,
  `zonas_calientes` y `clusters_puntos` (regla 22.1).
- **Material en R**: `referencias/r/6_7_8_9_10_analitica/Estadistica espacial.R` y los blogs
  "Análisis exploratorio" y "Autocorrelación espacial" del autor, con las correcciones del
  insumo (§11.1).
- **Decisiones del autor (5 dic)**:
  - **Zonas y variable**: tasa de incidentes simulados por 100 000 habitantes por **parroquia**
    de Ecuador continental. La población es la del **Censo 2022 del INEC por parroquia**,
    preparada con el script reutilizable del módulo 06, ampliado a todo el país.
  - **Dato real**: densidad de población (personas por km²) por sector censal de Quito urbano,
    que ya está en el repositorio. Sirve también para mostrar el efecto de la escala.
  - **Puntos**: HDBSCAN sobre los incidentes simulados de Quito urbano (parroquia 170150), sin
    los puntos imputados.
  - **Agente**: las 3 herramientas van a un especialista nuevo, "estadística espacial".

**Hilo conductor**: "¿Los delitos se agrupan de verdad o es casualidad?"

> **Gancho:** "Moran es el detector de mentiras del mapa: el mapa dice que hay un patrón; Moran
> dice si es verdad o si tu cerebro está viendo caras en las nubes."

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: terminó los módulos 01 a 06.
- **Gerente**: usa el tablero y el chat.
- **Expositor**: el autor.

### User Story 1 - Escala y autocorrelación: el patrón depende de cómo se mire (Priority: P1)

El participante ve que la **escala se elige y se dice**. Con un dato real, la densidad de
población de Quito urbano, compara el mismo fenómeno por sector censal y por zona censal. La
autocorrelación es la primera ley de Tobler hecha número:

| Tipo | Qué pasa | Ejemplo |
|---|---|---|
| Positiva | Lo alto rodeado de alto | Densidad de población en barrios vecinos |
| Negativa | Lo alto rodeado de bajo, como un tablero de ajedrez | Árboles grandes separados por la competencia |
| Ninguna | Los valores no dependen de los vecinos | Lanzar arroz al piso |

Se recuerda el problema de la unidad de área modificable del módulo 02 (provincia frente a
subcircuito) y el ejemplo de los árboles, donde la escala **cambia el signo**.

**Why this priority**: sin entender escala y autocorrelación, Moran es un número sin sentido.

**Independent Test**: un patrón simulado agrupado, uno en tablero de ajedrez y uno al azar dan
autocorrelación positiva, negativa y cercana a cero, respectivamente. La densidad real de Quito
da autocorrelación positiva tanto por sector como por zona, con valores distintos.

**Acceptance Scenarios**:

1. **Given** tres patrones simulados en una malla (agrupado, ajedrez y al azar), **When** se
   mide su autocorrelación, **Then** el signo coincide con el tipo de patrón.
2. **Given** la densidad de población de Quito urbano, **When** se calcula por sector y por zona
   censal, **Then** se informan los dos valores y se explica por qué difieren.

---

### User Story 2 - ¿Quién es mi vecino? Matriz de pesos espaciales (Priority: P1)

Para comparar un lugar con sus vecinos, primero se decide **quién es vecino**:

| Criterio | Regla | Como en el ajedrez |
|---|---|---|
| Torre | Comparte un lado | La torre se mueve en línea recta |
| Alfil | Comparte solo una esquina | El alfil se mueve en diagonal |
| Reina | Comparte un lado o una esquina | La reina hace las dos cosas |
| K vecinos | Los k centros más próximos | Cada uno tiene exactamente k amigos |
| Distancia | Todos a menos de X metros | Los que viven en mi radio |

El participante arma las matrices de pesos de las parroquias y compara cuántos vecinos tiene
cada una, el porcentaje de pesos no nulos y las **islas** (zonas sin vecinos). Los pesos se
estandarizan por filas: cada vecino pesa 1 dividido para el número de vecinos.

**Why this priority**: todas las pruebas de los US 3 y 4 dependen de esta decisión.

**Independent Test**: en una malla pequeña hecha a mano, torre, alfil y reina dan el número de
vecinos esperado. En las parroquias se informa el resumen de cada criterio y la lista de islas.

**Acceptance Scenarios**:

1. **Given** una malla regular de 3 × 3, **When** se arman torre, alfil y reina, **Then** la
   celda central tiene 4, 4 y 8 vecinos, y las esquinas 2, 1 y 3.
2. **Given** las parroquias de Ecuador continental, **When** se arma la matriz por distancia con
   un radio pequeño, **Then** se listan las islas y se explica qué hacer con ellas.
3. **Given** cualquier criterio, **When** se estandariza por filas, **Then** los pesos de cada
   zona con vecinos suman 1.

---

### User Story 3 - Autocorrelación global: el I de Moran (Priority: P1)

El **I de Moran** resume en un número si los vecinos se parecen (de -1, ajedrez, a +1, todo
agrupado). Viene con una prueba por **permutaciones**: se reordenan los valores al azar muchas
veces y se ve si el valor observado pudo salir por casualidad. La prueba es de **una cola**
(solo busca agrupamiento), como en el script de R.

El **diagrama de dispersión de Moran** lo muestra: valor de cada zona frente al promedio de sus
vecinos.

Se calcula sobre la **tasa** por 100 000 habitantes, no sobre conteos: con conteos, Moran
detecta dónde vive la gente.

**Why this priority**: es la respuesta directa a la pregunta del módulo.

**Independent Test**: la tasa de incidentes simulados por parroquia da un I de Moran con su
p-valor; el conteo da otro valor, y la diferencia se explica.

**Acceptance Scenarios**:

1. **Given** la tasa de incidentes simulados por parroquia, **When** se calcula Moran con 999
   permutaciones, **Then** se informan I, el valor esperado bajo azar, el p-valor y una frase en
   español sencillo.
2. **Given** el mismo cálculo con conteos, **When** se compara, **Then** se muestra la diferencia
   y por qué se usa la tasa.
3. **Given** el diagrama de Moran, **When** se dibuja, **Then** se ven los cuatro cuadrantes y la
   recta cuya pendiente es I.
4. **Given** un tipo de delito y un criterio de vecinos, **When** se cambian, **Then** el
   resultado cambia y se informa con qué criterio se calculó.

---

### User Story 4 - Zonas calientes: LISA y Getis-Ord (Priority: P1)

Moran dice **si** hay patrón; los indicadores locales dicen **dónde**:

| Grupo LISA | Significado | Lectura |
|---|---|---|
| Alto-Alto | Zona alta rodeada de altas | Zona caliente |
| Bajo-Bajo | Zona baja rodeada de bajas | Zona fría |
| Alto-Bajo | Zona alta rodeada de bajas | Atípico: algo pasa ahí |
| Bajo-Alto | Zona baja rodeada de altas | Atípico: isla tranquila |

Getis-Ord Gi* marca solo zonas calientes y frías. Como se hace una prueba por zona (más de
1 000 parroquias), unas 50 saldrían "significativas" por azar al 5 %: se muestra la corrección
por **tasa de falsos descubrimientos**.

**Why this priority**: es lo que el gerente usa para decidir dónde mirar.

**Independent Test**: cada parroquia cae en un solo grupo (o "no significativa"); con la
corrección, el número de zonas significativas baja o se mantiene.

**Acceptance Scenarios**:

1. **Given** la tasa por parroquia, **When** se calcula LISA, **Then** se obtiene un mapa con los
   cuatro grupos y "no significativa", y una tabla con cuántas parroquias hay en cada grupo.
2. **Given** el mismo cálculo, **When** se aplica la corrección de falsos descubrimientos,
   **Then** se informa cuántas zonas dejan de ser significativas.
3. **Given** Getis-Ord, **When** se compara con LISA, **Then** se ve que coinciden en las zonas
   calientes y frías, y que Getis-Ord no marca atípicos.

---

### User Story 5 - Grupos de puntos con HDBSCAN (Priority: P2)

Con los puntos, sin agregar por zonas, HDBSCAN encuentra **grupos densos** de cualquier forma,
decide cuántos hay y deja fuera el **ruido**. Se corre sobre los incidentes simulados de Quito
urbano, en metros, sin los puntos imputados del módulo 03. Se compara con el mapa de calor del
módulo 02 y se insiste: **un grupo no es una prueba**; HDBSCAN siempre encuentra algo.

**Why this priority**: cierra el "chisme" del mapa de calor del módulo 02, pero depende de que
Moran y LISA ya estén claros.

**Independent Test**: con puntos simulados en tres grupos más ruido, HDBSCAN encuentra tres
grupos y marca el ruido. En Quito, al cambiar el tamaño mínimo, cambia el número de grupos.

**Acceptance Scenarios**:

1. **Given** los incidentes de Quito urbano y un tamaño mínimo de grupo, **When** se ejecuta,
   **Then** se informan el número de grupos, cuántos puntos tiene cada uno y cuántos quedan como
   ruido, y se dibujan.
2. **Given** dos o tres tamaños mínimos, **When** se comparan, **Then** se ve cómo cambia el
   resultado.
3. **Given** puntos imputados al centroide, **When** se ejecuta, **Then** no se usan y se dice
   cuántos se excluyeron.

---

### User Story 6 - Herramientas y especialista "estadística espacial" (Priority: P1)

El agente gana un especialista nuevo, **"estadística espacial"**, con 3 herramientas de solo
lectura: `moran_global`, `zonas_calientes` y `clusters_puntos`. No solo devuelven el número:
lo explican en español sencillo ("I de Moran = 0,42, significativo: los robos simulados tienden
a agruparse en parroquias vecinas"). El coordinador reparte entre tres especialistas sin que
se lo reescriba.

**Why this priority**: lo exige la regla 22.1.

**Independent Test**: sin clave, las herramientas responden con datos válidos y con mensajes
claros ante datos inválidos. Con clave, la evaluación sigue en 85 % o más.

**Acceptance Scenarios**:

1. **Given** "¿Los robos a personas se agrupan en parroquias vecinas?", **When** la recibe el
   coordinador, **Then** la delega en "estadística espacial", que usa `moran_global`, y la
   respuesta cita I y el p-valor de la herramienta.
2. **Given** "¿Dónde están las zonas calientes de robos?", **When** se responde, **Then** el mapa
   LISA llega al chat.
3. **Given** parámetros inválidos (criterio de vecinos inexistente, tamaño mínimo menor que 2),
   **When** se invoca una herramienta, **Then** responde con los valores válidos.

---

### User Story 7 - Tablero, cuaderno, taller y presentación (Priority: P1)

- **Tablero**: página "Estadística espacial" en la sección Análisis. Se eligen el tipo de delito
  y el criterio de vecinos, y se ven el I de Moran, el diagrama, los mapas LISA y Getis-Ord.
- **Cuaderno**: sigue la convención vigente (tabla de librerías en §0, "Manos a la obra" en
  casa con paso a paso, taller con revisión automática y cuaderno de soluciones). Incluye las
  correcciones al script de R.
- **Presentación**: estilo común, un chip de sección del cuaderno por lámina y la regresión
  espacial como **fuera de alcance**.

**Why this priority**: son tres de las cinco piezas del módulo (regla 2).

**Independent Test**: la página carga y responde al cambiar el delito y los vecinos. Los dos
cuadernos se ejecutan completos sin clave ni internet; en el de soluciones, el taller da ✔.

**Acceptance Scenarios**:

1. **Given** la página, **When** se cambia el criterio de vecinos, **Then** cambian el I de Moran
   y los mapas.
2. **Given** cada sección del cuaderno, **When** termina, **Then** tiene un ejercicio que cambia
   valores en MAYÚSCULAS (delito, criterio de vecinos, k, tamaño mínimo).
3. **Given** el taller, **When** se revisa, **Then** responde ✔, ✘ o "pendiente" sin revelar el
   valor.

---

### User Story 8 - El Ecuador real: emergencias del ECU 911 (Priority: P1)

*Agregada el 5 dic a pedido del autor.* Además de los incidentes simulados, el módulo prueba el
método con **datos reales y abiertos**: las emergencias que coordinó el ECU 911 en 2022 (licencia
CC-BY), contadas por parroquia, con la población del Censo 2022. Se ve cómo se comportan Moran y
LISA con el país de verdad, y qué sesgos trae el dato real (alertas atendidas, no delitos; el
denominador residente frente a la gente que pasa; zonas frías que pueden ser silencio).

**Why this priority**: sin datos reales, el curso solo muestra casos ideales; el autor quiere que
se vea la verdad del país.

**Independent Test**: el conteo de 2022 suma 3 629 882 emergencias (la prensa reportó 3 630 978);
todas las categorías tienen I de Moran positivo y significativo; la violencia intrafamiliar y
contra la mujer es la más agrupada.

**Acceptance Scenarios**:

1. **Given** el script reutilizable, **When** se ejecuta para un año, **Then** baja los meses del
   portal de datos abiertos a una carpeta temporal y guarda solo el conteo por parroquia,
   servicio y subtipo, con su `fuente.md`.
2. **Given** una categoría (seguridad, robos, violencia, tránsito o sanitaria), **When** se
   calcula su tasa por 1 000 habitantes, **Then** Moran, LISA y Getis-Ord funcionan igual que con
   los simulados y el resultado se rotula "real" con su fuente.
3. **Given** el robo simulado y el real, **When** se comparan, **Then** se ve una tabla con los dos
   I de Moran.

---

### Edge Cases

- **Galápagos**: no tiene vecinos por contigüidad con el continente. Se excluye del análisis por
  parroquia y se dice.
- **Islas por distancia**: con un radio pequeño, algunas parroquias quedan sin vecinos. Se
  listan, se avisa y no entran en Moran ni en LISA.
- **Parroquias sin población o sin unir**: 11 parroquias del Censo 2022 (89 377 personas) no
  tienen polígono en los límites del INEC 2012, y 9 polígonos no tienen población. Se informan
  como "sin unir" y quedan fuera de la tasa.
- **Tasa inestable**: parroquias con muy poca población dan tasas extremas. Se dice en clase y
  se muestra cuántas tienen menos de 1 000 habitantes.
- **Tipo de delito con muy pocos casos**: si casi todas las tasas son cero, Moran no es
  informativo; se avisa.
- **HDBSCAN sin grupos** (tamaño mínimo muy grande): se informa "0 grupos, todo es ruido".
- **Tamaño mínimo fuera de rango**: se aceptan de 2 a 500; fuera de ese rango, mensaje claro.
- **Sin la población por parroquia** (archivo borrado): el mensaje dice qué script la genera.

## Requirements *(mandatory)*

### Functional Requirements

**Datos (insumos reutilizables)**

- **FR-001**: El script de preparación del censo MUST poder generar la población del Censo 2022
  por **parroquia** para todo el país, con su `fuente.md`, y MUST seguir sirviendo para sectores
  de cualquier zona. El catálogo de fuentes MUST describir el nuevo producto.
- **FR-002**: La población por parroquia MUST unirse a los límites por el código DPA de 6
  dígitos, como texto, e informar las parroquias sin unir.

**Escala, vecinos y autocorrelación (7.1–7.3)**

- **FR-003**: MUST poder calcularse la tasa de incidentes simulados por 100 000 habitantes por
  parroquia de Ecuador continental, en total o por tipo de delito.
- **FR-004**: MUST poder calcularse la densidad de población por sector y por zona censal de
  Quito urbano, con el área medida en EPSG:32717.
- **FR-005**: MUST poder armarse la matriz de pesos con los criterios torre, reina, k vecinos y
  distancia (en metros), y en una malla de ejemplo también alfil. Cada matriz MUST informar el
  promedio, mínimo y máximo de vecinos, el porcentaje de pesos no nulos y las islas.
- **FR-006**: Los pesos MUST estandarizarse por filas por defecto.
- **FR-007**: MUST calcularse el I de Moran global con 999 permutaciones y semilla fija, y
  devolver I, el valor esperado, el p-valor de una cola y una interpretación en español.
- **FR-008**: MUST dibujarse el diagrama de dispersión de Moran.
- **FR-009**: MUST poder generarse patrones simulados (agrupado, ajedrez y al azar) en una malla
  para mostrar los tres tipos de autocorrelación.

**Indicadores locales y puntos (7.4–7.5)**

- **FR-010**: MUST calcularse LISA con los cuatro grupos y "no significativa", con nivel 0,05 por
  defecto y opción de corrección por tasa de falsos descubrimientos.
- **FR-011**: MUST calcularse Getis-Ord Gi* con zonas calientes, frías y no significativas.
- **FR-012**: MUST dibujarse los mapas LISA y Getis-Ord con colores fijos por grupo y leyenda.
- **FR-013**: MUST poder agruparse los incidentes de Quito urbano con HDBSCAN, en metros, sin
  puntos imputados, con tamaño mínimo configurable (2 a 500). MUST informar grupos, puntos por
  grupo y ruido, y dibujarlos.
- **FR-014**: Cada función MUST tardar menos de 2 minutos en una laptop sin GPU.

**Agente (7.6)**

- **FR-015**: MUST agregarse 3 herramientas de solo lectura (`moran_global`, `zonas_calientes` y
  `clusters_puntos`) que respondan con una explicación en español y, cuando aplique, un mapa.
- **FR-016**: MUST crearse el especialista "estadística espacial" con esas 3 herramientas,
  registrado sin modificar el coordinador.
- **FR-017**: MUST agregarse al menos una pregunta por herramienta nueva al conjunto de
  evaluación.

**Tablero, cuaderno, presentación y calidad**

- **FR-018**: MUST agregarse la página "Estadística espacial" en la sección Análisis, y MUST
  pasar la revisión automática del módulo 04.
- **FR-019**: El cuaderno y su versión de soluciones MUST seguir la convención vigente y
  ejecutarse sin clave ni internet.
- **FR-020**: El cuaderno MUST mostrar las correcciones al script de R (§11.1 del insumo) que
  aplican al módulo: torre y reina por fronteras compartidas (no con KNN), distancias en metros
  (no en grados), prueba de una cola y tasas en lugar de conteos.
- **FR-021**: El taller MUST revisarse con ✔/✘/pendiente sin revelar el valor.
- **FR-022**: La presentación MUST cubrir 7.1 a 7.5 con el estilo común, y la regresión espacial
  (rezago y error) MUST aparecer como fuera de alcance.
- **FR-023**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01 a
  07 y todos los cuadernos MUST pasar.
- **FR-024**: `CAMBIOS.md` MUST registrar el módulo y la ampliación del script del censo.

### Key Entities *(include if feature involves data)*

- **Población por parroquia**: código de parroquia (6 dígitos, texto), población del Censo 2022
  y origen.
- **Tasa por zona**: zona, incidentes, población, tasa por 100 000 habitantes y tipo de delito.
- **Matriz de pesos**: criterio, parámetro (k o metros), vecinos por zona, islas y porcentaje de
  pesos no nulos.
- **Resultado de Moran**: variable, nivel, criterio, I, valor esperado, p-valor, permutaciones e
  interpretación.
- **Resultado local**: zona, valor, grupo (LISA o Getis-Ord), p-valor y si sigue significativa
  tras la corrección.
- **Grupo de puntos**: etiqueta (-1 = ruido), número de puntos y su ubicación.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Moran, LISA o Getis-Ord sobre las parroquias, con 999 permutaciones, tardan menos
  de 2 minutos cada uno; en el tablero, con caché, la respuesta a un cambio tarda menos de 10 s.
- **SC-002**: En el 100 % de los casos de prueba con patrones simulados, el signo del I de Moran
  coincide con el patrón (agrupado, ajedrez o al azar).
- **SC-003**: En la malla de prueba, torre, alfil y reina dan exactamente el número de vecinos
  esperado en el 100 % de las celdas.
- **SC-004**: La población por parroquia suma el total del Censo 2022 (16 938 986), contando las
  parroquias sin unir por separado.
- **SC-005**: Con clave, la evaluación del agente se mantiene en 85 % o más con las preguntas
  nuevas.
- **SC-006**: El 100 % de las pruebas de los módulos 01 a 07 pasa en Windows sin internet ni
  clave.
- **SC-007**: Al terminar la clase, al menos el 80 % de los participantes sabe explicar la
  diferencia entre "el mapa muestra un patrón" y "el patrón es significativo".

## Assumptions

- **Población por parroquia**: se obtiene de la misma base del Censo 2022 por sector que ya usa
  el script del módulo 06 (sumando por provincia, cantón y parroquia). Se verificó: 1 042
  parroquias y 16 938 986 personas; con los límites del INEC 2012 se unen todas salvo 11 nuevas
  (89 377 personas). El resultado, una tabla pequeña sin datos de personas, se versiona.
- **Incidentes**: los simulados del módulo 02, con su código de parroquia. Los puntos imputados
  del módulo 03 se excluyen de HDBSCAN.
- **Ecuador continental**: Galápagos queda fuera del análisis por parroquia porque no tiene
  vecinos por contigüidad.
- **Librerías**: `libpysal`, `esda` y `scikit-learn` ya están fijadas en la lista del curso; no
  se agrega ninguna.
- **Alfil**: se muestra solo en la malla de ejemplo, porque en mapas reales casi no existen
  zonas que solo compartan una esquina.
- **Fuera de alcance**: modelos de regresión espacial (rezago y error espacial), estadística
  espacio-temporal y patrones de puntos con funciones K de Ripley.
