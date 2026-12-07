# Feature Specification: Módulo 08 · Geoestadística y machine learning espacial

**Feature Branch**: `008-geoestadistica-kriging` (no se crea rama; el trabajo sigue en `master`)

**Created**: 2026-12-06

**Status**: Draft

**Input**:
- **Contenido oficial**: `docs-MdRuta/Módulos 6 a 10 — Análisis espacial avanzado con Python.md`,
  sección "Módulo 8", puntos 8.1 a 8.5, y la primera mitad del calendario del día 8. Se absorbe
  completo, incluidas las notas para el expositor (regla 39).
- **Pensum**: tendencia y estacionariedad, variograma, kriging con su mapa de incertidumbre y
  regresión kriging. Herramientas nuevas: `variograma`, `predecir_en_punto` y `mapa_kriging`
  (regla 22.1).
- **Material en R**: el blog "Funciones de dependencia espacial" del autor y el script de
  variograma y kriging con *meuse* en `referencias/r/6_7_8_9_10_analitica/`, con las
  correcciones del insumo.
- **Decisiones del autor (6 dic)**:
  - **Datos reales, no simulados**: estaciones meteorológicas del **INAMHI** publicadas en el
    portal de datos abiertos del Ecuador (licencia CC-BY). La variable es la **normal
    climatológica 1981–2010** de cada estación.
  - **Lluvia anual** para el variograma y el kriging (8.2 y 8.3); **temperatura media frente a la
    altura** para la tendencia y la regresión kriging (8.1 y 8.4).
  - **Altura real** en la malla de predicción, tomada de un modelo digital de elevación abierto.
  - **Apartado "el dato real frente al modelo global"**: la lluvia de un reanálisis global (NASA
    POWER) comparada con las estaciones de todo el país, y la de un producto satelital de 5 km
    (CHIRPS) en Quito. *Ajuste del 6 dic: ERA5 se reemplaza por NASA POWER porque bajar 30 años
    de ERA5 diario agota la cuota del servicio; sus cinco valores medidos quedan como anécdota.*
  - **Zoom a Quito** (*agregado el 6 dic*): kriging de la lluvia con las estaciones del DMQ y 15
    km alrededor, como lección de los límites del método.
  - **Cuándo no usar kriging**: los delitos y las ventas por tienda no son un campo continuo.
  - **Agente**: las 3 herramientas van a un especialista nuevo, "geoestadística".
  - **Alcance** (*ajustado el 6 dic*): el curso queda en **9 módulos, uno por día**. El módulo 08
    es el día 8 completo: geoestadística en versión corta **más** 9.1 (el espacio como variables) y
    9.2 (random forest, XGBoost y **procesos gaussianos**, el tercer modelo elegido por el autor). El
    módulo 09 absorbe el antiguo módulo 10 (validación espacial donde compiten los modelos, Optuna,
    SHAP, red neuronal, red de grafos y cierre). El insumo se actualizó.

**Hilo conductor**: "¿Cuánto vale algo donde no se midió?"

> **Gancho:** "El kriging es el único pronóstico que admite que no está seguro. Si el meteorólogo
> hiciera lo mismo, nadie saldría sin paraguas."

## User Scenarios & Testing *(mandatory)*

Actores:
- **Participante**: terminó los módulos 01 a 07.
- **Gerente**: usa el tablero y el chat.
- **Expositor**: el autor.

### User Story 1 - Datos reales de estaciones del INAMHI (Priority: P1)

El participante trabaja con **mediciones reales** de cientos de estaciones del país. Un script
reutilizable baja la precipitación y la temperatura mensual del INAMHI, se queda con los años
completos y calcula la normal 1981–2010 de cada estación (lluvia total anual en mm y temperatura
media anual en °C), con su ubicación y altitud. Deja un archivo pequeño y su `fuente.md`.

**Why this priority**: todo el módulo depende de estos datos; el autor pidió datos reales.

**Independent Test**: el script, con su ayuda en español, produce la normal de lluvia para unas
320 estaciones y la de temperatura para unas 80, todas en Ecuador continental y con coordenadas
válidas. Cambiando el periodo o el mínimo de años, el número de estaciones cambia.

**Acceptance Scenarios**:

