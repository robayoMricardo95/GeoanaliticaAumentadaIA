# El prompt del paso 3 · Que la IA arme un tablero que cuente una historia

En el paso 2 armó a mano un tablero sencillo: filtros, cifras, gráficos, una tabla, un mapa, la
memoria de la sesión y una pregunta a Claude. Con eso ya sabe **leer** un tablero de Streamlit.
El paso 3 no se escribe a mano: se le pide a **Claude Code** que construya uno grande, que cuente
una historia sobre un problema y que use **todo lo que vimos en el curso** (las funciones de
`geoia` de los módulos 01, 02 y 03, y las piezas de `extras/`).

El resultado va a ser mucho más complejo que el paso 2, y no hace falta entenderlo todo. La idea
es otra: elegir **una** parte, entender qué función del curso usa y para qué, y seguir pidiendo
cambios con sus propias palabras.

Claude Code es el asistente de programación de Anthropic que trabaja dentro de la carpeta del
curso: lee los archivos, escribe el código, lo ejecuta y lo corrige. El prompt se pega completo en
Claude Code, abierto en la carpeta del curso (en VS Code o en la terminal con `claude`).

Cada sección dice **qué se pide** y **por qué**.

---

## 0 · Primero, las preguntas

**Aquí pido:**

> Antes de escribir código, hazme **al menos cinco preguntas**, **una por una**, y espera mi
> respuesta a cada una. En cada pregunta dame **3 o 4 opciones** concretas y dime cuál recomiendas.
> Pregunta como mínimo por:
>
> 1. **El problema y para quién**: ¿qué problema queremos entender y quién decide con el tablero?
>    (por ejemplo: la policía decide patrullajes; la alcaldía decide dónde iluminar; un banco decide
>    dónde poner cajeros; un vecino quiere saber si su barrio es seguro).
> 2. **Las preguntas del análisis**: ¿qué tres o cuatro preguntas responde, en orden? (por ejemplo:
>    ¿dónde se concentra?, ¿a qué hora?, ¿qué hay cerca?, ¿dónde actuar primero?). Cada pregunta será
>    un capítulo de la página.
> 3. **La zona y los datos**: ¿todo el país, una provincia, Quito urbano? ¿Qué se cruza con los
>    incidentes (cajeros, colegios, UPC, hospitales, comercios, población, subcircuitos)?
> 4. **Los mapas**: ¿zonas pintadas, puntos, grupos, calor, hexágonos, círculos de N metros alrededor
>    de un lugar, el lugar más cercano? ¿Fondo claro u oscuro?
> 5. **El estilo**: colores (dame paletas con sus códigos), modo claro u oscuro, encabezado tipo
>    portada o tipo informe.
>
> Si hace falta, agrega preguntas sobre la IA (para quién escribe, con qué tono). Cuando tengas
> todas las respuestas, **resúmelas en una lista** y espera mi «adelante» antes de programar.

**Por qué:** sin preguntas, la IA hace siempre el mismo tablero. Con sus respuestas sale uno
distinto, hecho para su problema y su público. Además, las opciones le muestran **qué se puede
pedir**.

## 1 · El rol

**Aquí pido:**

> Actúa como analista geoespacial y desarrollador de tableros en Python con Streamlit. El tablero
> tiene que contar una historia clara para quien decide, no solo mostrar gráficos.

**Por qué:** el rol fija el nivel y el tono: un análisis que termina en una decisión.

## 2 · El contexto: qué ya existe

**Aquí pido:**

> Estoy en el curso «Geoanalítica aumentada con IA». En `notebooks/04_tablero/`:
> - `paso_2_datos.py` es el tablero que armé a mano: filtros provincia → cantón → delito, cifras
>   con `st.metric`, gráficos rápidos, una tabla, mapas de folium del módulo 02, la memoria con
>   `st.session_state`, una pregunta a Claude y la descarga en CSV. **Úsalo como punto de partida**.
> - `extras/` tiene piezas listas y probadas: `mapas_avanzados.py` (mapas de pydeck que filtran con
>   un clic, hexágonos 3D, círculos de N metros, zona dibujada), `tres_trajes.py` (estilos
>   completos), `ia_completa.py` (informe, chat que recuerda y bitácora) y `datos_completos.py`.
> - El paquete `geoia` tiene las funciones del curso. **Úsalas para todo cálculo**:
>   - Módulo 01 (`geoia.introduccion`): `cargar_limites`, `listar_provincias`, `calcular_tasa`,
>     `tasas_por_zona`, `zonas_con_mayor_tasa`, `tabla_frecuencias`.
>   - Módulo 02 (`geoia.operaciones`): `cargar_incidentes` (incidentes **simulados** de 2014),
>     `cargar_osm`, `cargar_subcircuitos`, `cargar_poblacion_provincias`, `contar_por_zona`,
>     `tasas_por_provincia`, `mas_cercano`, `zona_de_influencia`, `contar_cerca_de`, `recortar`,
>     `mapa_coropletico`, `mapa_de_puntos`, `mapa_de_grupos`, `mapa_de_calor`.
>   - Módulo 03 (`geoia.tratamiento`): `cargar_cajeros`, `puntos_para_analisis`,
>     `asignar_subcircuito`, `resumen_semaforo`, `mapa_semaforo`.
>   - Para el tablero (`geoia.tablero`): `opciones_cantones`, `opciones_parroquias`, `indicadores`,
>     `frecuencias_seleccion`, `ranking_tasas`, `mapa_tablero`.
>   Lee la documentación de cada función antes de usarla.

