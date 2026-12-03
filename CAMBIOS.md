# Registro de cambios

Formato: **fecha · módulo · qué cambió · por qué** (constitución, regla 28).

## 2026-11-26 · Módulo 01 · Creación

- **Qué cambió**: se crea el módulo 01 "Introducción a la geoanalítica con Python" y la base común del curso (`requirements.txt`, `pyproject.toml`, `python -m geoia.verificar`, portada del tablero, índice de presentaciones).
- **Por qué**: primer módulo del curso.
- **Piezas**:
  - `notebooks/01_introduccion.ipynb`;
  - `geoia/introduccion.py`;
  - `app/pages/01_introduccion.py` y la portada `app/Inicio.py`;
  - `geoia/tools.py` con 5 herramientas: `listar_provincias`, `mostrar_mapa_provincia`,
    `describir_capa`, `tabla_frecuencias` y `zonas_con_mayor_tasa`;
  - `presentaciones/01_introduccion/index.html`;
  - el comando `python -m geoia.verificar`.
- **Librerías agregadas a la lista base** (regla 15):
  - `pyogrio`: lectura y escritura de shapefile y GeoPackage;
  - `mapclassify`: necesaria para `.explore()`;
  - `ipykernel`: ejecutar el cuaderno y nbmake.
- **Datos**:
  - límites del INEC 2012 leídos de la copia local, sin descargas;
  - Meuse desde scikit-gstat;
  - población, delitos, cafeterías, estaciones y patrones **simulados** con semilla fija;
  - las figuras de la tesis con datos reales de delitos se rehicieron con datos simulados.
- **Imágenes**: el retrato y el mapa del cólera de John Snow son de dominio público y vienen de
  Wikimedia Commons; están registrados en `referencias/r/1_Introduccion/fuentes_imagenes.md`
  (regla 31, constitución v2.2.0).
- **Corrección al guion**: con las coordenadas invertidas, Quito cae en la Antártida, no en el
  océano Índico.

## 2026-11-28 · Constitución · Enmienda a v3.0.0

- **Qué cambió**: se reescribió la regla 8.
  - Ahora permite OpenStreetMap para vías y lugares de interés, y capas públicas oficiales: límites y población del INEC y subcircuitos de policía.
  - Esas capas ya están descargadas en `datos/publicos/`, y el código las lee desde ahí.
  - Los cruces entre capas se hacen por el código DPA, leído como texto.
  - Ya no se pueden usar `datos/publicos/Data Points/` ni los distritos y circuitos de SEMPLADES; se agregaron a `.gitignore` para no publicarlos.
- **Por qué**: se precisan las fuentes públicas oficiales y se prohíben sin excepción los datos reales de personas o de empresas.
- **Efecto en módulos publicados**: ninguno. El módulo 01 no usa esos datos, su población es simulada y ya lee los códigos DPA como texto (regla 29).

## 2026-11-28 · Constitución · Enmienda a v4.0.0

- **Qué cambió**:
  - **Agente**:
    - usa solo Claude, con los modelos definidos en `.env` (regla 17);
    - se construye con `create_agent` y el patrón de subagentes (regla 18);
    - registra trazas en LangSmith y tiene un conjunto de evaluación (18.1);
    - sus herramientas devuelven un resumen y el resultado completo (19.1);
    - sus herramientas son de solo lectura (21.1);
    - cada módulo del 06 al 10 agrega una herramienta (22.1).
  - **Tablero**: entrada única `app/main.py` con `st.navigation` (2.1).
  - **Datos**: estructura de la carpeta de datos (8.1); `Data Points` no se sube (37).
  - **Librerías**: se agregan langsmith y mapclassify y se retira langchain-openai (14).
  - **Insumos**: nueva sección IX en `docs-MdRuta/`.
  - **Numeración**: las reglas siguen la numeración del autor; las antiguas reglas de imágenes y de material en R pasan a 25.1 y 39.1.
- **Por qué**: definir el stack del agente y del tablero antes de los módulos 04 y 05, y fijar dónde están los insumos.