1. **Given** el portal de datos abiertos, **When** se ejecuta el script para la lluvia, **Then**
   se guarda una tabla por estación (código, nombre, latitud, longitud, altitud, normal y años
   usados) con su `fuente.md`.
2. **Given** estaciones de Galápagos o con coordenadas inválidas (por ejemplo, longitud 0),
   **When** se prepara la tabla, **Then** se excluyen y se informa cuántas.
3. **Given** una estación con menos años completos que el mínimo, **When** se prepara la tabla,
   **Then** no entra y se cuenta como descartada.

---

### User Story 2 - Tendencia y estacionariedad (Priority: P1)

Antes de interpolar se mira si el fenómeno tiene **tendencia**: un cambio ordenado con la
ubicación. Con la temperatura real se ve de inmediato: **cuanto más alto, más frío**. Un gráfico
con la altura (o la latitud, o la longitud) en el eje horizontal y la temperatura en el vertical
lo muestra. Si hay tendencia, el promedio no es el mismo en toda la zona: no hay
**estacionariedad**, y hay que quitar la tendencia o incluirla en el modelo.

> **Gancho:** "Pedirle estacionariedad a la temperatura de Ecuador es como pedirle a un quiteño y
> a un guayaquileño que se vistan igual."

**Why this priority**: prepara el variograma (US 3) y la regresión kriging (US 5).

**Independent Test**: la temperatura baja con la altura, con una pendiente de varios grados por
kilómetro y una relación fuerte. La lluvia frente a la longitud muestra el contraste entre Costa,
Sierra y Amazonía.

**Acceptance Scenarios**:

1. **Given** la normal de temperatura, **When** se grafica contra la altura, **Then** se ve y se
   informa la pendiente en grados por cada 1 000 m, con una explicación en español.
2. **Given** cualquier variable y una coordenada (altura, latitud o longitud), **When** se pide
   la tendencia, **Then** se obtiene el gráfico y la fuerza de la relación.

---

### User Story 3 - El variograma: hasta dónde llega el chisme (Priority: P1)

Para cada par de estaciones se calcula qué tan lejos están y qué tan distinta es su lluvia (la
**semivarianza**). La **nube** de todos los pares, agrupada por distancias, da el **variograma
empírico**; luego se le ajusta una curva (esférica, exponencial o gaussiana):

| Parte | Qué es | En palabras |
|---|---|---|
| Pepita | Valor a distancia casi cero | Diferencia entre dos puntos pegados: error o variación muy fina |
| Meseta | Donde la curva se aplana | Desde ahí la distancia ya no explica las diferencias |
| Rango | Distancia a la que llega a la meseta | Hasta dónde "se conocen" los vecinos |

La meseta total es la meseta parcial más la pepita; se dice porque las librerías a veces informan
solo la parcial.

> **Gancho:** "El variograma mide hasta dónde llega el chisme: cerca todos saben; lejos ya nadie
> se entera. Esa distancia es el rango."

**Why this priority**: el kriging depende del variograma.

**Independent Test**: el variograma de la lluvia sube con la distancia y se aplana; los tres
modelos se ajustan y se informan pepita, meseta, rango y error de ajuste, en km y mm².

**Acceptance Scenarios**:

1. **Given** las estaciones de lluvia, **When** se calcula el variograma, **Then** se ven la nube,
   los puntos por clase de distancia y la curva ajustada, con distancias medidas en metros.
2. **Given** los tres modelos, **When** se comparan, **Then** se indica cuál ajusta mejor y por qué
   eso importa poco si se parecen.
3. **Given** el variograma, **When** se pide en el chat, **Then** se explican pepita, meseta y
   rango en español sencillo.

---

### User Story 4 - Kriging: predicción con incertidumbre (Priority: P1)

El **kriging ordinario** usa el variograma para estimar la lluvia en cualquier punto de Ecuador
continental. Se predice sobre una **malla de puntos** (no una imagen, regla 10) y entrega dos
mapas: la **predicción** y la **incertidumbre**, que es baja cerca de las estaciones y alta lejos
de ellas. Para saber si funciona, se hace **validación cruzada dejando una estación fuera**: se
quita cada estación, se predice con las demás y se compara con lo medido.

**Why this priority**: es el corazón del módulo; el mapa de incertidumbre es el mensaje central.

