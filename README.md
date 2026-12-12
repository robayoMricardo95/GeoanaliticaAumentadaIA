# Geoanalítica aumentada con IA

Curso de la **Sociedad Ecuatoriana de Estadística** · Ricardo Robayo Martínez

**Geoanalítica** es responder preguntas con datos que saben dónde están: dónde ocurre algo, por qué
ahí y qué hacer al respecto. **Aumentada con IA** porque, además de hacerlo con Python, al final del
curso se lo pedimos en español a un agente de IA que elige las herramientas y devuelve el mapa.

📺 **Presentaciones de las clases:** https://robayomricardo95.github.io/GeoanaliticaAumentadaIA-clases/

## Los 9 módulos

Un módulo por día. Cada uno tiene una **presentación** (definiciones, ejemplos e historia) y un
**cuaderno** de práctica (el código). Cada lámina dice a qué sección del cuaderno ir (📓 Cuaderno §N).

| Módulo | Tema | La pregunta del día | Presentación | Cuaderno |
| --- | --- | --- | --- | --- |
| 01 | Introducción a la geoanalítica | Su barrio en puntos, líneas y polígonos | [01_introduccion](presentaciones/01_introduccion/) | [01](notebooks/01_introduccion.ipynb) |
| 02 | Datos y operaciones espaciales | ¿Dónde hay más robos por cada 100 000? | [02_operaciones](presentaciones/02_operaciones/) | [02](notebooks/02_operaciones.ipynb) |
| 03 | Tratamiento de datos | Una dirección mal escrita cambia el mapa | [03_tratamiento](presentaciones/03_tratamiento/) | [03](notebooks/03_tratamiento.ipynb) |
| 04 | Tableros en Streamlit | El jefe filtra y el mapa responde | [04_tableros](presentaciones/04_tableros/) | [04 · seis pasos `.py`](notebooks/04_tablero/) |
| 05 🤖 | Agentes de IA para geoanalítica | Preguntar en español y recibir un mapa | [05_agentes](presentaciones/05_agentes/) | [05](notebooks/05_agentes.ipynb) + [tablero con agente](notebooks/05_agente/) |
| 06 | Accesibilidad y cobertura | ¿Quién vive a 15 minutos de un hospital? | [06_accesibilidad](presentaciones/06_accesibilidad/) | [06](notebooks/06_accesibilidad.ipynb) |
| 07 | Estadística espacial | ¿Los delitos se agrupan o es casualidad? | [07_estadistica](presentaciones/07_estadistica/) | [07](notebooks/07_estadistica.ipynb) |
| 08 🤖 | Geoestadística y machine learning | La lluvia donde no hay estación | [08_geoestadistica](presentaciones/08_geoestadistica/) | [08](notebooks/08_geoestadistica.ipynb) |
| 09 🤖 | Machine learning, deep learning y cierre | ¿Qué modelo gana con una nota honesta? | [09_modelos](presentaciones/09_modelos/) | [09](notebooks/09_modelos.ipynb) |

Desde el módulo 02, cada cuaderno tiene su versión `_soluciones` con los ejercicios resueltos. Los
ejercicios ✏️ **Manos a la obra** son para practicar en casa con sus propios datos.

## Qué hay en la carpeta

| Carpeta | Contenido |
| --- | --- |
| [`notebooks/`](notebooks/) | Los cuadernos de práctica, uno por módulo |
| [`presentaciones/`](presentaciones/) | Las presentaciones (reveal.js): `plantilla.html` es la fuente e `index.html` la versión armada |
| [`geoia/`](geoia/) | El paquete del curso: las funciones que se escriben en clase, en su versión oficial, para que el tablero y el agente usen exactamente lo mismo |
| [`app/`](app/) | El tablero de Streamlit que se construye a lo largo del curso, con el asistente de IA |
| [`concurso/`](concurso/) | Preguntas de apertura y cierre de cada clase, con ranking e histórico ([instrucciones](concurso/LEEME.md)) |
| [`datos/`](datos/) | Los datos públicos del curso ([qué hay](datos/LEEME.md) y [de dónde sale cada uno](datos/FUENTES.md)) |
| [`scripts/`](scripts/) | Descargas de datos, generadores de cuadernos y publicación de presentaciones |
| [`tests/`](tests/) | Pruebas automáticas del paquete, el tablero y el agente |
| [`CAMBIOS.md`](CAMBIOS.md) | Registro de todo lo que cambia en el curso |

