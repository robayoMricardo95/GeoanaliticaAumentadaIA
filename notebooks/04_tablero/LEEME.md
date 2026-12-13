# Módulo 04 · Tableros en Streamlit · Manual de uso

Esta carpeta tiene **tres pasos**: el catálogo de piezas (paso 1), un tablero sencillo hecho a mano
(paso 2) y un tablero grande que arma la IA con un prompt (paso 3). Cada uno es un archivo `.py`
que se abre en el navegador. Aquí está cómo abrirlos, qué se ve en cada uno, qué funciones se aprenden y cómo conectar la IA.

## 1. Lo mínimo que hay que saber

| Palabra | Qué es |
|---|---|
| **Tablero** | Una página web con filtros, números, gráficos y mapas que se usa sin programar |
| **Streamlit** | La librería de Python que convierte un archivo `.py` en esa página |
| **La regla de oro** | Con cada clic, Streamlit vuelve a ejecutar el archivo **de arriba abajo** |
| **Caché** (`@st.cache_data`) | Guarda lo que tarda (leer datos) para no repetirlo en cada clic |
| **Estado** (`st.session_state`) | Lo que el tablero recuerda de usted mientras la pestaña está abierta |

## 2. Cómo abrir un tablero

1. Abra la carpeta del curso en VS Code y una terminal (menú **Terminal → New Terminal**).
2. Escriba el comando del paso que quiere abrir, por ejemplo:

   ```
   .venv\Scripts\streamlit.exe run notebooks/04_tablero/paso_1_elementos.py
   ```

3. Se abre una pestaña del navegador con el tablero (dirección `http://localhost:8501`).
4. Para que la página se actualice sola cada vez que guarda el archivo: en la página, menú
   **⋮ → Settings → Run on save**.
5. Para cerrar: en la terminal, **Ctrl + C**. Después abra el siguiente paso cambiando el nombre del
   archivo.

## 3. Cómo están escritos los archivos

Cada archivo está dividido en **bloques**. Cada bloque es una parte visible de la página y su
encabezado trae:

- 📖 **qué es cada cosa**: las funciones que se usan ahí, en una línea cada una;
- 👀 **qué mirar** en la página;
- ✏️ **algo para probar**: un valor que puede cambiar.

Al lado de cada función va un comentario con lo que hace y sus parámetros principales, por ejemplo:

```python
# st.metric(etiqueta, valor, delta, delta_color, border, chart_data, chart_type)
```

**Las piezas de más están en `extras/`.** Son versiones completas y ya probadas: mapas que filtran
con un clic, hexágonos y círculos de N metros (`mapas_avanzados.py`), tres estilos completos
(`tres_trajes.py`), la IA con chat y bitácora (`ia_completa.py`) y más filtros y descargas
(`datos_completos.py`). No se explican en clase: en el paso 3 se le pide a la IA que las use.

## 4. Los tres pasos

### Paso 1 · `paso_1_elementos.py` · El catálogo
**Qué verá:** una página con todos los elementos de Streamlit, uno por bloque, con datos de juguete.

**Qué aprende:**
- textos y colores;
- mensajes;
- botones;
- selectores (`selectbox`, `multiselect`, `radio`, `pills`, `segmented_control`);
- deslizadores e intervalos (`slider`, `select_slider`);
- tablas (`dataframe`, `data_editor`);
- indicadores (`metric`);
- gráficos rápidos;
- tres mapas rápidos: el de una línea (`st.map`), el de capas con nombres al pasar el mouse (`st.pydeck_chart`) y el de los cuadernos con OpenStreetMap (`folium` + `st_folium`);
- columnas (`columns`) y la barra lateral;
- descargas;
- ventanas emergentes (`st.dialog`), pedazos que se actualizan solos (`st.fragment`) y la memoria de la sesión (`session_state`).

**Para qué sirve:** tener a mano todas las piezas antes de armar un tablero de verdad.

### Paso 2 · `paso_2_datos.py` · Mi primer tablero

**Qué verá:** los incidentes del módulo 02 en una página sencilla, explicada bloque por bloque:
- a la izquierda, los filtros: provincia → cantón → delito;
- tres cifras, dos gráficos y una tabla por cantón (o por parroquia);
- un mapa con las funciones del módulo 02: puntos (una muestra), grupos o calor, sobre OpenStreetMap;
- un botón que le pregunta a Claude qué dicen las cifras;
- un botón para bajar las filas filtradas en CSV.

**Qué aprende:**
- `@st.cache_data`: leer los datos una sola vez;
- filtros que dependen del anterior;
- `st.metric`, `st.bar_chart`, `st.line_chart` y `st.dataframe` con barras;
- `st_folium` con `go.mapa_de_puntos`, `go.mapa_de_grupos` y `go.mapa_de_calor`;
- una pregunta a Claude con LangChain: plantilla → modelo (lo mismo del módulo 05);
- `download_button`.

**Para qué sirve:** tener las nociones básicas para **leer** lo que arma la IA en el paso 3.

### Paso 3 · Un tablero hecho por la IA

**Cómo se hace:** se pega `prompt_paso_3.md` en Claude Code. Antes de programar, Claude le hace
**al menos cinco preguntas** (el problema, las preguntas del análisis, la zona, los mapas y el
estilo). Con sus respuestas construye `paso_3_mi_tablero.py`: una historia por capítulos que usa
las funciones de `geoia` de los módulos 01, 02 y 03 y las piezas de `extras/`.

