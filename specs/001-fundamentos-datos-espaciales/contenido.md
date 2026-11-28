# Módulo 01 — Introducción a la geoanalítica con Python

Nov 26, 2026 · @Ricardo Robayo

> **Guion oficial del módulo.** La parte **A** de cada tema es la base de las diapositivas y de
> las celdas explicativas del cuaderno. La parte **B** va como notas del expositor (tecla **N**
> en la presentación) y como recuadros "Para saber más" en el cuaderno. Los ejemplos de código
> se verificaron en Windows con Python 3.14; los ajustes respecto al borrador están en la
> sección "Ajustes de código" de [spec.md](spec.md).

## Cómo leer este documento

Cada tema tiene dos partes:

- **A · Para la charla.** Lo que se dice frente al público: ejemplos cotidianos, ganchos y chistes, sin jerga. Es la base de las diapositivas.
- **B · Para el expositor.** Lo que debes tener clarísimo aunque no lo digas: definiciones formales con fuente, correcciones al blog, trampas típicas y uso en negocio.

Las referencias van entre corchetes, por ejemplo **\[Tobler, 1970\]**, y están completas al final.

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

**La regla de oro:** en Python las coordenadas van **(longitud, latitud)**: primero "x" (este-oeste), luego "y" (norte-sur). Quito es `(-78.49, -0.21)`. Si se invierte el orden, Quito aparece en la Antártida (latitud −78,49). *(Corregido al implementar: el borrador decía "océano Índico".)*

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

# 1. Dibujar el polígono (longitud, latitud): las 10 esquinas de la zona
zona_epn = Polygon([
    (-78.493957, -0.211751),
    (-78.492162, -0.206055),
    (-78.488182, -0.205250),
    (-78.485296, -0.208694),
    (-78.4865284, -0.2093347),
    (-78.4875284, -0.2093347),
    (-78.490855, -0.210689),
    (-78.4921097, -0.2101194),
    (-78.490337, -0.210937),
    (-78.493629, -0.212509),
])

# 2. Convertirlo en tabla con sistema de coordenadas
zona = gpd.GeoDataFrame({"nombre": ["Zona EPN"]}, geometry=[zona_epn], crs="EPSG:4326")

# 3. Mostrarlo en un mapa web (ojo: folium pide [latitud, longitud])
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
- **Corrección del blog:** enlazaba **epsg.io/32617** (zona 17 **Norte**). Para Ecuador es **32717 (Sur)**. El código del curso anterior en R usaba además **32317**, que es otro sistema: el curso nunca lo usa.
- **UTM (Universal Transversal de Mercator):** 60 franjas de 6°; dentro de cada una, las medidas en metros son muy precisas.
- **Ecuador no cabe en una sola franja:**

| Zona UTM | Rango de longitud | Qué parte de Ecuador |
| --- | --- | --- |
| 15 y 16 | 96°W a 84°W | Galápagos (partida entre las dos) |
| **17** | 84°W a 78°W | Costa, Sierra y Quito |
| 18 | 78°W a 72°W | Gran parte de la Amazonía |

- Usar 32717 para todo el país distorsiona un poco: medido con `pyproj`, el factor de escala es 0,06 % en Quito, 0,46 % en el extremo este de la Amazonía y **1,36 % en Galápagos**. Aceptable para clase, pero dilo.
- **Línea equinoccial:** UTM Sur suma 10 000 000 m al eje norte-sur; los puntos al norte de la línea (Esmeraldas, Carchi) quedan con valores mayores a 10 000 000 (Esmeraldas ≈ 10 106 000 m; Quito ≈ 9 976 800 m). No es un error.
- **La confusión más frecuente en Python:**

| Método | Qué hace | Analogía |
| --- | --- | --- |
| `set_crs("EPSG:4326")` | **Pone la etiqueta**; no cambia los números | Escribir "dólares" en un sobre que ya tiene dólares |
| `to_crs("EPSG:32717")` | **Transforma** los números | Cambiar los dólares a euros |

- Medir área en EPSG:4326 da "grados cuadrados", que no significan nada; `geopandas` muestra una advertencia ("Geometry is in a geographic CRS…").

