# Módulo 01 — Introducción a la geoanalítica con Python

Nov 26, 2026 · @Ricardo Robayo

## Cómo leer este documento

Cada tema tiene dos partes:

- **A · Para la charla.** Lo que se dice frente al público: ejemplos cotidianos, ganchos y chistes, sin jerga. Es la base de las diapositivas.
- **B · Para el expositor.** Lo que debes tener clarísimo aunque no lo digas: definiciones formales con fuente, correcciones al blog, trampas típicas y uso en negocio.

Las referencias van entre corchetes, por ejemplo **\[Tobler, 1970\]**, y están completas al final. Edita, borra o comenta lo que quieras: con tu versión armamos el MD final para Claude Code.

## Alcance: pensum y qué alimenta este documento

Este documento es la base conceptual del primer bloque del curso, los **módulos 1, 2 y 3**: qué es un dato espacial, qué se le puede hacer y cómo dejarlo limpio. Los módulos 4 a 10 tendrán su propio documento cuando lleguemos a ellos.

| N.º | Módulo | Contenido | Antes |
| --- | --- | --- | --- |
| 1 | Fundamentos de datos espaciales | Geometrías, sistemas de coordenadas, capas oficiales y primeros mapas | 1 |
| 2 | Datos y operaciones espaciales | Uniones espaciales, conteo por territorio, buffers, coropléticos y mapas de calor | 2 |
| 3 | Tratamiento de datos | Errores, nulos, duplicados, direcciones, geocodificación y validación de coordenadas | 5 |
| 4 | Tableros en Streamlit | Páginas, filtros, mapas interactivos, tablero con asistentes de IA | 3 |
| 5 | Agentes de IA para geoanalítica | Agente que consulta y genera mapas, multiagente, chat del tablero | 4 |
| 6 | Accesibilidad y cobertura | Red vial, ruta más corta, isócronas, población cubierta | 6 |
| 7 | Estadística espacial | HDBSCAN, I de Moran, LISA y hot spots | 7 |
| 8 | Geoestadística | Variograma, kriging, regresión kriging | 8 |
| 9 | Machine learning espacial | Variables de vecindario, random forest, XGBoost, validación espacial | 9 |
| 10 | Deep learning y cierre | Redes neuronales, redes de grafos, demo final | 10 |

| Sección de este documento | Módulo |
| --- | --- |
| Apertura y secciones 1 a 7 | 1 |
| Sección 8 (tipos de datos y tasas) y Parte II, secciones 10 a 15 | 2 (en el módulo 1, solo un adelanto de 8.1) |
| Sección 9 (cierre con demo del agente) | 1 |
| Geocodificación (mencionada en 1.1) | 3 (Parte III, secciones 16 a 20) |

- [ ] Agregar los conceptos del módulo 2: uniones espaciales, buffers, intersecciones, disolución y mapas de calor.
- [ ] Agregar los conceptos del módulo 3: nulos, duplicados, estandarización de direcciones, geocodificación y validación.
- [ ] Confirmar con la SEE que se puede cambiar el orden del sílabo.

**Enganche:** como los agentes pasan al módulo 5, el módulo 1 abre y cierra con una demo en vivo del producto final (el agente respondiendo una pregunta sobre un mapa).

## Apertura · El gancho

### A · Para la charla

> "Levanten la mano si hoy alguien les preguntó *¿dónde estás?*" (Casi todos la levantan.) "Esa pregunta, que hacemos veinte veces al día, es el corazón de este curso. Cuando pides un taxi por aplicación, cuando Google Maps te dice que llegas en 12 minutos, cuando tu banco te bloquea la tarjeta porque 'compraste' en otro país… detrás hay alguien analizando **dónde** pasan las cosas. Eso es geoanalítica. Y en este curso no solo vamos a entenderla: vamos a construir un producto que cualquiera pueda consultar con una pregunta en español."

### B · Para el expositor

- Hilo conductor del módulo: **dato con ubicación → cómo se representa → cómo se mide → qué tipo de dato es**.
- Mensaje de negocio desde el minuto uno: el curso termina en un **producto de datos** (tablero + agente de IA), no en un cuaderno suelto.

## 1. Visión general: datos que saben dónde están

### 1.1 ¿Qué es un dato espacial?

#### A · Para la charla

Piensen en una factura del supermercado. Tiene fecha, productos, montos… y un dato que casi nadie mira: **la dirección del local**. Con esa dirección, la factura deja de ser solo una compra y se convierte en un **punto en el mapa**.

Eso es un **dato espacial**: un dato que, además de decir *qué* pasó, dice **dónde** pasó. Tiene dos partes, como una persona tiene "quién es" y "dónde vive":

| Parte | Pregunta que responde | Ejemplo: un pedido a domicilio |
| --- | --- | --- |
| **Geometría** | ¿Dónde está y qué forma tiene? | El punto exacto de la entrega |
| **Atributos** | ¿Qué sabemos de él? | Plato, hora, monto, tiempo de entrega |

> **Gancho:** "Si su encebollado llegó frío, el problema no fue la receta: fue la geografía."

#### B · Para el expositor

- **Definición formal.** Una técnica es espacial si y solo si sus resultados **cambian cuando se cambian de lugar** los objetos analizados **\[Goodchild, 2008\]**.
- **Ejemplo para explicarlo:** el ingreso promedio de un grupo no es análisis espacial, porque da igual dónde vivan; el **centro de población** del país sí lo es **\[Longley et al., 2005\]**.
- La ubicación puede venir como coordenadas, como una dirección o como un código de zona (por ejemplo, el código de parroquia del INEC).
- **Para negocio:** casi toda base de clientes ya es espacial sin saberlo, porque tiene dirección. El valor está en convertir esa dirección en un punto (**geocodificar**).

### 1.2 ¿Dónde se encuentran los datos espaciales?

#### A · Para la charla

En los últimos veinte años, casi todo lo que hacemos deja una huella en el mapa:

- el celular en el bolsillo (el GPS sabe más de nuestras rutinas que nuestra familia);
- el pago con tarjeta en la tienda de la esquina;
- la foto que subimos a redes sociales con ubicación;
- la denuncia en el ECU 911;
- el sensor que mide la lluvia en el Pichincha.

> **Gancho:** "Ustedes generan datos espaciales hasta durmiendo: su celular reporta que pasaron ocho horas en el mismo punto. Eso, para un analista, es un *hogar*."

Para practicar sin meternos en líos usamos fuentes **públicas y abiertas**: **OpenStreetMap** (una Wikipedia de calles, parques y hospitales), el **INEC** (límites de provincias, cantones y parroquias) y los **datos de ejemplo** que traen las librerías de Python.

#### B · Para el expositor

- **OpenStreetMap** fue fundado por Steve Coast en 2004, cuando estudiaba en el University College London **\[Wikipedia: OpenStreetMap\]**. Licencia abierta (ODbL): se usa citando "© colaboradores de OpenStreetMap".
- **Regla del curso:** solo datos **simulados** de Ecuador y bases públicas; nada de datos reales de personas ni empresas. Todo dato simulado se rotula "simulado".
- Los mapas de delitos del blog usaban datos reales. Se reemplazan por delitos simulados con semilla fija, que además dan la primera función del paquete del curso.

### 1.3 ¿Para qué sirven y en qué áreas se aplican?

#### A · Para la charla

| Si sé dónde… | …puedo decidir |
| --- | --- |
| viven mis clientes | dónde abrir la próxima sucursal |
| ocurren los robos | dónde patrullar esta noche |
| están los hospitales | qué barrios quedan lejos de una emergencia |
| llueve más | cuándo sembrar o cosechar |
| se concentran mis ventas | a quién dirigir la próxima campaña |

En Ecuador la aprovechan servicios financieros, salud, agricultura, pesca, ecología, climatología, criminología, transporte, comercio y planificación urbana.

> **Gancho:** "Las ferias de Quito ya hacen geoanalítica sin saberlo: la casera que pone el puesto junto a la parada del bus sabe más de ubicación que muchos consultores."

#### B · Para el expositor

- Las tres preguntas que más se venden: **¿Dónde están?** (mapear), **¿Hay un patrón?** (zonas calientes o desatendidas), **¿Qué pasaría si…?** (nueva sucursal, nueva ruta). Corresponden al análisis descriptivo, exploratorio y predictivo.
- Ten a mano un caso propio (banca, seguros o un programa social) para la típica pregunta "¿y esto para qué sirve?".

### 1.4 ¿Por qué Python?

#### A · Para la charla

Antes, analizar mapas exigía programas caros y computadoras especiales. Hoy basta una laptop y software gratuito.

|  | Con clics (QGIS, ArcGIS) | Con código (Python) |
| --- | --- | --- |
| Se parece a… | Pintar a mano | Escribir una receta |
| Si hay que repetirlo mañana | Volver a dar todos los clics | Volver a correr la receta |
| Fuerte en | Dibujar mapas finos | Automatizar, modelar y conectar con IA |

Cuatro razones para Python:

1. **Es el idioma de la IA.** Machine learning, deep learning y agentes viven en Python.
2. **Es el idioma de los programas de mapas.** QGIS y ArcGIS se automatizan con Python.
3. **Usa el mismo motor que todos.** Por debajo, R, QGIS y Python usan las mismas piezas.
4. **Llega hasta el producto.** Con Streamlit, el análisis se vuelve un tablero que otros usan.

> **Gancho:** "Python y R son como Toyota y Chevrolet: la carrocería cambia, pero el motor lo fabrica el mismo proveedor."

#### B · Para el expositor

- **El motor compartido** son tres librerías en C/C++:

| Librería | Qué hace | En Python se usa a través de |
| --- | --- | --- |
| **GDAL** | Lee y escribe casi cualquier formato de mapa | `pyogrio` (dentro de `geopandas`) |
| **PROJ** | Convierte coordenadas entre sistemas | `pyproj` |
| **GEOS** | Operaciones geométricas (cortar, unir, medir) | `shapely` |

- **GeoPandas** nació en SciPy 2013 y llegó a la versión 1.0 el 24 de junio de 2024; desde entonces lee archivos con `pyogrio` y exige `shapely` 2 **\[GeoPandas changelog; Fleischmann, 2024\]**.
- **Corrección del blog:** QGIS no fue el primero en masificar el análisis espacial. ESRI existe desde 1969 y ARC/INFO salió en 1982 **\[Esri, History of GIS\]**. QGIS masificó el SIG **libre**.
- **Corrección del blog:** SIG = **Sistema de Información Geográfica** (no "Georreferenciada").
- **Matiz honesto:** R sigue siendo muy fuerte en estadística espacial clásica; Python es más fuerte en IA y en llevar el análisis a producto **\[Lovelace et al., 2025\]**.
- **Equivalencias para quien viene de R:**

| Para… | R | Python |
| --- | --- | --- |
| Tablas con geometría | `sf` | `geopandas` |
| Geometrías sueltas | `sf` (antes `sp`) | `shapely` |
| Mapa web interactivo | `leaflet` | `folium` o `.explore()` |
| Vecinos y autocorrelación | `spdep` | `libpysal` + `esda` |
| Kriging | `gstat` | `pykrige`, `scikit-gstat` |
| Calles de OpenStreetMap | `osmdata` | `osmnx` |
| Tableros | `shiny` | `streamlit` |

