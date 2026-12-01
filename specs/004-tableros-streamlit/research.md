# Investigación (Fase 0): Módulo 04 · Tableros en Streamlit

Fecha: 2026-11-30. Revisado en Windows 11 con Python 3.14.7, streamlit 1.66.1 y
streamlit-folium 0.27.4, que ya están en `requirements.txt`.

## R1. Estructura del menú y nombres de las páginas

- **Decisión**: el menú sigue con su único archivo de entrada, `app/main.py`, armado con
  `st.Page` y `st.navigation` (regla 2.1).

  | Sección | Páginas |
  |---|---|
  | Datos | `01_introduccion.py` · `03_tratamiento.py` |
  | Tablero | `04_resumen.py` · `04_mapa.py` (nuevas) · `04_taller_cajeros.py`, solo si existe (la crea el participante en el taller) |
  | Asistente | `05_asistente.py` (nueva y vacía; la llena el módulo 05) |
  | Análisis | `02_operaciones.py` |

- **Nombres**: llevan el prefijo del módulo que las crea (regla 7). La página del chat lleva
  `05_` porque el módulo 05 la completa; así no hay que renombrarla después (regla 29).
- **Portada** (`inicio.py`):
  - enlaza todas las páginas;
  - corrige "desde el módulo 04" por "desde el módulo 05".
- **Alternativa rechazada**: la carpeta `app/paginas/` del insumo, porque choca con las reglas
  2.1 y 29.

## R2. La regla de oro y la caché, mostradas en el cuaderno

- **Problema**: Streamlit no corre dentro de un cuaderno.
- **Decisión**: se crean páginas de demostración muy cortas en `app/ejemplos/` y se ejecutan
  con `streamlit.testing.v1.AppTest`:
  - `regla_de_oro.py` lee las parroquias del INEC con caché o sin caché, según un interruptor
    del estado de la sesión;
  - el cuaderno corre la página varias veces con `app.run()` y mide el tiempo.

  Dentro del mismo proceso, `st.cache_data` conserva lo guardado entre una ejecución y la
  siguiente, como pasa en el tablero real.
- **Estado de la sesión**: un contador en `st.session_state` que sube en cada ejecución; el
  cuaderno lo lee con `app.session_state`.
- **Medida esperada**: sin caché, cada ejecución tarda lo mismo (≈ 1–2 s leyendo parroquias);
  con caché, de la segunda en adelante tarda menos de 0,1 s. El criterio es al menos 10 veces
  más rápido.

## R3. Filtros en cadena

- **Decisión**: dos funciones en `geoia/tablero.py` (importado como `gb`):
  - `opciones_cantones(provincia)`;
  - `opciones_parroquias(canton)`.

  Salen de las capas simplificadas del INEC (`gi.cargar_limites(..., simplificado=True)`) y
  devuelven `codigo` (texto) y `nombre`, ordenados por nombre.
- **En la página**: la página usa `key` en los `selectbox` y un `on_change` en la provincia
  que borra el cantón y la parroquia del estado de la sesión. Así nunca queda una combinación
  imposible (spec, Edge Cases).
- **Comprobación**: las pruebas recorren las 24 provincias y verifican que cada código de
  cantón empiece con el código de su provincia (SC-003).

## R4. Indicadores

- **Decisión**: `indicadores(provincia, canton=None, parroquia=None, tipo_delito=None) -> dict`.
  Reúne cifras que ya calculan los módulos anteriores:

  | Indicador | De dónde sale |
  |---|---|
  | Incidentes de la selección | conteo por **pertenencia declarada**, el mismo de `go.contar_por_zona` |
  | Tasa y puesto (solo provincia) | `go.tasas_por_provincia(tipo_delito)` |
  | Delito más frecuente | `go.tabla_frecuencias` |
  | % de cajeros en verde | `gt.resumen_semaforo` (siempre de la provincia y de abril de 2020) |
  | Origen | rótulo de cada cifra |

  Si la provincia no tiene población (Galápagos), la tasa es "sin población".
- **Comprobación** (SC-002): para las 24 provincias, los indicadores son idénticos a los de las
  funciones de los módulos 02 y 03.

## R5. Mapa conectado a los filtros y clic de vuelta

- **Decisión**: `mapa_tablero(provincia, canton=None, tipo_delito=None, nivel="parroquias")`
  devuelve un `folium.Map`.

  | `nivel` | Qué dibuja |
  |---|---|
  | "parroquias" | coroplético de `go.contar_por_zona("parroquias")` filtrado al cantón (o a la provincia) |
  | "subcircuitos" | lo mismo con subcircuitos |
  | "calor" | `go.mapa_de_calor` con los incidentes reparados de la selección |

  Reutiliza `go.mapa_coropletico`, que lee las capas simplificadas y deja las propiedades de
  cada zona en el GeoJSON, incluido `codigo_parroquia`.
