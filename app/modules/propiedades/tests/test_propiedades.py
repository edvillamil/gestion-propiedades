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
