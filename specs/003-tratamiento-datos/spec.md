# Feature Specification: Módulo 03 · Tratamiento de datos

**Feature Branch**: `003-tratamiento-datos` (no se crea rama; el trabajo sigue en `master`)

**Created**: 2026-11-30

**Status**: Draft

**Input**:
- **Contenido oficial**: `docs-MdRuta/modulos-01-03.md`, Parte III, secciones 16 a 20 (regla 39).
  Todo se absorbe; nada del insumo se elimina. Las correcciones al material en R que señala el
  insumo son obligatorias.
- **Material de inspiración**: `referencias/r/3_Tratamiento de datos/` (scripts 3.1, 3.2 y 3.3) y
  la validación de coordenadas de los scripts 2.1 y 2.2.
- **Decisiones del autor (30 nov)**:
  - la base de cajeros se usa tal como viene, sin anonimizar: el autor ya la modificó (decisión
    del 30 nov, que reemplaza la anonimización acordada antes);
  - la geocodificación combina un catálogo local con una demo corta de Nominatim;
  - la similitud de direcciones se calcula con scikit-learn;
  - la estandarización con IA es opcional y va en este módulo;
  - se repiten los ejercicios en clase y el taller final del módulo 02.

**Hilo conductor**: "Los datos reales llegan como la ropa del fin de semana: arrugados, mezclados
y con una media sin pareja." Antes de analizar se revisa. Al terminar, cada punto del mapa dice
**de dónde salió y cuánto se le puede creer**: el semáforo de calidad.

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: persona poco técnica que terminó los módulos 01 y 02.
- **Expositor**: el autor, que dicta la clase.

### User Story 1 - Diagnosticar la calidad de una base antes de usarla (Priority: P1)

El participante revisa la base de cajeros con las cinco preguntas de calidad (marco DAMA):

| Pregunta | Dimensión | Qué encuentra en la base |
|---|---|---|
| ¿Falta algo? | completitud | coordenadas "NO DEFINIDO" |
| ¿Tiene un formato posible? | validez | comas, espacios invisibles, punto decimal perdido |
| ¿Hay repetidos? | unicidad | el mismo cajero en varios meses |
| ¿Se contradice? | consistencia | ciudades en la provincia equivocada; más de 24 provincias escritas |
| ¿Coincide con la realidad? | exactitud | puntos en el mar o fuera de Ecuador |

Los nombres de institución escritos de varias formas se unifican contra una tabla, no a mano.

**Why this priority**: es la base de todo el módulo y la costumbre que el curso quiere dejar:
primero se revisa, después se mapea.

**Independent Test**: con la base cargada, el diagnóstico entrega una fila por dimensión, con el
número y el porcentaje de registros afectados y un ejemplo.

**Acceptance Scenarios**:

1. **Given** la base de cajeros, **When** se diagnostica, **Then** se informan las cinco
   dimensiones con conteo, porcentaje y ejemplo, sin modificar la base original.
2. **Given** provincias y ciudades escritas a mano, **When** se cruzan con la tabla oficial de
   cantones del INEC, **Then** se listan las combinaciones que no cuadran, con su corrección
   propuesta por código DPA.
3. **Given** el mismo cajero reportado en varios meses, **When** se revisa la unicidad, **Then**
   los repetidos se agrupan por cajero y no se borran, porque se usan para heredar coordenadas.
4. **Given** las correcciones del insumo, **When** se revisa el material, **Then**:
   - el error "EMESRALDAS" del script 3.2 se muestra como ejemplo de por qué se corrige contra
     una tabla oficial;
   - las fechas se filtran como fechas, no como texto.

---

### User Story 2 - Estandarizar direcciones y medir cuánto se parecen (Priority: P1)

El participante estandariza direcciones en cuatro pasos:
1. limpiar el formato: mayúsculas, tildes (conservando la Ñ), "S/N", signos y espacios;
2. quitar palabras vacías: la lista del curso más una lista corta propia, sin borrar números de
   casa;
3. partir la dirección en palabras;
4. compararla con otra.

La similitud va de 0 a 1 y se clasifica con la escala del script 3.3:

| Similitud | Decisión |
|---|---|
| 0,50 o más | aprueba |
| 0,40 a 0,49 | semi aprueba |
| 0,30 a 0,39 | revisar |
| 0,20 a 0,29 | existen problemas |
| menos de 0,20 | problemas |

Las direcciones se comparan solo dentro del mismo subcircuito.

