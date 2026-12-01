# Investigación (Fase 0): Módulo 03 · Tratamiento de datos

Fecha: 2026-11-30. Revisado en Windows 11 con Python 3.14, en el entorno del curso y con los datos
reales de `datos/publicos/`.

## R1. Lectura de `Cajeros_2020.xlsx` (sin anonimizar)

- **Lo que trae la base**:
  - 25 028 filas en 13 columnas, de enero a abril de 2020 (≈ 6 250 por mes);
  - 100 instituciones;
  - 27 formas de escribir la provincia, por ejemplo "GALÁPAGOS" y "GALAPAGOS", o " LOJA" con
    espacio al inicio;
  - las columnas tienen tildes y el archivo se lee con openpyxl.
- **Decisión**: se lee todo como texto (`dtype=str`) y las columnas pasan a snake_case:

  | Columna original | Columna nueva |
  |---|---|
  | `MES` | `mes` (fecha) |
  | `Institución` | `institucion` |
  | `N. Atmás` | `numero_cajero` |
  | `Nombre de identificación de ATM` | `nombre_cajero` |
  | `Dirección` | `direccion` |
  | `Latitud` | `latitud_original` |
  | `Longitud` | `longitud_original` |
  | demás columnas | su nombre sin tildes |

- **Sin anonimizar (decisión del autor, 30 nov)**: la base ya fue modificada por el autor, así
  que los nombres de institución se usan como vienen. Esta decisión reemplaza la anonimización
  que se había acordado antes.
- **Unificar nombres (`unificar_instituciones`)**:
  - se normaliza el nombre con `gi._normalizar_texto` y sin signos;
  - se aplica una tabla **genérica** de abreviaturas: "BCO" → "BANCO", "COOP" →
    "COOPERATIVA", "COAC"…;
  - así se juntan las variantes, como hacía el `fct_recode` del script 3.2;
  - el reporte dice cuántos registros cambió cada reemplazo (FR-006).
- **Caché**: `datos/generados/cajeros_validados_v1.gpkg`, ya validada. Está en `.gitignore`,
  como todo `datos/generados/`.
- **Alternativa rechazada**: simular una base nueva, porque el autor pidió conservar los errores
  reales.

## R2. Diagnóstico con las cinco dimensiones DAMA (§16)

- **Decisión**: `diagnosticar_calidad(tabla)` devuelve una fila por dimensión con `dimension`,
  `pregunta`, `registros`, `porcentaje` y `ejemplo`, y nunca modifica la tabla de entrada.

  | Dimensión | Regla (vectorizada) |
  |---|---|
  | completitud | coordenada vacía, `NaN` o "NO DEFINIDO" |
  | validez | texto que no es número después de quitar espacios: `\xa0`, coma decimal, coma final, dos puntos decimales, o un número sin punto decimal (más de 4 dígitos enteros) |
  | unicidad | `duplicated(["institucion", "numero_cajero", "mes"])` (registros repetidos), y aparte cuántos cajeros se repiten entre meses, que **no** es error |
  | consistencia | provincia escrita que no está en la tabla oficial, o ciudad que no es cantón de su provincia declarada |
  | exactitud | punto fuera del rango continental o fuera de su provincia declarada (se calcula con R7) |

  En la exactitud, los puntos de Galápagos van aparte, como caso especial (R7, paso 0).
- **Fechas**: `pd.to_datetime(mes)`; los filtros comparan fechas (`mes >= "2020-03-01"`), no
  texto. Es la corrección que pide §16.
- **"EMESRALDAS"**: el cuaderno lo muestra en una celda. Al cruzar contra la tabla oficial, ese
  error tipográfico aparece en la lista de lo que "no cruza".

## R3. Provincia y ciudad contra la tabla oficial de cantones del INEC