### 1.5 Geoanalítica, análisis espacial, geocomputación: ¿cuál es cuál?

#### A · Para la charla

| Término | En una frase |
| --- | --- |
| **Análisis espacial** | Analizar datos donde el *dónde* cambia la respuesta |
| **Geoanalítica** | Usar ese análisis para tomar decisiones (el nombre "de negocio") |
| **SIG** | El software para guardar, cruzar y dibujar datos con ubicación |
| **Geocomputación** | Hacer todo lo anterior con código, para que se pueda repetir |
| **Geoestadística** | Una rama de la estadística para estimar valores donde no se midió |
| **GeoIA** | Aplicar inteligencia artificial a datos con ubicación |

> **Gancho:** "Es como en la cocina: el análisis espacial es la técnica, la geoanalítica es el plato que se sirve al cliente y la geocomputación es la receta escrita para que salga igual todas las veces."

#### B · Para el expositor

- **Análisis espacial.** Técnicas para encontrar patrones, detectar anomalías o probar hipótesis con datos espaciales; es espacial si sus resultados cambian al reubicar los objetos **\[Goodchild, 2008\]**.
- **Análisis geoespacial.** De Smith, Goodchild y Longley lo usan para todo el espectro de técnicas de los SIG y lo tratan como sinónimo de análisis espacial **\[de Smith, Goodchild y Longley, 2018\]**.
- **Geoanalítica.** No tiene definición académica única: es el término comercial. Preséntalo como "análisis espacial al servicio de una decisión".
- **SIG.** Roger Tomlinson desarrolló desde 1963 el primer SIG computarizado (CGIS) y acuñó el término en 1968; por eso es el "padre del SIG" **\[IEEE Milestone; Esri\]**.
- **Geocomputación.** Se popularizó con la primera conferencia de GeoComputation (Leeds, 1996). Openshaw la describió como aplicar el paradigma de la ciencia computacional a problemas geográficos **\[Openshaw, 2000\]** y como trabajo práctico útil para otros **\[Openshaw y Abrahart, 2000\]**. Definición moderna: investigación, software y aplicaciones que usan datos geográficos para resolver problemas, con foco en reproducibilidad, flexibilidad y desarrollo de herramientas **\[Lovelace et al., 2025\]**.
- **Corrección del blog:** la sección original era casi una traducción del capítulo 1 de *Geocomputation with R*. Se cita y se reescribe con palabras propias.
- **Geoestadística.** Matheron la definió como la aplicación de la teoría de las variables regionalizadas al problema de predecir fenómenos espaciales **\[Wackernagel, citando a Matheron\]**. Nació en la minería **\[Floch, INSEE\]**.
- **GeoIA.** Término reciente, sin definición canónica: en el curso, "IA aplicada a datos con ubicación".

## 2. Una historia breve (y con chiste)

### 2.1 John Snow: el que sí sabía algo

#### A · Para la charla

> **\[Diapositiva 1\]** "¿Quién es John Snow?" (El público piensa en la serie.) "No, no ese. A ese le decían que no sabía nada. **Este sí sabía algo**, y salvó vidas con un mapa."
>
> **\[Diapositiva 2\]** Retrato real del doctor John Snow (1813–1858).

Londres, 1854. Un brote de cólera mata a cientos de personas en pocos días en el barrio del Soho. La creencia de la época era que la enfermedad se contagiaba por el "aire malo". El médico John Snow pensaba distinto: creía que el cólera viajaba por **el agua**.

1. Fue casa por casa preguntando dónde tomaba agua cada familia.
2. Marcó cada muerte en un mapa de las calles.
3. Las muertes se amontonaban alrededor de **una bomba de agua pública en Broad Street**.

Convenció a las autoridades y retiraron la manija de la bomba.

Lo mejor para nuestro curso: en una segunda versión del mapa, Snow dibujó una línea con los puntos que quedaban **a la misma distancia caminando** de la bomba de Broad Street y de las otras bombas. Casi todas las muertes caían dentro. Sin computadora, hizo lo que en el módulo de redes haremos con Python: medir distancias **por las calles**, no en línea recta.

> **Gancho de cierre:** "Snow no tenía Python, ni GPS, ni Google Maps. Tenía zapatos, un cuaderno y una pregunta clara: ¿dónde?"

#### B · Para el expositor

| Lo que suele contarse | Lo que dicen las fuentes |
| --- | --- |
| "Snow quitó la manija" | Habló con la junta de la parroquia el 7 de septiembre de 1854; ellos la retiraron al día siguiente, el 8 **\[UCLA Epidemiology, citando a Snow 1855\]** |
| "Al quitarla se acabó la epidemia" | Snow escribió que para entonces ya había disminuido claramente **\[Snow 1855\]**. Retirarla ayudó a evitar un segundo brote |
| "Descubrió la fuente gracias al mapa" | La sospecha vino de entrevistas y estudios previos; el mapa sirvió sobre todo para **demostrar y convencer** **\[Brody et al., 2000\]** |
| "Hizo un mapa" | Hizo **dos**: uno en su libro de enero de 1855 y otro para el comité de la parroquia, con la bomba bien ubicada y la línea de igual distancia caminando, publicado en agosto de 1855 **\[John Snow Archive, MSU; UCLA\]** |

- **"Padre de la epidemiología":** se puede decir; una placa en Londres lo llama padre fundador **\[Gavi\]**. Lo más preciso: "uno de los padres de la epidemiología moderna".
- **Corrección del blog:** era médico, no estadístico; fue en el **Soho, Londres**, con la bomba de **Broad Street** (hoy Broadwick Street), no "una bomba general".
- **Su prueba estadística más fuerte:** comparó la mortalidad de casas abastecidas por dos compañías de agua; las de agua contaminada tenían mortalidad varias veces mayor **\[Brody et al., 2000\]**. Las fuentes dan cifras distintas: di "varias veces mayor".
- **Concepto detrás de la línea:** hoy se llama **diagrama de Voronoi** (cada zona agrupa los puntos más cercanos a una bomba); Snow lo hizo con distancia caminando **\[Plus Magazine, Cambridge\]**.
- **Imágenes:** retrato y mapa original de Snow son de dominio público (Wikimedia Commons). **No usar fotos ni fotogramas de la serie** (son de HBO y la presentación será pública); el chiste funciona solo con el texto.

### 2.2 La cronología en una diapositiva

#### A · Para la charla

| Año | Qué pasó | Por qué nos importa |
| --- | --- | --- |
| **1854** | John Snow mapea el cólera en Londres | El mapa como prueba |
| **1950** | Moran crea una medida para saber si los vecinos se parecen | Base de la estadística espacial |
| **1960s** | Krige y Matheron estiman oro en minas y nace la geoestadística | Estimar donde no se midió |
| **1963** | Tomlinson crea el primer SIG en Canadá | Mapas en computadora |
| **1970** | Tobler formula la primera ley de la geografía | La idea central del curso |
| **2004–hoy** | OpenStreetMap, GeoPandas y ahora la IA | Datos abiertos, Python y agentes |

La idea que conecta todo, la **primera ley de la geografía** de Waldo Tobler:

> *"Todo está relacionado con todo lo demás, pero las cosas cercanas están más relacionadas que las lejanas."*

> **Gancho:** "Si no me creen, vean el precio de las casas: la suya se parece más a la del vecino que a una en Samborondón."

#### B · Para el expositor

- **Moran (1950):** "Notes on Continuous Stochastic Phenomena", *Biometrika*, 37, 17–23 **\[Moran, 1950\]**. Origen del índice de Moran.
- **Krige y Matheron:** las funciones aleatorias y el kriging son el núcleo de la geoestadística creada por Matheron en los años 60. Dato curioso: "krigeage" lo acuñó Pierre Carlier a fines de los 50 y Matheron lo tradujo como "kriging" en 1963 **\[Chilès y Desassis, 2018\]**.
- **Tomlinson:** CGIS desde 1963; término "sistema de información geográfica" en 1968 **\[IEEE Milestone\]**.
- **Tobler — corrección del blog:** decía 1969. La presentó en 1969 pero la publicó en 1970, y así se cita: *Economic Geography*, 46, 234–240 **\[Tobler, 1970\]**. El artículo era una "película" por computadora del crecimiento de Detroit, y un revisor notó que la idea se parecía a una frase de R. A. Fisher de 1935.
- **Lo que se quitó a propósito:** la historia detallada de GDAL, PROJ, PostGIS, QGIS y de las librerías de Python. Si alguien pregunta: "GeoPandas nació en 2013 y hoy es la herramienta estándar de Python para mapas".

## 3. Datos espaciales: cosas que se cuentan y cosas que fluyen

### A · Para la charla

| Mirada | Qué es | Ejemplos cotidianos |
| --- | --- | --- |
| **Objetos discretos** | Cosas con borde claro, que se pueden contar | Una farmacia, una parroquia, el río Machángara, una parada del Metro |
| **Fenómenos continuos** | Algo que existe en todas partes y cambia poco a poco, sin borde | La temperatura, la altura, la lluvia, el ruido |

> **Gancho:** "¿Dónde termina el frío de Quito y empieza el calor de Guayaquil? No hay una línea: eso es un fenómeno continuo. En cambio, ¿dónde termina Pichincha? Ahí sí hay una línea, aunque la discutan los alcaldes."

Los objetos discretos se representan con **datos vectoriales**: puntos, líneas y polígonos. Lo que sabemos de cada objeto (nombre, población, ventas) se llama **atributo**.

### B · Para el expositor

- **Corrección del blog:** decía que los fenómenos continuos tienen "límites naturales". Es al revés: **no tienen límites definidos**.
- **Corrección del blog:** "mapas" e "imágenes satelitales" no son ejemplos del fenómeno, son **formas de representarlo**. Ejemplos correctos: provincia (objeto) y temperatura (continuo).
- **Los dos modelos de datos:**

| Modelo | Cómo representa el mundo | Bueno para |
| --- | --- | --- |
| **Vector** | Puntos, líneas y polígonos con coordenadas | Objetos discretos |
| **Raster** | Cuadrícula de celdas (píxeles), cada una con un valor, como una foto | Fenómenos continuos |

- **Decisión del curso:** solo vector. Los fenómenos continuos se trabajan con puntos de medición y se estiman en el módulo de geoestadística. Dilo en voz alta para que no parezca un vacío.

## 4. El modelo vectorial: puntos, líneas y polígonos

### A · Para la charla

Todo mapa vectorial se construye con tres piezas, como un juego de Lego:

| Pieza | Qué es | Ejemplo en Quito |
| --- | --- | --- |
| **Punto** | Una ubicación | Una farmacia, un cajero, un accidente |
| **Línea** | Puntos unidos en orden | La ruta del Trole, el río Machángara |
| **Polígono** | Una línea que se cierra y encierra un área | El parque La Carolina, una parroquia |

Cada pieza tiene su versión "en grupo": **multipunto** (todos los cajeros de un banco), **multilínea** (todos los tramos de la Simón Bolívar) y **multipolígono** (Ecuador = continente + Galápagos).

> **Gancho:** "Galápagos es la razón por la que Ecuador no cabe en un solo polígono. Las islas siempre complican todo… hasta los mapas."

**La regla de oro:** en Python las coordenadas van **(longitud, latitud)**: primero "x" (este-oeste), luego "y" (norte-sur). Quito es `(-78.49, -0.21)`. Si se invierte el orden, Quito aparece en el océano Índico.

