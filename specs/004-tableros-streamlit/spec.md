# Feature Specification: Módulo 04 · Tableros en Streamlit

**Feature Branch**: `004-tableros-streamlit` (no se crea rama; el trabajo sigue en `master`)

**Created**: 2026-11-30

**Status**: Draft

**Input**:
- **Contenido oficial**: `docs-MdRuta/modulos-04-05.md`, sección "Módulo 4", puntos 4.1 a 4.4
  (regla 39). Se absorbe completo, incluidas las notas para el expositor.
- **Pensum**: el módulo 04 no agrega herramientas al agente. Arma el tablero y deja lista la
  página del chat.
- **Material en R**: no hay scripts de Shiny en `referencias/r/`. El módulo se construye solo
  desde el insumo.
- **Decisiones del autor (30 nov)**:
  - se conservan las páginas 01, 02 y 03 y se agrega la sección "Tablero" con dos páginas
    nuevas, Resumen y Mapa;
  - "Calidad" es la página 03 que ya existe;
  - se agrega la sección "Asistente" con la página del chat vacía;
  - el cuaderno explica los conceptos y ejecuta las páginas con simulaciones de clics;
  - el taller final pide a un asistente de IA una página nueva y la revisa con una función
    que aplica la lista de chequeo sola;
  - **publicar en la nube (cambio del 30 nov)**: el autor publica el tablero desde su cuenta
    para demostrar que se puede. Para los participantes es **opcional** y queda fuera del
    contenido evaluado: una guía corta para quien quiera (y pueda pagar) su propio servicio;
  - **memoria con una base de datos (cambio del 30 nov)**: un ejercicio **muy pequeño** con
    SQLite para guardar vistas del tablero (filtros elegidos) que sobreviven al cerrarlo. Es la
    antesala del módulo 05, donde la base de datos guarda el historial de las conversaciones del
    agente.

**Hilo conductor**: "¿Cómo le muestro mis análisis al jefe sin mandarle un notebook?". El
tablero junta lo construido en los módulos 01 a 03 en un solo lugar, donde cada filtro mueve los
números y el mapa a la vez.

> **Gancho:** "Streamlit es como el mesero que, cada vez que cambias el pedido, vuelve a
> cocinar todo el almuerzo. Por eso hay que enseñarle a guardar lo que ya está listo."

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: persona poco técnica que terminó los módulos 01 a 03.
- **Gerente**: el destinatario del tablero, que lo usa sin escribir código.
- **Expositor**: el autor, que dicta la clase.

### User Story 1 - Entender cómo funciona un tablero (Priority: P1)

El participante entiende las cuatro piezas de un tablero:

| Pieza | Qué es |
|---|---|
| Páginas | Pestañas del menú lateral |
| Filtros | Lo que el usuario elige |
| Indicadores | Los números grandes de arriba |
| Secciones | Cómo se acomoda la página |

También entiende la regla de oro: **cada vez que el usuario mueve un filtro, la página se
vuelve a ejecutar de arriba abajo**. Lo comprueba midiendo cuánto tarda una lectura de datos
con y sin memoria guardada, y viendo qué sobrevive entre una ejecución y la siguiente.

**Why this priority**: sin esta idea, todo tablero que el participante haga será lento o
perderá lo que el usuario eligió. Es el error número uno de quien empieza.

**Independent Test**: el cuaderno muestra el tiempo de una lectura repetida sin memoria y con
memoria; la segunda es al menos 10 veces más rápida.

**Acceptance Scenarios**:

1. **Given** una página que lee las capas del curso, **When** se ejecuta dos veces sin
   memoria guardada, **Then** las dos tardan casi lo mismo. Con memoria, la segunda es
   inmediata.
2. **Given** un valor que debe recordarse entre ejecuciones (un contador o la última
   parroquia elegida), **When** la página se vuelve a ejecutar, **Then** el valor se conserva.
3. **Given** el archivo de entrada del tablero, **When** se revisa, **Then** arma el menú con
   secciones y no usa la navegación automática de carpetas, que es la forma antigua.

---

### User Story 2 - Página Resumen con indicadores (Priority: P1)

