# Contrato: herramientas del agente del módulo 03 (`geoia/tools.py`)

Se agregan a `HERRAMIENTAS`, después de las 8 de los módulos 01 y 02, que no cambian
(regla 29).

**Reglas comunes**:
- **Solo lectura**: funcionan dentro de `gi.solo_lectura()` (regla 21.1). Si falta la caché,
  calculan en memoria y no escriben.
- **Validación**: se validan con pydantic; un error se responde con `_mensaje_validacion`.
- **Mensajes**: son claros. Si faltan los datos, dicen "descargue Data Points".
- **Instituciones**: el nombre se compara después de normalizarlo; si no existe, el mensaje
  sugiere los más parecidos.
- **Cifras de cajeros**: siempre dicen "simulado (modificado por el autor)".

| Herramienta | Parámetros | Respuesta |
|---|---|---|
| `contar_calidad_coordenadas` | `provincia: str`, `institucion: str \| None = None` (nombre de la institución), `calidad: Literal["verde","amarillo","naranja","revisión","rojo"] \| None = None` | Tabla Markdown por color (conteo y %) del último mes. Si se da `calidad`, una frase: "En Guayas hay N puntos en naranja (calidad baja)…" |
| `estandarizar_direccion` | `direccion: str` (3–200 caracteres), `usar_ia: bool = False` | La versión limpia, las palabras útiles y los campos por reglas. Con `usar_ia=True` y clave, agrega los campos de la IA y su estado; sin clave, lo dice |
| `geocodificar_direccion` | `direccion: str`, `canton: str` (nombre o código de 4 dígitos) | El punto del catálogo, con la similitud y la decisión, o "sin resultado" con su motivo. Nunca usa Nominatim (es solo para la demo) |

Las preguntas de evaluación se agregan a `tests/evaluacion_agente/preguntas.json` con
`"modulo": "03"`:

| Pregunta | Herramienta |
|---|---|
| "¿Cuántos puntos tienen calidad baja en Guayas?" | `contar_calidad_coordenadas` |
| "Estandariza esta dirección: av. amazonas n36-152 y nnuu s/n" | `estandarizar_direccion` |
| "¿Dónde queda 10 de Agosto y Cuero y Caicedo en Quito?" | `geocodificar_direccion` |
