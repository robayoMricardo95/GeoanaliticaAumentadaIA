# Módulo 05 · extras · El agente grande (motor y tres páginas)

El agente de la clase es `../paso_1_agente.py`: pequeño, para entenderlo entero. Este es el
**agente grande**, un ejemplo de hasta dónde se puede llegar: 8 herramientas que calculan y dibujan,
memoria en un archivo y tres páginas. No se explica en clase; sirve para mirarlo, usarlo y pedirle a
la IA algo parecido (`../prompt_paso_2.md`).

## Cómo abrir una página

En la terminal, desde la carpeta del curso y con el entorno activado:

```
streamlit run notebooks/05_agente/extras/paso_1_panel.py
streamlit run notebooks/05_agente/extras/paso_2_chat_selectores.py
streamlit run notebooks/05_agente/extras/paso_3_chat.py
```

Para pasar a la siguiente, cierre con **Ctrl + C** en la terminal y abra la otra.

**Sin clave de Claude todo funciona:** los chats siguen el guion de la demostración (un modelo de
ensayo, sin internet y sin costo) y lo dicen arriba. Con la clave en `.env` (ver `INSTALACION.md`),
Claude elige las herramientas y escribe las conclusiones.

## Cómo está armado: el back y el front

| Archivo | Parte | Qué hace |
|---|---|---|
| `motor.py` | **Back** | Todo lo que calcula y decide, en cinco partes: 1 · los datos (se leen una sola vez), 2 · los cálculos (tasas, meses, hexágonos, cercanía y cruces), 3 · los dibujos, 4 · las **8 herramientas** del agente y 5 · el agente con su memoria |
| `pintar.py` | **Front** | Recibe una **receta** (qué dibujo y con qué parámetros) y la pinta en Streamlit: mapa folium, gráfico altair, doce mapas o dos mapas pydeck |
| `paso_1_panel.py` | Front | **Panel con selectores**: inventario de bases, lugares de interés, provincia, cantón, delito y el análisis. Sin modelo: llama a las herramientas directo. A la derecha, «lo que leería el agente» |
| `paso_2_chat_selectores.py` | Front | **Chat con selectores**: los selectores fijan la zona y el delito, y se le pregunta al agente. Es un paso intermedio («no es la manera más correcta»): los selectores mandan sobre la conversación |
| `paso_3_chat.py` | Front | **Chat puro**: la conversación manda. Memoria en `datos/generados/agente_05.sqlite`, conversaciones guardadas en la barra lateral y los botones de la demostración |

**El front pregunta y pinta; el back decide y calcula.** El panel y el agente usan las mismas
herramientas: lo que la persona hace con clics, el agente lo hace eligiendo.

## Las 8 herramientas

| Herramienta | Qué calcula | Qué dibuja |
|---|---|---|
| `ver_inventario` | Las bases: qué tienen, dónde y cuántas filas | Una tabla |
| `tasas_por_zona` | Incidentes, personas (Censo 2022) y tasa por 100 000 por provincia, cantón o parroquia | Mapa coroplético, 5 clases por cuantiles |
| `tendencia_mensual` | La tasa mes a mes de las zonas más críticas | Gráfico de líneas interactivo |
| `mapas_por_mes` | La tasa de cada mes | Doce mapas en hilera, con los mismos cortes |
| `hexagonos_y_calor` | Incidentes en hexágonos iguales | Hexágonos 3D y mapa de calor |
| `calor_por_mes` | Incidentes por mes | Mapa de calor que se mueve mes a mes |
| `incidentes_cerca_de` | Incidentes a N metros de cajeros, colegios, UPC, hospitales o comercios; su patrón de horas | Mapa con las zonas y los incidentes |
| `cruce_de_lugares` | Dónde se cruzan las zonas de dos grupos de lugares (Quito urbano): incidentes, km², por km² y % de noche | Mapa del cruce |

## La demostración (paso 3, barra lateral)

Siete preguntas, cada una apoyada en la anterior:

1. ¿Qué provincias tienen la tasa de incidentes más alta?
2. La tendencia mes a mes de las más críticas.
3. Un mapa coroplético por mes, los 12 en hilera.
4. Por parroquias, con doble clic en Esmeraldas.
5. Un mapa de hexágonos y uno de calor de Quito.
6. Un mapa de calor dinámico, que se mueva mes a mes.
7. ¿Dónde se cruzan mercados y centros comerciales con colegios? ¿Cuántos incidentes caen ahí?

## Para practicar en casa

- Repita la demostración con su provincia (con clave, escriba las preguntas en el chat).
- En el paso 1, cambie los lugares A y B y mire el cruce.
- Abra `motor.py`, parte 4, y lea la descripción de una herramienta: es lo que Claude lee para
  decidir.

**Datos:** incidentes simulados de 2014 (módulo 02), población del Censo 2022 (INEC), límites del
INEC, cajeros del módulo 03 (simulados) y lugares © colaboradores de OpenStreetMap (ODbL).