**Why this priority**: sin direcciones comparables no hay geocodificación ni unificación de
registros; además es el ejemplo más claro de "reglas antes que IA".

**Independent Test**: se dan pares de direcciones con su decisión esperada y la clasificación
coincide en todos.

**Acceptance Scenarios**:

1. **Given** "Av. Amazonas N36-152 y NNUU, s/n", **When** se limpia, **Then** queda en mayúsculas,
   sin tildes ni "S/N", con espacios simples y conservando la Ñ ("RUMIÑAHUI" sigue con Ñ).
2. **Given** dos direcciones idénticas, **When** se comparan, **Then** la similitud es 1 y la
   decisión es "aprueba". Con dos direcciones sin palabras en común, la similitud es 0 y la
   decisión es "problemas".
3. **Given** el límite 0,20, **When** se clasifica una similitud de 0,25, **Then** la decisión es
   "existen problemas". Se corrige el `which` mal combinado del script 3.3.
4. **Given** dos direcciones de subcircuitos distintos, **When** se busca su par más parecido,
   **Then** no se comparan entre sí.

---

### User Story 3 - Validar coordenadas con el semáforo de calidad (Priority: P1)

Cada punto pasa por filtros, en orden, y recibe una etiqueta según cómo se ganó su lugar en el
mapa:
1. ¿Está dentro de Ecuador continental? Si no, pasa al paso 3.
2. ¿Cae en la provincia que declara el registro? Si cae: **alta** (verde).
3. ¿El mismo cajero tiene un punto bueno en otro mes? Se toma la mediana de esos puntos:
   **media por herencia** (amarillo).
4. ¿Queda a menos de 100, 150 o 200 m del borde de su provincia? Probablemente es el borde mal
   dibujado: **media por distancia** (amarillo).
5. ¿Se arregla moviendo el punto decimal o poniendo el signo menos? Se prueban todas las
   versiones a la vez: **baja** (naranja). Si dos versiones caen en la misma provincia, el punto
   es **ambiguo** y va a revisión.
6. Nada funcionó: **sin corregir** (rojo). No entra al análisis.

Los cajeros con coordenadas válidas reciben su subcircuito por ubicación.

**Puente con el módulo 02**: aquí se abre la caja negra que reparó las coordenadas de los
incidentes. Se explica:
- por qué una parte de los incidentes de Quito no tiene subcircuito;
- por qué contar por pertenencia y contar por ubicación coinciden en unas parroquias y no en
  otras.

**Why this priority**: es el aporte central del curso en R (script 3.2) y lo que permite confiar
en los mapas de los módulos 07 y 08.

**Independent Test**: el semáforo de la base de cajeros se compara con la calidad que calculó el
script en R (`capa_competencia_1.csv`), por categoría.

**Acceptance Scenarios**:

1. **Given** un punto con la latitud sin punto decimal, **When** se corrige, **Then** se prueban
   todas las versiones de una vez y se queda la única que cae en la provincia declarada, con
   calidad baja.
2. **Given** un punto con dos versiones válidas en la misma provincia, **When** se corrige,
   **Then** queda marcado "ambiguo" y no se elige ninguna en silencio.
3. **Given** un cajero con tres meses buenos y uno malo, **When** se hereda, **Then** se usa la
   mediana de los buenos, no el promedio.
4. **Given** un punto a 120 m del borde de su provincia, **When** se valida, **Then** recibe
   "media (distancia 150)". La distancia se mide en metros, en el sistema proyectado.
5. **Given** un registro sin coordenadas, **When** se decide imputarlo, **Then** queda marcado
   "imputado", nunca "alta", y se excluye de todo análisis de puntos.
6. **Given** la longitud corregida con la regla "-7X / -8X", **When** se explica, **Then** se
   aclara que no sirve para Galápagos, que queda fuera del rango a propósito.
7. **Given** la base de incidentes del módulo 02, **When** se abre la caja negra, **Then** el
   participante ve, con sus propios datos, qué versión de cada coordenada se eligió y por qué.

---

### User Story 4 - Geocodificar direcciones (Priority: P2)

El participante convierte direcciones en puntos de dos formas:
- con un **catálogo local**, armado con los cajeros de calidad alta: no usa internet y siempre da
  el mismo resultado;
- en una **demo corta con Nominatim**, el servicio de OpenStreetMap, sobre 10 a 20 direcciones.
  Respeta su política de una consulta por segundo, se identifica con un nombre genérico y guarda
  los resultados, para no volver a consultar.

