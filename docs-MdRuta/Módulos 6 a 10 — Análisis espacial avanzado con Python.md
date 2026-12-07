# Módulos 6 a 10 — Análisis espacial avanzado con Python

> **Ajuste del 6 dic de 2026:** el curso queda en **9 módulos, uno por día**. El módulo 8 suma la entrada al machine learning (9.1 y 9.2, con procesos gaussianos como tercer modelo) y el módulo 9 absorbe el antiguo módulo 10 (ahora 9.6 a 9.9). El título del archivo se conserva para no romper enlaces.

Nov 28, 2026 · @Ricardo Robayo

Insumo detallado de la segunda mitad del curso GeoIA con Python (4 clases de 2 horas y media, 10 horas en total). Mismo formato que el documento de los módulos 1 a 3: **A · Para la charla** y **B · Para el expositor**.

## Alcance

Los módulos 6 a 9 se dan en cuatro clases de 2 horas y media (días 6 a 9 del curso, 10 horas en total): **un módulo por día**. *Ajuste del 6 dic: el antiguo módulo 10 (deep learning y cierre) se funde con el 9, y el módulo 8 incluye la entrada al machine learning (9.1 y 9.2), así que el curso tiene 9 módulos en 9 días.* Cada uno responde una pregunta distinta; desde el módulo 8 se trabaja además con datos reales de clima (INAMHI).

| Módulo | Pregunta que responde | Material en R que se usa | Qué queda fuera del curso |
| --- | --- | --- | --- |
| 6 · Accesibilidad | ¿A quién le queda cerca el servicio y a quién no? | Ninguno (es nuevo) | Optimización de rutas (es investigación de operaciones) |
| 7 · Estadística espacial | ¿Los delitos se agrupan de verdad o es casualidad? | Blogs "Análisis exploratorio" y "Autocorrelación espacial"; script de estadística espacial (vecinos, Moran) | Modelos de regresión espacial (rezago y error espacial) |
| 8 · Geoestadística y machine learning espacial | ¿Cuánto vale algo donde no se midió, y qué modelo lo estima mejor? | Blog "Funciones de dependencia espacial"; script (variograma y kriging con meuse) | Kriging de bloques, cokriging, simulación; regresión geográficamente ponderada |
| 9 · Machine learning, deep learning y cierre | ¿Qué modelo gana con una nota honesta, por qué, y cómo queda el producto? | Ninguno (es nuevo) | Modelos bayesianos espaciales; visión por computadora sobre imágenes (no hay raster en el curso) |

**El hilo de los cuatro módulos:** el 6 mide distancias reales por las calles; el 7 prueba si los patrones son reales; el 8 estima donde no hay datos y abre el machine learning; el 9 pone a competir los modelos con una nota honesta, los afina, los explica y cierra con el producto. Cada uno termina con herramientas nuevas para el agente.

**Reglas que pesan en estos módulos:** todo corre en una laptop sin GPU y cada función tarda menos de 2 minutos (regla 16); solo datos vectoriales (regla 10), así que las predicciones del kriging se hacen sobre una malla de puntos, no sobre una imagen; distancias y áreas en EPSG:32717 (regla 11).

### Calendario: cuatro clases de 2 horas y media

| Día del curso | Tema | Secciones de este documento |
| --- | --- | --- |
| **6** | Accesibilidad y cobertura | Módulo 6 completo |
| **7** | Estadística espacial | Módulo 7 completo |
| **8** | Geoestadística y machine learning espacial | Módulo 8 (8.1 a 8.5); 9.1 y 9.2 |
| **9** | Machine learning, deep learning y cierre | 9.3 a 9.9 |

En el código hay **9 módulos, uno por día**, cada uno con sus cinco piezas (regla 2): las secciones 9.1 y 9.2 se construyen dentro del módulo 08, y el antiguo módulo 10 (ahora 9.6 a 9.9) dentro del módulo 09. Cada clase tiene un descanso de 10 minutos.

#### Día 6 · Accesibilidad

| Min | Bloque | Sección |
| --- | --- | --- |
| 10 | Repaso y pregunta del día: ¿a quién le queda cerca el servicio? | — |
| 25 | La red de calles: nodos, aristas y tiempos de viaje | 6.1 |
| 15 | Ruta más corta: línea recta frente a la distancia por la red | 6.2 |
| 30 | Isócronas: el buffer frente a la isócrona real | 6.3 |
| 10 | Descanso | — |
| 40 | Población cubierta y zonas desatendidas | 6.4 |
| 20 | Preguntas al agente y cierre | 6.5 |

Es el primer día con `osmnx`; el margen sirve para resolver instalaciones o descargas que fallen.

#### Día 7 · Estadística espacial

| Min | Bloque | Sección |
| --- | --- | --- |
| 5 | Repaso | — |
| 20 | Escala y autocorrelación | 7.1 |
| 25 | Pesos espaciales: torre, reina, k vecinos y distancia | 7.2 |
| 25 | I de Moran y su diagrama | 7.3 |
| 10 | Descanso | — |
| 20 | LISA: los cuatro grupos | 7.4 |
| 10 | Getis-Ord: zonas calientes y frías | 7.4 |
| 20 | HDBSCAN: agrupar puntos | 7.5 |
| 15 | Agente y cierre | 7.6 |

#### Día 8 · Geoestadística y machine learning espacial

