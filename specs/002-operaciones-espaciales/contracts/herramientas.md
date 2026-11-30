# Contrato: herramientas del agente del módulo 02 (`geoia/tools.py`)

Se agregan a `HERRAMIENTAS`, junto a las 4 del módulo 01, que no cambian (regla 29). Reglas
comunes:
- funcionan dentro de `gi.solo_lectura()` (regla 21.1);
- se validan con pydantic;
- dan mensajes claros, que incluyen "descargue Data Points" si faltan los datos;
- toda cifra de incidentes dice "simulado".

| Herramienta | Parámetros | Respuesta |
|---|---|---|
| `contar_por_zona` | `nivel: Literal["provincias","cantones","parroquias","subcircuitos"]`, `provincia: str \| None`, `tipo_delito: Literal[<15 tipos>] \| None`, `cantidad: int = 10` (1–30) | tabla Markdown con las zonas de más incidentes |
| `calcular_tasa` | `tipo_delito: Literal[<15 tipos>] \| None`, `cantidad: int = 5` (1–23) | ranking de provincias por tasa por 100 000 (población INEC 2017) |
| `zona_de_influencia` | `lugar: Literal["colegios","hospitales","upc"]`, `metros: int = 300` (50–2000), `tipo_delito \| None` | "N incidentes simulados a menos de X m de un colegio en Quito urbano"; `content_and_artifact` con el mapa |
| `mostrar_mapa_incidentes` | `provincia: str`, `tipo_delito \| None`, `tipo_mapa: Literal["coropletico","puntos","grupos","calor"]` | `content_and_artifact`: resumen y `folium.Map` |

Las preguntas de evaluación se agregan a `tests/evaluacion_agente/preguntas.json`, con
`"modulo": "02"`:
- "¿Qué provincia tiene la tasa más alta de robos a personas?" → `calcular_tasa`;
- "¿Cuántos delitos hay a menos de 300 m de un colegio en Quito?" → `zona_de_influencia`;
- "¿Qué parroquias de Guayas tienen más hurtos?" → `contar_por_zona`;
- "Muéstrame el mapa de calor de Pichincha" → `mostrar_mapa_incidentes`.
