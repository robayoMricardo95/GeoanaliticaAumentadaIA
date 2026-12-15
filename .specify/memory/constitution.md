# Constitución del proyecto GeoIA con Python

**Propósito**: producto didáctico de geoanalítica en Python que crece módulo a módulo dentro de la
carpeta CursoSeeDatosGeoespaciales. Cada análisis se aprende en un cuaderno, se automatiza en un
paquete, se publica en un tablero y se pone al alcance de un agente de IA, que actúa como
habilitador para consultar y ejecutar en lenguaje natural lo construido en el curso.

## Principios fundamentales

### I. Estructura de cada módulo

1. Todo el proyecto vive en la carpeta raíz CursoSeeDatosGeoespaciales.
2. Cada módulo entrega exactamente cinco piezas:
   - un cuaderno `notebooks/NN_nombre.ipynb`;
   - funciones automatizadas en `geoia/nombre.py`;
   - una página del tablero en `app/pages/NN_nombre.py`;
   - sus herramientas registradas en `geoia/tools.py`;
   - una presentación web en `presentaciones/NN_nombre/index.html`.

   2.1 El tablero tiene un único archivo de entrada, `app/main.py`, que arma el menú con
   `st.Page` y `st.navigation` y agrupa las páginas en secciones (Datos, Tablero, Asistente,
   Análisis). No se usa la navegación automática de la carpeta `pages/`.
3. El cuaderno es para aprender: en él se escriben y explican, paso a paso, las funciones que se
   enseñan en la clase.
4. Los archivos `.py` son para automatizar: al cerrar el módulo, esas mismas funciones pasan a
   `geoia/` como versión oficial. El cuaderno termina importando la versión de `geoia/` y
   comprobando que da el mismo resultado que la escrita en clase.
5. El tablero y el agente usan solo las funciones de `geoia/`. No definen cálculos propios. El
   tablero lee las capas con `st.cache_data`.
6. Las herramientas de `geoia/tools.py` envuelven funciones de `geoia/` y se cargan desde ahí en
   los agentes de `geoia/agentes/`. El agente nunca escribe ni ejecuta código: solo elige
   herramientas y parámetros.
7. Archivos, funciones y parámetros se nombran en español, en snake_case, sin tildes. Los módulos
   se numeran con dos dígitos (01, 02…).

**Razón**: una sola fuente de verdad (`geoia/`) garantiza que lo que se enseña, lo que muestra el
tablero y lo que responde el agente sea siempre el mismo cálculo.

### II. Datos