- **Decisión**:
  1. La provincia escrita se resuelve con `gi._resolver_provincia`, que ya normaliza tildes y
     espacios. Así se pasa de 27 escrituras a 24 códigos, más un reporte de lo que no cruza.
  2. La ciudad se normaliza y se busca primero entre los cantones de **su** provincia
     (`cargar_limites("cantones")`, por nombre).
  3. Si no está ahí, se busca en todo el país. Si aparece en otra provincia, la fila se marca
     "provincia inconsistente" con la corrección propuesta. Ejemplo: Cayambe pertenece a 17
     (Pichincha), no a 10 (Imbabura).
  4. El código del cantón (`codigo_canton`, 4 dígitos, texto) queda en la tabla. Lo usa la
     geocodificación por catálogo (R9).
- **Diccionario corto de sinónimos de ciudad**: por ejemplo "STO DOMINGO" → "SANTO DOMINGO".
  Es visible en el código y cuenta cuántos registros cambió (FR-006). No contiene nombres de
  instituciones.

## R4. Limpieza de direcciones (§17, pasos 1 a 3)

- **`limpiar_direccion(texto)`** sigue el código del insumo:
  - mayúsculas;
  - quita las marcas NFD salvo la tilde de la Ñ, así que conserva la Ñ;
  - quita `\bS/?N\b` y los signos `[.,;:#\-/()]`;
  - deja espacios simples.

  Si recibe `None` o `NaN`, devuelve `""`.
- **`palabras_direccion(texto)`**:
  - limpia y parte en palabras;
  - quita las palabras vacías;
  - devuelve una lista.
- **Palabras vacías**:
  - las 1 174 de `datos/publicos/StopWords/CustomStopWords.xlsx` (columna `Palabra`, en
    minúsculas con tildes), normalizadas igual que las direcciones;
  - más una lista corta propia, visible en el código: SECTOR, UBICADO, UBICADA, FRENTE, JUNTO,
    DIAGONAL, MZ, MANZANA, LOCAL, PB, PISO, EDIFICIO, CC, CENTRO, COMERCIAL, HIPOTECARIA,
    AGENCIA, ESQUINA, ENTRE, VIA, AV, AVENIDA, CALLE, Y, E;
  - se descarta toda palabra que tenga un dígito, para no borrar números de casa (como el
    script 3.3).
- **Cache**: la lista se lee una vez (`functools.lru_cache`).

## R5. Similitud y escala (§17, paso 4)

- **Decisión**: `CountVectorizer` con estas opciones:
  - `token_pattern=r"(?u)\b\w+\b"`, para que cuenten los números y las letras sueltas como
    "N36";
  - `lowercase=False`;
  - `preprocessor=None`;
  - `analyzer` aplicado sobre `" ".join(palabras_direccion(x))`.

  La similitud se calcula con `cosine_similarity` de scikit-learn 1.9.1, que ya está en
  `requirements.txt`.
- **`similitud_direcciones(a, b)`**:
  - con dos textos, devuelve un número entre 0 y 1;
  - con dos listas del mismo largo, devuelve un arreglo par a par.
- **`clasificar_similitud(valor)`**:
  - usa `pd.cut` con `bins=[-inf, .20, .30, .40, .50, inf]`, `right=False`, así los límites
    son inclusivos por abajo: 0,20 es "existen problemas" y 0,50 es "aprueba";
  - si la dirección no tiene palabras útiles, devuelve "sin dirección".

  Así queda corregido el `which` del script 3.3.
- **`par_mas_parecido(tabla, grupo="codigo_subcircuito")`**:
  - para cada fila, busca la más parecida **dentro de su grupo**, sin compararse consigo misma
    ni con el mismo cajero de otro mes;
  - si no hay subcircuito, usa `codigo_canton`;
  - es vectorizado por grupo: una matriz de similitud por subcircuito. Los grupos más grandes
    tienen menos de 300 direcciones únicas, así que tarda menos de 2 s.
- **Alternativa rechazada**: `rapidfuzz`, por decisión del autor del 30 nov.

