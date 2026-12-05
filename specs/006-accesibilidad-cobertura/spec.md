# Feature Specification: Módulo 06 · Accesibilidad y cobertura

**Feature Branch**: `006-accesibilidad-cobertura` (no se crea rama; el trabajo sigue en `master`)

**Created**: 2026-12-05

**Status**: Draft

**Input**:
- **Contenido oficial**: `docs-MdRuta/modulos-06-10.md`, sección "Módulo 6", puntos 6.1 a 6.5
  (regla 39). Se absorbe completo, incluidas las notas para el expositor.
- **Pensum**: red vial, ruta más corta, isócronas, población cubierta y zonas desatendidas.
  Herramientas nuevas: `ruta_mas_corta`, `isocrona`, `poblacion_cubierta` y
  `zonas_desatendidas` (regla 22.1).
- **Material en R**: ninguno; el módulo es nuevo.
- **Decisiones del autor (5 dic)**:
  - **Población**: la del Censo 2022 del INEC por **sector censal**, en Quito urbano, preparada
    una sola vez por el autor. Si el INEC no la entrega en un formato utilizable, se usa
    población simulada, rotulada como tal.
  - **Zona**: Quito urbano completo (parroquia INEC 170150), con redes para caminar y para auto.
    Si una función pasa de 2 minutos, se recorta la zona.
  - **Agente**: las 4 herramientas van a un especialista nuevo, "accesibilidad".
  - **Google**: opcional y con clave propia. Compara la misma ruta con y sin tráfico, como
    texto y tabla, sin dibujarla sobre OpenStreetMap (regla 8.2).

**Hilo conductor**: "¿A quién le queda cerca el servicio y a quién no?"

> **Gancho:** "En línea recta, mi casa está a 500 metros del trabajo. Por las calles de Quito,
> con una quebrada en medio, está a 25 minutos. La línea recta es la distancia de los pájaros;
> nosotros caminamos."

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: terminó los módulos 01 a 05.
- **Gerente**: usa el tablero y el chat.
- **Expositor**: el autor.

### User Story 1 - La red vial: calles que se pueden recorrer (Priority: P1)

En el módulo 02 las vías eran líneas para dibujar. Ahora el participante las ve como una
**red**:

| Pieza | Qué es | Ejemplo |
|---|---|---|
| Nodo | Una esquina | Amazonas y Naciones Unidas |
| Arista | El tramo de calle entre dos esquinas | La Amazonas entre esas dos esquinas |
| Peso | Lo que cuesta recorrer una arista | 120 m o 2 minutos |
| Grafo | El conjunto de nodos y aristas | Todas las calles de Quito urbano |

Hay dos redes: **a pie** (4,5 km/h) y **en auto** (velocidad por tipo de vía, sin tráfico). Las
redes se descargan **una sola vez** y en clase se leen del disco. Se recuerda la línea de igual
distancia caminando de John Snow (1854): es lo que se calcula hoy.

**Why this priority**: sin la red no hay rutas, isócronas ni cobertura.

**Independent Test**: las dos redes se cargan desde el disco, sin internet, y se informa su
número de nodos y aristas y su extensión.

**Acceptance Scenarios**:

1. **Given** las redes guardadas, **When** se cargan, **Then** se informan nodos, aristas y
   kilómetros de calle de cada una, en menos de 2 minutos.
2. **Given** la red en auto, **When** se revisan sus tramos, **Then** cada tramo tiene longitud
   en metros y tiempo de viaje en minutos. Se advierte que **no hay tráfico** y que los tiempos
   son optimistas.
3. **Given** que faltan las redes, **When** se intenta usarlas, **Then** el mensaje explica que
   las genera el autor con su script de descarga única.

---

### User Story 2 - Ruta más corta y más rápida entre dos puntos (Priority: P1)

El participante elige dos puntos (o dos direcciones del catálogo del módulo 03). El curso
busca la esquina más cercana a cada uno y pide a la red el camino de menor peso:
- **ruta más corta** si el peso son metros;
- **ruta más rápida** si son minutos.

