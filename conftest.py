"""Configuración común de pytest para pruebas y cuadernos (``pytest --nbmake notebooks``).

Las pruebas y los cuadernos ejecutados como prueba nunca gastan en servicios de pago: se anulan
las claves de Claude y de Google antes de empezar, y los cuadernos las heredan así, vacías. Para
correr a propósito con Claude real: ``$env:GEOIA_CON_CLAVE = "1"`` antes de pytest.

``tests/conftest.py`` hace lo mismo para ``pytest tests``; este archivo cubre también la carpeta
``notebooks``, donde ese no se carga.
"""

import os


def pytest_configure(config):
    os.environ["GOOGLE_MAPS_API_KEY"] = ""
    if os.environ.get("GEOIA_CON_CLAVE") != "1":
        os.environ["ANTHROPIC_API_KEY"] = ""