- **Puntos:** el objeto más simple; un par de coordenadas con atributos (una venta con su hora, monto y producto).
- **Líneas:** puntos unidos en orden, para calles, ríos y rutas. Cada punto se llama **vértice**.
- **Polígonos:** una línea cerrada que encierra un área. Pueden tener **huecos**: un parque con un lago en medio.

### B · Para el expositor

- **Estándar detrás de todo:** *Simple Features* del Open Geospatial Consortium (consorcio que define estándares de datos geográficos). Por eso un polígono es igual en QGIS, R, Python y PostGIS. Tipos: `Point`, `MultiPoint`, `LineString`, `MultiLineString`, `Polygon`, `MultiPolygon`, `GeometryCollection`.
- **Corrección del blog (multipuntos):** agrupar las cafeterías no da un polígono, da un **multipunto**. El área se construye, por ejemplo con la **envolvente convexa** (el polígono más pequeño que encierra los puntos, como una liga estirada alrededor de clavos):

```python
from shapely import MultiPoint

cafeterias = MultiPoint([(-78.494, -0.212), (-78.492, -0.206), (-78.488, -0.205)])
zona_cafeterias = cafeterias.convex_hull   # ahora sí es un polígono
```

- **Corrección del blog (líneas):** los puntos de una línea son **vértices**, no "nodos"; "nodo" se reserva para los cruces en redes de calles.
- **Corrección del blog (polígonos):** un polígono tiene **un anillo exterior** y puede tener **anillos interiores** (huecos).
- **Geometría válida:** un polígono cuyo borde se cruza a sí mismo (forma de "8") es **inválido** y da errores al calcular áreas. `shapely` lo detecta con `is_valid` y lo repara con `make_valid`.
- **GeoDataFrame:** la estructura central de `geopandas`: una tabla con una columna especial `geometry`. Cada fila es un objeto; cada columna, un atributo.
- **Formatos de archivo:**

| Formato | A favor | En contra | En el curso |
| --- | --- | --- | --- |
| Shapefile (.shp) | El más conocido | Varios archivos por capa; columnas de máximo 10 caracteres | Solo para leer datos viejos |
| **GeoPackage (.gpkg)** | Un solo archivo, sin límites raros | Menos conocido | **Recomendado** |
| GeoJSON (.geojson) | Texto legible, ideal para la web | Archivos pesados | Mapas web |

## 5. Ver los datos en un mapa web

*(Antes: "Proyección de polígonos en el mapa".)*

### A · Para la charla

Ya tenemos nuestras piezas; ahora queremos verlas sobre un mapa de verdad, con calles, como en Google Maps. Retomamos el ejemplo clásico: un polígono alrededor de la Politécnica y un marcador donde **"se venden Poliburgers"**. Son tres pasos: dibujar el polígono, convertirlo en tabla con su sistema de coordenadas y mostrarlo en un mapa interactivo.

```python
import folium
import geopandas as gpd
from shapely import Polygon

# 1. Dibujar el polígono (longitud, latitud)
zona_epn = Polygon([
    (-78.493957, -0.211751),
    (-78.492162, -0.206055),
    (-78.488182, -0.205250),
    (-78.485296, -0.208694),
    # … completar con las coordenadas del código original
])

# 2. Convertirlo en tabla con sistema de coordenadas
zona = gpd.GeoDataFrame({"nombre": ["Zona EPN"]}, geometry=[zona_epn], crs="EPSG:4326")

# 3. Mostrarlo en un mapa web
mapa = zona.explore(color="green", style_kwds={"fillOpacity": 0.08})
folium.Marker([-0.208713, -78.488945], popup="Se venden Poliburgers").add_to(mapa)
mapa
```

> **Gancho:** "En R esto tomaba cuatro conversiones de objetos. En Python, tres líneas. No es que Python sea mejor persona; es que llegó después y aprendió de los errores."

### B · Para el expositor

- **Corrección del blog:** "proyección" es otra cosa (sección 6); aquí solo se dibuja sobre un mapa.
- **Corrección del blog:** el código usaba `sp` (`Polygon`, `Polygons`, `SpatialPolygons`), un sistema antiguo de R. En el curso no se menciona.
- **Trampa importante:** `shapely` usa **(longitud, latitud)**, pero `folium.Marker` usa **\[latitud, longitud\]**. Muéstralo en vivo: invierte el marcador y aparece en otro continente.
- **Librerías del módulo:**

| Librería | Papel |
| --- | --- |
| `shapely` | Crear y operar geometrías |
| `geopandas` | Tablas con geometría; `.plot()` para mapas fijos y `.explore()` para interactivos |
| `folium` | Mapas web (la base de `.explore()`) |
| `matplotlib` | Gráficos y mapas fijos |
| `streamlit-folium` | Mostrar los mapas dentro del tablero |

- **Atribución:** el fondo de OpenStreetMap debe mostrar "© colaboradores de OpenStreetMap" (folium lo hace por defecto).

## 6. ¿Qué convierte unos números en un lugar? El sistema de coordenadas

### A · Para la charla

Si les digo **"-78.49 y -0.21"**, ¿es un lugar? Solo si sabemos **en qué sistema** están esos números. Es como decir "nos vemos a las 3": ¿hora de Ecuador o de Madrid? Ese sistema se llama **Sistema de Referencia de Coordenadas** (en inglés, CRS): la regla que convierte números en un punto de la Tierra.

|  | **Geográfico** | **Proyectado** |
| --- | --- | --- |
| Cómo ubica | Con ángulos sobre la Tierra redonda | Sobre un plano, como una hoja |
| Unidades | Grados (latitud y longitud) | Metros |
| Analogía | Un globo terráqueo | Un mapa de papel |
| Sirve para | Guardar y compartir datos | **Medir** distancias y áreas |

Aplanar la Tierra es como **aplanar la cáscara de una naranja**: siempre se rompe o se estira algo. Esa forma de aplanar se llama **proyección**, y ninguna conserva a la vez áreas, distancias, formas y direcciones.

> **Gancho:** "En Google Maps, Groenlandia parece del tamaño de África. En la vida real, África es unas 14 veces más grande. Groenlandia no miente: la proyección sí."

| Código | Nombre | Para qué |
| --- | --- | --- |
| **EPSG:4326** | WGS 84, el del GPS | **Guardar** los datos |
| **EPSG:32717** | UTM zona 17 Sur | **Medir** en metros |

> **Regla del curso:** "Se guarda en grados, se mide en metros."

### B · Para el expositor

| Concepto | Definición sencilla |
| --- | --- |
| **Elipsoide** | La forma matemática de la Tierra: una esfera algo achatada en los polos |
| **Datum** | Cómo se "amarra" ese elipsoide a la Tierra real. WGS 84 es el datum del GPS |
| **Proyección** | La fórmula que aplana la Tierra |
| **CRS** | El paquete completo: datum + (si aplica) proyección + unidades |

- **Corrección del blog:** "representar un mundo tridimensional en uno bidimensional" describe solo al CRS **proyectado**. El geográfico (EPSG:4326) no aplana nada: ubica con ángulos. La figura de la esfera con φ y λ del blog ilustra justamente el geográfico.
- **EPSG:** catálogo público de sistemas de coordenadas, creado en 1985 por el Grupo Europeo de Estudios del Petróleo y público desde 1993. En 2005 pasó a la Asociación Internacional de Productores de Petróleo y Gas (IOGP); "EPSG" quedó como marca **\[EPSG.org, History\]**. EPSG:3857 es la proyección web de Google Maps y OpenStreetMap.
- **Corrección del blog:** enlazaba **epsg.io/32617** (zona 17 **Norte**). Para Ecuador es **32717 (Sur)**.
- **UTM (Universal Transversal de Mercator):** 60 franjas de 6°; dentro de cada una, las medidas en metros son muy precisas.
- **Ecuador no cabe en una sola franja:**

| Zona UTM | Rango de longitud | Qué parte de Ecuador |
| --- | --- | --- |
| 15 y 16 | 96°W a 84°W | Galápagos (partida entre las dos) |
| **17** | 84°W a 78°W | Costa, Sierra y Quito |
| 18 | 78°W a 72°W | Gran parte de la Amazonía |

- Usar 32717 para todo el país distorsiona un poco la Amazonía oriental (del orden de medio por ciento en distancias en el extremo este). Aceptable para clase, pero dilo.
- **Línea equinoccial:** UTM Sur suma 10 000 000 m al eje norte-sur; los puntos al norte de la línea (Esmeraldas, Carchi) quedan con valores mayores a 10 000 000. No es un error.
- **La confusión más frecuente en Python:**

| Método | Qué hace | Analogía |
| --- | --- | --- |
| `set_crs("EPSG:4326")` | **Pone la etiqueta**; no cambia los números | Escribir "dólares" en un sobre que ya tiene dólares |
| `to_crs("EPSG:32717")` | **Transforma** los números | Cambiar los dólares a euros |

- Medir área en EPSG:4326 da "grados cuadrados", que no significan nada; `geopandas` muestra una advertencia.

## 7. Leer capas oficiales y hacer los primeros mapas

### A · Para la charla

Hasta ahora dibujamos polígonos a mano. En la vida real, los mapas ya existen: alguien ya dibujó cada provincia, cantón y parroquia del país. Nuestro trabajo es **leerlos**, revisar que estén bien y ponerlos en un mapa. En Python son cuatro líneas:

```python
import geopandas as gpd

parroquias = gpd.read_file("datos/parroquias.gpkg")
parroquias.crs      # ¿en qué sistema de coordenadas viene?
parroquias.head()   # la tabla: atributos + geometría
parroquias.plot()   # primer mapa
```

Y si lo queremos interactivo, con calles de fondo: `parroquias.explore()`.

> **Gancho:** "Leer un mapa oficial es como abrir un Excel… solo que una de las columnas es el territorio. Y como todo Excel que nos mandan, antes de usarlo hay que revisar que no venga con sorpresas."

### B · Para el expositor

- **Revisión en cuatro pasos al leer cualquier capa:**
  1. **Sistema de coordenadas:** `capa.crs`. Si viene vacío, `set_crs` con el que diga la fuente; si viene en otro, `to_crs("EPSG:4326")` para guardar.
  2. **Geometrías válidas:** `capa.is_valid.all()`; si no, `make_valid`.
  3. **Códigos como texto:** los códigos de provincia, cantón y parroquia llevan ceros a la izquierda (por ejemplo "01"). Leídos como número pierden el cero y luego no cruzan con otras tablas.
  4. **Tamaño:** capas muy detalladas hacen lentos los mapas web; `simplify` las aligera para mostrar, nunca para medir.
- **Formatos:** `read_file` lee shapefile, GeoPackage y GeoJSON (por debajo usa GDAL a través de `pyogrio`).
- **Primeros mapas:** `.plot(column="...")` para un mapa fijo coloreado por una columna; `.explore()` para uno interactivo. Los coropléticos con tasas se ven en el módulo 2.
- **Ojo con la constitución:** la regla 8 solo nombra como fuentes los ejemplos de las librerías y OpenStreetMap. Para usar los límites del INEC hay dos caminos: agregar "capas públicas oficiales de límites (INEC)" a la regla 8, o sacar los límites de OpenStreetMap con `osmnx`. **Decidido (28 nov): INEC. La regla 8 ya se amplió y OpenStreetMap queda solo para vías.**
- **Fuente de descarga:** las capas del INEC ya están descargadas en la carpeta de datos del proyecto (nxprovincias, nxcantones, nxparroquias); el código las lee desde ahí y no las descarga.

