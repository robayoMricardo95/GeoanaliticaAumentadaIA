# Concurso del curso

Preguntas de apertura y de cierre de cada módulo, con temporizador, ranking e histórico. Es una
aplicación de Streamlit con tres páginas:

| Página | Quién la abre | Para qué |
| --- | --- | --- |
| **Participar** | cada participante, en su celular | entra con un apodo y responde con 4 botones de colores |
| **Presentador** | el docente, en el proyector (con clave) | abre la sala, lanza cada pregunta, el tiempo corre solo, revela y muestra el podio |
| **Resultados** | el docente (con clave) | ranking total de la edición (para el premio), aciertos por pregunta, antes y después, encuestas e histórico en CSV |

## Usarla en la computadora

```bash
streamlit run concurso/app.py
```

1. Copie `concurso/.streamlit/secrets.toml.ejemplo` como `.streamlit/secrets.toml` (en la carpeta
   desde donde corre `streamlit`) y ponga su clave. Sin ese archivo, las páginas del docente no
   se abren.
2. En **Presentador**: escriba la edición (por ejemplo "Curso 2026-12"), elija el juego y pulse
   **Abrir sala**. Cuando todos estén dentro, **Siguiente pregunta**.
3. El tiempo corre solo; al terminar se revela la respuesta. **Siguiente pregunta** avanza, o active
   **Avanzar solo**.
4. Al final, **Ir al podio**. El premio va al mejor **total de la edición** (apertura + cierre): por
   eso cada participante debe usar el mismo apodo en los dos juegos.

## Puntaje

- Respuesta correcta: hasta 1000 puntos. Responder al instante da 1000; responder justo al final, 500.
- Encuesta (preguntas para conocerse): no da puntos.

## Preguntas

Un archivo JSON por juego en `concurso/preguntas/`. Cada pregunta tiene:

```json
{"texto": "¿…?", "opciones": ["a", "b", "c", "d"], "correcta": 1, "segundos": 20,
 "tema": "Orden de las coordenadas", "explicacion": "Se muestra al revelar."}
```

- `correcta` es la posición de la opción correcta (0 a 3). Si es `null`, es una encuesta.
- **Nube de palabras** (pregunta abierta, sin puntos): `{"tipo": "nube", "texto": "¿…?", "segundos": 40}`.
  Cada participante escribe una respuesta corta y en el proyector la nube crece en vivo: más grande
  mientras más personas escriben lo mismo ("inec" e "INEC" cuentan juntas).
- `tema` (opcional): si la misma pregunta está en la apertura y en el cierre con el mismo tema, la
  pestaña **Antes y después** compara los aciertos.

## Histórico

Todo queda en la tabla `respuestas`. En la computadora se guarda en `concurso/datos/concurso.db`
(SQLite). En la nube, el disco se borra al reiniciar: hay que usar una base Postgres y poner su
dirección en los secretos (ver `secrets.toml.ejemplo`).
