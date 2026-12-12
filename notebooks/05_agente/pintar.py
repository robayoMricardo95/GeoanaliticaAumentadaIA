"""Lo que comparten las tres páginas: pintar un resultado y elegir el modelo.

El motor devuelve «recetas» ({'dibujo': nombre, 'parametros': {...}}). Aquí se convierten en algo
que se ve en Streamlit: un mapa de folium, un gráfico de Altair, doce mapas de matplotlib o dos
mapas de pydeck lado a lado.
"""

import json

import pandas as pd
import streamlit as st

import motor
from geoia import agentes as ga


@st.cache_resource(show_spinner="Dibujando…")
def _dibujo(receta_en_texto: str):
    """Dibuja una sola vez cada receta (la misma receta = el mismo dibujo, para todos los usuarios)."""
    return motor.dibujar(json.loads(receta_en_texto))


def pintar(receta: dict | None, alto: int = 480) -> None:
    """Muestra el resultado de una herramienta: mapa, gráfico o tabla."""
    if not receta:
        return
    if receta.get("tabla"):                                    # el inventario: solo una tabla
        st.dataframe(pd.DataFrame(receta["tabla"]), hide_index=True, width="stretch")
        return
    resultado = _dibujo(json.dumps(receta, sort_keys=True, ensure_ascii=False))
    if resultado is None:
        return
    tipo, objeto = resultado
    if tipo == "folium":                                       # folium: la página HTML del mapa, tal cual
        st.iframe(objeto.get_root().render(), height=alto)    # HTML que arma NUESTRO código (nunca texto de la IA)
    elif tipo == "altair":
        st.altair_chart(objeto, width="stretch")
    elif tipo == "matplotlib":
        st.pyplot(objeto, width="stretch")
    elif tipo == "pydeck_doble":                               # hexágonos 3D a la izquierda, calor a la derecha
        izquierda, derecha = st.columns(2)
        izquierda.caption("⬡ Hexágonos: la altura es la cantidad")
        izquierda.pydeck_chart(objeto[0], height=alto - 40)
        derecha.caption("🔥 Calor: dónde se concentran")
        derecha.pydeck_chart(objeto[1], height=alto - 40)


def usar(herramienta, argumentos: dict) -> tuple[str, dict | None]:
    """Usa una herramienta SIN el agente (como lo haría un botón): devuelve el texto y la receta."""
    mensaje = herramienta.invoke({"type": "tool_call", "name": herramienta.name, "args": argumentos, "id": "panel"})
    return str(mensaje.content), mensaje.artifact


def insignia_modelo() -> None:
    """Dice con qué modelo se está conversando: Claude (con clave) o el de ensayo (sin clave)."""
    if ga.hay_clave():
        import os
        st.badge(f"Claude conectado · {os.environ.get('MODELO_COORDINADOR', '')}", icon="🟢", color="green")
    else:
        st.badge("Sin clave: modo demostración (sigue un guion fijo, no gasta nada)", icon="⚪", color="gray")


ETIQUETAS = {                                                  # cómo se muestran los pasos del agente
    "ver_inventario": "📚 Revisar el inventario de bases",
    "tasas_por_zona": "📊 Calcular tasas por zona",
    "tendencia_mensual": "📈 Tendencia mes a mes",
    "mapas_por_mes": "🗓️ Doce mapas, uno por mes",
    "hexagonos_y_calor": "⬡ Hexágonos y calor",
    "calor_por_mes": "🎞️ Calor que se mueve mes a mes",
    "incidentes_cerca_de": "📍 Incidentes cerca de lugares",
    "cruce_de_lugares": "✖️ Cruce de dos grupos de lugares",
}