El gerente abre "Resumen" y ve los números grandes del curso para la provincia que elige:
- incidentes simulados;
- tasa por 100 000 habitantes (población INEC 2017) y su posición frente a las demás
  provincias;
- tipo de delito más frecuente;
- porcentaje de cajeros en verde del semáforo de calidad.

Cada indicador dice de qué módulo sale y si los datos son simulados.

**Why this priority**: es la primera página que ve el gerente y la más simple de construir.

**Independent Test**: al cambiar la provincia, los cuatro indicadores cambian y coinciden con
los que calculan las funciones de los módulos 02 y 03.

**Acceptance Scenarios**:

1. **Given** la página Resumen, **When** se elige Guayas, **Then** los indicadores muestran
   las cifras de Guayas, iguales a las del módulo 02 (incidentes y tasa) y del módulo 03
   (semáforo).
2. **Given** Galápagos, que no tiene población en la base, **When** se elige, **Then** la tasa
   dice "sin población" en lugar de un número.
3. **Given** que faltan las bases del curso, **When** se abre la página, **Then** aparece el
   aviso con el enlace de descarga y la página no falla.

---

### User Story 3 - Página Mapa con filtros en cadena y clic de vuelta (Priority: P1)

El gerente elige, en cadena:
1. provincia;
2. cantón: solo los de esa provincia;
3. parroquia: solo las de ese cantón (opcional).

También elige un tipo de delito y un tipo de mapa:
- coroplético de incidentes por parroquia;
- coroplético de incidentes por subcircuito;
- mapa de calor.

El mapa se acerca y se vuelve a pintar con cada cambio. Al hacer **clic en una parroquia**, los
indicadores y la tabla de tipos de delito pasan a mostrar solo esa parroquia, y un botón
permite volver a la vista completa.

**Why this priority**: es el corazón del módulo: "un mapa que no responde a los filtros es un
póster".

**Independent Test**: al cambiar la provincia, las listas de cantones y parroquias cambian. Al
simular un clic en una parroquia, los indicadores muestran el conteo de esa parroquia.

**Acceptance Scenarios**:

1. **Given** Pichincha elegida, **When** se cambia a Azuay, **Then** la lista de cantones
   muestra solo los de Azuay y la parroquia elegida antes se borra.
2. **Given** el coroplético por parroquia, **When** se hace clic en una parroquia, **Then** los
   indicadores muestran el número de incidentes de esa parroquia, igual al de su pertenencia
   declarada (módulo 02).
3. **Given** un clic seleccionado, **When** se pulsa "ver todo", **Then** se vuelve a la vista
   del cantón o de la provincia.
4. **Given** cualquier filtro, **When** se cruzan las capas, **Then** se cruzan por código DPA
   leído como texto, nunca por nombre.
5. **Given** que el usuario mueve o acerca el mapa sin hacer clic, **When** ocurre, **Then** la
   página no se vuelve a ejecutar sin necesidad.

---

### User Story 4 - Revisar automáticamente una página generada con IA (Priority: P1)

El participante le pide a un asistente de programación con IA una página nueva del tablero, a
partir de una especificación de ejemplo. Después la revisa con una función del curso que
aplica la **lista de chequeo** y responde ✔ o ✘ en cada punto, con una explicación:

1. ¿Lee las capas con memoria guardada?
2. ¿Llama a las funciones del curso, o inventó sus propios cálculos?
3. ¿Los códigos DPA se tratan como texto?
4. ¿Las distancias y áreas se calculan solo dentro de las funciones del curso, en el sistema
   métrico (EPSG:32717)?
5. ¿Hay alguna clave escrita en el código?
6. ¿Se ejecuta sin errores y los filtros en cadena funcionan al cambiar la provincia?

**Why this priority**: el trabajo del analista cambia de "escribir código" a **pedir bien y
revisar bien**. Esta es la habilidad que el módulo quiere dejar.

**Independent Test**: una página buena de ejemplo pasa los 6 puntos. Una página mala de
ejemplo, que tiene a propósito una clave escrita, un cálculo propio y un código leído como
número, falla exactamente en esos puntos.

**Acceptance Scenarios**:

1. **Given** las páginas oficiales del tablero, **When** se revisan, **Then** todas pasan los
   6 puntos.
