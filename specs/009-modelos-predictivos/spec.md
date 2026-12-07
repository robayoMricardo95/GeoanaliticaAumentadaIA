# Feature Specification: Módulo 09 · Machine learning, deep learning y cierre

**Feature Branch**: `009-modelos-predictivos` (no se crea rama; el trabajo sigue en `master`)

**Created**: 2026-12-06

**Status**: Draft

**Input**:
- **Contenido oficial**: `docs-MdRuta/Módulos 6 a 10 — Análisis espacial avanzado con Python.md`,
  secciones 9.3 a 9.9 (el antiguo módulo 10 quedó dentro del 9), y el calendario del día 9. Se
  absorbe completo, incluidas las notas para el expositor (regla 39).
- **Es el último módulo**: el curso quedó en 9 módulos, uno por día.
- **Pensum**:
  - validación cruzada espacial, la nota honesta, con todos los modelos compitiendo;
  - Optuna para afinarlos;
  - SHAP para explicar los modelos de árboles;
  - una red neuronal simple como competidor más;
  - una red neuronal de grafos;
  - la demo final del producto y el cierre del curso.
- **Decisiones del autor (6 dic)**:
  - **Hilo principal con datos reales de Ecuador**: la tasa de emergencias del ECU 911 por
    parroquia (2022, ya en el repositorio), como **regresión**.
  - **Caso de negocio con ventas reales**: las ventas de licor por tienda del estado de Iowa (datos
    abiertos de EE. UU.), para responder "¿qué tienda vende más y por qué?". Va como apartado y en
    el taller.
  - **Agente**: un especialista nuevo, "modelos predictivos".

**Hilo conductor**: "¿Qué modelo gana con una nota honesta, por qué, y cómo queda el producto?"

> **Gancho:** "Es como tomar la prueba con el compañero de al lado: la nota sale altísima, pero no
> mide lo que sabes. La validación espacial te cambia de aula."

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: terminó los módulos 01 a 08.
- **Gerente**: usa el tablero y el chat.
- **Expositor**: el autor.

### User Story 1 - Las parroquias como tabla de variables (Priority: P1)

Se arma una tabla con una fila por parroquia de Ecuador continental. La variable a predecir es la
**tasa real de emergencias del ECU 911** por 1 000 habitantes. Las columnas que la explican son:
- población y densidad del Censo 2022;
- coordenadas del centro de la parroquia;
- **rezago espacial**: el promedio de las parroquias vecinas, sin la propia;
- distancias a servicios y vías de OpenStreetMap, si las capas alcanzan para todo el país.

Se recuerda la fuga de información: el rezago se calcula sin el valor de la propia parroquia y,
al validar, solo con las de entrenamiento.

**Why this priority**: todos los modelos del día usan esta tabla.

**Independent Test**: la tabla tiene una fila por parroquia continental con población, sin
valores vacíos en las columnas que usan los modelos. El rezago de una parroquia nunca incluye su
propio valor.

**Acceptance Scenarios**:

1. **Given** una categoría de emergencia (por defecto, seguridad), **When** se arma la tabla,
   **Then** se obtienen la tasa y las variables explicativas por parroquia, con su fuente.

---

### User Story 2 - La nota honesta: validación cruzada espacial (Priority: P1)

Con una partición al azar, una parroquia de prueba tiene a su vecina en el entrenamiento: el modelo
"se copia" y parece mejor de lo que es. La **validación espacial** separa por zonas: se entrena con
unas provincias y se prueba en otras que el modelo nunca vio.

Todos los modelos compiten con la misma nota, aleatoria y espacial:
- una referencia sencilla (la recta o el promedio de los vecinos);
- random forest y XGBoost;
- procesos gaussianos;
- la red neuronal (US 5);
- la red de grafos (US 6).

**Why this priority**: es el aprendizaje central del día.

**Independent Test**: para cada modelo se informan las dos notas. La espacial es igual o peor que
la aleatoria en la mayoría de los modelos.

**Acceptance Scenarios**:

1. **Given** la tabla de parroquias, **When** se corre la competencia, **Then** se ve una tabla con
   el error de cada modelo en validación aleatoria y en validación espacial, y quién gana con cada
   una.
2. **Given** el agrupamiento por provincia, **When** se valida, **Then** ninguna provincia aparece a
   la vez en entrenamiento y prueba dentro del mismo pliegue.