**Independent Test**: en una estación conocida, la predicción es cercana al valor medido y la
incertidumbre es baja; lejos de toda estación (por ejemplo, en la Amazonía profunda) la
incertidumbre es claramente mayor. La validación cruzada informa el error medio y lo compara con
un método ingenuo (la estación más cercana).

**Acceptance Scenarios**:

1. **Given** la normal de lluvia, **When** se hace kriging sobre la malla, **Then** se obtienen los
   mapas de predicción e incertidumbre con leyenda y unidades.
2. **Given** una latitud y longitud, **When** se pide la predicción, **Then** se devuelven el valor,
   la incertidumbre (como un intervalo aproximado) y la estación más cercana con su distancia.
3. **Given** la validación cruzada, **When** termina, **Then** se informan el error medio absoluto
   y el de la estación más cercana, y cuál gana.

---

### User Story 5 - Regresión kriging: trabajo en equipo (Priority: P2)

A veces sabemos algo más: la temperatura depende de la altura. La **regresión kriging** hace dos
pasos: una regresión explica la parte que depende de la altura (la tendencia) y el kriging
interpola lo que la regresión no explicó (los residuos). Se suman y la predicción mejora. La
regresión es un **random forest**: es el puente hacia el machine learning del módulo 09.

> **Gancho:** "Es trabajo en equipo: la regresión hace lo grueso y el kriging los acabados."

**Why this priority**: amplía el kriging y conecta con el módulo 09, pero el kriging ordinario ya
cumple el objetivo central.

**Independent Test**: en validación cruzada, la regresión kriging de la temperatura tiene menor
error que el kriging ordinario solo y que la regresión sola.

**Acceptance Scenarios**:

1. **Given** la temperatura y la altura de las estaciones, **When** se ajusta la regresión kriging,
   **Then** se predice en la malla usando la altura real de cada punto.
2. **Given** los tres métodos (kriging ordinario, regresión sola y regresión kriging), **When** se
   comparan, **Then** se ve una tabla con el error de cada uno.

---

### User Story 6 - El dato real frente al modelo global, en el país y en Quito (Priority: P1)

*Pedido del autor.* ¿Un modelo global o un satélite reemplazan a las estaciones? Se compara,
estación por estación, la normal del INAMHI con dos fuentes:
- **NASA POWER** (reanálisis, celdas de unos 50 km) en todo el país;
- **CHIRPS** (satélite corregido con estaciones, celdas de unos 5 km) en Quito.

En todo el país, el kriging se equivoca menos que el modelo global (338 frente a 580 mm). En la
Amazonía el modelo subestima a más de la mitad (Puyo: 4 593 mm medidos, 1 790 del modelo).

| Estación | INAMHI | NASA POWER | ERA5 (otro modelo, misma historia) |
|---|---|---|---|
| Izobamba (Quito sur) | 1 486 | 1 282 | 2 795 |
| Puyo | 4 593 | 1 790 | 1 937 |
| Guayaquil aeropuerto | 1 315 | 993 | 2 351 |
| Esmeraldas | 789 | 1 633 | 2 259 |
| Cuenca aeropuerto | 852 | 953 | 1 435 |

**Zoom a Quito** (41 estaciones del DMQ y 15 km alrededor): la lluvia va de 343 mm (El Quinche)
a 3 656 mm (Chiriboga) en pocos kilómetros. Con tan pocas estaciones y microclimas tan fuertes,
el kriging (280 mm de error) **no le gana** a la estación más cercana (242 mm). CHIRPS suaviza
los microclimas: sobreestima el norte seco y subestima la ladera occidental (391 mm de error).
Lección: hay que validar antes de creerle al mapa.

Mensaje: el modelo y el satélite no reemplazan a la estación; por eso se miden, se interpolan y
se validan las estaciones.

**Why this priority**: el autor quiere que se vea la verdad del país, como en el módulo 07, y
Quito es la ciudad que el público conoce.

**Independent Test**: en el país, el kriging se equivoca menos que NASA POWER. En Quito, la tabla
de validación muestra los cuatro métodos (kriging, estación más cercana, CHIRPS, kriging con
CHIRPS) y cuál gana.

**Acceptance Scenarios**:

1. **Given** los scripts reutilizables, **When** se ejecutan, **Then** guardan la lluvia media
   1981–2010 de NASA POWER en las estaciones del país y la de CHIRPS en las estaciones de Quito,
   cada una con su `fuente.md`.