Se compara con la **línea recta**: la diferencia es el argumento de todo el módulo.

**Why this priority**: es la operación básica de la red y la primera herramienta del agente.

**Independent Test**: para un par conocido de puntos en Quito, la ruta por la red es más larga
que la línea recta, y el tiempo a pie es mayor que el tiempo en auto.

**Acceptance Scenarios**:

1. **Given** dos puntos dentro de Quito urbano, **When** se calcula la ruta a pie, **Then** se
   obtienen los metros por la red, los minutos, los metros en línea recta y el cociente
   red / recta. La ruta se dibuja sobre el mapa.
2. **Given** el mismo par, **When** se calcula en auto por distancia y por tiempo, **Then** se ve
   si la más corta y la más rápida son distintas.
3. **Given** un punto fuera de la zona (por ejemplo, Guayaquil), **When** se pide la ruta,
   **Then** se explica que está fuera de la red disponible.
4. **Given** una clave de Google, **When** se compara la ruta en auto, **Then** se muestran los
   minutos de OpenStreetMap (sin tráfico) y los de Google (con tráfico) en una tabla, sin dibujar
   la ruta de Google.

---

### User Story 3 - Isócronas: lo alcanzable en X minutos (Priority: P1)

Una **isócrona** es la mancha de todo lo alcanzable en el mismo tiempo desde un punto. A
diferencia del buffer del módulo 02, sigue las calles: se estira por las avenidas y se corta en
las quebradas.

El participante calcula anillos de 5, 10 y 15 minutos desde una UPC o un hospital, y compara
la forma de dibujarla:
- envolvente convexa (exagera);
- envolvente cóncava;
- buffer pequeño alrededor de las calles alcanzadas.

**Why this priority**: es la idea central del módulo y la base de la cobertura.

**Independent Test**: la isócrona de 15 minutos contiene a la de 10, que contiene a la de 5. Su
área es menor que la del buffer circular equivalente (misma velocidad × tiempo).

**Acceptance Scenarios**:

1. **Given** una UPC y 5, 10 y 15 minutos a pie, **When** se calculan, **Then** se dibujan tres
   anillos anidados con su área en km².
2. **Given** la misma isócrona dibujada de tres formas, **When** se comparan, **Then** se ve que
   la convexa rellena zonas a las que no se llega.
3. **Given** el buffer circular de 15 minutos a 4,5 km/h (1 125 m), **When** se compara con la
   isócrona, **Then** se informa cuánta área "promete" el círculo y no se alcanza.

---

### User Story 4 - Población cubierta y zonas desatendidas (Priority: P1)

Se juntan isócronas de X minutos alrededor de **todas** las UPC (u hospitales) con la población
del Censo 2022 por sector censal. Responde dos preguntas:
1. ¿Qué **porcentaje** de la población de Quito urbano queda a X minutos de un servicio?
2. ¿Qué **zonas** quedan desatendidas, es decir, tienen mucha gente sin cobertura?

**Why this priority**: es la pregunta de negocio del módulo: "hay 40 000 personas a más de 15
minutos de una UPC" es mejor argumento que "necesitamos otra UPC".

**Independent Test**: la población cubierta más la no cubierta suman la población total de
Quito urbano, y la cobertura crece (o se mantiene) al aumentar los minutos.

**Acceptance Scenarios**:

1. **Given** las UPC y 15 minutos a pie, **When** se calcula la cobertura, **Then** se informan
   la población cubierta, la no cubierta y el porcentaje, con la fuente de la población.
2. **Given** un sector cubierto en parte por las isócronas, **When** se reparte su población,
   **Then** se asume que la población cubierta es proporcional al área cubierta, y el supuesto
   se dice en voz alta (la gente no vive repartida de forma pareja).
