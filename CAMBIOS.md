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
- **Revisión del autor a la presentación 02 (2 dic)**:
  - lámina 2: un dibujo nuevo de la "lasaña". Muestra las tres capas por separado (puntos, líneas,
    polígonos) y, al juntarlas, un mapa de incidentes por parroquia;
  - lámina 3: la tarjeta 1 de "La clase de hoy" se reescribió para que se entienda;
  - lámina 4: cada tipo de dato dice de qué idea del módulo 01 viene (continuo → geoestadístico;
    discreto en zonas → de áreas; discreto en eventos → patrón de puntos);
  - lámina 10: en la tarjeta de incidentes, la frase sobre la base modificada se cambió por la
    etiqueta *simulado* (regla 9);
  - láminas 14 y 16: definición de **relación espacial** (pregunta sí o no, no crea nada) y de
    **geoproceso** (fabrica una geometría nueva), para diferenciarlas;
  - lámina 20: cuándo usar cada corte de color y su cuidado principal.
- **Entorno (2 dic)**: el Control inteligente de aplicaciones de Windows bloqueó
  `pandas/_libs/arrays.cp314-win_amd64.pyd` de **pandas 3.1.2**. Reinstalar no bastó, porque el
  bloqueo depende del contenido del archivo. Se instaló **pandas 3.1.1**, que no está bloqueada.
  `requirements.txt` no fija pandas (llega con geopandas), así que no cambia ningún requisito
  declarado. Con 3.1.1 pasan los cuadernos 01 y 02 (nbmake) y las 212 pruebas de `tests/`. El
  `.venv` es compartido con el chat de construcción de módulos.
- **Figura de subcircuitos (lámina 15)**: tenía dos errores:
  - filtraba por nombre ("contiene QUITO") e incluía el cantón Puerto Quito;
  - dejaba huecos, porque `go.contar_por_zona` no devuelve las zonas con 0 incidentes.

  Ahora se filtra por **código de distrito** (17D01–17D09) sobre la capa completa (258
  subcircuitos). Los 5 subcircuitos rurales sin incidentes declarados van en gris, y se anota que
  6 004 incidentes de Quito no declaran subcircuito (S/D). Por ubicación, esos 6 004 caen todos
  dentro de algún subcircuito.
- **Lámina 20 (tres cortes, 3 dic)**: la figura única `tres_cortes.jpg` se reemplazó por tres
  figuras, una por corte (`corte_cuantiles.jpg`, `corte_intervalos.jpg`, `corte_naturales.jpg`).
  Cada una tiene el mapa, los intervalos en números enteros y una recta con la tasa de cada
  provincia y los puntos de corte en rojo. En la lámina van lado a lado y, debajo de cada mapa,
  su tarjeta "qué es / úselo para / cuidado". La presentación sigue con 25 láminas.
- **Lámina 15**: el mapa de subcircuitos se agrandó.
- **Márgenes**: el margen de reveal.js bajó de 0,05 a 0,025 en la presentación 02, para aprovechar
  mejor la pantalla.
- **Pendiente para el chat de construcción de módulos**: `go.contar_por_zona` omite las zonas con
  0 incidentes, lo que deja huecos en cualquier mapa que la use (tablero y agente). Debería
  devolverlas con 0.
- **Lámina 20 (revisión del autor, 3 dic)**: cada tarjeta explica **cómo se calcula** el corte con
  los números del mapa: cuantiles = 5 grupos de 4 o 5 provincias; intervalos iguales =
  (1 246 − 346) ÷ 5 = 180; cortes naturales = método de Jenks (1967). Se quitó el ejemplo de
  porcentajes, que no correspondía al mapa. Jenks (1967) entra en la bibliografía.

## 2026-12-03 · Pulido de cuadernos · Módulo 03

- **Qué cambió**: se aplicaron las mismas reglas de los módulos 01 y 02.
  - **Cuaderno** (`scripts/construir_cuaderno_03.py`, que genera los dos cuadernos):
    - quedó en §0 a §8, solo práctica: entorno, diagnóstico, direcciones con reglas, direcciones con
      IA, geocodificar, semáforo, puente con el módulo 02, taller y comprobación;
    - en el §0, una tabla explica cada librería nueva (`geoia.tratamiento`, `re`, `unicodedata`,
      scikit-learn, shapely vectorizado, `langchain-anthropic` y `time`);
    - salieron a la presentación: las tablas conceptuales (las cinco dimensiones, la escala de
      similitud, las opciones para geocodificar, los pasos y colores del semáforo), las
      explicaciones de las diferencias con R, la tabla "del material en R", el cierre, el glosario,
      la bibliografía y todos los "Para saber más";
    - los seis "Manos a la obra" son **para casa**, con paso a paso; el **taller** se mantiene con
      `gt.revisar` (pendiente / ✔), también para casa;
    - **nuevo en §6.2**: los 6 003 incidentes de Quito sin subcircuito ("S/D") se recuperan por
      ubicación con una unión espacial; todos caen dentro de un subcircuito, filtrado por código de
      distrito (17D01–17D09), no por nombre.
  - **Presentación** (`presentaciones/03_tratamiento`): se rehízo con el estilo común. Tiene 24
    láminas:
    - apertura "Así llega un registro… y así lo dejamos";
    - "La clase de hoy" en cuatro bloques (diagnosticar; estandarizar direcciones; geocodificar y el
      semáforo; abrir la caja negra);
    - definiciones visibles al inicio de cada concepto (calidad de datos, estandarizar, similitud del
      coseno, geocodificar, semáforo de calidad);
    - el semáforo en seis tarjetas de color;
    - chips 📓, cuatro separadores, mapa de la clase, fuentes y margen de 0,025.
- **Por qué**: mismas razones que en los módulos 01 y 02.
- **Sin cambios en** `geoia/`, `app/` ni `tests/`. `comparar_cuaderno.py 03` da ✔ para los dos
  cuadernos y `pytest --nbmake` de los dos pasa.
- **Revisión del autor a la presentación 03 (4 dic)**:
  - lámina 5: el gráfico del diagnóstico ahora muestra cuánto **cumple** cada dimensión (verde) y
    cuántos registros tienen problema (rojo, con número y %). Antes, "completitud 0,37 %" se leía
    como si solo cumpliera el 0,37 %;
  - lámina 10: tres ejemplos reales de la muestra (lo que entienden las reglas frente a lo que
    devolvió Claude en la prueba con clave) y en qué casos sirve: clientes, entregas, seguros y
    programas sociales;
  - lámina 12: las tres herramientas de geocodificación con para qué sirve, beneficio, límites y
    costo. Google entra como opción **de pago**, con 10 000 consultas gratis al mes y luego unos
    USD 5 por cada 1 000 (fuentes de terceros, a verificar antes de clase);
  - lámina 13: el mapa de Nominatim con zoom a los puntos, más grande;
  - lámina 14: el semáforo como una **escalera gradual**: cada peldaño aparece con un clic, y el
    punto se detiene en el primer "sí";
  - lámina 15: tabla de las versiones de la latitud `-219000` (cuál cae en Guayas) y un mapa más
    claro;
  - lámina 16: la tabla del semáforo lleva el número de registros además del %;
  - lámina 17 (Python frente a R): **se quitó**, a pedido del autor; también su figura y la §5.8
    del cuaderno;
  - lámina 18 (caja negra): definición de caja negra y un incidente real de Guayas dividido paso a
    paso hasta caer en su provincia.
  - La presentación pasa a 23 láminas.
- **Cuaderno 03**: nueva **§4.3 Google (opcional)**. Si existe `GOOGLE_MAPS_API_KEY` en `.env`,
  geocodifica las mismas 15 esquinas con Google (geopy, `GoogleV3`) y compara su distancia con
  Nominatim; si no, se salta con un aviso. Los resultados solo se muestran, no se guardan.
- **Pendiente para el chat de construcción de módulos**: agregar `GOOGLE_MAPS_API_KEY=` a
  `.env.ejemplo`.
- **Ajuste del autor (4 dic)**:
  - lámina 10: los tres ejemplos muestran **todos los campos** (calle, número, intersección y
    referencia) en las dos columnas. Antes, en "carlos freile E71-97…", la columna de Claude solo
    mostraba lo que cambiaba y parecía que la IA había borrado la calle y el número;
  - cuaderno 03, el Manos a la obra de §4 pasa a ser "su dirección con tres herramientas": la misma
    dirección escrita por el participante se busca en el catálogo local, en **Nominatim en vivo** (si
    no entiende la esquina, reintenta con la calle, a una consulta por segundo) y en **Google** (si
    hay clave). Muestra la distancia entre los puntos y un mapa. Con el ejemplo por defecto,
    Nominatim ubica la "Av. 9 de Octubre" en El Triunfo, a 55 km del catálogo: queda como ejemplo de
    por qué hay que medir.
- **Google probado con clave real (4 dic)**: la clave quedó en `.env`, que no se sube al
  repositorio, y `.env.ejemplo` ya trae `GOOGLE_MAPS_API_KEY=` vacía. Con las 15 esquinas de la
  §4.3, Google encontró **15 de 15, a una mediana de 7 m** (máximo 825 m), frente a 473 m de
  Nominatim. En el ejercicio de §4, Google y el catálogo local quedan a 29 m entre sí; Nominatim, a
  55 km. Los dos cuadernos 03 pasan nbmake con la clave (unas 32 consultas por corrida, dentro del
  cupo gratis de 10 000 al mes). Las láminas 12 y 13 muestran el resultado medido.

## 2026-12-04 · Pulido de cuadernos · Módulo 04

- **Qué cambió**: se aplicaron las mismas reglas de los módulos 01 a 03.
  - **Cuaderno** (`scripts/construir_cuaderno_04.py`, que genera los dos cuadernos):
    - quedó en §0 a §8, solo práctica: entorno, regla de oro y caché, filtros e indicadores, mapas
      y clic de vuelta, SQLite, crear con IA y revisar, Asistente, taller y cómo abrir el tablero;
    - en el §0, una tabla explica cada librería (Streamlit, AppTest, streamlit-folium, sqlite3,
      tempfile y `geoia.tablero`);
    - salieron a la presentación: las tablas de piezas y de pasos, los ganchos, la nube, el cierre,
      el glosario, la bibliografía y todos los "Para saber más";
    - los seis "Manos a la obra" son **para casa**, con paso a paso. El **taller** (pedirle una
      página a Claude Code y revisarla) también es para casa, con su revisión pendiente / ✔; en
      clase lo reemplaza una **demo en vivo** del expositor;
    - se silencian los avisos técnicos de Streamlit ("missing ScriptRunContext") que aparecían al
      usar AppTest fuera del navegador (`streamlit.config.set_option("logger.level", "error")`).
  - **Presentación** (`presentaciones/04_tableros`): se rehízo con el estilo común. Tiene 19
    láminas:
    - apertura con una maqueta del tablero frente al código que hoy se le manda al jefe;
    - "La clase de hoy" en cuatro bloques (cómo funciona Streamlit; filtros, indicadores y mapas;
      memoria que sobrevive; crear con IA y revisar);
    - una lámina nueva, "Tres memorias, tres trabajos": caché, estado de la sesión y base de datos;
    - definiciones visibles (tablero, regla de oro, filtros en cadena, base de datos, Claude Code);
    - la lista de chequeo con una columna "por qué importa";
    - chips 📓, tres separadores, mapa de la clase y fuentes.
- **Por qué**: mismas razones que en los módulos anteriores.
- **Sin cambios en** `geoia/`, `app/` ni `tests/`. `comparar_cuaderno.py 04` da ✔ para los dos
  cuadernos y `pytest --nbmake` de los dos pasa.

### Segunda revisión del módulo 04

- **Qué cambió**:
  - **Cuaderno**: el §2 ahora arma **su primer tablero paso a paso**, en seis archivos
    (`paso_1.py` a `paso_6.py`), cada uno con una pieza más: título; filtro en la barra lateral;
    indicadores; caché; filtro en cadena y columnas; mapa con clic, pestañas y tabla.
    - Los archivos se escriben con `%%writefile` en `datos/generados/mi_tablero/` (no se sube al
      repositorio). Una función nueva, `mostrar_pagina`, los ejecuta con AppTest y muestra qué
      dibujaron (títulos, filtros, indicadores, pestañas) y cómo abrirlos con `streamlit run`.
    - En el paso 4 la lectura lenta se simula con una espera de 2 s dentro de la función guardada:
      la primera ejecución tarda 2 s y la segunda 0 s, y así se ve para qué sirve la caché.
    - El `paso_6.py` pasa los seis puntos de la lista de chequeo (§5).
    - El ejercicio para casa del §2 ("su propio tablero") parte de ese archivo.
  - **Presentación**: pasó de 19 a 21 láminas.
    - La lámina 4 dice qué es un tablero y para qué sirve, y muestra en cadena cómo cada módulo lo
      preparó: 01 da los filtros y el mapa base, 02 los indicadores, 03 los cajeros en verde y
      datos confiables, y 04 los junta.
    - Lámina nueva: **el bosquejo de una página**, con la función de Streamlit que dibuja cada
      parte (`st.title`, `st.sidebar.selectbox`, `st.metric`/`st.columns`, `@st.cache_data`,
      `st.tabs`, `st_folium`, `st.dataframe`).
    - "Tres memorias" va antes de la caché. La lámina de la caché explica qué es y por qué volver
      a ejecutar todo en cada clic es un problema.
    - Lámina nueva: "Su primer tablero, en seis archivos", que lleva al §2.
    - SQLite tiene un ejemplo concreto: Ana guarda la vista "Robos en Guayaquil", se ve la fila
      que queda en la tabla, y al día siguiente sus filtros vuelven solos.
    - La lista de chequeo se explica con la página mala real: un fragmento de su código, los
      cinco errores que encuentra la revisión y cómo se corrige cada uno.
    - La lámina de la nube pasó a llamarse "Abrir y compartir: tres caminos": en su computadora
      (Local URL), en la red de la oficina (Network URL) y en la nube.
    - Se actualizaron los chips, los separadores y el mapa de la clase.
- **Por qué**: el objetivo de la lámina 4 y la de la caché no quedaban claros, y las láminas de
  la lista de chequeo y de la nube no decían nada concreto. Además, hacía falta aprender lo mínimo
  de Streamlit armando un tablero de a poco, antes de perfeccionarlo con IA.
- **Verificado**:
  - `comparar_cuaderno.py 04` da ✔ y `pytest --nbmake` pasa en los dos cuadernos.
  - El taller dice "pendiente" en el cuaderno sin resolver y aprobado en el de soluciones.
- **Ajuste posterior**:
  - La lámina 2 ya no compara con "mandar un notebook", que no es realista. Ahora compara lo que
    se envía hoy (un Excel y capturas del mapa) con lo que vamos a entregar: el tablero de hoy y,
    en el módulo 05, el agente dentro del tablero.
  - En la lámina 2, Power BI aparece como alternativa: tiene filtros, pero no corre los análisis
    de Python ni un agente. El ejemplo del chat (Guayaquil es el cantón de Guayas con más robos)
    se comprobó con los datos simulados.
  - Las láminas 9 y el §2 del cuaderno aclaran que un tablero es **un solo archivo**: los seis
    archivos son el mismo tablero con una pieza más, solo para aprender, y el final es
    `paso_6.py`.
  - Cambiaron los títulos de las láminas 3 ("Del análisis al tablero que usa el jefe") y del
    cierre ("El jefe ya no recibe un Excel y una imagen").

## 2026-12-04 · Constitución · Enmienda a v4.3.0

- **Qué cambió**: nueva regla 8.2, servicios externos opcionales.
  - Nominatim, con sus condiciones del módulo 03.
  - Google Maps Platform, para geocodificar y, desde el módulo 06, para rutas, solo con la clave
    propia de cada participante (`GOOGLE_MAPS_API_KEY` en `.env`).
  - La regla 17 aclara que esa clave y las de LangSmith también van en `.env`.
- **Por qué**: decisión del autor de incluir la API de Google como respaldo de la
  geocodificación (módulo 03 y herramienta del agente) y para rutas (módulo 06). Revierte en
  parte el descarte de Google del módulo 03, que se mantiene como método por defecto: el
  catálogo local y Nominatim siguen funcionando sin clave.
- **Condiciones (términos de Google)**: los resultados no se guardan en el repositorio, en las
  bases del curso ni en la bitácora del agente; no se dibujan sobre mapas que no sean de Google;
  se muestran con la atribución "Google". Las pruebas no consultan Google.

## 2026-12-05 · Módulo 05 · Creación

- **Qué cambió**: se crea el módulo 05, "Agentes de IA para geoanalítica".
- **Por qué**: es el quinto módulo del pensum. Parte del insumo `docs-MdRuta/modulos-04-05.md`
  (sección "Módulo 5") y de las reglas 17 a 22.1 de la constitución.
- **Piezas**:
  - `geoia/agentes/`:
    - `modelo.py`: Claude desde `.env` y el modelo de ensayo sin red;
    - `almacen.py`: herramientas envueltas, con el resultado completo guardado por pregunta;
    - `instrucciones.py`;
    - `especialistas.py`: agente único, especialista "datos y mapas" y registro;
    - `coordinador.py`;
    - `chat.py`: `preguntar`, con avance, límite de pasos y errores claros;
    - `memoria.py`: conversaciones y bitácora en SQLite;
    - `evaluacion.py`;
  - `app/pages/05_asistente.py`: la página del módulo 04 se vuelve el chat. Muestra
    conversaciones anteriores, mapas, herramientas usadas e historial;
  - `notebooks/05_agentes.ipynb` y su cuaderno de soluciones, generados con
    `scripts/construir_cuaderno_05.py`. Corren sin clave con el modelo de ensayo;
  - `presentaciones/05_agentes/`, con el estilo común en reveal.js;
  - `app/GUIA_LANGSMITH.md`, una guía opcional.
- **Librería nueva** (regla 14): `langgraph-checkpoint-sqlite` 3.1.3. Guarda la memoria de las
  conversaciones en `datos/generados/agente.sqlite`, que no se sube, para que sobreviva al cerrar
  el tablero (decisión del autor).
- **Hallazgos técnicos**:
  - un mapa no se puede guardar en la memoria de la conversación. Por eso se agregó un almacén
    por pregunta: la conversación guarda solo una referencia y el tablero dibuja el mapa desde
    el almacén. Así también llegan los mapas del especialista;
  - el modelo de ensayo de LangChain no acepta herramientas, así que se agregó `ModeloEnsayo`;
  - Windows bloqueó `ormsgpack`, una dependencia de LangGraph. Se arregla reinstalándola, y
    `geoia.verificar` lo detecta.
- **Cambios a módulos anteriores** (regla 28; no se renombra ni se quita nada):
  - módulo 03: `gt.geocodificar_google` y `gt.hay_clave_google` (Google opcional, regla 8.2);
  - `geoia/tools.py`: `geocodificar_direccion` usa Google como respaldo solo si el catálogo
    local no encuentra la dirección y hay clave. Su nombre y sus parámetros no cambian;
  - módulo 04: la página Asistente pasa de aviso a chat;
  - `geoia/verificar.py`: nueva comprobación de los agentes (ahora son cinco pruebas mínimas);
  - `tests/conftest.py`: las pruebas y los cuadernos anulan las claves de Claude y de Google
    para no gastar ni consultar servicios. Las pruebas con Claude real solo corren con
    `GEOIA_CON_CLAVE=1`.
- **Herramientas del agente**: siguen siendo 11, porque el pensum no pide herramientas de
  análisis nuevas. Se reúnen en el especialista "datos y mapas"; los módulos 07 y 09 agregan
  los suyos.


## 2026-12-05 · Módulo 06 · Creación

- **Qué cambió**: se crea el módulo 06 "Accesibilidad y cobertura": las calles como red, rutas
  más cortas y más rápidas, isócronas y población cubierta por UPC, hospitales y colegios.
- **Por qué**: pensum del curso. La pregunta de negocio es cuánta gente vive a X minutos de un
  servicio, y dónde está la que no.
