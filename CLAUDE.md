# Cómo trabajar en este proyecto

Curso «Geoanalítica aumentada con IA» (SEE). La regla que manda es la constitución:
`.specify/memory/constitution.md` (v5.0.0). Léela antes de construir o rehacer un módulo.

## La regla de oro: sencillez ante todo (constitución 24 a 25.2)

El público es poco técnico. Quiere aprender **qué es** cada método, **para qué** sirve, **cuándo**
se usa y **cómo** se usa; no la lógica complicada que hay detrás.

| Pieza | Lleva | No lleva |
|---|---|---|
| **Presentación** | El qué y el porqué. La **ficha** de cada método: qué es (y de dónde viene), para qué, cuándo (y cuándo no), qué datos, cómo funciona **con una figura** y un ejemplo de juguete, limitaciones, cómo se lee el resultado | Código largo |
| **Cuaderno** | El cómo: ejemplo pequeño dibujado → todos los datos → cómo se ajusta → resultado en palabras | Definiciones repetidas (solo un recordatorio de una línea) |
| **`geoia/`** | La complejidad: preparar datos, cálculos largos, mapas largos (los usan el tablero y el agente) | — |

Antes de construir:
1. **Presupuesto de minutos** (láminas + cada sección + colchón). Duraciones: 01–03 2 h 30;
   04 2 h 15; 05 2 h 30; **06 1 h**; **07 2 h 30**; **08 5 h**; 09 2 h 30. Lo que no cabe va a `extras/` o se va.
2. El autor debe poder **leer el cuaderno en 15 a 30 minutos**.
3. Cada método, con **el ejemplo más pequeño** que lo muestra (malla 3 × 3, siete zonas, diez
   estaciones), dibujado, antes de los datos del curso.
4. **Tres niveles de resumen** (24.3), **primero con poquitos** (24.1), **código sencillo** (24.2),
   **primero se ve, después se guarda** (24.4).

Modelo a seguir: el módulo 02 (se entiende el fondo del uso de las herramientas) y el 03, más
simple todavía.

## Cómo se construye cada pieza

- Cuadernos: se generan con `scripts/construir_cuaderno_NN.py`. El autor **edita a mano** los
  cuadernos: compara con el generador antes de regenerar. Después de ejecutarlos con nbclient,
  `jupyter trust` (si no, folium pide «Make this Notebook Trusted»).
- Presentaciones: se edita `presentaciones/NN_nombre/plantilla.html` y se construye con
  `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe presentaciones/construir.py NN_nombre`.
  Tras el push, `scripts/publicar_presentaciones.py`.
- Módulo 04: pasos `.py` en `notebooks/04_tablero/` (catálogo, tablero sencillo, prompt).
- Pruebas: con `ANTHROPIC_API_KEY=""` para no gastar la clave.

## Lo que nunca se hace

- Commit o push sin que el autor lo pida.
- Subir `.env`, `.streamlit/secrets.toml`, `concurso/.streamlit/secrets.toml`, `admin/` o
  `datos/publicos/Data Points/`.
- Tocar `geoia/`, `app/`, `tests/` o `specs/` sin que el autor lo pida.
- Notas para el instructor dentro del material del alumno.
- Asumir una nube que no sea Azure.
