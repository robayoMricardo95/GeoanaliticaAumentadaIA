# El prompt del paso 2 · Que la IA arme un agente grande

En el paso 1 vio un agente pequeño, entero: un modelo, dos herramientas, el grafo pensar ⇄ actuar
y la memoria. El paso 2 no se escribe a mano: se le pide a **Claude Code** que construya un agente
grande, con las herramientas que **usted** elija, sobre las funciones del curso.

No hace falta entender todo el resultado. La idea es reconocer las **mismas seis partes** del paso
1 (página y datos, modelo y system prompt, herramientas, grafo, memoria, chat) y seguir pidiendo
cambios con sus propias palabras.

El prompt se pega completo en Claude Code, abierto en la carpeta del curso (en VS Code o en la
terminal con `claude`). Cada sección dice **qué se pide** y **por qué**.

---

## 0 · Primero, las preguntas

**Aquí pido:**

> Antes de escribir código, hazme **al menos cuatro preguntas**, **una por una**, y espera mi
> respuesta a cada una. En cada pregunta dame **3 o 4 opciones** concretas y dime cuál recomiendas.
> Pregunta como mínimo por:
>
> 1. **Para quién y para qué**: ¿quién le va a preguntar al agente y qué decide con las respuestas?
>    (la policía, una alcaldía, un banco, un vecino).
> 2. **Las herramientas**: ¿qué debe saber calcular? Dame una lista de 6 a 8 posibles, cada una con
>    la función de `geoia` que usaría (contar, tasas por zona, hora pico, incidentes cerca de UPC o
>    colegios, el lugar más cercano, tendencia por mes…).
> 3. **Qué se ve**: ¿solo texto, o también una tabla, un gráfico o un mapa con cada respuesta?
> 4. **La memoria**: ¿solo mientras la pestaña esté abierta, o guardada en un archivo para volver a
>    una conversación?
>
> Cuando tengas todas las respuestas, **resúmelas en una lista** y espera mi «adelante».

**Por qué:** sin preguntas, la IA hace siempre el mismo agente. Las opciones le muestran **qué se
puede pedir**.

## 1 · El rol

**Aquí pido:**

> Actúa como desarrollador de agentes con LangChain y LangGraph, y como analista geoespacial.

## 2 · El contexto: qué ya existe

**Aquí pido:**

> Estoy en el curso «Geoanalítica aumentada con IA». En `notebooks/05_agente/`:
> - `paso_1_agente.py` es el agente pequeño: seis partes numeradas ① a ⑥, un grafo pensar ⇄ actuar
>   hecho con `StateGraph`, `ToolNode` y `tools_condition`, y memoria con `InMemorySaver`.
>   **Úsalo como punto de partida y respeta sus seis partes.**
> - `extras/` tiene un agente grande ya hecho (`motor.py` y tres páginas) como ejemplo de llegada.
> - El paquete `geoia` tiene las funciones del curso. **Úsalas para todo cálculo**: módulo 01
>   (`geoia.introduccion`), módulo 02 (`geoia.operaciones`: `cargar_incidentes`, `cargar_osm`,
>   `contar_cerca_de`, `mas_cercano`, `contar_por_zona`, `tasas_por_provincia`, los mapas) y
>   módulo 03 (`geoia.tratamiento`). Lee la documentación de cada función antes de usarla.

**Por qué:** sin contexto, la IA inventa sus propias funciones. Con él, cada herramienta se puede
rastrear hasta un módulo del curso.

## 3 · El objetivo

**Aquí pido:**

> Crea `notebooks/05_agente/paso_2_mi_agente.py`: un chat con las herramientas que elegí, donde se
> pueda preguntar **en secuencia** («¿y en Guayas?», «¿y solo de noche?») y cada respuesta diga qué
> herramientas usó y con qué valores.

## 4 · Las reglas del agente

**Aquí pido:**

> 1. Cada herramienta: nombre en español, un docstring sencillo (es lo que lee el modelo) y
>    parámetros con valores válidos escritos en el docstring. Si recibe algo que no existe, responde
>    con un mensaje claro en vez de fallar.
> 2. El system prompt con cuatro partes: rol, tarea, formato y límites. Entre los límites: «usas solo
>    las cifras que te dan las herramientas; si ninguna sirve, dices *no lo sé*».
> 3. `recursion_limit` de 10 en cada pregunta.
> 4. El modelo sale del `.env` (`MODELO_ESPECIALISTA`), con `thinking={"type": "disabled"}`.
> 5. Sin clave, la página lo dice y no se cae.

**Por qué:** son las barandas de la clase. Son lo primero que la IA olvida si no se le dicen.

## 5 · El formato: que se pueda leer

**Aquí pido:**

> - Un solo archivo, con las **seis partes numeradas** del paso 1.
> - Un parámetro por línea en cada función, con un comentario corto en español sencillo.
> - Nada comprimido: una operación por línea.
> - Al inicio, una tabla **«Herramientas de este agente»**: cada herramienta, la función de `geoia`
>   que usa y una pregunta de ejemplo.
> - Al terminar, dime en el chat **tres preguntas en secuencia** para probarlo.

## 6 · La verificación

**Aquí pido:**

> Prueba cada herramienta sola (sin el modelo) con un ejemplo, y después ábrelo con AppTest para
> revisar que no haya errores. No modifiques `paso_1_agente.py`, `extras/` ni el paquete `geoia`.

---

## Después del prompt: lo que hace usted

1. **Responder** las preguntas. Si duda, acepte la recomendada.
2. **Abrirlo** (`streamlit run notebooks/05_agente/paso_2_mi_agente.py`) y hacer las tres preguntas.
3. **Buscar las seis partes** en el código: son las mismas del paso 1, más grandes.
4. **Pedir cambios**: «agrega una herramienta de tasas», «que muestre un mapa», «guarda la
   conversación».
5. **Dudar**: ¿la cifra sale de una herramienta? Los incidentes son simulados.