2. **Given** una página con una clave escrita (`sk-ant-…`), **When** se revisa, **Then** falla
   el punto 5 e indica la línea, **sin mostrar la clave completa**.
3. **Given** una página que calcula un buffer o un área por su cuenta, **When** se revisa,
   **Then** falla el punto 2 o el 4 con la línea que lo hace.
4. **Given** una página que se cae al abrirla, **When** se revisa, **Then** falla el punto 6
   con el mensaje de error.

---

### User Story 5 - Ejercicios en clase y taller final (Priority: P1)

Como en los módulos 02 y 03, cada sección del cuaderno termina con un "Manos a la obra" que usa
los datos del curso y cambia valores en MAYÚSCULAS. Ejemplos:
- medir la caché con otra capa;
- armar la cadena de filtros de otra provincia;
- simular un clic en otra parroquia.

El taller final pide crear con un asistente de IA la página "Cajeros por institución" a partir
de la especificación de ejemplo. Se revisa con la función de la US4 y responde ✔, ✘ o
"pendiente". El cuaderno de soluciones trae una página de referencia que pasa todo.

**Why this priority**: el autor pidió que el curso se vea aplicado y vistoso, y este módulo se
aprende haciendo.

**Independent Test**: el cuaderno sin resolver y el de soluciones se ejecutan completos sin
errores. En el de soluciones, la revisión del taller da ✔ en los 6 puntos.

**Acceptance Scenarios**:

1. **Given** cada sección del cuaderno, **When** termina, **Then** tiene un ejercicio que
   produce algo visible: tiempos, una lista de opciones, una tabla o un mapa.
2. **Given** el taller sin resolver, **When** se ejecuta, **Then** dice "pendiente" porque la
   página todavía no existe.
3. **Given** el cuaderno de soluciones, **When** se ejecuta, **Then** la página de referencia
   pasa los 6 puntos.

---

### User Story 6 - Página Asistente lista para el módulo 05 (Priority: P2)

La sección "Asistente" tiene la página del chat:
- muestra el aviso "El chat se activa en el módulo 05";
- explica qué podrá preguntarse;
- con o sin clave, no llama a ningún modelo todavía.

La portada se actualiza:
- enlaza las páginas 01 a 03, Resumen, Mapa y Asistente;
- quita la frase desactualizada "desde el módulo 04".

**Why this priority**: deja el andamio que el módulo 05 llena, sin adelantar contenido.

**Independent Test**: la página abre sin errores, con y sin clave, y no hace ninguna consulta
externa.

**Acceptance Scenarios**:

1. **Given** el menú del tablero, **When** se abre, **Then** aparecen las secciones Datos,
   Tablero, Asistente y Análisis, con sus páginas.
2. **Given** la página Asistente, **When** se abre sin clave, **Then** muestra el aviso y cómo
   activar la clave. Con clave, muestra que el chat llega en el módulo 05.

---

### User Story 7 - Guardar vistas del tablero en una base de datos pequeña (Priority: P2)

El estado de la sesión se pierde al cerrar el navegador. Para que el tablero **recuerde**, el
gerente pulsa "Guardar esta vista" en la página Mapa, le pone un nombre ("Hurtos en Iñaquito")
y la próxima vez la elige de una lista: los filtros vuelven solos.

Las vistas se guardan en un archivo de base de datos local, con una sola tabla. El cuaderno lo
enseña en pocos pasos: crear la tabla, guardar, leer y comparar con el estado de la sesión, que
se borra al cerrar.

**Why this priority**: es el primer contacto con bases de datos, a propósito pequeño. En el
módulo 05 la misma idea guarda el historial de las conversaciones del agente.

**Independent Test**: se guarda una vista, se "cierra" el tablero (nueva sesión simulada) y la
vista sigue en la lista con los mismos filtros.

**Acceptance Scenarios**:

1. **Given** una vista guardada con un nombre, **When** se abre una sesión nueva, **Then** la
   vista aparece en la lista y al elegirla se restauran provincia, cantón, parroquia, tipo de
   delito y tipo de mapa.
2. **Given** un nombre que ya existe, **When** se guarda otra vez, **Then** se actualiza esa
   vista (no se duplica) y se avisa.
3. **Given** que el archivo de la base no existe, **When** se abre el tablero, **Then** se crea
   vacío y nada falla.
