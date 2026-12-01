# Guía de validación: Módulo 04 · Tableros en Streamlit

Comandos de PowerShell, desde la carpeta raíz, en Windows con Python 3.14 y `.venv` activo.

## 0. Requisitos previos

- Los módulos 01 a 03 están instalados y sus pruebas pasan.
- `datos/publicos/Data Points/` está descargada (enlace en `datos/LEEME.md`).
- No hace falta clave de IA.

## 1. Pruebas

```powershell
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m pytest --nbmake notebooks
```

**Esperado**:
- pasa todo: los 8 cuadernos y las pruebas de los módulos 01 a 04 (SC-006);
- los cuadernos tardan menos de 10 minutos en total.

## 2. El tablero

```powershell
.venv\Scripts\streamlit.exe run app/main.py
```

| # | Escenario | Resultado esperado |
|---|---|---|
| 1 | Menú | Secciones Datos, Tablero, Asistente y Análisis, con sus páginas |
| 2 | Resumen → Guayas | Las 4 métricas iguales a las de los módulos 02 y 03 (SC-002) |
| 3 | Resumen → Galápagos | La tasa dice "sin población" |
| 4 | Mapa → Pichincha → Azuay | La lista de cantones cambia y la parroquia elegida se borra (SC-003) |
| 5 | Mapa → clic en una parroquia | Métricas y tabla de esa parroquia; "Ver todo" vuelve atrás |
| 6 | Mapa → mover o acercar el mapa | La página no se vuelve a ejecutar |
| 7 | Mapa → "Guardar esta vista" → cerrar y volver a abrir | La vista sigue en "Mis vistas" (SC-008) |
| 8 | Asistente | Aviso del módulo 05; ninguna consulta externa |
| 9 | Cada cambio | Menos de 5 s (SC-001) |

## 3. Revisión automática

```powershell
.venv\Scripts\python.exe -c "from geoia import tablero as gb; gb.mostrar_revision('app/pages/04_mapa.py')"
.venv\Scripts\python.exe -c "from geoia import tablero as gb; gb.mostrar_revision('app/ejemplos/pagina_mala.py')"
```

**Esperado**:
- la página oficial da ✔ en los 6 puntos;
- la página mala da ✘ en los puntos 1 a 5, y la clave se muestra cortada (`sk-a…`) (SC-004 y
  SC-005).

## 4. Nube (opcional)

Seguir `app/PUBLICAR_EN_LA_NUBE.md`. Ninguna prueba depende de esto.

## 5. Valores de referencia

Medidos el 2026-12-01 (Windows 11, Python 3.14.7):

| Qué | Valor |
|---|---|
| Leer las parroquias sin caché | ≈ 0,70 s en cada ejecución |
| Con `@st.cache_data` | 1.ª ≈ 0,8 s; siguientes ≈ 0,05 s (≈ 15 veces más rápido) |
| Indicadores de Pichincha | 38 131 incidentes · tasa 1 246,1 (puesto 1 de 23) · robo a personas · 97,5 % de cajeros en verde |
| Indicadores de Guayas | 35 648 · 847,2 (puesto 6) · robo a personas · 97,5 % |
| Clic en la parroquia Quito (170150) | 29 454 incidentes |
| Mapas del tablero (parroquias, subcircuitos, calor) | ≈ 1 s cada uno |
| Revisión de una página | 0,2–8 s (la primera carga de Resumen es la más lenta) |
| Página mala | ✘ en los puntos 1 a 5, ✔ en el 6; la clave se muestra como `sk-a…` |
| Cuadernos 04 | ≈ 24 s y 26 s |
| Presentación | 14 diapositivas, 0,11 MB |
