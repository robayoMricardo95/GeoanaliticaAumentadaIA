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
3. El tiempo de cada pregunta es **solo una referencia**: la pregunta sigue abierta hasta que usted
   pulsa **⏹ Cerrar** (junto al reloj) o **⏹ Cerrar pregunta** (barra lateral). Arriba se ve cuántas
   personas participan y cuántas ya respondieron. Al cerrar aparecen cuántos eligieron cada respuesta
   (en barras), la respuesta correcta y por qué, y el top 5. **Siguiente ▶** avanza. Si activa
   **Avanzar solo**, la pregunta se cierra al acabarse el tiempo y pasa sola a la siguiente.
   En la barra lateral, **🔑 Respuestas del juego** muestra (solo a usted) la correcta de cada pregunta.
4. Al final, **Ir al podio**. El premio va al mejor **total de la edición** (apertura + cierre): por
   eso cada participante debe usar el mismo apodo en los dos juegos.

## Puntaje

- Respuesta correcta: hasta 1000 puntos. Responder al instante da 1000; al final del tiempo de
  referencia (o después, si la pregunta sigue abierta), 500.
- Encuesta (preguntas para conocerse, como los niveles de Python): no da puntos ni cuenta para el podio.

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
- `perfil` (opcional, en encuestas y nubes): el nombre de una columna del reporte **👥 Participantes**
  (por ejemplo `"Nivel de Python"`). Ese reporte muestra una fila por persona con sus respuestas: dónde
  trabaja, a qué se dedica, para qué quiere datos espaciales, cómo los usa hoy y su nivel
  autopercibido de Python y de análisis geoespacial (bajo, medio bajo, medio alto, alto), con un
  gráfico por nivel y descarga en CSV. Sirve para elegir ejemplos cercanos y a quién hacer participar.

## Histórico

Todo queda en la tabla `respuestas`. En la computadora se guarda en `concurso/datos/concurso.db`
(SQLite). En la nube, el disco se borra al reiniciar: hay que usar una base Postgres y poner su
dirección en los secretos (ver `secrets.toml.ejemplo`).

## Publicarla en la nube (Streamlit Community Cloud + Postgres gratis)

Se hace una sola vez; después cada `git push` la actualiza sola.

1. **La base de datos.** Cree una cuenta gratis en [neon.tech](https://neon.tech) → **New project** →
   copie la *connection string* (`postgresql://usuario:clave@servidor/base?sslmode=require`).
2. **La aplicación.** Entre a [share.streamlit.io](https://share.streamlit.io) con su cuenta de GitHub →
   **Create app** → **Deploy a public app from GitHub**:
   - Repository: `robayoMricardo95/GeoanaliticaAumentadaIA` · Branch: `master`
   - Main file path: `concurso/app.py` (usa `concurso/requirements.txt`, que es liviano)
   - App URL: un nombre corto, por ejemplo `concurso-geoanalitica`
3. **Los secretos.** En **Advanced settings → Secrets** pegue (con su clave y su dirección de Neon,
   agregando `+psycopg2` después de `postgresql`):
   ```toml
   clave_presentador = "su-clave"

   [base_de_datos]
   url = "postgresql+psycopg2://usuario:clave@servidor/base?sslmode=require"
   ```
4. **Deploy.** En uno o dos minutos queda en `https://<nombre>.streamlit.app`. Ese es el enlace que se
   pega en **Presentador → Enlace para los participantes**.
5. **Probar antes de la clase:** abra el enlace en el celular, entre con un apodo de prueba, abra la
   sala desde el computador y responda una pregunta; en **Resultados** debe aparecer. Use una edición
   de prueba (por ejemplo "Prueba") para no mezclarla con la del curso.

## En Azure (lo que usa el curso)

- **Enlace para los participantes:** https://concurso-geoanalitica.azurewebsites.net
- **Recursos** (grupo `rg-geoanalitica`, región West US 2): Web App `concurso-geoanalitica` (plan B1,
  Linux, Python 3.12) y PostgreSQL `pg-concurso-geoanalitica` (B1ms), base `concurso`.
- **Secretos:** en Azure no hay `secrets.toml`; la Web App los lee de su configuración
  (`CLAVE_PRESENTADOR` y `BASE_DE_DATOS_URL`). `almacen.py` busca primero en `st.secrets` y después en
  esas variables.
- **Actualizar la app** después de un cambio (desde la carpeta del curso): comprima el contenido de
  `concurso/` sin `datos/` ni `secrets.toml` y súbalo con
  `az webapp deploy -g rg-geoanalitica -n concurso-geoanalitica --src-path concurso.zip --type zip`.
- **Borrar pruebas:** Resultados → barra lateral → **🗑 Borrar una edición**: elija la edición y escriba
  su nombre para confirmar. Use una edición "Prueba" para probar y bórrela antes de la clase.
- **Cuaderno de administración** (`admin/admin_concurso.ipynb`, fuera de GitHub): lee la base de Azure y
  muestra participantes y su perfil, cada respuesta con su pregunta y puntos, el podio y los aciertos
  por pregunta. Por defecto usa solo el horario de clase (19:00 a 21:30, hora de Ecuador), así las
  pruebas hechas a otra hora no cuentan. La conexión está en `admin/.conexion` (con contraseña).
- **Al terminar el curso**, para dejar de pagar: `az group delete -n rg-geoanalitica` (borra todo,
  también los datos: descargue antes el CSV del histórico).