## 8. Los tres tipos de datos espaciales · Módulo 2

*(Antes: "Áreas espaciales". El título confundía: dos de los tres tipos no son áreas.)*

### 8.1 La idea general

#### A · Para la charla

Antes de analizar cualquier dato espacial hay que hacerse **una sola pregunta: ¿qué es lo que varía por azar?** La respuesta lo clasifica en uno de tres tipos:

| Tipo | Qué tengo | Ejemplo cotidiano | La pregunta típica |
| --- | --- | --- | --- |
| **1. Geoestadístico** | Mediciones en algunos puntos de algo que existe en todas partes | La temperatura en las estaciones meteorológicas | ¿Cuánto hace en mi casa, donde no hay estación? |
| **2. De áreas (lattice)** | Un valor por cada zona | Tasa de robos por parroquia | ¿Las parroquias con más robos están juntas? |
| **3. Patrón de puntos** | La ubicación de eventos | Dónde ocurrió cada accidente | ¿Los accidentes se amontonan en ciertas esquinas? |

> **Gancho:** "Es como el clima, la libreta de calificaciones y los mosquitos. El clima está en todas partes y solo lo medimos en algunos puntos. Las notas vienen por materia, ya agrupadas. Y los mosquitos… aparecen donde les da la gana."

#### B · Para el expositor

- **Fuente:** Noel Cressie, *Statistics for Spatial Data* (1993), organiza todo el libro en datos geoestadísticos, de lattice y patrones de puntos **\[Cressie, 1993\]**.
- **La diferencia formal** es qué es fijo y qué es aleatorio **\[IGI Global, citando a Cressie, 1993\]**:
  - **Geoestadístico:** región **fija y continua**; lo aleatorio es el valor medido.
  - **Lattice:** región **fija, formada por zonas que se pueden contar**; lo aleatorio es el valor de cada zona.
  - **Patrón de puntos:** lo aleatorio son **las ubicaciones mismas**.
- **Corrección de fondo del blog:** "fijo" no significa "área elegida por el investigador", sino que las ubicaciones o zonas **no son aleatorias**: están dadas de antemano.
- La frontera no siempre es nítida: una imagen satelital de baja resolución puede tratarse como lattice y una de alta como geoestadística **\[Zhou, apuntes de estadística espacial\]**.
- **Qué NO se explica aquí:** cómo se analiza cada tipo (variograma, kriging, índice de Moran, pruebas de aleatoriedad). Eso va en sus módulos. Aquí solo se aprende a **reconocer** el tipo.

### 8.2 Tipo 1 · Datos geoestadísticos

#### A · Para la charla

Queremos saber cuánta lluvia cae en todo Quito. Llueve en todas partes, pero solo hay estaciones en algunos puntos: tenemos **mediciones en puntos de algo que es continuo**. El objetivo típico es **estimar el valor donde no se midió**: ¿cuánto llovió en mi barrio si la estación más cercana está a tres kilómetros? Eso se llama **interpolar**.

Otro ejemplo: si medimos la producción de banano en algunos puntos de la finca, podemos estimar cuánto se produciría en el resto, incluso en zonas aún sin sembrar.

> **Gancho:** "Interpolar es lo que hacen las abuelas cuando dicen *si en la casa de la vecina llovió, aquí también llovió*. La geoestadística hace lo mismo, pero con matemáticas y diciendo qué tan segura está."

#### B · Para el expositor

- **Definición:** mediciones de un fenómeno que **varía de forma continua**, observado en un número finito de ubicaciones; por ejemplo, la velocidad del viento donde hay turbinas **\[revisión arXiv 2607.23063, citando a Cressie, 1993\]**.
- **¿Geoestadística es interpolar?** En buena medida sí: primero mide cuánto se parecen los puntos según su distancia, luego estima, y además da el margen de error. No toda interpolación es geoestadística (hay métodos que solo promedian vecinos).
- **Corrección del blog:** el investigador elige los **puntos de muestreo**, no "el área".
- **Corrección del blog (imagen):** el mapa de burbujas de Argentina son círculos por provincia, es decir, datos de área. Reemplazar por estaciones simuladas en Ecuador y, al lado, una superficie estimada (malla de puntos coloreada).
- **Para negocio:** estimar demanda, precios de vivienda o calidad de señal celular donde no hay medición.

### 8.3 Tipo 2 · Datos de áreas (lattice)

#### A · Para la charla

Aquí tenemos **zonas con un valor cada una**: robos por parroquia, pobreza por cantón, ventas por zona comercial. Las zonas ya vienen dadas (las dibujó el INEC o el municipio). Como cada valor resume toda la zona, no tiene sentido interpolar: no podemos decir "en esta esquina hubo 3,7 robos".

**El mapa de conteos que miente.** Con el **número** de robos por provincia, Guayas y Pichincha siempre salen en rojo. ¿Son las más peligrosas? No necesariamente: ahí vive más gente. Un mapa de conteos casi siempre termina siendo un mapa de **dónde vive la gente**.

**La solución: la tasa por cada 100 000 habitantes.**

```latex
\text{tasa} = \frac{\text{número de casos}}{\text{población}} \times 100\,000
```

| Cantón (simulado) | Robos | Población | Tasa por 100 000 hab. |
| --- | --- | --- | --- |
| Grande | 1 000 | 2 000 000 | 50 |
| Pequeño | 60 | 40 000 | 150 |

Con conteos, el grande parece 16 veces peor. Con tasas, el pequeño tiene **el triple de riesgo**.

> **Gancho:** "Decir que Quito tiene más robos que Puerto Quito es como decir que una familia de diez come más arroz que una de dos. Cierto, pero no nos dice quién come más por persona."

#### B · Para el expositor

- **Definición:** observaciones agregadas sobre regiones como cantones o distritos; ejemplo clásico, las tasas de enfermedad por unidad administrativa **\[revisión arXiv 2607.23063, citando a Cressie, 1993\]**. Las zonas pueden ser regulares o irregulares **\[SAGE Encyclopedia of Epidemiology\]**.
- **Corrección del blog:** las zonas **vienen dadas** por la división administrativa o censal, no las elige el investigador.
- **Corrección del blog:** "accidentalidad en sitios de una ciudad" son puntos; cambiar por "accidentalidad por parroquia urbana".
- **Por qué funciona la tasa:** es el total de casos dividido para la población, por 100 000 **\[Departamento de Salud de Nueva Jersey\]**. Sirve para comparar grupos de distinto tamaño: dos condados con 10 casos; el de 50 000 habitantes tiene 20 por 100 000 y el de 40 000 tiene 25 **\[FLHealthCHARTS\]**. El 100 000 es convención; también se usa por 1 000 **\[CDC, NCHS\]**. Lo importante es el **mismo denominador** para todas las zonas.
- **Dos advertencias para preguntas avanzadas:** (1) en zonas con poca gente la tasa salta por azar (1 caso en 2 000 habitantes da 50; 2 casos dan 100); (2) si las edades difieren mucho entre zonas, en salud se usan tasas **ajustadas por edad** **\[CDC, NCHS\]**.
- **Imágenes:** rehacer los mapas de "número de delitos" como tasas y con datos simulados. Buena diapositiva: conteo y tasa lado a lado.

### 8.4 Tipo 3 · Patrones de puntos

#### A · Para la charla

Aquí lo interesante **no es un valor medido, sino el lugar mismo** donde ocurren las cosas. Nadie decide dónde ocurre un accidente o dónde anida un pájaro. La pregunta es: **¿cómo están repartidos los eventos?**

| Patrón | Cómo se ve | Ejemplo |
| --- | --- | --- |
| **Aleatorio** | Sin orden, como granos de arroz lanzados al piso | La referencia teórica |
| **Agrupado** | Amontonados en ciertas zonas | Robos alrededor de un centro comercial |
| **Regular** | Repartidos con distancias parecidas, como evitándose | Gasolineras en una carretera, árboles en una plantación |

> **Gancho:** "Las gasolineras se evitan entre ellas; las panaderías del centro, en cambio, se juntan. Ese comportamiento tiene nombre y se puede medir."

#### B · Para el expositor

- **Definición:** lo aleatorio son **las ubicaciones** de los eventos; la primera pregunta es si el patrón muestra aleatoriedad espacial completa, agrupamiento o regularidad **\[Zhou, citando a Cressie, 1993\]**.
- **Aleatoriedad espacial completa:** la hipótesis de que cada evento cae al azar y sin depender de los demás; las pruebas comparan contra ese escenario (en módulos posteriores).
- **Patrón marcado:** si cada evento trae un dato extra (tipo de delito, tamaño del árbol) **\[Zhou\]**. El ejemplo de los árboles del blog es un patrón marcado.
- **Corrección del blog:** "una vez seleccionados los sitios donde medir" contradice la definición: en un patrón de puntos **no se seleccionan sitios**. Se elimina.
- **Corrección del blog:** los eventos son discretos; lo que puede ser continuo es su marca.
- **Imágenes:** los mapas de delitos de Quito y Guayaquil usaban datos reales; rehacerlos con delitos simulados, rotulados "simulado".

## 9. Cierre del módulo 1 · Del mapa de Snow al agente

### A · Para la charla

> "En 1854, un médico tuvo que caminar casa por casa, preguntar, dibujar a mano y convencer a una junta escéptica. Hoy, con lo que vamos a construir en este curso, alguien podrá escribir en un chat *¿dónde se concentran los robos simulados en Quito?* y recibir el mapa en segundos. La pregunta sigue siendo la de Snow: **¿dónde?** Lo que cambió es que ahora la respuesta llega a cualquier persona, no solo a quien sabe programar."

Lo que nos llevamos hoy:

1. Un dato espacial es un dato que sabe **dónde** está.
2. Se representa con **puntos, líneas y polígonos**.
3. Sin un **sistema de coordenadas**, las coordenadas son solo números. **Se guarda en grados, se mide en metros.**
4. Hay **tres tipos** de datos espaciales, y saber cuál tengo decide cómo lo analizo.
5. Próxima clase: cruzar capas y comparar zonas con **tasas, no conteos**.

### B · Para el expositor

- El cierre conecta con el diferenciador del curso: el agente de IA como **habilitador** para consultar y ejecutar lo construido, no como algo que "programa solo".
- **Piezas del módulo (propuesta para la especificación):**

* **Demo en vivo:** como los agentes pasan al módulo 5, este cierre se muestra con el producto final funcionando (el agente respondiendo una pregunta sobre un mapa). Es el enganche para el resto del curso.

| Pieza | Propuesta |
| --- | --- |
| Cuaderno | Leer una capa oficial y revisarla; crear puntos, líneas y polígonos; ver un GeoDataFrame; asignar y transformar el sistema de coordenadas; medir una distancia |
| Funciones | Generar delitos simulados de Ecuador con semilla fija; crear un polígono desde coordenadas; medir en metros; leer y revisar una capa (sistema de coordenadas, validez, códigos como texto) |
| Tablero | Mapa interactivo de los datos simulados sobre las parroquias |
| Agente | Ej.: "muéstrame los delitos simulados de una provincia", "¿a cuántos metros está la EPN del parque La Carolina?" |