| Min | Bloque | Sección |
| --- | --- | --- |
| 5 | Repaso | — |
| 15 | Datos reales del INAMHI; tendencia y estacionariedad | 8.1 |
| 20 | Variograma (versión corta: la nube y los tres modelos quedan en el cuaderno) | 8.2 |
| 25 | Kriging, su mapa de incertidumbre y la validación cruzada | 8.3 |
| 10 | Descanso | — |
| 20 | Convertir el espacio en variables: coordenadas, altura, distancia y rezago espacial | 9.1 |
| 30 | Random forest, XGBoost y procesos gaussianos ("el kriging era machine learning") | 9.2 |
| 15 | La gran comparación: kriging, regresión kriging y modelos; el dato real (modelo global y Quito) | 8.4 |
| 10 | Agente y cierre | 8.5 y 9.5 |

#### Día 9 · Machine learning, deep learning y cierre

| Min | Bloque | Sección |
| --- | --- | --- |
| 5 | Repaso | — |
| 25 | Validación cruzada espacial: los modelos compiten con la nota honesta | 9.3 |
| 20 | Optuna: afinar a todos los competidores | 9.4 |
| 15 | SHAP: ¿por qué gana y qué explica cada modelo de árboles? | 9.5 |
| 10 | Descanso | — |
| 15 | Red neuronal simple: un competidor más | 9.6 |
| 25 | Red neuronal de grafos | 9.7 |
| 25 | Demo final del producto | 9.8 y 9.9 |
| 10 | Cierre del curso | 9.8 |

**Por qué este reparto:** la estadística espacial tiene un día propio porque es lo que más valora el público de la Sociedad Ecuatoriana de Estadística, y porque Moran y el rezago espacial son la base del machine learning y de la red de grafos. El día 8 cierra con random forest, XGBoost y procesos gaussianos ya entrenados, y una primera comparación con el kriging; el día 9 los pone a competir con validación espacial, los afina con Optuna y los explica con SHAP.

**Riesgos del calendario:**

- El día 8 tiene dos temas grandes. Por eso el kriging va en versión corta (la nube del variograma, los tres modelos y el detalle de Quito quedan en el cuaderno, para casa). Si aun así se alarga, los procesos gaussianos pasan al inicio del día 9.
- En el día 9, la red de grafos depende de que `torch_geometric` instale en Windows con Python 3.14. Probarlo antes; si falla, se usa el plan B de la sección 9.7.

## Módulo 6 · Accesibilidad y cobertura

**Día 6 del curso · módulo completo en 2 horas y media.**

### 6.1 La red vial: calles que se pueden recorrer

#### A · Para la charla

En el módulo 2 las vías eran líneas para dibujar. Ahora las convertimos en una **red**: un mapa que sabe por dónde se puede ir.

| Concepto | Qué es | Ejemplo |
| --- | --- | --- |
| **Nodo** | Un punto donde se cruzan calles | La esquina de la Amazonas y la Naciones Unidas |
| **Arista** | El tramo de calle entre dos nodos | La Amazonas entre esas dos esquinas |
| **Peso** | Cuánto "cuesta" recorrer una arista | 120 metros o 2 minutos |
| **Grafo** | El conjunto de nodos y aristas | Todas las calles de Iñaquito |

> **Gancho:** "En línea recta, mi casa está a 500 metros del trabajo. Por las calles de Quito, con una quebrada en medio, está a 25 minutos. La línea recta es la distancia de los pájaros; nosotros caminamos."

**Recordemos a John Snow:** su línea de igual distancia caminando (1854) es exactamente lo que vamos a calcular hoy, pero con Python.

#### B · Para el expositor

- **Librería:** `osmnx` descarga las calles de OpenStreetMap y las arma como grafo de `networkx` **\[Boeing, 2017\]**. Se elige el tipo de red: `network_type="walk"` (a pie) o `"drive"` (en auto).
- **Tiempos de viaje:** `osmnx` asigna velocidades por tipo de vía cuando OpenStreetMap no las trae y calcula el tiempo de cada tramo. Para caminar se usa una velocidad fija (unos 4,5 km/h). **Advertencia para clase:** no hay tráfico; los tiempos en auto son optimistas.
- **Tiempo y tamaño:** descargar todo Quito puede pasar de 2 minutos (regla 16). Se descarga una zona acotada (una parroquia o un radio de 2 a 3 km) y se guarda en `datos/generados` para no descargarla en cada clase.
- **Cambio de versión:** en `osmnx` 2.0 varias funciones se movieron de lugar (por ejemplo, las de velocidades y rutas pasaron a `ox.routing`). Verificar contra la versión instalada antes de escribir la especificación.

### 6.2 Ruta más corta entre dos puntos

#### A · Para la charla

Para ir de A a B: se busca el nodo más cercano a A, el más cercano a B, y se pide al grafo el camino que suma el menor peso. Si el peso es metros, es la ruta más corta; si es minutos, la más rápida.

> **Gancho:** "La ruta más corta y la más rápida casi nunca son la misma. Pregunten a cualquier taxista que se mete por la Simón Bolívar."

#### B · Para el expositor

- **Algoritmo:** `networkx` usa el algoritmo de Dijkstra por defecto. No hace falta explicarlo en detalle: basta con "prueba caminos y se queda con el más barato".
- **Distancia en línea recta vs. por la red:** mostrar las dos para el mismo par de puntos. La diferencia es el argumento de todo el módulo.
- **Fuera de alcance:** el problema del viajante o la optimización de rutas de reparto (investigación de operaciones). Decirlo explícitamente.

### 6.3 Isócronas: zonas alcanzables en X minutos

#### A · Para la charla

