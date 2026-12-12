# El prompt para subir el tablero a la nube (Google Cloud Run)

En clase **no se sube en vivo**: se muestra el tablero ya publicado. Este es el pedido para hacerlo
usted después, con **Claude Code** abierto en la carpeta del curso.

## Lo que hay que tener antes (5 minutos)

1. Una **cuenta de Google** y un proyecto en <https://console.cloud.google.com> con la facturación
   activada (Cloud Run tiene una capa gratuita mensual; un tablero de clase casi nunca la supera).
2. La **CLI de Google Cloud** instalada (`gcloud`): <https://cloud.google.com/sdk/docs/install>.
3. Iniciar sesión **una vez** en la terminal (abre el navegador para elegir la cuenta):

```
gcloud auth login
gcloud config set project SU-PROYECTO
```

## Qué se sube y qué NO

| Se sube | No se sube |
|---|---|
| La página (`paso_6_tablero_ia.py`) y el paquete `geoia` | La base de datos `datos/generados/*.sqlite` |
| Las capas públicas que usa (límites, OSM, incidentes simulados) | El archivo `.env` con las claves |
| `requirements.txt` | `datos/publicos/Data Points/` (no es público) |

La clave de Claude va como **secreto** de Google Cloud (Secret Manager), nunca dentro de la imagen.
En la nube, la bitácora empieza vacía en cada arranque: es una demostración, no el registro oficial.

---

## El prompt

> **Rol.** Actúa como ingeniero de despliegue que explica cada paso a alguien que nunca usó la nube.
>
> **Contexto.** En esta carpeta está el curso «Geoanalítica aumentada con IA». Quiero publicar
> `notebooks/04_tablero/paso_6_tablero_ia.py` (Streamlit) en **Google Cloud Run**. Ya ejecuté
> `gcloud auth login` y elegí mi proyecto. La página usa el paquete `geoia` y las capas de
> `datos/publicos/` (OSM, límites del INEC, población) y lee la clave de Claude desde variables de
> entorno (`ANTHROPIC_API_KEY`, `MODELO_ESPECIALISTA`).
>
> **Objetivo.** Una dirección web pública donde el tablero se abra en menos de 30 segundos.
>
> **Requisitos.**
> 1. Crea una carpeta `despliegue/` con un `Dockerfile` (Python 3.12, `streamlit run … --server.port
>    $PORT --server.address 0.0.0.0`) y un `.dockerignore`.
> 2. Copia en la imagen solo lo necesario: la página, `geoia/`, `requirements.txt` y las capas que la
>    página usa. Nada de cuadernos, presentaciones ni `admin/`.
> 3. Guarda la clave de Claude en **Secret Manager** y conéctala a Cloud Run como variable de entorno.
> 4. Despliega con `gcloud run deploy` en la región `us-east1`, con 2 GB de memoria y acceso público.
> 5. Al final, dame la dirección web y el comando para borrar el servicio cuando ya no lo use.
>
> **Restricciones.**
> - **No subas ninguna base de datos** (`*.sqlite`), ni `.env`, ni `datos/publicos/Data Points/`, ni
>   `.streamlit/secrets.toml`. Revisa el `.dockerignore` antes de construir.
> - No escribas la clave en ningún archivo.
> - Pídeme confirmación antes de cada comando que cree algo en Google Cloud o que cueste dinero.
>
> **Formato.** Explica cada comando en una línea antes de ejecutarlo.
>
> **Verificación.** Abre la dirección web, comprueba que la portada muestra el titular y que el
> capítulo 7 responde (o avisa que no hay clave). Muéstrame el tamaño de la imagen y la lista de
> archivos que contiene, para confirmar que no hay datos privados.

---

## Para borrar todo después

```
gcloud run services delete colegios-seguros --region us-east1
```