**Por qué:** sin contexto, la IA inventa sus propias funciones y mide mal. Con él, **reutiliza lo
que usted ya vio en clase**, y cada parte del tablero se puede rastrear hasta un módulo del curso.

## 3 · El objetivo

**Aquí pido:**

> Crea `notebooks/04_tablero/paso_3_mi_tablero.py`: un tablero que cuente la historia del problema
> que elegí, con **un capítulo por cada pregunta del análisis**, en el orden que respondí. Cada
> capítulo tiene un título que es una pregunta, la respuesta en una frase con una cifra, y el
> gráfico, la tabla o el mapa que la demuestra. Usa **al menos seis funciones de `geoia` de al
> menos tres módulos distintos**. Quien lo abra debe entender el mensaje principal en 10 segundos.

**Por qué:** una historia por capítulos obliga a que cada gráfico responda algo. Pedir funciones de
varios módulos hace que el tablero junte lo aprendido en el curso.

## 4 · Los requisitos

**Aquí pido:**

> 1. Un encabezado que diga el **hallazgo** principal con una cifra, no solo un título.
> 2. Los filtros que hagan falta en la barra lateral (con la cadena provincia → cantón si aplica).
> 3. Los mapas que elegí, con el lugar que importa resaltado.
> 4. Un cierre con **qué hacer**: una lista de las zonas o lugares a atender primero, que se pueda
>    bajar en CSV.
> 5. La IA al final, sencilla: un botón que le pasa a Claude las cifras de la página y muestra su
>    lectura para quien decide.
> 6. El estilo que elegí, aplicado a toda la página.

**Por qué:** los requisitos fijan lo que no se negocia; las respuestas de la sección 0 deciden el resto.

## 5 · Las restricciones

**Aquí pido:**

> - Leer los datos solo con funciones de `geoia` y dentro de `@st.cache_data`.
> - Las distancias y áreas las calcula `geoia` en metros; nada de `to_crs`, `.distance` ni
>   `.buffer` en la página.
> - Los códigos DPA son texto («1701», nunca 1701).
> - Provincias, cantones, parroquias y lugares en orden alfabético; los delitos, por frecuencia.
> - Ninguna clave en el código (sale del `.env`); sin clave, la IA muestra un texto de ejemplo y lo
>   dice. Claude recibe solo las cifras del tablero.
> - Decir en el pie que los incidentes son simulados y de dónde salen los lugares.
> - No modificar `paso_1`, `paso_2`, `paso_3_tablero_ia.py`, `extras/` ni el paquete `geoia`.

**Por qué:** son las reglas del curso, y son lo primero que la IA rompe si no se le dicen.

## 6 · El formato: que se pueda leer

**Aquí pido:**

> - Un solo archivo, escrito como el paso 2: **bloques** con un encabezado (📖 qué es cada cosa,
>   👀 qué mirar) y, al lado de cada función, un comentario corto en español sencillo.
> - Al inicio del archivo, una tabla **«Funciones del curso que usa este tablero»**: cada función de
>   `geoia`, de qué módulo viene y en qué capítulo se usa.
> - Al terminar, explícame en el chat **una sola pieza** del tablero, la más interesante, en cinco
>   líneas como máximo: qué pregunta responde, qué función del curso usa, qué recibe y qué devuelve.

**Por qué:** el tablero va a ser grande y no hace falta entenderlo todo. La tabla de funciones le
dice de dónde salió cada cosa, y la explicación de una pieza le da un punto de entrada para leer
el resto.

## 7 · La verificación

**Aquí pido:**

> Ejecuta `python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_3_mi_tablero.py` y
> corrige hasta que los seis puntos salgan ✔. Después dime cómo abrirlo y qué tocar primero.

**Por qué:** la IA se revisa a sí misma con la lista de chequeo del curso antes de entregar.

---

## Después del prompt: lo que hace usted

1. **Responder** las preguntas. Si duda, acepte la recomendada: igual sale distinto.
2. **Abrirlo** (`streamlit run notebooks/04_tablero/paso_3_mi_tablero.py`) y recorrer la historia.
3. **Leer una pieza**: la que le explicó Claude. Busque en el código el nombre de la función de
   `geoia` y vea qué recibe y qué devuelve; lo demás se puede quedar sin leer.
4. **Pedir cambios** en lenguaje natural: «el mapa en calor», «la portada en verde», «agrega un
   capítulo sobre la noche».
5. **Dudar de los hallazgos**: los incidentes son simulados y OpenStreetMap no tiene todos los lugares.

## Un ejemplo de respuestas: así salió «Colegios seguros» (`paso_3_tablero_ia.py`)

| Pregunta | Respuesta |
|---|---|
| El problema y para quién | ¿Qué tan seguros son los alrededores de los colegios? Para la Secretaría de Seguridad de Quito |
| Las preguntas del análisis | ¿Dónde se concentran? ¿Qué pasa a la puerta de los colegios? ¿Qué tan lejos queda la UPC? ¿Los comercios atraen incidentes? ¿Cuáles atender primero? |
| La zona y los datos | Quito urbano; colegios, UPC y comercios de OpenStreetMap |
| Los mapas | Hexágonos 3D de incidentes con colegios, UPC y comercios encima; círculo del radio alrededor de un colegio |
| El estilo | Noche, letra editorial (Fraunces e Inter), portada con titular y capítulos numerados |

El prompt completo con el que se hizo, sin preguntas porque todo estaba decidido de antemano, está
en `extras/prompt_colegios_seguros.md`.