## 2026-11-28 · Módulo 01 · Ajustes a la constitución v4.0.0

- **Qué cambió**:
  - **Tablero**:
    - nueva entrada única `app/main.py`, con `st.navigation` y la sección "Datos";
    - la portada pasa de `app/Inicio.py` a `app/pages/inicio.py`;
    - se arranca con `streamlit run app/main.py`.
  - **`.env.ejemplo`**: ahora tiene `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR`, `MODELO_ESPECIALISTA` y las variables de LangSmith; se quitan `PROVEEDOR_LLM` y `OPENAI_API_KEY`.
  - **`requirements.txt`**: se quita `langchain-openai` y se fija `langsmith==0.16.2`.
  - **Solo lectura**: nuevo `geoia.introduccion.solo_lectura()`; las 5 herramientas trabajan dentro de él y ya no crean copias de trabajo en `datos/generados` (regla 21.1).
  - **Pruebas**:
    - nuevo conjunto de evaluación en `tests/evaluacion_agente/` (regla 18.1);
    - nueva prueba de que las herramientas no escriben archivos;
    - la prueba de humo del tablero ahora parte de `app/main.py`.
  - **Insumos**: se movieron de `datos/MdRuta/` a `docs-MdRuta/` con los nombres de la regla 38.
- **Por qué**: cumplir la constitución v4.0.0. No se renombró ni se eliminó ninguna función, herramienta ni parámetro (regla 29). Las 96 pruebas y el cuaderno pasan (regla 30).

## 2026-11-28 · Módulo 01 · Cambio de alcance según el pensum vigente

- **Qué cambió**:
  - **Contenido trasladado al módulo 02**: las tasas por 100 000 habitantes, los tres tipos de datos espaciales y la población y los delitos simulados (antes US6 y US7). En el módulo 01 quedan solo como adelanto.
  - **Nuevas funciones**: `chequear_capa` y `mapa_limites_provincia` (lectura y chequeo de capas).
  - **Herramientas del agente**: quedan 4 (`listar_provincias`, `mostrar_mapa_provincia`, `describir_capa` con chequeo, `tabla_frecuencias`). `zonas_con_mayor_tasa` pasa al módulo 02, y `mostrar_mapa_provincia` ahora dibuja cantones o parroquias (parámetro `nivel`).
  - **Tablero**: la página 01 muestra la lectura y el chequeo de capas del INEC.
  - **Cuaderno y presentación**: se reemplazaron las secciones de delitos, tasas y tres tipos por "Chequear una capa" y "Adelanto del módulo 02". Se quitaron 7 figuras que ya no se usan.
  - **Pensum**: el stack dice pip y `requirements.txt` (decisión del autor).
- **Por qué**: el pensum vigente pone las tasas y los tres tipos en el módulo 02, y la lectura y chequeo de capas en el 01.
- **Compatibilidad (regla 29)**: el módulo 01 aún no se publicó (no tiene etiqueta `modulo-01`). Las funciones de tasas, delitos y tres tipos se conservan en `geoia/introduccion.py` con sus pruebas, para que el módulo 02 las retome.

## 2026-11-29 · Constitución · Enmienda a v4.1.0

- **Qué cambió**:
  - **Regla 8**: se permiten la encuesta sociodemográfica del INEC (solo agregada) y las bases del curso anterior que el autor modificó con un factor de simulación.
  - **Regla 8.1**: `Data Points` pasa de "solo referencia" a "datos del curso" y se distribuye por Google Drive, con el enlace en `datos/LEEME.md`.
  - **Regla 14**: se agregan rdata y openpyxl para leer las bases `.RData` y `.xlsx`.
  - **Regla 37**: queda referenciado el enlace de Drive.
- **Por qué**: el módulo 02 usa las mismas bases que los scripts del curso anterior. Son datos simulados por el autor, salvo la encuesta y la población, que son del INEC. Por su peso no se suben al repositorio.

## 2026-11-29 · Módulo 02 · Creación

