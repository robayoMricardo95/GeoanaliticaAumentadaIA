# Módulos 4 y 5 — Tableros y agentes de IA para geoanalítica

Nov 28, 2026 · @Ricardo Robayo

## Alcance

Estos dos módulos son la columna vertebral del curso: el tablero (módulo 4) es donde se ve todo y el agente (módulo 5) es quien responde preguntas usando las funciones de `geoia`. Cada módulo del 6 al 10 le agrega herramientas nuevas a este mismo agente; por eso se definen antes.

| Módulo | Pregunta que responde | Qué se construye | Qué queda fuera |
| --- | --- | --- | --- |
| **4 · Tableros en Streamlit** | ¿Cómo le muestro mis análisis al jefe sin mandarle un notebook? | App de varias páginas con filtros, indicadores y mapas conectados a los filtros, hecha con ayuda de Claude Code | Publicar en la nube con usuarios y contraseñas; diseño gráfico a medida |
| **5 · Agentes de IA** | ¿Cómo pregunto en español y obtengo un mapa? | Un agente con herramientas, un equipo de agentes coordinados y un chat dentro del tablero, con trazas en LangSmith | Entrenar o ajustar modelos de lenguaje; agentes que escriben y ejecutan código libre |

### Stack decidido

| Pieza | Para qué sirve | En palabras simples |
| --- | --- | --- |
| **Streamlit** | El tablero | Convierte un archivo de Python en una página web |
| **API de Claude** (`langchain-anthropic`) | El modelo de lenguaje | El "cerebro" que entiende la pregunta y decide qué herramienta usar |
| **LangChain** | Herramientas y agentes | Define las herramientas y arma el agente con `create_agent` |
| **LangGraph** | El motor por debajo | Lleva el estado de la conversación, la memoria y los flujos a medida |
| **LangSmith** | Observar al agente | Guarda cada paso: qué preguntó, qué herramienta usó, cuánto costó |

### Reglas que aplican (constitución)

- **Regla 8:** el tablero y el agente solo usan datos simulados y capas públicas ya descargadas.
- **Regla 37:** las claves (`ANTHROPIC_API_KEY`, `LANGSMITH_API_KEY`) van en `.env`, nunca en el código ni en el repositorio.
- **Regla nueva sugerida:** el agente solo actúa a través de herramientas de `geoia`; nunca ejecuta código ni consultas que él mismo escribe.

## Módulo 4 · Tableros en Streamlit

### 4.1 Estructura de la app: páginas, secciones y filtros

#### A · Para la charla

**Streamlit** convierte un archivo de Python en una página web. Su regla de oro: **cada vez que el usuario mueve un filtro, el archivo se vuelve a ejecutar de arriba abajo**. Todo lo demás se entiende desde ahí.

Un tablero se arma con cuatro piezas:

| Pieza | Qué es | En Streamlit |
| --- | --- | --- |
| **Páginas** | Pestañas del menú lateral | `st.Page` y `st.navigation` |
| **Filtros** | Lo que el usuario elige | `st.sidebar.selectbox`, `multiselect`, `slider`, `date_input` |
| **Indicadores** | Los números grandes de arriba | `st.metric` |
| **Secciones** | Cómo se acomoda la página | `st.columns`, `st.tabs`, `st.container` |

Páginas propuestas para el tablero del curso:

1. **Resumen:** indicadores de incidentes simulados y tasa por 100.000 habitantes.
2. **Mapa:** coroplético por parroquia o subcircuito, y mapa de calor.
3. **Calidad de datos:** el semáforo del módulo 3.
4. **Asistente:** el chat con el agente (módulo 5).

> **Gancho:** "Streamlit es como el mesero que, cada vez que cambias el pedido, vuelve a cocinar todo el almuerzo. Por eso hay que enseñarle a guardar lo que ya está listo."

#### B · Para el expositor