- **Piezas**:
  - `geoia/accesibilidad.py` (`ga6`): `cargar_red`, `resumen_red`, `ubicar`, `ruta_mas_corta`,
    `comparar_con_google`, `isocrona`, `comparar_metodos_isocrona`,
    `cargar_poblacion_sectores`, `cobertura`, `zonas_desatendidas`, `mapa_cobertura` y el
    taller (`revisar`, `revisar_propuesta`);
  - `app/pages/06_accesibilidad.py`, en la sección Análisis;
  - `notebooks/06_accesibilidad.ipynb` y su cuaderno de soluciones, generados con
    `scripts/construir_cuaderno_06.py`. Incluyen la sección "Sus propios insumos";
  - `presentaciones/06_accesibilidad/`, con el estilo común;
  - `tests/test_accesibilidad.py` (23 pruebas, sin internet ni clave).
- **Insumos reutilizables** (pedido del autor): cada descarga quedó como un script con ayuda
  en español, opciones para otra zona y un `fuente.md` junto a los datos:
  - `scripts/descargar_redes.py`: redes de OpenStreetMap a pie, en auto o en bicicleta, para
    cualquier parroquia o cantón (`--parroquia`, `--canton`, `--modos`);
  - `scripts/preparar_censo.py`: población del Censo 2022 por sector censal, con polígonos,
    para cualquier código DPA (`--codigo 170150`, `0901`, `17`…);
  - `datos/FUENTES.md`: catálogo de todas las fuentes del curso, con sus páginas de origen,
    licencias y cómo regenerarlas. Se enlaza desde `datos/LEEME.md`.
- **Datos nuevos** (se versionan):
  - `datos/publicos/OSM/red_a_pie/` (12,3 MB) y `red_auto/` (5,1 MB), en GeoParquet;
  - `datos/publicos/INEC_Censo2022/sectores_170150.gpkg` (1,8 MB): 4 758 sectores y
    1 775 989 habitantes. Solo totales por sector, ningún dato de personas (regla 8).
- **Librería nueva** (regla 14): `pyarrow` 26.0.1, para leer y escribir GeoParquet. Las redes en
  `.graphml` pesaban 83 y 34 MB; en GeoParquet, 12 y 5 MB, y se leen en unos 2 s.
- **Decisiones técnicas**:
  - la población del censo se arma sumando `TOTPER` de la tabla Vivienda por sector: da lo
    mismo que contar personas en la tabla Población (4,4 GB) y tarda segundos;
  - la cobertura usa una rejilla de puntos cada 50 m en lugar de unir polígonos: 77,1 % frente
    a 77,2 %, pero en unos 4 s en vez de más de un minuto. Queda en la memoria del proceso y
    no escribe archivos (regla 21.1);
  - Google Routes es opcional (regla 8.2): solo una tabla, sin guardar ni dibujar.
- **Cambios a módulos anteriores** (regla 28; no se renombra ni se quita nada):
  - `geoia/tools.py`: 4 herramientas nuevas (`ruta_mas_corta`, `isocrona`,
    `poblacion_cubierta`, `zonas_desatendidas`). Se agregan las listas `HERRAMIENTAS_DATOS`
    (las 11 de siempre) y `HERRAMIENTAS_ACCESIBILIDAD`; `HERRAMIENTAS` ahora tiene 15;
  - `geoia/agentes`: especialista "accesibilidad" en `ESPECIALISTAS`. "Datos y mapas" sigue con
    sus 11 herramientas; el agente único usa las 15;
  - `tests/evaluacion_agente/preguntas.json`: 4 preguntas nuevas, una por herramienta;
  - `app/main.py`: la página 06 en Análisis; `presentaciones/index.html`: enlace al módulo 06.

## 2026-12-05 · Módulo 07 · Creación

- **Qué cambió**: se crea el módulo 07 "Estadística espacial": escala y autocorrelación, matriz
  de pesos, I de Moran, LISA, Getis-Ord y grupos de puntos con HDBSCAN.
- **Por qué**: pensum del curso. La pregunta es si los delitos se agrupan de verdad o es
  casualidad.
- **Piezas**:
  - `geoia/estadistica.py` (`ge`): `cargar_poblacion_parroquias`, `tasa_por_parroquia`,
    `densidad_quito`, `malla_ejemplo`, `pesos_espaciales`, `comparar_criterios`,
    `moran_global`, `diagrama_moran`, `lisa`, `getis_ord`, `mapa_local`, `incidentes_quito`,
    `clusters_puntos`, `resumen_clusters`, `mapa_clusters` y el taller (`revisar`);
  - `app/pages/07_estadistica.py`, en la sección Análisis;
  - `notebooks/07_estadistica.ipynb` y su cuaderno de soluciones, generados con
    `scripts/construir_cuaderno_07.py`. Incluyen las correcciones al script de R;
  - `presentaciones/07_estadistica/`, con el estilo común;
  - `tests/test_estadistica.py` (21 pruebas, sin internet ni clave).
- **Insumo reutilizable**: `scripts/preparar_censo.py` gana `--nivel parroquia`, que suma la
  población del Censo 2022 por parroquia para todo el país (o un prefijo con `--codigo`). Se
  versiona `datos/publicos/INEC_Censo2022/poblacion_parroquias.csv` (1 042 parroquias,
  16 938 986 habitantes) con su `fuente_parroquias.md`, y se registra en `datos/FUENTES.md`.
  El uso por sector no cambia.
- **Librerías**: ninguna nueva (libpysal, esda y scikit-learn ya estaban fijadas).
- **Decisiones técnicas**:
  - la reina usa 10 m de tolerancia: los límites del INEC de 2012 tienen rendijas que dejaban a
    Cuenca urbana y Huaquillas sin vecinos. Con la tolerancia solo quedan las islas reales
    (Jambelí y Puná), que se informan y se excluyen;
  - los indicadores locales usan 9 999 permutaciones: con 999, la corrección por tasa de falsos
    descubrimientos no deja ninguna zona (el p mínimo es 0,001), y tarda lo mismo;
  - Moran se calcula sobre tasas por 100 000 habitantes (I = 0,176); con conteos sale 0,008;
  - los resultados quedan en la memoria del proceso; nada se escribe en `datos/`.
- **Datos reales (pedido del autor)**: el módulo prueba el método con las emergencias del
  **ECU 911** de 2022, datos abiertos con licencia CC-BY:
  - `scripts/descargar_ecu911.py` (reutilizable, `--anio`) baja los meses del portal de datos
    abiertos a una carpeta temporal y guarda solo el conteo por parroquia, servicio y subtipo:
    `datos/publicos/ECU911/emergencias_2022_parroquias.csv` (3 629 882 emergencias, 4,9 MB);
  - `ge.cargar_emergencias_ecu911`, `ge.tasa_ecu911` (5 categorías) y
    `ge.comparar_simulado_real`; sección §6 del cuaderno y láminas 13 a 15;
  - hallazgo: la violencia intrafamiliar y contra la mujer reportada es la emergencia más
    agrupada (I = 0,40), con su foco en Morona Santiago;
  - **constitución v4.4.0**: las reglas 8 y 25.1 permiten datos abiertos oficiales agregados por
    zona, sin datos de personas, rotulados "real".
- **Correcciones al script `Estadistica espacial.R`**: torre y reina por fronteras compartidas
  (no con k vecinos); distancias en metros (no en grados); prueba de una cola; tasas en lugar de
  conteos; sin paquetes obsoletos.
- **Cambios a módulos anteriores** (regla 28; no se renombra ni se quita nada):
  - `geoia/tools.py`: 3 herramientas nuevas (`moran_global`, `zonas_calientes`,
    `clusters_puntos`) y la lista `HERRAMIENTAS_ESTADISTICA`; `HERRAMIENTAS` ahora tiene 18;
  - `geoia/agentes`: especialista "estadistica_espacial" en `ESPECIALISTAS`; los otros dos no
    cambian;
  - `tests/evaluacion_agente/preguntas.json`: 3 preguntas nuevas;
  - `app/main.py`: la página 07 en Análisis; `presentaciones/index.html`: enlace al módulo 07.

## 2026-12-06 · Constitución · Enmienda a v4.5.0

- **Qué cambió**: la regla 8 permite **datos abiertos internacionales de clima y relieve** sin
  clave y sin datos de personas (NASA POWER, CHIRPS, altura SRTM), consultados **solo en puntos**
  con un script reutilizable y su `fuente.md`, y rotulados "real", "satélite" o "modelo". Las
  estaciones del INAMHI entran en los datos abiertos oficiales, resumidas por estación.
- **Por qué**: el módulo 08 usa datos reales (pedido del autor) y necesita la altura en la malla
  de predicción y un modelo global para comparar.
- **Efecto en módulos publicados**: ninguno. La regla 10 (sin raster) no cambia.

## 2026-12-06 · Módulo 08 · Geoestadística y machine learning espacial

- **Qué cambió**: se crea el módulo 08 "Geoestadística": tendencia y estacionariedad,
  variograma, kriging ordinario con su mapa de incertidumbre, validación cruzada y regresión
  kriging, con **datos reales** de las estaciones del INAMHI.
- **Por qué**: día 8 del curso (insumo "Módulos 6 a 10"). El autor pidió datos reales en lugar de
  lluvia simulada y **condensar el curso a 9 módulos, uno por día**: el 08 suma la entrada al
  machine learning (9.1 y 9.2) y el 09 absorbe el antiguo 10. El insumo se actualizó.
- **Machine learning espacial (9.1 y 9.2)**: `gg.variables_espaciales` (este, norte, altura y
  rezago de 5 vecinos sin la propia), `gg.comparar_modelos_ml` (kriging, estación más cercana,
  regresión kriging, random forest, XGBoost y procesos gaussianos con la misma validación
  cruzada) y `gg.predecir_malla_ml`. Procesos gaussianos como tercer modelo: el kriging visto como
  machine learning, con incertidumbre y sin librería nueva. Resultado: en la lluvia gana el
  kriging (342 mm); en la temperatura, la regresión kriging (0,57 °C) y los procesos gaussianos
  (0,64 °C), frente a 2,08 °C del kriging solo.
- **Piezas**:
  - `geoia/geoestadistica.py` (`gg`): `cargar_estaciones`, `cargar_malla`, `tendencia`,
    `nube_variograma`, `variograma`, `comparar_modelos`, `grafico_variograma`, `kriging`,
    `predecir_en_punto`, `validacion_cruzada`, `mapa_kriging`, `regresion_kriging`,
    `comparar_metodos_temperatura`, `comparar_modelo_global`, `comparar_quito`,
    `grafico_medido_estimado`, `CUANDO_USAR_KRIGING` y el taller (`revisar`);
  - `app/pages/08_geoestadistica.py`, en la sección Análisis;
  - `notebooks/08_geoestadistica.ipynb` y su cuaderno de soluciones, generados con
    `scripts/construir_cuaderno_08.py`;
  - `presentaciones/08_geoestadistica/` (23 láminas, estilo común);
  - `tests/test_geoestadistica.py` (sin internet ni clave).
- **Insumos reutilizables** (con `--help` en español, `fuente.md` y entrada en
  `datos/FUENTES.md` §2.3):
  - `scripts/descargar_inamhi.py`: normal 1981–2010 por estación (312 de lluvia, 73 de
    temperatura en Ecuador continental);
  - `scripts/descargar_elevacion.py`: altura SRTM en una malla de puntos (2 483 cada 10 km) o en
    puntos propios, con OpenTopoData u Open-Meteo;
  - `scripts/descargar_nasa_power.py`: climatología del modelo global en las estaciones;
  - `scripts/descargar_chirps.py`: lluvia satelital CHIRPS (ClimateSERV) en las estaciones de
    una zona; Quito por defecto.
- **Librerías**: ninguna nueva (scikit-gstat, pykrige y scikit-learn ya estaban fijadas).
- **Hallazgos**:
  - la temperatura baja 4,45 °C por cada 1 000 m (r = -0,98);
  - la lluvia se parece hasta unos 140 km (variograma esférico);
  - en validación cruzada, el kriging de la lluvia se equivoca 338 mm, la estación más cercana
    390 mm y NASA POWER 580 mm;
  - la regresión kriging de la temperatura (0,54 a 0,71 °C) gana al kriging solo (1,91 °C); con
    una sola variable la recta gana al random forest, que además no extrapola;
  - en Quito (41 estaciones), la estación más cercana gana al kriging y a CHIRPS: lección de
    límites.
- **Decisiones técnicas**:
  - ERA5 (Open-Meteo) se descartó: 30 años diarios por estación agotan la cuota del servicio.
    NASA POWER da la climatología en una consulta por punto;
  - Google Earth Engine no hace falta: CHIRPS se consulta sin clave por ClimateSERV;
  - la predicción se hace sobre una malla de puntos, nunca un raster (regla 10).
- **Correcciones al script `Estadistica espacial.R`** (sección 4, *meuse*): la pepita es la
  variación a distancia casi cero; `~ x + y` es kriging universal; `dist` es la distancia al río;
  el código ajusta `"Exp"` y el comentario muestra el esférico; EPSG:28992 es de los Países
  Bajos; `rworldxtra` no hace kriging; la validación cruzada se hace.
- **Cambios a módulos anteriores** (regla 28; no se renombra ni se quita nada):
  - `geoia/tools.py`: 4 herramientas nuevas (`variograma`, `predecir_en_punto`,
    `mapa_kriging`, `comparar_modelos`) y la lista `HERRAMIENTAS_GEOESTADISTICA`; `HERRAMIENTAS`
    ahora tiene 22;
  - `geoia/agentes`: especialista "geoestadistica" en `ESPECIALISTAS`; los otros tres no cambian;
  - `app/pages/05_asistente.py`: el chat también dibuja gráficos (el variograma);
  - `tests/evaluacion_agente/preguntas.json`: 4 preguntas nuevas;
  - `app/main.py`: la página 08 en Análisis; `presentaciones/index.html`: enlace al módulo 08;
  - `docs-MdRuta/Módulos 6 a 10 …`: 9 módulos, calendario de los días 8 y 9 y procesos gaussianos;
  - `scripts/descargar_ecu911.py`: su `fuente_2022.md` perdía las comas del texto; corregido.

## 2026-12-06 · Entorno · Python de python.org y versiones fijas (constitución v4.5.1)

- **Qué cambió**:
  - el entorno `.venv` se rehízo con el **Python 3.14 firmado de python.org** (3.14.10). Las
    librerías se instalan con uv, que es más rápido, sobre ese Python;
  - nuevo `restricciones.txt`: las 164 versiones exactas de todas las librerías, también las
    dependencias (por ejemplo, pandas 3.1.1). `requirements.txt` lo usa con `-c restricciones.txt`;
  - nueva guía `INSTALACION.md` para los participantes, con qué hacer si Windows bloquea un
    archivo;
  - regla 12 de la constitución (v4.5.1) y el aviso de `geoia.verificar` apuntan a esa guía;
  - el cuaderno 04 (§6) ya funciona con o sin clave de Claude: con clave, la página del
    Asistente muestra el chat en lugar del aviso.
- **Por qué**: el **Control inteligente de aplicaciones** de Windows 11 bloqueó el `python.exe` sin
  firma del entorno creado con uv y una versión nueva de pandas (3.1.2) que entró sin estar fijada.
- **Respaldo**: los entornos anteriores quedan como `.venv_bloqueado/` y `.venv_uv_respaldo/`
  (ignorados por git); se pueden borrar cuando el autor lo decida.
- **Los cuadernos ya no gastan crédito de Claude al probarse**: nuevo `conftest.py` en la raíz que
  vacía las claves de Claude y Google también para `pytest --nbmake notebooks` (antes solo
  `tests/conftest.py`, que no se carga para los cuadernos). Las corridas de prueba llamaban a la
  API real con la clave de `.env`; al agotarse el saldo fallaron los cuadernos 03 y 05. Para
  probar con Claude real a propósito: `$env:GEOIA_CON_CLAVE = "1"`.

## 2026-12-06 · Constitución · Enmienda a v4.6.0

- **Qué cambió**: la regla 8 permite **datos abiertos oficiales de otros países sobre
  establecimientos** (con licencia abierta, agregados por establecimiento, sin datos de personas,
  con script reutilizable y `fuente.md`, rotulados "real"). La prohibición se precisa: datos
  reales de personas, nunca; de empresas, solo en ese caso.
- **Por qué**: el autor pidió un caso de negocio con ventas reales por tienda (módulo 09).

## 2026-12-06 · Módulo 09 · Machine learning, deep learning y cierre

- **Qué cambió**: se crea el último módulo del curso (9 módulos, uno por día): la competencia de
  modelos con la validación espacial (la nota honesta), Optuna, SHAP, red neuronal, redes de
  grafos, el caso de negocio de Iowa y la demo final.
- **Datos reales**:
  - tasa de emergencias del ECU 911 por parroquia (módulo 07) con variables nacionales: censo,
    coordenadas, urbana, altura (malla del módulo 08), distancia a la cabecera y rezago calculado
    dentro de cada pliegue. Las capas de OpenStreetMap cubren solo Quito y no se usan;
  - ventas de licor de 2 243 tiendas de Iowa en 2025 (3 044 689 líneas, 520,7 millones de
    dólares; CC BY 4.0), geocodificadas con Nominatim, y la población por condado del Censo de
    EE. UU. Script reutilizable `scripts/descargar_iowa.py` (reanudable).
- **Piezas**:
  - `geoia/modelos.py` (`gm`): `tabla_parroquias`, `pliegues`, `competencia`, `afinar`,
    `grafico_optuna`, `explicar`, `explicar_zona`, `grafico_explicacion`, `comparar_shap`,
    `mapa_shap`, `curva_aprendizaje`, `red_de_grafos` (GraphSAGE, GCN y GraphSAGE a mano),
    `riesgo_por_vecindad`, `mapa_prediccion`, las funciones de Iowa y el taller;
  - `app/pages/09_modelos.py`, con cinco pestañas;
  - `notebooks/09_modelos.ipynb` y su cuaderno de soluciones, generados con
    `scripts/construir_cuaderno_09.py`;
  - `presentaciones/09_modelos/` (22 láminas), con el cierre del curso;
  - `tests/test_modelos.py`.
- **Hallazgos**:
  - con la nota espacial **todos** los modelos empeoran (4 a 7 puntos);
  - gana la red de grafos **GraphSAGE** (35,9), por delante de la red neuronal, XGBoost, los
    procesos gaussianos y random forest (36,1 a 36,7);
  - la GCN del insumo diluye los datos propios de cada parroquia (42,6);
  - Optuna mejora XGBoost de 36,3 a 35,3 y prefiere árboles poco profundos;
  - SHAP: lo que más pesa es la tasa de las vecinas y la densidad.
- **Librerías**: ninguna nueva (scikit-learn, xgboost, optuna, shap, torch y torch_geometric ya
  estaban fijadas).
- **Cambios a módulos anteriores** (regla 28; no se renombra ni se quita nada):
  - `geoia/tools.py`: 3 herramientas nuevas (`competencia_modelos`, `explicar_prediccion`,
    `riesgo_por_vecindad`); `HERRAMIENTAS` ahora tiene 25;
  - `geoia/agentes`: especialista "modelos_predictivos"; los otros cuatro no cambian;
  - `tests/evaluacion_agente/preguntas.json`: 3 preguntas nuevas; prueba de la demo encadenada;
  - `app/main.py`: la página 09 en Análisis; `presentaciones/index.html`: enlace al módulo 09.

## 2026-12-07 · Pulido de cuadernos · Nombre del curso y apertura del módulo 01