# Parte II · Módulo 2: Datos y operaciones espaciales

Base: blog "Manipulación y tratamiento de datos" (RPubs) y los scripts 2, 2.1 y 2.2 del curso en R, reescritos para Python. La sección 8 (tipos de datos y tasas) también es de este módulo.

## 10. Anatomía de un dato espacial y las capas de la clase

### A · Para la charla

Un dato espacial en Python se arma en tres pisos, como una casa:

| Piso | Qué es | En Python | Analogía |
| --- | --- | --- | --- |
| 1. La forma | Una geometría suelta: un punto, una línea, un polígono | `shapely.Point`, `Polygon`… | Un dibujo en una servilleta: tiene forma, pero no sabemos dónde va |
| 2. La forma con dirección | Una lista de geometrías con su sistema de coordenadas | `GeoSeries` | El dibujo pegado en el mapa con chinches |
| 3. La ficha completa | Una tabla: cada fila es un objeto, con sus atributos y su geometría | `GeoDataFrame` | El expediente: quién es, qué hizo y dónde vive |

En este módulo trabajamos con tres capas, como las tres capas de una lasaña:

| Capa | Tipo | De dónde sale |
| --- | --- | --- |
| **Incidentes** | Puntos | Simulados por el curso, con fecha, hora, tipo de delito y parroquia declarada |
| **Vías** | Líneas | OpenStreetMap |
| **Parroquias** | Polígonos | La capa leída en el módulo 1, con su población |

> **Gancho:** "Un mapa es como una lasaña: la gracia no está en cada capa por separado, sino en lo que pasa cuando las juntas."

### B · Para el expositor

- **Equivalencia con el blog (R):** `sfg` (una geometría) → `shapely`; `sfc` (geometrías + sistema de coordenadas) → `GeoSeries`; `sf` (tabla) → `GeoDataFrame`. La idea de los tres pisos es la misma en ambos lenguajes porque los dos siguen el estándar *Simple Features* **\[Dorman et al., 2025\]**.
- **Corrección del blog:** decía que `sfg` significa "sf objects"; significa *simple feature geometry* (geometría de un objeto).
- **Corrección del blog:** el texto dice "usamos EPSG 4236" y el código usa 4326. Es 4326; el 4236 es otro sistema.
- **Corrección del blog:** la comparación con `sp`, `rgdal` y `rgeos` ya no aplica: esos paquetes se retiraron y en Python nunca existieron. Se elimina.
- **Las vías:** se descargan de OpenStreetMap con `osmnx` (por ejemplo, las calles de una parroquia). En este módulo son solo líneas para dibujar, medir y cruzar; tratarlas como red (rutas, isócronas) es del módulo 6.
- **Los incidentes simulados** deben imitar la estructura de la base real del curso en R ("Delitos ECU": fecha, hora, delito, provincia, subcircuito, latitud, longitud), pero sin datos reales (regla 8 de la constitución).

## 11. Trabajar con los atributos sin romper el mapa

### A · Para la charla

La mayor parte del trabajo con mapas no es dibujar: es **ordenar la tabla** que está detrás. Filtrar provincias, crear una columna nueva, juntar dos bases. La buena noticia: un `GeoDataFrame` es una tabla de pandas, así que todo lo que ya saben de tablas funciona, y la geometría viaja sola con cada fila.

| Quiero… | En R (tidyverse) | En Python (pandas) | ¿Conserva el mapa? |
| --- | --- | --- | --- |
| Quedarme con unas columnas | `select()` | `gdf[["col1", "col2", "geometry"]]` | Sí, si incluyo `geometry` |
| Quedarme con unas filas | `filter()` | `gdf.query("poblacion > 10000")` o `gdf.loc[...]` | Sí |
| Crear una columna | `mutate()` | `gdf.assign(tasa=...)` | Sí |
| Ordenar | `arrange()` | `gdf.sort_values("tasa")` | Sí |
| Sacar una columna como lista | `pull()` | `gdf["provincia"]` | No: es solo la columna |
| Filas por posición | `slice()` | `gdf.iloc[5:20]` | Sí |
| Unir con otra tabla | `left_join()` / `inner_join()` | `gdf.merge(tabla, on="codigo", how="left")` | Sí, **si el mapa va a la izquierda** |

> **Gancho:** "Unir tablas es como un matrimonio: si el mapa no entra primero a la iglesia, sale soltero… y sin geometría."

**La tabla de frecuencias.** Antes de mapear, contamos: ¿cuántos delitos de cada tipo hay? En R el curso usaba una función propia, `tablas()`; en Python es una línea:

```python
frecuencias = incidentes["delito"].value_counts().to_frame("frec_abs")
frecuencias["frec_rel"] = frecuencias["frec_abs"] / frecuencias["frec_abs"].sum() * 100
frecuencias["frec_rel_acum"] = frecuencias["frec_rel"].cumsum()
```

### B · Para el expositor

- **La regla del orden en las uniones:** el resultado es un `GeoDataFrame` solo si la tabla espacial va a la izquierda (`parroquias.merge(datos)`); al revés (`datos.merge(parroquias)`) sale una tabla normal y el mapa se pierde. Es la misma advertencia que el blog hacía para R.
- **Unión por código, no por nombre.** El script 2.2 unía los conteos de delitos a las provincias por nombre. Los nombres fallan por tildes, mayúsculas o "Sto. Domingo" vs "Santo Domingo". Se une por el **código DPA** (División Político Administrativa del INEC), leído como texto.
- **Diagnosticar lo que no cruzó:** `merge(..., how="left", indicator=True)` agrega una columna que dice si cada fila encontró pareja. Es la versión ordenada de lo que el script hacía a mano buscando los `NA`.
- **El código DPA es jerárquico:** los 2 primeros dígitos son la provincia, 4 el cantón y 6 la parroquia. El script 2.1 lo usaba para pasar de datos individuales a datos por territorio. En Python: `codigo.str[:2]`, `codigo.str[:4]`, `codigo.str[:6]`.
- **Indexación:** el blog decía que la indexación nativa es más rápida que tidyverse. En pandas ambos caminos son igual de rápidos; se enseña `query` y `loc` por legibilidad.
- **Fuente:** capítulo de operaciones con atributos de *Geocomputation with Python* **\[Dorman et al., 2025\]**.

## 12. Relaciones entre geometrías y uniones espaciales

### A · Para la charla

Hasta ahora uníamos tablas por un código. Pero, ¿qué pasa si el delito no trae el código de parroquia, solo sus coordenadas? Entonces preguntamos al mapa: **¿en qué parroquia cae este punto?** A esas preguntas se les llama **relaciones espaciales**.

| Pregunta | Nombre | En Python | Ejemplo cotidiano |
| --- | --- | --- | --- |
| ¿Se tocan o se cruzan de alguna forma? | Intersecta | `a.intersects(b)` | ¿La ruta del bus pasa por mi barrio? |
| ¿No tienen nada que ver? | Disjunto | `a.disjoint(b)` | Galápagos y Carchi |
| ¿Está completamente adentro? | Dentro de | `a.within(b)` | El parque La Carolina dentro de Quito |
| ¿Solo se rozan en el borde? | Toca | `a.touches(b)` | Dos casas que comparten pared |
| ¿Está a menos de X metros? | A distancia | `a.dwithin(b, 500)` | Farmacias a 500 m de mi casa |

> **Gancho:** "Las relaciones espaciales son como las de Facebook: hay 'es complicado' (intersecta), 'cada uno por su lado' (disjunto) y 'solo nos rozamos en la puerta' (toca)."

**La unión espacial** aplica esa pregunta a toda la tabla de una vez: a cada delito le pega los datos de la parroquia donde cae. Y después contamos:

```python
delitos_con_parroquia = gpd.sjoin(incidentes, parroquias, predicate="within")
conteo = delitos_con_parroquia.groupby("codigo_parroquia").size().rename("delitos")
parroquias = parroquias.merge(conteo, on="codigo_parroquia", how="left").fillna({"delitos": 0})
parroquias["tasa"] = parroquias["delitos"] / parroquias["poblacion"] * 100_000
```

Con eso pasamos de **puntos** (patrón de puntos) a **zonas con un valor** (datos de área): el puente entre los tipos 3 y 2 de la sección 8. Y la última línea es la tasa por 100 000 de la sección 8.3.

### B · Para el expositor

- **De dónde salen estas relaciones:** están definidas por el estándar *Simple Features* con el modelo de las nueve intersecciones (interior, borde y exterior de cada objeto), que es igual en R, Python, QGIS y PostGIS **\[Dorman et al., 2025; Lovelace et al., 2025\]**.
- **El ejemplo del blog (polígono, línea y cuatro puntos) sirve tal cual** y enseña lo más importante: el punto 1 está adentro (intersecta y está dentro), el punto 2 está en el borde (intersecta y toca, pero **no** está dentro). En Python se rehace con `shapely` y los resultados son los mismos.
- **Trampa al contar:** un delito justo en el borde entre dos parroquias "intersecta" a las dos y se cuenta dos veces. Por eso se usa `predicate="within"` y se verifica que cada delito aparezca una sola vez. El valor por defecto de `sjoin` es `"intersects"`.
- **Distancias en metros:** en el blog `st_is_within_distance(p, a, dist = 0.9)` funciona porque son coordenadas inventadas. Con datos reales en EPSG:4326 la distancia estaría en **grados**. Antes de `dwithin` o `sjoin_nearest` se pasa a EPSG:32717.
- **Matriz dispersa vs. densa:** en R `sparse = TRUE` devuelve una lista y `sparse = FALSE` una matriz de verdadero/falso. En Python no hace falta: `sjoin` devuelve directamente la tabla unida. El detalle de memoria del blog se puede omitir en clase.
- **El vecino más cercano:** `gpd.sjoin_nearest(delitos, upc, distance_col="distancia_m")` responde "¿cuál es la UPC (Unidad de Policía Comunitaria) más cercana a cada delito?". Es un buen ejemplo de negocio para cerrar.

## 13. Geoprocesos: buffer, intersección y disolución

### A · Para la charla

Las relaciones de la sección 12 **preguntan**. Los geoprocesos **fabrican geometrías nuevas**:

| Geoproceso | Qué hace | En Python | Ejemplo cotidiano |
| --- | --- | --- | --- |
| **Buffer** | Dibuja una zona a X metros alrededor de algo | `gdf.buffer(500)` | El radio de 500 m alrededor de un colegio donde no se puede vender alcohol |
| **Intersección** | Se queda con la parte que dos capas comparten | `gpd.overlay(a, b, how="intersection")` | Qué parte de una parroquia cae dentro de ese radio |
| **Recorte** | Corta una capa con la forma de otra | `gpd.clip(vias, parroquia)` | Solo las calles de Belén, no las de todo Quito |
| **Disolución** | Junta polígonos que comparten un valor y borra las líneas internas | `gdf.dissolve(by="canton")` | Juntar parroquias para obtener el cantón |

> **Gancho:** "El buffer es la versión geográfica de la distancia social: dibuja la burbuja de dos metros… pero de 500."

**Ejemplo de clase:** ¿cuántos delitos simulados ocurren a menos de 300 m de un colegio? Se dibuja el buffer de cada colegio, se hace una unión espacial con los delitos (sección 12) y se cuenta.

