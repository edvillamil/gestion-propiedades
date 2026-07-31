"""Fixtures compartidas de las pruebas de humo.

Las pruebas ejercen la aplicación real —enrutado, plantillas, serialización—
sin levantar servidor ni abrir puerto, mediante ``httpx.AsyncClient`` sobre
``ASGITransport``. La sesión de base de datos se sustituye vía
``dependency_overrides``, de modo que la suite NO necesita red ni credenciales
(D-010).
"""

import uuid
from collections.abc import AsyncGenerator, Callable, Generator, Sequence

import pytest
from httpx import ASGITransport, AsyncClient

from app.database import get_session
from app.main import app
from app.modules.propiedades.models import EstadoPropiedad
from app.modules.propiedades.schemas import PropiedadCard


class _ResultadoFalso:
    """Resultado mínimo: solo expone ``all()`` con las filas dadas.

    Cubre lo que ``contar_por_estado`` necesita del objeto ``Result`` sin
    depender de SQLAlchemy. ``/health`` ignora el valor de retorno de
    ``execute``, así que este resultado le es transparente.
    """

    def __init__(self, filas: Sequence[tuple[EstadoPropiedad, int]]) -> None:
        self._filas = filas

    def all(self) -> Sequence[tuple[EstadoPropiedad, int]]:
        return self._filas


class _SesionFalsa:
    """Sesión mínima que simula el resultado de ``session.execute``.

    Si ``excepcion`` se define, ``execute`` la lanza; así se ejerce la rama de
    fallo de ``/health`` y la degradación del dashboard sin una base real. En
    otro caso devuelve ``filas`` (conteos por estado) como resultado.
    """

    def __init__(
        self,
        excepcion: Exception | None = None,
        filas: Sequence[tuple[EstadoPropiedad, int]] = (),
    ) -> None:
        self._excepcion = excepcion
        self._filas = filas

    async def execute(self, *args: object, **kwargs: object) -> _ResultadoFalso:
        if self._excepcion is not None:
            raise self._excepcion
        return _ResultadoFalso(self._filas)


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


# Conteos conocidos por estado para el render de la Home con datos reales
# (spec 005): 7 disponibles y 3 rentadas. El servicio de dashboard los compone.
_CONTEOS_DEMO: tuple[tuple[EstadoPropiedad, int], ...] = (
    (EstadoPropiedad.DISPONIBLE, 7),
    (EstadoPropiedad.RENTADA, 3),
)


@pytest.fixture
def cliente_db_con_conteos() -> Callable[[], AsyncClient]:
    """Cliente cuya base devuelve conteos conocidos por estado (7 y 3)."""

    def _crear() -> AsyncClient:
        sesion = _SesionFalsa(filas=_CONTEOS_DEMO)
        app.dependency_overrides[get_session] = _override_con(sesion)
        return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")

    return _crear


def hacer_card(
    *,
    id: uuid.UUID | None = None,
    titulo: str = "Casa en Miami",
    direccion: str = "123 Ocean Dr",
    habitaciones: int = 3,
    banos: int = 2,
    area: str = "120 m²",
    precio: str = "$1,200/mes",
    estado_etiqueta: str = "Disponible",
    estado_variante: str = "exito",
    imagen: str = "/static/img/casa.jpg",
    tiene_imagen: bool = True,
) -> PropiedadCard:
    """Construye un `PropiedadCard` de prueba con valores por defecto razonables."""
    return PropiedadCard(
        id=id if id is not None else uuid.uuid4(),
        titulo=titulo,
        direccion=direccion,
        habitaciones=habitaciones,
        banos=banos,
        area=area,
        precio=precio,
        estado_etiqueta=estado_etiqueta,
        estado_variante=estado_variante,
        imagen=imagen,
        tiene_imagen=tiene_imagen,
    )


@pytest.fixture
def card_factory() -> Callable[..., PropiedadCard]:
    """Expone `hacer_card` como fixture para construir cards en las pruebas."""
    return hacer_card


@pytest.fixture
def cliente_con_propiedades(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[[Sequence[PropiedadCard]], AsyncClient]:
    """Cliente para `/propiedades` con cards inyectadas, sin base.

    Sustituye el presenter `listar_para_cards` por uno que devuelve las cards
    dadas, de modo que la página se renderice con datos controlados y sin
    conexión a la base.
    """

    def _crear(cards: Sequence[PropiedadCard]) -> AsyncClient:
        async def _fake(_sesion: object) -> Sequence[PropiedadCard]:
            return list(cards)

        monkeypatch.setattr("app.modules.propiedades.service.listar_para_cards", _fake)
        app.dependency_overrides[get_session] = _override_con(_SesionFalsa())
        return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")

    return _crear


@pytest.fixture(autouse=True)
def _limpiar_overrides() -> Generator[None]:
    """Limpia los overrides tras cada prueba para no filtrar estado."""
    yield
    app.dependency_overrides.clear()