- **El clic**: `st_folium(mapa, returned_objects=["last_active_drawing"], key=...)`.
  - Con ese parámetro, el navegador solo avisa cuando se toca una zona, no al mover o acercar
    el mapa (FR-011).
  - `parroquia_desde_clic(respuesta)` lee `respuesta["last_active_drawing"]["properties"]["codigo_parroquia"]`
    y devuelve el código o `None`. Un clic fuera de toda parroquia, o un mapa de calor, da
    `None` (Edge Cases).
- **Pruebas**: AppTest no puede hacer clic dentro de un componente, así que se prueba en dos
  partes:
  - `parroquia_desde_clic` con respuestas armadas a mano;
  - la página, poniendo la parroquia directamente en `st.session_state["parroquia_clic"]`, que
    es lo mismo que hace el clic.
- **Alternativa mencionada, no usada**: `st.pydeck_chart` tiene selección nativa, pero cambia de
  librería.

## R6. Revisión automática de páginas (lista de chequeo de 6 puntos)

**Decisión**: `revisar_pagina(ruta, provincia_prueba="Azuay") -> DataFrame` devuelve 6 filas
con `punto`, `pregunta`, `estado` (✔/✘/pendiente), `explicacion` y `lineas`. Si el archivo no
existe, todo queda "pendiente". Hay una versión que imprime: `mostrar_revision(ruta)`.

Los puntos 1 a 5 se revisan leyendo el código, con `ast` y expresiones regulares:

| Punto | ✘ si… |
|---|---|
| 1 Caché | lee datos (`read_file`, `read_excel`, `read_csv`, `cargar_*` de geoia) y no hay ninguna función con `@st.cache_data` |
| 2 Funciones del curso | no importa `geoia`, o lee archivos directamente (`gpd.read_file`, `pd.read_excel`…), o hace geoprocesos propios (`sjoin`, `overlay`, `dissolve`, `.buffer(`) |
| 3 Códigos como texto | un `codigo_*` se convierte a número (`astype(int)`, `int(codigo…)`, `dtype=int`) o se compara con un número (`codigo_provincia == 17`) |
| 4 Medidas en metros dentro de geoia | aparece `to_crs(`, `32717`, `.distance(`, `.area` o `.length` en la página |
| 5 Sin claves | hay patrones de clave de Anthropic (`sk-ant-…`), LangSmith (`lsv2_…`) o Google (`AIza…`), o un `api_key = "…"` literal. Se muestran solo los 4 primeros caracteres seguidos de "…" (FR-015) |

El punto 6 ejecuta la página:

| Punto | ✘ si… |
|---|---|
| 6 Funciona | con AppTest (timeout 180 s), la página lanza una excepción al abrirse o al cambiar a `provincia_prueba` un `selectbox` cuya etiqueta contenga "Provincia"; o si hay un `selectbox` de "Cantón" con opciones que no son de esa provincia |

**Ejemplos versionados** (en `app/ejemplos/`):
- `pagina_mala.py` tiene, a propósito, una clave **falsa** (`sk-ant-EJEMPLOFALSO123`), un
  buffer propio, un código leído como número y la lectura sin caché. No se parece a una clave
  real, para no activar los detectores de secretos.
- `cajeros_por_institucion.py` es la página de referencia del taller y pasa los 6 puntos.

**Comprobación** (SC-004): las páginas oficiales y la de referencia pasan los 6 puntos; la
página mala falla exactamente en 1, 2, 3, 4 y 5.

**Alternativa rechazada**: revisar con un modelo de IA, porque sería caro, no determinista y
necesitaría clave.

## R7. Vistas guardadas con SQLite (pequeño)

- **Decisión**: se usa `sqlite3`, que viene con Python. La base es
  `datos/generados/vistas_tablero.sqlite`, que no se sube al repositorio (`datos/generados/*`
  está en `.gitignore`). Tiene una sola tabla:

  ```sql
  CREATE TABLE IF NOT EXISTS vistas (
      nombre TEXT PRIMARY KEY, provincia TEXT, canton TEXT, parroquia TEXT,
      tipo_delito TEXT, nivel TEXT, guardada_el TEXT)
  ```

