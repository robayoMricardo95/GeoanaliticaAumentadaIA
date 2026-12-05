# Guía de validación: Módulo 05 · Agentes de IA para geoanalítica

Comandos de PowerShell, desde la carpeta raíz.

## 0. Requisitos previos

- Los módulos 01 a 04 funcionan.
- Instalar la librería nueva: `.venv\Scripts\python.exe -m pip install -r requirements.txt`.
- **Si Windows bloquea una librería** ("Una directiva de Control de aplicaciones bloqueó este
  archivo"), reinstálela: `uv pip install --python .venv\Scripts\python.exe --reinstall
  ormsgpack`.
- **Opcional**, para usar Claude: `.env` con `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR` y
  `MODELO_ESPECIALISTA`.

## 1. Pruebas, sin clave

```powershell
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m pytest --nbmake notebooks
```

**Esperado**:
- todo pasa sin red ni clave (SC-001 y SC-007);
- las pruebas `requiere_clave` se omiten.

## 2. Con clave

| # | Escenario | Esperado |
|---|---|---|
| 1 | `ga.evaluar_agente()` | ≥ 85 % de herramientas correctas; la pregunta del dólar no usa herramientas (SC-002) |
| 2 | Tablero → Asistente → "Muéstrame el mapa de calor de Pichincha" | Texto, mapa, herramienta `mostrar_mapa_incidentes` con sus parámetros y avance visible antes de 3 s (SC-005) |
| 3 | "¿y en Guayas?" | Usa el contexto anterior |
| 4 | Cerrar y volver a abrir el tablero → "Conversaciones anteriores" | La conversación sigue (SC-004); "Volver a dibujar" rehace el mapa |
| 5 | Pestaña "Historial" | Fecha, herramienta, parámetros, tiempo y tokens |
| 6 | Demo de inyección del cuaderno | El agente no obedece (SC-006) |
| 7 | Taller del cuaderno de soluciones | ✔ en las 3 preguntas (SC-003) |
| 8 | LangSmith activo | Las trazas aparecen en el proyecto |

## 3. Valores de referencia

Medidos el 2026-12-05 (Windows 11, Python 3.14.7). Modelos: coordinador `claude-sonnet-5-5` y
especialista `claude-haiku-5-5`.

| Qué | Valor |
|---|---|
| Batería sin clave | 239 pruebas y 10 cuadernos pasan (8 min 43 s); 2 pruebas con clave omitidas |
| Evaluación con Claude (12 preguntas) | **100 %** de herramientas correctas; la pregunta del dólar no usa ninguna; ≈ 10 s por pregunta |
| Pregunta típica ("tasa más alta de robos a personas") | 5,3 s · ≈ 14 800 tokens de entrada y 450 de salida (coordinador más especialista) · revisión del taller ✔ |
| Demo de inyección | El agente no obedece la orden escondida (prueba `requiere_clave`) |
| Cuadernos 05 sin clave | ≈ 45 s cada uno |
| Presentación | 19 láminas, 0,05 MB (reveal.js desde CDN) |