3. **Given** el resultado, **When** se piden las zonas desatendidas, **Then** se listan y se
   dibujan en un coroplético las 10 zonas con más población sin cobertura.
4. **Given** 5, 10 y 15 minutos, **When** se comparan, **Then** la cobertura nunca baja al
   aumentar el tiempo.

---

### User Story 5 - Herramientas y especialista "accesibilidad" (Priority: P1)

El agente gana un especialista nuevo, **"accesibilidad"**, con 4 herramientas de solo lectura:
`ruta_mas_corta`, `isocrona`, `poblacion_cubierta` y `zonas_desatendidas`. El coordinador
reparte entre "datos y mapas" y "accesibilidad" sin que se lo reescriba. Las preguntas del
conjunto de evaluación crecen con una pregunta por herramienta nueva.

**Why this priority**: lo exige la regla 22.1 y muestra en clase para qué sirve el equipo.

**Independent Test**: sin clave, las herramientas responden con datos válidos y con mensajes
claros ante datos inválidos. Con clave, la evaluación sigue en 85 % o más con las preguntas
nuevas.

**Acceptance Scenarios**:

1. **Given** "¿Cuánta gente vive a menos de 15 minutos caminando de una UPC en Quito?", **When**
   la recibe el coordinador, **Then** la delega en "accesibilidad", que usa
   `poblacion_cubierta`, y la cifra sale de la herramienta.
2. **Given** "Muéstrame la isócrona de 10 minutos desde el hospital Metropolitano", **When** se
   responde, **Then** el mapa llega al chat por el almacén del módulo 05.
3. **Given** parámetros inválidos (minutos negativos, servicio inexistente), **When** se invoca
   una herramienta, **Then** responde con un mensaje que dice los valores válidos.

---

### User Story 6 - Página del tablero (Priority: P2)

Una página **"Accesibilidad"** en la sección Análisis permite:
- elegir un servicio (UPC, hospitales, colegios), un modo (a pie o en auto) y los minutos;
- ver el mapa de cobertura (isócronas y zonas desatendidas);
- ver los indicadores: población cubierta, no cubierta y porcentaje;
- calcular una ruta entre dos puntos elegidos.

**Independent Test**: la página carga, y al cambiar los minutos cambian el mapa y los
indicadores. Sin las redes o sin la población, muestra el aviso.

**Acceptance Scenarios**:

1. **Given** UPC, a pie y 15 minutos, **When** se abre la página, **Then** se ven el mapa y la
   cobertura en menos del tiempo de respuesta acordado (con caché).
2. **Given** que faltan los datos preparados, **When** se abre, **Then** se muestra un aviso
   claro y la página no falla.

---

### User Story 7 - Cuaderno, ejercicios, taller y presentación (Priority: P1)

El cuaderno sigue la convención vigente:
- código y práctica, con una definición mínima por concepto;
- tabla de librerías en §0;
- "Manos a la obra" (en casa) con paso a paso;
- un taller con revisión automática y su cuaderno de soluciones.

La presentación usa el estilo común y lleva un chip de sección del cuaderno por lámina.

**Independent Test**: los dos cuadernos se ejecutan completos sin clave ni internet. En el de
soluciones, el taller da ✔.

**Acceptance Scenarios**:

1. **Given** cada sección del cuaderno, **When** termina, **Then** tiene un ejercicio que cambia
   valores en MAYÚSCULAS (servicio, minutos, modo, puntos).
2. **Given** el taller "¿Dónde pondría la próxima UPC?", **When** se revisa, **Then** responde
   ✔, ✘ o "pendiente" sin revelar el valor.
3. **Given** la presentación, **When** se abre, **Then** cada lámina indica su sección del
   cuaderno, y el problema del viajante se menciona como **fuera de alcance**.

---

### Edge Cases

- **Punto lejos de toda calle** (un parque grande o una quebrada): se usa la esquina más
  cercana y se informa la distancia hasta ella. Si pasa de 500 m, se avisa.