## R6. Estandarización con IA, opcional (§18)

- **Proveedor**: la regla 17 de la constitución v4 manda solo Claude. Se usa
  `langchain_anthropic.ChatAnthropic(model=os.environ["MODELO_ESPECIALISTA"], temperature=0)`
  con `.with_structured_output(DireccionPorCampos)`. `DireccionPorCampos` es un modelo pydantic
  con estos campos, todos texto y opcionales:
  - `calle_principal`;
  - `numero`;
  - `interseccion`;
  - `referencia`;
  - `canton`.

  El insumo menciona OpenAI y `PROVEEDOR_LLM`, pero la constitución v4 los quitó. Queda
  corregido en la spec.
- **Sin clave**: si falta `ANTHROPIC_API_KEY` o `MODELO_ESPECIALISTA` (las revisa
  `hay_clave_ia()`, que es nueva y lee `.env` con python-dotenv), la función lanza
  `ErrorGeoIA("Falta la clave…")`. El cuaderno la captura,
  muestra el aviso y sigue. Las pruebas usan un modelo falso que se inyecta con el parámetro
  `modelo=`.
- **Validación para "no inventar"**: cada campo no vacío se limpia con `limpiar_direccion` y
  todas sus palabras deben estar en la dirección original limpia. Antes de comparar se expande
  una tabla corta de abreviaturas: AV ↔ AVENIDA, CALLE, NNUU ↔ NACIONES UNIDAS. Si una palabra
  no está, el estado es "para revisión" y no se rellena nada.
- **Instrucción al modelo**: "devuelve solo lo que está escrito; deja vacío lo que no está; no
  completes números ni intersecciones".
- **Reglas para comparar** (`separar_campos(texto)`, sin IA):
  - número: el patrón `\b[NSEO]?\d+[A-Z]?-\d+\b`;
  - intersección: lo que sigue a " Y " o " E ";
  - referencia: lo que sigue a FRENTE, JUNTO, DIAGONAL, DONDE o A LADO;
  - calle principal: lo que queda.
- **Muestra con respuesta conocida**: la genera `muestra_direcciones(n=30, semilla=2026)` como
  **datos simulados** (regla 9, semilla fija):
  - toma pares de calles de `datos/publicos/OSM/vias` que se cruzan en Quito urbano, con su
    nombre;
  - les agrega número, intersección y referencia de listas cortas;
  - luego las "desordena": minúsculas, "S/N", tildes, abreviaturas y referencias tipo "donde
    era…".

  La versión limpia es la respuesta correcta. Se rotula "simulado".
- **Acierto**: el porcentaje de campos iguales a la respuesta después de normalizar, por método
  (reglas o IA), en una tabla. Con 30 direcciones y sin paralelismo se mantiene bajo 2 minutos.
  Se mide la duración.
- **Alternativas rechazadas**:
  - usar direcciones de Data Points como muestra: no hay versión correcta conocida y no se
    pueden publicar;
  - pedir JSON libre: es más frágil que la salida estructurada.

## R7. Semáforo de calidad de coordenadas (§19)

**Paso 0: leer el número.** `convertir_coordenada(serie)` hace esto:
1. quita `\xa0` y los espacios;
2. quita la coma final;
3. cambia la coma decimal por punto;
4. el texto "NO DEFINIDO" o el vacío pasan a `NaN`;
5. el resto se convierte con `pd.to_numeric(errors="coerce")`.

El texto original queda intacto en `latitud_original` y `longitud_original`.

**Pasos de `validar_coordenadas(tabla, imputar=False)`.** Todos son vectorizados, sin bucles por
provincia. Cada paso trabaja solo con los registros que aún no tienen calidad:

| Paso | Regla | Calidad |
|---|---|---|
| 0 Galápagos | provincia declarada "20" y punto dentro del polígono 20 | alta, con `nota="Galápagos: fuera del rango continental a propósito"` |
| 1 Rango | `RANGO_CONTINENTAL`: lat −5,016 a 1,682; lon −81,084 a −75,187 | — (filtro) |
| 2 Provincia | `gpd.sjoin(puntos, provincias, predicate="within")`: provincia detectada = declarada | **alta** |
| 3 Herencia | mediana de lat/lon de los registros "alta" del mismo `id_cajero` (institución + número); el punto heredado debe caer en la provincia declarada; la dispersión (desvío en metros, EPSG:32717) se guarda en `dispersion_m` | **media (herencia)** |
| 4 Distancia | en EPSG:32717, `distance` del punto al polígono declarado ≤ 100, 150 o 200 m (se toma el menor umbral que cumple) | **media (distancia 100/150/200)** |
| 5 Corrección | todas las versiones a la vez: `corregir_latitud` × `corregir_longitud`; se queda la combinación que cae en la provincia declarada | **baja**; si hay ≥ 2 coordenadas distintas válidas: **ambigua** |
| 6 Nada | — | **sin corregir** |
| 7 Imputar (opcional) | `imputar=True`: `representative_point()` de la provincia declarada, solo para los "sin corregir" sin coordenadas | **imputada** |

- **Galápagos**: la regla "-7X / -8X" no sirve para Galápagos (78 registros). Por eso no se
  corrige allí: si el punto no cae en el polígono 20, queda "sin corregir" con la misma nota.
- **`corregir_latitud(valor)`**:
  - quita el signo y los puntos y deja los dígitos *d*;
  - genera 10 versiones: `d0.d1…`, `0.d`, `0.0d`, `0.00d` y `0.000d`, cada una con y sin signo
    menos, como los 10 bloques del script 3.2;
  - devuelve una matriz *n × 10*;
  - las versiones fuera del rango quedan en `NaN`.
- **`corregir_longitud(valor)`** sigue la regla del script: "-" + dos primeros dígitos + "." +
  el resto. Devuelve 2 versiones: la corregida y la original, si ya era válida.
- **Prueba de provincia de las versiones**: se hace sobre el arreglo aplanado *n × 20* con
  `shapely.contains(poligono_declarado, puntos)`, en una sola llamada.
- **Color** (constante `SEMAFORO`):

  | Calidad | Color |
  |---|---|
  | alta | verde |
  | media (herencia) y media (distancia …) | amarillo |
  | baja | naranja |
  | ambigua | "revisión", morado |
  | sin corregir | rojo |
  | imputada | "imputada", gris |

  `puntos_para_analisis(tabla)` excluye rojo, revisión e imputada (FR-020).
- **Subcircuito**: `asignar_subcircuito(validados)` hace un solo
  `sjoin(..., predicate="within")` con `go.cargar_subcircuitos()` para los verdes, amarillos y
  naranjas. Se agregan `codigo_subcircuito` y `nombre_subcircuito` (FR-022).
- **Desempeño**: con 25 028 puntos, el `sjoin` contra 24 provincias tarda pocos segundos. La
  corrección se aplica a menos de 400 filas. El total esperado es menos de 15 s; después se usa
  la caché.

## R8. Comparación con la calidad calculada en R (FR-021, SC-002)

- **Cruce**: `capa_competencia_1.csv` (12 434 filas, solo enero y febrero) se une a los cajeros
  por (`mes`, `institucion`, `numero_cajero`) con la institución unificada igual en los dos lados. Medido: cruzan 12 418 de 12 420
  filas (al principio, sin unificar las tildes, solo cruzaban 10 536). Se compara solo sobre
  los emparejados (decisión del autor, 30 nov).
- **Equivalencias**:

  | Calidad en R | Calidad en Python |
  |---|---|
  | alta | alta |
  | medio.herencia | media (herencia) |
  | medio.bajo.union.no.lat.lon | media (herencia) |
  | media (distancia N) | igual |
  | bajo.* | baja |
  | No.corregida y No.corregida.sin.geo | sin corregir |