8. Solo se usan datos simulados de Ecuador y fuentes públicas:
   - los conjuntos de ejemplo incluidos en las propias librerías (geodatasets, scikit-learn,
     libpysal, scikit-gstat y similares; por ejemplo, Meuse);
   - OpenStreetMap, para el mapa de fondo, lugares de interés (colegios, hospitales, UPC) y la
     red vial;
   - capas públicas oficiales: límites de provincias, cantones y parroquias del INEC, población
     del INEC y subcircuitos de policía;
   - la encuesta sociodemográfica del INEC (`Data_Sociodemografica.RData`), anonimizada y
     pública, que se muestra solo agregada por zona, nunca registro por registro;
   - las bases del curso anterior modificadas por el autor con un factor de simulación (por
     ejemplo, `Delitos ECU.xlsx` y los conteos de `Base_Delitos.RData`), que se rotulan
     "simulado".
   - **datos abiertos oficiales agregados**, publicados con licencia abierta por una entidad
     pública del Ecuador y sin datos de personas: por ejemplo, la base de emergencias del ECU 911
     (CC-BY) y las bases del Censo 2022 del INEC. Se guardan solo agregados por zona (parroquia,
     cantón o sector), con un script reutilizable que los prepara y su `fuente.md`, y se rotulan
     "real" con su fuente y su licencia. Las estaciones del INAMHI entran aquí, resumidas por
     estación (normal climatológica);
   - **datos abiertos internacionales de clima y relieve**, sin clave y sin datos de personas (por
     ejemplo, NASA POWER, CHIRPS y la altura SRTM): se consultan **solo en puntos** con un script
     reutilizable, se guardan como tabla pequeña con su `fuente.md` y se rotulan "real",
     "satélite" o "modelo" con su fuente. La regla 10 sigue igual: nunca se baja ni se guarda un
     raster;
   - **datos abiertos oficiales de otros países sobre establecimientos** (por ejemplo, las
     ventas de licor por tienda del estado de Iowa, CC BY 4.0): con licencia abierta, agregados
     por establecimiento, sin datos de personas, preparados con un script reutilizable y su
     `fuente.md`, y rotulados "real" con su fuente.

   Las capas oficiales ya están descargadas y el código las lee desde la carpeta del proyecto;
   nunca las descarga. Los cruces entre capas oficiales se hacen por el código DPA (provincia,
   cantón, parroquia), leído siempre como texto. Fuera de la encuesta del INEC agregada, está
   prohibido usar datos reales de personas. Los datos reales de empresas solo se usan si son
   datos abiertos oficiales de establecimientos, como permite esta misma regla.

   8.1 Carpeta de datos:
   - `datos/publicos/Shape File`: capas espaciales oficiales (límites del INEC y subcircuitos).
     Se leen tal como están.
   - `datos/publicos/StopWords`: listas de palabras vacías para estandarizar direcciones
     (módulo 03).
   - `datos/publicos/Data Points`: bases del curso anterior en R. Todas están modificadas por el
     autor con un factor de simulación, salvo la encuesta sociodemográfica y la población, que son
     del INEC. Se usan como datos del curso según la regla 8. Por su peso no se suben al
     repositorio (van en `.gitignore`): se distribuyen en una carpeta de Google Drive cuyo enlace
     queda en `datos/LEEME.md`, y cada participante las descarga en esta misma carpeta.
   - `datos/generados`: datos creados por `geoia/` (simulados con semilla fija o preparados a
     partir de las fuentes anteriores).

   Las carpetas de origen conservan sus nombres actuales aunque no sigan la regla 7; el código
   las referencia con pathlib.

   8.2 Servicios externos opcionales. Además de las fuentes de la regla 8, el curso puede
   consultar servicios en línea de geocodificación y rutas, siempre como **opción** que nadie
   necesita para completar un módulo:
   - Nominatim (OpenStreetMap): máximo una consulta por segundo, nombre de cliente genérico y
     resultados guardados en `datos/publicos/Nominatim/` (son públicos, ODbL);
   - Google Maps Platform (geocodificación y, desde el módulo 06, rutas y distancias): solo con la
     clave propia de cada participante (`GOOGLE_MAPS_API_KEY` en `.env`). Por sus términos de
     uso, sus resultados no se guardan en el repositorio, en las bases del curso ni en la
     bitácora del agente, no se dibujan sobre mapas que no sean de Google y se muestran con la
     atribución "Google". Sin clave, todo funciona con el catálogo local y Nominatim.

   A estos servicios solo se les envían direcciones o coordenadas simuladas o públicas, nunca
   datos de personas. Las pruebas automáticas no los consultan.
9. Los datos simulados se generan con código en `geoia/` y semilla fija, y se rotulan "simulado"
   en cuadernos, tablero, presentaciones y respuestas del agente.
10. Solo datos vectoriales: puntos, líneas y polígonos. Sin raster: no se usan rasterio,
    rioxarray ni archivos `.tif`.
11. Los datos se guardan en EPSG:4326. Las distancias y áreas se calculan en EPSG:32717
    (UTM 17S). Cada función documenta qué sistema espera y cuál devuelve.

**Razón**: el repositorio es público; los datos deben ser reproducibles, de origen conocido y
libres de información sensible.

### III. Tecnología

12. Python 3.14. Los participantes ya lo tienen instalado; el curso no enseña a instalar Python,
    pero recomienda el instalador **firmado de python.org** (en Windows 11, el Control inteligente
    de aplicaciones puede bloquear ejecutables sin firma). Las dependencias se declaran en
    `requirements.txt` con versiones fijas, y **todas** las versiones, también las de las
    dependencias, quedan fijas en `restricciones.txt` (`-c restricciones.txt`). Se instalan con
    `pip install -r requirements.txt` o, más rápido, con `uv pip install -r requirements.txt`.
    Los pasos están en `INSTALACION.md`.
13. La plataforma principal es Windows: todo debe instalarse y ejecutarse en Windows con
    Python 3.14. Las rutas se construyen con pathlib, nunca escritas a mano.
