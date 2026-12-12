# Módulo 04 · El tablero, paso a paso

En este módulo no hay cuaderno: un tablero es una página **dinámica** y se aprende viéndola
funcionar. Son seis archivos, uno por paso. Cada archivo está dividido en **bloques** grandes,
comentados: el encabezado de cada bloque trae las definiciones que se explican antes de mostrarlo,
qué mirar y algo para probar.

## Cómo abrir un paso

En la terminal, desde la carpeta del curso y con el entorno activado:

```
streamlit run notebooks/04_tablero/paso_1_elementos.py
```

Se abre una pestaña del navegador. En la página, menú **⋮ → Settings → Run on save**: así cada vez
que guarde el archivo (**Ctrl + S**) la página se actualiza sola. Para pasar al siguiente paso,
cierre con **Ctrl + C** en la terminal y abra el otro.

## Cómo se da la clase: bloque por bloque

1. Abra el paso en VS Code. Seleccione desde **BLOQUE 1** hasta el final y coméntelo:
   **Ctrl + K, Ctrl + C**. Queda solo el BLOQUE 0.
2. Lea las definiciones del bloque siguiente (están en su encabezado, después de 🗣️).
3. Seleccione ese bloque y descoméntelo: **Ctrl + K, Ctrl + U**. Guarde.
4. Muestre lo que apareció (👀) y haga el ✏️ «Pruebe» si lo hay. Vuelva al punto 2.

Cada bloque funciona aunque los siguientes estén comentados (se probó cada archivo cortado después
de cada bloque).

## Los seis pasos

| Paso | Archivo | Qué enseña | Lo nuevo de Streamlit |
|---|---|---|---|
| 1 | `paso_1_elementos.py` | **El catálogo**, a propósito desordenado: 15 bloques, uno por familia de elementos, con datos de juguete | textos y colores, mensajes, botones, `selectbox`, `multiselect`, `radio`, `pills`, `segmented_control`, `slider` de intervalo, `select_slider`, `dataframe` con `column_config`, `data_editor`, `metric` con tendencia, gráficos rápidos, `st.map`, `columns`, `tabs`, `expander`, `popover`, barra lateral, `status`, `progress`, `session_state`, CSS, `download_button`, `st.dialog`, `st.fragment` |
| 2 | `paso_2_datos.py` | **Los datos conectados**: filtros en cadena a la izquierda (provincia → cantón → parroquia), filtros arriba (delito, meses, franja), la **tabla que filtra** todo con un clic, indicadores, **gráficos que se filtran entre sí**, descargas (CSV, Excel, PNG) y la **base de datos** (vistas guardadas y bitácora de lo que hizo el usuario) | `@st.cache_data`, `dataframe(on_select=…)`, `altair_chart(on_select=…)`, `selection_point`, `on_click=`, `sqlite3` |
| 3 | `paso_3_mapas.py` | **Mapas que filtran**: cuatro capas (zonas, puntos, hexágonos 3D, calor), clic en una parroquia o en un lugar (cajero, colegio, UPC, comercio) con un círculo de N metros, una zona **dibujada con el mouse** (rectángulo, polígono o círculo) y **hexágonos que se tocan**; en todos, el mapa a la izquierda y a la derecha los incidentes de adentro, la hora, los delitos, la población (Censo 2022, Quito urbano) y los lugares | `pydeck` (`GeoJsonLayer`, `ScatterplotLayer`, `HexagonLayer`, `HeatmapLayer`, `PolygonLayer`), `pydeck_chart(on_select=…)`, `folium` + `plugins.Draw` + `st_folium`, `go.zona_de_influencia` |
| 4 | `paso_4_personalizar.py` | **Personalizar**: el mismo tablero con tres trajes (Institucional, Noche, Periódico): sin el menú de Streamlit, letras de Google Fonts, portada, tarjetas hechas a mano, gráficos y tabla con el mismo traje | CSS, `st.html`, `configure_*` de altair, `Styler` de pandas, `.streamlit/config.toml` |
| 5 | `paso_5_ia.py` | **La IA dentro del tablero**: el mapa de la zona (al tocar una parroquia o un cantón, todo pasa a ser de ella), la ficha, la conexión con Claude, la personalidad (lector, tono, largo, esfuerzo), el informe que se escribe solo (**streaming**), el chat con memoria, la bitácora de la IA y las **secuencias de análisis** que se repiten en otra provincia | `anthropic` (`messages.stream`), `st.write_stream`, `st.chat_input`, `st.chat_message` |
| 6 | `paso_6_tablero_ia.py` | **El tablero que hizo la IA** con `prompt_paso_6.md`: «Colegios seguros · Quito urbano», una historia en siete capítulos con incidentes, colegios, UPC y comercios de OpenStreetMap. En clase solo se muestra | todo lo anterior |

## Dos reglas de orden

- **Provincias, cantones, parroquias, colegios**: siempre en **orden alfabético**.
- **Tipos de delito**: del **más frecuente** al menos frecuente.

## La base de datos del tablero

Los pasos 2, 5 y 6 escriben en `datos/generados/tablero_04.sqlite` (no se sube al repositorio):

| Tabla | Qué guarda | Paso |
|---|---|---|
| `vistas` | Un nombre y los filtros de una vista, para volver a abrirla | 2 |
| `bitacora` | Cada cambio de filtros, abrir y guardar vistas: quién, cuándo y qué | 2 |
| `ia` | Cada informe y cada pregunta a Claude, la respuesta y los tokens | 5 y 6 |
| `secuencias` | Una lista de pasos de análisis con nombre, para repetirla en otra provincia | 5 |

Es lo que un tablero comercial no le da en una base propia: saber qué consultan los usuarios, qué le
preguntan a la IA y repetir un análisis completo con un clic. Que la IA elija **sola** qué
herramienta usar (pertenencia, hexágonos, zonas de influencia) es el módulo 05.

## Los prompts

- `prompt_paso_6.md`: el pedido con el que Claude Code hizo el paso 6, con las siete partes de un
  buen prompt (rol, contexto, objetivo, requisitos, restricciones, formato y verificación).
- `prompt_nube.md`: el pedido para publicar el tablero en Azure Container Apps (solo la página; ninguna
  base de datos ni claves). En clase se muestra el tablero ya publicado.

## La lista de chequeo

Sirve para cualquier página, la haya escrito usted o la IA:

```
python notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_6_tablero_ia.py
```

Las seis preguntas deben salir en ✔ antes de mostrársela al jefe. Los pasos 2 a 6 las pasan.

## 🧩 Taller: pídale una página a la IA y revísela

1. Copie `prompt_paso_6.md` y cambie el tema: hospitales en lugar de colegios, o cajeros en lugar
   de UPC.
2. Pídale el tablero a Claude Code: qué agregar, con qué función de `geoia` y qué **no** hacer.
3. Ábralo con `streamlit run` y pruébelo.
4. Revíselo con `revisar.py`.

## Lo que necesita

- La carpeta **Data Points** en `datos/publicos/Data Points/` (ver `datos/LEEME.md`).
- Para los pasos 5 y 6, la clave de Claude en `.env` (`ANTHROPIC_API_KEY` y `MODELO_ESPECIALISTA`).
  Sin clave, el informe y el chat escriben un texto **simulado** (marcado como tal) y nada se gasta.