Una **isócrona** es la mancha de todos los lugares a los que se llega en el mismo tiempo desde un punto. "Todo lo que está a 15 minutos caminando de este hospital". A diferencia del buffer del módulo 2 (un círculo perfecto), la isócrona sigue las calles: se estira por las avenidas y se corta en las quebradas.

> **Gancho:** "El buffer es lo que promete el anuncio inmobiliario: 'a 5 minutos de todo'. La isócrona es lo que descubre cuando se muda."

#### B · Para el expositor

- **Cómo se calcula:** desde el nodo de origen se toman todos los nodos alcanzables con un tiempo acumulado menor a X (`networkx.ego_graph` con `distance="travel_time"`), y con esos nodos se dibuja un polígono.
- **El polígono:** la envolvente convexa del módulo 1 exagera (rellena las quebradas). Mejor la envolvente cóncava de `shapely` (`concave_hull`) o un buffer pequeño alrededor de las calles alcanzadas. Mostrar la diferencia es buen material de clase.
- **Varias isócronas a la vez:** 5, 10 y 15 minutos desde el mismo punto, como anillos.

### 6.4 Población cubierta y zonas desatendidas

#### A · Para la charla

Juntamos todo: isócronas de 15 minutos alrededor de cada UPC (Unidad de Policía Comunitaria) o centro de salud, y la población del INEC por parroquia. Dos preguntas de negocio:

1. **¿Qué porcentaje de la población queda a 15 minutos de un servicio?**
2. **¿Qué parroquias quedan desatendidas?** Las que tienen mucha gente y poca cobertura: candidatas para el próximo punto de atención.

> **Gancho:** "El mapa de cobertura es el mejor argumento para pedir presupuesto: no dice 'necesitamos otra UPC', dice 'hay 40 000 personas a más de 15 minutos de una'."

#### B · Para el expositor

- **Interpolación por área:** si una isócrona cubre el 30 % del área de una parroquia, se asume que cubre el 30 % de su población. Se calcula con la intersección del módulo 2 (`overlay`) y áreas en EPSG:32717. **Supuesto a decir en voz alta:** la gente no vive repartida de forma pareja (hay quebradas, parques, zonas industriales).
- **Zonas desatendidas:** población no cubierta por parroquia, y un mapa coroplético del módulo 2 con esa columna.
- **Conexión con el módulo 7:** ¿las zonas desatendidas coinciden con los clusters de delitos? Se deja planteado.

### 6.5 Consultas de cobertura desde el agente

- Herramientas propuestas: `ruta_mas_corta(origen, destino, modo)`, `isocrona(punto, minutos, modo)`, `poblacion_cubierta(servicio, minutos)`, `zonas_desatendidas(servicio, minutos)`.
- Preguntas de ejemplo: "¿Cuánta gente vive a menos de 15 minutos caminando de una UPC en Iñaquito?", "¿Qué parroquia de Quito tiene más población sin cobertura?".

## Módulo 7 · Estadística espacial

**Día 7 del curso · módulo completo en 2 horas y media.**

### 7.1 Antes de medir: escala y autocorrelación

#### A · Para la charla

**Escala.** Desde muy lejos, Ecuador es un punto. Si nos acercamos vemos provincias, luego ciudades, manzanas, casas y árboles. Un mismo fenómeno puede verse agrupado a una escala y parejo a otra, así que **la escala se elige y se dice**.

**Autocorrelación espacial.** Es la primera ley de Tobler hecha número: cuánto se parece el valor de un lugar al de sus vecinos.

| Tipo | Qué pasa | Ejemplo |
| --- | --- | --- |
| Positiva | Lo alto rodeado de alto, lo bajo rodeado de bajo | Contagios de COVID-19 en poblaciones vecinas; un derrame de petróleo que disminuye al alejarse |
| Negativa | Lo alto rodeado de bajo, como un tablero de ajedrez | Árboles grandes separados por la competencia, con pequeños en medio |
| Ninguna | Los valores no dependen de los vecinos | Lanzar arroz al piso |

> **Gancho:** "La autocorrelación es como el precio de las casas: si su vecino vende caro, usted también quiere vender caro. Eso no es especulación inmobiliaria, es Tobler."

#### B · Para el expositor

- **Por qué importa (del blog):** muchos métodos clásicos suponen que las observaciones son independientes. Con autocorrelación, ese supuesto falla: las varianzas salen mal y los modelos ajustan peor. Pero también se aprovecha: es la base de la interpolación del módulo 8.
- **El ejemplo de los árboles del blog** es de los mejores para clase: con parcelas cada 10 m (árboles grandes cada 20 m) la autocorrelación sale negativa; con parcelas de 1 m sale positiva. La escala puede **cambiar el signo**.
- **Conexión con el módulo 2:** es el mismo problema de la unidad de área modificable (provincia vs. subcircuito).

### 7.2 ¿Quién es mi vecino? Matriz de pesos espaciales

#### A · Para la charla

Para comparar un lugar con sus vecinos, primero hay que decidir **quién es vecino**. Hay varias formas, y cada una cuenta una historia distinta:

| Criterio | Regla | Como en el ajedrez |
| --- | --- | --- |
| Torre | Comparte un lado | La torre se mueve en línea recta |
| Alfil | Comparte solo una esquina | El alfil se mueve en diagonal |
| Reina | Comparte un lado o una esquina | La reina hace las dos cosas |
| K vecinos más cercanos | Los k centros más próximos | Cada uno tiene exactamente k amigos |
| Distancia | Todos a menos de X metros | Los que viven en mi radio |

Con esa decisión se arma la **matriz de pesos**: una tabla que dice, para cada zona, quiénes son sus vecinos y cuánto pesa cada uno.

