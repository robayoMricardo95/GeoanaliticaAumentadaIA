"""Configuración común de las pruebas del curso."""

import os
import warnings

import matplotlib
import pytest

matplotlib.use("Agg")
warnings.filterwarnings("ignore", message="Se repararon")

from geoia import DATOS_PUBLICOS, SEMILLA_CURSO  # noqa: E402
from geoia import introduccion as gi  # noqa: E402

#: True si el participante ya descargó Data Points desde el enlace de datos/LEEME.md.
HAY_DATA_POINTS = (DATOS_PUBLICOS / "Data Points" / "Delitos ECU.xlsx").exists()

#: Marca para las pruebas que necesitan Data Points (constitución, regla 8.1).
requiere_data_points = pytest.mark.skipif(
    not HAY_DATA_POINTS,
    reason="Descargue Data Points desde el enlace de datos/LEEME.md y póngala en "
    "datos/publicos/Data Points/",
)


#: Las pruebas no gastan ni consultan servicios externos: por defecto se anulan las claves de
#: Claude y Google (también para los cuadernos, que heredan el entorno). Para correr además las
#: pruebas con Claude real: $env:GEOIA_CON_CLAVE = "1" antes de pytest.
CON_CLAVE = os.environ.get("GEOIA_CON_CLAVE") == "1"


def pytest_configure(config):
    config.addinivalue_line("markers", "requiere_clave: necesita la clave de Claude en .env")
    os.environ["GOOGLE_MAPS_API_KEY"] = ""
    if not CON_CLAVE:
        os.environ["ANTHROPIC_API_KEY"] = ""


def requiere_clave(prueba):
    """Marca una prueba que usa Claude real; se omite salvo con GEOIA_CON_CLAVE=1 y clave."""
    from geoia.agentes import hay_clave

    motivo = "Prueba con Claude real: use GEOIA_CON_CLAVE=1 y complete .env"
    return pytest.mark.requiere_clave(
        pytest.mark.skipif(not (CON_CLAVE and hay_clave()), reason=motivo)(prueba))


@pytest.fixture(scope="session")
def provincias():
    return gi.cargar_limites("provincias")


@pytest.fixture(scope="session")
def cantones():
    return gi.cargar_limites("cantones")


@pytest.fixture(scope="session")
def parroquias():
    return gi.cargar_limites("parroquias")


@pytest.fixture(scope="session")
def semilla():
    return SEMILLA_CURSO


@pytest.fixture(scope="session")
def delitos():
    return gi.simular_delitos()


@pytest.fixture(scope="session")
def poblacion():
    return gi.simular_poblacion()