2. **Given** las fuentes, **When** se comparan, **Then** se informan los errores de cada una y un
   gráfico de medido frente a estimado.
3. **Given** el zoom a Quito, **When** se hace el kriging de la lluvia, **Then** se ven el mapa,
   la incertidumbre y la advertencia de pocas estaciones.

---

### User Story 7 - Cuándo NO usar kriging (Priority: P2)

El kriging pide una variable **continua** que existe en todo el territorio y se mide en puntos
fijos (lluvia, temperatura, altura). Los **delitos** son eventos: un patrón de puntos, que se
trabaja con densidad o HDBSCAN (módulos 02 y 07). Las **ventas por tienda** existen solo donde
hay una tienda: se explican con machine learning (módulo 09). Krigearlos es un error de método.

**Why this priority**: evita el error más común, pero es una lámina y una sección corta.

**Independent Test**: la presentación y el cuaderno tienen la comparación con al menos tres
ejemplos de cada lado.

**Acceptance Scenarios**:

1. **Given** una variable, **When** el participante decide, **Then** puede decir si es un campo
   continuo o un patrón de puntos, con el ejemplo de clase.

---

### User Story 8 - Herramientas y especialista "geoestadística" (Priority: P1)

El agente gana un especialista nuevo, **"geoestadística"**, con 3 herramientas de solo lectura:
`variograma`, `predecir_en_punto` y `mapa_kriging`. Explican el resultado en español sencillo
("Se estiman 1 250 mm al año en la EPN, más o menos 180 mm; la estación más cercana está a 6 km").
El coordinador reparte entre cuatro especialistas sin que se lo reescriba.

**Why this priority**: lo exige la regla 22.1.

**Independent Test**: sin clave, las herramientas responden con datos válidos y con mensajes
claros ante datos inválidos. Con clave, la evaluación sigue en 85 % o más.

**Acceptance Scenarios**:

1. **Given** "¿Cuánta lluvia anual se estima en la EPN y qué tan segura es la estimación?",
   **When** la recibe el coordinador, **Then** la delega en "geoestadística", que usa
   `predecir_en_punto`, y la respuesta cita el valor y la incertidumbre.
2. **Given** "Muéstrame el mapa de lluvia estimada", **When** se responde, **Then** el mapa llega
   al chat.
3. **Given** parámetros inválidos (variable inexistente, punto fuera de Ecuador continental),
   **When** se invoca una herramienta, **Then** responde con los valores válidos.

---

### User Story 9 - Tablero, cuaderno, taller y presentación (Priority: P1)

- **Tablero**: página "Geoestadística" en la sección Análisis. Se eligen la variable (lluvia o
  temperatura) y el modelo de variograma, y se ven el variograma, los mapas de predicción e
  incertidumbre y la predicción en un punto.
- **Cuaderno**: sigue la convención vigente (tabla de librerías en §0, "Manos a la obra" en casa
  con paso a paso, taller con revisión automática y cuaderno de soluciones). Incluye las
  correcciones al script de R.
- **Presentación**: estilo común, un chip de sección del cuaderno por lámina, el apartado del dato
  real, la lámina "cuándo no usar kriging", y el kriging de bloques, el cokriging y la simulación
  como **fuera de alcance**.

**Why this priority**: son tres de las cinco piezas del módulo (regla 2).

**Independent Test**: la página carga y responde al cambiar la variable y el modelo. Los dos
cuadernos se ejecutan completos sin clave ni internet; en el de soluciones, el taller da ✔.

**Acceptance Scenarios**:

1. **Given** la página, **When** se cambia el modelo de variograma, **Then** cambian el ajuste y los
   mapas.
2. **Given** cada sección del cuaderno, **When** termina, **Then** tiene un ejercicio que cambia
   valores en MAYÚSCULAS (variable, modelo, número de clases de distancia, punto consultado).
3. **Given** el taller, **When** se revisa, **Then** responde ✔, ✘ o "pendiente" sin revelar el
   valor.

---

### User Story 10 - El espacio como variables (Priority: P1)

*Agregada el 6 dic (fusión del día 8).* Un modelo de machine learning solo ve columnas. La
ubicación de cada estación se traduce a este y norte (km), altura y **rezago espacial** (el
promedio de las 5 estaciones vecinas, sin la propia). Se explica la fuga de información.