- **Qué cambió**: se crea el módulo 02 "Datos y operaciones espaciales".
- **Por qué**: segundo módulo del pensum. Toma como punto de partida el insumo de
  `docs-MdRuta/modulos-01-03.md` (§8, §10–§15) y los scripts 2, 2.1 y 2.2 del curso en R.
- **Piezas**:
  - `notebooks/02_operaciones.ipynb`;
  - `geoia/operaciones.py`;
  - `app/pages/02_operaciones.py`, en la sección "Análisis" del menú;
  - 4 herramientas nuevas en `geoia/tools.py`: `contar_por_zona`, `calcular_tasa`,
    `zona_de_influencia` y `mostrar_mapa_incidentes` (ahora son 8, todas de solo lectura);
  - 4 preguntas nuevas en el conjunto de evaluación del agente;
  - `presentaciones/02_operaciones/index.html` y `presentaciones/figuras_02.py`;
  - `python -m geoia.verificar` revisa además que estén las bases del curso (Data Points).
- **Librerías agregadas** (regla 14):
  - `rdata`: leer `Data_Sociodemografica.RData`, la encuesta del INEC;
  - `openpyxl`: leer las bases de Excel del curso anterior.
- **Datos**:
  - los incidentes y los conteos (Base_Delitos y Delitos ECU) son bases modificadas por el
    autor con un factor de simulación, así que no son reales y se rotulan *simulado*;
  - población 2017 y encuesta del INEC, que se muestra solo agregada por cantón;
  - límites del INEC y subcircuitos de SEMPLADES, unidos por código DPA leído como texto;
  - colegios, hospitales, UPC y vías de Quito urbano vienen de OpenStreetMap. El autor los
    descargó una sola vez con `scripts/descargar_osm.py` y quedaron en `datos/publicos/OSM/`;
    en clase no se descarga nada;
  - `datos/publicos/Data Points/` no se sube al repositorio; se reparte por Google Drive con
    el enlace en `datos/LEEME.md` (regla 8.1; el enlace está pendiente).
- **Desvíos aprobados respecto del insumo**:
  1. las tasas se calculan por provincia, no por parroquia, porque la población disponible es
     provincial;
  2. los conteos se hacen por la pertenencia que declara cada registro (agregación
     estadística). En Quito se comparan con el conteo por ubicación (unión espacial), y el
     tema se profundiza en el módulo 03;
  3. se usan los incidentes de Delitos ECU en lugar de generar incidentes nuevos.
- **Coordenadas**: la base perdió el punto decimal. Se reparan con una caja negra (99,65 %
  reparadas), que se explica en el módulo 03.
- **Ajustes técnicos**:
  - la base tiene 29 tipos de delito, no los 15 previstos en el plan;
  - el mapa base es OpenStreetMap, porque CartoDB Positron ahora pide clave en folium.
- **Ejercicios (agregados a pedido del autor, FR-026 y FR-027)**:
  - un ejercicio en clase "Manos a la obra" al final de cada sección §10–§14, con los datos
    descargados. Se ejecuta tal como viene y el estudiante cambia los valores en MAYÚSCULAS;
  - un taller final: "¿Están las UPC donde ocurren los incidentes?", en Quito urbano. Tiene
    5 preguntas que revisa `go.revisar` (✔, ✘ o "pendiente", sin revelar la respuesta) y un mapa
    final que se comenta en clase;
  - las soluciones están en `notebooks/02_operaciones_soluciones.ipynb`;
  - la presentación tiene una diapositiva por ejercicio y otra para el taller (20 en total).

## 2026-11-30 · Módulo 03 · Creación

- **Qué cambió**: se crea el módulo 03 "Tratamiento de datos".
- **Por qué**: tercer módulo del pensum. Toma como punto de partida el insumo de
  `docs-MdRuta/modulos-01-03.md` (Parte III, §16–§20) y los scripts 3.1, 3.2 y 3.3 del curso
  en R, con todas sus correcciones.
