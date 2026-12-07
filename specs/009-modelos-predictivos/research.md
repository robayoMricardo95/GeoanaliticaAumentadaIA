# Investigación (Fase 0): Módulo 09 · Machine learning, deep learning y cierre

Fecha: 2026-12-06. Medido en Windows 11 con el Python 3.14.10 de python.org, scikit-learn 1.9.1,
xgboost 3.4.1, optuna 5.0.0, shap 0.54.1, torch 2.15.0 y torch_geometric 2.8.1 (CPU), con los
datos reales. Los scripts de medición quedaron en una carpeta temporal; las cifras están aquí.

## R1. La tabla de parroquias (✔)

- **Objetivo**: la tasa de emergencias del ECU 911 por 1 000 habitantes, categoría "seguridad"
  (`ge.tasa_ecu911`, módulo 07). Abarca 1 023 parroquias de Ecuador continental con población:
  media 70,2, mediana 52,4, máximo 558,1. Predecir la media da un error de **46,6**.
- **OpenStreetMap no sirve aquí**: las capas del repositorio (UPC, hospitales, colegios, vías)
  cubren solo Quito urbano.
- **Decisión**: se usan variables con cobertura nacional:

| Variable | Origen |
|---|---|
| este y norte (km) | punto interior de la parroquia, EPSG:32717 |
| log de la población y log de la densidad | Censo 2022 y área en EPSG:32717 |
| urbana (0/1) | código DPA terminado en "50" (cabecera) |
| altura media (m) | malla SRTM del módulo 08 (o el punto más cercano) |
| distancia a la cabecera del cantón (km) | entre puntos interiores |
| rezago | promedio de la tasa de las vecinas (reina con 10 m del módulo 07), **solo con las de entrenamiento y sin la propia** |

- **Tiempo**: 8 s, sin valores vacíos.

## R2. La competencia: nota aleatoria frente a espacial (✔)

Validación con 5 pliegues: `KFold` al azar frente a `GroupKFold` por provincia (23 provincias
continentales). Son los mismos pliegues para todos los modelos.

| Modelo | Aleatoria | **Espacial** |
|---|---|---|
| XGBoost | 30,9 | **36,0** |
| Procesos gaussianos | 31,2 | 36,4 |
| Random forest | 30,8 | 36,9 |
| Red neuronal (perceptrón 32-16) | 32,9 | 38,8 |
| Referencia: promedio de las vecinas | 42,2 | 49,5 |
| Red de grafos GCN, 1 y 2 capas | 42,3 y 39,8 | 54,9 y 54,2 |
| **Red de grafos GraphSAGE, 1 capa** | — | **35,4** |
| GraphSAGE, 2 capas | — | 36,8 |

- **Se cumple SC-002**: la nota espacial es peor que la aleatoria en **todos** los modelos, entre
  5 y 15 puntos.
- **Red de grafos**:
  - **GCN** promedia a la parroquia con sus vecinas y "diluye" sus propios datos: sale peor que
    predecir la media;
  - **GraphSAGE** guarda por separado "yo" y "mis vecinas", y queda **primera**.
  - Es la lección del día: el grafo ayuda si no se olvida de la propia zona.
  - Con 2 capas no mejora: las vecinas de las vecinas ya están lejos.
- **Decisión**:
  - la red de grafos es **GraphSAGE**; GCN se muestra como el intento ingenuo;
  - el plan B escrito a mano reproduce GraphSAGE con la matriz de vecindad normalizada
    (`x·W₁ + A·x·W₂`, unas 15 líneas de torch);
  - la pérdida es el error absoluto (L1), coherente con la nota.
- **Tiempo**: unos 35 s por validación con todos los modelos; la red de grafos, 9 s los 5 pliegues.

## R3. Optuna (✔)

- XGBoost con la nota espacial y 20 pruebas (la primera es la configuración por defecto): de
  **35,8 a 35,5** en **9 s**.
- **Mejores ajustes**: profundidad 2, `min_child_weight` 17, 450 árboles y tasa 0,011. Optuna
  prefiere el modelo **más sencillo**: con la nota honesta, lo simple generaliza mejor.