---

### User Story 3 - Optuna: afinar a todos los competidores (Priority: P1)

Cada modelo tiene perillas: profundidad, número de árboles, tasa de aprendizaje, neuronas. Optuna
prueba combinaciones de forma inteligente, aprendiendo de las pruebas anteriores. La nota que
optimiza es la **espacial**: si se afinara con la aleatoria, se afinaría para hacer trampa.

> **Gancho:** "Optuna es el mecánico que ajusta el carro antes de la carrera: no cambia el carro,
> le saca lo mejor."

**Independent Test**: tras afinar, el error espacial de cada modelo afinado es igual o menor que el
de su versión por defecto, con 20 a 30 pruebas por modelo y en minutos.

**Acceptance Scenarios**:

1. **Given** un modelo y un número de pruebas, **When** se afina, **Then** se informan los mejores
   ajustes, la nota antes y después, y la historia de las pruebas.
2. **Given** la competencia, **When** se repite con los modelos afinados, **Then** se ve la tabla
   antes y después.

---

### User Story 4 - SHAP: ¿por qué esta parroquia sale alta? (Priority: P1)

SHAP reparte cada predicción entre las variables: cuánto subió o bajó por cada una. Se muestran:
- el resumen global (qué variables pesan más);
- la explicación de una parroquia concreta;
- un mapa con el aporte de la variable principal en cada parroquia;
- la comparación de lo que explican el random forest y XGBoost.

**SHAP explica el modelo, no la realidad**: que la densidad pese mucho no prueba que la densidad
cause emergencias.

> **Gancho:** "Al jefe no le basta con 'el modelo dice'. SHAP es la respuesta a '¿y por qué?'."

**Independent Test**: para cualquier parroquia, la suma de los aportes más el valor base da la
predicción del modelo.

**Acceptance Scenarios**:

1. **Given** el modelo de árboles entrenado, **When** se pide la explicación de una parroquia,
   **Then** se listan las variables que más suben o bajan su predicción, en español sencillo.
2. **Given** random forest y XGBoost, **When** se comparan sus SHAP, **Then** se ve si coinciden
   las variables más importantes.

---

### User Story 5 - Red neuronal: un competidor más (Priority: P2)

Un perceptrón multicapa (capas de neuronas) entra a la competencia con las mismas variables y la
misma validación espacial. Se explican sus perillas: capas, tasa de aprendizaje, épocas y
*dropout*. **Ser honestos**: en datos de tabla, los árboles suelen ganarle (Grinsztajn, 2022). Si
gana XGBoost, ese es el mensaje, no un fracaso.

> **Gancho:** "Ajustar una red neuronal es como afinar una guitarra: si aprietas mucho la cuerda
> se rompe; si la dejas floja, no suena."

**Independent Test**: la red neuronal entrena en CPU en segundos y aparece en la tabla de la
competencia.

**Acceptance Scenarios**:

1. **Given** la tabla de parroquias, **When** se entrena la red neuronal, **Then** se informan su
   nota espacial y su curva de aprendizaje.

---

### User Story 6 - Red neuronal de grafos: las parroquias conversan (Priority: P1)

Las parroquias y sus vecinas forman un **grafo**: cada parroquia es un nodo y cada frontera
compartida una conexión (la matriz reina del módulo 07). Una red de grafos aprende pasándose
mensajes: con una capa, cada parroquia escucha a sus vecinas; con dos, también a las vecinas de
sus vecinas. Cada capa es, en esencia, un rezago espacial seguido de una transformación aprendida.
Así se cierra el arco del curso: pesos espaciales → Moran → rezago → red de grafos.

> **Gancho:** "Una red de grafos funciona como el grupo de WhatsApp del barrio: en una vuelta te
> enteras de lo de tu vecino; en dos, de lo de toda la cuadra."

**Independent Test**: la red de grafos entrena con las unas 1 000 parroquias en CPU en segundos y
entra en la competencia con la misma validación espacial, enmascarando las provincias de prueba.

**Acceptance Scenarios**:

1. **Given** el grafo de parroquias, **When** se entrena la red con 1 y con 2 capas, **Then** se
   comparan sus notas espaciales.
2. **Given** que la librería de grafos no funcione en la máquina, **When** se entrena, **Then** se
   usa la versión escrita a mano con la matriz de vecindad normalizada, con el mismo resultado.