> **Gancho:** "Elegir vecinos es como armar la lista de invitados a un matrimonio: si invitas solo a los de la pared de al lado (torre), quedas mal con los de la esquina."

#### B · Para el expositor

- **En Python:** `libpysal.weights.Queen.from_dataframe(parroquias)`, `Rook.from_dataframe`, `KNN.from_dataframe(..., k=5)` y `DistanceBand` **\[Rey, Arribas-Bel y Wolf, 2023\]**.
- **Estandarizar por filas** (`w.transform = "r"`, el `style = "W"` de R): cada vecino pesa 1 dividido para el número de vecinos. Así una zona con 8 vecinos no pesa el doble que una con 4.
- **Porcentaje de pesos no nulos** (del script): enlaces existentes divididos para todas las combinaciones posibles (por ejemplo 72 de 9 × 9). Bien explicado en el script; se mantiene.
- **Islas:** con distancia, una zona puede quedar sin vecinos (el script lo vio con provincias). Galápagos es la isla literal. `libpysal` avisa; hay que decidir qué hacer con ellas.

### 7.3 Autocorrelación global: el I de Moran

#### A · Para la charla

El **I de Moran** resume en un solo número si los vecinos se parecen. Va aproximadamente de -1 (tablero de ajedrez) a +1 (todo agrupado); cerca de 0, no hay patrón. Y viene con una prueba: ¿ese valor puede salir por casualidad?

El **diagrama de dispersión de Moran** lo muestra: en el eje horizontal el valor de cada zona, en el vertical el promedio de sus vecinos. Si la nube sube hacia la derecha, hay autocorrelación positiva.

> **Gancho:** "Moran es el detector de mentiras del mapa: el mapa dice que hay un patrón; Moran dice si es verdad o si tu cerebro está viendo caras en las nubes."

#### B · Para el expositor

- **En Python:** `esda.Moran(y, w, permutations=999)`. La significancia se calcula por permutaciones: se reordenan los valores al azar muchas veces y se compara.
- **Origen:** Moran (1950); la versión local es de Anselin (1995) **\[Moran, 1950; Anselin, 1995\]**.
- **Corrección del script:** comenta `alternative = "greater"` como "prueba de hipótesis a dos colas". Es **una cola** (solo busca autocorrelación positiva).
- **Corrección del script:** aplica Moran a **conteos** de delitos por subcircuito. Igual que en los coropléticos, se usa una **tasa** o una densidad; si no, Moran detecta dónde vive la gente.

### 7.4 Zonas calientes: LISA y Getis-Ord

#### A · Para la charla

Moran dice **si** hay patrón; los indicadores locales dicen **dónde**. Cada zona cae en uno de cuatro grupos:

| Grupo | Significado | Lectura |
| --- | --- | --- |
| Alto-Alto | Zona alta rodeada de altas | Zona caliente |
| Bajo-Bajo | Zona baja rodeada de bajas | Zona fría |
| Alto-Bajo | Zona alta rodeada de bajas | Atípico: algo pasa ahí |
| Bajo-Alto | Zona baja rodeada de altas | Atípico: isla tranquila |

> **Gancho:** "Un Alto-Bajo es esa casa con fiesta todos los viernes en un barrio donde todos duermen a las nueve."

#### B · Para el expositor

- **En Python:** `esda.Moran_Local(y, w)` para LISA y `esda.G_Local(y, w, star=True)` para los hot spots de Getis-Ord **\[Anselin, 1995; Getis y Ord, 1992\]**.
- **Diferencia:** LISA encuentra los cuatro grupos (incluye atípicos); Getis-Ord solo zonas calientes y frías.
- **Cuidado con muchas pruebas a la vez:** se hace una prueba por zona; con 1 000 parroquias, unas 50 saldrán "significativas" por azar al 5 %. Mencionar que existen correcciones (por ejemplo, la tasa de falsos descubrimientos que trae `esda`).

### 7.5 Clusters de puntos con HDBSCAN

#### A · Para la charla

Con los puntos (sin agregar por zonas) se pueden buscar **grupos densos**: lugares donde los delitos se amontonan. HDBSCAN encuentra grupos de cualquier forma, decide cuántos hay y deja fuera el "ruido" (puntos sueltos que no pertenecen a ningún grupo).

> **Gancho:** "HDBSCAN es el anfitrión que, al entrar a la fiesta, identifica los grupitos que conversan y a los que están solos junto a la mesa de la comida."

#### B · Para el expositor

- **En Python:** `sklearn.cluster.HDBSCAN` (incluido en scikit-learn desde la versión 1.3; no hace falta librería nueva). El ruido queda con etiqueta -1 **\[Campello, Moulavi y Sander, 2013\]**.
- **Coordenadas en metros:** proyectar a EPSG:32717 antes; en grados la distancia no tiene sentido.
- **Parámetro clave:** `min_cluster_size` (cuántos delitos hacen un grupo). Probar 2 o 3 valores en vivo.
- **Un cluster no es una prueba:** HDBSCAN siempre encuentra algo. Para decir que el patrón es real se usa Moran o LISA (secciones 7.3 y 7.4). Es el cierre natural del "chisme" del mapa de calor del módulo 2.
- **Ojo con los puntos imputados del módulo 3:** si se dejaron centroides imputados, HDBSCAN los verá como cluster. Se excluyen.

### 7.6 Pruebas espaciales desde el agente

