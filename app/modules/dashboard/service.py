"""Composición de las métricas de la Home (spec 005).

Orquesta el dominio propiedades para producir las **cuatro** tarjetas del
tablero, en orden fijo: Disponibles → Rentadas → Ingresos → Vencidos
(FR-003, FR-005). No posee datos: delega el conteo en el repositorio de
propiedades (vertical slice; el dashboard orquesta, propiedades posee la query).

- **Disponibles / Rentadas**: conteo real por estado. Un estado sin filas cuenta
  como 0 (respuesta vacía legítima, no un fallo).
- **Ingresos / Vencidos**: no operativas en esta iteración (FR-004). Muestran
  «—» con la leyenda «No disponible»; su cálculo real necesita un dominio de
  rentas/pagos que hoy no existe.
- **Ante un fallo de la consulta** (base caída): Disponibles/Rentadas degradan a
  «No disponible» —**nunca** 0—, se registra un ``warning`` sin datos sensibles
  y la excepción **no** se propaga, de modo que la Home siga respondiendo
  (FR-009, D-004).
"""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.propiedades import repository
from app.modules.propiedades.models import EstadoPropiedad

logger = logging.getLogger(__name__)

Metrica = dict[str, object]
"""Forma del contrato de contexto de una tarjeta: ``etiqueta``, ``valor``,
``icono`` y ``tendencia`` (esta última ``None`` o un dict ``{sentido, texto}``)."""

_VALOR_NO_OPERATIVO = "—"
_TENDENCIA_NO_DISPONIBLE: Metrica = {"sentido": "neutro", "texto": "No disponible"}


def _tarjeta_conteo(etiqueta: str, valor: int | None, icono: str) -> Metrica:
    """Tarjeta de conteo real; si ``valor`` es ``None`` (fallo), se degrada.

    La degradación muestra «—» y «No disponible», nunca «0»: distingue un fallo
    de base de un conteo genuino de cero (FR-009, SC-007).
    """
    if valor is None:
        return {
            "etiqueta": etiqueta,
            "valor": _VALOR_NO_OPERATIVO,
            "icono": icono,
            "tendencia": _TENDENCIA_NO_DISPONIBLE,
        }
    return {
        "etiqueta": etiqueta,
        "valor": str(valor),
        "icono": icono,
        "tendencia": None,
    }


def _tarjeta_no_operativa(etiqueta: str, icono: str) -> Metrica:
    """Tarjeta de una métrica aún no operativa (Ingresos, Vencidos)."""
    return {
        "etiqueta": etiqueta,
        "valor": _VALOR_NO_OPERATIVO,
        "icono": icono,
        "tendencia": _TENDENCIA_NO_DISPONIBLE,
    }


async def obtener_metricas(sesion: AsyncSession) -> tuple[Metrica, ...]:
    """Compone las cuatro tarjetas de la Home, en orden, con datos reales.

    Devuelve siempre una tupla de cuatro tarjetas con la forma del contrato de
    contexto. Nunca lanza: un fallo de la consulta degrada Disponibles/Rentadas
    a «No disponible» para que ``GET /`` responda igualmente (FR-009).
    """
    try:
        conteos = await repository.contar_por_estado(sesion)
    except Exception as exc:  # noqa: BLE001 — la Home no debe romperse (FR-009)
        # Solo el tipo de excepción: el mensaje crudo podría filtrar credenciales.
        logger.warning(
            "dashboard.conteos_fallidos",
            extra={"excepcion": type(exc).__name__},
        )
        disponibles: int | None = None
        rentadas: int | None = None
    else:
        disponibles = conteos.get(EstadoPropiedad.DISPONIBLE, 0)
        rentadas = conteos.get(EstadoPropiedad.RENTADA, 0)

    return (
        _tarjeta_conteo("Disponibles", disponibles, "check-circle-2"),
        _tarjeta_conteo("Rentadas", rentadas, "building-2"),
        _tarjeta_no_operativa("Ingresos del mes", "wallet"),
        _tarjeta_no_operativa("Vencidos", "alert-triangle"),
    )