14. Librerías base: geopandas, shapely, pyproj, geodatasets, matplotlib, folium, mapclassify,
    streamlit, streamlit-folium, osmnx, networkx, libpysal, esda, scikit-gstat, pykrige,
    scikit-learn, xgboost, optuna, shap, torch, torch_geometric, langchain, langchain-anthropic,
    langgraph, langsmith, python-dotenv, pytest y nbmake. Para leer las bases del curso anterior:
    rdata (archivos `.RData`) y openpyxl (archivos `.xlsx`).
15. Una librería que no instale en Windows con Python 3.14 se reemplaza por otra equivalente, y el
    cambio se registra en `CAMBIOS.md`. Cualquier librería nueva se justifica en la especificación
    del módulo.
16. Todo corre en una laptop sin GPU. Ninguna función de clase tarda más de 2 minutos.

**Razón**: los participantes trabajan en sus propias laptops con Windows; el entorno se instala con
un solo comando conocido y responde dentro del tiempo de una clase.

### IV. Agente

17. El modelo de lenguaje es Claude, mediante la API de Anthropic (langchain-anthropic). La clave
    `ANTHROPIC_API_KEY` y los nombres de los modelos (`MODELO_COORDINADOR` y
    `MODELO_ESPECIALISTA`) van en un archivo `.env` que nunca se sube al repositorio. Las demás
    claves opcionales (`GOOGLE_MAPS_API_KEY`, las de LangSmith) van en el mismo archivo. Se incluye
    `.env.ejemplo` con las mismas variables sin valores. Ningún nombre de modelo se escribe en el
    código.
18. El agente se construye con LangChain y LangGraph:
    - cada agente se crea con `create_agent` de LangChain, que corre sobre LangGraph;
    - hay un coordinador y agentes especialistas en `geoia/agentes/`; cada especialista se
      envuelve como herramienta del coordinador (patrón de subagentes);
    - no se usan `create_react_agent` ni `langgraph-supervisor`, que están obsoletos;
    - LangGraph se usa directamente solo cuando un flujo debe seguir pasos fijos, y se justifica
      en la especificación del módulo;
    - la memoria de la conversación usa un checkpointer de LangGraph con un `thread_id` distinto
      por sesión del tablero.

    18.1 LangSmith registra las trazas del agente cuando están definidas `LANGSMITH_TRACING`,
    `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT` en `.env`. Sin esas variables el agente funciona
    igual, sin trazas. Existe un conjunto de evaluación en `tests/evaluacion_agente/` con
    preguntas y la herramienta que debería usar cada una.
19. Cada herramienta tiene nombre en español, una descripción en lenguaje sencillo, parámetros con
    tipo y, cuando sea posible, una lista cerrada de valores válidos. Valida sus entradas y, si
    falla, responde con un mensaje claro.

    19.1 Las herramientas que producen datos para el tablero devuelven dos cosas
    (`response_format="content_and_artifact"`): un resumen corto para el modelo y el resultado
    completo (por ejemplo, un GeoDataFrame) para que el tablero lo dibuje.
20. Cada respuesta del agente en el tablero muestra qué herramienta se ejecutó y con qué
    parámetros.
21. El agente responde solo con resultados de herramientas. Las cifras de una respuesta salen de
    una herramienta. Si ninguna herramienta cubre la pregunta, lo dice en lugar de improvisar.

    21.1 Seguridad del agente:
    - todas las herramientas son de solo lectura: ninguna crea, modifica ni borra archivos de
      `datos/`;
    - el texto que viene dentro de los datos (direcciones, nombres, descripciones) se trata como
      dato, nunca como instrucción;
    - cada pregunta tiene un límite de pasos (`recursion_limit`) para que el agente no entre en
      un ciclo.
22. Sin clave configurada, el tablero funciona completo y solo el chat muestra un aviso de cómo
    activarlo.

    22.1 Cada módulo del 06 al 10 agrega al menos una herramienta nueva al especialista que le
    corresponde, con su prueba y con al menos una pregunta en el conjunto de evaluación.

**Razón**: el agente es un habilitador transparente, verificable y seguro, no una fuente de
cálculos nuevos; nadie queda bloqueado por no tener una clave de API.

### V. Lenguaje y didáctica