## 7. Los tres tipos de datos espaciales

*(Antes: "Áreas espaciales". El título confundía: dos de los tres tipos no son áreas.)*

### 7.1 La idea general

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

### 7.2 Tipo 1 · Datos geoestadísticos

#### A · Para la charla

Queremos saber cuánta lluvia cae en todo Quito. Llueve en todas partes, pero solo hay estaciones en algunos puntos: tenemos **mediciones en puntos de algo que es continuo**. El objetivo típico es **estimar el valor donde no se midió**: ¿cuánto llovió en mi barrio si la estación más cercana está a tres kilómetros? Eso se llama **interpolar**.

Otro ejemplo: si medimos la producción de banano en algunos puntos de la finca, podemos estimar cuánto se produciría en el resto, incluso en zonas aún sin sembrar.

> **Gancho:** "Interpolar es lo que hacen las abuelas cuando dicen *si en la casa de la vecina llovió, aquí también llovió*. La geoestadística hace lo mismo, pero con matemáticas y diciendo qué tan segura está."

#### B · Para el expositor

- **Definición:** mediciones de un fenómeno que **varía de forma continua**, observado en un número finito de ubicaciones; por ejemplo, la velocidad del viento donde hay turbinas **\[revisión arXiv 2607.23063, citando a Cressie, 1993\]**.
- **¿Geoestadística es interpolar?** En buena medida sí: primero mide cuánto se parecen los puntos según su distancia, luego estima, y además da el margen de error. No toda interpolación es geoestadística (hay métodos que solo promedian vecinos).
- **Corrección del blog:** el investigador elige los **puntos de muestreo**, no "el área".
- **Corrección del blog (imagen):** el mapa de burbujas de Argentina son círculos por provincia, es decir, datos de área. Reemplazar por estaciones simuladas en Ecuador y, al lado, una superficie estimada (malla de puntos coloreada).
- **Ejemplo clásico para practicar:** el dataset **Meuse** (metales pesados en las llanuras del río Mosa, cerca de Stein, Países Bajos; 155 muestras), con su mapa y la tendencia del plomo según cada coordenada.
- **Para negocio:** estimar demanda, precios de vivienda o calidad de señal celular donde no hay medición.

### 7.3 Tipo 2 · Datos de áreas (lattice)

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
- **Imágenes:** rehacer los mapas de "número de delitos" de la tesis (gráficos 3.3 y 3.4) como tasas y con datos simulados. Buena diapositiva: conteo y tasa lado a lado.

### 7.4 Tipo 3 · Patrones de puntos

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
- **Imágenes:** los mapas de delitos de Quito y Guayaquil de la tesis (gráficos 3.5 y 3.6) usaban datos reales; rehacerlos con delitos simulados, rotulados "simulado".

## 8. Cierre del módulo · Del mapa de Snow al agente

### A · Para la charla

> "En 1854, un médico tuvo que caminar casa por casa, preguntar, dibujar a mano y convencer a una junta escéptica. Hoy, con lo que vamos a construir en este curso, alguien podrá escribir en un chat *¿dónde se concentran los robos simulados en Quito?* y recibir el mapa en segundos. La pregunta sigue siendo la de Snow: **¿dónde?** Lo que cambió es que ahora la respuesta llega a cualquier persona, no solo a quien sabe programar."

Lo que nos llevamos hoy:

1. Un dato espacial es un dato que sabe **dónde** está.
2. Se representa con **puntos, líneas y polígonos**.
3. Sin un **sistema de coordenadas**, las coordenadas son solo números. **Se guarda en grados, se mide en metros.**
4. Hay **tres tipos** de datos espaciales, y saber cuál tengo decide cómo lo analizo.
5. Para comparar zonas, **tasas, no conteos**.

### B · Para el expositor

- El cierre conecta con el diferenciador del curso: el agente de IA como **habilitador** para consultar y ejecutar lo construido, no como algo que "programa solo".
- Las piezas concretas del módulo (cuaderno, funciones, tablero, herramientas y presentación) están definidas en [spec.md](spec.md).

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