- **Qué cambió**:
  - **Lámina 2 del módulo 01** ("¿Dónde estás?"), rehecha con apariciones paulatinas:
    - primero los tres ejemplos de la vida diaria, uno por uno (taxi, los 12 minutos, la tarjeta);
    - después la definición de **geoanalítica**: analizar datos que dicen dónde pasa algo para
      responder ¿dónde está?, ¿hay un patrón? y ¿qué pasaría si…?, y con eso tomar una decisión;
    - después su evolución en cuatro pasos: mapa a mano (Snow, 1854), SIG con clics (1963), con
      código (1996) y aumentada con IA (hoy);
    - al final, por qué el curso se llama **Geoanalítica aumentada con IA**, con dos ejemplos del
      curso: predecir la lluvia donde no hay estación (módulo 08) y preguntarle al tablero sin
      escribir código (módulo 05).
  - **Lámina 8 del módulo 01**:
    - la tarjeta "Geoanalítica" repite la definición de la lámina 2 y lo dice;
    - "GeoIA" pasó a llamarse **IA geoespacial**, también en el glosario;
    - la frase final cierra con "geoanalítica aumentada con IA".
  - **Nombre del curso**: "GeoIA con Python" pasó a ser "Geoanalítica aumentada con IA" en:
    - las presentaciones 01 a 04, la portada general `presentaciones/index.html` y
      `comun/estilos.css`;
    - el cuaderno 01;
    - los scripts de los cuadernos 02 a 04, y se regeneraron los seis cuadernos.
- **Por qué**: el autor no quiere que "GeoIA" aparezca en ningún lado. La apertura debía definir
  la geoanalítica y justificar el nombre del curso.
- **Pendiente para el chat de construcción de módulos**:
  - Cambiar el mismo encabezado ("GeoIA con Python" por "Geoanalítica aumentada con IA") en:
    - `presentaciones/05_*` a `09_*`;
    - `scripts/construir_cuaderno_05.py` a `09.py`, y regenerar esos cuadernos;
    - `.specify/memory/constitution.md`, `datos/LEEME.md`, `docs-MdRuta/` y `specs/`.
  - Cambiar el User-Agent `GeoIA-curso/1.0` de los `scripts/descargar_*.py` y de
    `scripts/preparar_censo.py`.
  - Renombrar el paquete de Python `geoia` a **`geoaumentada`** (decisión del autor). La clase
    `ErrorGeoIA` pasa a ser `ErrorGeoaumentada`. El cambio alcanza a `geoia/`, `app/`, `tests/`,
    `specs/`, `pyproject.toml`, `requirements.txt`, `INSTALACION.md` y los imports de todos los
    cuadernos y scripts.
  - Hacer ese cambio en ese chat y después regenerar los cuadernos 01 a 04 desde aquí.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: un mapa por dentro y los nueve módulos

- **Qué cambió**:
  - **Lámina 2**: el recuadro final pasó a ser una franja con los **nueve módulos del curso**, una
    frase de gancho para cada uno. Los módulos que usan IA (05, 08 y 09) llevan la marca 🤖; así
    se justifica el nombre "Geoanalítica aumentada con IA".
  - **Lámina 4** (antes "¿Qué es un dato espacial?"): ahora explica las cuatro piezas de un dato
    espacial sobre un **mapa real**, el subcircuito Iñaquito 3 de La Carolina (Quito). El mapa
    tiene el polígono de SEMPLADES y, de OpenStreetMap, las avenidas, tres UPC y dos clínicas. Las
    cuatro piezas, cada una con para qué sirve:
    1. **geometría**: punto, línea o polígono;
    2. **atributos**;
    3. **latitud y longitud**: qué significa cada número y por qué los dos son negativos en
       Quito;
    4. **sistema de coordenadas** (EPSG:4326).
    - Así, desde el primer ejercicio, el participante sabe qué escribe cuando pone `LATITUD`,
      `LONGITUD` y `crs`.
    - La figura nueva `figuras/mapa_piezas.jpg` sale de `mapa_piezas()` en
      `presentaciones/figuras_01.py`.
  - **Cuaderno 01, §1.1 nuevo**, "Un mapa por dentro: sus cuatro piezas": arma el mismo mapa con
    código, pieza por pieza, antes del primer "Manos a la obra". Usa `go.cargar_subcircuitos` y
    `go.cargar_osm` del módulo 02.
  - El separador "Ahora, al cuaderno" de §0 y §1 menciona el §1.1.
- **Verificado**: `pytest --nbmake` del cuaderno 01 pasa, y las láminas 2 y 4 se revisaron en
  captura.
- **Ajuste posterior (láminas 5 y 8 del módulo 01)**:
  - **Lámina 5**: "Lo que usamos en el curso" lista ahora **todas** las fuentes del curso, tomadas
    de `datos/FUENTES.md`. Están agrupadas en límites y población, calles y lugares, seguridad,
    clima y relieve, y negocio. Cada una dice en qué módulos se usa y lleva su rótulo: real,
    simulado, modificado por el autor, modelo o satélite.
  - **Lámina 8**: las definiciones aparecen **una por una**, en este orden:
    1. análisis espacial;
    2. la flecha;
    3. "Con qué se hace" junto con SIG;
    4. geocomputación;
    5. geoestadística;
    6. IA geoespacial;
    7. geoanalítica;
    8. el gancho;
    9. la frase final.
    Cada rótulo de columna aparece junto con su primera definición.

## 2026-12-07 · Pulido de cuadernos · Tipos de dato espacial (módulos 01 y 02) y malla de hexágonos

- **Qué cambió**:
  - **Módulo 01, presentación** (pasa de 32 a 31 láminas):
    - Sale la lámina "Objetos discretos y fenómenos continuos", que estaba antes de explicar puntos
      y polígonos.
    - La lámina "Adelanto del módulo 02" se reemplaza por una lámina de cierre para repasar en casa:
      **"¿Qué tipo de dato espacial tengo? Tres preguntas antes de elegir el método"**. Contiene:
      - las tres preguntas en cadena:
        - qué es el fenómeno (objeto discreto o campo continuo);
        - dónde ocurre y cómo llegó (en el plano o sobre una red; como eventos, mediciones o
          resumen por zona);
        - con qué forma se midió;
      - una tabla de plano o red frente a discreto o continuo, que marca qué se ve en el curso
        (✔ con el número de módulo) y qué no (✘ sin datos);
      - el ejemplo "el mismo fenómeno, otro método" y la aclaración de que el robo no es continuo,
        pero su riesgo sí.
    - Se renumeraron los separadores y el mapa de la clase. En el glosario cambió "Objeto
      discreto / Campo continuo" y se agregó "Red".
  - **Módulo 02, presentación** (pasa de 25 a 28 láminas), con tres láminas nuevas:
    - "De un tipo a otro: hacia la zona es fácil, volver es difícil". Muestra las conversiones
      hacia los datos de área y en otros sentidos: mapa de calor, hexágonos, kriging y mapeo
      dasimétrico, cada una con ✔ o ✘.
    - "Qué método va con cada tipo, y dónde lo vemos". Cada método tiene una definición de una
      línea y la marca ✔ (con el módulo) o ✘.
    - "El mismo dato, otras zonas, otro resultado". Muestra los mismos incidentes contados por
      subcircuito, en hexágonos de 1 km y en hexágonos de 500 m. Explica el problema de la unidad
      de área modificable (Openshaw, 1984) y la falacia ecológica (Robinson, 1950).
    - La lámina 4 se enlaza con las tres preguntas del módulo 01. También se actualizaron "La clase
      de hoy", los separadores, el mapa de la clase y el glosario (malla de hexágonos, problema de
      la unidad de área modificable, falacia ecológica).
  - **Cuaderno 02, §3.5 nuevo**, "El mismo dato, otras zonas: contar en hexágonos":
    - una función de clase `malla_hexagonos` hecha con shapely, sin librerías nuevas;
    - Quito urbano con 181 subcircuitos y 29 452 incidentes;
    - una tabla de comparación: la zona con más incidentes tiene 1 103 si se cuenta por
      subcircuito, 2 823 en hexágonos de 1 km y 1 427 en hexágonos de 500 m;
    - los tres mapas;
    - un "Manos a la obra" nuevo para casa: "¿cambia la zona más peligrosa?".
  - **Figuras nuevas**: `hexagonos_quito()` en `presentaciones/figuras_02.py`.
- **Inventario de métodos** (revisado en los cuadernos 01 a 09):
  - **Se ven en el curso**:
    - mapa de calor y coropléticos (02);
    - hexágonos (02, nuevo);
    - rutas e isócronas sobre la red de calles (06);
    - I de Moran, LISA, Getis-Ord y HDBSCAN (07);
    - variograma, kriging, bosques aleatorios, XGBoost y procesos gaussianos (08);
    - red neuronal de grafos (09).
  - **No se ven**:
    - función K de Ripley;
    - distancia inversa;
    - regresión espacial (el módulo 07 la declara fuera de alcance);
    - densidad de eventos sobre la red y redes de ríos (no hay datos);
    - mapeo dasimétrico;
    - promedio de un campo por zona.
- **Por qué**: explicar los tipos de datos antes de saber qué es un punto o un polígono no tenía
  sentido. Ahora el módulo 01 cierra con la definición completa para repasar en casa, y el módulo 02
  abre con ella y la conecta con las operaciones y los métodos de todo el curso. La malla de
  hexágonos se incluyó porque cuesta poco (unos 4 s y ninguna librería nueva) y hace visibles el
  problema de la unidad de área modificable y la comparación justa entre zonas.
- **Verificado**:
  - `comparar_cuaderno.py 02` da ✔ y `pytest --nbmake` pasa en 01, 02 y 02 soluciones.
  - El taller del 02 dice "pendiente" en el cuaderno sin resolver y ✔ en el de soluciones.
  - Las láminas nuevas se revisaron en captura.
- **Pendiente para el chat de construcción de módulos** (opcional): llevar la malla de hexágonos
  a `geoia` (por ejemplo `go.contar_en_hexagonos(provincia, lado_m)`). Así el agente podría
  responder "¿dónde se concentran los robos?" con celdas iguales; hoy solo existe la versión de
  clase del cuaderno.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: de un punto a un polígono y "primero se ve, después se guarda"

- **Qué cambió**:
  - **Presentación 01, lámina 13**: se cambió a "Se construye pieza por pieza: cada paso agrega
    algo".
    - Muestra seis pasos que aparecen uno por uno con los mismos cuatro puntos: punto, multipunto,
      línea, polígono, polígono con hueco y multipolígono. Cada paso trae su constructor de
      shapely y lo que agrega.
    - Tiene dos desvíos: puntos sin orden → envolvente convexa ("la liga alrededor de los clavos"),
      y orden cruzado → "8" inválido.
    - Se mantiene la regla de oro (longitud, latitud).
    - Las referencias al cuaderno pasan a ser §2.1 y §2.2 (lámina 13), §2.3 (cafeterías, lámina
      14) y §2.4 y §2.5 (tipos y validez, lámina 15). El separador del §2 se actualizó.
  - **Cuaderno 01, §2 reescrito** con la regla "primero se ve, después se guarda": primero el código
    desnudo de shapely y después la función del curso, con una tabla de lo que agrega.
    - §2.1: revisa a mano el orden de las coordenadas con el rectángulo del Ecuador; después
      `gi.revisar_orden_coordenadas`.
    - §2.2 (nuevo): "De un punto a un polígono, paso a paso". Usa las cafeterías A–D y tiene una
      celda por paso y una figura de los seis pasos. La línea se mide en grados y se aclara que en
      el §5 se mide en metros.
    - §2.3: cafeterías de clase. El mapa y la envolvente convexa se hacen a mano y después vienen
      `gi.crear_cafeterias` y `gi.dibujar_cafeterias`. La celda del agente se mantiene.
    - §2.4: shapely cierra solo; el "8" se arma con el orden A, C, B, D. Se usan `is_valid`,
      `is_valid_reason` y `make_valid`. Siguen la versión de clase y las oficiales
      `gi.crear_poligono`, `gi.describir_geometria` y `gi.reparar_geometria`. Una tabla muestra
      las medidas en metros de los seis pasos y del "8": el "8" mide 139 377 m² en vez de
      368 925 m². No da error, da un número equivocado.
    - §2.5: los siete tipos, con la multilínea y la colección armadas a mano.
      `gi.ejemplos_geometrias()` queda mencionada para practicar.
    - Los imports agregan `GeometryCollection`, `MultiLineString` y `MultiPolygon`.
- **Por qué**: las funciones del curso escondían justo lo que la sección enseña (cómo se arma cada
  pieza). La lámina no mostraba la evolución de punto a polígono.
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa (el cuaderno 01 no tiene
  versión de soluciones). Las salidas se guardaron ejecutadas. Las láminas 13 a 15 y el separador
  se revisaron con capturas.
- **Pendiente**: revisar los módulos 02 a 04 con la misma regla.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: cada paso se dibuja y el mapa por capas

- **Qué cambió** (cuaderno 01, a pedido del autor):
  - **§2.2**: cada uno de los seis pasos dibuja su objeto con `gpd.GeoSeries([...]).plot()`.
    - En el texto se explica qué es una `GeoSeries`, que x es la longitud e y la latitud, y que
      escribir solo el nombre de la geometría muestra un dibujo rápido.
    - Los pasos 1 y 2 muestran que el dibujo es igual, pero son 4 objetos frente a 1.
    - Salen las dos celdas exploratorias del autor (`grupo` y `LineString`): la segunda mostraba
      la clase, no la línea. Su idea quedó dentro de cada paso.
  - **§2.3**: la envolvente convexa queda en su propia celda. Sigue la explicación nueva "Un mapa
    se arma por capas":
    - el primer `.plot()` crea el lienzo `eje`;
    - las capas siguientes llevan `ax=eje`;
    - lo último que se dibuja queda encima;
    - las letras y el título se escriben sobre el lienzo.
  - El código del mapa lleva un comentario por capa. Lo acompañan una tabla "¿Qué quito para ver
    una cosa u otra?" y una figura de cuatro paneles: solo la zona, solo los puntos, zona y
    después puntos, y puntos y después zona (los tapa).
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa. Las salidas se
  guardaron ejecutadas.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: largo en metros y área en metros cuadrados

- **Qué cambió** (cuaderno 01, §2.4):
  - En la tabla de funciones, `gi.describir_geometria` ahora dice "largo en metros (en un polígono,
    su perímetro: el largo del borde) y área en metros cuadrados (m²)".
  - La nota que sigue a la tabla de medidas explica que el largo se mide en una dirección (m) y el
    área en dos (m²), con el ejemplo de 10 m × 10 m = 100 m². También explica que en un polígono
    `longitud_m` es el perímetro (unos 2,6 km).
- **Por qué**: el autor preguntó por qué el largo va en metros y no en metros cuadrados. La columna
  `longitud_m` de un polígono podía confundirse con algo distinto del perímetro.
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: cómo se componen los siete tipos por dentro

- **Qué cambió** (cuaderno 01, §2.5, a pedido del autor): después de la tabla de los siete tipos va
  una figura gradual hecha con `shapely.get_parts`.
  - Cada fila es un tipo y las piezas internas se agregan de izquierda a derecha: la pieza nueva
    en color fuerte y las anteriores en claro.
  - Los puntos y las líneas se dibujan sobre los polígonos.
  - Sigue una nota de lectura:
    - los tipos simples tienen una sola pieza, y el hueco no es pieza aparte;
    - los multi juntan piezas del mismo tipo;
    - la colección mezcla tipos distintos.
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa. Las salidas se
  guardaron ejecutadas.
- **Ajuste (a pedido del autor, la figura gradual no le gustó)**: se reemplazó por una sola figura
  sencilla, de una celda, con los siete tipos en 2 × 4 paneles.
  - Cada panel muestra un uso real de una cadena de cafeterías: una cafetería, la cadena de 4
    locales, la ruta del repartidor, dos rutas, la zona de entrega, dos zonas y todo junto.
  - Cada pieza va en un color distinto y la zona queda de fondo en gris.
  - `pytest --nbmake` pasa.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: qué pasa con una capa sin sistema de coordenadas

- **Qué cambió** (cuaderno 01, §5.2, a pedido del autor). Primero se muestra a mano qué pasa con una
  capa sin sistema de coordenadas, y después viene la función del curso:
  - **Al transformarla**: `to_crs` da error ("Cannot transform naive geometries").
  - **Al dibujarla**: no hay error. Sobre las provincias en metros, el punto de Quito sin sistema se
    lee como metros y cae junto al (0, 0), a casi 10 000 km. La figura de dos paneles compara ese
    resultado con el punto bien hecho (`set_crs(4326)` y después `to_crs(32717)`), que cae en Quito.
  - Una nota explica que con las dos capas en grados el dibujo coincide "por suerte". Sigue una
    tabla de lo que agrega `gi.verificar_superposicion`.
  - La celda original con la función del curso se mantiene. La carga de provincias pasó a la celda
    de la figura.
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa. Las salidas se
  guardaron ejecutadas.

## 2026-12-07 · Pulido de cuadernos · Módulo 01: leer los límites del INEC a mano

- **Qué cambió** (cuaderno 01, §6.1, a pedido del autor). Antes de `gi.cargar_limites`, las
  parroquias se leen a mano con `gpd.read_file(..., encoding="latin1")`, tal como vienen del INEC.
  - La lectura muestra cuatro detalles:
    - columnas cortadas a 10 letras;
    - nombres en mayúsculas y sin tildes;
    - capa en EPSG:32717;
    - 4 geometrías inválidas.
  - Después se arreglan a mano, un paso por línea: `rename`, columnas útiles, `make_valid` y
    `to_crs(4326)`.
  - Sigue una tabla de lo que agrega la función del curso: aviso de reparación, `nombre_visible`
    con tildes, `origen`, lecturas guardadas en memoria y la opción `simplificado=True`.
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa. Las salidas se
  guardaron ejecutadas.
- **Pendiente para el otro chat (geoia)**: `_nombre_visible` pone en minúscula la palabra que va
  después de un paréntesis. Por ejemplo, "JULIO E. MORENO (CATANAHUAN GRANDE)" sale como
  "Julio E. Moreno (catanahuan Grande)". `str.capitalize()` no salta el "(".

## 2026-12-07 · Pulido de cuadernos · Módulo 01: §6 con la versión sencilla antes de la función

- **Qué cambió** (cuaderno 01, §6, a pedido del autor). Regla: siempre primero la versión sencilla,
  después la pesada con comentarios, porque no todos los alumnos tienen un nivel alto de Python.
  - **Dibujar el mapa del Ecuador**: primero `provincias.plot()` en una línea, después con estilo
    (una opción por línea, comentada). Sigue una tabla de lo que agrega `gi.mapa_estatico`.
  - **Filtrar**:
    - una provincia con `tabla[condición]` (Guayas por nombre);
    - dos provincias con `.isin(["09", "19"])` por código;
    - los cantones de Guayas (`codigo_provincia == "09"`, 25 cantones);
    - las parroquias del cantón Quito (`codigo_canton == "1701"`, 34 parroquias).
    - Cada resultado se dibuja. Sigue una tabla de lo que agrega `gi.filtrar_provincias` (tildes,
      mayúsculas, códigos, `nivel=`).
  - **Chequear una capa (§6.2)**: las cuatro preguntas a mano, una por línea, con los cantones.
    Siguen la tabla de `gi.chequear_capa` y su diccionario completo. La tabla de los tres niveles
    se reescribió con un bucle simple comentado, en lugar de la comprensión de diccionarios.
  - **Frecuencias (§6.3)**: primero `value_counts()` con las parroquias de Loja filtradas a mano
    por código `"11"`. Después viene `tabla_frecuencias_clase` con un comentario por paso.
- **Memoria**: la regla "primero se ve, después se guarda" se amplió con "versión sencilla primero,
  pesada después con comentarios; cada objeto construido se dibuja".
- **Verificado**: `pytest --nbmake notebooks/01_introduccion.ipynb` pasa. Las salidas se guardaron
  ejecutadas y la comprobación final del §7 sigue en ✔.
- **Ajuste**: en el §6.1, el punto 1 ahora dice que el límite de 10 letras es para los
  **encabezados** de las columnas. El **contenido** puede llegar a 254 caracteres (ejemplo:
  "GUASAGANDA (CAB. EN GUASAGANDA CENTRO)"). El punto 2 aclara que habla de los nombres de las
  parroquias.

## 2026-12-07 · Concurso del curso (nuevo, carpeta `concurso/`)

