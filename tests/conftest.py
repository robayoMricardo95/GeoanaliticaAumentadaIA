"""Configuración común de las pruebas del curso."""

import warnings

import matplotlib
import pytest

matplotlib.use("Agg")
warnings.filterwarnings("ignore", message="Se repararon")

from geoia import SEMILLA_CURSO  # noqa: E402
from geoia import introduccion as gi  # noqa: E402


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