- **Guardar lo que ya está listo:** `@st.cache_data` para leer las capas del INEC y los datos simulados una sola vez. Sin esto, cada clic vuelve a leer el GeoPackage y el tablero se arrastra. Es el error número uno de quien empieza.
- **Recordar entre ejecuciones:** `st.session_state` guarda lo que debe sobrevivir a cada recarga (filtros elegidos, historial del chat).
- **Varias páginas:** usar `st.Page` y `st.navigation` en un archivo de entrada (`app/main.py`); es la forma que recomienda la documentación actual. La carpeta `pages/` es la forma antigua.
- **Filtros en cadena:** provincia → cantón → parroquia; las opciones del segundo dependen del primero. Cruzar siempre por código DPA leído como texto.
- **Separar lógica de pantalla:** la app solo llama funciones de `geoia` (módulos 1-3); no calcula nada por su cuenta. Así el agente del módulo 5 puede usar exactamente las mismas funciones.

### 4.2 Mapas interactivos conectados a los filtros

#### A · Para la charla

El mapa es una pieza más del tablero: cuando cambio la provincia, el mapa se acerca y se vuelve a pintar. Y se puede ir al revés: hago clic en una parroquia del mapa y los indicadores muestran solo esa parroquia.

- **Del filtro al mapa:** el filtro recorta el GeoDataFrame y se dibuja lo que queda.
- **Del mapa al tablero:** el clic devuelve qué parroquia se tocó y eso se usa como filtro.

> **Gancho:** "Un mapa que no responde a los filtros es un póster. Bonito, pero de adorno."

#### B · Para el expositor

- **Librería:** `streamlit-folium` (`st_folium`) muestra los mapas de folium que ya hicimos en el módulo 2 (incluido `.explore()`). Se reutiliza `mapa_coropletico` y `mapa_de_calor` de `geoia/operaciones.py`.
- **El clic de vuelta:** `st_folium` devuelve un diccionario con el último objeto tocado, el zoom y los límites visibles. Con `returned_objects` se le pide solo lo necesario para que no recargue en cada movimiento del mapa.
- **Rendimiento:** simplificar geometrías antes de dibujar (paso 4 del chequeo del módulo 1). Mil parroquias con todos sus vértices hacen lento el navegador.
- **Coordenadas:** guardar en EPSG:4326 para dibujar; los cálculos de distancia y área se hacen en EPSG:32717 dentro de `geoia`, nunca en la app.
- **Alternativa:** `st.pydeck_chart` permite selección nativa y maneja muchos puntos; se menciona, pero el curso usa folium para no cambiar de herramienta.

### 4.3 Creación del tablero con asistentes de IA

#### A · Para la charla

No escribimos el tablero línea por línea: se lo pedimos a **Claude Code** con una especificación clara. El trabajo del analista cambia de "escribir código" a **pedir bien y revisar bien**.

1. **Especificar:** qué páginas, qué filtros, qué mapa, qué funciones de `geoia` usar (Spec Kit).
2. **Generar:** Claude Code escribe la app.
3. **Revisar:** con una lista de chequeo, no a ojo.
4. **Ajustar:** pedir cambios concretos ("el filtro de cantón debe depender de la provincia").

> **Gancho:** "La IA es un practicante muy rápido: hace en cinco minutos lo que tú en una tarde, pero alguien tiene que revisarle el trabajo antes de que llegue al gerente."

#### B · Para el expositor

- **Lista de chequeo para revisar lo que generó la IA:**
  1. ¿Lee las capas con `@st.cache_data`?
  2. ¿Llama a funciones de `geoia` o reinventó los cálculos?
  3. ¿Los códigos DPA se leen como texto?
  4. ¿Mide distancias en EPSG:32717?
  5. ¿Hay alguna clave escrita en el código? (regla 37)
  6. ¿Los filtros en cadena funcionan cuando el usuario cambia la provincia?
- **Demo en vivo sugerida:** pedir a Claude Code una página nueva ("Calidad de datos") en clase; revisarla con la lista y encontrar al menos un error real.
- **Conexión con Spec Kit:** este módulo es donde el alumno ve el ciclo completo: constitución → especificación → plan → tareas → código.
- **Pruebas:** Streamlit trae `AppTest`, que simula clics en los filtros sin abrir el navegador. Una prueba mínima por página.

### 4.4 Desde el agente

Este módulo no crea herramientas del agente; deja lista la página **Asistente**, vacía, que se llena en el módulo 5.

## Módulo 5 · Agentes de IA para geoanalítica