- **Piezas**:
  - `notebooks/03_tratamiento.ipynb` y `notebooks/03_tratamiento_soluciones.ipynb`
    (generados con `scripts/construir_cuaderno_03.py`);
  - `geoia/tratamiento.py`;
  - `app/pages/03_tratamiento.py`, en la sección "Datos" del menú;
  - 3 herramientas nuevas en `geoia/tools.py`: `contar_calidad_coordenadas`,
    `estandarizar_direccion` y `geocodificar_direccion` (ahora son 11, todas de solo lectura);
  - 3 preguntas nuevas en el conjunto de evaluación del agente;
  - `presentaciones/03_tratamiento/index.html` (22 diapositivas) y `presentaciones/figuras_03.py`;
  - `scripts/demo_nominatim.py`: consulta única del autor a Nominatim.
- **Librería agregada** (regla 14): `geopy` 2.5.0, solo para la demo de Nominatim
  (OpenStreetMap). La similitud de direcciones usa scikit-learn, que ya estaba; se descartó
  `rapidfuzz`.
- **Datos**:
  - `Cajeros_2020.xlsx` (25 028 registros, enero a abril de 2020), modificada por el autor y
    rotulada *simulado (modificado por el autor)*. Se usa **sin anonimizar**, por decisión del
    autor (30 nov), que reemplaza la anonimización acordada antes;
  - `capa_competencia_1.csv` (salida del script 3.2) para comparar el semáforo con R;
  - las direcciones de §18 y de la demo de Nominatim son **simuladas** a partir de cruces reales
    de calles de OpenStreetMap (semilla 2026);
  - `datos/publicos/Nominatim/demo_nominatim.csv` sí se versiona: 30 resultados públicos (ODbL)
    sobre direcciones simuladas, consultados una sola vez a 1 consulta por segundo.
- **Cambio a un módulo anterior** (regla 28): en `geoia/operaciones.py` se extrajo el ayudante
  privado `_revisar_con`, que usan `go.revisar` y `gt.revisar`. `go.revisar` conserva su firma
  y su comportamiento; pasan todas las pruebas de los módulos 01 y 02 (regla 30).
- **Desvíos respecto del insumo**:
  1. IA: solo Claude (regla 17 de la constitución v4); el insumo todavía mencionaba OpenAI y
     `PROVEEDOR_LLM`;
  2. la muestra de §18 y la demo de Nominatim usan direcciones simuladas, porque hace falta
     conocer la respuesta correcta;
  3. Nominatim no entiende cruces "calle X y calle Y" (0 de 15): la demo agrega un segundo
     intento con solo la calle y mide la distancia al cruce real;
  4. al corregir coordenadas se prefiere la corrección más pequeña (primero el signo, después el
     punto decimal); solo hay ambigüedad entre versiones del mismo nivel;
  5. la provincia declarada solo se corrige si la ciudad es un **cantón** de otra provincia.
- **Resultados**: semáforo 97,0 % verde, 0,6 % amarillo, 0,6 % naranja, 0,1 % revisión y 1,7 %
  rojo; 98,6 % de coincidencia con R en 12 418 registros emparejados; la caja negra del
  módulo 02 se reproduce fila por fila (99,65 % reparadas).
- **Seguridad**: la clave de Google escrita en el script 3.1 se borró del archivo y del
  historial de git, y el autor la revocó (30 nov). Cualquier clave va en `.env`.
- **IA (probada con clave)**: con `claude-sonnet-5-5`, la IA acierta el 100 % de los campos de la
  muestra (las reglas, 76,7 %) en 53 s, sin inventar nada. Se quitó `temperature=0` porque los
  modelos Claude 5 solo aceptan el valor por defecto.
- **Entorno**: el `.venv` se recreó con uv (Python 3.14.7) porque el control de aplicaciones de
  Windows bloqueó el ejecutable anterior.
- **Ejercicios**: un "Manos a la obra" en §16, §17, §18, §19 (geocodificación y semáforo) y en
  el puente con el módulo 02; taller final "¿Cuánto le creemos a los cajeros de Guayas?" con 5
  preguntas revisadas por `gt.revisar` y un mapa que se comenta en clase.

