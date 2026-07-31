"""Pruebas del dominio propiedades (spec 004).

Dos clases de prueba:

- **Puro cómputo**: la validación del catálogo de estados. Siempre corre, sin
  base de datos.
- **Integración**: idempotencia, cobertura del catálogo y timestamps. Requieren
  la base de datos; se **saltan** si no hay conexión, para que ``pytest`` pase en
  cualquier entorno (patrón de la spec 001, D-010).
"""

import re
from collections.abc import AsyncGenerator
from pathlib import Path
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.config import settings
from app.modules.propiedades.models import EstadoPropiedad
from app.modules.propiedades.schemas import PropiedadOut
from app.modules.propiedades.service import validar_estado

_RAIZ = Path(__file__).resolve().parents[4]
_MIGRACION = _RAIZ / "alembic" / "versions" / "8dce1e70924c_crea_propiedades.py"


# --- Puro cómputo: catálogo cerrado de estados (T6.1, FR-003) ---


def test_validar_estado_acepta_los_del_catalogo() -> None:
    """Los cuatro valores del catálogo se aceptan."""
    for valor in ("disponible", "rentada", "mantenimiento", "inactiva"):
        assert validar_estado(valor) in EstadoPropiedad


def test_validar_estado_rechaza_fuera_del_catalogo() -> None:
    """Un estado fuera del catálogo se rechaza (FR-003, US2, caso límite)."""
    with pytest.raises(ValueError, match="no permitido"):
        validar_estado("vendida")


# --- Regresión de reversibilidad: downgrade real (T6.4, FR-G-006) ---


def test_downgrade_es_real_no_pass() -> None:
    """El ``downgrade`` de la migración hace trabajo real, no ``pass``.

    Guarda contra una regresión de FR-G-006. El ciclo completo
    upgrade → downgrade → upgrade se verifica en vivo contra la base de datos
    (SC-004); aquí se comprueba estáticamente que revierte estructura.
    """
    fuente = _MIGRACION.read_text(encoding="utf-8")
    cuerpo_downgrade = fuente.split("def downgrade()", 1)[1]
    assert "drop_table" in cuerpo_downgrade
    assert "DROP TRIGGER" in cuerpo_downgrade
    assert ".drop(" in cuerpo_downgrade  # el tipo enum
    assert not re.search(r"def downgrade\(\)[^:]*:\s*\.\.\.\s*$", fuente)


# --- Integración: requieren base de datos ---
#
# Cada prueba usa un engine EFÍMERO con NullPool (fixture ``sesion_bd``): así no
# se comparte ninguna conexión entre los bucles de evento por-test de
# pytest-asyncio, que con el engine global daban RuntimeError intermitente.
# Si la base no está disponible, la prueba se salta (patrón de la spec 001).


@pytest_asyncio.fixture
async def sesion_bd() -> AsyncGenerator[AsyncSession]:
    """Sesión sobre un engine efímero (NullPool); salta si no hay base."""
    url = settings.url_runtime.update_query_dict({"prepared_statement_cache_size": "0"})
    engine = create_async_engine(
        url,
        poolclass=NullPool,
        connect_args={
            "ssl": "require",
            "statement_cache_size": 0,
            "prepared_statement_name_func": lambda: f"__asyncpg_{uuid4()}__",
        },
    )
    try:
        async with engine.connect() as conexion:
            await conexion.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        await engine.dispose()
        pytest.skip(f"Base de datos no disponible: {type(exc).__name__}")
    fabricar = async_sessionmaker(engine, expire_on_commit=False)
    async with fabricar() as sesion:
        yield sesion
    await engine.dispose()