### B · Para el expositor

- **El buffer se mide en las unidades del sistema de coordenadas.** `buffer(500)` en EPSG:4326 dibuja un círculo de 500 **grados**: el planeta entero. Siempre en EPSG:32717 y luego, si hace falta, de vuelta a 4326 para el mapa web.
- **Disolución en el material en R:** el script 2 agrupaba provincias por región con `group_by(Region) %>% summarise_all(mean)`, y sf unía los polígonos sin decirlo. En Python se hace explícito: `provincias.dissolve(by="region", aggfunc="sum")`.
- **Cuidado con el promedio al disolver:** el script promediaba todas las columnas. Para conteos y población se suma (`"sum"`); las tasas se recalculan después con los totales, nunca se promedian (el promedio de tasas no es la tasa de la región).
- **Intersección vs. relación:** `intersects` responde sí o no; `overlay(how="intersection")` devuelve el pedazo compartido. Es la confusión más común en clase.
- **Otras opciones de `overlay`:** `"union"`, `"difference"` (lo que queda fuera del radio) y `"symmetric_difference"`. Basta mencionarlas.
- **Fuente:** capítulo de operaciones geométricas de *Geocomputation with Python* y documentación de geopandas sobre `overlay` y `dissolve` **\[Dorman et al., 2025; GeoPandas\]**.

## 14. Mapas coropléticos, de puntos y de calor

### A · Para la charla

Cada tipo de dato tiene su mapa:

| Mapa | Qué muestra | Sirve para | En Python |
| --- | --- | --- | --- |
| **Coroplético** | Cada zona pintada según su valor | Comparar parroquias (con tasas, nunca con conteos) | `parroquias.explore(column="tasa", scheme="quantiles", k=5)` |
| **De puntos** | Cada evento en su lugar exacto | Ver dónde pasó cada delito | `incidentes.explore(column="delito")` o `folium.CircleMarker` |
| **De grupos** | Puntos que se juntan en un número al alejarse | Muchos puntos sin saturar el mapa | `folium.plugins.MarkerCluster` |
| **De calor** | Una mancha que se intensifica donde hay más puntos | Ver concentraciones a simple vista | `folium.plugins.HeatMap` |

> **Gancho:** "El mapa de calor es el chisme del barrio: te dice dónde hay movimiento, pero no si es cierto. Para comprobarlo, esperen al módulo 7."

**Cómo cortar los colores de un coroplético.** Con cinco colores hay que decidir dónde termina cada uno:

| Corte | Regla | Cuándo usarlo |
| --- | --- | --- |
| Cuantiles | Cada color tiene el mismo número de zonas | La opción por defecto: siempre se ven diferencias |
| Intervalos iguales | Cada color cubre el mismo rango de valores | Datos repartidos de forma pareja |
| Cortes naturales | Agrupa valores parecidos | Datos con grupos claros |

Un mismo dato con tres cortes distintos cuenta tres historias. Por eso el corte se elige y se dice en la leyenda.

**Capas que se prenden y apagan.** Como en los scripts con `addLayersControl`, en folium cada capa se agrega con un nombre y al final `folium.LayerControl().add_to(mapa)`.

### B · Para el expositor

- **Mapa de calor: corrección del material en R.** El script 2.1 llama "mapa de calor" a un coroplético (`fillColor = ~pal(Delitos)`). No lo es: el mapa de calor se calcula desde los **puntos** con una estimación de densidad y no respeta límites de parroquias.
- **Escala logarítmica:** los scripts usaban `trans = "log"` porque los conteos estaban muy dispersos (Guayas y Pichincha aplastaban al resto). Con **tasas** y cortes por cuantiles ese problema casi desaparece, y la leyenda se entiende sin explicar logaritmos.
- **Cortes manuales:** el script 2.1 calculaba cuantiles a mano para `colorBin`. En Python lo hace `scheme="quantiles"`, que usa la librería `mapclassify`. **`mapclassify` no está en la lista de la constitución (regla 14):** hay que justificarla en la especificación del módulo 2 (regla 15).
- **Etiquetas en el centro de cada zona:** los scripts sacaban el centroide convirtiéndolo a texto y cortando caracteres. En Python: `parroquias.representative_point()` y sus `.x` y `.y`. Se usa el **punto representativo** y no el centroide porque el centroide puede caer fuera del polígono (por ejemplo, en una zona con forma de media luna o en un multipolígono como Galápagos).
- **Puntos: no usar "jitter".** Los scripts dibujaban los delitos con `geom_jitter`, que **mueve cada punto un poco al azar** para que no se encimen. En un mapa eso cambia la ubicación real; se usa el punto exacto con transparencia o un mapa de grupos.
- **Trampa de orden en HeatMap:** `folium.plugins.HeatMap` recibe **\[latitud, longitud\]**, al revés que `shapely` (igual que el marcador del módulo 1).
- **Mapas base:** los scripts usaban `Stamen.Toner`; ese servicio cambió de proveedor en 2023 y ahora pide registro (verificar antes de clase). Se usa `tiles="CartoDB positron"` u OpenStreetMap, que no piden clave.
- **Rosa de los vientos y barra de escala:** los scripts las agregaban con `ggspatial`. En mapas web no hacen falta (el mapa ya trae escala); en mapas fijos son opcionales.
- **Fuente:** capítulo de mapas coropléticos de *Geographic Data Science with Python* **\[Rey, Arribas-Bel y Wolf, 2023\]** y capítulo de mapas de *Geocomputation with Python* **\[Dorman et al., 2025\]**.

## 15. Del material en R al módulo 2 en Python

### Qué se toma de cada script

| Material | Qué aporta al módulo 2 | Qué se descarta o se mueve |
| --- | --- | --- |
| Blog "Manipulación y tratamiento de datos" | Los tres pisos del dato espacial, operaciones con atributos, relaciones espaciales con el ejemplo del polígono y los cuatro puntos | La comparación con `sp`, `rgdal` y `rgeos`; la sección de Shiny (va al módulo 4) |
| Script 2 (procesamiento y visualización) | Uniones por código, filtros, agregación por región (disolución), tasa por 100 000, etiquetas en el centro de cada zona | El ajuste fino de `ggplot` (temas, tamaños); el recorte del mapa del mundo |
| Script 2.1 (operaciones espaciales y leaflet) | Mapas base, coroplético con leyenda, capas que se prenden y apagan, relaciones espaciales, agregación de datos individuales por código DPA | La limpieza de latitud y longitud (va al módulo 3) |
| Script 2.2 (gráficas avanzadas) | Mapa de puntos, grupos de puntos, puntos por tipo de delito, coroplético con cortes, puntos sobre polígonos | Lo mismo que 2.1 en limpieza; los subcircuitos (ver abajo) |

### Lo que pasa al módulo 3 (tratamiento de datos)

- **La validación de coordenadas de los scripts 2.1 y 2.2.** Para cada provincia, el script revisaba si el punto caía dentro de la provincia que decía el registro y probaba varias formas de corregir la latitud (poner el punto decimal, el cero o el signo negativo). En Python se hace sin bucles: una unión espacial y comparar la provincia declarada con la detectada. Es exactamente lo que enseña la sección 12, aplicado a limpiar.
- **La limpieza de categorías** (edad, etnia, nivel de educación) del script 2.1.
- **Requisito para el módulo 1:** los incidentes simulados deben traer coordenadas con estos errores sembrados (punto decimal corrido, signo perdido, puntos fuera de Ecuador) para que el módulo 3 tenga qué limpiar.

### Decisiones pendientes

- [ ] **Subcircuitos de policía (Semplades).** Los scripts los usan para mostrar cómo cambia el mapa al pasar de provincia a subcircuito. No están en la regla 8 de la constitución. Decidido (28 nov): se usan, como una forma extra de presentar los datos. Hay que agregarlos a la regla 8.
- [ ] **Datos sociodemográficos** (población, pobreza, educación por cantón): la población por parroquia es indispensable para las tasas. Decidido (28 nov): viene directamente del INEC.
- [ ] **`mapclassify`** para los cortes de color. Aprobado (28 nov): se justifica en la especificación del módulo 2.
- [ ] **INEC u OpenStreetMap** para los límites. Decidido (28 nov): INEC, ya descargado; regla 8 actualizada.

### Piezas del módulo 2 (propuesta para la especificación)

| Pieza | Propuesta |
| --- | --- |
| Cuaderno | Tabla de frecuencias; unión por código DPA; unión espacial delitos → parroquias; conteo y tasa; buffer de 300 m alrededor de colegios; disolución de parroquias en cantones; coroplético, puntos, grupos y calor |
| Funciones (`geoia/operaciones.py`) | `contar_por_zona`, `calcular_tasa`, `zona_de_influencia` (buffer en metros), `unir_por_ubicacion`, `disolver_por`, `mapa_coropletico`, `mapa_de_calor` |
| Tablero | Página con selector de provincia, tipo de delito y tipo de mapa |
| Agente | "¿Qué parroquia tiene la tasa más alta de robos simulados?", "¿cuántos delitos hay a menos de 300 m de un colegio en Quito?" |

# Parte III · Módulo 3: Tratamiento de datos

Base: scripts 3.1 (depuración de direcciones y geocodificación), 3.2 (limpieza de coordenadas de cajeros) y 3.3 (corrección final con subcircuitos y similitud de direcciones), más la validación de coordenadas de los scripts 2.1 y 2.2.

## 16. Diagnóstico de calidad: antes de analizar, revisar

### A · Para la charla

Los datos reales llegan como la ropa del fin de semana: arrugados, mezclados y con una media sin pareja. Antes de mapear hay que revisar. Cinco preguntas bastan:

| Pregunta | Nombre técnico | Ejemplo en los cajeros del curso en R |
| --- | --- | --- |
| ¿Falta información? | Completitud | Cajeros sin latitud ni longitud |
| ¿El dato tiene un formato posible? | Validez | Latitud escrita con coma, con espacios o sin punto decimal |
| ¿Hay registros repetidos? | Unicidad | El mismo cajero reportado cada mes, con coordenadas un poco distintas |
| ¿Los datos se contradicen? | Consistencia | Cayambe registrado en Imbabura (es de Pichincha) |
| ¿El dato coincide con la realidad? | Exactitud | Un cajero de Manta que cae en el mar |

> **Gancho:** "Un cajero en medio del Pacífico no es un error de datos: es un banco muy optimista."

En Python el diagnóstico inicial cabe en pocas líneas:

```python
puntos.isna().sum()                        # nulos por columna
puntos.duplicated(subset=["id_cajero", "mes"]).sum()   # duplicados
puntos[["provincia", "ciudad"]].drop_duplicates()      # combinaciones raras
```

### B · Para el expositor