**Cómo se lee:** el tablero va a ser grande. No hace falta entenderlo todo: Claude deja al inicio
una tabla con las funciones del curso que usó y le explica **una** pieza en cinco líneas. Con eso
se lee una parte y se piden cambios en lenguaje natural.

**El ejemplo:** `paso_3_tablero_ia.py`, «Colegios seguros · Quito urbano», es lo que salió con un
juego de respuestas (están al final del prompt).

## 5. Conectar la IA (pasos 2 y 3)

**Qué es una API:** la puerta para usar a Claude desde un programa. Cada pedido se cobra por
**tokens** (trozos de palabra): los que se mandan y los que Claude escribe. Una pregunta cuesta
fracciones de centavo.

**Cómo conectarse:**

1. Cree una cuenta en la consola de Anthropic (`console.anthropic.com`).
2. Ponga saldo y entre a **API Keys → Create Key**.
3. Copie la clave: empieza con `sk-ant-` y **solo se muestra una vez**.
4. En la carpeta del curso, copie `.env.ejemplo`, péguelo y renómbrelo como `.env`.
5. Complete en `.env` estas dos líneas:

   ```
   ANTHROPIC_API_KEY=sk-ant-...su clave...
   MODELO_ESPECIALISTA=claude-haiku-5-5
   ```

6. Vuelva a abrir el tablero y toque **✍️ ¿Qué dicen estas cifras?**

**Cómo lo usa el paso 2** (bloque 5, con LangChain, igual que en el módulo 05):

```python
load_dotenv(geoia.RAIZ / ".env")           # pasa la clave al sistema; nunca se escribe en el código

plantilla = ChatPromptTemplate.from_messages([
    ("system", "Explicas cifras de seguridad a un alcalde, en tres frases simples y sin tecnicismos."),
    ("human", "¿Qué dicen estas cifras? {ficha}"),      # {ficha}: el hueco que se llena al preguntar
])
modelo = ChatAnthropic(
    model=os.environ["MODELO_ESPECIALISTA"],             # qué modelo responde
    max_tokens=400,                                      # el largo máximo de la respuesta
    thinking={"type": "disabled"},                       # que responda directo (si «piensa», gasta los 400 pensando)
)
cadena = plantilla | modelo                              # plantilla → modelo
respuesta = cadena.invoke({"ficha": ficha})              # llena el hueco y pregunta
st.markdown(respuesta.text)
```

| Pieza | Qué hace |
|---|---|
| `ChatPromptTemplate` | La pregunta con un hueco, `{ficha}`: las cifras de la pantalla, nunca los datos completos |
| `ChatAnthropic` | Claude dentro de LangChain: `model` dice cuál responde y `max_tokens`, el largo máximo |
| `plantilla \| modelo` | La cadena: la plantilla arma la pregunta y se la pasa a Claude |
| `.invoke(...)` y `.text` | Llena el hueco, pregunta y saca el texto de la respuesta |

**Sin clave también funciona:** la página muestra la ficha que se habría enviado y no gasta nada.

**Cuidado:** el archivo `.env` **nunca** se sube a GitHub ni se comparte. La clave no se escribe en
ningún `.py`.

## 6. Qué guarda el tablero

El paso 2 no guarda nada en disco. El ejemplo del paso 3 y `extras/ia_completa.py` sí guardan cada
pregunta a Claude en la tabla `ia` de `datos/generados/tablero_04.sqlite` (una **bitácora** para
analizar qué pregunta la gente). Ese archivo se queda en su computadora y no se sube al repositorio.

## 7. La lista de chequeo

Antes de mostrarle un tablero al jefe (sea suyo o lo haya hecho la IA), páselo por la revisión:

```
.venv\Scripts\python.exe notebooks/04_tablero/revisar.py notebooks/04_tablero/paso_2_datos.py
```

Revisa seis preguntas, y las seis deben salir en ✔:

1. ¿Lee los datos con caché?
2. ¿Usa las funciones del curso (`geoia`)?
3. ¿Trata los códigos DPA como texto?
4. ¿Deja distancias y áreas en metros dentro de `geoia`?
5. ¿Está libre de claves escritas en el código?
6. ¿Se ejecuta sin errores y los filtros en cadena funcionan?

## 8. 🧩 Taller: pídale su tablero a la IA y revíselo

1. Abra Claude Code en la carpeta del curso y pegue `prompt_paso_3.md`.
2. Responda las preguntas que le hace (son al menos cinco). Cada sección del prompt dice **qué
   pide y por qué**:
   - **0 · las preguntas**: el problema, las preguntas del análisis, la zona, los mapas y el estilo;
   - **rol**: quién es Claude;
   - **contexto**: el tablero del paso 2, las piezas de `extras/` y las funciones de `geoia` por módulo;
   - **objetivo**: una historia por capítulos, con al menos seis funciones del curso;
   - **requisitos** y **restricciones**: lo que debe tener y lo que **no** debe hacer;
   - **formato**: bloques como los del paso 2, la tabla de funciones usadas y una pieza explicada;
   - **verificación**: la lista de chequeo.
3. Ábralo con `streamlit run` y recorra la historia. Lea **una** pieza: la que le explicó Claude.
4. Pídale cambios en lenguaje natural hasta que quede como lo quiere.
5. Revíselo con `revisar.py` hasta que las seis preguntas salgan en ✔.

## Lo que necesita

- La carpeta **Data Points** en `datos/publicos/Data Points/` (ver `datos/LEEME.md`).
- Para la IA real: la clave en `.env` (sección 5).
- Para el paso 3: Claude Code (en VS Code o en la terminal con `claude`).