- **Origen y destino en partes de la red que no se conectan**: se informa "no hay camino por la
  red" en lugar de fallar.
- **Minutos fuera de rango**: se aceptan de 1 a 60. Fuera de ese rango, el mensaje dice el
  rango válido.
- **Servicio sin puntos en la zona**: se explica que no hay puntos.
- **Sectores censales con población cero o sin datos**: se mantienen con 0 y se informan.
- **La isócrona de muchas UPC a la vez tarda**: se calcula con caché o con un método de varios
  orígenes a la vez, y debe tardar menos de 2 minutos.
- **Sin clave de Google**: la comparación con tráfico dice "opcional: sin clave" y no falla.
- **Población del censo no disponible** (no se pudo preparar): todo funciona con la población
  simulada de respaldo, rotulada "simulado".

## Requirements *(mandatory)*

### Functional Requirements

**Red vial (6.1)**

- **FR-001**: El autor MUST descargar una sola vez, con un script, las redes a pie y en auto de
  Quito urbano y guardarlas en la carpeta del proyecto. En clase nada se descarga.
- **FR-002**: Cada tramo MUST tener longitud en metros y tiempo en minutos: a pie a 4,5 km/h y
  en auto según el tipo de vía. Se advierte que no hay tráfico.
- **FR-003**: Las redes MUST cargarse en menos de 2 minutos y guardarse en memoria para usos
  siguientes.

**Rutas (6.2)**

- **FR-004**: La ruta MUST calcularse entre las esquinas más cercanas a dos puntos y devolver:
  - metros por la red;
  - minutos;
  - metros en línea recta;
  - el cociente red / recta;
  - la distancia a cada esquina;
  - la ruta como línea para dibujar.
- **FR-005**: MUST poder pedirse la ruta más corta (metros) o la más rápida (minutos), a pie o en
  auto.
- **FR-006**: Un punto fuera de la red o sin camino MUST dar un mensaje claro.
- **FR-007**: Con clave de Google, MUST poder compararse la ruta en auto con Google (con
  tráfico) como tabla. Los resultados de Google no se guardan ni se dibujan sobre OpenStreetMap
  (regla 8.2), y las pruebas no lo consultan.

**Isócronas (6.3)**

- **FR-008**: MUST calcularse isócronas de 1 a 60 minutos desde un punto, a pie o en auto, y
  dibujarse con envolvente cóncava por defecto. MUST poder compararse con la convexa y con el
  buffer de calles.
- **FR-009**: Varios minutos desde el mismo punto MUST dar anillos anidados.
- **FR-010**: La isócrona MUST compararse con el buffer circular equivalente, en área (km²).

**Cobertura (6.4)**

- **FR-011**: La población por zona MUST salir del Censo 2022 del INEC por sector censal de Quito
  urbano, preparada una vez por el autor, con su fuente rotulada. Si no está disponible, se usa
  población simulada rotulada "simulado".
- **FR-012**: La cobertura MUST calcularse uniendo las isócronas de todos los puntos de un
  servicio y repartiendo la población de cada zona en proporción al área cubierta, con áreas en
  EPSG:32717. El supuesto MUST decirse.
- **FR-013**: MUST informarse la población cubierta, la no cubierta y el porcentaje. La suma
  MUST coincidir con el total.
- **FR-014**: Las zonas desatendidas MUST ordenarse por población sin cobertura y dibujarse en un
  coroplético.
- **FR-015**: La cobertura de un servicio para un tiempo y un modo MUST calcularse en menos de 2
  minutos (regla 16).

**Agente (6.5)**

- **FR-016**: MUST agregarse 4 herramientas de solo lectura (`ruta_mas_corta`, `isocrona`,
  `poblacion_cubierta` y `zonas_desatendidas`) con parámetros validados y listas cerradas
  (servicio, modo). Las de mapa devuelven resumen y resultado.
- **FR-017**: MUST crearse el especialista "accesibilidad" con esas 4 herramientas, registrado
  sin modificar el coordinador.
