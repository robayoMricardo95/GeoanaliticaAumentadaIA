# Contrato: `geoia/agentes/` (se importa como `from geoia import agentes as ga`)

**Reglas comunes**:
- docstrings en español;
- errores con `ErrorGeoIA`;
- pruebas en `tests/test_agentes.py` con `ModeloEnsayo`, sin red;
- ningún nombre de modelo en el código (regla 17).

| Módulo | Firma | Comportamiento |
|---|---|---|
| `modelo.py` | `hay_clave() -> bool` | `.env` tiene `ANTHROPIC_API_KEY`, `MODELO_COORDINADOR` y `MODELO_ESPECIALISTA` |
| | `hay_langsmith() -> bool` | las 3 variables de LangSmith tienen valor y `LANGSMITH_TRACING=true` |
| | `crear_modelo(rol: Literal["coordinador","especialista"])` | `ChatAnthropic` con el modelo de `.env`; sin clave, `ErrorGeoIA` con el aviso de la regla 22 |
| | `ModeloEnsayo(guion)` | modelo de ensayo. `guion` es una lista de pasos: `("herramienta", nombre, args)` o `("responder", texto)`; se repite en ciclo |
| `almacen.py` | `herramientas_para_agente(herramientas=HERRAMIENTAS, especialista=None) -> list` | envuelve cada herramienta: guarda el resultado completo en el turno, rotula el resumen como dato y devuelve una referencia serializable |
| | `turno_nuevo() -> Turno` / `turno_actual() -> Turno` | el almacén de la pregunta en curso |
| `instrucciones.py` | `INSTRUCCIONES_AGENTE`, `INSTRUCCIONES_COORDINADOR`, `INSTRUCCIONES_ESPECIALISTA_DATOS` | texto de las instrucciones (R1) |
| `especialistas.py` | `crear_agente_unico(modelo=None, checkpointer=None)` | un agente con las 11 herramientas |
| | `crear_especialista_datos(modelo=None)` | el especialista "datos y mapas" |
| | `ESPECIALISTAS` | registro nombre → (descripción, fábrica) |
| `coordinador.py` | `crear_coordinador(modelo=None, especialistas=None, modelo_especialista=None, checkpointer=None)` | coordinador con cada especialista como herramienta |
| `chat.py` | `preguntar(agente, pregunta, conversacion, al_avanzar=None, registrar=True, ruta=None) -> Respuesta` | stream con avance, límite de pasos, errores claros y bitácora |
| | `LIMITE_PASOS` | 12 |
| `memoria.py` | `RUTA_MEMORIA` | `datos/generados/agente.sqlite` |
| | `abrir_memoria(ruta=None)` | `SqliteSaver`; si el archivo está dañado, se guarda como `.danado` y se crea otro |
| | `nueva_conversacion() -> str` | |
| | `listar_conversaciones(n=20, ruta=None) -> DataFrame` | |
| | `registrar_consulta(respuesta, ruta=None)` | |
| | `leer_bitacora(conversacion=None, n=50, ruta=None) -> DataFrame` | |
| | `mensajes_de(agente, conversacion) -> list` | |
| `evaluacion.py` | `evaluar_agente(agente=None, preguntas=None) -> DataFrame \| None` | sin clave: "pendiente" y None |
| | `revisar_respuesta(respuesta, herramienta_esperada) -> bool \| None` | ✔/✘/pendiente para el taller (R10) |

**Herramientas del agente**: siguen siendo las 11 de `geoia.tools.HERRAMIENTAS` (FR-026). Los
envoltorios del almacén no se registran como herramientas nuevas.
