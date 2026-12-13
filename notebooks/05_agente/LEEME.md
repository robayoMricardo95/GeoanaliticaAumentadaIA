# Módulo 05 · El tablero con agente

El cuaderno `05_agentes.ipynb` arma las piezas una por una. Aquí están juntas, en dos pasos:

| Paso | Archivo | Min | Qué es |
|---|---|---|---|
| 1 | `paso_1_agente.py` | 15 | **Mi primer agente**: el cuaderno en un tablero pequeño. Un chat al que se le pregunta en secuencia |
| 2 | `prompt_paso_2.md` | 10 | **El agente grande**: el prompt para que Claude Code lo construya con las herramientas que usted elija |
| — | `extras/` | — | Un agente grande ya hecho (motor con 8 herramientas y tres páginas), como ejemplo de llegada. Ver `extras/LEEME.md` |

## Cómo abrirlo

En la terminal, desde la carpeta del curso y con el entorno activado:

```
streamlit run notebooks/05_agente/paso_1_agente.py
```

Necesita la clave de Claude en `.env` (ver `notebooks/04_tablero/LEEME.md`, sección 5). Sin clave,
la página lo dice y no se cae.

## Las seis partes de `paso_1_agente.py`

Cada parte está marcada en el código con su número. Son las del cuaderno, ordenadas:

| Parte | Qué hace | Del cuaderno |
|---|---|---|
| ① La página y los datos | Lee los incidentes una sola vez (`@st.cache_data`) | §2 |
| ② El modelo y el system prompt | `ChatAnthropic` y las cuatro partes: rol, tarea, formato, límites | §0 y §1 |
| ③ Las herramientas | `contar_incidentes` y `hora_pico`: funciones con `@tool` | §4 |
| ④ El grafo | pensar ⇄ actuar con `StateGraph`, `ToolNode` y `tools_condition` | §5.5 |
| ⑤ La memoria | `InMemorySaver` y un hilo por pestaña; máximo 10 vueltas por pregunta | §6 |
| ⑥ El chat | Pinta lo conversado desde la memoria y pasa cada pregunta por el grafo | Módulo 04 |

## Pruebe en secuencia

1. ¿Cuántos incidentes hubo en Manabí?
2. ¿Y en Guayas?
3. ¿Y solo hurtos? ¿A qué hora pasan más?

En gris, debajo de cada pregunta, se ve qué herramientas usó y con qué valores.

**Datos:** incidentes simulados de 2014 (módulo 02).