4. **Given** una vista cuyo cantón ya no corresponde a su provincia (vista dañada), **When** se
   carga, **Then** se avisa y se usan los filtros por defecto.
5. **Given** el agente del curso, **When** usa sus herramientas, **Then** sigue sin escribir en
   ningún archivo: la base de vistas es solo del tablero.

---

### User Story 8 - Publicar en la nube (opcional) (Priority: P3)

El expositor muestra el tablero publicado desde su propia cuenta, para que se vea que se puede.
Los participantes que quieran hacerlo tienen una guía corta y **opcional**: qué servicio usar,
qué pasos seguir, dónde van las claves (en los secretos del servicio, nunca en el repositorio) y
por qué las páginas que necesitan las bases del curso mostrarán el aviso de descarga.

**Why this priority**: muestra el destino final del producto sin volverlo obligatorio ni
depender de que todos paguen un servicio.

**Independent Test**: la guía existe, está marcada como opcional y ningún paso del curso ni
ninguna prueba depende de ella.

**Acceptance Scenarios**:

1. **Given** la guía opcional, **When** se sigue, **Then** explica cómo publicar sin subir
   claves ni las bases del curso.
2. **Given** el tablero publicado sin las bases del curso, **When** se abre, **Then** las
   páginas muestran el aviso de descarga y no fallan.

---

### User Story 9 - Presentación web del módulo 04 (Priority: P3)

Una presentación con el mismo estilo de las anteriores:
- cubre 4.1 a 4.4;
- tiene una diapositiva por ejercicio y una del taller;
- incluye notas del expositor;
- incluye una diapositiva de la demo en la nube (opcional), otra de la base de vistas y la
  mención a la alternativa de mapas con selección nativa.

**Independent Test**: se abre sin internet, pesa menos de 5 MB y aparece en el índice.

**Acceptance Scenarios**:

1. **Given** el índice de presentaciones, **When** se abre, **Then** enlaza al módulo 04.

---

### Edge Cases

- **Provincia sin cantones con incidentes**: el mapa muestra los límites con conteo cero y un
  aviso, no una página vacía.
- **Cantón cambiado con una parroquia vieja elegida**: la parroquia se reinicia; nunca se
  filtra por una combinación imposible.
- **Clic fuera de toda parroquia** (en el mar o en el borde): se ignora y no se cambia el
  filtro.
- **Mapa de calor con muy pocos puntos**: se muestra igual, con el número de puntos.
- **Página que no existe**: la revisión dice "pendiente" en lugar de fallar.
- **Página con una clave de ejemplo en un comentario**: igual se marca como problema. Una clave
  en un comentario también se publica.
- **Galápagos**: sin población; la tasa dice "sin población".
- **Sin bases del curso**: todas las páginas nuevas muestran el aviso de descarga y no fallan.
- **Archivo de vistas borrado o dañado**: se crea uno nuevo vacío y se avisa; el tablero sigue.
- **Nombre de vista vacío o muy largo**: se rechaza con un mensaje (1 a 60 caracteres).
- **Dos pestañas guardando a la vez**: la última que guarda gana; no se corrompe el archivo.

## Requirements *(mandatory)*

### Functional Requirements

**Estructura del tablero (4.1)**

- **FR-001**: El tablero MUST tener un solo archivo de entrada que arme el menú con cuatro
  secciones:

  | Sección | Páginas |
  |---|---|
  | Datos | 01 Introducción · 03 Tratamiento |
  | Tablero | Resumen · Mapa (nuevas) |
  | Asistente | Chat (nueva, vacía) |
  | Análisis | 02 Operaciones |

  No se elimina ni se renombra ninguna página existente (regla 29).
- **FR-002**: Toda lectura de capas o bases en el tablero MUST guardarse en memoria entre
  ejecuciones.
- **FR-003**: Lo que debe sobrevivir a cada ejecución (la parroquia elegida por clic, los
  filtros) MUST guardarse en el estado de la sesión.
- **FR-004**: Las páginas MUST llamar solo a funciones del paquete del curso y no calcular nada
  por su cuenta (regla 5).
