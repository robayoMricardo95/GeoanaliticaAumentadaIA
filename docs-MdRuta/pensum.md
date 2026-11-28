# Pensum de GeoIA con Python (orden vigente, 28 nov 2026)

10 clases de 2 horas. Orden ajustado: Tratamiento de datos sube al puesto 3 para cerrar un primer bloque completo (módulos 1–3: qué es un dato espacial, qué se le puede hacer y cómo dejarlo limpio). Streamlit pasa al 4 y Agentes al 5. Del 6 al 10 no cambia.

| N.º | Módulo | Contenido | Herramienta nueva para el agente | Antes |
|---|---|---|---|---|
| 01 | Fundamentos de datos espaciales | Puntos, líneas y polígonos; sistemas de coordenadas y proyecciones; lectura de capas oficiales y primeros mapas | Lectura y chequeo de capas | 1 |
| 02 | Datos y operaciones espaciales | Incidentes simulados, vías y parroquias; uniones espaciales, conteo y agregación por territorio (tasas por 100 000); buffers, intersecciones y disolución; mapas coropléticos, de puntos y de calor | contar_por_zona, calcular_tasa, zona_de_influencia, mapas | 2 |
| 03 | Tratamiento de datos | Errores, nulos y duplicados; estandarización de direcciones con reglas y con IA; geocodificación y validación de coordenadas | diagnosticar_calidad, limpiar y geocodificar direcciones | 5 |
| 04 | Tableros en Streamlit | Estructura de la app (páginas, secciones, filtros); mapas interactivos conectados a filtros; tablero creado con Claude Code | Ninguna: arma app/main.py y deja lista la página del chat | 3 |
| 05 | Agentes de IA para geoanalítica | Qué es un agente; agente que consulta y genera mapas; coordinador y especialistas; chat del tablero; LangSmith y seguridad | Coordinador y especialista de datos y mapas | 4 |
| 06 | Accesibilidad y cobertura | Red vial; ruta más corta; isócronas; población cubierta y zonas desatendidas | ruta_mas_corta, isocrona, poblacion_cubierta, zonas_desatendidas | 6 |
| 07 | Estadística espacial | Escala y autocorrelación; pesos espaciales; I de Moran; LISA y Getis-Ord; HDBSCAN | moran_global, zonas_calientes, clusters_puntos | 7 |
| 08 | Geoestadística | Tendencia y estacionariedad; variograma; kriging; regresión kriging | variograma, predecir_en_punto, mapa_kriging | 8 |
| 09 | Machine learning espacial | Variables de vecindario y rezago espacial; random forest y XGBoost; validación cruzada espacial; SHAP | entrenar_modelo_riesgo, predecir_riesgo, explicar_prediccion | 9 |
| 10 | Deep learning y cierre | Redes neuronales e hiperparámetros; redes neuronales de grafos; demo final del producto | comparar_modelos, riesgo_por_vecindad | 10 |

## Cómo se conectan

- Los módulos 1–3 construyen las funciones de `geoia/`.
- El módulo 4 las muestra en el tablero; el 5 las pone en manos del agente.
- Del 6 al 10, cada módulo agrega funciones a `geoia/`, una página al tablero y herramientas a un especialista del agente (datos y mapas, estadística espacial, predicción).

## Stack

Python 3.14 en Windows; dependencias en `requirements.txt` instaladas con pip. Tablero en Streamlit. Agentes con LangChain (`create_agent`), LangGraph y LangSmith, con la API de Claude. Detalle en la constitución.

## Insumos (documentos de contenido)

Cada uno sigue el formato A · Para la charla / B · Para el expositor. En el repositorio van en la carpeta `docs-MdRuta/`, junto con este pensum:

- docs-MdRuta/pensum.md ← este archivo
- docs-MdRuta/modulos-01-03.md ← documento "Módulo 01 — Introducción a la geoanalítica con Python"
- docs-MdRuta/modulos-04-05.md ← documento "Módulos 4 y 5 — Tableros y agentes de IA para geoanalítica"
- docs-MdRuta/modulos-06-10.md ← documento "Módulos 6 a 10 — Análisis espacial avanzado con Python"

## Notas

- Enganche: como los agentes pasan al módulo 05, el módulo 01 abre y cierra con una demo en vivo del producto final.
- Las tasas por 100 000 habitantes y los tres tipos de datos espaciales (Cressie) se enseñan en el módulo 02; en el 01 solo un adelanto.
- Pendiente: confirmar con la SEE el cambio de orden del sílabo.
- Flujo con Spec Kit: la constitución es única; especificación, plan, tareas e implementación se hacen módulo por módulo, en este orden. Antes, una lectura general de los tres insumos para que Claude Code entienda el producto completo.