## Cómo empezar, paso a paso

Hágalo **una sola vez, antes de la primera clase**. Todo se hace **dentro de VS Code**: los
comandos se escriben en su terminal (menú **Terminal → New Terminal**, o `` Ctrl+` ``).

### Paso 1. Instale los programas

| Programa | Para qué | Dónde |
| --- | --- | --- |
| **Python 3.14** | Ejecutar el código del curso | [python.org](https://www.python.org/downloads/) |
| **Git** | Descargar el curso y recibir las actualizaciones | [git-scm.com](https://git-scm.com/download/win) |
| **VS Code** | Trabajar en todo el curso | [code.visualstudio.com](https://code.visualstudio.com/) |

En VS Code instale las extensiones **Python** y **Jupyter** (ícono de cuadritos de la barra
izquierda → busque el nombre → **Install**).

Después de instalar Python y Git, **cierre y vuelva a abrir VS Code** para que los reconozca.

### Paso 2. Descargue el curso (clonar el repositorio)

No necesita cuenta de GitHub.

1. En VS Code: `Ctrl+Shift+P` → escriba **Git: Clone** → Enter.
2. Pegue la dirección del curso y pulse Enter:
   ```text
   https://github.com/robayoMricardo95/GeoanaliticaAumentadaIA.git
   ```
3. Elija dónde guardarlo: una carpeta con **ruta corta**, por ejemplo `Documentos` (menos de 100
   caracteres; nada de OneDrive con muchas subcarpetas).
4. Cuando VS Code pregunte, pulse **Open** para abrir la carpeta `GeoanaliticaAumentadaIA`.

Desde aquí, la terminal de VS Code ya está **dentro de la carpeta del curso**: todos los comandos
de abajo se escriben ahí.

### Paso 3. Cree el entorno e instale las librerías

Abra la terminal (**Terminal → New Terminal**) y escriba, una línea a la vez:

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

La instalación tarda varios minutos: espere a que vuelva a aparecer el cursor. Si VS Code pregunta
si quiere usar el nuevo entorno para esta carpeta, responda **Yes**. Si Windows bloquea algún
archivo, vea [INSTALACION.md](INSTALACION.md).

### Paso 4. Descargue los datos de Google Drive

Los datos públicos ya vinieron con el curso en `datos/publicos/`. Lo que falta son las bases del
curso, que no son públicas:

1. Abra la [carpeta **Data Points** en Google Drive](https://drive.google.com/drive/folders/12sQCvPpMNFaI-VunedWx3f-ISzczlud8?usp=sharing)
   y descárguela completa (botón **Descargar todo**, o clic derecho → **Descargar**). Google la
   entrega en un `.zip`; descomprímalo.
2. En el **Explorador** de VS Code (barra izquierda), abra `datos` → `publicos`. Clic derecho
   sobre `publicos` → **New Folder** → escriba **`Data Points`**, con ese nombre exacto (con
   espacio y mayúsculas).
3. **Arrastre los archivos** descomprimidos y suéltelos sobre la carpeta `Data Points` del
   Explorador de VS Code. Deben quedar **directamente** dentro, sin una subcarpeta en medio.

Debe quedar así:

```text
GeoanaliticaAumentadaIA
└── datos
    └── publicos
        ├── Data Points                ← la carpeta que usted crea
        │   ├── Delitos ECU.xlsx            módulos 02, 04, 05 y 07
        │   ├── Base_Delitos.RData          módulo 02
        │   ├── Data_Sociodemografica.RData módulo 02
        │   ├── Cajeros_2020.xlsx           módulo 03
        │   ├── Agencias_competencia.xlsx   módulo 03
        │   └── capa_competencia_1.csv      módulo 03
        ├── Shape File                 ← estas ya vinieron con el curso
        ├── OSM
        └── …
```

Si en Drive hay otros archivos, también puede dejarlos ahí: no estorban.

### Paso 5. Compruebe que todo está listo

En la terminal de VS Code:

```powershell
.venv\Scripts\python.exe -m geoia.verificar
```

Debe terminar con **«Entorno listo ✔»**. Si dice que falta Data Points, revise el paso 4: casi
siempre es el nombre de la carpeta o una subcarpeta de más.

### Paso 6. Abra el primer cuaderno

1. En el Explorador, abra `notebooks` → `01_introduccion.ipynb`.
2. Arriba a la derecha, en **Select Kernel** → **Python Environments**, elija el que dice
   **.venv**.
3. Ejecute las celdas de arriba abajo (`Shift+Enter`).

**¿Un mapa dice «Make this Notebook Trusted to load map»?** Pasa en Jupyter del navegador con
los cuadernos que traen resultados guardados (los de soluciones): Jupyter no muestra mapas de un
cuaderno que usted no ejecutó. Vuelva a ejecutar la celda, o use **File → Trust Notebook**, o en
la terminal (después de cada `git pull`):

```powershell
Get-ChildItem notebooks\*.ipynb | ForEach-Object { .venv\Scripts\jupyter.exe trust $_.FullName }
```

En VS Code no pasa.

### Paso 7 (opcional). La clave de Claude para el agente

Solo hace falta para el chat con el agente de IA (desde el módulo 05). En el Explorador, copie
`.env.ejemplo`, péguelo, renómbrelo como `.env` y ponga su clave de Anthropic. El archivo `.env`
**nunca** se sube a GitHub. Sin clave, todo lo demás funciona.

### Antes de cada clase: traiga las actualizaciones

Los cuadernos y presentaciones se actualizan durante el curso. Antes de cada clase, abra la
carpeta del curso en VS Code y, en la terminal:

```powershell
git pull
```

(O en la barra izquierda: ícono de **Source Control** → `…` → **Pull**.)

**Consejo para no perder su trabajo:** antes de escribir en un cuaderno, haga una copia (clic
derecho → **Copy** y **Paste** en el Explorador) y trabaje en ella, por ejemplo
`01_introduccion_mio.ipynb`. Así `git pull` nunca choca con sus cambios.

Si `git pull` se queja porque cambió un cuaderno original: guarde una copia con otro nombre,
descarte el cambio del original (Source Control → clic derecho sobre el archivo → **Discard
Changes**) y vuelva a intentarlo.

### En la clase

| Qué | Cómo |
| --- | --- |
| Seguir la presentación | En la [página de las presentaciones](https://robayomricardo95.github.io/GeoanaliticaAumentadaIA-clases/) |
| Practicar | El cuaderno del módulo, en VS Code |
| El tablero del curso | En la terminal de VS Code: `.venv\Scripts\python.exe -m streamlit run app/main.py` |
| El concurso | Desde el celular, en el enlace que da el profesor |

## Datos

- Los datos públicos (límites del INEC, OpenStreetMap, Censo 2022, ECU 911, INAMHI y otros) vienen
  en `datos/publicos/`.
- Las bases de la carpeta **Data Points** no son públicas: no están en el repositorio y se
  descargan aparte (paso 4). Detalle de cada archivo en [datos/LEEME.md](datos/LEEME.md).
- Lo que se marca **simulado** no es real.

## Presentaciones

- Cada presentación se edita en su `plantilla.html` y se arma con:
  ```bash
  python presentaciones/construir.py 01_introduccion
  ```
  El `index.html` que resulta trae dentro sus estilos e imágenes: se abre solo, sin servidor.
- Para que los participantes sigan las clases desde la web, las presentaciones armadas se publican
  en un repositorio aparte, que solo contiene eso:
  ```bash
  python scripts/publicar_presentaciones.py
  ```
- Dentro de una presentación: flechas para avanzar, `F` para pantalla completa, `Esc` para ver
  todas las láminas y `S` para las notas del expositor.