- **FR-005**: Las opciones de los filtros en cadena (provincia → cantón → parroquia) MUST salir
  de una función del curso que cruza por código DPA como texto. Al cambiar un nivel, MUST
  reiniciarse los de abajo.

**Resumen (4.1)**

- **FR-006**: La página Resumen MUST mostrar, para la provincia elegida:
  - incidentes simulados;
  - tasa por 100 000 y su puesto entre las provincias;
  - tipo de delito más frecuente;
  - porcentaje de cajeros en verde.

  Las cifras MUST ser idénticas a las de las funciones de los módulos 02 y 03.
- **FR-007**: Cada indicador MUST rotular su origen: simulado o INEC.

**Mapa (4.2)**

- **FR-008**: La página Mapa MUST ofrecer:
  - coroplético de incidentes por parroquia;
  - coroplético de incidentes por subcircuito;
  - mapa de calor.

  Los tres reutilizan los mapas del módulo 02, con geometrías simplificadas.
- **FR-009**: El mapa MUST acercarse a la selección y volver a pintarse cuando cambian los
  filtros.
- **FR-010**: Un clic en una parroquia del mapa MUST filtrar los indicadores y la tabla de
  tipos de delito a esa parroquia, y MUST poder deshacerse.
- **FR-011**: El mapa MUST pedir al navegador solo el dato del clic, para no volver a ejecutar
  la página al mover o acercar el mapa.
- **FR-012**: Los mapas se dibujan en grados (EPSG:4326). Cualquier medida en metros MUST
  quedar dentro de las funciones del curso.

**Revisión de páginas generadas con IA (4.3)**

- **FR-013**: Una función del curso MUST revisar una página del tablero con los 6 puntos de la
  lista de chequeo y responder, por punto, ✔/✘ con una explicación y la línea del problema.
- **FR-014**: La revisión MUST ejecutar la página en una simulación sin navegador, cambiar la
  provincia de un filtro (si lo tiene) y reportar los errores.
- **FR-015**: La revisión de claves MUST reconocer los formatos de las claves de Anthropic,
  LangSmith y Google, y nunca mostrar la clave completa.
- **FR-016**: Las páginas oficiales del tablero MUST pasar los 6 puntos (prueba automática).
- **FR-017**: El curso MUST entregar una especificación de ejemplo para pedir la página del
  taller, con la conexión con el ciclo constitución → especificación → plan → tareas → código.

**Asistente y portada (4.4)**

- **FR-018**: La página Asistente MUST mostrar el aviso del módulo 05, MUST explicar cómo
  activar la clave y MUST NOT consultar ningún servicio externo.
- **FR-019**: La portada MUST enlazar todas las páginas y no mencionar módulos con un número
  equivocado.

**Memoria con base de datos (pequeño, antesala del módulo 05)**

- **FR-026**: El tablero MUST permitir guardar, listar y cargar vistas con nombre (provincia,
  cantón, parroquia, tipo de delito y tipo de mapa) en un archivo de base de datos local de una
  sola tabla, creado solo si no existe.
- **FR-027**: El archivo de vistas MUST quedar fuera del repositorio y MUST contener solo
  filtros, nunca datos de personas ni claves.
- **FR-028**: El cuaderno MUST enseñar la base de datos en una sola sección corta: crear la
  tabla, guardar, leer, y comparar con el estado de la sesión. No se enseñan consultas
  avanzadas: eso es del módulo 05.
- **FR-029**: Las herramientas del agente MUST NOT escribir en la base de vistas (regla 21.1).

**Nube (opcional)**

- **FR-030**: El curso MUST incluir una guía **opcional** de publicación que diga dónde van las
  claves (secretos del servicio) y qué pasa sin las bases del curso. Ninguna prueba ni ningún
  ejercicio obligatorio MUST depender de ella.

**Cuaderno, ejercicios, presentación y calidad**

- **FR-020**: El cuaderno MUST explicar con ejemplos que se ejecutan:
  - la regla de oro, midiendo tiempos con y sin caché;
  - el estado de la sesión;
  - los filtros en cadena;
  - el clic de vuelta.

  Además MUST ejecutar las páginas con simulaciones de clic y cerrar con cómo abrir el tablero.
- **FR-021**: Cada sección del cuaderno MUST tener un "Manos a la obra". El taller MUST
  revisarse con ✔/✘/pendiente, y su cuaderno de soluciones MUST ejecutarse en las pruebas.