- **Qué es**: una aplicación de Streamlit para hacer las preguntas de apertura y de cierre de cada
  módulo, con temporizador automático, ranking e histórico. Reemplaza a Kahoot, que no suma juegos
  ni guarda el histórico. Tiene tres páginas:
  - **Participar**, en el celular: un apodo y 4 botones de colores.
  - **Presentador**, en el proyector y con clave:
    - sala de espera con los apodos;
    - pregunta con cuenta regresiva y número de respuestas;
    - revelación automática al terminar el tiempo (conteo por opción, la correcta resaltada,
      explicación y top 5);
    - "Avanzar solo" opcional;
    - podio del juego y total de la edición.
  - **Resultados**, con clave:
    - ranking total de la edición, para el premio;
    - resultados por juego;
    - aciertos por pregunta (los temas por reforzar);
    - "Antes y después" en los temas repetidos;
    - encuestas;
    - histórico en CSV.
- **Puntaje**: hasta 1000 puntos por acierto, más mientras más rápido. Las encuestas no dan puntos.
- **Datos**: SQLite local (`concurso/datos/`, fuera de Git). En la nube se usa una base Postgres
  configurada en los secretos.
- **Preguntas del módulo 01**, en `concurso/preguntas/`:
  - apertura: 6 encuestas para conocer al grupo y 11 preguntas generales de todo el curso;
  - cierre: 14 preguntas de lo visto, incluida la de los 7 tipos de geometría;
  - 4 temas repetidos para medir el aprendizaje.
- **Verificado**:
  - se simuló una partida con 12 participantes en una base temporal;
  - se capturaron con Chrome la sala, la pregunta (proyector y celular), la revelación (proyector
    y celular), el podio y los resultados;
  - las tres páginas y `app.py` corren sin excepciones en la herramienta de pruebas de Streamlit.
- **Pendiente**: elegir la nube y la base Postgres para publicarla.
- **Ajuste: nube de palabras** (a pedido del autor). Hay un tipo nuevo de pregunta, `"tipo": "nube"`:
  - es abierta y no da puntos;
  - en el celular aparece un campo de texto;
  - en el proyector, una nube que crece en vivo: más grande mientras más personas escriben lo
    mismo, y se muestra la forma más común ("INEC");
  - en Resultados, en la pestaña de encuestas.
  - La apertura del módulo 01 empieza con 4 nubes: una palabra asociada a "mapa", dónde trabaja,
    a qué se dedica y para qué quiere usar datos espaciales.
  - El nivel de Python, la experiencia con datos espaciales y el uso de IA quedan con opciones,
    para poder contarlos.
  - Verificado con capturas del proyector y del celular. También se comprobó que lo escrito no se
    borra con la actualización automática de cada segundo.
- **Ajuste: retroceder y no repetir preguntas** (a pedido del autor).
  - El presentador tiene "◀ Anterior". Vuelve a la pregunta anterior y muestra su resultado, sin
    reabrir el tiempo. Desde el podio vuelve a la última pregunta.
  - El cierre ya no repite textos de la apertura. Los 4 temas del "antes y después" se preguntan
    de otra forma, con un caso:
    - qué número es la longitud de Quito;
    - cuál NO es uno de los 7 tipos;
    - dos zonas de entrega en un objeto;
    - qué hacer primero para medir en metros.
  - Dentro del cierre salieron las preguntas que se pisaban: "Quito invertido" (igual a la del
    orden de las coordenadas) y "por qué no medir en grados" (igual a la de medir en metros).
    Entraron "la laguna del parque es un hueco" y "qué es un GeoDataFrame".
  - Una revisión automática de similitud entre todos los textos no encontró pares repetidos.

## 2026-12-07 · Todo el curso · README y página de las presentaciones

- **Qué cambió**:
  - se crea `README.md` en la raíz: qué es el curso, los 9 módulos con su pregunta del día, qué hay en cada carpeta, cómo empezar paso a paso (instalar Python, Git y VS Code; clonar; crear el entorno; bajar Data Points de Drive con la estructura exacta de carpetas; verificar; abrir el cuaderno; `git pull` antes de cada clase), datos y presentaciones;
  - se crea `scripts/publicar_presentaciones.py`, que copia los `index.html` ya armados a un repositorio público aparte (`GeoanaliticaAumentadaIA-clases`) para servirlos con GitHub Pages.
- **Por qué**: el repositorio del curso es privado y GitHub Pages gratis solo funciona con repositorios públicos; así los participantes siguen las clases desde la web sin ver el resto del proyecto.
- **Publicado** el 2026-12-07: repositorio público `robayoMricardo95/GeoanaliticaAumentadaIA-clases` con GitHub Pages en https://robayomricardo95.github.io/GeoanaliticaAumentadaIA-clases/ (portada y 9 presentaciones). Para actualizar: `python scripts/publicar_presentaciones.py`.

## 2026-12-07 · Concurso · La clave del presentador sale del código

- **Qué cambió**: `almacen.clave_presentador()` ya no tiene clave por defecto; se lee solo de `.streamlit/secrets.toml` (ignorado por Git). Sin ese archivo, las páginas Presentador y Resultados no se abren. LEEME del concurso actualizado.
- **Por qué**: el repositorio se hará público durante el curso y la clave quedaba a la vista.

## 2026-12-07 · Todo el curso · README: todo desde VS Code

- **Qué cambió**: los pasos de «Cómo empezar» se hacen dentro de VS Code: clonar con **Git: Clone**, comandos en su terminal, crear `Data Points` y arrastrar los archivos en el Explorador, elegir el kernel `.venv`, `git pull` también desde Source Control y el consejo de trabajar en una copia del cuaderno.
- **Por qué**: los participantes ya saben usar VS Code; así no tienen que pasar por PowerShell ni el Explorador de Windows.

## 2026-12-07 · Módulo 01 · Presentación: láminas 3, 4 y 7–8

- **Qué cambió**:
  - láminas 7 («¿Por qué Python?») y 8 («¿cuál es cuál?») se unen en una sola: «¿Por qué Python? Del SIG con clics a la geocomputación». Cadena: análisis espacial → SIG (1963, clics) → geocomputación (1996, código) → lo que habilita (automatizar, geoestadística, IA geoespacial) → geoanalítica; abajo GDAL, PROJ y GEOS en una línea cada uno. Se quita el gancho de Toyota y Chevrolet;
  - lámina 3: título «La ruta de hoy: del dato suelto al mapa del Ecuador»; cada paso es una pregunta (¿Qué es un dato espacial?, ¿Cómo se dibuja?, ¿Cómo se ubica y se mide?, ¿Se puede confiar?) con «La idea» que encadena con el siguiente; la frase final ya no promete preguntarle a la IA hoy (llega desde el módulo 04);
  - la sección 1 pasa a llamarse «1 · ¿Qué es un dato espacial?» en sus chips;
  - lámina 4: el SRC se define por unidad (grados o metros) y origen, con EPSG:4326 para guardar y EPSG:32717 para medir;
  - se renumeran las referencias a láminas (separadores, mapa de la clase, notas). La presentación queda en 30 láminas.
- **Por qué**: pedido del autor: la lámina 7 y la 8 contaban la misma historia por separado y el gancho no tenía relación; la lámina 3 no tenía secuencia clara.
- **Ajuste**: lámina 2, la evolución queda solo con títulos (Mapa a mano, SIG con clics, Con código, Análisis aumentado con IA), sin nombrar a Snow para no adelantar el chiste de la lámina 8; lámina 3, los pasos 2 a 4 vuelven a su texto anterior (más claro), el paso 1 queda nuevo sin nombrar a Snow, y se quita la frase final.
- **Ajuste 2**: lámina 3 sin paja: cada «¿Qué es?» y «Veremos» se lee de corrido; coordenadas incluye «los principales sistemas de georreferenciación»; Ecuador en datos queda en «cómo leerlos y chequearlos antes de usarlos».
- **Ajuste 3**: lámina 5, «Lo que usamos en el curso» queda solo con nombres, en cinco tarjetas con etiquetas (Límites y población, Calles y lugares, Seguridad, Clima y relieve, Negocio); «simulado» se conserva como marca pequeña; sin módulos ni detalles.
- **Ajuste 4**: sin fechas repetidas. Las fechas de herramientas (SIG 1963, código 1996) quedan solo en la lámina 2; la lámina 7 las pierde. La lámina 10 pasa a «De Snow a la IA: las ideas que usaremos en el curso», en dos filas: ideas clásicas (Snow 1854, Moran 1950, Krige 1960s, Tobler 1970) y, con un clic, métodos con puntos y polígonos de la era de la computación y la IA (LISA 1995, HDBSCAN 2013, random forest espacial y validación por zonas 2017–18, agentes 2023), cada uno con el módulo donde se usa. Sale Tomlinson y el «2004+».

## 2026-12-07 · Módulo 01 · El sistema de coordenadas sube a la §3

- **Qué cambió**:
  - cuaderno: la sección de sistemas de coordenadas pasa de §5 a **§3**, justo después de los siete tipos de geometría; «Guardar y leer capas» pasa a §4 y «Ver los datos en un mapa web» a §5. Se renumeran subsecciones (3.1 a 3.5), la tabla de la portada y las referencias internas (§1, §2.2, §2.4, §6.1). En §2.4 se agrega que el paso a metros se explica en la §3. El bloque se movió sin cambiar código: no comparte variables con «guardar» ni con «mapa web». Cuaderno ejecutado de nuevo con sus salidas;
  - presentación: las 4 láminas de coordenadas (ahora 16 a 19, sección «5 · El sistema de coordenadas») van después de las de geometría; formatos y mapa web pasan a «6 · Guardar y ver la capa» (láminas 20 y 21). Nuevo separador «Cuaderno §2» (lámina 15); el siguiente pasa a «Cuaderno §3, §4 y §5 · Medir, guardar y ver» (lámina 22) y el último a «Cuaderno §6 y §7 · Ecuador en datos» (lámina 25). Se actualizan chips 📓, la ruta de la lámina 3, la lámina 4, el mapa de la clase y las notas. La presentación queda en 31 láminas.
- **Por qué**: el cuaderno ya medía en metros y mostraba mapas desde §2.4 sin haber explicado el sistema de coordenadas; ahora se explica apenas termina la geometría y antes de guardar o mostrar cualquier capa.
- **Ajuste**: lámina 12 con redacción más clara: la línea «une los puntos en orden: es un recorrido y ya tiene largo; cada punto se llama vértice»; cada tarjeta y los dos desvíos en frases completas con punto final; regla de oro «si se invierten, cae en la Antártida».
- **Ajuste**: lámina 12, desvíos explicados con el porqué: la envolvente es la figura que rodea los puntos sueltos (sirve para estimar cuánto ocupa la zona); el «8» se puede crear y guardar, pero mide mal porque sus dos mitades se restan (el área sale a menos de la mitad). Notas del expositor con la explicación técnica (regla del estándar, área con signo, cruces con otras capas que fallan en silencio).
- **Ajuste**: cuaderno §2.4, nueva celda «¿Por qué está mal, si Python lo deja crear?» justo después de crear el «8» (se puede crear y guardar, pero el área sale mal porque sus mitades se restan, y al cruzarlo con otras capas puede fallar; por eso is_valid y make_valid antes de medir). Se corrigen las referencias del cuaderno a la lámina 13, que ahora es la 12.
- **Ajuste**: lámina 12, la regla de oro suma los rangos de coordenadas (mundo: longitud −180 a 180, latitud −90 a 90; Ecuador: longitud −92 a −75, latitud −5 a 1,5) y una pista para detectar errores (latitud cerca de −78 = al revés; fuera de rango = mal ubicado), anticipando la §3.

## 2026-12-07 · Módulo 01 · Nada de medir antes de la §3

- **Qué cambió**:
  - cuaderno §2: se quitan todas las medidas (área del multipunto, largo de la línea en grados, área del polígono y del hueco en grados², área del «8»). Los textos hablan de recorrido y zona, no de largo y área. La celda del «por qué el 8 está mal» queda corta y manda a la §3.3. De la tabla de funciones del §2.4 sale `gi.describir_geometria`;
  - cuaderno §3.3: nueva subsección «Las piezas del §2, ahora en metros» con `gi.describir_geometria`, la tabla de medidas (largo, perímetro y área en m²) y la explicación de por qué el «8» mide mal (sus mitades se restan);
  - presentación, láminas 12 a 14: sin largo ni área en las tarjetas; el «8» «da resultados falsos sin avisar (al medirlo, lo vemos en la §3)».
- **Por qué**: medir pertenece al sistema de coordenadas; mezclarlo con las geometrías confundía.

## 2026-12-07 · Módulo 01 · Revisión del autor al cuaderno, ajustada

- **Qué cambió** (el autor quitó el «motor compartido» del §0 y las cuatro piezas del §1.1; se ajustó lo que quedó suelto):
  - §1.1: vuelven el encabezado corto y la celda que carga el subcircuito, las avenidas, las UPC y las clínicas (ahora también define `carolina`), porque las celdas que el autor dejó (atributos de las UPC y el mapa) las necesitan; «Pieza 3 · Latitud y longitud» pasa a «Latitud y longitud»;
  - §2.2: el comentario de la ruta dice el orden que usa el código (A → C → B → D);
  - §3.3: el texto ya no fija el largo de la línea (cambia con el orden de la ruta);
  - ejercicio del §2: «# ← ¿qué falta aquí?»;
  - presentación: el separador del §0–§1 y las notas de las láminas 4 y 7 ya no citan el «motor compartido» ni las cuatro piezas en el cuaderno.
  - Cuaderno ejecutado con sus salidas; nbmake pasa.

## 2026-12-07 · Módulo 01 · Fuera las láminas de cafeterías y de tipos; los 7 tipos van a la lámina 12

- **Qué cambió**: se eliminan las láminas «Las 8 cafeterías de Quito» y «Siete tipos de geometría… y polígonos que fallan» (su contenido ya estaba en la lámina 12 y en el cuaderno §2.3–§2.5). La lámina 12 suma una franja con los 7 tipos de geometría del estándar Simple Features, incluida `GeometryCollection` («una mezcla: un local, su ruta y su zona en un solo objeto»); su etiqueta pasa a «Cuaderno §2» y el desvío 2 remite al cuaderno §2.4. Se renumeran separadores, mapa de la clase y notas. La presentación queda en 29 láminas.
- **Ajuste**: lámina 12, la regla de oro con los rangos ya no está visible desde el inicio: aparece con el último clic, después de las piezas, los 7 tipos y los dos desvíos.

## 2026-12-07 · Módulo 01 · El sistema de coordenadas en una sola lámina

- **Qué cambió**: las láminas «"-78.49 y -0.21": ¿es un lugar?», «Toda proyección sacrifica algo» y «Se guarda en latitud y longitud, se mide en metros» se unen en una (lámina 14): «Solo si sabemos en qué sistema están, sabemos dónde están» + la analogía de la hora en Ecuador y Madrid; cuatro tarjetas, una por clic (geográfico EPSG:4326 para guardar; proyectado que cuida formas: Mercator y UTM 17 Sur para medir; cuida áreas: Equal Earth; cuida distancias: azimutal equidistante); al pie, set_crs frente a to_crs y el dato curioso de Groenlandia con la recomendación de la ONU en una línea. Sale la caja «Un mapa más justo» y la tabla de códigos (quedan dentro de las tarjetas). Se aclara que el geográfico no es una proyección. Se renumeran separadores, mapa de la clase y notas. La presentación queda en 27 láminas.
- **Ajuste**: ejercicio para casa del §2 («su ruta y su barrio»): sin medidas (el largo y el área pasan a «para pensar», en la §3); el barrio vuelve a fallar a propósito hasta cerrarlo; nuevo diccionario opcional `OTRAS_ZONAS` para sumar polígonos (una zona al inicio y otra al final de la ruta); el mapa se arma con una fila por pieza, comentado línea por línea, y `cmap="tab10"` da un color a cada pieza sin importar cuántas sean.
- **Ajuste**: cuaderno §3.2, la figura del punto sin sistema pasa a tres casos comentados (✔ mapa y punto en metros; ✘ mapa en metros y punto sin sistema, a 10 000 km; ✔ mapa y punto en latitud y longitud, sin transformar). Nuevo texto: para dibujar basta que las capas estén en el mismo sistema; proyectar a UTM es para medir; to_crs solo falla con una capa sin etiqueta.

## 2026-12-07 · Módulo 01 · Las definiciones, a la vista

- Lámina 4: la regla ahora dice que cada cosa del mapa (la UPC, una avenida, el subcircuito) es un
  **objeto geográfico**, con sus cuatro piezas.
- Lámina 12: la franja de los 7 tipos empieza por «En los **datos vectoriales**, la geometría de
  cada objeto es de uno de 7 tipos».
- Lámina 22: «Puntos, líneas o polígonos (datos vectoriales)».
- Glosario: nuevo «Objeto geográfico» (geometría + atributos, una fila de la tabla); «Dato espacial
  (o geográfico)» aclara que puede ser vectorial o ráster; «Vectorial / Ráster» con ejemplo; «Los 7
  tipos de geometría» reemplaza a «Multipunto, multilínea…»; polígono = «borde cerrado que encierra
  una zona»; geometría inválida = «da resultados falsos sin avisar».
- Cuaderno §1: una frase: cada fila es un objeto geográfico = geometría + atributos.

## 2026-12-07 · Módulo 01 · Lámina 15: el porqué de la franja 17, en una frase

- **Qué cambió**: la lámina de las franjas UTM ya no trae las tres cajas de porcentajes de distorsión (eran reales, calculadas con el factor de escala de PROJ, pero sobraban en clase). Nuevo título «Medimos con la franja 17: la que usan los datos oficiales» y una sola razón: casi todo Ecuador continental cae en el gajo 17 y los límites oficiales del INEC y de SEMPLADES vienen en WGS 84 / UTM zona 17 Sur (comprobado en sus archivos .prj). El mapa de franjas se agranda. El cuaderno §3.4 no cambia.
- **Ajuste de diseño**: lámina 15, el texto pasa a cuatro cajitas en columna junto al mapa (🍊 60 gajos → 📍 Ecuador, gajo 17 → 🏛️ INEC y SEMPLADES en UTM 17 Sur → 📏 nosotros, EPSG:32717). Lámina 16, «¿Por qué quedó atrás?» y «¿Qué lo reemplaza?» se vuelven un cara a cara fila por fila (varios archivos → uno solo; 10 letras → nombres completos; 2 GB y fechas sin hora → sin tope y con hora) y una línea al pie. Nuevas clases `.utm-gajos`, `.utm-paso`, `.duelo` en estilos.css.
- **Ajuste**: lámina 17 (Poliburgers) se vuelve una pregunta para la sala: se le da a `folium.Marker` el punto como lo usa shapely, `[-78.49, -0.21]`, y se vota dónde aparece (A Quito, B error, C Antártida). Con un clic se marca la C y la explicación: folium pide [latitud, longitud] y no avisa; truco: dibujar capas con `.explore()`. Sale el dato curioso de R (`sp` y sus cuatro envases). Nuevas clases `.voto*` en estilos.css (`.quiz` ya existía para otra cosa).
- **Ajuste**: las láminas «Leer los límites oficiales» y «Chequear una capa» se funden en una (lámina 19, «Los límites oficiales: leerlos y chequearlos»): arriba, provincias → cantones → parroquias con su código encadenado (17 → 1701 → 170150); abajo, cuatro cajitas que aparecen con cada clic (¿tiene sistema?, ¿geometrías bien?, ¿celdas vacías?, ¿códigos como texto?), marcadas con la sección donde ya se vieron; al final, la tabla de frecuencias y la nota de las mayúsculas del INEC. Sale el gancho del Excel. Se renumeran separador, mapa de la clase y notas. La presentación queda en 26 láminas. Nuevas clases `.dpa`, `.chequeo`, `.chq` en estilos.css.
- **Ajuste**: lámina 19, el chequeo se presenta como un **análisis exploratorio (EDA) espacial** en cinco preguntas numeradas, cada una con qué revisa, su beneficio (✔) y la instrucción de Python: (1) ¿tiene sistema de coordenadas? `capa.crs`; (2) ¿geometrías bien? (vacías o con el borde cruzado) `is_valid`; (3) ¿celdas vacías? (un dato que nadie registró) `isna()`; (4) ¿códigos como texto? (el código es la «cédula» de cada zona para unir tablas) `astype(str)`; (5) ¿cuántos hay de cada uno? (tabla de frecuencias) `value_counts()`. Al final, una franja «↻ Es un ciclo»: se corrige y se vuelve a preguntar hasta que las cinco salgan bien.