- **Funciones**, todas con un parámetro `ruta=None` que las pruebas cambian por un archivo
  temporal:

  | Función | Qué hace |
  |---|---|
  | `guardar_vista(nombre, filtros, ruta=None) -> bool` | `INSERT … ON CONFLICT(nombre) DO UPDATE`; devuelve `True` si actualizó una vista existente |
  | `listar_vistas(ruta=None) -> DataFrame` | todas las vistas guardadas |
  | `cargar_vista(nombre, ruta=None) -> dict` | valida que el cantón sea de la provincia y la parroquia del cantón; si no, `ErrorGeoIA` y la página usa los valores por defecto |

  Si el archivo no existe, se crea solo.
- **Validaciones**:
  - el nombre debe tener de 1 a 60 caracteres;
  - consultas siempre con parámetros `?`, nunca armando texto (se menciona el motivo:
    inyección SQL);
  - si el archivo está dañado (`sqlite3.DatabaseError`), se renombra a
    `.sqlite.danado`, se crea uno nuevo y se avisa.
- **Concurrencia**: cada operación abre y cierra su conexión. SQLite bloquea al escribir y la
  última escritura gana.
- **Agente**: ninguna herramienta importa estas funciones; una prueba lo verifica (FR-029).
- **Módulo 05**: el historial de conversaciones (checkpointer de LangGraph sobre SQLite) y los
  datos históricos se ven allí. Aquí solo se muestra la idea.

## R8. Taller con Claude Code

- **Especificación de ejemplo**: `app/ejemplos/especificacion_taller.md` describe la página
  "Cajeros por institución":
  - filtros: provincia y, en cadena, institución;
  - indicadores: cajeros, % en verde y % en rojo;
  - mapa: `gt.mapa_semaforo`;
  - tabla: semáforo por institución;
  - reglas: caché, solo funciones de `geoia`, sin claves.

  También muestra el ciclo de Spec Kit en pequeño.
- **Dónde va la página del participante**: `app/pages/04_taller_cajeros.py`.
  - El cuaderno sin resolver la revisa ahí y dice "pendiente" si no existe.
  - El de soluciones revisa `app/ejemplos/cajeros_por_institucion.py`, que pasa todo.
  - El menú la agrega a la sección Tablero solo si existe.
- **Sin Claude Code**: el participante puede escribirla a mano o copiar la de referencia; la
  revisión es la misma.

## R9. Nube (opcional)

- **Guía**: `app/PUBLICAR_EN_LA_NUBE.md`, marcada como opcional.
  - Streamlit Community Cloud es gratuito para repositorios públicos y se configura con
    `requirements.txt` y el archivo de entrada `app/main.py`.
  - Las claves van en los *Secrets* del servicio (`.streamlit/secrets.toml` ya está en
    `.gitignore`).
  - Sin Data Points, las páginas muestran el aviso.
  - Hay que revisar si el servicio ofrece Python 3.14; si no, se elige la versión más cercana
    al publicar.
  - Otros servicios (privados) son de pago.
- **Lo que hace el autor**: publica la demo desde su cuenta. No se automatiza nada: no hay
  credenciales en el repositorio ni pasos en las pruebas.

## R10. Cuaderno, ejercicios, presentación y pruebas

- **Cuaderno** (`notebooks/04_tableros.ipynb`), generado por `scripts/construir_cuaderno_04.py`
  con las mismas utilidades del 02 y del 03:

  | Sección | Contenido |
  |---|---|
  | 4.1 | Piezas, regla de oro (AppTest + tiempos), `session_state`, filtros en cadena, Resumen |
  | 4.2 | Mapa, clic de vuelta |
  | 4.2b | Memoria con SQLite |
  | 4.3 | Revisar con la lista (página mala frente a la buena), especificación de ejemplo |
  | 4.4 | Asistente |
  | Taller | La página de cajeros con Claude Code |
  | Cierre | Cómo abrir el tablero |

- **"Manos a la obra"** (6):
  - `CAPA`: medir la caché con otra capa;
  - `PROVINCIA`: la cadena de filtros;
  - `PROVINCIA`, `CANTON` y `NIVEL`: el mapa;
  - `PARROQUIA`: simular el clic e indicadores;
  - `NOMBRE_VISTA`: guardar y recuperar una vista;
  - `PAGINA`: revisar otra página del tablero.
- **Pruebas**:
  - `tests/test_tablero_funciones.py`, nuevo: funciones de `gb`;
  - `tests/test_tablero.py`: AppTest de Resumen, Mapa (con clic simulado, vista guardada y
    cambio de provincia), Asistente y portada, y las 11 herramientas siguen siendo 11.
- **Presentación**: `presentaciones/04_tableros/`, unas 18 diapositivas con figuras:
  - captura esquemática del menú;
  - gráfico de tiempos con y sin caché;
  - diagrama del clic de vuelta;
  - la tabla de la revisión.

  Las figuras se generan con `presentaciones/figuras_04.py`.