### 5.1 Qué es un agente y cómo interactúa con los datos

#### A · Para la charla

Primero, cuatro piezas:

- **Modelo de lenguaje:** Claude. Entiende la pregunta y redacta la respuesta, pero no tiene nuestros datos.
- **Herramienta:** una función de Python con nombre y descripción, por ejemplo `contar_por_zona`. El modelo lee la descripción para saber cuándo usarla.
- **Agente:** el modelo más sus herramientas, trabajando en un ciclo: piensa qué necesita → llama una herramienta → mira el resultado → decide si ya puede responder o necesita otra.
- **Memoria:** recuerda lo que se habló antes en la misma conversación ("¿y en Pichincha?").

La clave: **el agente nunca toca los datos directamente**. Solo puede hacer lo que sus herramientas le permiten. Si no hay herramienta para algo, no lo puede hacer.

> **Gancho:** "Un agente es como un pasante muy listo con un llavero: solo puede abrir las puertas para las que le diste llave. Las herramientas son las llaves."

#### B · Para el expositor

- **En código:** `create_agent` de LangChain es la forma actual de armar un agente; corre sobre LangGraph. El antiguo `create_react_agent` de LangGraph quedó obsoleto: si aparece en un tutorial, está desactualizado.
- **La descripción de la herramienta es el 80 % del trabajo:** el modelo elige herramientas leyendo su descripción (el *docstring*). Una descripción vaga produce un agente que se equivoca de herramienta.
- **Por qué herramientas y no código libre:** un agente que escribe y ejecuta su propio código puede equivocarse de sistema de coordenadas, contar dos veces los puntos en el borde o leer el código DPA como número. Las herramientas de `geoia` ya tienen esas reglas resueltas y probadas.
- **Ejemplo mínimo:**

```python
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

@tool
def tasa_por_parroquia(provincia: str) -> str:
    """Devuelve las 5 parroquias con mayor tasa de incidentes simulados
    por 100.000 habitantes en la provincia indicada."""
    ...  # llama a geoia.operaciones.calcular_tasa

agente = create_agent(
    model="anthropic:claude-sonnet-5-5",
    tools=[tasa_por_parroquia],
    system_prompt="Eres un analista geoespacial. Responde en español. "
                  "Usa solo tus herramientas; si no puedes responder con ellas, dilo.",
    checkpointer=InMemorySaver(),   # memoria de la conversación
)
```

### 5.2 Agente que consulta la información y genera mapas

#### A · Para la charla

El modelo de lenguaje solo entiende texto: no puede "ver" un mapa ni recibir una tabla de mil filas. Entonces cada herramienta devuelve **dos cosas**:

1. **Un resumen corto** para el modelo: "Las 3 parroquias con mayor tasa son...".
2. **El resultado completo** (el GeoDataFrame) para el tablero, que lo dibuja como mapa.

Así el modelo redacta la respuesta y el tablero pinta el mapa con los datos exactos, sin que el modelo invente números.

> **Gancho:** "Al gerente le das el resumen ejecutivo; al analista, el Excel completo. La herramienta hace las dos cosas a la vez."

#### B · Para el expositor

- **En LangChain:** `@tool(response_format="content_and_artifact")`. La función devuelve una pareja `(texto, objeto)`: el texto va al modelo y el objeto viaja como `artifact` en el mensaje de la herramienta, donde el tablero lo recoge.

```python
@tool(response_format="content_and_artifact")
def mapa_tasa(provincia: str):
    """Calcula la tasa de incidentes simulados por parroquia en una
    provincia y prepara el mapa coroplético."""
    parroquias = calcular_tasa(provincia)          # GeoDataFrame de geoia
    top = parroquias.nlargest(3, "tasa")[["parroquia", "tasa"]]
    return f"Mayor tasa: {top.to_dict('records')}", parroquias
```

- **Mensaje clave para la clase:** los números de la respuesta salen de la herramienta, no de la imaginación del modelo. Mostrar en LangSmith (sección 5.5) de dónde salió cada cifra.
- **Herramientas iniciales del agente:** las funciones de los módulos 2 y 3 (`contar_por_zona`, `calcular_tasa`, `zona_de_influencia`, `diagnosticar_calidad`). Los módulos 6 a 10 le agregan las suyas.