## 2026-12-07 · Módulo 01 · Código comentado para explicarlo en clase

- **Qué cambió**: 60 celdas de código del cuaderno 01 llevan comentarios nuevos que dicen qué hace cada función y qué significa cada argumento (por ejemplo `color`, `edgecolor`, `linewidth`, `markersize`, `ax=eje`, `crs`, `set_crs` frente a `to_crs`, `.explore(style_kwds=…)`, `folium.Marker([latitud, longitud], popup=…)`, `try/except`, `isin`, `iloc`, `value_counts`, y los argumentos de las funciones `gi.*`). Las funciones escritas en clase explican sus parámetros. Se corrige la errata «para   ano tapar». El código no cambia: se comprobó celda por celda comparando el árbol de sintaxis; nbmake pasa.

## 2026-12-07 · Módulo 01 · §6 en orden: primero se chequea, después se usa

- **Qué cambió**: el §6 del cuaderno usaba la capa (dibujar, filtrar) y recién después la chequeaba. Ahora sigue el ciclo de la lámina 19: **6.1** leer la capa tal como viene → **6.2** chequearla (las cuatro preguntas a mano y con `gi.chequear_capa(crudas, columna_codigo="DPA_PARROQ")`, sobre las parroquias crudas del INEC: sale `lista_para_usar = False` por 4 geometrías inválidas) → **6.3** corregir (a mano y con `gi.cargar_limites`) y volver a chequear los tres niveles (todos `True`) → **6.4** usar: dibujar y filtrar → **6.5** tabla de frecuencias (la quinta pregunta). Sale el ejemplo de la «capa con problemas» inventada (la capa real ya muestra uno) para aligerar. Cuaderno ejecutado con sus salidas; nbmake pasa.

## 2026-12-07 · Módulo 01 · Revisión general antes de cerrar

- Lámina 15: su etiqueta apuntaba al cuaderno §3.4, que ya no existe (la tabla de distorsión se quitó); ahora dice §3. El §3.5 del cuaderno (Mercator frente a Equal Earth) pasa a ser el §3.4, también en las notas.
- Ya no hay §7 en el cuaderno: se corrigen la lámina 3, el separador «Cuaderno §6» (ahora con §6.1–6.3 y §6.4–6.5), el mapa de la clase y la portada del cuaderno.
- El ejercicio de los dos cantones ya no remite a «la tabla de la sección 3.4», sino a la lámina 15.
- Chips de sección renumerados sin saltos: 1 · dato espacial, 2 · historia, 3 · modelo vectorial, 4 · sistema de coordenadas, 5 · guardar y ver, 6 · Ecuador en datos.
- Revisadas las 26 láminas en captura: nada se desborda. nbmake pasa.

## 2026-12-07 · Concurso · Perfil de los participantes y guía para la nube

- **Apertura del módulo 01**: el nivel de Python se autopercibe en cuatro niveles (bajo, medio bajo, medio alto, alto) y se suma la misma pregunta para el análisis de datos geoespaciales. «¿Ha trabajado con datos espaciales?» pasa a «¿Cómo trabaja hoy con datos espaciales?» (Todavía no · Solo direcciones en Excel · En QGIS o ArcGIS · Con código).
- **Nuevo campo `perfil`** en las preguntas de encuesta y nube: marca qué respuestas van al reporte.
- **Resultados → 👥 Participantes** (con clave): una fila por persona con dónde trabaja, a qué se dedica, para qué quiere datos espaciales, cómo los usa hoy, si usa IA y sus dos niveles; un gráfico por pregunta de opciones y descarga en CSV. Probado con datos de prueba en una base temporal.
- **concurso/LEEME.md**: el campo `perfil` y los pasos para publicarlo en Streamlit Community Cloud con una base Postgres gratis (Neon).

## 2026-12-07 · Concurso · El presentador cierra cada pregunta

- **El tiempo es una referencia**: la pregunta ya no se cierra sola; sigue recibiendo respuestas (con 500 puntos como mínimo si acierta) hasta que el presentador pulsa **⏹ Cerrar** junto al reloj o **⏹ Cerrar pregunta** en la barra lateral. Con **Avanzar solo** se cierra al acabarse el tiempo, como antes.
- **Pantalla del presentador**: arriba, cuántas personas participan y cuántas ya respondieron. Al cerrar: gráfico de barras con cuántas personas eligieron cada respuesta (y su porcentaje; la correcta en verde), la respuesta correcta y por qué, y el top 5 solo en las preguntas con puntos. En las encuestas (niveles, perfil), el gráfico y la aclaración de que no suman puntos.
- **🔑 Respuestas del juego** (barra lateral, solo para el presentador): la correcta de cada pregunta y su explicación.
- **Explicaciones**: las 16 preguntas con respuesta correcta que no tenían el porqué (11 de la apertura y 5 del cierre) ya lo tienen. El participante también la ve en su celular al cerrarse la pregunta.
- Probado de punta a punta en una base temporal: respuesta tardía aceptada con 500 puntos, respuesta después de cerrar rechazada, encuestas sin puntos en el ranking.

## 2026-12-07 · Concurso · Publicado en Azure