## 2026-12-01 · Módulo 04 · Creación

- **Qué cambió**: se crea el módulo 04 "Tableros en Streamlit".
- **Por qué**: cuarto módulo del pensum. Toma como punto de partida el insumo
  `docs-MdRuta/modulos-04-05.md` (sección "Módulo 4"); no hay material en R (Shiny) para este
  módulo.
- **Piezas**:
  - `notebooks/04_tableros.ipynb` y `notebooks/04_tableros_soluciones.ipynb` (generados con
    `scripts/construir_cuaderno_04.py`);
  - `geoia/tablero.py`: filtros en cadena, indicadores, mapa conectado, clic de vuelta, vistas
    guardadas en SQLite y la revisión automática de páginas con la lista de chequeo;
  - páginas nuevas: `app/pages/04_resumen.py` y `app/pages/04_mapa.py` (sección "Tablero") y
    `app/pages/05_asistente.py` (sección "Asistente", vacía hasta el módulo 05);
  - `app/ejemplos/`: material de clase (regla de oro, página mala con una clave falsa, página de
    referencia del taller y su especificación);
  - `app/PUBLICAR_EN_LA_NUBE.md`: guía **opcional**;
  - `presentaciones/04_tableros/index.html` (14 diapositivas) y `presentaciones/figuras_04.py`.
- **Desvío de la regla 2 (lo pide el pensum)**: el módulo 04 **no agrega herramientas al
  agente**; siguen siendo 11.
- **Cambios a piezas anteriores** (regla 28, sin renombrar ni quitar nada):
  - `app/main.py`: secciones "Tablero" y "Asistente"; la página del taller aparece solo si existe;
  - `app/pages/inicio.py`: enlaza todas las páginas y corrige "desde el módulo 04" por "desde el
    módulo 05" (el chat llega en el 05).
- **Decisiones del autor (30 nov)**:
  - publicar en la nube es opcional: el autor muestra una demo; Streamlit Community Cloud es
    gratis solo para repositorios públicos y no tendría las bases del curso;
  - una base **SQLite** muy pequeña guarda vistas del tablero (solo filtros) en
    `datos/generados/vistas_tablero.sqlite`, que no se sube. Es la antesala del módulo 05, donde
    la base de datos guarda el historial del agente. `sqlite3` viene con Python: no es librería
    nueva.
- **Revisión automática**: `gb.revisar_pagina` revisa la caché, el uso de `geoia`, los códigos
  como texto, las medidas en metros, las claves (nunca las muestra completas) y que la página
  funcione con AppTest. Todas las páginas oficiales pasan los 6 puntos (prueba automática).
- **Edición de cuadernos**: `notebooks/COMO_EDITAR.md` explica qué cuadernos se generan con
  script (02 a 04) y cuáles se editan a mano (01). `scripts/comparar_cuaderno.py NN` muestra,
  celda por celda, lo que un cuaderno editado a mano tiene distinto de su script, para no perder
  ediciones.

## 2026-12-01 · Pulido de cuadernos · Módulo 01