---

### User Story 7 - Caso de negocio: ¿qué tienda vende más y por qué? (Priority: P2)

Con **ventas reales** de unas 2 000 tiendas de licor de Iowa (datos abiertos del estado, 2025), se
aplica el mismo método a una pregunta de negocio:
- se suman las ventas anuales por tienda;
- se ubica cada tienda geocodificando su dirección (como en el módulo 03);
- se explican las ventas con la población del condado, los competidores cercanos, el rezago
  espacial de ventas y la cadena;
- se valida por condado y se explica con SHAP.

**Why this priority**: muestra el método en un problema de empresa, pero el hilo principal ya
cumple el objetivo del día; va como apartado y en el taller.

**Independent Test**: la tabla de tiendas tiene ventas, ubicación y variables; la validación por
condado y SHAP funcionan igual que con las parroquias.

**Acceptance Scenarios**:

1. **Given** el script reutilizable, **When** se ejecuta para un año, **Then** baja el archivo a una
   carpeta temporal, guarda solo las ventas anuales por tienda y su `fuente.md`, y geocodifica las
   direcciones respetando el límite del servicio.
2. **Given** las tiendas, **When** se entrena y explica el modelo, **Then** se responde "¿qué
   tienda vende más y por qué?" con un mapa y la explicación de SHAP.

---

### User Story 8 - El especialista "modelos predictivos" y la demo final (Priority: P1)

El agente gana un quinto especialista, **"modelos predictivos"**, con herramientas de solo
lectura:
- la competencia de modelos con la nota honesta;
- la explicación de la predicción de una parroquia con SHAP;
- el riesgo de una parroquia según sus vecinas.

La **demo final** encadena preguntas que recorren el curso:
1. "¿Dónde se concentran las emergencias?" (módulos 2 y 7).
2. "¿Qué zonas quedan a más de 15 minutos a pie de una UPC?" (módulo 6).
3. "¿Qué modelo predice mejor la tasa y por qué?" (módulos 8 y 9).
4. "Arma un resumen para el jefe con mapa" (módulos 4 y 5).

> **Gancho:** "Empezamos contando puntos en un mapa y terminamos con un analista que no duerme. El
> que decide sigue siendo usted."

**Independent Test**: sin clave, las herramientas responden; el coordinador de ensayo delega en
"modelos predictivos". Con clave, la evaluación sigue en 85 % o más.

**Acceptance Scenarios**:

1. **Given** "¿Qué modelo predice mejor la tasa de emergencias y por cuánto, con la nota
   honesta?", **When** se pregunta, **Then** el coordinador delega en "modelos predictivos" y la
   respuesta cita las dos notas.
2. **Given** "¿Por qué la parroquia X tiene una tasa alta?", **When** se pregunta, **Then** la
   respuesta lista las variables que más pesan, con la advertencia de que SHAP explica el modelo.

---

### User Story 9 - Tablero, cuaderno, taller, presentación y cierre del curso (Priority: P1)

- **Tablero**: página "Modelos predictivos" en la sección Análisis, con estas partes:
  - la categoría de emergencia;
  - la competencia, con las dos notas;
  - Optuna;
  - SHAP, con el mapa;
  - la red de grafos;
  - el caso de negocio.
- **Cuaderno**: sigue la convención vigente (tabla de librerías en §0, "Manos a la obra" en casa
  con paso a paso, taller con revisión automática y cuaderno de soluciones).
- **Presentación**: estilo común, un chip de sección del cuaderno por lámina, la demo final y el
  **cierre del curso** (de la pregunta al producto). Fuera de alcance: modelos bayesianos
  espaciales y visión por computadora.

**Why this priority**: son tres de las cinco piezas del módulo (regla 2), y es el cierre del curso.

**Independent Test**: la página carga y responde al cambiar la categoría; los dos cuadernos se
ejecutan completos sin clave ni internet; en el de soluciones, el taller da ✔.

**Acceptance Scenarios**:

1. **Given** cada sección del cuaderno, **When** termina, **Then** tiene un ejercicio que cambia
   valores en MAYÚSCULAS (categoría, modelo, número de pruebas, parroquia, capas).
2. **Given** el taller, **When** se revisa, **Then** responde ✔, ✘ o "pendiente" sin revelar el
   valor.

---

### Edge Cases