- **Web App** `concurso-geoanalitica` (https://concurso-geoanalitica.azurewebsites.net, plan B1 Linux, West US 2) y **PostgreSQL** `pg-concurso-geoanalitica` (B1ms, base `concurso`) en el grupo `rg-geoanalitica`. En East US 2 no había cupo para B1 ni para PostgreSQL B1ms. Probado contra la base de Azure: el flujo completo funciona y la edición de prueba se borró.
- `almacen.py`: si no hay `secrets.toml`, lee `CLAVE_PRESENTADOR` y `BASE_DE_DATOS_URL` de las variables de entorno (la configuración de la Web App). Nuevas funciones `borrar_edicion` y `ediciones`.
- **Resultados → 🗑 Borrar una edición** (barra lateral): borra participantes, respuestas y nubes de una edición, pidiendo escribir su nombre para confirmar.
- **`admin/admin_concurso.ipynb`** (fuera de GitHub, en `.gitignore` junto con su conexión): participantes y perfil, cada respuesta con su pregunta y puntos, podio por juego y total, aciertos por pregunta y respuestas abiertas; filtra el horario de clase (19:00–21:30, hora de Ecuador).

## 2026-12-07 · Concurso · Corrección: precisión de la hora en PostgreSQL

- En Azure, el participante veía `StreamlitValueOutOfRangeError` en la barra de tiempo y el reloj del presentador marcaba más segundos de los que tenía la pregunta. Causa: las columnas de tiempo se crearon como `REAL`, que en PostgreSQL guarda solo unos 7 dígitos; la hora en segundos (10 dígitos) se redondeaba hasta en un minuto. En SQLite no pasaba. Se cambiaron a `DOUBLE PRECISION` en la base de Azure y en `almacen.py`, y la barra del participante queda siempre entre 0 y 1. Redesplegado.
- **Recargar ya no saca a nadie**: el apodo del participante queda en la dirección (`?apodo=…`) y el presentador queda recordado con una huella de la clave (`?p=…`, no la clave), en Presentador y Resultados. Probado y redesplegado.

## 2026-12-07 · Concurso · Colapso en clase y apagado

- Con unas 10 personas, el servidor de la Web App (B1: 1 procesador, 1,75 GB) llegó al 99–100 % de procesador y 91–95 % de memoria, con respuestas de hasta 27 s; la base PostgreSQL estuvo tranquila (7–13 %). Causa: Streamlit vuelve a ejecutar el script completo por cada sesión y cada pantalla se refrescaba cada segundo. Faltó una prueba de carga antes de la clase.
- Apagado para no pagar: Web App detenida, plan bajado a F1 (gratis, sin Always On) y PostgreSQL detenida (Azure la vuelve a encender sola a los 7 días). Los datos de la clase siguen en la base.
- Pendiente: decidir si se rehace el concurso con FastAPI + HTML/JS (recomendado) y probarlo con carga.

## 2026-12-07 · Módulo 02 · Segunda depuración con lo aprendido en el módulo 01

- **Presentación: de 28 a 24 láminas** (de 19 a 15 láminas de contenido en el recorrido de la clase).
  - **Los tres tipos de datos en una sola lámina** (antes 3: tipos, geoestadístico y patrones): tres tarjetas, cada una con su figura, y las tarjetas 2 y 3 aparecen con clic. Interpolar y los patrones aleatorio/agrupado/regular quedan dentro de cada tarjeta.
  - **«De puntos a zonas: tasas, no conteos»** une la antigua lámina de tasas (bloque 1) con «De puntos a zonas» (bloque 3): los tres pasos, la tabla del cantón grande y el pequeño, y la figura de número frente a tasa. La tasa queda donde se calcula (§3.2). El lugar más cercano pasa a las notas (sigue en §3.4).
  - **«Lo que sabemos de tablas, funciona con mapas»** une atributos y código DPA: la tabla de operaciones (solo Python) y tres reglas que aparecen con clic: el mapa a la izquierda, por código y no por nombre, y el código como texto. La cadena 17 → 1701 → 170150 ya se vio en el módulo 01 y aquí solo se recuerda.
  - **«Qué método va con cada tipo»** pasa a un **anexo** al final, para consultar.
  - Fuera las comparaciones con R en el texto visible (columna «En R», `group_by`, «iguales en R y en Python»).
  - La tarjeta 1 de «La clase de hoy» dice «Solo presentación»; separadores, mapa de la clase y sus notas con los números nuevos (vuelta en 11, 17 y 20; separadores 10, 16 y 19; anexo 24).
  - `comun/estilos.css`: clases `.tipos-fig` y `.reglas-union`.
- **Cuaderno (`scripts/construir_cuaderno_02.py`)**: todas las celdas de código comentadas (qué hace cada función y cada argumento), también los ejercicios, el taller y las soluciones; las funciones de clase (`calcular_tasa_clase`, `malla_hexagonos`, `contar_en`) explican sus argumentos. Se quitó una segunda carga de `subcircuitos` en §3.5 (ya estaba cargada en §1.3). Comprobado con el árbol de sintaxis: el resto del código es idéntico.

### Módulo 02 · El cuaderno se reestructura: de dónde sale cada cosa y qué hace por dentro

- **El hilo del cuaderno**: la pregunta «¿están las UPC donde ocurren los incidentes?» guía todo. Cada sección dice qué pieza deja lista (conseguir las capas → mirar y ordenar la tabla → preguntar al mapa → fabricar zonas → contarlo en un mapa → taller).
- **§0 · Mapa de las funciones del módulo**: tabla con cada función de `go`, para qué sirve, qué usa por dentro (`gpd.read_file`, `osmnx.features_from_polygon`, `merge`, `gpd.sjoin_nearest`, `dissolve`, `HeatMap`…) y en qué sección está.
- **Cajas plegables «🔧 Por dentro»** (se abren con un clic) en 12 funciones: de dónde salen los datos, qué hace paso a paso y qué cambiar para hacerlo en otro país. La de OpenStreetMap trae el código de descarga con `osmnx` (polígono + etiquetas) y cómo cambiarlo (`features_from_place("Lima, Peru", ...)`, otras etiquetas).
- **§1 · De dónde sale cada capa**: tabla de fuentes; los subcircuitos se miran y se dibujan; los incidentes se explican en dos arreglos (nombres → códigos, con el reporte en palabras: 100 % con provincia, 99,79 % con cantón y parroquia, 73,84 % con subcircuito; y las coordenadas, antes y después) y con su diccionario de datos; OpenStreetMap con sus etiquetas, el tamaño de cada capa y la tabla de las UPC. Se quitó la línea suelta de «coordenadas reparadas».
- **§2**: la población y la encuesta se miran antes de usarlas, con su diccionario de columnas. **Manos a la obra de la encuesta**: muestra la tabla de los cantones y un mapa con las tres variables como capas y un **selector de capas** (`folium.LayerControl`), con los tres porcentajes al pasar el ratón.
- **Primero a mano, después la función del curso**: la tasa por provincia (`groupby` + `merge`), el lugar más cercano (`gpd.sjoin_nearest`), el buffer (`to_crs(32717).buffer`) y el coroplético (`explore(scheme=...)`), cada uno con su tabla de «qué agrega». §7 comprueba que lo hecho a mano da lo mismo (tasas, distancia promedio y área del buffer).
- El cuaderno pasa de 49 a 126 celdas; las cajas plegables no ocupan pantalla si no se abren. Ejecutado completo (soluciones) y `pytest --nbmake` en verde.
- **Para el otro chat (geoia)**: en la capa de cantones, «Rumiñahui» sale como «Rumiðahui» (`nombre_visible`, codificación).

### Módulo 02 · Cada base en cuatro pasos: cómo viene, qué está mal, dónde se corrige y el resultado

- Pedido del autor: no saltar directo a `go.cargar_...` sin mostrar la tabla de origen, ni arreglar a mano: **ver el problema y después el `.py` que lo corrige**.
- Nueva función de clase `ver_codigo(funcion)` (§0): muestra el código real de una función de `geoia/operaciones.py` como bloque de código en Markdown, que toma los colores del tema del editor (con `IPython.display.Code` salía en blanco sobre blanco en el tema oscuro de VS Code).
- **§1.2 Subcircuitos**: ① `gpd.read_file(go.RUTA_SUBCIRCUITOS)` tal cual (16 columnas, EPSG:32717); ② tabla de lo que molesta (nombres cortados a 10 letras, columnas sobrantes, metros, geometrías) y las coordenadas en metros; ③ `ver_codigo(go._subcircuitos)`; ④ `go.cargar_subcircuitos()` y el mapa de Quito.
- **§1.3 Incidentes**: ① `pd.read_excel` tal cual; ② tres problemas a la vista: coordenadas sin punto decimal (gráfico de cuántas cifras tiene cada coordenada: la longitud debería tener 2 y casi todas tienen 8 a 16; solo 10 de 140 479 longitudes caen en el Ecuador tal como vienen), tildes rotas (CAÃ‘AR, 1 791 incidentes) y la zona por nombre con «S/D»; ③ `ver_codigo` de `_leer_delitos_ecu`, `homologar_pertenencia` y `reparar_coordenadas`, cada uno explicado en palabras (ejemplo: −78 549 370 000 000 ÷ 10¹² = −78.54937); ④ `go.cargar_incidentes()`, antes y después, mapa de 5 000 incidentes reparados sobre las provincias, el reporte y el diccionario de datos.
- **§1.4 OpenStreetMap**: `ver_codigo(go.cargar_osm)`, tabla con cuántos elementos «sin nombre» trae cada capa, y la caja de cómo se descargó.
- **§2.1 Población**: ① las dos tablas del `.RData` (urbana y rural); ② lo que molesta (sumar, columna «2017», ponderar, sin geometría, Galápagos); ③ `ver_codigo(go._poblacion)`; ④ el resultado.
- **§2.4 Encuesta**: ① tamaño y tipos de columna, sin mostrar personas; ② gráfico del nivel de educación tal como viene (nombres repetidos, doble espacio, vacíos) y tabla de lo que molesta; ③ `ver_codigo(go._tabla_encuesta)`; ④ el resultado.
- Las cajas «🔧 Por dentro» de estas cinco funciones se reemplazaron por este recorrido; las demás siguen. Cuaderno de 152 celdas, ejecutado completo y `pytest --nbmake` en verde.

### Módulo 02 · Menos detalle, calidad antes y después, OpenStreetMap en vivo

- **Sin curso anterior ni tercera persona** (cuadernos 02, 03 y 04): las bases se describen como «modificadas con un factor de simulación»; las capas de OpenStreetMap «se descargaron una vez para que ustedes puedan usarlas después».
- **Números completos en todos los cuadernos** (01 a 07 y 09): `pd.set_option("display.float_format", ...)` en la celda de preparación; −7.85e+13 se ve como −78549370000000. El 08 ya tenía su propio formato.
- **§1.3**: se quitaron `ver_codigo(go.homologar_pertenencia)` y `ver_codigo(go.reparar_coordenadas)`; en su lugar, una tabla con qué problema resuelve cada corrección (su caja negra se abre en el módulo 03). Se queda `ver_codigo(go._leer_delitos_ecu)`.
- **Calidad antes y después**, antes del mapa: punto que cae en el Ecuador (6 al inicio → 139 987, 99,6 %), que no cae, con código de parroquia (0 → 99,8 %) y de subcircuito (0 → 73,8 %). Se quitó la tabla del reporte.
- **§1.4**: consulta en vivo a la Overpass API con `requests` (colegios de un rectángulo de Quito, tres servidores de respaldo y, sin internet, la copia guardada); la descarga completa se describe en 7 tareas. Se quitaron `ver_codigo(go.cargar_osm)` y la caja con el código de `osmnx`. `requests` reemplaza a `osmnx` en la tabla de librerías.
- **§2.1 y §2.4**: `ver_codigo(go._poblacion)` y `ver_codigo(go._tabla_encuesta)` pasan a una lista de tareas (1, 2, … n).
- **Agentes**: se quitaron los de §1 a §4; queda el de §5.
- Cuaderno de 138 celdas; soluciones ejecutadas completas.

### Módulo 02 · Cada operación aparece cuando el mapa la necesita

- **Decisión**: todo se queda en el módulo 02 (no se mueve nada al 03), pero en otro orden. El hilo sigue siendo «¿están las UPC donde ocurren los incidentes?» y cada bloque responde una pregunta.
- **Cuaderno**: §3 **Contar por zona** (tasa, tres cortes del coroplético, sumar sin promediar) · §4 **¿Y si los puntos no traen su zona?** (relaciones; conteo por ubicación con `gpd.sjoin` a mano y dos coropléticos lado a lado, declarado frente a ubicación; hexágonos; puntos, grupos y calor) · §5 **¿Qué tan lejos está la ayuda?** (UPC más cercana, buffer, cerca de colegios, intersección y recorte, y un mapa nuevo con capas: hexágonos, cobertura de 500 m de las UPC, UPC e incidentes fuera; 31 % de los incidentes de Quito urbano quedan a más de 500 m). El agente queda al final de §5.
- §1 dice qué **tipo de dato** es cada capa (la pregunta con la que cerró el módulo 01). Tablas del hilo y del mapa de funciones con las secciones nuevas.
- **Presentación (23 láminas)**: la lasaña y enseguida los tres pisos; la clase de hoy con los cuatro pasos nuevos; los tres tipos conectados con la última lámina del 01 (de qué casilla viene cada uno); quiz; **«Cada dato, su mapa»** al inicio con seis mapas (qué es, úselo, no lo use); bloque «Contar por zona» (tablas, tasas, cortes, sumar); bloque «¿Y si no traen zona?» (relaciones, hexágonos); bloque «¿Qué tan lejos?» (geoprocesos). Se quitaron «De un tipo a otro» y «Las capas de la clase». Cuatro separadores al cuaderno. Sin «el autor» ni scripts en R en notas y bibliografía.
- `comun/estilos.css`: `.guia-mapas`, `.tipos-puente`, `.viene-de`; figuras de los tres tipos a 140 px.

## 2026-12-08 · Módulos 03, 04 y 05 · El mismo principio del 02

- **Módulo 03** (cuaderno reescrito sobre el mismo código): hilo «¿cuánto le creemos a cada punto?», «Cómo leer», cada base en cuatro pasos (① cómo viene, ② qué está mal con evidencia, ③ las tareas de la función del curso en palabras, ④ el resultado), todo el código comentado. §6 abre **las dos** cajas negras del 02: de nombres a códigos (`go.homologar_pertenencia`: reporte por nivel y nombres que no cruzaron, p. ej. LA CONCORDIA 247) y reparar coordenadas; §6.4 ya no repite el 02: muestra solo las parroquias donde pertenencia y ubicación no coinciden. Sin «script 3.3», «Así lo hacía R» ni «el autor».
- **Láminas 03**: hilo en «La clase de hoy», la caja negra con cuatro tarjetas (nombres a códigos 99,79 %, coordenadas 99,65 %, 421 ambiguos, 6 003 sin subcircuito); «✘ Corregir a mano, caso por caso» en lugar de «Lo que hacía el script 3.2»; notas sin scripts en R ni clave de Google del curso anterior.
- **Módulo 04**: hilo «¿cómo le entrego esto al jefe?», «Cómo leer», código comentado (§0, §1, §3, §4, §5), tabla «a mano frente a `gb.guardar_vista`», título de ejemplo «Mi tablero de incidentes». Láminas sin «el autor» ni «curso anterior».
- **Módulo 05**: hilo «¿y si el jefe le pregunta directamente al tablero?», «Cómo leer» (conecta con las celdas de agente de los módulos anteriores), código comentado. Láminas sin «insumo» ni «el autor».
- **Nombre del curso**: «GeoIA con Python» → «Geoanalítica aumentada con IA» en cuadernos y láminas 05 a 09.
- Soluciones 03 y 04 ejecutadas completas; la 05 se ejecutó con el modelo de ensayo (sin gastar la clave) y se sube sin salidas, como antes.

## 2026-12-08 · Módulos 02 a 09 · Tres niveles de resumen

- **Por qué**: menos código a la vista y, antes de cada celda, qué hace y qué logra.
- **Nivel 1** (acción corta): una frase de qué queremos, el código mínimo y el resultado; si el dato ya se mostró, se remite a la sección donde se vio.
- **Nivel 2** (varios problemas): lista numerada «problema → cómo se resuelve» y cada línea del código marcada `# 1`, `# 2`…
- **Nivel 3** (problema y solución largos): el problema y la estrategia en pasos; el código queda **plegado** («🔧 Por dentro: …», `source_hidden`) y comentado por secciones (`# ── 1. … ──`).
- **«🔎 Ver la función»** después de cada función principal del curso; `ver_codigo(funcion)` se define en la celda de librerías y muestra su código con colores.
- **Celda de librerías**: lista «Qué hace la celda de abajo» y comentarios por bloque. «Cómo leer» de cada portada explica los resúmenes, las celdas plegadas y «Ver la función».
- **Manos a la obra**: las funciones de dibujo largas (mapas con selector, líneas, radios, divisores…) quedan plegadas antes del ejercicio.
- **Agentes (05 a 09)**: el equipo con guion del modelo de ensayo queda plegado; se ve una lista de cuatro puntos (quién pregunta, a quién se la pasa, qué herramienta usa, qué devuelve) y la llamada a `ga.preguntar`.
- **Bucles explicados**: 07 §6.2 (Moran por categoría), 08 §6 (tres modelos en la malla) y 09 §6 (cuatro redes de grafos) pasan de comprensiones a bucles numerados.
- Soluciones 02, 03 y 04 ejecutadas completas; 05 a 09 se ejecutaron con el modelo de ensayo (sin gastar la clave) y se suben sin salidas, como antes.

## 2026-12-08 · Módulos 02, 07 y 08 · Sin menciones a R

- **Por qué**: el curso no se presenta como corrección de un material anterior en R.
- **07**: §9 «Lo que corregimos del script de R» → **«Errores frecuentes con la autocorrelación»** (tabla error frecuente / lo correcto, sin paquetes de R); §3.2 «Un error frecuente es aplicar Moran a conteos». Láminas: tabla «Error frecuente / Lo correcto», cabecera y mapa de la clase; fuente de los incidentes «simulados para el curso».
- **08**: §12 → **«Errores frecuentes con el kriging»** (pepita, ordinario frente a universal, `dist` en *meuse*, modelo ajustado frente a reportado, validación cruzada, EPSG); sin `rworldxtra`, `sp` ni `+init`. Láminas y notas sin «el script de R»; bibliografía: datos *meuse* (Pebesma).
- **02**: el archivo de delitos se nombra como `.RData` (su formato), sin «de R»; nota de la lámina de los tres pisos sin la equivalencia con R.

## 2026-12-08 · Módulos 01 y 02 · La transición de los tipos de datos

- **Por qué**: la última lámina del 01 y la de los tipos del 02 usaban criterios distintos sin puente: el 01 cerraba con tres preguntas y una tabla que mezclaba en sus filas «dónde ocurre» (plano, red) con «cómo me llegó» (resumen por zona); el 02 decía que el 01 había cerrado con *una* pregunta y presentaba un tercer criterio («¿qué varía por azar?») como título, en otro orden.
- **Lámina 21 del 01**: pregunta 1 = columnas (objeto discreto / campo continuo), pregunta 2 = filas (eventos sueltos / mediciones / resumen por zona), pregunta 3 = el espacio (plano o red), que no crea un tipo. Las tres casillas ✔ llevan su número: ① patrón de puntos, ② geoestadístico, ③ datos de área. Cierra anunciando «una ficha por tipo» en el 02.
- **Lámina 5 del 02 (nueva), la ficha**: funde las preguntas fila por fila (P1 y P2 vienen del 01; «qué varía por azar» es lo nuevo y la clave; la pregunta que responde; dónde se ve en el curso). Al pie, la pregunta 3 y que la geometría no decide el tipo. Es la definición del curso.
- **Lámina 6 del 02**: las tarjetas con imágenes en el mismo orden ①②③ y con el nombre «Datos de área» (antes «De áreas»). Quiz, glosario, «La clase de hoy» y anexo con el mismo orden y números. La presentación pasa a 24 láminas; separadores y mapa de la clase renumerados.
- **Cuaderno 02 §1**: la tabla de capas usa la ficha (lámina 5) y los números ①②③.
- `comun/estilos.css`: `.n-tipo`, `.tipos-lado`, `.puente-01`, `.ficha-tipos`, `.frase-pie`, `td.vacia`.

## 2026-12-08 · Módulos 02 y 03 · El porqué de cada tabla de relaciones, pertenencia e intersección

- **Por qué**: en clase, la tabla de §4.1 del 02 salía con True/False sin explicar por qué, sin distancia y sin decir con qué función se hace cada pregunta; lo mismo con las tablas de pertenencia frente a ubicación y de intersección.
- **02 §4.1**: las coordenadas de cada figura y punto; interior, borde y exterior; tabla «pregunta → es verdad cuando → función» (`intersects`, `disjoint`, `within`, `touches`, `distance`; en capas y en `sjoin`/`sjoin_nearest`); los cuatro puntos frente al triángulo **y** a la línea, con distancia; «por qué sale cada fila»; tres reglas; la línea frente al triángulo; dónde se usa cada pregunta en el curso.
- **02 §4.2**: qué dice cada columna; registro por registro, los 7 incidentes cuyo punto cae en otra parroquia; cada diferencia de `comparar_conteos` explicada como sin punto, se van y llegan.
- **02 §5.3 y §5.4**: por qué la suma por colegio supera a los únicos; tabla «preguntar, medir o fabricar» con su función; área de cada pedazo de la intersección y cuáles cortó el borde; `clip` no actualiza `longitud_m`: se vuelve a medir.
- **03**: tabla «peldaño → pregunta → función» en §5; por qué `contains` y no `within`; cómo leer los tramos de distancia; qué significa cada valor de `calidad` y cada columna del semáforo; los confiables sin subcircuito, con la distancia al más cercano (huecos de la capa); columnas de §6.1 y §6.2; §6.3 explicado; §6.4 con la distancia de cada registro a la parroquia que declara (todos a kilómetros: mal reparados o mal escritos, no errores de borde).

## 2026-12-08 · Módulo 02 y constitución v4.7.0 · Primero con poquitos, después con todos

- **Por qué**: el código de §4 y §5 era demasiado sofisticado para explicarlo en clase: se iba directo a la base completa, usaba funciones para cosas simples (`go.comparar_conteos`, `go.relaciones_espaciales`, `go.interseccion`, `go.recortar`) y explicaba con tablas y tablas de Markdown. Reemplaza las tablas de Markdown agregadas en la entrada anterior para el 02.
- **Constitución v4.7.0**: regla 24.1 (primero con 2 a 4 elementos que se vean, después con todos) y regla 24.2 (código sencillo; función solo si junta muchos pasos repetidos; el porqué en comentarios). También en `notebooks/COMO_EDITAR.md` y en las reglas del generador del 02.
- **02 §4.1**: 🔍 el punto 2 frente al triángulo, pregunta por pregunta, con un comentario por línea; 📦 los cuatro puntos frente al triángulo y la línea, con distancia, y cómo leer la tabla en comentarios.
- **02 §4.2**: 🔍 3 incidentes y 2 parroquias vecinas (Quito urbano y Calderón) en un dibujo, `within` a mano y el mismo resultado con `gpd.sjoin`; 📦 todos los incidentes, los 7 que caen en otra parroquia y el conteo por pertenencia frente a ubicación con `groupby`, sin función del curso.
- **02 §4.3**: 🔍 un hexágono y sus 8 incidentes; 📦 `contar_en` visible y comentado (el `sjoin` de §4.2 más un conteo).
- **02 §5.1**: 🔍 un incidente y la distancia a todas las UPC; 📦 `gpd.sjoin_nearest`.
- **02 §5.3**: 🔍 dos colegios vecinos (por qué la suma por colegio supera a los únicos); 📦 `go.contar_cerca_de`.
- **02 §5.4**: 🔍 el círculo de la Unidad Educativa Leibnitz cortado por el borde (dibujo) y una vía recortada (386 → 100 m; `longitud_m` no se actualiza); 📦 `gpd.overlay` y `gpd.clip` directos.

## 2026-12-08 · Módulos 02 a 09 · Repaso con las reglas: el mapa paso a paso, primero con poquitos y cada tabla explicada

- **Por qué**: la presentación del 02 usaba el coroplético sin definirlo y ninguna sección armaba un mapa con lo mínimo necesario; además, había que pasar las reglas 24.1 y 24.2 (primero con poquitos, código sencillo y el porqué en comentarios) y la de explicar cada tabla de resultado a todos los módulos desde el 02.
- **Láminas 02**: nueva lámina 16 «Cómo se arma un mapa» (lo mínimo: geometría, EPSG:4326 y `.plot()`/`.explore()`; la cadena tabla → capa → dibujar → personalizar) y nueva lámina 17 «Refresco: el coroplético» (definición, ejemplo de cuatro zonas y sus dos cuidados) antes de los hexágonos. Pasa a 26 láminas; separadores, chips, mapa de la clase y glosario renumerados. `comun/estilos.css`: `.cadena.cuatro`, `.receta-req`, `.refresco-coro`.
- **Cuaderno 02 §4.3**: `plt.show()` en los pasos 3 y 4 (sin el texto `<Axes>`); el paso 6 explica por qué casi todo sale pálido (Quito urbano con 29 447 incidentes frente a 1 359 de Calderón: un conteo con color continuo).
- **03 §5 y §6**: 🔍 cuatro cajeros reales que se quedan en peldaños distintos (1, 3, 4 y 5), y 📦 `gpd.sjoin` para todos; las distancias de §5.3 y §6.4 con shapely fila por fila; sin `go.comparar_conteos`. Láminas: chips corregidos y los cuatro cajeros en la lámina del semáforo.
- **04**: comentarios en las tablas de la caché, de los indicadores del Resumen, del clic simulado y de las vistas guardadas; §4.2 sin tabla de Markdown (los tres cuidados de las funciones van en comentarios).
- **05**: §1.1 🔍 una herramienta (`calcular_tasa`: nombre, descripción, parámetros y sus 29 delitos válidos) y 📦 las 11 del especialista «datos y mapas» (antes mostraba las 25 del curso). Corregido: el agente único recibe todas las herramientas del curso, no 11, y el registro ya trae los especialistas de 06 a 09. Comentarios en las tablas de llamadas, del equipo, de especialistas, de la bitácora (sin clave, 100 y 20 tokens por llamada y cuatro llamadas por pregunta) y del chat. El ✏️ de §3 sin clave ya responde con la provincia elegida (antes decía Pichincha).
- **06 a 09, cuadernos**: 🔍 antes de cada 📦. 06: la ruta a mano con networkx, la isócrona a mano de 5 minutos (62 esquinas) y una UPC con tres sectores. 07: la tasa de Cumbayá, tres parroquias con su producto de z (el I a mano: 0,16), sus grupos LISA y HDBSCAN con diez puntos inventados. 08: el par Izobamba–Iñaquito, la EPN, tres estaciones de la validación cruzada y el rezago de Izobamba. 09: un pliegue de cada tipo, Tababela con SHAP y Tababela con sus vecinas (`touches`). Comentarios comprobados con el cuaderno ejecutado.
- **08**: la columna `error` de la validación lleva signo (predicho − medido); nueva celda con el error de usar el promedio del país (617 mm), que la lámina 10 ya citaba.
- **Láminas 06 a 09**: una frase al pie que enlaza cada 🔍 del cuaderno. 06: la lámina de isócronas usa el mismo origen que el cuaderno (Hospital Eugenio Espejo; antes, la Plaza Grande con otras áreas). 07: «una cola» sin mención al script anterior. 09: la caja de Tababela con lo que dice el cuaderno (242,1 = 69,7 + 172,4; la suben las vecinas y la densidad, la baja ser urbana).

## 2026-12-08 · Módulo 02 · Comentarios en todo el código y los hexágonos paso a paso

- **Por qué**: en clase había celdas sin un solo comentario (los dos coropléticos lado a lado, entre otras), `malla_hexagonos` aparecía sin explicar sus argumentos ni sus partes y no se entendía para qué se dibujaba un hexágono con sus incidentes ni cómo se arma la malla.
- **Comentarios**: 29 celdas del 02 con comentarios línea a línea, también las plegadas.
- **§4.3 paso 8**: el mapa de parroquias con capas que se prenden y apagan: el coroplético, los incidentes que caen en otra parroquia, los lugares de referencia y las calles de OpenStreetMap, con `folium.LayerControl`.
- **§4.4 Hexágonos, reescrito**: para qué sirve una malla y por qué hexágonos; 🔍 paso 1, un hexágono de 500 m a mano (seis ángulos, los vértices (500, 0), (250, 433)… dibujados y numerados); 🔍 paso 2, un panal de 3 × 3 (cada columna se corre 1,5 lados y las impares bajan medio alto); 📦 paso 3, `malla_hexagonos` visible con docstring, sus dos argumentos (`zona` y `lado_m`), lo que devuelve y sus cinco partes comentadas. Después, la malla de Quito urbano (656 hexágonos de 0,65 km²), 🔍 un solo hexágono con sus 8 incidentes (`contains`, `within` al revés, y `union_all`) y 📦 `contar_en` para todos.
- La referencia al §6.4 del 03 dice que es para casa.

## 2026-12-08 · Módulo 03 · La clase en 2 horas

- **Por qué**: el módulo 03 tiene que caber en 2 horas para dejar el resto de la jornada al tablero del 04.
- **En clase**: §0, §1, §2, §4.1–§4.2, §5 y la comprobación del §8. **🏠 Para casa**: §3 (direcciones con IA), §4.3 (Google con su clave), §6 (la caja negra del módulo 02) y el taller (§7). Nada de lo que se ve en clase depende de lo de casa: la muestra de direcciones del mapa de §4.2 se define ahí mismo.
- **Cuaderno**: una nota al inicio con el recorrido de la clase; los títulos de §3, §4.3 y §6 llevan 🏠 y una nota de que son opcionales; comentarios en todas las celdas que no tenían; se quitaron cifras que no se podían comprobar.
- **Láminas**: de 23 a 20; fuera la lámina de IA, la de la caja negra y su separador. «La clase de hoy» cambia la tarjeta 4 por «🏠 Para casa»; separadores, Google (🏠 §4.3), cierre y mapa de la clase al día y renumerados.
- **Corregido**: el ✏️ de §6 («la caja negra en su parroquia») salía vacío porque pedía `"IÑAQUITO"`, que no es una parroquia de la base (Quito urbano viene como `QUITO`). Ahora parte de La Libertad (Santa Elena: 1 010 incidentes y 12 divisores; ninguno con divisor 1) y sugiere Daule, Azogues o Tena; las de Quito casi no sirven porque sus coordenadas llegaron bien.

## 2026-12-09 · Módulo 02 · Respuestas a las dudas del autor y las celdas que borró

- **Por qué**: al repasar el cuaderno, el autor no entendía por qué el punto 3 está «dentro» de la línea, para qué el seno y el coseno del hexágono (lo confundía con grados de latitud y con un mapa de calor), cómo encajan las columnas del panal, para qué `union_all()`, qué son `location` y `zoom_start`, cómo leer la tabla del buffer (creía que 300 grados eran 0,28 km) y para qué sirven los mapas de radios. Además borró la §5.4 (intersección y recorte) y el bloque del agente, y agregó dos `.head()`.
- **§4.1**: nueva celda 🔍 con tres puntos frente a la línea (en el medio, en la punta y casi encima): el borde de una línea son solo sus dos puntas; con datos reales se usa un buffer alrededor de la calle.
- **§4.3**: `parroquias_quito.head()` (paso 7) y `conteo_parroquias.head()` (paso 8), comentadas columna por columna; el paso 8 explica qué es un mapa de fondo y agrega seis más al selector (OpenStreetMap, HOT, CARTO Voyager, CARTO dark matter, OpenTopoMap y satélite de Esri; todos gratis y sin clave).
- **§4.4**: paso 1 aclara que no hay latitud ni incidentes (ángulos de giro en un papel en metros) y dibuja el camino al vértice 2 (250 m a la derecha + 433 m arriba); de dónde sale √3 × lado. Paso 2 con tres intentos de pegar dos hexágonos (`translate`: huecos, encimados, encaja) y el panal hecho con copias movidas; `malla_hexagonos` también copia y mueve el hexágono base. Comentario de por qué `union_all()`.
- **§4.5**: el mapa de grupos usa círculos rojos (`MarkerCluster` + `CircleMarker`) en lugar del marcador azul; qué son `location` y `zoom_start` (1 = el mundo … 18 = una cuadra).
- **§5.2**: el buffer en grados frente al de metros con un solo punto, ancho y área impresos; la tabla de `medir_area` explicada (metros = el radio en metros; 0,28 km² = 28 ha).
- **§5.3 ✏️ radios**: cómo leer las tres manchas y para qué sirven; el mapa trae los lugares y un selector por distancia.
- **§5.4 (antes §5.5)**: para qué sirve el mapa de las UPC, 🔍 una sola UPC con su círculo y los incidentes dentro y fuera, cómo usar el selector paso a paso y el cuidado de la línea recta; código comentado línea a línea.
- **Fuera**: §5.4 intersección y recorte, y el bloque del agente de §5.5 (los borró el autor). Mapa de funciones, tabla del hilo y láminas (la clase de hoy, separador del §5, notas de las láminas 15, 20 y de los tipos de mapa) al día.

## 2026-12-09 · Módulo 03 · Los problemas primero, uno por uno, y todo el código comentado

- **Por qué**: el autor no entendía para qué servían algunas celdas del §1. Por ejemplo, la de `unificar_instituciones` devolvía un reporte que nadie usaba, la tabla de reemplazos se nombraba pero no se mostraba y la revisión de provincia y ciudad salía sin explicación. Pidió además el estado de cada variable apenas se carga la base, y que cada línea del cuaderno tenga su comentario, para aprender rápido.
- **§1.1**: `crudo.info()` con un comentario para cada parte de la ficha (filas, columnas, datos no vacíos, tipo; «NO DEFINIDO» cuenta como dato).
- **§1.2**: arranca con la lista de los cinco problemas encontrados (coordenadas como texto sucio, institución escrita de dos formas, ciudad fuera de su provincia, nombres de cajero repetidos, mes como texto). Cada uno va con 🔍 poquitos y luego 📦 todos:
  - coordenadas: tres latitudes reales, paso a paso en una tabla; `convertir_coordenada_clase` más corta, con los mismos resultados que la oficial;
  - instituciones: CACEZCH/CACECH, la tabla `gt.REEMPLAZOS_INSTITUCION` a la vista y `replace` (de 100 a 99 instituciones);
  - provincia y ciudad: La Concordia en el Excel frente a la capa del INEC, y luego `consistencia` y `revisar_provincia_ciudad`, con cada valor explicado;
  - repetidos: los 15 cajeros «Tulcán» de enero, y después las dos claves y los meses por cajero;
  - mes: de texto a fecha.
- **§1.3**: un registro de La Concordia con cada columna cruda al lado de la corregida.
- **§3.1**: antes de las 30 direcciones simuladas se arma una a mano: la respuesta correcta campo por campo y la misma dirección desordenada.
- **Comentarios**: todas las líneas de código del cuaderno llevan su comentario, incluidas las de §0, de las celdas plegadas (Google, `comparar_tres_herramientas`, ✏️) y de la comprobación del §8.

## 2026-12-09 · Módulo 02 · Hexágonos con dos movimientos, grupos y calor explicados, fondos sin clave

- **Por qué**: el autor no entendía para qué se calcula el alto (866 m), de dónde sale «1,5 lados» ni cómo se apilan los hexágonos. Creía que `representative_point` era el centroide y que el `for` de `MarkerCluster` contaba los puntos. El mapa de grupos no se veía y el de calor «se rompía» al acercarse.
- **§4.4**: tabla con los dos únicos movimientos de una copia: **A · apilar** (866 m hacia arriba, un alto) y **B · columna de al lado** (750 m a la derecha y 433 m arriba). Cada uno con 🔍 y una celda que imprime los vértices que coinciden:
  - en A, los vértices 5 y 6 de la copia caen sobre el 3 y el 2;
  - en B, el 4 y el 5 caen sobre el 2 y el 1;
  - 750 = 500 (volver al centro) + 250 (del centro al vértice 2).
- **§4.4, zona urbana**: comentario de que `representative_point` no es el centroide; es un punto que siempre cae dentro del polígono.
- **§4.5, grupos**: para qué sirve (3 823 incidentes en Iñaquito). El `for` solo mete los puntos en la capa; quien cuenta es el navegador al hacer zoom (junta lo que queda a menos de 80 píxeles), con los colores del número.
- **§4.5, calor**: comentario de por qué se deshace al acercarse (`radius` en píxeles, no en metros) y qué usar para mirar un barrio.
- **Fondos**: CARTO (`CartoDB positron`, Voyager, dark matter) ahora pide clave y tapa el mapa con «API KEY REQUIRED»; por eso el mapa de grupos parecía no salir. Se reemplazan por Esri gris claro (`Esri.WorldGrayCanvas`), Esri calles y Esri gris oscuro, todos sin clave.
- **Lámina de los hexágonos**: las notas nombran los dos movimientos.

## 2026-12-10 · Módulo 03 · Las cinco preguntas atadas a cada problema, embeddings y Google en clase

- **Por qué**: al autor, las dimensiones de calidad le parecían sueltas del §1.2. Además pidió:
  - anunciar `gt.cargar_cajeros()` desde el inicio, como la función que automatiza la limpieza, sin abrirla;
  - un caso sencillo de Nominatim frente a Google, con pocas consultas;
  - un caso sencillo de embeddings con la API, para ver si superan al coseno;
  - siempre un ejercicio sencillo antes de lo complejo.
- **§1**: un adelanto de `gt.cargar_cajeros()` al empezar y un aviso donde se usa por primera vez (problema 3).
- **§1.2**: arranca con la tabla de las cinco dimensiones y un 🔍 con una tabla de juguete de 6 cajeros: cada dimensión es una línea de código que marca True o False.
  - Cada problema lleva su dimensión en el título y hay una tabla problema → dimensión.
  - El ejemplo de coordenadas suma una latitud con coma decimal (la probó el autor).
- **§1.4**: cada fila del diagnóstico dice de qué problema sale.
- **§2.6 (nueva) · Embeddings**, con la clave `GEMINI_API_KEY`:
  - primero, embeddings de juguete de 2 números y el coseno a mano;
  - después, el límite de contar palabras;
  - luego, un pedido a la API de Gemini (`gemini-embedding-001`) con `requests`;
  - al final, 4 pares comparados. Contando palabras, la misma esquina escrita distinto saca 0,33, menos que dos esquinas distintas (0,41).
  - Sin clave, las celdas avisan y siguen. `.env.ejemplo` suma la variable.
- **§4.3 · Nominatim y Google cara a cara, en clase**:
  - 🔍 una esquina paso a paso, con `geopy.distance`;
  - 📦 cinco esquinas con metros y segundos, y el mapa con las tres capas;
  - en la prueba, Google quedó a 2–11 m y Nominatim, solo por la calle, de unos 200 m a 6 km.
  - Se usan 6 consultas de Google y no se guardan.
- **Láminas**: Google pasa de «en casa» a la clase; la lámina del coseno apunta al §2.6 y menciona el límite; el glosario suma «Embedding».

## 2026-12-11 · Módulo 04 · Sin cuaderno: el tablero en seis capas `.py`

- **Por qué**: el autor no ve cómo enseñar algo tan dinámico como Streamlit dentro de un cuaderno. Pidió archivos `.py` que se abran con `streamlit run` y vayan armando el tablero capa por capa, con la IA al final («para reducir el tiempo de desarrollo, pero sabiendo qué hago»).
- **Nuevo `notebooks/04_tablero/`**. Cada capa es el tablero completo con una pieza más, marcada `# ← nuevo`, con todas sus líneas comentadas y un bloque ✏️ en MAYÚSCULAS:
  - `capa_1_bases.py`: título, textos, definiciones y el botón de la regla de oro;
  - `capa_2_filtros.py`: provincia → cantón, indicadores y la caché;
  - `capa_3_mapa.py`: mapa con clic, pestañas y tabla;
  - `capa_4_graficos.py`: barras, descarga en CSV, ranking y vistas guardadas en SQLite;
  - `capa_5_personalizar.py`: colores, encabezado, tarjetas y los cajeros del 03 con su semáforo;
  - `capa_6_ia.py`: un resumen para el jefe escrito por Claude y el pedido con el que se hizo.
- **También en la carpeta**: `revisar.py` (la lista de chequeo desde la terminal) y `LEEME.md` (comandos, funciones de Streamlit y de `geoia` por capa, ejercicios y taller).
- **Comprobado**: las seis capas corren sin errores con AppTest y la capa 6 pasa los seis puntos de la lista de chequeo. El botón de IA no se probó, para no gastar la clave.
- **Fuera**: `04_tableros.ipynb`, `04_tableros_soluciones.ipynb` y `scripts/construir_cuaderno_04.py` (quedan en el historial de Git). README, `COMO_EDITAR.md` y `comparar_cuaderno.py` al día.
- **Láminas**: cada lámina dice qué capa abrir; los separadores pasan a «Ahora, a la terminal», con el comando de cada capa. La lámina 9 lista las seis capas con sus funciones de Streamlit y el mapa de la clase usa capas.
- **Pendiente**:
  - `app/ejemplos/LEEME.md` todavía menciona el cuaderno 04 (`app/` no se toca sin permiso);
  - `specs/004-…` también lo menciona.

## 2026-12-11 · Módulo 03 · Embeddings gratis con Hugging Face y el pedido a Claude paso a paso

- **Por qué**: el autor no quiere pagar embeddings a otros proveedores («deberíamos bajarnos cosas de Hugging Face») y encontró muy generales las partes del modelo de IA y de los embeddings.
- **§2.6 · Embeddings con un modelo gratuito de Hugging Face**, sin Gemini:
  - el modelo es `paraphrase-multilingual-mpnet-base-v2` (1,1 GB, 768 números, Apache 2.0) y corre en la computadora, sin clave y sin que los datos salgan de ella;
  - una ficha del modelo: para qué se entrenó, idiomas, tamaño, licencia y dónde corre;
  - 🔍 el juguete de 2 números, una dirección con sus tokens (NNUU se parte en NN + UU), y luego palabra contra palabra: AV = AVENIDA 0,68, DIEZ = 10 0,81 y NNUU = NACIONES UNIDAS solo 0,48;
  - 📦 ocho pares con tres métodos: contando palabras, embeddings de la dirección entera y embeddings calle por calle, con la regla `dos_calles`;
  - el resultado, honesto: con la dirección entera los embeddings fallan, porque miden de qué habla el texto y no qué esquina es (0,93 para dos esquinas distintas). Calle por calle sí ganan: con un límite de 0,70 separan 7 de los 8 pares, y falla NNUU, que se arregla con una regla;
  - un ✏️ nuevo: «¿el modelo reconoce su esquina?».
- **§3.3 · El pedido a Claude, paso a paso, antes de la función**:
  - una tabla compara el modelo de embeddings con Claude: dónde corre, qué devuelve, costo y adónde van los datos;
  - los pasos 1 y 2 muestran la instrucción y el formulario (JSON Schema);
  - el paso 3 hace el envío con la librería `anthropic` (`output_config`) y muestra los tokens que usó; solo corre con clave;
  - el paso 4 hace la revisión en Python con una respuesta «demasiado servicial» simulada, que sale para revisión, y no necesita clave;
  - después, la tabla de lo que agrega `gt.estandarizar_direccion_ia`.
- **Instalación**:
  - `sentence-transformers==6.3.0` entra en `requirements.txt`, con sus dependencias fijadas en `restricciones.txt`;
  - `INSTALACION.md` suma el paso 5: bajar el modelo en casa;
  - `GEMINI_API_KEY` sale de `.env.ejemplo`.
- **Láminas**: la nota de la lámina del coseno resume el resultado nuevo.

## 2026-12-11 · Módulo 04 · La capa 6 es el tablero aumentado con IA; láminas sobre IA y el buen prompt

- **Por qué**: el botón de la capa 6 fallaba con `AttributeError: 'ThinkingBlock' object has no attribute 'text'`. Además, el autor no veía «nada extraordinario» en ella. Pidió un tablero que superara todo lo hecho a mano, un prompt preparado y láminas sobre el buen prompt, los tipos de IA, Claude Code y sus beneficios.
- **El error**: el modelo de `MODELO_ESPECIALISTA` piensa antes de responder, así que la primera parte de la respuesta es el razonamiento y no el texto. Ahora se junta solo la parte de texto, con `max_tokens=2000` y `effort: low`. Se comprobó con una respuesta simulada, sin gastar la clave.
- **Nuevo `prompt_capa_6.md`**: el pedido a Claude Code con siete partes (rol, contexto, objetivo, requisitos, restricciones, formato y verificación). Cada parte dice por qué está.
- **`capa_6_ia.py` reescrita** como el resultado de ese prompt:
  - filtros nuevos: tipo de delito y rango de meses;
  - cinco tarjetas que comparan: con el mes anterior, con el país del mismo delito, el puesto, la hora pico y los cajeros en verde;
  - un mapa 3D con pydeck: una cuadrícula contada con pandas, 6 clases con `pd.qcut` y `ColumnLayer` sobre el fondo oscuro de CARTO, más los cajeros con su semáforo;
  - pestañas ¿Dónde?, ¿Cuándo? (mes a mes y día × hora), ¿Qué? (delitos y parroquias con barras en la tabla) y ¿Frente al país? (la provincia resaltada y la línea del promedio);
  - frases automáticas que leen los gráficos;
  - resumen para el jefe y chat «Pregúntele a los datos». Claude solo recibe una ficha con las cifras, que se puede ver y descargar.
- **Comprobado**:
  - pasa los 6 puntos de `revisar.py`;
  - AppTest con Pichincha, Quito, robo a motos, marzo a junio, Guayas y Galápagos, también en 2D, sin errores;
  - capturas reales de las cinco pestañas.
  - El chat y el resumen no se probaron contra Claude, para no gastar la clave.
- **Láminas**: la lámina 14 pasa a ser cinco:
  - 14, cinco formas de usar IA;
  - 15, Claude Code: dónde está y qué gana;
  - 16, el buen prompt en siete partes;
  - 17, de la capa 5 a la capa 6, con la captura;
  - 18, el ciclo especificar → generar → revisar → ajustar, con la gráfica de día × hora.
  - Además, la numeración, el mapa de la clase y el glosario (prompt, API · token, pydeck) quedan al día.

## 2026-12-11 · Módulo 04 · Rediseño: seis pasos bloque por bloque, base de datos útil, IA adentro y la nube

- **Por qué**: el autor encontró el módulo «muy básico, muy seco, poco educativo». Pidió archivos muy comentados que se descomentan bloque por bloque en clase, un catálogo de elementos, datos conectados, mapas que filtran, personalización fuerte, IA dentro del tablero y un tablero hecho con un prompt que cuente una historia.
- **Reemplaza** a las seis capas de las dos entradas anteriores. `capa_1..6*.py` y `prompt_capa_6.md` se borran; nunca estuvieron en Git.
- **Nuevo `notebooks/04_tablero/`**. Cada paso trae bloques `BLOQUE N` con 🗣️ qué explicar, 👀 qué mirar y ✏️ qué probar, y cada bloque corre aunque los siguientes sigan comentados:
  - `paso_1_elementos.py`: el catálogo, desordenado a propósito, en 15 bloques. Incluye texto y colores, mensajes, botones, selectores, píldoras, sliders de intervalo, tablas editables, métricas con tendencia, gráficos, columnas, pestañas, popover, barra lateral, estado, CSS, descargas, `st.dialog` y `st.fragment`;
  - `paso_2_datos.py`: los datos conectados:
    - provincia → cantón → parroquia en la barra lateral, y delitos, meses y franja arriba;
    - la tabla, las barras y los indicadores se filtran entre sí;
    - descargas en CSV, Excel y PNG;
    - SQLite con vistas guardadas y una bitácora de uso;
  - `paso_3_mapas.py`: el mapa filtra:
    - capas de zonas, puntos, hexágonos y calor;
    - clic en una zona o en un lugar (cajeros, colegios, UPC, hospitales) con un círculo de N metros de `go.zona_de_influencia`;
    - un panel de números, barras y tablas al lado;
  - `paso_4_personalizar.py`: tres trajes (Institucional, Noche y Periódico) con CSS, portada HTML, tarjetas, Altair con el mismo traje, una tabla con colores, hexágonos y `config.toml`;
  - `paso_5_ia.py`: la ficha, la conexión, la personalidad, el informe con streaming, el chat, la tabla `ia` de la base y las **secuencias de análisis** (filtrar → cajeros → delitos → contar → historia), que se guardan y se repiten en otra provincia. Sin clave, el texto sale simulado;
  - `paso_6_tablero_ia.py`: «Colegios seguros · Quito urbano», hecho con `prompt_paso_6.md`. Es una historia en siete capítulos: delitos cerca de colegios, distancia a la UPC y comercios de OSM. En clase solo se muestra.
- **Reglas de orden**: provincias, cantones, parroquias y colegios en orden alfabético; tipos de delito del más frecuente al menos frecuente.
- **Datos nuevos**: `datos/publicos/OSM/comercios.gpkg`, con 408 supermercados, centros comerciales y mercados de Quito urbano © OpenStreetMap (ODbL). Lo genera `scripts/descargar_comercios.py` (solo el autor) y está anotado en `fuente.md`.
- **También**: `prompt_nube.md` (publicar solo la app en Cloud Run, sin la base ni el `.env`) y `LEEME.md` reescrito.
- **Comprobado**:
  - los pasos 1 a 5 corren bloque por bloque con AppTest;
  - los seis pasan `revisar.py` (6 de 6);
  - se probaron interacciones simuladas (clic en el mapa, vistas, secuencias y trajes) y se tomaron capturas de todos los pasos;
  - la IA se probó sin clave (texto simulado).
- **Láminas**: 17 más 3 anexos:
  - se quedan el proyecto, el bosquejo, las tres memorias (la base de datos ahora guarda vistas, bitácora, preguntas a la IA y secuencias), la caché, los seis pasos y la DPA con las dos reglas de orden;
  - entran cuatro formas de filtrar, indicadores y gráficos, los tres trajes, la IA dentro del tablero, el prompt con Claude Code, el buen prompt, la nube con su prompt y la arquitectura en la nube;
  - salen los separadores, «de la capa 5 a la 6» y «el ciclo».
- **Pendiente**: en las capas del INEC, «RUMIÑAHUI» se lee como «Rumiðahui». Está en `geoia`, que no se tocó.

## 2026-12-12 · Módulo 04 · La nube es Azure; mapas que filtran en los pasos 3 y 5

- **Por qué**: el autor tiene cuenta de Azure, no de Google Cloud. Pidió además que el mapa sirva para seleccionar: tocar o dibujar una zona y que todo lo de al lado se recalcule. El paso 5 se salía de la geoanalítica porque no tenía mapas.
- **La nube**: `prompt_nube.md`, `LEEME.md` y las láminas 15 y 16 pasan de Cloud Run a **Azure Container Apps** (`az containerapp up`, secretos con `secretref:` o Key Vault, borrar todo con `az group delete`).
- **Paso 3**, dos bloques nuevos con el mapa a la izquierda y el panel a la derecha:
  - **dibujar una zona** (rectángulo, polígono o círculo) con `folium` + `plugins.Draw` + `st_folium`. Muestra los incidentes de adentro, las horas, los delitos, la población (Censo 2022, Quito urbano) y los lugares;
  - **hexágonos que se tocan**: al hacer clic en un hexágono se prenden sus incidentes.
- **Paso 3, comercios**: entran como lugar de interés.
- **Paso 5**: el mapa de la zona. Al tocar un cantón o una parroquia, la ficha, las métricas, las horas y los delitos pasan a ser de ella.
- **Comprobado**: AppTest de todos los bloques, la lista de chequeo con 6 de 6 y capturas con dibujo real del mouse.

## 2026-12-12 · Módulo 05 · Rehecho: del modelo de lenguaje al tablero con agente

- **Por qué**: el autor pidió una hora y media para enseñar agentes con LangChain y LangGraph, en este orden:
  - teoría de LLM en láminas;
  - LangChain;
  - extracción;
  - ReAct con herramientas;
  - grafos con JSON;
  - memoria e hilos.
  Luego, una hora con un tablero de Streamlit **ya construido**, con este recorrido:
  - mapa central;
  - inventario de bases;
  - selectores;
  - chat con selectores;
  - chat puro;
  - una demostración de siete preguntas encadenadas.
- **Cuaderno** (`scripts/construir_cuaderno_05.py`, que reemplaza al anterior):
  - §0 entorno;
  - §1 el modelo con LangChain: mensajes, tokens, parámetros, streaming, plantillas, de una frase a un JSON con `pydantic` y el abrebocas de documentos;
  - §2 de funciones de tablas a herramientas y el ciclo ReAct a mano;
  - §3 `create_agent` con una herramienta que dibuja y con las del tablero;
  - §4 un grafo de LangGraph (entender → revisar → calcular o aclarar → redactar);
  - §5 memoria e hilos con `InMemorySaver` y `SqliteSaver`;
  - §6 cuidados (límite de pasos, los datos no son órdenes, costo);
  - §7 del cuaderno al tablero.
  Sin clave, cada celda usa el modelo de ensayo.
- **Tablero nuevo** en `notebooks/05_agente/`:
  - `motor.py` (back): datos, cálculos, dibujos, **8 herramientas** que devuelven texto y receta, y el agente con memoria SQLite;
  - `pintar.py` (front);
  - tres páginas: panel con selectores, chat con selectores y chat puro;
  - `LEEME.md`.
- **Láminas**: 19 más 3 anexos:
  - qué es un LLM;
  - tokens;
  - embeddings;
  - atención;
  - entrenamiento y límites;
  - parámetros;
  - JSON;
  - abrebocas de documentos;
  - herramientas;
  - ReAct;
  - grafo;
  - memoria;
  - cuidados;
  - front y back;
  - los tres pasos;
  - la demostración.
- **Comprobado**:
  - los dos cuadernos corren sin clave y quedaron firmados;
  - las tres páginas y la demostración completa pasan AppTest sin clave, también al reabrir una conversación;
  - hay capturas del panel, del chat y de los mapas.
  - **No se probó contra Claude**, para no gastar la clave.
- **Pendiente**:
  - el filtro por circuitos;
  - plotly no está instalado, así que los gráficos dinámicos usan Altair;
  - en Esmeraldas, algunos mapas por mes muestran 3 clases porque hay muchos ceros.

## 2026-12-12 · Módulo 04 · Tres pasos: catálogo, un tablero sencillo y el prompt que cuenta una historia

- **Qué cambió**:
  - `paso_2_datos.py` pasa a ser «Mi primer tablero», de unas 90 líneas de código: filtros
    provincia → cantón → delito, tres cifras, dos gráficos, una tabla, un mapa con
    `go.mapa_de_puntos`, `go.mapa_de_grupos` y `go.mapa_de_calor` vía `st_folium`, la memoria de la
    sesión (`st.session_state`), una pregunta a Claude en menos de diez líneas y la descarga CSV;
  - se borran los pasos 3 (mapa pydeck que filtra), 4 (diez cambios de CSS) y 5 (IA con
    bitácora); sus versiones completas siguen en `extras/`;
  - `paso_6_tablero_ia.py` y `prompt_paso_6.md` pasan a `paso_3_tablero_ia.py` y
    `prompt_paso_3.md`; el prompt pide una historia por capítulos con al menos seis funciones de
    `geoia` de tres módulos, una tabla de funciones usadas y una sola pieza explicada;
  - el paso 1 suma un tercer mapa (folium + `st_folium`) y numera sus bloques del 0 al 12;
  - láminas: 10 más 3 anexos, con una lámina propia de `st.session_state`.
- **Por qué**: el módulo era demasiado extenso y profundo para personas que nunca habían usado
  Streamlit; la clase dura unas 2 h 15.

## 2026-12-12 · Todos · Constitución v5.0.0: sencillez ante todo

- **Qué cambió**: la regla 24 se redefine (la presentación lleva el qué y el porqué; el cuaderno,
  el cómo; la complejidad vive en `geoia/`) y se agregan las reglas 24.3 a 24.6 y 25.2 (tres
  niveles de resumen, primero se ve, presupuesto de minutos con lectura del cuaderno en 15 a 30
  minutos, ejemplo que se entiende sin pensar y la ficha de cada método en la presentación). La
  plantilla del plan de spec-kit suma esas puertas y se crea `CLAUDE.md` en la raíz.
- **Por qué**: el autor pidió que todo el curso sea sencillo de programar, de leer y de explicar;
  los módulos 06 a 09 se revisan con estas reglas (06 dura 1 h y 07, 2 h).

## 2026-12-12 · Módulo 06 · Sencillez: una hora, un juguete por método y la ficha en las láminas

- **Qué cambió**:
  - **Cuaderno** (`scripts/construir_cuaderno_06.py`): §1 red de juguete de cinco esquinas (A–E)
    y después la red de Quito; §2 la ruta a mano y con la función; §3 hasta dónde se llega con
    500 m en el juguete, 5 minutos a mano y los anillos de 5, 10 y 15; §4 una UPC y tres sectores,
    toda la ciudad (77,1 %) y las zonas desatendidas; §5 el agente y el tablero; §6 taller. Las
    tres formas de isócrona, Google y los scripts para otra ciudad pasan a «Para ir más lejos».
    Se quitaron AppTest, subprocess y la tabla de cobertura por minutos. Lectura: unos 18 minutos.
  - **Láminas**: tres fichas nuevas (Dijkstra, isócrona, población cubierta) con su dibujo de
    juguete: qué es y de dónde viene, cómo funciona, para qué y cuándo, qué datos, limitaciones
    y cómo se lee. Se quitó «Sus propios insumos»; chips, separadores y mapa de la clase al día.
  - `presentaciones/comun/estilos.css`: componente `.ficha-metodo`, para usar en todos los módulos.
- **Por qué**: constitución v5.0.0 (reglas 24.5, 24.6 y 25.2); el 06 dura 1 h.

## 2026-12-12 · Módulo 07 · Sencillez: siete zonas a mano y cinco fichas en las láminas

- **Qué cambió**:
  - **Cuaderno** (`scripts/construir_cuaderno_07.py`), con la secuencia del blog del autor
    (RPubs 875560): §1 patrones y escala; §2 torre/alfil/reina, **siete zonas A–G** con su matriz
    de pesos entera (unos y ceros, y por filas) y después las parroquias; §3 **Moran a mano** con
    las siete zonas (z, vecinas, producto; I = 0,41, igual que `esda`) y después las 1 021
    parroquias, tasa frente a conteo y el diagrama; §4 **LISA de las siete zonas** (C y G
    Alto-Alto, E Alto-Bajo) y después las parroquias, falsos descubrimientos y Getis-Ord; §5
    HDBSCAN; §6 ECU 911 en tres celdas; §7 agente y tablero; §8 taller; «Para ir más lejos».
    Salen AppTest, el modelo de ensayo del agente, los cronómetros, los errores frecuentes (están
    en las láminas) y dos ✏️ (otro criterio; categoría real). Lectura: unos 30 minutos.
  - **Láminas**: cinco fichas con dibujo propio (autocorrelación, matriz de pesos, I de Moran con
    el diagrama de las siete zonas, LISA y Getis-Ord, HDBSCAN): qué es y de dónde viene, cómo
    funciona, para qué y cuándo, qué datos, limitaciones y cómo se lee. Las láminas de resultados
    de las parroquias y del ECU 911 se mantienen; chips, separadores, mapa de la clase y
    bibliografía (Tobler 1970, Cliff y Ord 1973, Ester y otros 1996, RPubs 875560) al día.
- **Por qué**: constitución v5.0.0; el 07 dura 2 h con todas las definiciones en la presentación.

## 2026-12-12 · Módulos 04 y 05 · El código de los tableros, paso a paso y con cada parámetro explicado

- **Qué cambió**: los pasos del 04 (`paso_1_elementos.py`, `paso_2_datos.py`, `paso_3_tablero_ia.py`)
  y del 05 (`paso_1_panel.py`, `paso_2_chat_selectores.py`, `paso_3_chat.py`, `pintar.py`) se
  reescribieron con el mismo formato:
  - 🗂️ encima de cada tabla que se carga: sus columnas y dos filas de verdad (incidentes,
    provincias, cantones, inventario, lugares, historial del agente);
  - 🔧 cada función con un parámetro por línea y, al lado, para qué sirve (`index`, `format_func`,
    `key`, `on_change`, `width`…);
  - sin líneas comprimidas: los `x if … else …`, los `or` de respaldo, los `**comun`, el `setdefault`
    y las asignaciones dobles pasan a `if` y a pasos de una operación cada uno;
  - el paso 2 del 05 filtra los cantones por código, como el paso 1 (no por nombre).
  - paso 2 del 04: el autor quitó el bloque 5 («Mis vistas guardadas»); la pregunta a Claude
    (ahora bloque 5) usa LangChain (`ChatPromptTemplate` | `ChatAnthropic`), como el módulo 05,
    en lugar de la librería `anthropic`; las tablas de delitos y de cantones se arman con
    `pd.DataFrame({nombres, números})` en vez de `rename_axis` + `reset_index`. LEEME y láminas al día.
  - paso 2 del 04, el botón de Claude respondía vacío: Haiku 5.5 piensa por defecto y gastaba los
    400 tokens pensando (`stop_reason = max_tokens`, 0 de texto). Ahora va con
    `thinking={"type": "disabled"}`, y se ve trabajar: `st.status` con los pasos, la respuesta
    escrita en vivo con `.stream` + `st.write_stream` y un `st.toast` al terminar.
- **Por qué**: el autor no recordaba para qué servía cada parámetro y las líneas resumidas eran
  difíciles de seguir. El límite de líneas significa quitar lo inútil, nunca comprimir.
- **Comprobado**: los pasos del 04 pasan `revisar.py` (6/6) y los siete archivos corren en AppTest
  sin errores, sin clave (`ANTHROPIC_API_KEY=""`), en todos los análisis y en dos preguntas de la
  demostración.

## 2026-12-12 · Módulo 05 · Rehecho: del chiste al grafo de cinco nodos

- **Qué cambió**:
  - **Cuaderno** (`scripts/construir_cuaderno_05.py`, unos 105 min): §0 crear el modelo y desarmar la
    respuesta («cuéntame un chiste», sus partes, `invoke`/`batch`, la respuesta vacía por `thinking`);
    §1 roles, system prompt de cuatro renglones y plantillas; §2 preguntarle a los datos (resumen,
    que escriba el código, que analice); §3 que no invente (la misma pregunta sin y con datos);
    §4 herramientas; **§5 LangGraph** (estado, calculadora, flecha que decide, nodos a la vez, Claude
    como nodo, cinco nodos sobre Quito, pensar ⇄ actuar); §6 memoria e hilos.
  - Sin modelo de ensayo: el cuaderno habla con Claude (la clave en `.env`; cuesta menos de un centavo).
    Se quitan el streaming, la extracción de JSON y el abrebocas de documentos.
  - **Tablero**: `notebooks/05_agente/paso_1_agente.py` (seis partes ① a ⑥, unas 50 líneas de lógica)
    y `prompt_paso_2.md` para que la IA construya el agente grande. El agente anterior (motor y tres
    páginas) pasa a `notebooks/05_agente/extras/`.
  - **Láminas**: una ficha por idea (modelo, costos, riesgos y barandas, la respuesta, roles, system
    prompt, plantillas, datos, herramienta, LangGraph, mezclar lógicas, cinco nodos, pensar ⇄ actuar,
    memoria, el tablero y el prompt).
- **Por qué**: el cuaderno anterior empezaba muy arriba y no explicaba lo básico (qué devuelve el
  modelo, los roles, el system prompt). LangGraph pasa a ser el centro porque junta todo lo demás.
- **Hallazgos usados en clase**: sin datos, Claude dijo «alrededor de 33 UPC» en Quito (OpenStreetMap
  tiene 195); con `max_tokens=60` y el pensamiento encendido, responde vacío; con ejemplos en el
  docstring, creyó que solo había esas cuatro provincias.
- **Comprobado**: los dos cuadernos se ejecutan sin errores (con clave) y están firmados;
  `paso_1_agente.py` corre en AppTest con y sin clave y recuerda la provincia entre preguntas; las
  tres páginas de `extras/` siguen corriendo; ninguna lámina se desborda.

## 2026-12-13 · Módulo 06 · Mapas reales en las láminas

- **Qué cambió**: tres láminas del 06 dejan el dibujo esquemático y muestran el mapa de
  OpenStreetMap: el círculo de 15 minutos frente a lo alcanzable a pie desde la Plaza Grande
  (apertura), la ruta a pie hasta La Carolina frente a la línea recta (§2) y las 15 zonas urbanas
  con más gente sin UPC a 15 minutos (§4.3). Las genera `presentaciones/figuras_06.py` con las
  funciones de `geoia.accesibilidad`; el fondo se descarga una vez y queda en la imagen.
- **Por qué**: el esquema no se entendía; sobre el mapa de Quito se ve la quebrada, la avenida y
  los bordes de la ciudad.
- **Comprobado**: ninguna lámina se desborda. El área dispersa (zona 999) no se pinta: son laderas
  casi vacías que taparían el mapa; sigue en la tabla.

## 2026-12-13 · Módulo 06 · Cuaderno rehecho paso a paso y láminas aclaradas

- **Qué cambió**:
  - **Cuaderno**: una idea por celda. Cada función se explica la primera vez, con cada argumento.
    Antes de cada función del curso, el mismo cálculo a mano:
    - la red como dos tablas (esquinas y tramos) y los kilómetros contados a mano antes de
      `resumen_red`;
    - la ruta en cuatro pasos (esquina más cercana, camino, tramos, línea recta y cociente);
    - la isócrona en cinco pasos, con su círculo;
    - la población por sector;
    - una UPC con tres sectores;
    - varias UPC a la vez en la red de juguete (`multi_source_dijkstra_path_length`);
    - las zonas con 0 % contadas a mano.
  - El agente pasa a «Para ir más lejos» y el taller queda como §5 (en casa).
  - **Láminas**:
    - lámina nueva con las tres fuentes de datos;
    - mapas reales del grafo, las tres formas de la isócrona, un sector y los tres pasos de la
      cobertura;
    - fichas más cortas, con Dijkstra y Galton como datos curiosos;
    - el cociente, calculado a la vista;
    - 373 personas por sector en promedio, en lugar de «unas 400».
- **Por qué**: el cuaderno metía de 5 a 7 pasos por celda y escondía los datos detrás de
  funciones; las láminas tenían esquemas que no se entendían y cifras sin origen.
- **Comprobado**: los dos cuadernos se ejecutan sin errores y están firmados. Las cifras coinciden
  con las láminas (7 574 m, 1,14, 77,1 %, 407 424 personas, 32 zonas con 98 032 personas). El
  taller da ✔ y ninguna lámina se desborda.

## 2026-12-13 · Módulo 07 · Cuaderno rehecho paso a paso, más métodos para puntos y el caso de los cajeros

- **Qué cambió**:
  - **Cuaderno**: mismo estilo que el 06 rehecho. Una idea por celda, cada función explicada la
    primera vez y cada método primero a mano, con un ejemplo pequeño (🔍), antes de la función del
    curso (📦):
    - tres mallas y la escala (densidad por sector y por zona);
    - torre, alfil y reina en una malla de 3 × 3; la matriz de pesos entera de siete zonas;
    - la tasa de Cumbayá calculada a mano;
    - el I de Moran a mano (0,41) y el barajado a mano, 999 veces (p ≈ 0,02), antes de `esda`;
    - los cuadrantes de LISA y el Gi* de las siete zonas antes de las parroquias.
  - **Métodos nuevos para puntos** (§5): el vecino más cercano (índice R de Clark y Evans) y
    DBSCAN, además de HDBSCAN. Primero con diez puntos; después, el **caso real de los cajeros de
    Quito**: 1 488 cajeros, R = 0,16 (muy agrupados); DBSCAN a 300 m da 53 grupos y HDBSCAN,
    51 grupos (Centro Histórico, El Condado, Quitumbe, Mall El Jardín, Villaflora).
  - El variograma pasa al módulo 08 (geoestadística). El agente pasa a «Para ir más lejos»; el
    taller queda como §7 (en casa).
  - Los mapas de las parroquias se dibujan con los bordes simplificados (de 80 MB a unos 2 MB por
    mapa).
  - **Láminas**:
    - fichas nuevas de vecino más cercano y de DBSCAN y HDBSCAN;
    - dos láminas con mapas reales de los cajeros sobre OpenStreetMap
      (`presentaciones/figuras_07.py`): los grupos de HDBSCAN y DBSCAN a 200, 300 y 500 m;
    - chips, «La clase de hoy», mapa de la clase y glosario alineados con el cuaderno nuevo;
    - presupuesto de 2 h 30.
- **Por qué**: el cuaderno estaba demasiado comprimido. Además, el autor pidió más metodologías y
  un caso real para jugar con los grupos de puntos.
- **Comprobado**:
  - los dos cuadernos se ejecutan sin errores, están firmados y pesan 15 MB cada uno;
  - el taller da ✔ en las soluciones;
  - las cifras de las láminas coinciden con las del cuaderno;
  - ninguna lámina se desborda.

## 2026-12-14 · Módulo 06 · De dónde sale la red y de dónde sale el 75

- **Qué cambió** (cuaderno, §1.2 y §3.2): celda comentada que muestra en tres líneas cómo se descargan
  las calles con osmnx y qué hace `cargar_red`; el 75 se calcula a la vista (4 500 m ÷ 60 minutos).
- **Por qué**: el autor no encontró explicado el origen de la red ni el de los 75 metros por minuto.

## 2026-12-14 · Módulo 03 · De §2.6 en adelante, mucho más corto, y lámina de embeddings

- **Qué cambió**:
  - **Cuaderno**: §0 a §2.5 quedan como se dieron en clase. Lo demás se rehízo:
    - embeddings (§2.6): qué es Hugging Face, qué modelo se usa y su enlace; seis frases fáciles y
      después tres direcciones;
    - Claude (§3) en cuatro líneas;
    - geocodificación (§4) con cinco cajeros de la propia base: qué es GeoPy, cada argumento explicado,
      un `for` con un segundo de espera en lugar de `RateLimiter`, y un marcador de quién ganó y por
      cuántos metros;
    - semáforo (§5) en cuatro celdas;
    - el taller pasa a §6.
  - **Se quitó**: los peldaños del semáforo uno por uno, el catálogo local, la comparación de reglas
    con IA, la caja negra del módulo 02 y la comprobación final.
  - **Láminas**: lámina nueva de embeddings después de la similitud del coseno; geocodificar pasa de
    tres herramientas a dos, con su librería (GeoPy). Lámina nueva de Hugging Face. Se quitó
    «¿Dónde iba el punto decimal?».
- **Por qué**: el autor lo encontró incomprensible y demasiado pesado para la clase.
- **Comprobado**: los dos cuadernos se ejecutan y el taller da ✔. La celda de Claude se dejó sin
  ejecutar, para no gastar la clave.

## 2026-12-14 · Módulo 04 · El prompt, protagonista de la presentación

- **Qué cambió**: las láminas 7 (memoria de la sesión) y 8 (mapa e IA) se unen en «Esto es lo que
  vamos a construir», con la imagen del tablero y sus secciones. El prompt pasa de una lámina a seis:
  su estructura, cuatro láminas con las indicaciones a la izquierda y extractos literales a la
  derecha, y un ejemplo de respuestas con su resultado.
- **Por qué**: es la parte más valiosa del módulo y tenía muy poco espacio.

## 2026-12-16 · Módulo 07 · Cuaderno abierto y presentación gráfica

- **Qué cambió en el cuaderno** (`scripts/construir_cuaderno_07.py` y los dos `.ipynb`):
  - `libpysal` y `esda` se usan abiertas y con cada parámetro comentado, antes de las funciones `ge`;
  - se juega con los vecinos: el mapa de ajedrez con torre, alfil y reina (I = −1, +1 y −0,08), Quito por zona censal y Pichincha con seis matrices;
  - las siete zonas inventadas A–G se cambian por siete parroquias reales con su densidad (Censo 2022);
  - LISA y Getis-Ord se calculan primero con toda Pichincha y después con el país;
  - de dónde salen los datos del INEC y del ECU 911, en celdas comentadas;
  - el índice R se compara con puntos lanzados al azar; DBSCAN se hace a mano, ronda por ronda.
  - cada mapa del país (§4.2 y §4.5) lleva su lectura: provincias de las Alto-Alto y LISA frente a Getis-Ord.
- **Qué cambió en la presentación** (de 27 a 40 láminas, con menos texto y las figuras calculadas en `presentaciones/figuras_07.py`): qué datos tengo y qué método uso; vecinos y matriz de pesos dibujados; cuándo normalizar; la cuenta de Moran; Moran, LISA y Getis-Ord sobre el mismo mapa; el índice R; cómo crece un grupo en DBSCAN; las variables del ECU 911; los nuevos nodos del agente.
- **Por qué**: el autor pidió explicar con gráficos, como en sus RPubs, y mostrar cómo se usa cada función, como en los módulos 04, 05 y 06.
- **Sin cambios**: `geoia/`, `app/`, `tests/` y las preguntas del taller.

## 2026-12-17 · Módulo 07 · Cada número, a la vista

- **Qué cambió en la presentación** (de 40 a 47 láminas):
  - normalizar: para qué sirve, con tres parroquias y el promedio de las siete como referencia;
  - el I de Moran en tres pasos: yo, mis vecinas (del mapa al punto del diagrama) y la tabla completa con sus sumas (160, 0, 852 y 1 501);
  - barajar: qué es, para qué y en qué se diferencia de un bootstrap, con tres mapas barajados;
  - LISA y Getis-Ord, cada uno con su lámina, antes de compararlos en Guangopolo; los mapas de Pichincha y del país empiezan por el dato;
  - el índice R: de dónde salen los 8,3 m (medio lado del lote) y una regla para leerlo, de 0 a 2,15.
- **Corrección**: en los falsos descubrimientos se decía que por suerte saldrían unas 50 parroquias de color. Barajando el mapa salen unas 100 (de 91 a 115); con FDR, ninguna.
- **Qué cambió en el cuaderno**: las mismas cuentas en §2.4, §3.1, §3.2, §4.3, §4.4 y §5.3.
- **Por qué**: el autor no podía seguir de dónde salía cada número.
- **Tiempo**: láminas 75 min, cuaderno 65 y colchón 10. La §5.7 y la §6 del cuaderno quedan para la casa.
- **Sin cambios**: `geoia/`, `app/` y `tests/`.