- **Qué cambió**:
  - **Reparto presentación / cuaderno (decisión del autor)**: la presentación lleva lo que se
    explica en voz alta (definiciones, ganchos, ejemplos e historia) y el cuaderno lleva el código y
    la práctica. No se repite nada entre los dos. Cada lámina dice a qué sección del cuaderno
    corresponde (📓 Cuaderno §N); los separadores "Ahora, al cuaderno" marcan cuándo cambiar, y al
    final hay un "Mapa de la clase".
  - **Cuaderno `01_introduccion.ipynb`** (editado directamente; no tiene script):
    - se reorganizó en §0 a §7, solo práctica: entorno, un dato espacial en una tabla, puntos,
      líneas y polígonos, guardar y leer, mapa web, sistemas de coordenadas, capas del INEC y
      comprobación con `geoia`;
    - salieron al material de la presentación: §1.1 a §1.5, la historia de John Snow, la cronología,
      objetos y fenómenos, el adelanto del módulo 02, el cierre, el glosario, la bibliografía y todos
      los desplegables "Para saber más";
    - **seis "Manos a la obra"** con instrucciones detalladas y datos reales (un lugar del
      participante, su ruta y su barrio, su lugar en tres formatos, un marcador de folium, la
      distancia entre dos cantones del INEC y su provincia). Reemplazan al ejercicio final del
      triángulo. Por decisión del autor no hay taller con revisión automática;
    - correcciones: el chat del agente llega en el **módulo 05** (decía 04); "siete tipos de
      geometría" (decía ocho); la nota "(Antes: …)" ya no aparece en el texto del participante;
      se unieron las dos secciones seguidas de "¿Cómo se lo pedirás al agente?"; salidas más
      claras (coordenadas UTM redondeadas, sin la advertencia en inglés de geopandas); se explican
      el este negativo de Galápagos y los nombres del INEC en mayúsculas.
  - **Presentación `presentaciones/01_introduccion`**: se rehízo con el estilo de las charlas del
    autor: reveal.js 5.1, letra Inter, tarjetas y notas del expositor con la tecla S. Tiene 32
    láminas, chips de sección del cuaderno, tres separadores y
    el mapa de la clase. Las notas del
    expositor reúnen lo que antes estaba en los desplegables del cuaderno. Se agregaron al glosario
    semilla, UTM, código DPA, tabla de frecuencias y geometría inválida.
  - **Estilo común `presentaciones/comun/estilos.css`**, para los módulos 01 a 04.
    `presentaciones/construir.py` ahora también incrusta las hojas de estilo locales, así que cada
    `index.html` sigue siendo un solo archivo.
- **Ejercicios para casa (decisión del autor)**: el módulo dura 2,5 horas con descanso. Con los seis
  "Manos a la obra" en clase no alcanzaba (≈ 3 h), así que pasan a ser **opcionales, para casa**. En
  clase quedan la presentación y la demostración del cuaderno (≈ 115–140 min). La presentación queda
  en **31 láminas**: la lámina de práctica se fusionó con el mapa de la clase, que ahora indica el
  ejercicio para casa de cada sección, y los separadores ya no listan ejercicios. En el cuaderno, los
  ejercicios dicen "(en casa)".
- **Lámina "La clase de hoy" (lámina 3, pedida por el autor)**: resume la clase en cuatro tarjetas
  que aparecen una a una (datos que saben dónde están; puntos, líneas y polígonos; sistemas de
  coordenadas; Ecuador en datos). Cada tarjeta dice qué es, qué veremos y la sección del cuaderno,
  como en la recapitulación de la charla del autor. Sirve para conectar con el grupo desde el inicio.
  Cada bloque de láminas toma el color de su tarjeta (petróleo, índigo, ámbar y verde). La
  presentación vuelve a 32 láminas, y los separadores y el mapa de la clase se renumeraron.