- **Las cinco dimensiones** son las clásicas de calidad de datos del marco DAMA (completitud, validez, unicidad, consistencia, exactitud). Conviene presentarlas con ese nombre porque el público las va a reencontrar en cualquier empresa.
- **Nombres que deberían ser iguales:** el script 3.2 unifica instituciones a mano (`fct_recode`, por ejemplo "CACEZCH" → "CACECH"). En Python: un diccionario de reemplazos con `.replace()`. Para detectarlos automáticamente se usa la similitud de texto de la sección 17.
- **Provincia y ciudad que no cuadran:** el script corrige siete casos a mano (Santa Elena dentro de Guayas, Cayambe en Imbabura…). La versión robusta es cruzar la ciudad con la tabla oficial de cantones del INEC por código DPA, no corregir caso por caso.
- **Error del script 3.2:** el último caso escribe "EMESRALDAS". Un typo dentro de una corrección crea un error nuevo: buen ejemplo para clase de por qué se corrige contra una tabla oficial y no a mano.
- **Duplicados que no son error:** el mismo cajero aparece cada mes. No se borran: se agrupan por cajero y la repetición se aprovecha para corregir coordenadas (sección 19).
- **Fechas:** el script filtra meses convirtiendo la fecha a texto. En Python se usa `pd.to_datetime` y se filtra por fecha.

## 17. Estandarizar direcciones con reglas

### A · Para la charla

En Ecuador una misma esquina se escribe de mil formas: "Av. Amazonas y Naciones Unidas", "AMAZONAS N36 Y NNUU", "amazonas s/n, frente al CC". Para una computadora son tres lugares distintos. **Estandarizar** es llevarlas todas a una misma forma, en cuatro pasos:

1. **Limpiar el formato:** mayúsculas, quitar tildes, espacios dobles, signos sueltos, "S/N".
2. **Quitar palabras vacías:** las que no ayudan a ubicar ("de", "la", "sector", "ubicado", "frente").
3. **Partir en palabras:** "AMAZONAS NACIONES UNIDAS" → \[AMAZONAS, NACIONES, UNIDAS\].
4. **Comparar:** medir cuánto se parecen dos direcciones contando palabras en común.

> **Gancho:** "En Quito nadie da direcciones: da referencias. 'Donde era el Supermaxi viejo, dos cuadras arriba, la casa del portón verde.' Y luego queremos que la computadora lo entienda."

```python
import re, unicodedata

def limpiar_direccion(texto: str) -> str:
    texto = texto.upper()
    texto = "".join(c for c in unicodedata.normalize("NFD", texto)
                    if unicodedata.category(c) != "Mn" or c == "̃")  # quita tildes, conserva la Ñ
    texto = unicodedata.normalize("NFC", texto)
    texto = re.sub(r"\bS/?N\b", " ", texto)       # sin número
    texto = re.sub(r"[.,\-]", " ", texto)          # signos sueltos
    return re.sub(r"\s+", " ", texto).strip()       # espacios dobles
```

**¿Cuánto se parecen dos direcciones?** Se cuenta qué palabras comparten. Un valor de 1 es idéntico y 0 no tienen nada en común. El script 3.3 usaba esta escala para clasificar:

| Similitud | Decisión |
| --- | --- |
| 0,50 o más | Aprueba |
| 0,40 a 0,49 | Semi aprueba |
| 0,30 a 0,39 | Revisar |
| 0,20 a 0,29 | Existen problemas |
| Menos de 0,20 | Problemas |

### B · Para el expositor

- **La medida del script 3.3** es la similitud del coseno sobre conteos de palabras (`pairwise_similarity` de `widyr`): cada dirección se vuelve un vector de conteos y se mide el ángulo entre ellos. En Python sale con `CountVectorizer` y `cosine_similarity` de scikit-learn, que ya está en la constitución. Alternativa más tolerante a errores de tipeo: `rapidfuzz` (librería nueva, habría que justificarla).
- **Palabras vacías:** el script junta tres listas (`CustomStopWords.xlsx`, la de `tm` y la de Snowball) más una propia ("hipotecaria", "sector", "mz"…) y saca los dígitos de la lista para no borrar números de casa. Se replica con el archivo de `datos/publicos/StopWords` más una lista corta en el código, sin librerías nuevas.
- **La Ñ importa:** el script 3.2 convierte "RUMIÑAHUI" en "RUMINAHUI". Para comparar da igual, pero para mostrar no: la función de arriba quita tildes y **conserva la Ñ**.
- **Correcciones al script 3.3 (errores que conviene no repetir):**
  - Las líneas 145 y 146 aplican `chartr` dos veces sobre la dirección original; la segunda pisa a la primera, así que las tildes ÁÉÍÓÚ nunca se quitan.
  - Dentro de los bucles quedaron valores fijos de prueba (`i = 122`, `j = 1`, `k = 2`, `w = 1`): el código compara siempre el mismo par de direcciones.
  - `for(j in 2:nrow(...)-1)` se lee como `(2:n) - 1` por la precedencia de operadores, no como `2:(n-1)`.
  - `which(valor < 0.30, valor >= 0.20)` no combina las dos condiciones (el segundo argumento de `which` es otra cosa); la categoría "Existen problemas" sale mal.
- **Comparar solo dentro de la misma zona:** el script compara direcciones solo dentro de un mismo subcircuito. Es una buena idea para explicar: reduce comparaciones y evita que "AV. AMAZONAS" de Quito se confunda con la de Lago Agrio. En Python: agrupar por subcircuito antes de comparar.
- **Fuente:** capítulo de minería de texto con palabras vacías y similitud de *Text Mining with R* (Silge y Robinson), que es la base de `tidytext` y `widyr` del script.

## 18. Estandarizar direcciones con IA

### A · Para la charla

Las reglas funcionan con lo previsible. Pero "donde era el Supermaxi viejo" no lo arregla ninguna expresión regular. Ahí entra un modelo de lenguaje: se le da la dirección desordenada y se le pide que la devuelva **en partes**:

| Campo | Ejemplo de salida |
| --- | --- |
| Calle principal | Av. Amazonas |
| Número | N36-152 |
| Intersección | Naciones Unidas |
| Referencia | Frente al centro comercial |
| Cantón | Quito |

Lo importante es el orden: **primero reglas, después IA**, y solo para lo que las reglas no resolvieron. Es más barato, más rápido y más fácil de revisar.

> **Gancho:** "La IA es como ese pana que sabe llegar a todos lados en Quito: increíble, pero de vez en cuando te jura que la calle existe… y no existe. Por eso se le revisa."

### B · Para el expositor

- **Salida con estructura fija:** se le pide al modelo un formato cerrado (campos con nombre) y se valida en Python antes de aceptar la respuesta. Si falta un campo o viene vacío, la dirección queda marcada para revisión, no se rellena.
- **No inventar:** la instrucción al modelo dice que deje vacío lo que no está en el texto. El riesgo típico es que "complete" un número o una intersección que suena lógica.
- **Proveedor:** se usa el mismo de la regla 17 (Claude u OpenAI, elegido con `PROVEEDOR_LLM`). Sin clave configurada, el cuaderno salta este paso y avisa, como exige la regla 22.
- **Costo y tiempo:** se aplica a una muestra pequeña (por ejemplo 30 direcciones simuladas) para cumplir la regla 16 (menos de 2 minutos).
- **Medir, no creer:** se compara el resultado de las reglas, el de la IA y una versión correcta conocida (las direcciones simuladas se generan desde una versión limpia, así que la respuesta correcta se conoce). Con eso se calcula qué porcentaje acierta cada método.
- **Conexión con el producto:** esta misma función se registra después como herramienta del agente ("estandariza esta dirección"), en el módulo 5.

## 19. Geocodificación y validación de coordenadas

### A · Para la charla

**Geocodificar** es convertir una dirección en un punto del mapa: de "Av. Amazonas y Naciones Unidas, Quito" a (-78.48, -0.18). Es lo que hace Google Maps cada vez que escribimos a dónde vamos.

Pero tener coordenadas no significa tener buenas coordenadas. El curso en R usaba una idea muy poderosa: **un semáforo de calidad**. Cada punto pasa por filtros, en orden, y recibe una etiqueta según cómo se ganó su lugar en el mapa:

1. **¿Está dentro de Ecuador continental?** Si cae en el mar o en Perú, sigue al paso 3.
2. **¿Cae en la provincia que dice el registro?** Si sí: calidad **alta**.
3. **¿El mismo cajero tiene un punto bueno en otro mes?** Se usa ese: calidad **media por herencia**.
4. **¿Queda a menos de 200 m del borde de su provincia?** Probablemente es el borde mal dibujado: calidad **media por distancia**.
5. **¿Se arregla moviendo el punto decimal o poniendo el signo menos?** Se prueban las correcciones típicas: calidad **baja**.
6. **Nada funcionó:** queda **sin corregir** y no entra al análisis.

| Semáforo | Calidad | ¿Se usa? |
| --- | --- | --- |
| Verde | Alta | Sí, en todo |
| Amarillo | Media (herencia o distancia) | Sí, avisando |
| Naranja | Baja (corregida por formato) | Con cuidado, revisar |
| Rojo | Sin corregir | No |

> **Gancho:** "Las coordenadas son como los chismes: hay que preguntar de dónde salieron antes de creerlas."

### B · Para el expositor

- **Rango de Ecuador continental usado en los scripts:** latitud de -5,016 a 1,682 y longitud de -81,084 a -75,187. Galápagos queda fuera a propósito.
- **Corrección de longitud del script:** quita signos y puntos, pone el punto después de los dos primeros dígitos y agrega el signo menos. Funciona porque toda la longitud continental empieza con -7X u -8X; **no sirve para Galápagos**. Hay que decirlo.
- **Corrección de latitud:** el script prueba diez versiones (punto tras el primer dígito, "0.", "0.0", con y sin signo menos…) en diez bloques repetidos. En Python se generan todas las versiones de una vez y se queda la primera que cae en la provincia declarada. **Si dos versiones caen en la misma provincia, el punto es ambiguo y va a revisión**: es lo que el script verificaba al final con su aviso de "PELIGRO: existen cruces".
- **Validación sin bucles:** el script recorre provincia por provincia. En Python es una unión espacial de todos los puntos contra las provincias (sección 12) y comparar la provincia detectada con la declarada en una columna.
- **Distancias de 100, 150 y 200 m:** en R funcionaban en metros porque `sf` usa geometría esférica con coordenadas geográficas. En Python `shapely` mide en el plano: **hay que pasar a EPSG:32717** antes de usar `dwithin`.
- **Herencia entre meses:** el script promedia las coordenadas buenas del mismo cajero. Mejor la **mediana**, que no se mueve con un punto raro. El propio script sugiere usar la dispersión (varianza) como medida de calidad: buena idea para mostrar.
- **Corrección importante: imputar al centroide.** Al final, el script 3.2 asigna a los cajeros sin coordenadas el centro de su provincia. Eso crea **puntos falsos amontonados** en el centro de cada provincia, que después parecen clusters en el módulo 7. Si se imputa, se marca como "imputado" y se excluye de cualquier análisis de puntos.
- **Asignar subcircuito:** el script 3.3 recorre subcircuito por subcircuito con `st_intersects`. En Python es una sola unión espacial con `predicate="within"`.
- **Geocodificar en clase (decisión pendiente):**
  - **Google** (lo que usaba el script 3.1 con `ggmap`): preciso, pero de pago, pide clave y sus términos limitan guardar los resultados y mostrarlos en mapas que no sean de Google.
  - **Nominatim** (el geocodificador de OpenStreetMap, con la librería `geopy`): gratis, pero su política de uso permite como máximo una consulta por segundo y no se usa para cargas masivas.
  - **Catálogo local simulado:** se geocodifica contra una tabla de calles e intersecciones simuladas. No depende de internet y siempre da el mismo resultado.
