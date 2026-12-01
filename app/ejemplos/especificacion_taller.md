# Especificación de ejemplo · Taller del módulo 04

> Copie este texto y péguelo en Claude Code (o en el asistente que use) para pedir la página.
> Después revísela con `gb.mostrar_revision("app/pages/04_taller_cajeros.py")`.

## Qué quiero

Una página nueva del tablero llamada **«Cajeros por institución»**, en el archivo
`app/pages/04_taller_cajeros.py`. El gerente elige una provincia y una institución, y ve qué tan
confiables son las coordenadas de sus cajeros (el semáforo del módulo 03).

## Filtros (en la barra lateral, en cadena)

1. **Provincia**: las 24 de `gi.listar_provincias()`; por defecto, Guayas.
2. **Institución**: "Todas" más las instituciones **de esa provincia**. Si cambia la provincia,
   vuelve a "Todas".

## Qué se muestra

- Tres indicadores grandes (`st.metric`): cajeros de abril de 2020, % en verde y % en rojo
  (de `gt.resumen_semaforo`).
- El mapa del semáforo con `gt.mapa_semaforo(..., mes="2020-04-01")`, dibujado con `st_folium`.
- Una tabla con el conteo por color.
- El rótulo "simulado (modificado por el autor)".

## Reglas (la lista de chequeo)

1. Leer los datos con `@st.cache_data` (por ejemplo, `gt.cargar_cajeros()`).
2. Usar **solo** funciones de `geoia`; no leer archivos ni calcular por su cuenta.
3. Códigos DPA como **texto**.
4. Nada de `to_crs`, distancias ni áreas en la página: eso vive en `geoia`.
5. Ninguna clave en el código.
6. Debe abrir sin errores y el filtro de institución debe cambiar con la provincia.
- Si falta la carpeta Data Points, mostrar el aviso con el enlace de `datos/LEEME.md`.

## El ciclo, en pequeño

Constitución (las reglas de arriba) → **especificación** (este texto) → plan (qué funciones de
`geoia` usar) → tareas → **código generado** → **revisión** con la lista → ajustes concretos
("el filtro de institución debe depender de la provincia").