- **`comparar_con_r()`** devuelve la matriz de confusión y el porcentaje de coincidencia. Las
  diferencias esperadas se explican en el cuaderno:
  - la mediana en lugar del promedio;
  - los "ambiguos", que R resolvía en silencio;
  - Galápagos;
  - el "EMESRALDAS".
- **Meta**: al menos el 95 % de coincidencia sobre las filas cruzadas.

## R9. Geocodificación: catálogo local y demo con Nominatim

- **Catálogo** (`catalogo_geocodificacion()`):
  - se arma con los cajeros de calidad **alta**, una fila por `id_cajero` (el mes más reciente);
  - columnas: `direccion_limpia`, `codigo_canton` y `geometry`;
  - sin internet y siempre igual.
- **`geocodificar(direcciones, codigo_canton, metodo="catalogo")`**:
  - busca el par más parecido (R5) entre las direcciones del catálogo del **mismo cantón**;
  - si la similitud es de 0,50 o más, devuelve ese punto con `metodo="catálogo"` y la
    similitud;
  - si no, devuelve `resultado="sin resultado"` con el motivo, sin punto;
  - nunca usa el centroide.
- **Demo con Nominatim** (`geocodificar_nominatim(direcciones, usar_guardado=True)`):
  - usa `geopy.geocoders.Nominatim` con `user_agent="curso-geoia-python"`, un nombre genérico
    sin datos personales;
  - consulta con `RateLimiter(min_delay_seconds=1)`, `country_codes="ec"` y un máximo de 20
    direcciones; si se pasa de 20, da `ErrorGeoIA`;
  - las direcciones son simuladas, de `muestra_direcciones`, con cruce real de calles OSM. El
    punto verdadero es la intersección de las dos vías, así que se mide la distancia en metros
    del resultado a la verdad;
  - los resultados se guardan en `datos/publicos/Nominatim/demo_nominatim.csv`, con su
    `fuente.md` (ODbL, © colaboradores de OpenStreetMap). Se **versionan**: son datos públicos
    sobre direcciones simuladas;
  - sin internet, o con `usar_guardado=True`, que es el valor por defecto en clase y en las
    pruebas, se lee el archivo y se avisa;
  - el autor lo genera una vez con `scripts/demo_nominatim.py`.
- **Google**: descartado. Es de pago, pide clave y sus términos limitan guardar los resultados.
  La clave del script 3.1 ya se borró del historial (30 nov). Las columnas `lon` y `lat` de
  `Agencias_competencia.xlsx` salieron de Google, así que **no** se usan como verdad. De esa
  base solo se usa `dir_clean` como ejemplo de dirección ya limpiada en R.
- **geopy 2.5.0**: Python puro y compatible con 3.14. Se fija en `requirements.txt` y se
  justifica en `CAMBIOS.md` (regla 14, FR-033).

## R10. Puente con el módulo 02: abrir la caja negra

- **`explicar_reparacion(provincia=None)`**:
  - usa `go._leer_delitos_ecu` y `go.homologar_pertenencia` y aplica, paso a paso, la misma
    lógica de `go.reparar_coordenadas`;
  - devuelve, por incidente:
    - `divisor_latitud` y `divisor_longitud` (10^k elegido);
    - `versiones_validas_latitud` (cuántas caen en Ecuador);
    - `versiones_en_provincia` (cuántas caen en la provincia declarada);
    - `estado_coordenadas`.
- **Comprobación**: el porcentaje de "reparada" debe ser exactamente el del módulo 02
  (99,65 %, SC-004). La prueba compara las dos columnas `estado_coordenadas`, fila por fila.