23. El público es poco técnico. Todo texto visible (cuadernos, tablero, presentaciones, respuestas
    y errores) está en español sencillo, y cada término técnico se define en una frase la primera
    vez que aparece en el módulo.
24. **Sencillez ante todo.** Quien toma el curso quiere aprender qué es cada método, para qué
    sirve, cuándo se usa y cómo se usa; no la lógica complicada que hay detrás. Por eso:
    - la **presentación** lleva el **qué** y el **porqué**: todas las definiciones, cuándo se usa,
      para qué, sus limitaciones y cómo se lee el resultado (regla 25.2);
    - el **cuaderno** lleva el **cómo**: ejemplos sencillos, fáciles de leer, de aplicar y de
      programar, que muestran cómo se hace, cómo se ajusta y cómo se personaliza. No repite
      definiciones: a lo sumo las recuerda en una línea y remite a la lámina;
    - la **complejidad vive en `geoia/`**: lo largo o difícil (preparar datos, cálculos con muchos
      pasos, mapas largos) se escribe como función del curso, porque la usarán el tablero y el
      agente. En el cuaderno se ve primero en pequeño y después se llama en una línea.

    El orden de cada sección del cuaderno es: recordatorio en una línea → 🔍 el ejemplo pequeño →
    📦 con todos los datos → cómo se ajusta (los parámetros que importan) → el resultado leído en
    palabras. Lo del agente y el tablero va al final del módulo y es corto.

    24.1 **Primero con poquitos, después con todos.** Antes de cada operación sobre la base
    completa (relación espacial, unión por código, unión espacial, distancia, buffer,
    intersección, recorte, conteo por zona), el mismo paso se hace con 2 a 4 elementos (un punto,
    un polígono, pocas filas) que se vean en un dibujo o en una tabla corta. Con ese ejemplo se
    repasan las definiciones. Después se masifica con una línea de pandas o geopandas, o con la
    función del curso, y se cierra el punto. Vale para los tres niveles de resumen.

    24.2 **Código sencillo.** Comparar, contar, filtrar y unir se escribe con pandas o geopandas
    directo, comentado. Una función solo se justifica cuando junta muchos pasos que se repiten
    (cargar y limpiar datos, cambiar de sistema, dibujar mapas largos, fabricar una malla) o cuando
    la usan el tablero o el agente. El porqué de cada resultado va en comentarios del código; el
    Markdown se limita a una introducción corta.

    24.3 **Tres niveles de resumen.** El resumen va siempre antes del código y dice qué se quiere
    lograr; quien lee solo el resumen entiende qué se hizo y por qué.
    - **Nivel 1 · acción corta:** una introducción breve, el código mínimo y el resultado.
    - **Nivel 2 · varios problemas:** una lista numerada «problema → cómo se resuelve» y un código
      corto con cada línea marcada `# 1`, `# 2`…
    - **Nivel 3 · problema largo:** el objetivo y la estrategia en pasos; el código queda escondido
      en un desplegable «Por dentro», y a la vista solo la llamada corta y el resultado, con un
      aviso para ver la función completa.

    24.4 **Primero se ve, después se guarda.** Lo que es contenido de la clase se muestra primero
    con el código desnudo (shapely, geopandas, scikit-learn…), una cosa por línea; después entra la
    función del curso, con una tabla corta de qué agrega. Cada objeto espacial que se construye,
    se dibuja.

    24.5 **El tiempo manda.** Antes de construir o rehacer un módulo se escribe su presupuesto de
    minutos (láminas, cada sección del cuaderno y un colchón) y se recorta lo que no cabe. El autor
    debe poder leer el cuaderno completo en **15 a 30 minutos**; si tarda más, el cuaderno está
    demasiado largo o demasiado difícil. Duración de la clase por módulo: 01 a 03, 2 h 30; 04,
    2 h 15; 05, 2 h 30; **06, 1 h**; **07, 2 h 30**; **08, 5 h**; 09, 2 h 30. Los «Manos a la obra» y los
    talleres son para casa. Lo que sobra va a una carpeta `extras/` o se elimina.

    24.6 **Un ejemplo que se entiende sin pensar.** Cada método se presenta con el ejemplo más
    pequeño que lo muestra funcionando (una malla de 3 × 3, siete zonas, diez estaciones, una
    sola parroquia), dibujado, antes de aplicarlo a los datos del curso. Si para entender el
    ejemplo hay que leer lógica de programación (bucles anidados, diccionarios, funciones
    auxiliares), el ejemplo se simplifica o la lógica pasa a `geoia/`.