Cada resultado dice con qué método se obtuvo y con qué similitud se encontró.

**Why this priority**: muestra el servicio real, pero sin depender de él en clase ni en el
tablero.

**Independent Test**: una dirección que está en el catálogo se geocodifica igual cada vez. Una
que no está devuelve "sin resultado" con su motivo, sin inventar un punto.

**Acceptance Scenarios**:

1. **Given** una dirección parecida (similitud de 0,50 o más) a una del catálogo de su mismo
   cantón, **When** se geocodifica, **Then** devuelve ese punto, la similitud y el método
   "catálogo".
2. **Given** una dirección sin parecido suficiente, **When** se geocodifica, **Then** devuelve
   "sin resultado". No usa el centro del cantón.
3. **Given** la demo con Nominatim, **When** se ejecuta sin internet, **Then** usa los resultados
   guardados y lo avisa. El cuaderno no falla.
4. **Given** el script 3.1, **When** se revisa, **Then** se explica por qué se descarta Google
   (pago, clave y términos de uso). Su clave nunca se copia.

---

### User Story 5 - Estandarizar direcciones con IA (opcional) (Priority: P3)

Para lo que las reglas no resuelven ("donde era el Supermaxi viejo"), un modelo de lenguaje
devuelve la dirección en campos fijos:
- calle principal;
- número;
- intersección;
- referencia;
- cantón.

La respuesta se valida antes de aceptarse. Lo que no está en el texto queda vacío y no se
inventa. Se aplica a una muestra de unas 30 direcciones y se mide cuántas acierta cada método:
reglas e IA.

**Why this priority**: enseña el orden correcto, primero reglas y después IA. Es opcional porque
necesita una clave.

**Independent Test**: sin clave, el paso se salta con un aviso claro y todo lo demás funciona.
Con clave, se obtiene la tabla de aciertos.

**Acceptance Scenarios**:

1. **Given** que no hay clave configurada, **When** se ejecuta la sección, **Then** se muestra un
   aviso y el cuaderno sigue sin errores.
2. **Given** una respuesta del modelo a la que le falta un campo o que trae un campo inventado,
   **When** se valida, **Then** la dirección queda "para revisión" y no se rellena.
3. **Given** la muestra de 30 direcciones con su versión correcta conocida, **When** se comparan
   reglas e IA, **Then** se informa el porcentaje de acierto de cada método.

---

### User Story 6 - Ejercicios en clase y taller final (Priority: P1)

Como en el módulo 02, cada sección termina con un ejercicio "Manos a la obra" sobre los datos
reales del curso. El ejercicio se ejecuta tal como viene y muestra un mapa o una tabla; el
participante cambia los valores en MAYÚSCULAS y vuelve a ejecutarlo.

El módulo cierra con un taller final. Sus preguntas se revisan y responden ✔, ✘ o "pendiente",
sin revelar el valor correcto. Las soluciones van en un cuaderno aparte.

**Why this priority**: el autor pidió que el curso se vea aplicado y vistoso. Además, la
limpieza solo se aprende haciéndola.

**Independent Test**: el cuaderno sin resolver y el de soluciones se ejecutan completos sin
errores. En el de soluciones, todas las preguntas dan ✔.

**Acceptance Scenarios**:

1. **Given** cada sección del módulo, **When** termina, **Then** tiene un ejercicio que usa los
   datos reales del curso (cajeros, incidentes o direcciones) y produce algo visible.
2. **Given** el taller sin resolver, **When** se ejecuta, **Then** cada pregunta dice
   "pendiente".
3. **Given** el cuaderno de soluciones, **When** se ejecuta, **Then** cada pregunta dice ✔.

---

### User Story 7 - Página del tablero del módulo 03 (Priority: P2)

Una página muestra:
- el mapa de los cajeros coloreado por semáforo, con filtros por provincia e institución;
- el resumen de calidad: cuántos puntos hay de cada color, en número y porcentaje;
- un campo para estandarizar una dirección y ver su versión limpia, su par más parecido del
  catálogo y la decisión.

**Why this priority**: lleva el resultado del cuaderno a una herramienta que se usa sin código.

**Independent Test**: la página carga, el filtro cambia el mapa y el resumen, y una dirección
escrita devuelve su versión limpia.

**Acceptance Scenarios**:

1. **Given** la página, **When** se elige Guayas, **Then** el mapa y el resumen muestran solo
   Guayas.
