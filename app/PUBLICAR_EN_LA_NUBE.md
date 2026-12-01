# Publicar el tablero en la nube (OPCIONAL)

> **Esto no es parte del curso ni se evalúa.** El expositor muestra el tablero publicado para que
> se vea que se puede. Quien quiera hacerlo con su propia cuenta puede seguir esta guía.

## Antes de empezar: qué se publica y qué no

- **Las claves nunca van en el repositorio.** En la nube se escriben en los *Secrets* (secretos)
  del servicio. El archivo local `.streamlit/secrets.toml` ya está en `.gitignore`.
- **Las bases del curso (`datos/publicos/Data Points/`) no son públicas** y no se suben. En la
  nube, las páginas que las necesitan (Resumen, Mapa, 02 y 03) mostrarán el aviso de descarga;
  la página 01 y la limpieza de direcciones sí funcionan.
- **La base de vistas guardadas** (`datos/generados/vistas_tablero.sqlite`) no se sube. En la nube
  se crea vacía, y puede borrarse cuando el servicio se reinicia: no sirve como almacenamiento
  permanente (eso se ve en el módulo 05).

## Opción gratuita: Streamlit Community Cloud

Es gratis para aplicaciones **públicas** conectadas a un repositorio **público** de GitHub.

1. Suba su copia del curso a un repositorio público de GitHub (sin `.env` ni Data Points).
2. Entre a [share.streamlit.io](https://share.streamlit.io) con su cuenta de GitHub.
3. Elija **Create app** → su repositorio → rama `master` (o `main`) → archivo
   `app/main.py`.
4. En **Advanced settings**:
   - elija la versión de Python más cercana a 3.14 que ofrezca el servicio;
   - en **Secrets**, si va a usar el chat (módulo 05), escriba:
     ```toml
     ANTHROPIC_API_KEY = "su-clave"
     MODELO_COORDINADOR = "claude-opus-5-5"
     MODELO_ESPECIALISTA = "claude-sonnet-5-5"
     ```
5. Pulse **Deploy**. El servicio instala `requirements.txt` (incluida la línea `-e .` del
   paquete `geoia`) y abre el tablero.

## Opciones de pago

Para un tablero **privado**, con usuarios y contraseñas o con las bases del curso, hace falta un
servicio de pago (por ejemplo, un servidor propio o una nube corporativa). Queda fuera del
alcance del curso.

## Revisión antes de publicar

Pase la lista de chequeo a cada página nueva:

```python
from geoia import tablero as gb
gb.mostrar_revision("app/pages/04_mapa.py")
```

Si el punto 5 (claves) da ✘, **no publique**: borre la clave, revóquela en el servicio que la
emitió y póngala en `.env` o en los *Secrets*.