25. Cada presentación es una página web (un `index.html` por módulo, sin servidor propio) con el
    mismo estilo de las charlas de la SEE, y cubre los conceptos del módulo antes del código.
    Puede cargar librerías de presentación (reveal.js) y fuentes desde internet (CDN) y usar la
    hoja de estilos común `presentaciones/comun/estilos.css`; por eso necesita conexión para verse
    con su estilo. Las imágenes locales se incrustan en el `index.html` al construirlo.

    25.1 Se permiten tres tipos de imágenes, guardadas en la carpeta de referencia de su módulo
    (`referencias/r/<módulo>/`) y registradas en su `fuentes_imagenes.md`:
    - propias del autor (fotografías y figuras de su tesis de pregrado);
    - históricas de dominio público (por ejemplo, de Wikimedia Commons);
    - con derechos de terceros (por ejemplo, una fotografía de una serie o película), solo como
      **cita con fines educativos**: imagen pequeña, solo en las presentaciones y con la fuente y
      el titular de los derechos visibles en la misma lámina. El autor asume el riesgo de un
      reclamo al publicar en GitHub y GitHub Pages, y la retira si se lo piden.

    25.2 **Qué lleva la presentación.** Todo concepto se define en una lámina antes de usarse
    (si viene de un módulo anterior, con una lámina «Refresco» corta). Cada método tiene su
    **ficha**:
    - **qué es**, con una definición general y sencilla, y de dónde viene (quién lo propuso,
      cuándo y para qué problema) cuando ayuda a entenderlo;
    - **para qué sirve** y **cuándo se usa** (y cuándo no);
    - **qué datos necesita** (puntos, polígonos, una variable continua, conteos…);
    - **cómo funciona**, con una figura propia y un ejemplo de juguete que se vea (no solo una
      fórmula): por ejemplo, una malla que se pinta, un árbol que se parte, una curva que se ajusta;
    - **sus limitaciones** y supuestos;
    - **cómo se lee el resultado**, con el ejemplo del cuaderno y las mismas cifras.

    Las láminas de definiciones muestran sus fuentes. Cada lámina toma como referencia una
    sección del cuaderno (chip «📓 Cuaderno §N»).

    Todas se citan con su fuente y su licencia en cada lugar donde se usen. Las figuras que
    muestran datos reales de delitos se rehacen con datos simulados, salvo las que salen de datos
    abiertos oficiales agregados (regla 8), que se rotulan "real" con su fuente.
26. Cada función pública tiene docstring en español: qué hace, parámetros, qué devuelve y un
    ejemplo.
27. Los mensajes de error dicen qué pasó y cómo corregirlo.

**Razón**: el valor del curso depende de que personas sin formación técnica entiendan y usen lo
construido.

### VI. Cambios a módulos anteriores

28. Un módulo anterior se puede modificar, pero cada cambio se registra en `CAMBIOS.md` con fecha,
    módulo, qué cambió y por qué.
29. Nunca se renombran ni se eliminan funciones, herramientas o parámetros existentes. Se permite
    corregir errores, mejorar el rendimiento y agregar parámetros opcionales con valor por
    defecto. Un comportamiento incompatible se resuelve con una función nueva.
30. Después de cualquier cambio a un módulo anterior, deben pasar todas las pruebas de todos los
    módulos y todos los cuadernos deben ejecutarse sin error.

**Razón**: los participantes reciben el repositorio por etapas; un cambio incompatible rompería
cuadernos y versiones ya entregadas.

## VII. Calidad

31. Cada función pública de `geoia/` tiene al menos una prueba en `tests/` con datos simulados o
    de las librerías.
32. Una prueba de humo con AppTest de Streamlit verifica que el tablero arranca, que todas sus
    páginas cargan y que el agente ve todas las herramientas registradas.
33. Todos los cuadernos se ejecutan de principio a fin sin error (nbmake).
34. Un módulo está terminado solo si existen sus cinco piezas, pasan todas las pruebas en Windows,
    su cuaderno se ejecuta y `CAMBIOS.md` está al día.