async def test_seed_idempotente_mantiene_diez(sesion_bd: AsyncSession) -> None:
    """Reejecutar el seed dos veces mantiene la cardinalidad en 10 (SC-002)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("_mig", _MIGRACION)
    assert spec is not None and spec.loader is not None
    mig = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mig)

    await sesion_bd.execute(mig._INSERT_SEED, mig._parametros_seed())
    await sesion_bd.execute(mig._INSERT_SEED, mig._parametros_seed())
    await sesion_bd.commit()

    total = await sesion_bd.scalar(
        text("SELECT count(*) FROM propiedades WHERE ciudad = 'Miami'")
    )
    assert total == 10


async def test_catalogo_e_imagen_al_cien_por_ciento(sesion_bd: AsyncSession) -> None:
    """El 100 % tiene estado del catálogo e imagen local (SC-003, FR-009)."""
    fuera = await sesion_bd.scalar(
        text(
            "SELECT count(*) FROM propiedades WHERE estado NOT IN "
            "('disponible','rentada','mantenimiento','inactiva')"
        )
    )
    sin_imagen = await sesion_bd.scalar(
        text("SELECT count(*) FROM propiedades WHERE imagen IS NULL OR imagen = ''")
    )
    externas = await sesion_bd.scalar(
        text("SELECT count(*) FROM propiedades WHERE imagen LIKE 'http%'")
    )
    assert fuera == 0
    assert sin_imagen == 0
    assert externas == 0  # imagen local, sin dominios externos (FR-008)


async def test_timestamps_son_timestamptz(sesion_bd: AsyncSession) -> None:
    """Los timestamps son ``timestamptz`` (aware): sin naive vs aware (SC-005)."""
    tipos = await sesion_bd.execute(
        text(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_name = 'propiedades' "
            "AND column_name IN ('created_at', 'updated_at')"
        )
    )
    mapa = {nombre: tipo for nombre, tipo in tipos}
    assert mapa["created_at"] == "timestamp with time zone"
    assert mapa["updated_at"] == "timestamp with time zone"


async def test_contar_por_estado_coincide_con_count(sesion_bd: AsyncSession) -> None:
    """`contar_por_estado` coincide con el COUNT real por estado (SC-002, spec 005)."""
    from app.modules.propiedades import repository
    from app.modules.propiedades.models import EstadoPropiedad

    conteos = await repository.contar_por_estado(sesion_bd)

    for estado in EstadoPropiedad:
        esperado = await sesion_bd.scalar(
            text("SELECT count(*) FROM propiedades WHERE estado = :e"),
            {"e": estado.value},
        )
        assert conteos.get(estado, 0) == esperado


_IMG = "app.modules.propiedades.imagenes"


# --- Presenter de cards (spec 006): puro cómputo, sin base ---


def _propiedad_out(
    *,
    precio: str = "1200",
    area: int = 120,
    estado: EstadoPropiedad = EstadoPropiedad.DISPONIBLE,
    imagen: str = "/static/img/casa.jpg",
) -> PropiedadOut:
    from decimal import Decimal

    return PropiedadOut(
        id=uuid4(),
        titulo="Casa en Miami",
        direccion="123 Ocean Dr",
        ciudad="Miami",
        precio_mensual=Decimal(precio),
        habitaciones=3,
        banos=2,
        area=area,
        estado=estado,
        imagen=imagen,
    )


def test_a_card_formatea_precio_area_y_estado() -> None:
    """`_a_card` formatea precio/área y mapea el estado a variante/etiqueta (SC-002)."""
    from app.modules.propiedades.service import _a_card

    card = _a_card(_propiedad_out(precio="1200", area=120))

    assert card.precio == "$1,200/mes"
    assert card.area == "120 m²"
    assert card.estado_etiqueta == "Disponible"
    assert card.estado_variante == "exito"
    assert card.tiene_imagen is True


def test_a_card_mapea_todos_los_estados() -> None:
    """Cada estado del catálogo mapea a su variante y etiqueta (SC-002, FR-005)."""
    from app.modules.propiedades.service import _a_card

    esperado = {
        EstadoPropiedad.DISPONIBLE: ("exito", "Disponible"),
        EstadoPropiedad.RENTADA: ("acento", "Rentada"),
        EstadoPropiedad.MANTENIMIENTO: ("advertencia", "Mantenimiento"),
        EstadoPropiedad.INACTIVA: ("neutro", "Inactiva"),
    }
    for estado, (variante, etiqueta) in esperado.items():
        card = _a_card(_propiedad_out(estado=estado))
        assert card.estado_variante == variante
        assert card.estado_etiqueta == etiqueta


def test_a_card_sin_imagen_marca_tiene_imagen_falso() -> None:
    """Con imagen vacía, `tiene_imagen` es False (FR-009, marcador server-side)."""
    from app.modules.propiedades.service import _a_card

    card = _a_card(_propiedad_out(imagen="   "))

    assert card.tiene_imagen is False


async def test_listar_para_cards_una_por_propiedad(sesion_bd: AsyncSession) -> None:
    """`listar_para_cards` devuelve una card por propiedad real (SC-001, spec 006)."""
    from app.modules.propiedades.schemas import PropiedadCard
    from app.modules.propiedades.service import listar_para_cards

    cards = await listar_para_cards(sesion_bd)

    total = await sesion_bd.scalar(text("SELECT count(*) FROM propiedades"))
    assert len(cards) == total
    assert all(isinstance(c, PropiedadCard) for c in cards)


# --- Alta de propiedad (spec 007) ---


def _datos_crear_validos() -> dict[str, object]:
    return {
        "titulo": "Apartamento Central",
        "direccion": "500 Main St",
        "ciudad": "Miami",
        "precio_mensual": "1800.50",
        "habitaciones": "3",
        "banos": "2",
        "area": "95",
    }


def test_propiedad_crear_acepta_datos_validos() -> None:
    """`PropiedadCrear` acepta datos válidos y coerce numéricos (spec 007)."""
    from decimal import Decimal

    from app.modules.propiedades.schemas import PropiedadCrear

    datos = PropiedadCrear.model_validate(_datos_crear_validos())

    assert datos.titulo == "Apartamento Central"
    assert datos.precio_mensual == Decimal("1800.50")
    assert datos.habitaciones == 3


def test_propiedad_crear_rechaza_solo_espacios_y_faltantes() -> None:
    """Campos con solo espacios o ausentes se rechazan (FR-003, SC-003)."""
    import pytest as _pytest
    from pydantic import ValidationError

    from app.modules.propiedades.schemas import PropiedadCrear

    for campo in ("titulo", "direccion", "ciudad"):
        malos = _datos_crear_validos()
        malos[campo] = "   "
        with _pytest.raises(ValidationError):
            PropiedadCrear.model_validate(malos)


def test_validar_alta_valido_y_vacio() -> None:
    """`validar_alta` centraliza la validación de dominio (FR-013, spec 007)."""
    from app.modules.propiedades.service import CAMPOS_ALTA, validar_alta

    datos, errores = validar_alta(_datos_crear_validos())  # type: ignore[arg-type]
    assert datos is not None
    assert errores == {}

    # Body vacío: sin datos y un error por cada campo obligatorio.
    datos_vacio, errores_vacio = validar_alta({})
    assert datos_vacio is None
    assert set(errores_vacio) == set(CAMPOS_ALTA)


def test_propiedad_crear_rechaza_numericos_invalidos() -> None:
    """Precio ≤ 0 / no numérico y rangos fuera de límite se rechazan (FR-006)."""
    import pytest as _pytest
    from pydantic import ValidationError

    from app.modules.propiedades.schemas import PropiedadCrear

    casos: list[tuple[str, object]] = [
        ("precio_mensual", "0"),
        ("precio_mensual", "-5"),
        ("precio_mensual", "abc"),
        ("habitaciones", "0"),
        ("habitaciones", "16"),  # 1..15 unificado (spec 008): 16 ahora inválido
        ("habitaciones", "21"),
        ("banos", "0"),
        ("banos", "11"),
        ("area", "0"),
        ("area", "-1"),
    ]
    for campo, valor in casos:
        malos = _datos_crear_validos()
        malos[campo] = valor
        with _pytest.raises(ValidationError):
            PropiedadCrear.model_validate(malos)


class _RespuestaFalsa:
    """Respuesta HTTP mínima para simular `httpx` en las pruebas de imagen."""

    content = b"\xff\xd8\xff\xe0bytes-de-imagen"

    def raise_for_status(self) -> None:
        return None


class _ClienteFalso:
    """`httpx.AsyncClient` simulado; ``fallar=True`` lanza al hacer GET."""

    fallar = False

    def __init__(self, *args: object, **kwargs: object) -> None:
        pass

    async def __aenter__(self) -> "_ClienteFalso":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def get(self, *args: object, **kwargs: object) -> _RespuestaFalsa:
        if _ClienteFalso.fallar:
            raise RuntimeError("picsum caído")
        return _RespuestaFalsa()


async def test_generar_imagen_exito_devuelve_ruta_local(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Con picsum OK, `generar_imagen` guarda local y devuelve ruta local (SC-006)."""
    from uuid import uuid4

    from app.modules.propiedades import imagenes

    escrito: dict[str, bytes] = {}

    def _fake_write(self: object, data: bytes) -> int:
        escrito["data"] = data
        return len(data)

    _ClienteFalso.fallar = False
    monkeypatch.setattr(f"{_IMG}.httpx.AsyncClient", _ClienteFalso)
    monkeypatch.setattr(f"{_IMG}.Path.mkdir", lambda *a, **k: None)
    monkeypatch.setattr(f"{_IMG}.Path.write_bytes", _fake_write)

    pid = uuid4()
    ruta = await imagenes.generar_imagen(pid)

    assert ruta == f"/static/img/propiedades/{pid}.jpg"
    assert not ruta.startswith("http")
    assert escrito.get("data") == _RespuestaFalsa.content