- Herramientas propuestas: `moran_global(variable, nivel, criterio_vecinos)`, `zonas_calientes(variable, nivel)`, `clusters_puntos(tipo_delito, tamano_minimo)`.
- El agente no solo devuelve el número: lo explica en español sencillo ("I de Moran = 0,42, significativo: los robos simulados tienden a agruparse en parroquias vecinas").

## Módulo 8 · Geoestadística y machine learning espacial

**Día 8 del curso · módulo completo.** Primera mitad: geoestadística (8.1 a 8.3). Segunda mitad: el espacio como variables y los primeros modelos (9.1 y 9.2), y la gran comparación (8.4).

**Datos (decisión del 6 dic):** reales, no simulados. Normales climatológicas 1981–2010 de las estaciones del **INAMHI** (datos abiertos, CC-BY): lluvia en 312 estaciones y temperatura en 73 de Ecuador continental; altura SRTM en una malla de puntos; NASA POWER (modelo global) y CHIRPS (satélite, en Quito) para comparar. Todo con scripts reutilizables.

### 8.1 Antes de interpolar: tendencia y estacionariedad

#### A · Para la charla

- **Tendencia espacial:** cuando el valor cambia de forma ordenada con la ubicación. Ejemplo: la temperatura baja al subir en altura; en la Sierra, cuanto más alto, más frío.
- **Estacionariedad:** el supuesto de que el nivel promedio del fenómeno es el mismo en toda la zona. Si hay tendencia, no se cumple.

Para verlo basta un gráfico: en el eje horizontal la coordenada (latitud o longitud) y en el vertical la variable. Si la nube sube o baja, hay tendencia.

> **Gancho:** "Pedirle estacionariedad a la temperatura de Ecuador es como pedirle a un quiteño y a un guayaquileño que se vistan igual: el promedio no es el mismo en toda la zona."

#### B · Para el expositor

- **Qué hacer con la tendencia:** se modela y se quita (se trabaja con lo que sobra, los residuos) o se incluye en el kriging (sección 8.4). El blog lo plantea bien; se mantiene.
- **Fuente:** el blog cita a Giraldo (2015) para el análisis gráfico previo; se mantiene como referencia en español.

### 8.2 El variograma: cómo cambia una variable con la distancia

#### A · Para la charla

Tomamos la lluvia medida en las estaciones del INAMHI (reales). Para cada par de estaciones calculamos dos cosas: qué tan lejos están y qué tan distinta fue su lluvia. Eso es la **semivarianza**:

```latex
\gamma(x_i, x_j) = \frac{1}{2}\,(z_i - z_j)^2
```

Si dibujamos todos los pares, sale una nube. Si los agrupamos por distancias (como las barras de un histograma) y promediamos, sale el **variograma**: una curva que sube con la distancia y después se aplana.

| Parte | Qué es | En palabras |
| --- | --- | --- |
| **Pepita** (*nugget*) | El valor de la curva cuando la distancia es casi cero | Diferencia que hay incluso entre dos puntos pegados: error de medición o variación muy fina |
| **Meseta** (*sill*) | El valor donde la curva se aplana | A partir de ahí, la distancia ya no explica las diferencias |
| **Rango** (*range*) | La distancia a la que se llega a la meseta | Hasta dónde "se conocen" los vecinos |

> **Gancho:** "El variograma mide hasta dónde llega el chisme: a 100 metros todos saben; a 5 kilómetros ya nadie se entera. Esa distancia es el rango."

#### B · Para el expositor

- **Por qué "semi":** por el 1/2 de la fórmula. El blog lo explica por la simetría (la diferencia de i con j es la misma que de j con i); la razón más directa es que así la meseta coincide con la varianza de los datos. Basta con decir "por convención".
- **Corrección del script:** el comentario del *nugget* describe en realidad lo que pasa **después del rango** (puntos independientes). La pepita es la variación a distancia casi cero. El blog sí la define bien.
- **Ajustar un modelo:** a los puntos del variograma se les ajusta una curva (esférica, exponencial o gaussiana). Como el ajuste no es lineal, hay que darle valores iniciales mirando el gráfico, igual que en el script con `vgm(1, "Sph", 700, 1)`. En Python: `skgstat.Variogram(coordenadas, valores, model="spherical")`.
- **Meseta total = meseta parcial + pepita.** El script lo suma bien en el gráfico; conviene decirlo, porque las librerías a veces reportan solo la parcial.
- **Origen:** Matheron (1963) **\[Matheron, 1963; Cressie, 1993\]**.

### 8.3 Kriging: predicción con incertidumbre

#### A · Para la charla

El **kriging** usa el variograma para estimar el valor en cualquier punto: les da más peso a las estaciones cercanas, pero en la medida justa que dice el variograma. Y entrega dos mapas:

1. **La predicción:** cuánto llueve en cada punto.
2. **La incertidumbre:** qué tan seguro está. Es baja cerca de las estaciones y alta lejos de ellas.

> **Gancho:** "El kriging es el único pronóstico que admite que no está seguro. Si el meteorólogo hiciera lo mismo, nadie saldría sin paraguas."

#### B · Para el expositor

- **En Python:** `pykrige.OrdinaryKriging` sobre una malla de puntos (no un raster, regla 10). Coordenadas en EPSG:32717.
- **El mapa de incertidumbre es el mensaje central:** el script lo dice bien ("la varianza tiene que ser mínima donde tenemos información").
- **Validar:** dejar fuera una estación, predecirla con las demás y repetir con todas (validación cruzada dejando uno fuera). El script lo menciona como pendiente; aquí se hace.
- **Datos:** el script usa *meuse* (metales en un río de Países Bajos, viene con R). En el curso se usan las estaciones reales del INAMHI.