2. **Given** que faltan las bases del curso, **When** se abre la página, **Then** se muestra un
   aviso con el enlace de descarga y la página no falla.

---

### User Story 8 - Herramientas del agente del módulo 03 (Priority: P3)

Se agregan herramientas de solo lectura para preguntas como:
- "¿cuántos puntos tienen calidad baja en Guayas?";
- "estandariza esta dirección".

**Why this priority**: el chat llega en el módulo 05; aquí solo se dejan listas y probadas.

**Independent Test**: cada herramienta responde con datos válidos y con un mensaje claro ante
datos inválidos. Ninguna escribe archivos.

**Acceptance Scenarios**:

1. **Given** la pregunta del semáforo, **When** se invoca la herramienta, **Then** responde el
   conteo por color de esa provincia.
2. **Given** una dirección, **When** se invoca la estandarización, **Then** responde la versión
   limpia. Solo usa IA si hay clave; si no, lo dice.

---

### User Story 9 - Presentación web del módulo 03 (Priority: P3)

Una presentación con el mismo estilo de las anteriores cubre:
- el contenido de las secciones 16 a 19;
- una diapositiva por ejercicio en clase y una del taller;
- notas del expositor con las correcciones al material en R.

**Independent Test**: se abre sin internet, pesa menos de 5 MB y aparece en el índice de
presentaciones.

**Acceptance Scenarios**:

1. **Given** el índice de presentaciones, **When** se abre, **Then** enlaza al módulo 03.
2. **Given** cualquier figura con datos de cajeros, **When** se muestra, **Then** lleva el
   rótulo "simulado (modificado por el autor)".

---

### Edge Cases

- **Nombres de bancos dentro de otras columnas**: aparecen también en el nombre del cajero y en
  la dirección (por ejemplo "ATM BANCO PICHINCHA"). Se reemplazan también ahí.
- **Coordenadas con espacio invisible** (`\xa0`), coma final o el texto "NO DEFINIDO": se tratan
  como problemas de validez o completitud, no como error de lectura.
- **Latitud positiva**: puede ser correcta, porque el norte de Ecuador tiene latitud positiva.
  No se le cambia el signo sin probar que la otra versión cae en la provincia declarada.
- **Provincias escritas de más de 24 formas**: se homologan por la tabla oficial. Lo que no
  cruza se informa.
- **Cajero con un solo mes**: no hay de dónde heredar. Pasa al siguiente filtro.
- **Punto en Galápagos**: queda fuera del rango continental. Se informa como caso especial, no
  como error.
- **Dirección vacía o solo con palabras vacías**: la similitud no se calcula; la decisión es
  "sin dirección".
- **Nominatim no responde o limita las consultas**: se usan los resultados guardados.
- **El modelo de IA tarda o falla**: la dirección queda "para revisión" y la sección termina.

## Requirements *(mandatory)*

### Functional Requirements

**Datos**

- **FR-001**: La base de cajeros MUST cargarse tal como la modificó el autor, sin anonimizar.
  Los nombres de institución escritos de varias formas se unifican (FR-006), pero no se
  reemplazan por rótulos (decisión del autor, 30 nov).
- **FR-002**: Las bases del curso (Data Points) MUST leerse de la copia local. Si faltan, MUST
  mostrarse el aviso con el enlace de descarga de `datos/LEEME.md`.
- **FR-003**: Los datos de cajeros e incidentes MUST rotularse como modificados por el autor
  (simulados), igual que en el módulo 02.

**Diagnóstico (§16)**

- **FR-004**: El diagnóstico MUST informar las cinco dimensiones (completitud, validez,
  unicidad, consistencia y exactitud), cada una con conteo, porcentaje y un ejemplo, sin
  modificar la base.
- **FR-005**: La consistencia entre provincia y ciudad MUST revisarse contra la tabla oficial de
  cantones del INEC por código DPA, no caso por caso.
- **FR-006**: Los nombres escritos de varias formas MUST unificarse con una tabla de reemplazos
  visible, y se informa cuántos registros cambió cada reemplazo.

**Direcciones (§17)**

- **FR-007**: La limpieza de direcciones MUST:
  - pasar a mayúsculas;
  - quitar tildes, conservando la Ñ;
  - quitar "S/N", signos sueltos y espacios repetidos.
- **FR-008**: Las palabras vacías MUST salir de la lista del curso (`datos/publicos/StopWords`)
  más una lista corta propia, sin borrar dígitos.