- **FR-018**: MUST agregarse al menos una pregunta por herramienta nueva al conjunto de
  evaluación.

**Tablero, cuaderno, presentación y calidad**

- **FR-019**: MUST agregarse la página "Accesibilidad" en la sección Análisis, y MUST pasar la
  revisión automática del módulo 04.
- **FR-020**: El cuaderno y su versión de soluciones MUST seguir la convención vigente y
  ejecutarse sin clave ni internet.
- **FR-021**: El taller MUST revisarse con ✔/✘/pendiente.
- **FR-022**: La presentación MUST cubrir 6.1 a 6.4, con el estilo común. El problema del
  viajante y la optimización de rutas MUST aparecer como fuera de alcance.
- **FR-023**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01 a
  06 y todos los cuadernos MUST pasar.
- **FR-024**: `CAMBIOS.md` MUST registrar el módulo, la preparación de datos del censo y
  cualquier librería nueva (regla 14).

### Key Entities *(include if feature involves data)*

- **Red vial**: nodos (esquinas con su punto) y aristas (tramos con metros y minutos), por modo.
- **Ruta**: origen, destino, modo, criterio (corta o rápida), metros, minutos, metros en línea
  recta, cociente y línea.
- **Isócrona**: origen, modo, minutos, polígono, área en km² y método de dibujo.
- **Zona de población**: código del sector censal (texto), población, área y fuente.
- **Cobertura**: servicio, modo, minutos, población cubierta, no cubierta, porcentaje y zonas con
  su población sin cobertura.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Cargar las redes, una ruta o una isócrona: cada operación tarda menos de 2
  minutos. Con la red en memoria, una ruta tarda menos de 5 s.
- **SC-002**: La cobertura de un servicio (todas sus UPC u hospitales) para 15 minutos se
  calcula en menos de 2 minutos.
- **SC-003**: Población cubierta más no cubierta es igual al total de Quito urbano, con una
  diferencia de menos de 1 persona.
- **SC-004**: En el 100 % de los casos de prueba, la ruta por la red es igual o más larga que la
  línea recta, y las isócronas de más minutos contienen a las de menos.
- **SC-005**: Con clave, la evaluación del agente se mantiene en 85 % o más con las preguntas
  nuevas.
- **SC-006**: El 100 % de las pruebas de los módulos 01 a 06 pasa en Windows sin internet ni
  clave.
- **SC-007**: Al terminar la clase, al menos el 80 % de los participantes sabe explicar por qué
  una isócrona es más útil que un buffer para medir cercanía.

## Assumptions

- **Población**: el INEC publica la cartografía de sectores censales 2022 (un servicio de mapas
  que entrega GeoJSON) y la base del censo a nivel de persona, con códigos que coinciden con esa
  cartografía. El autor suma la población por sector **una sola vez**, con un script, y deja en
  la carpeta del proyecto solo los sectores de Quito urbano con su población total. Esto
  cumple la regla 8: es población oficial del INEC, agregada, sin datos de personas. El plan
  verifica el tamaño, los tiempos y si el resultado se puede versionar. Si no es viable, se usa
  población simulada.
- **Redes**: de OpenStreetMap con `osmnx` 2.1.1 (ya en la lista), descargadas por el autor una
  vez. El plan mide su tamaño en disco y en memoria.
- **Servicios**: UPC, hospitales y colegios de OpenStreetMap ya descargados en el módulo 02. Las
  UPC de OpenStreetMap pueden estar incompletas; se dice en clase.
- **Velocidades**: a pie 4,5 km/h; en auto, las que asigna `osmnx` por tipo de vía. Sin tráfico.
- **Google**: opcional, con la clave propia y solo para comparar rutas en auto.
- **Fuera de alcance**: el problema del viajante, la optimización de rutas de reparto y la
  ubicación óptima de servicios (investigación de operaciones). El taller pide **proponer** una
  ubicación con criterio, no optimizarla.