### 8.4 Regresión kriging

#### A · Para la charla

A veces sabemos algo más: la lluvia depende de la altura. La **regresión kriging** hace dos pasos:

1. Una regresión explica la parte que depende de la altura (la tendencia).
2. El kriging interpola lo que la regresión no explicó (los residuos).

Se suman y se obtiene una predicción mejor que cualquiera de las dos por separado.

> **Gancho:** "Es trabajo en equipo: la regresión hace lo grueso y el kriging los acabados."

#### B · Para el expositor

- **En Python:** `pykrige.rk.RegressionKriging` combina un modelo de scikit-learn con el kriging de los residuos **\[Hengl, 2009\]**.
- **El script ya lo hacía sin nombrarlo:** comparaba variogramas con `log(lead) ~ 1` (sin tendencia), `~ x + y` (tendencia en coordenadas) y `~ sqrt(dist)` (una variable externa). Cuando el variograma baja al agregar la variable, esa variable explica parte de la variación: es la idea de la regresión kriging.
- **Corrección del script:** el comentario dice "\[using ordinary kriging\]" pero la fórmula `log(lead) ~ x + y` es **kriging universal** (kriging con tendencia en las coordenadas).
- **Corrección del script:** el comentario "Modelo distancia # euclidiana" es inexacto: en *meuse*, `dist` es la **distancia al río**, una variable explicativa, no la distancia entre puntos.
- **Conexión con el módulo 9:** en clase la regresión es un random forest. Es el puente hacia la segunda mitad del día 8, donde empieza el machine learning.

### 8.5 Desde el agente

- Herramientas: `variograma(variable)`, `predecir_en_punto(variable, latitud, longitud)` (devuelve valor e incertidumbre), `mapa_kriging(variable)` y `comparar_modelos(variable)` (kriging frente a random forest, XGBoost y procesos gaussianos).
- Pregunta de ejemplo: "¿Cuánta lluvia anual se estima en la EPN y qué tan segura es la estimación?".

## Módulo 9 · Machine learning, deep learning y cierre

**Las secciones 9.1 y 9.2 se ven en el día 8** (en el código, dentro del módulo 08), con la lluvia y la temperatura del INAMHI. **El día 9 es el módulo 09 completo** (9.3 a 9.9): validación espacial, Optuna, SHAP, red neuronal, red de grafos y cierre. *El antiguo módulo 10 quedó como 9.6 a 9.9.*

### 9.1 Convertir el espacio en variables

#### A · Para la charla

Un modelo de machine learning no "ve" el mapa: solo ve columnas. Nuestro trabajo es traducir la ubicación a columnas que el modelo entienda:

| Variable | Qué mide | Ejemplo |
| --- | --- | --- |
| **Distancia** | Qué tan lejos está algo importante | Metros a la UPC (Unidad de Policía Comunitaria) más cercana |
| **Conteo en un radio** | Cuántas cosas hay alrededor | Bares a menos de 500 m |
| **Rezago espacial** | El promedio de los vecinos | Tasa de delitos promedio de las parroquias que colindan |
| **Coordenadas** | Dónde está | Este y norte en metros (EPSG:32717) |

> **Gancho:** "Dime con quién andas y te diré quién eres: eso, en Python, se llama rezago espacial."

#### B · Para el expositor

- **Rezago espacial:** `libpysal.weights.lag_spatial(w, y)` con la matriz de pesos del módulo 7 estandarizada por filas. Conecta los dos módulos: el I de Moran usa esta misma idea.
- **Distancia al más cercano:** `gpd.sjoin_nearest(puntos, upc, distance_col="distancia_m")`, siempre en EPSG:32717 para que salga en metros.
- **Cuidado con la fuga de información:** si el rezago se calcula con datos del periodo que se quiere predecir, el modelo "hace trampa". Las variables se calculan con el periodo anterior.

### 9.2 Los modelos: random forest, XGBoost y procesos gaussianos

#### A · Para la charla

- **Árbol de decisión:** una cadena de preguntas de sí o no ("¿está a menos de 300 m de un bar?").
- **Random forest:** muchos árboles que votan; cada uno ve una parte distinta de los datos.
- **XGBoost:** árboles en fila, donde cada uno corrige los errores del anterior.

- **Procesos gaussianos** (*decisión del 6 dic*): el kriging visto como machine learning. Con solo las coordenadas, es el mismo kriging; con más variables (la altura), aprende como un modelo y además dice **qué tan seguro** está, cosa que los árboles no hacen.

> **Gancho:** "Random forest es una asamblea barrial: todos opinan y gana la mayoría. XGBoost es la reunión de directiva: cada uno arregla lo que el anterior dejó mal. Y el proceso gaussiano es el kriging que fue a la universidad."

#### B · Para el expositor

- **Librerías:** `sklearn.ensemble.RandomForestRegressor`, `xgboost.XGBRegressor` y `sklearn.gaussian_process.GaussianProcessRegressor` (sin librerías nuevas).
- **Objetivo en el día 8:** la lluvia y la temperatura del INAMHI, con este, norte, altura y rezago espacial (promedio de las estaciones vecinas, sin la propia). Medición del 6 dic, validación cruzada de 10 grupos: **lluvia** → gana el kriging (342 mm; random forest 360, XGBoost 377, procesos gaussianos 376): con solo la ubicación, el kriging basta. **Temperatura** → gana el machine learning con la altura (procesos gaussianos 0,64 °C, XGBoost 0,71, random forest 0,75; kriging 1,93). Esa es la lección del día.
- **Lección extra:** los modelos de árboles no extrapolan (en la cumbre más alta de la malla, el random forest repite lo más frío que vio).
- **Ajuste de hiperparámetros:** `optuna` se ve en el día 9 (9.4), para afinar a todos los competidores.