- **Lo que enseña**:
  - `reparar_coordenadas` se queda con la **primera** versión en la provincia. El semáforo, en
    cambio, marca "ambigua" si hay dos. Se cuentan los incidentes que serían ambiguos;
  - por qué hay incidentes sin subcircuito: "S/D" en la base, o un nombre que no cruza;
  - por qué contar por pertenencia y por ubicación difiere (`go.comparar_conteos`).

## R11. Ejercicios y taller

- **"Manos a la obra"** (6), con el mismo formato del módulo 02:
  - §16: una provincia y una dimensión, con tabla y ejemplos;
  - §17: dos direcciones propias, con similitud y decisión, más el par más parecido en un
    subcircuito;
  - §18: una dirección propia con reglas, y con IA si hay clave;
  - §19a: una dirección y un cantón para geocodificar contra el catálogo, con mapa;
  - §19b: una provincia y una institución, con mapa por semáforo;
  - puente 02: una parroquia, con los incidentes por divisor elegido.
- **Taller** "¿Cuánto le creemos a los cajeros de Guayas?" (5 preguntas con revisión y 1
  abierta):
  1. registros de Guayas con coordenada no válida (validez);
  2. puntos verdes en Guayas;
  3. porcentaje de amarillo + naranja;
  4. institución con más rojos;
  5. número de pares "aprueba" en un subcircuito dado.
  6. (abierta) mapa y recomendación.
- **Revisión**: `gt.revisar(ejercicio, respuesta)`, con el mismo comportamiento que
  `go.revisar`. Para no duplicar código se extrae un ayudante privado `go._revisar_con(...)` y
  `go.revisar` lo usa. Su firma y su comportamiento no cambian (regla 29); se registra en
  `CAMBIOS.md`.
- **Cuaderno de soluciones**: lo genera `scripts/construir_cuaderno_03.py . soluciones`, igual
  que en el 02.

## R12. Tablero, herramientas y presentación

- **Página** `app/pages/03_tratamiento.py`, sección **Datos**:
  - controles: provincia, institución ("Todas") y mes (último por defecto);
  - el mapa muestra un mes para no repetir cajeros, con ≤ 2 100 puntos por provincia,
    dibujados con `CircleMarker` vía `GeoJson`;
  - resumen por color;
  - campo de dirección: versión limpia, par más parecido del catálogo y decisión.
- **Herramientas** (se suman a las 8), las tres de solo lectura y validadas con pydantic:
  - `contar_calidad_coordenadas(provincia, institucion=None)`;
  - `estandarizar_direccion(direccion, usar_ia=False)`;
  - `geocodificar_direccion(direccion, canton)`.

  Hay 3 preguntas nuevas de evaluación.
- **Presentación**: `presentaciones/03_tratamiento/` con:
  - `figuras_03.py`: semáforo nacional, matriz Python vs R, ejemplo de versiones de latitud y
    similitud;
  - unas 20 diapositivas: 6 de ejercicios y 1 de taller;
  - meta: < 5 MB.

## R13. Correcciones al material en R (§17, §19, §20)

Cada corrección aparece en el cuaderno (sección "Del material en R") y en las notas del
expositor:

| Script | Error | En Python |
|---|---|---|
| 3.1 | clave de Google en el código | `.env`; Google descartado |
| 3.2 | "EMESRALDAS" | tabla oficial |
| 3.2 | fechas como texto | `to_datetime` |
| 3.2 | 10 bloques de latitud | matriz de versiones |
| 3.2 | promedio | mediana |
| 3.2 | imputación al centroide sin marca | "imputada" y excluida |
| 3.2 | "RUMIÑAHUI" → "RUMINAHUI" | se conserva la Ñ |
| 3.2 | bucle por provincia | `sjoin` |
| 3.3 | doble `chartr` | una sola normalización |
| 3.3 | valores fijos `i = 122`… | funciones sin estado |
| 3.3 | `2:n-1` | rangos explícitos |
| 3.3 | `which` mal combinado | `pd.cut` |
| 3.3 | bucle por subcircuito | `sjoin within` |