- **Galápagos**: sin vecinos por contigüidad. Queda fuera del grafo y de la validación espacial, y
  se dice.
- **Islas (Jambelí, Puná)**: sin vecinas en el grafo. Se conectan a la parroquia más cercana o se
  informan, como en el módulo 07.
- **Parroquias sin unir o sin población** (11 del censo sin polígono): quedan fuera de la tasa.
- **Una provincia con muy pocas parroquias** en un pliegue: los pliegues se arman para que cada
  uno tenga datos de prueba suficientes.
- **Tasas extremas** en parroquias muy pequeñas: se dice en clase. Se puede ponderar o recortar,
  pero no se borran en silencio.
- **Optuna sin mejorar**: se informa que los ajustes por defecto ya eran buenos.
- **La librería de grafos no instala o falla**: plan B escrito a mano, con el mismo resultado.
- **Direcciones de Iowa que no se ubican**: se informa cuántas; se ubican por el código postal o
  quedan fuera.
- **Tiendas con ventas atípicas** (grandes cadenas o depósitos): se dice; se usa el logaritmo de
  las ventas.
- **Sin los datos de Iowa descargados**: el apartado avisa qué script los genera y el resto del
  módulo funciona igual.

## Requirements *(mandatory)*

### Functional Requirements

**Datos**

- **FR-001**: MUST armarse la tabla de parroquias de Ecuador continental con la tasa del ECU 911
  por 1 000 habitantes (categoría configurable) y sus variables explicativas, sin fuga de
  información en el rezago.
- **FR-002**: MUST existir un script reutilizable, con ayuda en español, que baje las ventas de
  licor de Iowa de un año a una carpeta temporal, guarde solo las ventas anuales por tienda
  (número, nombre, dirección, ciudad, código postal, condado, ventas en dólares y litros) con su
  `fuente.md`, y geocodifique las direcciones con el servicio de geocodificación abierto del curso
  (1 consulta por segundo, agente de usuario genérico, resultados guardados).
- **FR-003**: MUST obtenerse la población por condado de Iowa de una fuente oficial abierta, con su
  `fuente.md`.
- **FR-004**: Los productos MUST describirse en el catálogo de fuentes y en la guía de datos.
- **FR-005**: La constitución MUST enmendarse para permitir datos abiertos oficiales de otros
  países sobre establecimientos, agregados por establecimiento y sin datos de personas.

**Competencia, Optuna y SHAP (9.3 a 9.5)**

- **FR-006**: MUST compararse los modelos con validación cruzada aleatoria y espacial (agrupando
  por provincia), con la misma semilla y los mismos pliegues para todos.
- **FR-007**: MUST poder afinarse cada modelo con Optuna, usando la nota espacial y un número de
  pruebas configurable (por defecto 20 a 30), y mostrar la competencia antes y después.
- **FR-008**: MUST calcularse SHAP para los modelos de árboles: resumen global, explicación de una
  parroquia y mapa del aporte de una variable; y compararse random forest con XGBoost.

**Redes neuronales (9.6 y 9.7)**

- **FR-009**: MUST entrenarse una red neuronal simple (capas de neuronas) con las mismas variables
  y validación, e informar su curva de aprendizaje.
- **FR-010**: MUST entrenarse una red neuronal de grafos sobre el grafo de parroquias (vecindad
  reina), con 1 y 2 capas, y validarse con las provincias de prueba enmascaradas. MUST existir una
  versión escrita a mano que no dependa de la librería de grafos.
- **FR-011**: Cada función MUST tardar menos de 2 minutos en una laptop sin GPU.

**Caso de negocio (Iowa)**

- **FR-012**: MUST poder armarse la tabla de tiendas con ventas, ubicación, población del condado,
  competidores a menos de una distancia configurable, rezago espacial de ventas y cadena;
  entrenarse, validarse por condado y explicarse con SHAP.

**Agente y producto (9.8 y 9.9)**

- **FR-013**: MUST agregarse herramientas de solo lectura (competencia de modelos, explicación de
  una predicción y riesgo por vecindad) que respondan en español sencillo y, cuando aplique, con
  tabla o mapa.
- **FR-014**: MUST crearse el especialista "modelos predictivos", registrado sin modificar el
  coordinador, y agregarse al menos una pregunta de evaluación por herramienta.
