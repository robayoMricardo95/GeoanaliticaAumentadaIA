# Instalar el entorno del curso (Windows)

Son cuatro pasos, desde PowerShell, en la carpeta del curso.

## 1. Python 3.14 de python.org

Use el instalador oficial de [python.org](https://www.python.org/downloads/), que viene
**firmado**. También sirve `winget install Python.Python.3.14`, que baja ese mismo instalador.

> **¿Por qué python.org?** Windows 11 trae el **Control inteligente de aplicaciones**, que bloquea
> los programas sin firma que todavía no conoce. El Python de python.org viene firmado y Windows
> confía en él.

## Antes de empezar: una carpeta con ruta corta

Ponga la carpeta del curso en una ruta **corta**, por ejemplo `C:\Users\su_usuario\Documents\CursoGeoIA`.
La ruta de la carpeta debe tener **menos de 100 caracteres**. La librería `torch` trae archivos
con nombres muy largos, y Windows no acepta rutas de más de 260 caracteres: si la carpeta está muy
adentro (por ejemplo, en OneDrive con varias subcarpetas), la instalación falla con un error que
menciona "Long Path". Otra opción es activar las rutas largas en Windows: requiere permisos de
administrador ([instrucciones de pip](https://pip.pypa.io/warnings/enable-long-paths)).

## 2. Crear el entorno

```powershell
py -3.14 -m venv .venv
```

## 3. Instalar las librerías

Con pip:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

O con **uv**, que hace lo mismo en segundos en lugar de minutos (opcional; se instala con
`winget install astral-sh.uv`):

```powershell
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

`requirements.txt` instala las versiones exactas de `restricciones.txt`. Son las versiones
probadas, también las de las dependencias, así que no llegan librerías nuevas sin probar.

## 4. Comprobar

```powershell
.venv\Scripts\python.exe -m geoia.verificar
```

Debe terminar con **"Entorno listo ✔"**. Con esto quedan las 36 librerías del curso, de los
módulos 01 a 09.

## 5. Bajar el modelo de embeddings (una sola vez, en casa)

El módulo 03 (§2.6) usa un modelo gratuito de Hugging Face de **1,1 GB**. Bájelo en casa, no en la
clase, donde 30 descargas a la vez saturan la red:

```powershell
.venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')"
```

Queda guardado en la carpeta `.cache\huggingface` de su usuario; después funciona sin internet.

Además, dos cosas que no instala `requirements.txt`:

- la carpeta **Data Points**, que se descarga de Google Drive (enlace en `datos/LEEME.md`);
- el archivo **`.env`** con la clave de Claude, que es opcional: copie `.env.ejemplo` como `.env`.
  Sin clave, todo funciona salvo el chat con el agente.

## Si aparece "Una directiva de Control de aplicaciones bloqueó este archivo"

Windows bloqueó un archivo que no conoce.

1. Confirme que el entorno se creó con el Python de python.org (paso 2) y que instaló con
   `requirements.txt` (paso 3), sin actualizar librerías por su cuenta.
2. Si persiste, renombre la carpeta `.venv` (por ejemplo, a `.venv_respaldo`) y repita los pasos 2
   a 4.
3. Como última opción está apagar el Control inteligente de aplicaciones: Seguridad de Windows →
   Control de aplicaciones y del navegador. Es una decisión personal, porque en la mayoría de
   versiones de Windows 11 no se puede volver a encender sin reinstalar Windows.

## Para el autor: actualizar las versiones

Solo cuando haga falta: actualice en un entorno de prueba, corra todas las pruebas y los
cuadernos, y vuelva a generar `restricciones.txt` con `uv pip freeze` (sin `geoia` ni `pip`).