- **Decisión**:
  - un estudio por modelo (random forest, XGBoost y red neuronal), 20 pruebas por defecto, con
    semilla;
  - la primera prueba es la configuración por defecto, así nunca empeora (SC-004);
  - se muestran la historia de las pruebas y la tabla antes y después.

## R4. SHAP (✔)

- `TreeExplainer` sobre XGBoost con las 1 023 parroquias: **0,3 s**. La suma de los aportes más el
  valor base reproduce la predicción con un error máximo de 0,0002 (SC-003).
- **Importancia media** (|SHAP|): rezago 14,7 · densidad 12,2 · distancia a la cabecera 11,8 ·
  población 9,8 · este 7,1 · norte 5,0 · altura 4,1 · urbana 2,5.
- **Decisión**:
  - resumen global;
  - explicación de una parroquia (en cascada);
  - mapa del aporte de una variable;
  - comparación random forest frente a XGBoost.
  - Advertencia fija en todas las salidas: "SHAP explica el modelo, no la realidad".

## R5. Iowa: ventas reales por tienda (✔, con geocodificación)

- **Fuente**: Iowa Data Hub, "Iowa Liquor Sales, 2025" (conjunto 1262). Es el registro de las
  compras de licor de las tiendas con licencia al estado, que es el mayorista.
- **Licencia**: los conjuntos anuales figuran como **CC BY 4.0** en el catálogo federal
  ([data.gov](https://catalog.data.gov/dataset/iowa-liquor-sales-2025)).
- **Descarga**: `https://idh-be.iowa.gov/api/v1/datasets/1262/rows.csv`
  - devuelve un ZIP con 5 CSV, de **652 MB** en total, en 61 s;
  - el JSON pesa 1,75 GB: no se usa;
  - la API ignora `limit`: siempre baja el año completo.
- **Contenido**:
  - **3 044 689 líneas** de factura de **2 243 tiendas** en los **99 condados**, por **520,7
    millones de dólares**;
  - ventas por tienda: mediana de 82 959 dólares; de 7 a 16,5 millones;
  - **sin coordenadas** (el formato nuevo trae dirección, ciudad, código postal y condado) y sin
    datos de personas.
- **Resumen por tienda**: 5 s con pandas por bloques. Se guarda solo el agregado (≈ 300 KB).
- **Geocodificación** (Nominatim, como en el módulo 03, 1 consulta por segundo):
  - en una muestra de 20 tiendas, **19 por dirección** y la otra por código postal: **100 %**;
  - las 2 243 tiendas tardarán unos 45 min, una sola vez;
  - los resultados son públicos (ODbL) y se guardan.
- **Población por condado**: Censo de EE. UU.,
  [`co-est2024-alldata.csv`](https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv),
  dominio público, sin clave; los 99 condados.
- **Variables de la tienda**:
  - población del condado;
  - competidores a menos de 5 km;
  - rezago (ventas medias de las 5 tiendas más cercanas, sin la propia);
  - cadena (Hy-Vee, Casey's, Fareway… según el nombre);
  - ciudad grande (más de 50 000 habitantes).
- **Objetivo**: el log de las ventas.
- **Validación espacial**: por condado. El modelo se mide en la implementación, con las tiendas
  ya geocodificadas.

## R6. Constitución

La regla 8 prohíbe "datos reales de personas o de empresas". Las tiendas de Iowa son
establecimientos reales con nombre.

**Decisión (pedida por el autor)**: enmienda **v4.6.0** de la regla 8. Se permiten datos abiertos
oficiales de otros países sobre **establecimientos**, con estas condiciones:
- con licencia abierta;
- agregados por establecimiento;
- sin datos de personas;
- preparados con un script reutilizable y su `fuente.md`;
- rotulados "real".

## R7. Tiempos y regla 16

| Operación | Medido |
|---|---|
| Tabla de parroquias | 8 s |
| Competencia completa (una validación) | ≈ 35 s |
| Optuna, 20 pruebas, XGBoost | 9 s |
| SHAP | 0,3 s |
| Red de grafos, 5 pliegues | 9 s |
| Iowa: descarga + resumen | ≈ 70 s; geocodificación ≈ 45 min (una vez, del autor) |

Todo está por debajo de 2 minutos, salvo la geocodificación, que es preparación única, como
CHIRPS en el módulo 08.