### 9.3 Validación cruzada espacial: los modelos compiten

#### A · Para la charla

Si separamos entrenamiento y prueba al azar, un punto de prueba puede tener a su vecino de al lado en el entrenamiento. El modelo "se copia" del vecino y parece mejor de lo que es.

La solución es separar por **zonas**: entrenamos con unos cantones y probamos en otros que el modelo nunca vio.

> **Gancho:** "Es como tomar la prueba con el compañero de al lado: la nota sale altísima, pero no mide lo que sabes. La validación espacial te cambia de aula."

#### B · Para el expositor

- **En Python:** `sklearn.model_selection.GroupKFold` usando el cantón (o bloques de una malla) como grupo **\[Roberts et al., 2017\]**.
- **Mensaje clave:** mostrar en clase las dos notas, la aleatoria y la espacial. La espacial casi siempre es peor y es la honesta. Esa diferencia es el aprendizaje del módulo.
- **La competencia:** kriging, random forest, XGBoost, procesos gaussianos y (en 9.6) la red neuronal, todos con la misma validación espacial. Una tabla con la nota aleatoria y la espacial de cada uno.
- **Conexión con el módulo 7:** la causa es la autocorrelación espacial; puntos cercanos se parecen.

### 9.4 Optuna: afinar a todos los competidores

- **Para la charla:** cada modelo tiene perillas (profundidad de los árboles, tasa de aprendizaje, cuántos árboles). Optuna prueba combinaciones de forma inteligente, aprendiendo de las pruebas anteriores, no al azar.
- **Para el expositor:** un estudio de Optuna por modelo, con la **validación espacial** como nota (si se afina con la nota aleatoria, se afina para hacer trampa); 20 a 30 pruebas por modelo para que corra en minutos. Se compara la tabla de la competencia antes y después de afinar.

> **Gancho:** "Optuna es el mecánico que ajusta el carro antes de la carrera: no cambia el carro, le saca lo mejor."

### 9.5 Explicar el modelo con SHAP

#### A · Para la charla

**SHAP** reparte la predicción entre las variables: cuánto subió o bajó el riesgo por cada una. Se puede poner en un mapa: por qué esta parroquia sale roja.

> **Gancho:** "Al jefe no le basta con 'el modelo dice'. SHAP es la respuesta a '¿y por qué?'."

#### B · Para el expositor

- **En Python:** `shap.TreeExplainer(modelo)`; gráfico resumen y un mapa con el valor SHAP de la variable principal por parroquia.
- **Advertencia:** SHAP explica el modelo, no la realidad. Que la distancia a la UPC pese mucho no prueba que la UPC cause menos delitos.

- **Comparar modelos de árboles:** SHAP del random forest y de XGBoost lado a lado: ¿explican lo mismo con las mismas variables?

### 9.6 Red neuronal: un competidor más

#### A · Para la charla

Una **red neuronal** es una cadena de capas; cada capa mezcla las variables y pasa el resultado a la siguiente. Antes de entrenar hay que decidir algunas perillas, los **hiperparámetros**:

| Perilla | Qué controla | Si se exagera |
| --- | --- | --- |
| Número de capas y neuronas | Qué tan compleja es la red | Memoriza en lugar de aprender |
| Tasa de aprendizaje | Qué tan grandes son los pasos al corregir | Muy alta: no converge; muy baja: tarda una eternidad |
| Épocas | Cuántas veces ve todos los datos | Sobreajuste |
| *Dropout* | Apaga neuronas al azar al entrenar | Muy alto: no aprende |

> **Gancho:** "Ajustar una red neuronal es como afinar una guitarra: si aprietas mucho la cuerda se rompe; si la dejas floja, no suena."

#### B · Para el expositor

- **En Python:** un perceptrón multicapa en `torch` con las mismas variables del módulo 9 y la misma validación espacial, para comparar en igualdad de condiciones.
- **Ser honesto:** en datos de tabla (filas y columnas) los modelos de árboles suelen ganarle a la red neuronal **\[Grinsztajn et al., 2022\]**. Si en clase gana XGBoost, ese es el mensaje, no un fracaso.
- **Optuna** sirve igual que en 9.4 para buscar las perillas.

### 9.7 Redes neuronales sobre grafos (GNN)

#### A · Para la charla

Las parroquias y sus vecinas forman un **grafo**: cada parroquia es un nodo y cada frontera compartida, una conexión (la matriz Queen del módulo 7). Una **red neuronal de grafos** aprende pasándose mensajes: en cada capa, cada parroquia mezcla su información con la de sus vecinas.

- Una capa: la parroquia "escucha" a sus vecinas.
- Dos capas: también escucha a las vecinas de sus vecinas.

> **Gancho:** "Una GNN funciona como el grupo de WhatsApp del barrio: en una vuelta te enteras de lo de tu vecino; en dos, de lo de toda la cuadra."

#### B · Para el expositor