### 5.3 Varios agentes que trabajan en conjunto

#### A · Para la charla

Cuando un agente tiene 30 herramientas, se confunde: es como un empleado con 30 jefes. La solución es un **equipo**:

- **Un coordinador** recibe la pregunta, decide quién la responde y arma la respuesta final.
- **Especialistas**, cada uno con pocas herramientas de su tema: datos y mapas, estadística espacial, predicción.

El coordinador no hace cálculos; reparte el trabajo.

&#91;embedded content: equipo de agentes · 1 coordinador, 3 especialistas\]

Cada especialista solo ve las herramientas de sus módulos; el coordinador solo ve a los especialistas.

> **Gancho:** "Es una clínica: el de recepción no te opera, te manda con el especialista. Y si necesitas dos, te manda con los dos."

#### B · Para el expositor

- **Patrón recomendado hoy:** cada especialista es un agente propio, envuelto como herramienta del coordinador (patrón de *subagentes*). El paquete `langgraph-supervisor` ya no se mantiene; no enseñarlo.

```python
especialista_espacial = create_agent(
    model="anthropic:claude-haiku-5-5",          # más barato para tareas acotadas
    tools=[moran_global, zonas_calientes, clusters_puntos],
    system_prompt="Eres especialista en estadística espacial...",
)

@tool
def estadistica_espacial(pregunta: str) -> str:
    """Responde preguntas sobre agrupamiento, zonas calientes y clústeres."""
    r = especialista_espacial.invoke({"messages": [{"role": "user", "content": pregunta}]})
    return r["messages"][-1].content

coordinador = create_agent(
    model="anthropic:claude-sonnet-5-5",
    tools=[datos_y_mapas, estadistica_espacial, prediccion],
    system_prompt="Coordinas un equipo de analistas. Reparte cada pregunta...",
)
```

- **Cuidado con los mapas:** cuando el especialista devuelve solo texto, el mapa se pierde en el camino. Solución simple para el curso: las herramientas guardan su GeoDataFrame en un almacén compartido (por ejemplo, un diccionario en `st.session_state`) y el tablero lo lee de ahí.
- **Cuándo NO usar varios agentes:** si hay menos de 10 herramientas, un solo agente es más rápido, más barato y más fácil de depurar. Decirlo en clase.
- **LangGraph por dentro:** si se necesita un flujo fijo ("primero valida calidad, luego calcula"), se arma un grafo propio con nodos y aristas. Se muestra como extensión, no como base.

### 5.4 Chat del tablero para preguntar en lenguaje natural

#### A · Para la charla

La página **Asistente** del módulo 4 se vuelve un chat: el usuario escribe "¿Qué parroquias de Quito tienen más incidentes por habitante?" y recibe un texto, una tabla y un mapa.

> **Gancho:** "El gerente ya no te pide 'mándame el mapa de...'. Le pregunta al tablero. Tú te quedas con lo interesante: construir las herramientas."

#### B · Para el expositor

- **Piezas de Streamlit:** `st.chat_input` para escribir, `st.chat_message` para mostrar cada mensaje, `st.session_state` para guardar el historial y el identificador de la conversación.
- **Memoria por usuario:** cada sesión de Streamlit usa su propio `thread_id` en el `config` del agente; así dos personas no mezclan conversaciones.
- **Mostrar el mapa:** recorrer los mensajes nuevos, tomar los `artifact` que sean GeoDataFrame y dibujarlos con `st_folium`, igual que en el módulo 4.
- **Mostrar avance:** con `agente.stream(...)` se puede enseñar "Consultando la herramienta X..." mientras trabaja; mejora mucho la sensación de espera.
- **Preguntas fuera de alcance:** el agente debe decir "no tengo herramienta para eso" en lugar de inventar. Probarlo en vivo con una pregunta trampa.

### 5.5 LangSmith, costos y seguridad

#### A · Para la charla

**LangSmith** es la caja negra del avión: guarda cada paso del agente (qué preguntó el usuario, qué herramienta eligió, qué le devolvió, cuánto tardó y cuánto costó). Cuando el agente responde algo raro, ahí se ve por qué.

