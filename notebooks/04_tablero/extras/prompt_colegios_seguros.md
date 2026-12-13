# El prompt original de «Colegios seguros · Quito urbano» (sin preguntas: todo decidido de antemano)

Este es el pedido con el que **Claude Code** construyó `paso_3_tablero_ia.py`. Claude Code es el
asistente de programación de Anthropic que trabaja dentro de la carpeta del curso: lee los archivos,
escribe el código, lo ejecuta y lo corrige.

Se pega completo en Claude Code, abierto en la carpeta del curso (en VS Code o en la terminal con
`claude`). Está escrito con las **siete partes de un buen prompt**; cada parte dice por qué está.

---

## 1 · Rol: quién tiene que ser

> Actúa como desarrollador de tableros geoespaciales en Python con Streamlit y como periodista de
> datos: el tablero tiene que **contar una historia**, no solo mostrar gráficos. El público es la
> Secretaría de Seguridad de Quito: decide, no programa.

*Por qué:* el rol fija el nivel (profesional) y el tono (historia para quien decide).

## 2 · Contexto: qué ya existe

> Estoy en el curso «Geoanalítica aumentada con IA». En `notebooks/04_tablero/` están los pasos 1 y 2
> hechos a mano (elementos, datos conectados, mapas que filtran, personalización e IA). Los datos y los
> cálculos están en el paquete `geoia`:
> - `go.cargar_incidentes()`: 140 479 incidentes **simulados** de 2014 (fecha, hora, delito, códigos
>   DPA y punto). Quito urbano es la parroquia `"170150"`.
> - `go.cargar_osm("colegios" | "upc" | "hospitales")`: lugares de OpenStreetMap de Quito urbano.
> - `datos/publicos/OSM/comercios.gpkg`: supermercados, mercados y centros comerciales (se lee con
>   `gi.leer_capa`).
> - `go.mas_cercano(puntos, lugares, columna_nombre)`: el lugar más cercano y la distancia en metros.
> - `go.zona_de_influencia(punto, metros)`: el círculo de N metros.

*Por qué:* sin contexto, la IA inventa sus funciones y mide mal. Con él, reutiliza lo probado.

## 3 · Objetivo: qué quiero lograr

> Crea `paso_3_tablero_ia.py`: «¿Qué tan seguros son los alrededores de los colegios de Quito?».
> Una sola página que se lea de arriba abajo como un reportaje, en **siete capítulos**: la ciudad,
> a la puerta del colegio, qué tan lejos está la UPC, los imanes (comercios), un colegio, la lista
> de prioridad y la IA lo cuenta. Un jefe debe entender el titular en 10 segundos y salir con una
> lista de colegios para actuar.

*Por qué:* un objetivo medible («10 segundos», «una lista para actuar») permite revisar si se cumplió.

## 4 · Requisitos: qué tiene que tener

> 1. **Portada** con un titular que sea un hallazgo («X de cada 100 incidentes ocurren a menos de
>    N m de un colegio») y cuatro cifras grandes.
> 2. **Controles arriba**, discretos: radio (100 a 500 m), delitos (ordenados por frecuencia) y
>    horario (todo el día, horario escolar, fuera de clases).
> 3. **Cap. 1** · mapa 3D con hexágonos de incidentes, colegios, UPC y comercios; al tocar un colegio,
>    el capítulo 5 muestra ese colegio.
> 4. **Cap. 2** · la mezcla de delitos y el reloj (por hora) cerca de colegios frente al resto, con la
>    banda del horario escolar.
> 5. **Cap. 3** · cada colegio como un punto: incidentes cerca vs. metros a la UPC, con el cuadrante de
>    prioridad resaltado, y cuántos colegios hay por tramo de distancia.
> 6. **Cap. 4** · ¿los colegios con un comercio cerca tienen más incidentes? ¿Qué tipo de comercio
>    atrae más?
> 7. **Cap. 5** · la ficha de un colegio (lista alfabética o clic en el mapa): incidentes, delitos,
>    horas, UPC y comercio más cercanos, y un mini mapa con el círculo del radio.
> 8. **Cap. 6** · la lista de prioridad con barras dentro de la tabla y descarga en CSV.
> 9. **Cap. 7** · nota para la Secretaría con **streaming** y un chat; todo se guarda en la tabla `ia`
>    de `datos/generados/tablero_04.sqlite`.
> 10. Un hallazgo escrito debajo de cada capítulo, con las cifras del momento.
> 11. Traje propio: fondo noche, letra editorial (Fraunces e Inter), capítulos numerados, sin el menú
>     de Streamlit.

## 5 · Restricciones: qué NO puede hacer

> - Leer los datos solo con funciones de `geoia` y dentro de `@st.cache_data`.
> - Las distancias las calcula `geoia` en metros (`go.mas_cercano`, `go.zona_de_influencia`); nada de
>   `to_crs`, `.distance` ni `.buffer` en la página. Cada incidente cuenta para su colegio más
>   cercano, así no se cuenta dos veces.
> - Los códigos DPA son texto («170150», nunca 170150).
> - Listas de lugares en orden alfabético; los delitos, por frecuencia.
> - Ninguna clave en el código (sale del `.env`); sin clave, la IA escribe un texto **simulado** y lo
>   dice. Claude recibe solo una ficha con las cifras del tablero.
> - Si falta la capa de comercios, el capítulo 4 avisa y el resto funciona.
> - Decir en el pie que los incidentes son simulados y que los lugares vienen de OpenStreetMap.

*Por qué:* las restricciones son las reglas del curso; son lo primero que la IA rompe si no se le dicen.

## 6 · Formato: cómo lo quiero escrito

> Un solo archivo, con un comentario de encabezado por capítulo y comentarios en español sencillo.
> Funciones pequeñas para lo que se repite (capítulo, hallazgo, traje de los gráficos).

## 7 · Verificación: cómo sé que está bien

> Ejecuta `python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_3_tablero_ia.py` y
> corrige hasta que los seis puntos salgan ✔. Ábrelo con `streamlit run`, cambia el radio a 500 m y
> el horario a «Horario escolar», y revisa que todos los capítulos cambien sin errores.

*Por qué:* la IA se revisa a sí misma con la lista de chequeo del curso antes de entregar.

---

## Después del prompt: lo que hace usted

1. **Leer** lo que escribió: con los pasos 1 y 2, cada pieza ya le resulta conocida.
2. **Abrirlo** (`streamlit run notebooks/04_tablero/paso_3_tablero_ia.py`) y jugar con los controles.
3. **Pedir cambios** en lenguaje natural: «agrega los hospitales al capítulo 4», «el titular en verde
   cuando baje del 50 %».
4. **Dudar de los hallazgos**: los incidentes son simulados y OpenStreetMap no tiene todos los
   colegios. El tablero muestra un método, no una conclusión sobre Quito.