- **Modelo:** GCN (red convolucional de grafos) **\[Kipf y Welling, 2017\]**. Cada capa es, en esencia, un rezago espacial (9.1) seguido de una transformación aprendida. Esa conexión cierra el arco del curso: pesos espaciales → Moran → rezago → GNN.
- **Librería:** `torch_geometric` (`GCNConv`). El grafo sale de `libpysal.weights.Queen` convertido a lista de aristas.
- **Riesgo técnico:** `torch_geometric` puede no tener versión lista para Python 3.14 en Windows. Plan B (regla 15): escribir la capa GCN a mano en `torch` puro con la matriz de vecindad normalizada; son unas 15 líneas y además enseña qué hace por dentro. Probar la instalación antes del curso.
- **Tamaño del problema:** unas 1.000 parroquias en Ecuador; corre en CPU en segundos. No hace falta GPU.

### 9.8 Cierre: de la pregunta al producto

#### A · Para la charla

Demo final con el agente, recorriendo el curso con preguntas encadenadas:

1. "¿Dónde se concentran los incidentes simulados?" (módulos 2 y 7).
2. "¿Qué zonas quedan a más de 15 minutos a pie de una UPC?" (módulo 6).
3. "¿Qué modelo estima mejor la lluvia o el riesgo, y por qué?" (módulos 8 y 9).
4. "Arma un resumen para el jefe con mapa." (módulos 4 y 5).

> **Gancho:** "Empezamos contando puntos en un mapa y terminamos con un analista que no duerme. El que decide sigue siendo usted."

#### B · Para el expositor

- **Mensaje de cierre:** el agente no reemplaza el criterio; cada herramienta que usa la construyó el alumno y sabe cómo validarla.
- **Entregable sugerido:** cada alumno deja funcionando una herramienta nueva del agente con su prueba.
- **Recordar la regla 8:** todo con datos simulados y fuentes públicas.

### 9.9 Desde el agente

- Herramientas propuestas: `competencia_modelos()` (kriging, árboles, procesos gaussianos, red y GNN con validación espacial), `explicar_prediccion(...)` (SHAP) y `riesgo_por_vecindad(parroquia)`.
- Pregunta de ejemplo: "¿Qué modelo predice mejor y por cuánto, con la nota honesta?".

## 11 · Correcciones, decisiones y fuentes

### 11.1 Correcciones al script Estadistica\_espacial.R

| Tema | Lo que dice el script | Corrección |
| --- | --- | --- |
| Vecinos en la malla | Usa KNN para construir torre, alfil y reina | Con k = 4 en una malla regular sale la torre; la contigüidad real se construye con fronteras compartidas (`Rook`, `Queen` de libpysal), no con KNN |
| Distancia de vecindad | Comenta "km" en `dnearneigh` | Con `longlat=FALSE`, 0.0007 está en grados, no en km. En el curso se proyecta a EPSG:32717 y se usa metros |
| Prueba de Moran | `alternative="greater"` sin comentario | Es una prueba de una cola: solo busca agrupamiento, no dispersión. Decirlo en clase |
| Variable analizada | Conteos de delitos | Usar tasas por 100.000 habitantes; los conteos reflejan sobre todo la población |
| Hora del delito | Tratada como número lineal | La hora es circular (las 23 h y la 1 h están cerca). Si se usa, convertir a seno y coseno |
| Pepita (*nugget*) | El comentario describe lo que pasa después del rango | Es la variación a distancia casi cero: error de medición más variación muy fina |
| Kriging en meuse | `log(lead) ~ x + y` marcado como kriging ordinario | Es kriging universal (tendencia en coordenadas) |
| `dist` en meuse | "distancia euclidiana" | Es la distancia al río, una variable explicativa |
| Datos de ejemplo | Gambia (geoR) y meuse | Reemplazar por datos simulados de Ecuador (regla 8) |
| Paquetes | `sp`, `rgdal`, `+init=epsg` | Obsoletos; en el curso ya no se mencionan |

### 11.2 Decisiones pendientes para Ricardo

1. ~~**Datos del módulo 8**~~ · *Resuelto el 6 dic:* estaciones reales del INAMHI (lluvia y temperatura), con NASA POWER y CHIRPS para comparar.
2. **Objetivo del módulo 9:** ¿tasa por parroquia (regresión) o "habrá incidente en la celda" (clasificación)?
3. **GNN:** ¿se prueba `torch_geometric` en tu máquina antes del curso o se va directo al plan B en `torch` puro?
4. **Red vial del módulo 6:** ¿se descarga una vez de OpenStreetMap y se guarda en `datos/generados`, o se usa solo la descarga en vivo para la demo?

### 11.3 Fuentes

- Cressie, N. (1993). *Statistics for Spatial Data*. Wiley.
- Matheron, G. (1963). Principles of geostatistics. *Economic Geology*, 58(8).
- Giraldo, R. (2015). *Introducción a la geoestadística: teoría y aplicación*. Universidad Nacional de Colombia.
- Hengl, T. (2009). *A Practical Guide to Geostatistical Mapping*.
- Anselin, L. (1995). Local indicators of spatial association — LISA. *Geographical Analysis*, 27(2).
- Getis, A. y Ord, J. K. (1992). The analysis of spatial association by use of distance statistics. *Geographical Analysis*, 24(3).
- Campello, R., Moulavi, D. y Sander, J. (2013). Density-based clustering based on hierarchical density estimates. *PAKDD*.
- Roberts, D. R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8).
- Lundberg, S. y Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NeurIPS*.
- Grinsztajn, L., Oyallon, E. y Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on tabular data? *NeurIPS*.
- Kipf, T. y Welling, M. (2017). Semi-supervised classification with graph convolutional networks. *ICLR*.
- Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems*, 65.
- Rey, S., Arribas-Bel, D. y Wolf, L. (2023). *Geographic Data Science with Python*. CRC Press.
- Blog del autor: RPubs 875554, 875556 y 875560 (Ricardo Robayo).