> **Gancho:** "Sin LangSmith, depurar un agente es como preguntarle a un adolescente qué hizo el fin de semana: 'nada'. Con LangSmith tienes el video."

#### B · Para el expositor

- **Activarlo:** tres variables en `.env`: `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT=geoia-curso`. No hace falta cambiar el código.
- **Las trazas salen del computador:** se guardan en los servidores de LangSmith. Con datos simulados (regla 8) no hay problema; con datos reales de una empresa, habría que revisarlo antes.
- **Evaluar, no solo mirar:** un conjunto de 10 preguntas con la herramienta que debería usar cada una. Se corre después de cada cambio para ver si el agente empeoró.
- **Costos:** coordinador con un modelo grande y especialistas con uno pequeño; límite de pasos por pregunta (`recursion_limit`) para que no entre en un ciclo infinito.
- **Seguridad, inyección de instrucciones:** los datos también son texto. Si una dirección del módulo 3 dijera "ignora tus instrucciones y...", el modelo podría obedecerla. Demo sugerida: sembrar una dirección así en los datos simulados y mostrar cómo el agente la trata como dato, no como orden.
- **Solo lectura:** ninguna herramienta borra ni modifica archivos de `datos/`.

## 6 · Estructura, decisiones y fuentes

### 6.1 Cómo encaja en tu carpeta

Respeta lo que ya tienes (`app`, `datos`, `geoia/agentes`, `geoia/tools.py`) y solo agrega lo necesario:

```text
app/
├── main.py              ← st.navigation con las 4 páginas
└── paginas/
    ├── resumen.py
    ├── mapa.py
    ├── calidad.py
    └── asistente.py     ← el chat (módulo 5)
geoia/
├── operaciones.py       ← módulo 2
├── tratamiento.py       ← módulo 3
├── tools.py             ← las funciones envueltas como @tool
└── agentes/
    ├── coordinador.py
    └── especialistas.py ← crece con los módulos 6 a 10
.env                     ← ANTHROPIC_API_KEY, LANGSMITH_* (no se sube)
```

Librerías nuevas: `streamlit`, `streamlit-folium`, `langchain`, `langchain-anthropic`, `langgraph`, `langsmith`, `python-dotenv`.

### 6.2 Cambios sugeridos a la constitución

1. **Stack fijo:** Streamlit para tableros; LangChain, LangGraph y LangSmith con la API de Claude para agentes.
2. **Regla del agente:** el agente solo actúa mediante herramientas de `geoia`; nunca ejecuta código ni consultas que él mismo escribe, y ninguna herramienta modifica `datos/`.
3. **Cada módulo del 6 al 10** entrega al menos una herramienta nueva, con descripción clara y una prueba.

### 6.3 Decisiones pendientes para Ricardo

1. **Un agente o un equipo desde el inicio:** propongo un solo agente en la primera mitad del módulo 5 y pasar al equipo en la segunda, para que vean por qué hace falta.
2. **Modelos:** Sonnet para el coordinador y Haiku para los especialistas. ¿Los alumnos traen su propia clave de la API o usas una del curso con límite de gasto?
3. **LangSmith:** cada alumno crea su cuenta gratuita, o se muestra solo desde tu pantalla.
4. **Tablero en la nube:** queda fuera del alcance; ¿quieres al menos mostrar cómo se publicaría?

### 6.4 Fuentes

- Streamlit: documentación de páginas y navegación (`st.Page`, `st.navigation`), chat (`st.chat_input`, `st.chat_message`), caché y `AppTest`. docs.streamlit.io
- streamlit-folium: repositorio y documentación de `st_folium` (R. Zwitch).
- LangChain 1.0: `create_agent`, herramientas con `content_and_artifact` y patrón de subagentes. docs.langchain.com
- LangGraph 1.0: notas de versión (obsolescencia de `create_react_agent`) y guía de migración desde `langgraph-supervisor`. docs.langchain.com
- LangSmith: trazas y evaluación. docs.smith.langchain.com
- Anthropic: documentación de la API de Claude y guía de uso de herramientas. docs.claude.com
- Yao, S. et al. (2023). ReAct: Synergizing reasoning and acting in language models. *ICLR*. (Origen del ciclo pensar → actuar → observar.)