**Independent Test**: el rezago de una estación nunca usa su propio valor; en la validación se
calcula solo con las estaciones de entrenamiento.

**Acceptance Scenarios**:

1. **Given** las estaciones, **When** se piden las variables espaciales, **Then** se obtiene una
   tabla con este, norte, altura y rezago para cada estación.

---

### User Story 11 - Random forest, XGBoost y procesos gaussianos frente al kriging (Priority: P1)

*Agregada el 6 dic.* Se entrenan tres modelos con esas columnas y se comparan con el kriging, la
regresión kriging y la estación más cercana, con la misma validación cruzada. Lección: cuando solo
importa **dónde** (la lluvia), gana el kriging; cuando hay una variable que explica (la altura en
la temperatura), ganan los modelos que la usan. Los árboles no extrapolan; los procesos
gaussianos dan incertidumbre, como el kriging.

> **Gancho:** "Random forest es una asamblea barrial; XGBoost, la reunión de directiva; el proceso
> gaussiano, el kriging que fue a la universidad."

**Independent Test**: en la lluvia gana el kriging; en la temperatura, los tres modelos tienen
menos de la mitad del error del kriging solo. Los procesos gaussianos dan incertidumbre en la
malla; los árboles no.

**Acceptance Scenarios**:

1. **Given** una variable, **When** se hace la gran comparación, **Then** se ve una tabla de 6
   métodos ordenada por error, con el ganador.
2. **Given** un modelo, **When** se predice en la malla, **Then** se obtiene el mapa; si se pide la
   incertidumbre de un modelo de árboles, un mensaje claro.
3. **Given** "¿Qué modelo estima mejor la temperatura?", **When** se pregunta al agente, **Then**
   el especialista usa `comparar_modelos` y explica quién gana y por qué.

---

### Edge Cases

- **Galápagos y coordenadas inválidas**: se excluyen al preparar los datos y se informa cuántas.
- **Estaciones repetidas en el mismo punto**: dos estaciones con las mismas coordenadas rompen el
  kriging; se promedian o se deja una, y se avisa.
- **Pocas estaciones** (por ejemplo, al cambiar el periodo o subir el mínimo de años): si quedan
  menos de 30, se avisa que el variograma no es confiable.
- **Punto consultado fuera de Ecuador continental**: mensaje claro con el rango válido.
- **Punto muy lejos de toda estación**: se devuelve la predicción con su incertidumbre alta y una
  advertencia.
- **Ajuste del variograma que no converge**: se informa y se sugiere otro modelo o menos clases.
- **Lluvia con valores extremos** (Amazonía de más de 4 000 mm): se dice en clase; no se borran.
- **Sin los datos descargados**: el mensaje dice qué script los genera; las pruebas usan datos
  pequeños de prueba o se saltan.
- **Servicio de elevación o de ERA5 caído**: los scripts fallan con un mensaje claro y no dejan
  archivos a medias.

## Requirements *(mandatory)*

### Functional Requirements

**Datos (insumos reutilizables)**

- **FR-001**: MUST existir un script reutilizable, con ayuda en español, que baje la lluvia o la
  temperatura mensual del INAMHI y calcule la normal por estación para un periodo y un mínimo de
  años completos configurables (por defecto 1981–2010 y 10 años). MUST guardar una tabla por
  estación y su `fuente.md`, y excluir Galápagos y coordenadas inválidas informando cuántas.
- **FR-002**: MUST existir un script reutilizable que obtenga la altura de un conjunto de puntos (la
  malla de Ecuador continental por defecto, o cualquier zona y paso) desde un modelo digital de
  elevación abierto y sin clave, y la guarde como puntos con su `fuente.md`.
- **FR-003**: MUST existir dos scripts reutilizables que obtengan la lluvia anual media del mismo
  periodo en las coordenadas de las estaciones: uno desde NASA POWER (todo el país) y otro desde
  CHIRPS (una zona, Quito por defecto), con su `fuente.md`. El de CHIRPS MUST partir las
  consultas en tramos de 10 años como máximo.
- **FR-004**: Los tres productos MUST estar descritos en el catálogo de fuentes y en la guía de
  datos. Los scripts MUST usar un agente de usuario genérico, sin datos del autor.

**Tendencia, variograma y kriging (8.1–8.3)**

