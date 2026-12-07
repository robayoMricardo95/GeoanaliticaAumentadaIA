# Contrato: `geoia/modelos.py` (se importa como `gm`)

**Reglas comunes**:
- docstrings en español con ejemplo;
- errores con `ErrorGeoIA` y los valores válidos;
- pruebas en `tests/test_modelos.py`;
- semilla del curso en numpy, scikit-learn, xgboost, optuna y torch;
- `torch.set_num_threads(4)`;
- se reutilizan `ge.tasa_ecu911`, `ge.pesos_espaciales` y `gg.cargar_malla` sin duplicarlos;
- resultados pesados en la memoria del proceso.

| Firma | Comportamiento |
|---|---|
| `tabla_parroquias(categoria="seguridad")` | GeoDataFrame del modelo de datos (sin `rezago`, que va por pliegue) |
| `VARIABLES`, `MODELOS` | listas cerradas: variables explicativas; modelos "referencia", "bosque", "xgboost", "procesos_gaussianos", "red_neuronal", "grafo_gcn", "grafo_sage" |
| `pliegues(zonas, tipo="espacial", n=5)` | lista de (entrenamiento, prueba); "espacial" agrupa por provincia (o condado en Iowa), "aleatoria" con semilla |
| `competencia(categoria="seguridad", modelos=None, afinados=False)` | DataFrame del modelo de datos con las dos notas |
| `afinar(modelo, categoria="seguridad", pruebas=20)` | Dict del estudio de Optuna (nota espacial; la primera prueba es la configuración por defecto) |
| `explicar(modelo="xgboost", categoria="seguridad")` | importancia global (SHAP) |
| `explicar_zona(codigo_parroquia, modelo="xgboost", categoria="seguridad")` | Dict de la explicación de una zona, con advertencia "SHAP explica el modelo, no la realidad" |
| `mapa_shap(variable="rezago", ...)` | folium.Map con OpenStreetMap del aporte de una variable |
| `comparar_shap()` | importancia de random forest frente a XGBoost, lado a lado |
| `red_neuronal(...)`, `curva_aprendizaje(...)` | perceptrón en torch: predicción y curva de pérdida por época |
| `red_de_grafos(capas=1, tipo="sage", manual=False)` | GraphSAGE o GCN (torch_geometric) o la versión a mano en torch (`manual=True`), con las zonas de prueba enmascaradas |
| `riesgo_por_vecindad(codigo_parroquia)` | tasa propia, la de sus vecinas y la predicción de la red de grafos, explicadas |
| `cargar_tiendas_iowa()`, `tabla_tiendas()` | tiendas con variables (EPSG:26915 para medir); mensaje claro si faltan los datos |
| `competencia_tiendas()`, `explicar_tienda(numero_tienda)` | mismo método, validación por condado |
| `PREGUNTAS_TALLER`, `revisar(ejercicio, respuesta)` | igual que en los módulos anteriores |

## Herramientas nuevas (`geoia/tools.py`) y especialista

- `competencia_modelos(categoria="seguridad")` → texto + tabla (las dos notas y el ganador).
- `explicar_prediccion(parroquia)` → texto (la parroquia por nombre o código; aportes principales
  y advertencia).
- `riesgo_por_vecindad(parroquia)` → texto + mapa.
- Validación con pydantic y `Literal`.
- `HERRAMIENTAS_MODELOS` (3); `HERRAMIENTAS` pasa a 25.
- Especialista `"modelos_predictivos"` en `ESPECIALISTAS`; instrucciones propias.
- Demo final: `ga.demo_final(modelo_ensayo)` o una celda del cuaderno con el guion de ensayo que
  encadena 4 especialistas.

## Scripts nuevos

| Script | Opciones | Produce |
|---|---|---|
| `scripts/descargar_iowa.py` | `--anio` (2025 por defecto), `--sin-geocodificar`, `--salida` | ventas por tienda con ubicación + población por condado + `fuente.md` |

El script baja el ZIP a una carpeta temporal que se borra, resume por bloques, geocodifica con
Nominatim (1 consulta por segundo, agente de usuario genérico, reanudable si se corta) y baja la
población por condado del Censo de EE. UU.