## VIII. Entrega y publicación

35. El repositorio se publica en GitHub y crece por clase: al terminar cada módulo se publica una
    versión etiquetada (`modulo-NN`) y los participantes reciben el repositorio en ese estado.
36. Las presentaciones se publican en GitHub Pages desde la carpeta `presentaciones/`, con un
    índice que enlaza las de todos los módulos.
37. Nunca se suben claves, datos privados ni código de infraestructura propia. La carpeta
    `datos/publicos/Data Points` no se sube: se distribuye por Google Drive, con el enlace en
    `datos/LEEME.md`.

## IX. Insumos para las especificaciones

38. Los insumos viven en la carpeta `docs-MdRuta/`, que conserva su nombre aunque no siga la
    regla 7:
    - `docs-MdRuta/pensum.md`: vista general del curso y cómo se conectan los módulos;
    - `docs-MdRuta/modulos-01-03.md`, `docs-MdRuta/modulos-04-05.md` y
      `docs-MdRuta/modulos-06-10.md`: el contenido de cada módulo.
39. Antes de especificar un módulo se leen esta constitución, `docs-MdRuta/pensum.md` y la parte
    del insumo que corresponde a ese módulo. Las correcciones al material en R que señala el
    insumo son obligatorias.

    39.1 El material del curso anterior en R (`referencias/r/`, una carpeta por módulo con su
    código y sus fotografías) y el capítulo publicado del autor en RPubs ("Análisis de datos
    espaciales con R") son solo de inspiración: nunca se ejecutan ni se copian tal cual. Todo lo
    que se tome de ellos se rehace en Python siguiendo esta constitución. El capítulo de RPubs da
    el estilo visual de las presentaciones.

## Gobernanza

- Esta constitución prevalece sobre cualquier otra práctica del proyecto. Las especificaciones,
  planes y tareas de cada módulo (`/speckit-specify`, `/speckit-plan`, `/speckit-tasks`) deben
  verificar su cumplimiento antes de implementarse; toda excepción se justifica por escrito en el
  plan del módulo.
- **Enmiendas**: se proponen con `/speckit-constitution`, indicando qué regla cambia y por qué. La
  enmienda se registra en `CAMBIOS.md`, en el historial de abajo y en el historial de git. Si
  afecta a módulos ya publicados, incluye cómo se adaptan sin violar la regla 29.
- **Versionado** (semántico):
  - MAYOR: se elimina o redefine un principio o regla de forma incompatible.
  - MENOR: se agrega un principio, sección o regla, o se amplía materialmente una existente.
  - PARCHE: aclaraciones, redacción o correcciones sin cambio de significado.
- **Revisión de cumplimiento**: al cerrar cada módulo, antes de publicar la etiqueta `modulo-NN`,
  se revisan las reglas 34 (definición de terminado) y 37 (nada sensible en el repositorio), y se
  confirma que el módulo respeta las secciones I a IX.

## Historial de cambios a esta constitución

- **2026-11-03 · v1.0.0**: ratificación.
- **2026-11-03 · v2.0.0**: dependencias en `requirements.txt` con pip (regla 12); límites del INEC
  y datasets clásicos; principios de imágenes del autor y de material de referencia en R.
- **2026-11-03 · v2.1.0**: capas locales como fuente principal; carpeta de referencia por módulo;
  capítulo de RPubs como referencia.
- **2026-11-26 · v2.2.0**: imágenes históricas de dominio público permitidas.
- **2026-11-28 · v3.0.0**: regla 8 ampliada con OpenStreetMap y capas públicas oficiales (límites
  y población del INEC, subcircuitos de policía), leídas desde la carpeta del proyecto, con cruce
  por código DPA como texto.
- **2026-11-28 · v4.0.0**:
  - Datos:
    - regla 8: OpenStreetMap también para el mapa de fondo, los lugares de interés y la red vial;
    - nueva regla 8.1: estructura de la carpeta de datos (Data Points solo como referencia);
    - regla 37 ampliada: no subir Data Points.
  - Agente:
    - regla 17: solo Claude, sin OpenAI ni PROVEEDOR_LLM, con los modelos en `.env`;
    - regla 18: create_agent, patrón de subagentes y checkpointer;
    - nuevas reglas 18.1 (LangSmith), 19.1 (herramientas con resumen y resultado), 21.1
      (seguridad del agente) y 22.1 (una herramienta nueva por módulo 06 a 10).
  - Tablero:
    - nueva regla 2.1: `app/main.py` con st.navigation;
    - regla 5: caché del tablero;
    - regla 32: AppTest.
  - Librerías (regla 14): se agregan langsmith y mapclassify y se retira langchain-openai.
  - Insumos: nueva sección IX en `docs-MdRuta/` (reglas 38 y 39).
  - Numeración: las reglas siguen la del autor. El contenido de las antiguas reglas 31
    (imágenes) y 32 (material en R) pasa a 25.1 y 39.1.
- **2026-11-29 · v4.1.0**:
  - regla 8: se permiten la encuesta sociodemográfica del INEC (solo agregada) y las bases del
    curso anterior modificadas por el autor con factor de simulación;
  - regla 8.1: `Data Points` pasa de "solo referencia" a "datos del curso", distribuidos por
    Google Drive;
  - regla 14: rdata y openpyxl;
  - regla 37: enlace a Drive en `datos/LEEME.md`.
- **2026-12-01 · v4.2.0**:
  - regla 25: las presentaciones pueden cargar reveal.js y fuentes desde internet y usar la hoja
    de estilos común; ya no se exige que funcionen sin conexión;
  - regla 25.1: se permiten imágenes con derechos de terceros como cita con fines educativos,
    solo en las presentaciones y con fuente y titular visibles.

- **2026-12-04 · v4.3.0**:
  - nueva regla 8.2: servicios externos opcionales (Nominatim y Google Maps Platform con clave
    propia); los resultados de Google no se guardan ni se dibujan sobre mapas que no sean de
    Google;
  - regla 17: las claves opcionales (`GOOGLE_MAPS_API_KEY`, LangSmith) también van en `.env`.

- **2026-12-05 · v4.4.0**:
  - regla 8: se permiten datos abiertos oficiales agregados por zona (por ejemplo, ECU 911 y
    Censo 2022 del INEC), sin datos de personas, preparados con un script reutilizable y
    rotulados "real";
  - regla 25.1: las figuras de datos reales de seguridad son posibles si salen de esos datos
    abiertos oficiales agregados.

- **2026-12-06 · v4.5.0**:
  - regla 8: se permiten datos abiertos internacionales de clima y relieve (NASA POWER, CHIRPS,
    SRTM), consultados solo en puntos, con script reutilizable y `fuente.md`, rotulados "real",
    "satélite" o "modelo"; las estaciones del INAMHI se resumen por estación.

- **2026-12-06 · v4.5.1**:
  - regla 12: se recomienda el Python firmado de python.org; todas las versiones quedan fijas en
    `restricciones.txt`; uv es una alternativa rápida a pip; guía en `INSTALACION.md`.

- **2026-12-06 · v4.6.0**:
  - regla 8: se permiten datos abiertos oficiales de otros países sobre establecimientos (caso de
    negocio del módulo 09: ventas de licor por tienda de Iowa), agregados por establecimiento y sin
    datos de personas.

- **2026-12-08 · v4.7.0**:
  - regla 24.1: en los cuadernos, primero con poquitos y después con todos;
  - regla 24.2: código sencillo, sin funciones para lo simple, y el porqué en comentarios.

- **2026-12-12 · v5.0.0** (MAYOR: se redefine la regla 24):
  - regla 24: sencillez ante todo; la presentación lleva el qué y el porqué, el cuaderno el cómo y
    la complejidad vive en `geoia/`; nuevo orden de cada sección del cuaderno;
  - nuevas reglas 24.3 (tres niveles de resumen), 24.4 (primero se ve, después se guarda), 24.5
    (presupuesto de minutos y lectura del cuaderno en 15 a 30 minutos; 06 dura 1 h y 07, 2 h) y
    24.6 (un ejemplo que se entiende sin pensar);
  - nueva regla 25.2: la ficha de cada método en la presentación (qué es, para qué, cuándo, qué
    datos, cómo funciona con una figura, limitaciones y cómo se lee el resultado).

**Versión**: 5.0.0 | **Ratificada**: 2026-11-03 | **Última enmienda**: 2026-12-12