- **FR-005**: MUST poder graficarse cualquier variable contra la altura, la latitud o la longitud,
  con la pendiente y la fuerza de la relación explicadas en español.
- **FR-006**: MUST calcularse la nube de semivarianzas y el variograma empírico, con distancias en
  metros (EPSG:32717) y número de clases configurable.
- **FR-007**: MUST ajustarse el variograma con los modelos esférico, exponencial y gaussiano, e
  informar pepita, meseta parcial, meseta total, rango y error de ajuste.
- **FR-008**: MUST hacerse kriging ordinario sobre una malla de puntos de Ecuador continental y
  devolver la predicción y la incertidumbre en cada punto.
- **FR-009**: MUST poder predecirse en una latitud y longitud dadas, devolviendo valor,
  incertidumbre y estación más cercana con su distancia.
- **FR-010**: MUST hacerse validación cruzada dejando una estación fuera, con el error medio
  absoluto, comparado con el método de la estación más cercana.
- **FR-011**: MUST dibujarse los mapas de predicción e incertidumbre con leyenda, unidades y las
  estaciones encima, y el gráfico del variograma.

**Regresión kriging y dato real (8.4 y apartado real)**

- **FR-012**: MUST hacerse regresión kriging de la temperatura con la altura (random forest más
  kriging de los residuos) y compararse en validación cruzada con el kriging ordinario y la
  regresión sola.
- **FR-013**: MUST compararse la normal INAMHI con NASA POWER y el kriging en validación cruzada
  (país), y con CHIRPS, el kriging, la estación más cercana y el kriging con CHIRPS (Quito), con
  el error de cada fuente, rotulando el resultado "real" o "modelo" con su fuente.
- **FR-013b**: MUST poder hacerse el kriging, el variograma y la validación cruzada sobre una zona
  (Quito por defecto: DMQ y 15 km alrededor), con advertencia cuando haya menos de 50 estaciones.
- **FR-014**: Cada función MUST tardar menos de 2 minutos en una laptop sin GPU.

**Machine learning espacial (9.1 y 9.2, fusión del día 8)**

- **FR-025**: MUST calcularse las variables espaciales de cada estación (este, norte, altura y
  rezago de 5 vecinos sin la propia) sin fuga de información en la validación.
- **FR-026**: MUST compararse kriging, estación más cercana, regresión kriging, random forest,
  XGBoost y procesos gaussianos con la misma validación cruzada (10 grupos, semilla del curso).
- **FR-027**: MUST poder predecirse con cada modelo en la malla; los procesos gaussianos con
  incertidumbre.
- **FR-028**: MUST agregarse la herramienta de solo lectura `comparar_modelos` al especialista y
  una pregunta de evaluación.

**Agente (8.5)**

- **FR-015**: MUST agregarse 3 herramientas de solo lectura (`variograma`, `predecir_en_punto` y
  `mapa_kriging`) que respondan con una explicación en español y, cuando aplique, un mapa o
  gráfico.
- **FR-016**: MUST crearse el especialista "geoestadística" con esas 3 herramientas, registrado sin
  modificar el coordinador.
- **FR-017**: MUST agregarse al menos una pregunta por herramienta nueva al conjunto de evaluación.

**Tablero, cuaderno, presentación y calidad**

- **FR-018**: MUST agregarse la página "Geoestadística" en la sección Análisis, y MUST pasar la
  revisión automática del módulo 04.
- **FR-019**: El cuaderno y su versión de soluciones MUST seguir la convención vigente y ejecutarse
  sin clave ni internet (con los datos ya descargados).
- **FR-020**: El cuaderno MUST mostrar las correcciones al script de R: la pepita es la variación a
  distancia casi cero (no lo que pasa después del rango); `log(lead) ~ x + y` es kriging universal,
  no ordinario; `dist` en *meuse* es la distancia al río, no entre puntos; y la validación cruzada
  que el script dejaba pendiente.
- **FR-021**: El taller MUST revisarse con ✔/✘/pendiente sin revelar el valor.
- **FR-022**: La presentación MUST cubrir 8.1 a 8.4, el dato real y "cuándo no usar kriging", con
  el estilo común; el kriging de bloques, el cokriging y la simulación MUST aparecer como fuera de
  alcance.
- **FR-023**: Cada función pública nueva MUST tener prueba. Todas las pruebas de los módulos 01 a
  08 y todos los cuadernos MUST pasar.
