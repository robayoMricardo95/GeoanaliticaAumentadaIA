# Implementation Plan: Módulo 04 · Tableros en Streamlit

**Branch**: `004-tableros-streamlit` (trabajo en `master`) | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**:
- [spec.md](spec.md);
- el insumo `docs-MdRuta/modulos-04-05.md`, sección "Módulo 4";
- el pensum.

## Summary

El módulo junta lo construido en los módulos 01 a 03 en un tablero que se usa sin código.

| Parte | Qué se construye |
|---|---|
| Sección "Tablero" | Dos páginas nuevas: **Resumen**, con indicadores por provincia, y **Mapa**, con filtros en cadena provincia → cantón → parroquia, coroplético o calor, y clic en una parroquia que filtra los indicadores |
| Sección "Asistente" | La página del chat, vacía, lista para el módulo 05 |
| Memoria | Una base **SQLite** muy pequeña que guarda vistas con nombre y sobrevive al cerrar el tablero; es la antesala del 05 |
| Revisión con IA | La habilidad central es **pedir bien y revisar bien**: una función revisa cualquier página con la lista de chequeo de 6 puntos (✔/✘) y es la base del taller, donde el participante pide una página a Claude Code |
| Nube | Opcional: el autor publica una demo y deja una guía; nada depende de ella |

## Technical Context

**Language/Version**: Python 3.14.7 (Windows).

**Primary Dependencies**:
- streamlit 1.66.1 y streamlit-folium 0.27.4, que ya están;
- `sqlite3` y `ast`, que vienen con Python;
- ninguna librería nueva.

**Storage**:
- `datos/generados/vistas_tablero.sqlite`: nuevo y no se versiona;
- las cachés de los módulos 02 y 03.

**Testing**:
- pytest + AppTest + nbmake;
- las vistas se prueban en un archivo temporal;
- el clic se prueba a través del estado de la sesión.

**Target Platform**: laptops con Windows; navegador local.

**Project Type**: paquete didáctico `geoia`, con tablero Streamlit, cuaderno y presentación.

**Performance Goals**:
- cambio de filtro en menos de 5 s;
- reapertura con caché en menos de 2 s;
- revisión de una página en menos de 1 minuto.

**Constraints**:
- solo funciones de `geoia` en las páginas;
- códigos DPA como texto;
- medidas en metros solo en `geoia`;
- sin claves en el código;
- sin herramientas nuevas;
- nada se descarga en clase.

**Scale/Scope**:
- unas 12 funciones nuevas;
- 3 páginas nuevas, además de la portada y el menú actualizados;
- 3 páginas de ejemplo;
- 2 cuadernos;
- 1 presentación;
- 1 guía opcional.

No queda ningún NEEDS CLARIFICATION: todo se resolvió en [research.md](research.md), puntos R1
a R10.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.* Constitución **v4.1.0**.

| Regla | Cumplimiento | Estado |
|---|---|---|
| 2 Cinco piezas | cuaderno `04_tableros` (+ soluciones), `geoia/tablero.py`, páginas `04_resumen.py`, `04_mapa.py` y `05_asistente.py`, presentación. **Herramientas: ninguna**, según el pensum; desvío registrado en `CAMBIOS.md` | ⚠️ justificado |
| 2.1 Entrada única | `app/main.py` con `st.Page` y `st.navigation`, y las secciones Datos, Tablero, Asistente y Análisis | ✅ |
| 4 y 5 geoia y caché | las páginas solo llaman a `gb`, `go`, `gt` y `gi`; todas las lecturas con `st.cache_data`; la revisión automática lo verifica | ✅ |
| 7 Nombres | en español, en snake_case; las páginas llevan el prefijo de su módulo | ✅ |
| 8 y 9 Datos | incidentes simulados, cajeros modificados por el autor, INEC; la base de vistas guarda solo filtros | ✅ |
| 11 Sistemas de coordenadas | se dibuja en 4326; las medidas se hacen solo dentro de `geoia` (punto 4 de la lista) | ✅ |
| 14 y 15 Librerías | ninguna nueva (`sqlite3` y `ast` vienen con Python) | ✅ |
| 21.1 Solo lectura | las herramientas no tocan la base de vistas; lo comprueba una prueba | ✅ |
| 22 Sin clave | el tablero funciona completo; el Asistente solo avisa | ✅ |
| 23 a 27 Didáctica | partes A y B del insumo 4.1 a 4.4, con ganchos y lista de chequeo | ✅ |
| 29 y 30 Anteriores | no se renombra ni elimina ninguna página; la portada solo se corrige; pasan las pruebas de 01 a 03 | ✅ |
| 31 a 34 Calidad | una prueba por función, AppTest de las 3 páginas nuevas y nbmake de 8 cuadernos | ✅ |
| 37 Publicación | la guía de la nube manda las claves a los *Secrets*; el archivo SQLite no se versiona; la clave falsa del ejemplo no tiene formato real | ✅ |

**Resultado del gate**: aprobado. El único desvío (sin herramientas nuevas) lo manda el pensum
y se registra.

**Re-check después de la Fase 1**:
- los contratos cumplen;
- las páginas oficiales se revisan con la propia función de revisión, lo que obliga a cumplir
  las reglas 4, 5, 11 y 37 de forma automática.

## Project Structure

### Documentation (this feature)

```text
specs/004-tableros-streamlit/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── contracts/ (funciones_geoia.md, tablero.md)
└── tasks.md   (/speckit-tasks)
```

### Source Code (repository root)

```text
geoia/
└── tablero.py                    # NUEVO: filtros, indicadores, mapa, clic, vistas SQLite, revisión
app/
├── main.py                       # secciones Tablero y Asistente; taller si existe
├── PUBLICAR_EN_LA_NUBE.md        # NUEVO: guía opcional
├── pages/
│   ├── inicio.py                 # enlaces actualizados
│   ├── 04_resumen.py             # NUEVO
│   ├── 04_mapa.py                # NUEVO
│   └── 05_asistente.py           # NUEVO (vacía; la llena el módulo 05)
└── ejemplos/                     # NUEVO: material del cuaderno y del taller
    ├── regla_de_oro.py
    ├── pagina_mala.py
    ├── cajeros_por_institucion.py
    └── especificacion_taller.md
scripts/construir_cuaderno_04.py
notebooks/04_tableros.ipynb · 04_tableros_soluciones.ipynb
presentaciones/04_tableros/ · figuras_04.py · index.html (+ enlace)
tests/
├── test_tablero_funciones.py     # NUEVO
└── test_tablero.py               # + páginas del 04
CAMBIOS.md
```

**Structure Decision**: es la misma estructura de los módulos anteriores. `app/ejemplos/` queda
fuera del menú porque es material de clase, no del producto.

## Complexity Tracking

| Pieza adicional | Por qué | Alternativa rechazada |
|---|---|---|
| C1 Revisión automática con `ast` y AppTest | la habilidad central del módulo es revisar lo que genera la IA; sin la función, la revisión sería "a ojo" | revisar con un modelo de IA: caro, no determinista y necesita clave |
| C2 `app/ejemplos/` | AppTest necesita archivos de página reales para la regla de oro, la página mala y la de referencia | escribirlos en celdas del cuaderno: no se pueden revisar ni probar igual |
| C3 Base SQLite | pedida por el autor como antesala del módulo 05 | guardar en JSON: no enseña bases de datos |

## Pendientes

- **Enlace de Drive**: va en `datos/LEEME.md` (`TODO(ENLACE_DRIVE)`).
- **Demo en la nube**: el autor la publica desde su cuenta; es opcional.
