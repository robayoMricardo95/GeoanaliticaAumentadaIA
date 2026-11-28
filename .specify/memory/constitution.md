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
3. El cuaderno es para aprender: en él se escriben y explican, paso a paso, las funciones que se
   enseñan en la clase.
4. Los archivos `.py` son para automatizar: al cerrar el módulo, esas mismas funciones pasan a
   `geoia/` como versión oficial. El cuaderno termina importando la versión de `geoia/` y
   comprobando que da el mismo resultado que la escrita en clase.
5. El tablero y el agente usan solo las funciones de `geoia/`. No definen cálculos propios.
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
   - OpenStreetMap, para vías y lugares de interés;
   - capas públicas oficiales: límites de provincias, cantones y parroquias del INEC, población
     del INEC y subcircuitos de policía.

   Las capas oficiales ya están descargadas: se entregan como archivos en la carpeta de datos del
   proyecto (`datos/publicos/`), con su fuente indicada, y el código las lee desde ahí; no las
   descarga. Los cruces entre capas oficiales se hacen por el código DPA (provincia, cantón,
   parroquia), leído siempre como texto. Está prohibido usar datos reales de personas o de
   empresas.
9. Los datos simulados se generan con código en `geoia/` y semilla fija, y se rotulan "simulado"
   en cuadernos, tablero, presentaciones y respuestas del agente.
10. Solo datos vectoriales: puntos, líneas y polígonos. Sin raster: no se usan rasterio,
    rioxarray ni archivos `.tif`.
11. Los datos que genera el curso se guardan en EPSG:4326. Las capas fuente de `datos/publicos/`
    se conservan como se recibieron, y las funciones que las leen las entregan en EPSG:4326. Las
    distancias y áreas se calculan en EPSG:32717 (UTM 17S). Cada función documenta qué sistema
    espera y cuál devuelve.

**Razón**: el repositorio es público y lo reciben los participantes; los datos deben ser
reproducibles, de origen conocido, libres de información sensible y con sistemas de referencia
explícitos.

### III. Tecnología

12. Los participantes ya tienen Python 3.14 instalado; el curso no enseña a instalar Python. Las
    dependencias se declaran en `requirements.txt` con versiones fijas y se instalan con
    `pip install -r requirements.txt`.
13. La plataforma principal es Windows: todo debe instalarse y ejecutarse en Windows con
    Python 3.14. Las rutas se construyen con pathlib, nunca escritas a mano.
14. Librerías base: geopandas, shapely, pyproj, geodatasets, matplotlib, folium, streamlit,
    streamlit-folium, osmnx, networkx, libpysal, esda, scikit-gstat, pykrige, scikit-learn,
    xgboost, optuna, shap, torch, torch_geometric, langchain, langgraph, langchain-anthropic,
    langchain-openai, python-dotenv, pytest y nbmake.
15. Una librería que no instale en Windows con Python 3.14 se reemplaza por otra equivalente, y el
    cambio se registra en `CAMBIOS.md`. Cualquier librería nueva se justifica en la especificación
    del módulo.
16. Todo corre en una laptop sin GPU. Ninguna función de clase tarda más de 2 minutos.

**Razón**: los participantes trabajan en sus propias laptops con Windows; el entorno debe
instalarse con un solo comando conocido y responder dentro del tiempo de una clase.

### IV. Agente

17. El proveedor del modelo es intercambiable: Claude u OpenAI se elige con la variable
    `PROVEEDOR_LLM` y la clave va en un archivo `.env` que nunca se sube al repositorio. Se
    incluye `.env.ejemplo`.
18. El agente se construye con LangChain y LangGraph: un coordinador y agentes especialistas en
    `geoia/agentes/`.
19. Cada herramienta tiene nombre en español, una descripción en lenguaje sencillo, parámetros con
    tipo y, cuando sea posible, una lista cerrada de valores válidos. Valida sus entradas y, si
    falla, responde con un mensaje claro.
20. Cada respuesta del agente en el tablero muestra qué herramienta se ejecutó y con qué
    parámetros.
21. El agente responde solo con resultados de herramientas. Si ninguna herramienta cubre la
    pregunta, lo dice en lugar de improvisar.
22. Sin clave configurada, el tablero funciona completo y solo el chat muestra un aviso de cómo
    activarlo.

**Razón**: el agente es un habilitador transparente y verificable, no una fuente de cálculos
nuevos; nadie queda bloqueado por no tener una clave de API.

### V. Lenguaje y didáctica

23. El público es poco técnico. Todo texto visible (cuadernos, tablero, presentaciones, respuestas
    y errores) está en español sencillo, y cada término técnico se define en una frase la primera
    vez que aparece en el módulo.
24. Cada cuaderno sigue el orden: definiciones breves, intuición, código de las funciones,
    resultado y cómo consultarlo desde el agente.