- **FR-022**: La presentación MUST cubrir 4.1 a 4.4, con una diapositiva por ejercicio y una
  del taller, y MUST pesar menos de 5 MB.
- **FR-023**: Este módulo MUST NOT agregar herramientas al agente. Es un desvío explícito de la
  regla 2, según el pensum, y se registra en `CAMBIOS.md`.
- **FR-024**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01
  a 04 y todos los cuadernos MUST pasar (regla 30).
- **FR-025**: Sin clave de IA, el tablero MUST funcionar completo (regla 22).

### Key Entities *(include if feature involves data)*

- **Selección de filtros**: provincia, cantón y parroquia (códigos DPA como texto), tipo de
  delito, tipo de mapa y parroquia elegida por clic.
- **Indicadores de la selección**:
  - incidentes;
  - tasa y puesto (solo por provincia);
  - delito más frecuente;
  - porcentaje de cajeros en verde;
  - origen de cada cifra.
- **Resultado de revisión de una página**: los 6 puntos con estado ✔/✘/pendiente, explicación
  y líneas señaladas.
- **Vista guardada**: nombre (1 a 60 caracteres, único), provincia, cantón, parroquia, tipo
  de delito, tipo de mapa y fecha de guardado.
- **Especificación de ejemplo**: texto que describe la página del taller (qué filtros, qué
  mapa, qué funciones del curso usar).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Con memoria guardada, volver a abrir una página después del primer uso tarda menos
  de 2 s. Un cambio de filtro en Resumen o Mapa responde en menos de 5 s.
- **SC-002**: Las cifras del tablero coinciden al 100 % con las de los módulos 02 y 03 para las
  24 provincias.
- **SC-003**: Las listas de cantones y parroquias contienen solo opciones de la provincia o
  cantón elegido, en el 100 % de las provincias.
- **SC-004**: La revisión automática detecta el 100 % de los errores sembrados en la página
  mala de ejemplo, sin falsos positivos en las páginas oficiales.
- **SC-005**: Ninguna salida de la revisión muestra una clave completa.
- **SC-006**: El 100 % de las pruebas de los módulos 01 a 04 pasa en Windows, y los cuadernos
  se ejecutan completos en menos de 10 minutos.
- **SC-007**: Al terminar la clase, al menos el 80 % de los participantes sabe explicar por qué
  un tablero sin memoria guardada es lento, y sabe revisar una página generada con IA con la
  lista de chequeo.
- **SC-008**: Una vista guardada se recupera idéntica en una sesión nueva en el 100 % de los
  casos de prueba.

## Assumptions

- **Datos**: los de los módulos 02 y 03:
  - incidentes simulados de Delitos ECU;
  - población INEC 2017, solo por provincia; por eso la tasa es solo provincial;
  - cajeros 2020 modificados por el autor, sin anonimizar;
  - capas del INEC y SEMPLADES.

  Nada se descarga en clase.
- **Páginas existentes**: las páginas 01, 02 y 03 no cambian. A lo sumo se actualizan sus
  enlaces en la portada.
- **Asistente de IA para programar**: el taller usa Claude Code. Si un participante no lo
  tiene, puede escribir la página a mano o partir de la de referencia; la revisión es la misma.
- **Simulación de clics**: se usa la herramienta de pruebas que trae Streamlit (AppTest), que
  ya usan las pruebas del curso.
- **Mapas**: se usa la misma librería de mapas de los módulos 02 y 03. La alternativa con
  selección nativa (pydeck) solo se menciona.
- **Publicación en la nube**: opcional. El autor publica una demostración desde su cuenta;
  Streamlit Community Cloud tiene un plan gratuito para aplicaciones públicas, pero exige
  repositorio público y no tendría las bases del curso; otros servicios son de pago. Nada del
  curso depende de esto.
- **Base de datos**: SQLite, que viene incluida con Python (no es librería nueva). El archivo va
  en `datos/generados/` (fuera del repositorio). En el módulo 05 se profundiza: historial de
  conversaciones y datos históricos para el agente.
- **Herramientas del agente**: ninguna nueva. Son 11 y siguen siendo 11.
