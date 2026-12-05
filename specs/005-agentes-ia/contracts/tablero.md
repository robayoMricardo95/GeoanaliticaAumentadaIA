# Contrato: página Asistente (`app/pages/05_asistente.py`)

- **Menú**: sección "Asistente" (ya registrada en el módulo 04).

## Sin clave

- Mismo aviso que hoy: cómo crear `.env` con `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR` y
  `MODELO_ESPECIALISTA`.
- El resto del tablero funciona (regla 22).

## Con clave (o con `st.session_state["modelo_ensayo"]` en las pruebas)

**Barra lateral**:
- botón "Nueva conversación" (`key="nueva"`);
- selector "Conversaciones anteriores" (`key="conversacion_elegida"`), con las 20 más
  recientes de `ga.listar_conversaciones`;
- aviso de LangSmith si está activo: "Las trazas se guardan en LangSmith (proyecto X)".

**Cuerpo**, con dos pestañas:
- **"Chat"**:
  - los mensajes de la conversación (`ga.mensajes_de`);
  - `st.chat_input("Pregunte en español…")`;
  - mientras responde, `st.status` con el avance de `al_avanzar`;
  - debajo de cada respuesta nueva:
    - los mapas (`st_folium`) y las tablas (`st.dataframe`) del almacén;
    - el expansor "Herramientas usadas" con el nombre, los parámetros y el especialista;
    - el tiempo y los tokens;
  - en las respuestas de una conversación retomada, el botón "Volver a dibujar" vuelve a
    ejecutar las herramientas de mapa con los mismos parámetros.
- **"Historial"**: la bitácora (`ga.leer_bitacora`) de la conversación actual o de todas.

**Error**: `st.error` con el mensaje de `Respuesta.error`; la conversación no se pierde.

## Reglas

- La página pasa `gb.revisar_pagina` con los 6 puntos en ✔.
- El agente se crea con `st.cache_resource`.
- Hay una conversación por sesión.

## Prueba de humo (`tests/test_tablero.py`)

- **Sin clave**: el aviso.
- **Con `modelo_ensayo`** y la ruta de la base en `tmp_path`:
  - pregunta → texto, herramienta y parámetros en el expansor, y una fila en el historial;
  - sesión nueva → la conversación aparece en la lista y al elegirla se ven sus mensajes.