- **FR-015**: MUST existir una demo final reproducible (con modelo de ensayo, sin clave) que
  encadene preguntas a varios especialistas.

**Tablero, cuaderno, presentación y calidad**

- **FR-016**: MUST agregarse la página "Modelos predictivos" en la sección Análisis, y MUST pasar la
  revisión automática del módulo 04.
- **FR-017**: El cuaderno y su versión de soluciones MUST seguir la convención vigente y
  ejecutarse sin clave ni internet (con los datos ya descargados).
- **FR-018**: El taller MUST revisarse con ✔/✘/pendiente sin revelar el valor.
- **FR-019**: La presentación MUST cubrir 9.3 a 9.9, el caso de negocio, la demo y el cierre del
  curso, con el estilo común.
- **FR-020**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01 a
  09 y todos los cuadernos MUST pasar.
- **FR-021**: `CAMBIOS.md` MUST registrar el módulo, los scripts y la enmienda.

### Key Entities *(include if feature involves data)*

- **Parroquia modelada**:
  - código (texto) y nombre;
  - provincia (el grupo de la validación espacial);
  - tasa;
  - variables explicativas;
  - vecinas.
- **Tienda**:
  - número y nombre;
  - dirección;
  - condado;
  - ventas anuales;
  - ubicación y su origen (geocodificada o por código postal);
  - variables explicativas.
- **Resultado de la competencia**:
  - modelo;
  - nota aleatoria y nota espacial;
  - si está afinado;
  - tiempo.
- **Estudio de Optuna**:
  - modelo;
  - número de pruebas;
  - mejores ajustes;
  - nota antes y después.
- **Explicación**:
  - zona o tienda;
  - predicción y valor base;
  - aporte de cada variable.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: La competencia completa (todos los modelos, dos validaciones) tarda menos de 2
  minutos; afinar un modelo con 20 pruebas, menos de 2 minutos; en el tablero, con caché, la
  respuesta a un cambio tarda menos de 10 s.
- **SC-002**: En la mayoría de los modelos, la nota espacial es igual o peor que la aleatoria; la
  diferencia se informa para cada uno.
- **SC-003**: Para el 100 % de las parroquias probadas, la suma de los aportes de SHAP más el valor
  base coincide con la predicción (diferencia menor al 1 %).
- **SC-004**: Tras afinar con Optuna, ningún modelo empeora su nota espacial respecto de su versión
  por defecto.
- **SC-005**: Al menos el 90 % de las tiendas de Iowa quedan ubicadas (por dirección o por código
  postal).
- **SC-006**: Con clave, la evaluación del agente se mantiene en 85 % o más con las preguntas
  nuevas.
- **SC-007**: El 100 % de las pruebas de los módulos 01 a 09 y de los cuadernos pasa en Windows sin
  internet ni clave.
- **SC-008**: Al terminar el curso, al menos el 80 % de los participantes sabe explicar por qué la
  nota espacial es la honesta y qué dice (y qué no dice) SHAP.

## Assumptions

- **Tasa del ECU 911**: se reutiliza la del módulo 07 (2022, por 1 000 habitantes, con la
  población del Censo 2022). La categoría por defecto es "seguridad"; se puede cambiar.
- **Variables de OpenStreetMap**: las capas del repositorio cubren sobre todo Quito. Si no alcanzan
  para el país, se usan solo variables nacionales (censo, coordenadas, rezago) y se dice.
- **Iowa**: se verificó el 6 dic que el Iowa Data Hub publica las ventas de 2025 y 2026 (formato
  nuevo sin coordenadas). La descarga de un año pesa unos 1,75 GB y se hace una vez, a una carpeta
  temporal; se guarda solo el agregado por tienda (pocos cientos de KB). La licencia se confirma en
  el plan.
- **Geocodificación de Iowa**: unas 2 000 direcciones a 1 consulta por segundo son unos 35 minutos,
  una sola vez; los resultados se guardan como en el módulo 03.
- **Librerías**: scikit-learn, xgboost, optuna, shap, torch y torch_geometric ya están fijadas y
  cargan en Windows con Python 3.14; no se agrega ninguna.
- **Constitución**: hace falta la enmienda de la regla 8 (FR-005), pedida por el autor.
- **Fuera de alcance**: modelos bayesianos espaciales, visión por computadora sobre imágenes,
  pronóstico de series de tiempo de las ventas.