25. Cada presentación es una página web autocontenida (un solo HTML, sin servidor) con el mismo
    estilo de las charlas de la SEE, y cubre los conceptos del módulo antes del código.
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

### VII. Imágenes del autor

31. Se permiten imágenes propias del autor (fotografías y figuras de su tesis de pregrado, de uso
    público) e imágenes históricas de dominio público (por ejemplo, de Wikimedia Commons, como el
    retrato y el mapa del cólera de John Snow). Se guardan en la carpeta de referencia de su
    módulo (`referencias/r/<módulo>/`) y se citan con su fuente y su licencia en cada lugar donde
    se usen. Está prohibido usar imágenes con derechos de terceros (fotogramas de series o
    películas, ilustraciones de bancos de imágenes). Las figuras que muestran datos reales de
    delitos se rehacen con datos simulados.

**Razón**: las imágenes propias acercan los conceptos a casos reales de Ecuador sin depender de
material con derechos de terceros.

### VIII. Material de referencia en R

32. El material del curso anterior en R (`referencias/r/`, una carpeta por módulo con su código y
    sus fotografías) es solo de inspiración: nunca se ejecuta ni se copia tal cual. Todo lo que se
    tome de él se rehace en Python siguiendo esta constitución. El capítulo publicado del autor
    ("Análisis de datos espaciales con R", RPubs) da la estructura y las definiciones de los
    módulos y el estilo visual de las presentaciones; su texto se adapta a español sencillo y a
    Python.

**Razón**: el curso es de Python; rehacer el material asegura que cumpla las reglas de datos,
lenguaje, estructura y calidad de este proyecto.

## IX. Calidad

33. Cada función pública de `geoia/` tiene al menos una prueba en `tests/` con datos simulados o
    de las librerías.
34. Una prueba de humo verifica que el tablero arranca, que todas sus páginas cargan y que el
    agente ve todas las herramientas registradas.
35. Todos los cuadernos se ejecutan de principio a fin sin error (nbmake).
36. Un módulo está terminado solo si existen sus cinco piezas, pasan todas las pruebas en Windows,
    su cuaderno se ejecuta y `CAMBIOS.md` está al día.

## X. Entrega y publicación

37. El repositorio se publica en GitHub y crece por clase: al terminar cada módulo se publica una
    versión etiquetada (`modulo-NN`) y los participantes reciben el repositorio en ese estado.
38. Las presentaciones se publican en GitHub Pages desde la carpeta `presentaciones/`, con un
    índice que enlaza las de todos los módulos.
39. Nunca se suben claves, datos privados ni código de infraestructura propia.

## Gobernanza

- Esta constitución prevalece sobre cualquier otra práctica del proyecto. Las especificaciones,
  planes y tareas de cada módulo (`/speckit-specify`, `/speckit-plan`, `/speckit-tasks`) deben
  verificar su cumplimiento antes de implementarse; toda excepción se justifica por escrito en el
  plan del módulo.
- **Enmiendas**: se proponen con `/speckit-constitution`, indicando qué regla cambia y por qué. La
  enmienda se registra en `CAMBIOS.md` y en el historial de git, y si afecta a módulos ya
  publicados incluye cómo se adaptan sin violar la regla 29.
- **Versionado** (semántico):
  - MAYOR: se elimina o redefine un principio o regla de forma incompatible.
  - MENOR: se agrega un principio, sección o regla, o se amplía materialmente una existente.
  - PARCHE: aclaraciones, redacción o correcciones sin cambio de significado.
- **Revisión de cumplimiento**: al cerrar cada módulo, antes de publicar la etiqueta `modulo-NN`,
  se revisan las reglas 36 (definición de terminado) y 39 (nada sensible en el repositorio), y se
  confirma que el módulo respeta los principios I a VIII.

## Historial de cambios a esta constitución

- **2026-11-03 · v1.0.0**: ratificación.
- **2026-11-03 · v2.0.0**: dependencias en `requirements.txt` con pip (regla 12); límites del INEC
  y datasets clásicos (regla 8); principios de imágenes del autor y de material de referencia
  en R.
- **2026-11-03 · v2.1.0**: capas locales como fuente principal; carpeta de referencia por módulo;
  capítulo de RPubs como referencia.
- **2026-11-26 · v2.2.0**: imágenes históricas de dominio público permitidas (regla 31).
- **2026-11-28 · v3.0.0**: regla 8 ampliada con OpenStreetMap para vías y capas públicas
  oficiales (límites y población del INEC, subcircuitos de policía), ya descargadas y leídas
  desde la carpeta de datos del proyecto, con cruce por código DPA como texto. Se retira la
  excepción de los datos recolectados manualmente (`Data Points/`) y de los distritos y
  circuitos de SEMPLADES.

**Versión**: 3.0.0 | **Ratificada**: 2026-11-03 | **Última enmienda**: 2026-11-28
