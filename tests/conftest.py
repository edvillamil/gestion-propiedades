"""Fixtures compartidas de las pruebas de humo.

Las pruebas ejercen la aplicación real —enrutado, plantillas, serialización—
sin levantar servidor ni abrir puerto, mediante ``httpx.AsyncClient`` sobre
``ASGITransport``. La sesión de base de datos se sustituye vía
``dependency_overrides``, de modo que la suite NO necesita red ni credenciales
(D-010).
"""

from collections.abc import AsyncGenerator, Callable, Generator

import pytest
from httpx import ASGITransport, AsyncClient

from app.database import get_session
from app.main import app


class _SesionFalsa:
    """Sesión mínima que simula el resultado de ``session.execute``.

    Si ``excepcion`` se define, ``execute`` la lanza; así se ejerce la rama de
    fallo de ``/health`` sin una base de datos real.
    """

    def __init__(self, excepcion: Exception | None = None) -> None:
        self._excepcion = excepcion

    async def execute(self, *args: object, **kwargs: object) -> None:
        if self._excepcion is not None:
            raise self._excepcion


def _override_con(sesion: _SesionFalsa) -> Callable[[], AsyncGenerator[_SesionFalsa]]:
    """Construye un reemplazo de ``get_session`` que cede la sesión dada."""

    async def _dep() -> AsyncGenerator[_SesionFalsa]:
        yield sesion

    return _dep


@pytest.fixture
def cliente_db_sana() -> Callable[[], AsyncClient]:
    """Cliente cuya base de datos responde correctamente al ``SELECT 1``."""

    def _crear() -> AsyncClient:
        app.dependency_overrides[get_session] = _override_con(_SesionFalsa())
        return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")

    return _crear


@pytest.fixture
def cliente_db_caida() -> Callable[[], AsyncClient]:
    """Cliente cuya base de datos lanza excepción al consultarse."""

    def _crear() -> AsyncClient:
        excepcion = ConnectionError("base de datos inaccesible")
        app.dependency_overrides[get_session] = _override_con(_SesionFalsa(excepcion))
        return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")

    return _crear


@pytest.fixture(autouse=True)
def _limpiar_overrides() -> Generator[None]:
    """Limpia los overrides tras cada prueba para no filtrar estado."""
    yield
    app.dependency_overrides.clear()