- **FR-009**: La similitud MUST calcularse sobre conteos de palabras, entre 0 y 1, y clasificarse
  con la escala de cinco niveles del script 3.3, con límites inclusivos por abajo.
- **FR-010**: La búsqueda del par más parecido MUST hacerse solo dentro del mismo subcircuito
  (o del mismo cantón si no hay subcircuito).

**IA (§18, opcional)**

- **FR-011**: La estandarización con IA MUST devolver los campos calle principal, número,
  intersección, referencia y cantón. La respuesta se valida antes de aceptarse; lo ausente queda
  vacío y lo inválido queda "para revisión".
- **FR-012**: Sin clave configurada, la sección MUST saltarse con un aviso, y el cuaderno, las
  pruebas y el tablero MUST funcionar. El proveedor se elige según la regla 17 y la clave va en
  `.env`.
- **FR-013**: Con clave, MUST informarse el porcentaje de acierto de las reglas y el de la IA
  sobre una muestra de unas 30 direcciones con su versión correcta conocida, en menos de
  2 minutos.

**Coordenadas (§19)**

- **FR-014**: La validación MUST asignar a cada punto una sola calidad, en este orden:
  - alta;
  - media por herencia;
  - media por distancia (100, 150 o 200 m);
  - baja;
  - ambigua;
  - sin corregir;
  - imputada.

  Cada calidad tiene su color de semáforo: verde, amarillo, naranja o rojo; las ambiguas y las
  imputadas se distinguen aparte.
- **FR-015**: El rango de Ecuador continental MUST ser el del script: latitud de -5,016 a 1,682 y
  longitud de -81,084 a -75,187.
- **FR-016**: La comparación entre provincia declarada y provincia detectada MUST hacerse para
  todos los puntos a la vez, sin recorrer provincia por provincia.
- **FR-017**: La corrección de latitud y longitud MUST generar todas las versiones candidatas a
  la vez y quedarse con la que cae en la provincia declarada. Si hay más de una, el punto MUST
  marcarse "ambiguo".
- **FR-018**: La herencia entre meses MUST usar la mediana de los puntos buenos del mismo cajero
  e informar su dispersión.
- **FR-019**: Las distancias al borde MUST medirse en metros, en el sistema proyectado del curso.
- **FR-020**: Un punto imputado MUST marcarse "imputado" y excluirse de todo conteo o mapa de
  puntos.
- **FR-021**: El semáforo de Python MUST compararse, categoría por categoría, con la calidad que
  calculó el script en R. Las diferencias se informan y se explican.
- **FR-022**: Los cajeros con coordenadas válidas MUST recibir su subcircuito por ubicación, en
  una sola operación.
- **FR-023**: El cuaderno MUST abrir la caja negra de la reparación de coordenadas de los
  incidentes del módulo 02 y mostrar, con esos datos, qué versión se eligió y por qué. Sus
  resultados MUST coincidir con los del módulo 02.

**Geocodificación (§19)**

- **FR-024**: El catálogo local MUST armarse con los cajeros de calidad alta. Una dirección se
  geocodifica si su similitud con una del catálogo de su mismo cantón es de 0,50 o más; si no,
  devuelve "sin resultado". Nunca se usa el centro de la zona.
- **FR-025**: La demo con Nominatim MUST:
  - limitarse a 20 direcciones;
  - respetar una consulta por segundo;
  - identificarse con un nombre genérico, sin datos personales;
  - guardar sus resultados, y usarlos cuando no haya internet.
- **FR-026**: Google MUST quedar descartado. La clave escrita en el script 3.1 nunca se copia.
  Cualquier clave va en `.env`.

**Ejercicios, tablero, agente y presentación**

- **FR-027**: Cada sección (§16 a §19 y el puente con el módulo 02) MUST terminar con un ejercicio
  "Manos a la obra" que use los datos del curso.
- **FR-028**: El taller final MUST tener entre 4 y 6 preguntas revisadas. La revisión responde
  ✔, ✘ o "pendiente" y nunca revela el valor correcto. Su cuaderno de soluciones MUST ejecutarse
  en las pruebas.
- **FR-029**: La página del tablero MUST mostrar:
  - el mapa por semáforo con filtros por provincia e institución;
  - el resumen por color;
  - la estandarización de una dirección escrita.
- **FR-030**: Las herramientas nuevas del agente MUST ser de solo lectura y validar sus
  entradas. Se agregan después de las 8 de los módulos 01 y 02.