- **FR-024**: `CAMBIOS.md` MUST registrar el módulo y los tres scripts nuevos.

### Key Entities *(include if feature involves data)*

- **Estación**: código, nombre, latitud, longitud, altitud, variable, normal, años usados y
  fuente.
- **Punto de malla**: latitud, longitud, coordenadas en metros y altura.
- **Variograma**: variable, modelo, clases de distancia, pepita, meseta parcial, meseta total, rango
  y error de ajuste.
- **Predicción**: punto, valor, incertidumbre, estación más cercana y distancia.
- **Validación**: método, estación, valor medido, valor predicho y error.
- **Comparación real**: estación, normal INAMHI, ERA5 y kriging.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El variograma, el kriging sobre la malla y la validación cruzada tardan menos de 2
  minutos cada uno; en el tablero, con caché, la respuesta a un cambio tarda menos de 10 s.
- **SC-002**: La normal de lluvia queda con al menos 250 estaciones y la de temperatura con al menos
  60, todas en Ecuador continental.
- **SC-003**: En validación cruzada en todo el país, el kriging de la lluvia tiene menor error
  medio absoluto que la estación más cercana y que NASA POWER. En Quito se informa con honestidad
  cuál gana, aunque no sea el kriging.
- **SC-004**: En validación cruzada, la regresión kriging de la temperatura tiene menor error que el
  kriging ordinario y que la regresión sola.
- **SC-005**: La incertidumbre del kriging es mayor lejos de las estaciones que junto a ellas en el
  100 % de los puntos de prueba.
- **SC-006**: Con clave, la evaluación del agente se mantiene en 85 % o más con las preguntas nuevas.
- **SC-007**: El 100 % de las pruebas de los módulos 01 a 08 pasa en Windows sin internet ni clave.
- **SC-009**: En la gran comparación, el kriging gana en la lluvia y los modelos con la altura
  reducen a menos de la mitad el error del kriging en la temperatura.
- **SC-008**: Al terminar la clase, al menos el 80 % de los participantes sabe explicar qué dice el
  mapa de incertidumbre y cuándo no se debe usar kriging.

## Assumptions

- **Datos del INAMHI**: se verificó el 6 dic que el portal publica "Precipitación Total Mensual"
  (947 estaciones) y "Temperatura Media Mensual" (360 estaciones), de 1960 a 2019, con código,
  nombre, longitud, latitud y altitud. Con al menos 10 años completos entre 1981 y 2010 quedan 323
  estaciones de lluvia y 81 de temperatura. El portal no se actualiza desde 2021: el dato se
  presenta como normal climatológica, no como dato actual.
- **Tablas pequeñas versionadas**: las normales por estación, la altura de la malla y ERA5 en las
  estaciones son tablas pequeñas sin datos de personas; se versionan como los demás datos
  públicos.
- **Altura**: se verificó que el servicio de elevación de Open-Meteo (modelo Copernicus de 90 m)
  responde sin clave (Inguincho: 3 291 m frente a 3 140 m declarados por la estación).
- **Modelos globales**: se verificó el 6 dic que NASA POWER entrega la climatología 1981–2010 en
  una consulta por punto (313 estaciones en 173 s) y que CHIRPS, por la API ClimateSERV, entrega
  la lluvia diaria en tramos de hasta 10 años (41 estaciones de Quito en 21 min). ERA5 se
  descartó por la cuota del servicio; sus cinco valores (1991–2010) quedan como anécdota.
- **Constitución**: NASA POWER, CHIRPS y SRTM son datos abiertos internacionales; requieren la
  enmienda v4.5.0 de la regla 8, aprobada por el autor el 6 dic.
- **Malla**: Ecuador continental con un paso del orden de 10 a 20 km, para que el kriging tarde
  segundos.
- **Librerías**: `scikit-gstat`, `pykrige` y `scikit-learn` ya están fijadas en la lista del curso;
  no se agrega ninguna.
- **Delitos y ventas**: no se krigean en este módulo; la idea de ventas por tienda queda para el
  módulo 09.
- **Fuera de alcance**: kriging de bloques, cokriging, simulación geoestadística, regresión
  geográficamente ponderada y LightGBM. La validación espacial, Optuna y SHAP van en el módulo 09.