async def test_generar_imagen_fallo_devuelve_placeholder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ante fallo de picsum, `generar_imagen` da el placeholder local (FR-008)."""
    from uuid import uuid4

    from app.modules.propiedades import imagenes

    _ClienteFalso.fallar = True
    monkeypatch.setattr(f"{_IMG}.httpx.AsyncClient", _ClienteFalso)

    ruta = await imagenes.generar_imagen(uuid4())

    assert ruta == imagenes.PLACEHOLDER
    assert not ruta.startswith("http")


async def test_crear_propiedad_persiste_disponible(
    sesion_bd: AsyncSession, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`crear_propiedad` inserta con id UUID y estado disponible (SC-001)."""
    from uuid import UUID

    from app.modules.propiedades import imagenes, service
    from app.modules.propiedades.schemas import PropiedadCrear

    async def _sin_red(_pid: UUID) -> str:
        return imagenes.PLACEHOLDER

    # Evita salida a red: el servicio usa imagenes.generar_imagen.
    monkeypatch.setattr(imagenes, "generar_imagen", _sin_red)

    antes = await sesion_bd.scalar(text("SELECT count(*) FROM propiedades"))
    creada = await service.crear_propiedad(
        sesion_bd, PropiedadCrear.model_validate(_datos_crear_validos())
    )
    despues = await sesion_bd.scalar(text("SELECT count(*) FROM propiedades"))

    assert despues == antes + 1
    assert isinstance(creada.id, UUID)
    assert creada.estado.value == "disponible"
    assert not creada.imagen.startswith("http")

    # Limpieza: no dejar la fila de prueba en la base.
    await sesion_bd.execute(
        text("DELETE FROM propiedades WHERE id = :id"), {"id": str(creada.id)}
    )
    await sesion_bd.commit()