- **FR-031**: La presentación MUST cubrir §16 a §19 e incluir una diapositiva por ejercicio y una
  del taller. MUST pesar menos de 5 MB.
- **FR-032**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01
  a 03 y todos los cuadernos MUST pasar (regla 30).
- **FR-033**: `CAMBIOS.md` MUST registrar el módulo 03 y la justificación de `geopy`, librería
  nueva (regla 14).

### Key Entities *(include if feature involves data)*

- **Cajero**: registro mensual con institución, provincia, ciudad, dirección,
  latitud y longitud originales (texto), mes y código de cajero.
- **Diagnóstico de calidad**: una fila por dimensión, con conteo, porcentaje y ejemplo.
- **Dirección estandarizada**: texto original, versión limpia, palabras, par más parecido,
  similitud y decisión.
- **Punto validado**: cajero con coordenadas corregidas, calidad, color de semáforo, versión
  elegida, provincia detectada, distancia al borde y subcircuito.
- **Catálogo de geocodificación**: dirección limpia, cantón y punto de los cajeros de calidad
  alta.
- **Resultado de geocodificación**: dirección, punto (o "sin resultado"), método y similitud.
- **Dirección por campos (IA)**: calle principal, número, intersección, referencia, cantón y
  estado (aceptada o para revisión).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los cajeros recibe exactamente una calidad. La suma por color es igual
  al total de registros.
- **SC-002**: En las categorías comparables, el semáforo de Python coincide con el del script en
  R en al menos el 95 % de los registros. Cada diferencia restante tiene una explicación escrita.
- **SC-003**: Al menos el 95 % de los cajeros queda en verde o amarillo. Ningún verde cae fuera
  de su provincia declarada, y ningún amarillo "por distancia" queda a más de 200 m de ella.
- **SC-004**: La reparación de coordenadas explicada en clase reproduce exactamente el resultado
  del módulo 02: 99,65 % de incidentes reparados.
- **SC-005**: Toda salida con cajeros o incidentes (cuadernos, tablero, agente y presentación)
  lleva el rótulo "simulado (modificado por el autor)".
- **SC-006**: La clasificación de similitud acierta el 100 % de los pares de prueba con decisión
  conocida.
- **SC-007**: Sin internet y sin clave de IA, el cuaderno se ejecuta completo en menos de
  10 minutos, sin celdas de más de 2 minutos.
- **SC-008**: El tablero responde a un cambio de provincia en menos de 5 s.
- **SC-009**: El 100 % de las pruebas de los módulos 01 a 03 pasa en Windows.
- **SC-010**: Al terminar la clase, al menos el 80 % de los participantes sabe decir, sin ayuda,
  de qué color es un punto dado y por qué.

## Assumptions

- **Datos**: `Cajeros_2020.xlsx` (25 028 registros de enero a abril de 2020) y las demás bases de
  `Data Points` fueron modificadas por el autor. Solo la encuesta y la población son del INEC.
  Se usan sin anonimizar, por decisión del autor (30 nov).
- **Calidad de referencia en R**: `capa_competencia_1.csv` (12 434 registros) es la salida del
  script 3.2. Puede cubrir un subconjunto de meses o cajeros; la comparación se hace sobre los
  registros que ambos comparten.
- **Similitud**: conteo de palabras con similitud del coseno, con scikit-learn, que ya está en
  la lista base. No se agrega `rapidfuzz`.
- **Geocodificación**: `geopy` se agrega a la lista base solo para la demo de Nominatim.
- **Límites y subcircuitos**: los mismos del módulo 02 (INEC y SEMPLADES), leídos de la copia
  local y unidos por código DPA leído como texto.
- **Proveedor de IA**: el de la regla 17 de la constitución v4: solo Claude, con
  `ANTHROPIC_API_KEY` y `MODELO_ESPECIALISTA` en `.env`. El insumo (§18) todavía menciona
  OpenAI y `PROVEEDOR_LLM`, pero la constitución los quitó y manda sobre el insumo.
- **Funciones**: van en `geoia/tratamiento.py`. Lo de los módulos 01 y 02 (límites, uniones,
  reparación de coordenadas, `revisar`) se reutiliza importándolo, sin duplicar.
- **Página del tablero**: va en la sección "Datos" del menú.
- **Seguridad**: la clave de Google del script 3.1 ya se borró del archivo y del historial de git
  (30 nov). El autor la revoca en Google Cloud.
