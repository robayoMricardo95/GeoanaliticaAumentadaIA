"""GeoIA con Python: funciones oficiales del curso de la Sociedad Ecuatoriana de Estadística.

Cada módulo del curso agrega sus funciones a este paquete. El cuaderno, el tablero y las
herramientas del agente usan solo estas funciones.

Regla del curso: los datos se guardan en grados (EPSG:4326) y se miden en metros (EPSG:32717).
"""

from pathlib import Path

#: Carpeta raíz del proyecto (CursoSeeDatosGeoespaciales).
RAIZ = Path(__file__).resolve().parent.parent

#: Datos públicos de solo lectura (capas del INEC, SEMPLADES y datos del autor).
DATOS_PUBLICOS = RAIZ / "datos" / "publicos"

#: Copias de trabajo que el curso genera y que se pueden borrar (no se suben a git).
DATOS_GENERADOS = RAIZ / "datos" / "generados"

#: Capas del INEC 2012 de provincias, cantones y parroquias.
CARPETA_INEC = DATOS_PUBLICOS / "Shape File" / "Provincias_Cantones_Parroquias"

#: Material de referencia del módulo 01.
REFERENCIAS_01 = RAIZ / "referencias" / "r" / "1_Introduccion"

#: Sistema para guardar y compartir datos: WGS 84, en grados.
EPSG_GUARDAR = 4326

#: Sistema para medir en metros en Ecuador: UTM zona 17 Sur.
EPSG_MEDIR = 32717

#: Semilla fija del curso para que los datos simulados salgan siempre iguales.
SEMILLA_CURSO = 2026

#: Rótulo obligatorio de todo dato simulado.
ROTULO_SIMULADO = "simulado"


class ErrorGeoIA(ValueError):
    """Error del curso: el mensaje dice qué pasó y cómo corregirlo."""


__all__ = [
    "RAIZ",
    "DATOS_PUBLICOS",
    "DATOS_GENERADOS",
    "CARPETA_INEC",
    "REFERENCIAS_01",
    "EPSG_GUARDAR",
    "EPSG_MEDIR",
    "SEMILLA_CURSO",
    "ROTULO_SIMULADO",
    "ErrorGeoIA",
]