- **Segunda revisión del autor (presentación)**:
  - lámina 7: el "motor compartido" (GDAL, PROJ, GEOS) explicado en tres tarjetas, con la librería
    de Python que lleva a cada uno; las cuatro razones para usar Python quedaron más cortas;
  - lámina 8: los términos se leen como una cadena conectada (la técnica → con qué se hace →
    técnicas especiales → para qué); antes eran tarjetas sueltas;
  - John Snow: la lámina del chiste ya no dice "con chiste" y muestra lado a lado al Snow de la
    serie (una silueta dibujada para el curso) y el retrato real. **No se usan fotos de la serie ni
    del actor** porque tienen derechos de terceros (regla 25.1). La lámina siguiente lleva el mapa
    del cólera junto a la historia, y se eliminó la lámina que tenía el mapa solo;
  - objetos discretos: se agregan los cajeros como ejemplo y se aclara que los delitos son eventos
    discretos; lo que se trata como continuo es su riesgo (mapa de calor, módulo 02);
  - formatos: por qué el shapefile quedó atrás y qué lo reemplaza;
  - mapa web: se explica el dato curioso de las cuatro conversiones del paquete `sp` de R;
  - en pantalla ya no aparece el rótulo "Gancho" (el público no debe leerlo); los datos reales
    llevan el rótulo "Dato curioso";
  - proyecciones: una lámina nueva sobre qué cuida cada familia (formas, áreas, distancias) y sobre
    la resolución A/80/L.104 de la Asamblea General de la ONU (4 de septiembre de 2026), que
    **recomienda, sin obligar,** proyecciones de áreas iguales como Equal Earth. Otra lámina
    explica para qué se usa cada sistema (4326, 32717, 3857 y Equal Earth);
  - franjas UTM: se rehízo con una figura nueva del Ecuador del INEC con las franjas encima
    (`presentaciones/figuras_01.py`, `franjas_utm.jpg`);
  - se dice "latitud y longitud" en lugar de "grados", también en la regla del curso: *"se guarda
    en latitud y longitud, se mide en metros"*;
  - las láminas con definiciones muestran su fuente, y la bibliografía suma Snyder (1987), Šavrič
    et al. (2019), la ONU (2026), la OGC y Esri (1998).
- **Segunda revisión del autor (cuaderno)**: en el §0, una tabla explica para qué sirve y cómo se
  usa cada librería antes de importarla (menos numpy y pandas), y se cambió "grados" por "latitud
  y longitud". Fueron cambios puntuales que conservan las ediciones del autor.
- **Tercera revisión del autor**:
  - lámina 10 (Snow): el mapa completo se reemplazó por un **recorte anotado** del mismo mapa (dominio
    público): la bomba de Broad Street en rojo, con las muertes amontonadas alrededor, y las otras
    bombas en azul, casi sin muertes. Lo genera `presentaciones/figuras_01.py` (`snow_anotado.jpg`).
    Se agrandó la letra de los pasos y se agregó el recuadro "¿Cómo ayudó?";
  - lámina 12: discreto = "¿hay o no hay?" y continuo = "¿cuánto hay?" en cada punto del mapa. Se
    explica que un delito es discreto aunque sea aleatorio: "aleatorio" responde a otra pregunta (el
    patrón de puntos, módulo 02);
  - cuaderno: nueva **§5.5 "Ver las proyecciones"**. Compara círculos del mismo tamaño real en
    latitud y longitud, Mercator y Equal Earth: en Mercator, un círculo a 75° se ve 15,5 veces más
    grande; en Equal Earth, igual. Se agregó el Manos a la obra (en casa) "Compare proyecciones"
    (Robinson, Mollweide y otras). No usa datos del mundo descargados: solo los círculos, la
    retícula y el Ecuador del INEC. La lámina 21 remite a §5.5.
- **Imagen de la serie (constitución v4.2.0, regla 25.1)**: en la lámina 9, la silueta dibujada se
  cambió por la imagen de Jon Snow que aportó el autor (`referencias/r/1_Introduccion/jon-snow.avif`).
  Se usa como cita con fines educativos: pequeña, solo en la presentación y con "© Home Box Office
  (HBO)" visible en la lámina. `construir.py` ahora también incrusta imágenes AVIF. Falta anotar la
  página de origen en `fuentes_imagenes.md` (TODO del autor).
- **Por qué**: público poco técnico. La repetición entre presentación y cuaderno alargaba la clase,
  y al autor no le gustaba cómo se veía la presentación anterior.
- **Desvío de la regla 25 (decisión del autor)**: reveal.js y la letra Inter se cargan desde
  internet (CDN), porque las presentaciones se publican en GitHub Pages. El estilo y las imágenes
  siguen incrustados en el HTML.
- **Sin cambios en** `geoia/`, `app/` ni `tests/`. `pytest --nbmake` del cuaderno 01 y
  `tests/test_codigos_epsg.py` pasan.