# --- Edición de propiedad (spec 008): validación y actualización ---


def _datos_editar_validos() -> dict[str, object]:
    return {**_datos_crear_validos(), "estado": "rentada"}


def test_validar_edicion_valido_estado_y_vacio() -> None:
    """`validar_edicion` valida el estado del catálogo y tolera vacío (FR-007)."""
    from app.modules.propiedades.service import CAMPOS_EDICION, validar_edicion

    datos, errores = validar_edicion(_datos_editar_validos())  # type: ignore[arg-type]
    assert datos is not None
    assert errores == {}
    assert datos.estado.value == "rentada"

    # Estado fuera del catálogo → rechazado con error en 'estado'.
    malos = {**_datos_editar_validos(), "estado": "vendida"}
    d_malo, e_malo = validar_edicion(malos)  # type: ignore[arg-type]
    assert d_malo is None
    assert "estado" in e_malo

    # Body vacío → sin datos y error por cada campo de edición (incluido estado).
    d_vacio, e_vacio = validar_edicion({})
    assert d_vacio is None
    assert set(e_vacio) == set(CAMPOS_EDICION)


async def test_actualizar_propiedad_persiste_cambios(
    sesion_bd: AsyncSession, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`actualizar_propiedad` muta campos editables sin tocar id/imagen (FR-008)."""
    from uuid import UUID, uuid4

    from app.modules.propiedades import imagenes, service
    from app.modules.propiedades.schemas import PropiedadCrear, PropiedadEditar

    async def _sin_red(_pid: UUID) -> str:
        return imagenes.PLACEHOLDER

    monkeypatch.setattr(imagenes, "generar_imagen", _sin_red)

    # Sembrar una propiedad para editarla.
    creada = await service.crear_propiedad(
        sesion_bd, PropiedadCrear.model_validate(_datos_crear_validos())
    )
    antes = await sesion_bd.scalar(text("SELECT count(*) FROM propiedades"))

    cambios = {
        **_datos_crear_validos(),
        "titulo": "Editado",
        "habitaciones": "5",
        "estado": "rentada",
    }
    actualizada = await service.actualizar_propiedad(
        sesion_bd, creada.id, PropiedadEditar.model_validate(cambios)
    )
    despues = await sesion_bd.scalar(text("SELECT count(*) FROM propiedades"))

    assert actualizada is not None
    assert actualizada.id == creada.id  # id intacto
    assert actualizada.titulo == "Editado"
    assert actualizada.habitaciones == 5
    assert actualizada.estado.value == "rentada"
    assert actualizada.imagen == creada.imagen  # imagen intacta
    assert despues == antes  # no cambia el conteo total

    # id inexistente → None.
    inexistente = await service.actualizar_propiedad(
        sesion_bd, uuid4(), PropiedadEditar.model_validate(_datos_editar_validos())
    )
    assert inexistente is None

    # Limpieza.
    await sesion_bd.execute(
        text("DELETE FROM propiedades WHERE id = :id"), {"id": str(creada.id)}
    )
    await sesion_bd.commit()
