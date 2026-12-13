"""Lo que comparten las tres páginas: pintar un resultado y elegir el modelo.

El motor devuelve «recetas» ({'dibujo': nombre, 'parametros': {...}}). Aquí se convierten en algo
que se ve en Streamlit: un mapa de folium, un gráfico de Altair, doce mapas de matplotlib o dos
mapas de pydeck lado a lado.

🗂️ UNA RECETA, por ejemplo la de «Tasas por zona»:
    {'dibujo': 'coropletico', 'parametros': {'nivel': 'provincias', 'tipo_delito': None, …}}
   La del inventario trae además una tabla, y entonces se muestra solo la tabla:
    {'dibujo': …, 'tabla': [{'base': 'incidentes', 'qué tiene': …, 'dónde': 'Todo el país', 'filas': 140479}, …]}
"""

import json
import os

import pandas as pd
import streamlit as st

import motor
from geoia import agentes as ga


@st.cache_resource(show_spinner="Dibujando…")                 # show_spinner: el aviso mientras dibuja
def _dibujo(receta_en_texto: str):
    """Dibuja una sola vez cada receta (la misma receta = el mismo dibujo, para todos los usuarios).

    Recibe la receta como TEXTO porque cache_resource necesita algo que se pueda comparar tal cual.
    Devuelve (tipo, objeto): por ejemplo ('folium', el mapa) o ('altair', el gráfico).
    """
    receta = json.loads(receta_en_texto)                       # de texto a diccionario otra vez
    return motor.dibujar(receta)


def pintar(receta: dict | None, alto: int = 480) -> None:
    """Muestra el resultado de una herramienta: mapa, gráfico o tabla.

    receta: lo que devuelve la herramienta (ver arriba). None = no hay nada que dibujar.
    alto:   la altura del mapa, en píxeles.
    """
    if not receta:
        return

    if receta.get("tabla"):                                    # el inventario: solo una tabla
        tabla = pd.DataFrame(receta["tabla"])
        st.dataframe(
            tabla,                                             # data: la tabla que se muestra
            hide_index=True,                                   # hide_index: no muestra la columna 0, 1, 2…
            width="stretch",                                   # width: "stretch" ocupa todo el ancho
        )
        return

    receta_en_texto = json.dumps(
        receta,                                                # obj: el diccionario que se pasa a texto
        sort_keys=True,                                        # sort_keys: ordena las llaves (la misma receta = el mismo texto)
        ensure_ascii=False,                                    # ensure_ascii=False: deja las tildes como están
    )
    resultado = _dibujo(receta_en_texto)
    if resultado is None:
        return
    tipo, objeto = resultado

    if tipo == "folium":                                       # folium: la página HTML del mapa, tal cual
        pagina_html = objeto.get_root().render()               # HTML que arma NUESTRO código (nunca texto de la IA)
        st.iframe(
            pagina_html,                                       # el HTML del mapa
            height=alto,                                       # height: la altura, en píxeles
        )
    elif tipo == "altair":
        st.altair_chart(
            objeto,                                            # el gráfico
            width="stretch",                                   # width: todo el ancho
        )
    elif tipo == "matplotlib":                                 # los doce mapas, uno por mes
        st.pyplot(
            objeto,                                            # la figura
            width="stretch",                                   # width: todo el ancho
        )
    elif tipo == "pydeck_doble":                               # hexágonos 3D a la izquierda, calor a la derecha
        mapa_hexagonos = objeto[0]
        mapa_calor = objeto[1]
        izquierda, derecha = st.columns(2)
        izquierda.caption("⬡ Hexágonos: la altura es la cantidad")
        izquierda.pydeck_chart(
            mapa_hexagonos,                                    # el mapa de pydeck
            height=alto - 40,                                  # height: un poco menos, para que quepa el título
        )
        derecha.caption("🔥 Calor: dónde se concentran")
        derecha.pydeck_chart(
            mapa_calor,                                        # el mapa
            height=alto - 40,                                  # height
        )


def usar(herramienta, argumentos: dict) -> tuple[str, dict | None]:
    """Usa una herramienta SIN el agente (como lo haría un botón): devuelve el texto y la receta.

    herramienta: una de las 8 del motor, por ejemplo motor.tasas_por_zona.
    argumentos:  sus parámetros, por ejemplo {'nivel': 'provincias', 'tipo_delito': None}.
    """
    # Se le entrega a la herramienta lo mismo que le entregaría el agente: una «llamada»
    llamada = {
        "type": "tool_call",                                   # type: es una llamada a herramienta
        "name": herramienta.name,                              # name: cuál herramienta
        "args": argumentos,                                    # args: con qué parámetros
        "id": "panel",                                         # id: un nombre para la llamada (aquí cualquiera)
    }
    mensaje = herramienta.invoke(llamada)
    texto = str(mensaje.content)                               # lo que leería Claude: las cifras en palabras
    receta = mensaje.artifact                                  # lo que se dibuja (Claude no lo ve)
    return texto, receta


def insignia_modelo() -> None:
    """Dice con qué modelo se está conversando: Claude (con clave) o el de ensayo (sin clave)."""
    if ga.hay_clave():
        modelo = os.environ.get("MODELO_COORDINADOR", "")      # el nombre del modelo, si está en el .env
        st.badge(
            f"Claude conectado · {modelo}",                    # el texto de la insignia
            icon="🟢",                                         # icon: el dibujito de la izquierda
            color="green",                                     # color: el fondo
        )
    else:
        st.badge(
            "Sin clave: modo demostración (sigue un guion fijo, no gasta nada)",
            icon="⚪",                                         # icon
            color="gray",                                      # color
        )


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
