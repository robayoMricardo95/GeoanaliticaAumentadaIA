# El prompt para subir el tablero a la nube (Azure Container Apps)

En clase **no se sube en vivo**: se muestra el tablero ya publicado. Este es el pedido para hacerlo
usted después, con **Claude Code** abierto en la carpeta del curso.

**Azure Container Apps** es el servicio de Microsoft que enciende el tablero cuando alguien lo abre y
lo apaga (a cero) cuando nadie lo usa. Trae una capa gratuita mensual que un tablero de clase casi
nunca supera.

## Lo que hay que tener antes (5 minutos)

1. Una **cuenta de Azure** con una suscripción activa (<https://portal.azure.com>).
2. La **CLI de Azure** instalada (`az`): <https://learn.microsoft.com/cli/azure/install-azure-cli>.
3. Iniciar sesión **una vez** en la terminal (abre el navegador para elegir la cuenta) y elegir la
   suscripción:

```
az login
az account set --subscription "SU-SUSCRIPCION"
az extension add --name containerapp --upgrade
```

## Qué se sube y qué NO

| Se sube | No se sube |
|---|---|
| La página (`paso_6_tablero_ia.py`) y el paquete `geoia` | La base de datos `datos/generados/*.sqlite` |
| Las capas públicas que usa (límites del INEC, OSM, población) | El archivo `.env` con las claves |
| `requirements.txt` | `datos/publicos/Data Points/` (no es público) |

**Ojo con los incidentes:** el tablero los lee de `datos/generados/incidentes_reparados_v1.gpkg`, que
sale de `Data Points/Delitos ECU.xlsx` (no es público, aunque esté modificado con un factor de
simulación). El prompt obliga a Claude Code a **preguntarle** antes de incluir ese archivo. Si la
dirección va a ser pública, la respuesta prudente es no.

La clave de Claude va como **secreto** del servicio (o en **Key Vault**), nunca dentro de la imagen.
En la nube, la bitácora empieza vacía en cada arranque: es una demostración, no el registro oficial.

---

## El prompt

> **Rol.** Actúa como ingeniero de despliegue que explica cada paso a alguien que nunca usó la nube.
>
> **Contexto.** En esta carpeta está el curso «Geoanalítica aumentada con IA». Quiero publicar
> `notebooks/04_tablero/paso_6_tablero_ia.py` (Streamlit) en **Azure Container Apps**. Ya ejecuté
> `az login` y elegí mi suscripción. La página usa el paquete `geoia` y las capas de
> `datos/publicos/` (OSM, límites del INEC, población) y lee la clave de Claude desde variables de
> entorno (`ANTHROPIC_API_KEY`, `MODELO_ESPECIALISTA`).
>
> **Objetivo.** Una dirección web donde el tablero se abra en menos de 30 segundos.
>
> **Requisitos.**
> 1. Crea una carpeta `despliegue/` con un `Dockerfile` (Python 3.12, `streamlit run … --server.port
>    8501 --server.address 0.0.0.0`) y un `.dockerignore`.
> 2. Copia en la imagen solo lo necesario: la página, `geoia/`, `requirements.txt` y las capas que la
>    página usa. Nada de cuadernos, presentaciones ni `admin/`.
> 3. Crea un grupo de recursos `rg-geoanalitica` en `eastus2` y despliega con
>    `az containerapp up --source despliegue/ --ingress external --target-port 8501`, con 1 vCPU,
>    2 GB de memoria y de 0 a 1 réplicas.
> 4. Guarda la clave de Claude como **secreto** de la Container App
>    (`az containerapp secret set`) y conéctala como variable de entorno con `secretref:`.
> 5. Al final, dame la dirección web y el comando para borrar todo cuando ya no lo use.
>
> **Restricciones.**
> - **No subas ninguna base de datos** (`*.sqlite`), ni `.env`, ni `datos/publicos/Data Points/`, ni
>   `.streamlit/secrets.toml`. Revisa el `.dockerignore` antes de construir.
> - **Pregúntame antes** de copiar `datos/generados/incidentes_reparados_v1.gpkg`: sale de datos que no
>   son públicos.
> - No escribas la clave en ningún archivo ni la muestres en la terminal.
> - Pídeme confirmación antes de cada comando que cree algo en Azure o que cueste dinero.
>
> **Formato.** Explica cada comando en una línea antes de ejecutarlo.
>
> **Verificación.** Abre la dirección web, comprueba que la portada muestra el titular y que el
> capítulo 7 responde (o avisa que no hay clave). Muéstrame el tamaño de la imagen y la lista de
> archivos que contiene, para confirmar que no hay datos privados.

---

## Para borrar todo después

```
az group delete --name rg-geoanalitica --yes
```