- **Pendiente para el chat de construcción de módulos** (funciones de `geoia`):
  - `nombre_visible` pone mal las mayúsculas dentro de un paréntesis: *"Julio E. Moreno
    (catanahuan Grande)"*;
  - `chequear_capa` y `reparar_geometria` no ajustan el plural: "Hay 1 geometrías vacías", "se
    repite 1 veces", "2 parte(s)".

## 2026-12-01 · Constitución · Enmienda a v4.2.0

- **Qué cambió** (decisiones del autor):
  - **regla 25**: las presentaciones pueden cargar reveal.js y fuentes desde internet (CDN) y
    usar la hoja de estilos común `presentaciones/comun/estilos.css`. Ya no se exige un solo HTML
    que funcione sin conexión; las imágenes locales se siguen incrustando al construir;
  - **regla 25.1**: además de las imágenes propias y las de dominio público, se permiten imágenes
    con derechos de terceros (por ejemplo, Jon Snow de *Game of Thrones*, de HBO) como cita con
    fines educativos: pequeñas, solo en las presentaciones y con fuente y titular visibles.
- **Por qué**: el pulido de las presentaciones adopta el estilo de las charlas en reveal.js, y el
  autor quiere usar la imagen de Jon Snow para el gancho de John Snow.
- **Riesgo aceptado por el autor**: al publicar en GitHub y GitHub Pages, el titular puede
  reclamar; en ese caso la imagen se retira.
- **Efecto**: `referencias/r/1_Introduccion/fuentes_imagenes.md` ya no excluye las imágenes de
  *Game of Thrones* y registra `jon-snow.avif` (falta anotar su fuente). Sin conexión, las
  presentaciones se ven sin estilo.


## 2026-12-01 · Pulido de cuadernos · Módulo 02

- **Qué cambió**: se aplicaron las mismas reglas del módulo 01 (ver la entrada anterior).
  - **Cuaderno** (`scripts/construir_cuaderno_02.py`, que genera los dos cuadernos):
    - quedó en §0 a §7, solo práctica: entorno, capas de la clase, la tabla detrás del mapa,
      relaciones/conteos/tasas, geoprocesos, mapas, taller y comprobación;
    - en el §0, una tabla explica para qué sirve cada librería nueva (`geoia.operaciones`,
      `mapclassify`, `folium.plugins`, `openpyxl` y `rdata`);
    - salieron a la presentación: los tres tipos de datos (con sus figuras), el mini-ejercicio de
      clasificar, la tabla "del material en R", el glosario, la bibliografía y todos los "Para saber
      más";
    - los cinco "Manos a la obra" son **para casa**, con paso a paso, qué debería ver y qué hacer si
      falla;
    - el **taller** se mantiene con `go.revisar` (pendiente en el cuaderno, ✔ en soluciones), pero
      pasa a ser **para casa**: en 2,5 horas no cabe en clase;
    - se dice "latitud y longitud" en lugar de "grados", y el agente se anuncia para el módulo 05.
  - **Presentación** (`presentaciones/02_operaciones`): se rehízo con el estilo común. Tiene 25
    láminas:
    - "La clase de hoy" en cuatro bloques (tres tipos de datos; la tabla detrás del mapa; preguntar
      al mapa; mapas que cuentan);
    - chips 📓 por lámina, tres separadores "Ahora, al cuaderno" y el mapa de la clase (con los
      ejercicios y el taller para casa);
    - un quiz "¿Qué tipo es?" con respuestas que aparecen al clic;
    - dibujos de las cinco relaciones espaciales y de los cuatro geoprocesos;
    - un ejemplo numérico de por qué no se promedian tasas;
    - fuentes en las láminas con definiciones; el rótulo "Gancho" ya no aparece en pantalla.
- **Por qué**: mismas razones que en el módulo 01: público poco técnico, nada repetido y una clase
  de 2,5 horas.
- **Sin cambios en** `geoia/`, `app/` ni `tests/`. `comparar_cuaderno.py 02` da ✔ para los dos
  cuadernos, y `pytest --nbmake` de los dos cuadernos pasa.