- **Fuente:** el enfoque del semáforo coincide con la dimensión de exactitud de DAMA y con la idea de registrar el linaje (de dónde salió cada dato).

## 20. Del material en R al módulo 3 en Python

### Qué se toma de cada script

| Script | Qué aporta al módulo 3 | Qué se descarta o se corrige |
| --- | --- | --- |
| 3.1 Consulta de direcciones | Limpieza de direcciones con expresiones regulares (mayúsculas, S/N, espacios, tildes); geocodificación | **La clave de Google escrita en el código**; la dependencia de Google |
| 3.2 Limpieza de coordenadas de cajeros | Diagnóstico, unificación de nombres, provincia vs. ciudad, corrección de longitud y latitud, herencia entre meses, distancia al borde, semáforo de calidad | Los diez bloques repetidos (se generan de una vez); el promedio (mediana); la imputación al centroide sin marca |
| 3.3 Corrección final | Asignación de subcircuito; palabras vacías; similitud de direcciones dentro de cada subcircuito; escala de aprobación | Los valores fijos de prueba dentro de los bucles; las dos líneas de `chartr`; el `which` mal combinado |
| 2.1 y 2.2 (validación) | Punto dentro de su provincia y corrección de latitud por patrones | Se unifica con el semáforo del 3.2 |

### Seguridad

- [ ] **Revocar la clave de Google del script 3.1** en la consola de Google Cloud y crear una nueva si se necesita. Si algún día se usa, va en `.env` (regla 17), nunca en el código.

### Decisiones pendientes

- [ ] **Geocodificación en clase:** Google, Nominatim (OpenStreetMap con `geopy`) o catálogo local simulado. Recomendación: catálogo local para el cuaderno y el tablero, y una demo corta con Nominatim de 10 a 20 direcciones para que vean el servicio real.
- [ ] **Similitud de texto:** scikit-learn (ya aprobada) o `rapidfuzz` (nueva, mejor con errores de tipeo). Recomendación: scikit-learn.
- [ ] **Cajeros:** la base `Cajeros_2020.xlsx` del curso anterior tiene datos reales de bancos (empresas). Se reemplaza por **puntos de atención simulados** con la misma estructura y los mismos tipos de error.

### Qué deben traer los datos simulados (requisito para el módulo 1)

| Error sembrado | Para enseñar |
| --- | --- |
| Latitud sin punto decimal, con coma o con espacios | Validez y corrección por patrones |
| Signo menos perdido | Corrección por patrones |
| Puntos en el mar, en Perú o en Colombia | Rango de Ecuador |
| Puntos a menos de 200 m del borde de su provincia | Distancia al borde |
| El mismo punto en varios meses, con pequeñas variaciones y uno malo | Herencia y mediana |
| Ciudad en la provincia equivocada | Consistencia |
| Coordenadas vacías | Completitud |
| Nombres de institución escritos de varias formas | Unificación de nombres |
| Direcciones con referencias, "S/N", tildes y abreviaturas | Estandarización con reglas e IA |

### Piezas del módulo 3 (propuesta para la especificación)

| Pieza | Propuesta |
| --- | --- |
| Cuaderno | Diagnóstico con las cinco dimensiones; limpieza de direcciones; similitud; estandarización con IA en una muestra; geocodificación; semáforo de calidad paso a paso |
| Funciones (`geoia/tratamiento.py`) | `diagnosticar_calidad`, `limpiar_direccion`, `similitud_direcciones`, `estandarizar_direccion_ia`, `geocodificar`, `validar_coordenadas` (devuelve la columna de semáforo), `corregir_latitud` |
| Tablero | Página con el mapa coloreado por semáforo y el resumen de calidad (cuántos verdes, amarillos, naranjas y rojos) |
| Agente | "¿Cuántos puntos tienen calidad baja en Guayas?", "estandariza esta dirección" |

## Glosario

| Término | Definición sencilla |
| --- | --- |
| Dato espacial | Dato que, además de decir qué pasó, dice dónde |
| Geometría | La parte del dato que dice dónde está y qué forma tiene |
| Atributo | Lo que sabemos del objeto (nombre, monto, fecha) |
| Análisis espacial | Análisis cuyo resultado cambia si cambian las ubicaciones |
| Geoanalítica | Análisis espacial al servicio de una decisión |
| SIG | Sistema de Información Geográfica: software para guardar, cruzar y dibujar datos con ubicación |
| Geocomputación | Trabajar con datos geográficos usando código, de forma repetible |
| Geoestadística | Rama de la estadística para estimar valores de fenómenos continuos donde no se midió |
| GeoIA | Inteligencia artificial aplicada a datos con ubicación |
| Primera ley de Tobler | Todo está relacionado, pero lo cercano más que lo lejano |
| Objeto discreto | Algo con borde claro que se puede contar |
| Fenómeno continuo | Algo que existe en todas partes y cambia poco a poco |
| Vector | Modelo de datos con puntos, líneas y polígonos |
| Raster | Modelo de datos en cuadrícula de celdas; no se usa en el curso |
| Punto / Línea / Polígono | Una ubicación / puntos unidos en orden / línea cerrada que encierra un área |
| Multipunto, multilínea, multipolígono | Varias piezas del mismo tipo tratadas como un solo objeto |
| Vértice | Cada punto que forma una línea o el borde de un polígono |
| Envolvente convexa | El polígono más pequeño que encierra un grupo de puntos |
| GeoDataFrame | Tabla de geopandas con una columna de geometría |
| GeoPackage | Formato de archivo recomendado: un solo archivo por capa |
| Sistema de coordenadas (CRS) | Regla que convierte números en lugares de la Tierra |
| Geográfico / Proyectado | Ubica con grados sobre la Tierra / ubica en metros sobre un plano |
| Proyección | Forma de aplanar la Tierra; siempre distorsiona algo |
| Datum | Cómo se amarra el modelo de la Tierra a la Tierra real |
| EPSG | Catálogo público de códigos de sistemas de coordenadas |
| EPSG:4326 | WGS 84, el del GPS: para guardar |
| EPSG:32717 | UTM zona 17 Sur: para medir en metros en Ecuador continental |
| `set_crs` / `to_crs` | Poner la etiqueta / transformar los números |
| Interpolar | Estimar un valor donde no se midió usando los puntos cercanos |
| Datos geoestadísticos | Mediciones en puntos de algo continuo |
| Datos de áreas (lattice) | Un valor por zona dada |
| Patrón de puntos | Ubicaciones de eventos; lo aleatorio es el lugar |
| Patrón aleatorio / agrupado / regular | Al azar / amontonado / espaciado |
| Patrón marcado | Patrón de puntos donde cada evento trae un dato extra |
| Tasa por 100 000 hab. | Casos divididos para la población, por 100 000; permite comparar zonas de distinto tamaño |
| Diagrama de Voronoi | División del mapa en zonas de "punto más cercano" (la idea de la línea de Snow) |

## Bibliografía

### Libros de Python para datos espaciales

| Libro | Por qué sirve | Acceso |
| --- | --- | --- |
| Dorman, Graser, Nowosad y Lovelace (2025). *Geocomputation with Python*. CRC Press | Gemelo del libro de R que inspiró el blog; ideal para migrar de R a Python | [py.geocompx.org](https://py.geocompx.org/) |
| Rey, Arribas-Bel y Wolf (2023). *Geographic Data Science with Python*. CRC Press | El más estadístico: coropléticos, autocorrelación, patrones de puntos | [geographicdata.science/book](https://geographicdata.science/book) |
| Tenkanen, Heikinheimo y Whipp. *Introduction to Python for Geographic Data Analysis* | El más introductorio; incluye redes de calles | [pythongis.org](https://pythongis.org) |
| McClain (2022). *Python for Geospatial Data Analysis*. O'Reilly | Enfoque de negocio | De pago |
| Wu (2025). *Introduction to GIS Programming* | Práctico, con GeoPandas | [gispro.gishub.org](https://gispro.gishub.org) |

### Fuentes citadas

- Brody, Rip, Vinten-Johansen, Paneth y Rachman (2000). Map-making and myth-making in Broad Street. *The Lancet*, 356(9223), 64–68.
- Chilès y Desassis (2018). Fifty years of kriging. *Handbook of Mathematical Geosciences*. Springer.
- Cressie, N. (1993). *Statistics for Spatial Data* (ed. revisada). Wiley.
- de Smith, Goodchild y Longley (2018). *Geospatial Analysis* (6.ª ed.). [spatialanalysisonline.com](https://www.spatialanalysisonline.com)
- EPSG.org. [History of the EPSG Dataset](https://epsg.org/history.html)
- Esri. [History of GIS](https://www.esri.com/en-us/what-is-gis/history-of-gis)
- Fleischmann, M. (2024). *GeoPandas 1.0 and beyond*. EuroPython 2024.
- Floch, J.-M. *Geostatistics*. En *Handbook of Spatial Analysis*, INSEE.
- GeoPandas. [Changelog, versión 1.0.0 (24 de junio de 2024)](https://geopandas.org/en/stable/docs/changelog.html)
- Goodchild, M. F. (2008). Data Analysis, Spatial. *Encyclopedia of GIS*. Springer.
- IEEE. [Milestone: First Geographic Information System (GIS), 1962–1968](https://ethw.org/Milestones:First_Geographic_Information_System_%28GIS%29,_1962-1968)
- Longley, Goodchild, Maguire y Rhind (2005). *Geographic Information Systems and Science* (2.ª ed.). Wiley.
- Lovelace, Nowosad y Muenchow. *Geocomputation with R* (2.ª ed.). [r.geocompx.org](https://r.geocompx.org/intro)
- Moran, P. A. P. (1950). Notes on Continuous Stochastic Phenomena. *Biometrika*, 37(1–2), 17–23.
- Openshaw y Abrahart (eds.) (2000). *GeoComputation*. Taylor & Francis.
- Snow, J. (1855). *On the Mode of Communication of Cholera* (2.ª ed.).
- Tobler, W. R. (1970). A Computer Movie Simulating Urban Growth in the Detroit Region. *Economic Geography*, 46, 234–240.
- Wackernagel, H. (2013). *Basics in Geostatistics*. MINES ParisTech.

### Fuentes de apoyo

- CDC, National Center for Health Statistics: notas sobre tasas crudas y ajustadas por edad.
- Florida Department of Health: [FLHealthCHARTS, Crude Rate](https://flhealthcharts.gov/Charts/OpenPage.aspx?tn=667).
- [John Snow Archive, Michigan State University](https://johnsnow.matrix.msu.edu).
- Plus Magazine (Cambridge): John Snow y los diagramas de Voronoi.
- [UCLA, John Snow site](https://epi-snow.ph.ucla.edu).
- Zhou, Y. [Spatial Statistics Lecture Notes, cap. 1](https://zhouyuzhen.github.io/Spatial_Statistics_Lecture_Notes/intro.html).
- Revisión sobre cópulas para datos geoestadísticos, [arXiv 2607.23063](https://arxiv.org/pdf/2607.23063), sección 2.1.
- IGI Global: Exploratory Point Pattern Analysis Modeling (notación de Cressie, 1993).
- Opcionales del blog: Mas, J. F. (2013), *Análisis espacial con R*; Giraldo, R., *Introducción a la geoestadística*.
