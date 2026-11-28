# Registro de cambios

Formato: **fecha · módulo · qué cambió · por qué** (constitución, regla 28).

## 2026-11-26 · Módulo 01 · Creación

- **Qué cambió**: se crea el módulo 01 "Introducción a la geoanalítica con Python" y la base común del curso (`requirements.txt`, `pyproject.toml`, `python -m geoia.verificar`, portada del tablero, índice de presentaciones).
- **Por qué**: primer módulo del curso.
- **Piezas**:
  - `notebooks/01_introduccion.ipynb`;
  - `geoia/introduccion.py`;
  - `app/pages/01_introduccion.py` y la portada `app/Inicio.py`;
  - `geoia/tools.py` con 5 herramientas: `listar_provincias`, `mostrar_mapa_provincia`,
    `describir_capa`, `tabla_frecuencias` y `zonas_con_mayor_tasa`;
  - `presentaciones/01_introduccion/index.html`;
  - el comando `python -m geoia.verificar`.
- **Librerías agregadas a la lista base** (regla 15):
  - `pyogrio`: lectura y escritura de shapefile y GeoPackage;
  - `mapclassify`: necesaria para `.explore()`;
  - `ipykernel`: ejecutar el cuaderno y nbmake.
- **Datos**:
  - límites del INEC 2012 leídos de la copia local, sin descargas;
  - Meuse desde scikit-gstat;
  - población, delitos, cafeterías, estaciones y patrones **simulados** con semilla fija;
  - las figuras de la tesis con datos reales de delitos se rehicieron con datos simulados.
- **Imágenes**: el retrato y el mapa del cólera de John Snow son de dominio público y vienen de
  Wikimedia Commons; están registrados en `referencias/r/1_Introduccion/fuentes_imagenes.md`
  (regla 31, constitución v2.2.0).
- **Corrección al guion**: con las coordenadas invertidas, Quito cae en la Antártida, no en el
  océano Índico.

## 2026-11-28 · Constitución · Enmienda a v3.0.0

- **Qué cambió**: se reescribió la regla 8.
  - Ahora permite OpenStreetMap para vías y lugares de interés, y capas públicas oficiales: límites y población del INEC y subcircuitos de policía.
  - Esas capas ya están descargadas en `datos/publicos/`, y el código las lee desde ahí.
  - Los cruces entre capas se hacen por el código DPA, leído como texto.
  - Ya no se pueden usar `datos/publicos/Data Points/` ni los distritos y circuitos de SEMPLADES; se agregaron a `.gitignore` para no publicarlos.
- **Por qué**: se precisan las fuentes públicas oficiales y se prohíben sin excepción los datos reales de personas o de empresas.
- **Efecto en módulos publicados**: ninguno. El módulo 01 no usa esos datos, su población es simulada y ya lee los códigos DPA como texto (regla 29).
