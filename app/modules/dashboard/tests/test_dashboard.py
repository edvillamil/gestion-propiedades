"""Pruebas del servicio de dashboard (spec 005).

Puro cómputo de composición: no tocan la base de datos. Se simula la consulta
del repositorio parcheando ``contar_por_estado`` para probar los tres casos del
contrato: conteo real, no operativas y degradación ante fallo.
"""

import pytest

from app.modules.dashboard import service
from app.modules.propiedades import repository
from app.modules.propiedades.models import EstadoPropiedad

Metricas = tuple[dict[str, object], ...]


def _por_etiqueta(metricas: Metricas) -> dict[str, dict[str, object]]:
    return {str(m["etiqueta"]): m for m in metricas}


async def test_orden_y_forma_del_contrato(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cuatro tarjetas, en orden fijo, con las claves del contrato (FR-003, FR-005)."""

    async def _falso(_sesion: object) -> dict[EstadoPropiedad, int]:
        return {EstadoPropiedad.DISPONIBLE: 7, EstadoPropiedad.RENTADA: 3}

    monkeypatch.setattr(repository, "contar_por_estado", _falso)

    metricas = await service.obtener_metricas(sesion=None)  # type: ignore[arg-type]

    assert [m["etiqueta"] for m in metricas] == [
        "Disponibles",
        "Rentadas",
        "Ingresos del mes",
        "Vencidos",
    ]
    for m in metricas:
        assert set(m) == {"etiqueta", "valor", "icono", "tendencia"}


async def test_conteos_reales_y_no_operativas(monkeypatch: pytest.MonkeyPatch) -> None:
    """Disponibles/Rentadas reales; Ingresos/Vencidos «No disponible» (SC-002)."""

    async def _falso(_sesion: object) -> dict[EstadoPropiedad, int]:
        return {EstadoPropiedad.DISPONIBLE: 7, EstadoPropiedad.RENTADA: 3}

    monkeypatch.setattr(repository, "contar_por_estado", _falso)

    tarjetas = _por_etiqueta(await service.obtener_metricas(sesion=None))  # type: ignore[arg-type]

    assert tarjetas["Disponibles"]["valor"] == "7"
    assert tarjetas["Disponibles"]["tendencia"] is None
    assert tarjetas["Rentadas"]["valor"] == "3"
    assert tarjetas["Rentadas"]["tendencia"] is None
    for etiqueta in ("Ingresos del mes", "Vencidos"):
        assert tarjetas[etiqueta]["valor"] == "—"
        tendencia = tarjetas[etiqueta]["tendencia"]
        assert isinstance(tendencia, dict) and tendencia["texto"] == "No disponible"


async def test_estado_ausente_cuenta_como_cero(monkeypatch: pytest.MonkeyPatch) -> None:
    """Un estado sin filas cuenta como 0, no «No disponible» (FR-006)."""

    async def _falso(_sesion: object) -> dict[EstadoPropiedad, int]:
        return {EstadoPropiedad.DISPONIBLE: 5}  # sin RENTADA

    monkeypatch.setattr(repository, "contar_por_estado", _falso)

    tarjetas = _por_etiqueta(await service.obtener_metricas(sesion=None))  # type: ignore[arg-type]

    assert tarjetas["Rentadas"]["valor"] == "0"
    assert tarjetas["Rentadas"]["tendencia"] is None


async def test_degradacion_ante_fallo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ante un fallo, Disponibles/Rentadas quedan «No disponible», no «0» (FR-009)."""

    async def _revienta(_sesion: object) -> dict[EstadoPropiedad, int]:
        raise RuntimeError("conexión caída")

    monkeypatch.setattr(repository, "contar_por_estado", _revienta)

    # No propaga la excepción: la Home debe seguir respondiendo.
    tarjetas = _por_etiqueta(await service.obtener_metricas(sesion=None))  # type: ignore[arg-type]

    for etiqueta in ("Disponibles", "Rentadas"):
        assert tarjetas[etiqueta]["valor"] == "—"
        assert tarjetas[etiqueta]["valor"] != "0"
        tendencia = tarjetas[etiqueta]["tendencia"]
        assert isinstance(tendencia, dict) and tendencia["texto"] == "No disponible"
