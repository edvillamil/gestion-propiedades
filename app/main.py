"""Punto de entrada de la aplicación Realtor.

Ensambla la aplicación FastAPI y expone los dos endpoints transversales de
la spec 001: la verificación de salud y el tablero de demostración.

Ninguno de los dos es dominio de negocio, por eso viven aquí y no en
``app/modules/``: la salud es infraestructura y el tablero es un armazón con
datos de ejemplo que la spec 002 reemplazará por un módulo real.
"""

import asyncio
import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Response, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app import __version__
from app.config import settings
from app.database import engine, get_session

_ATRIBUTOS_ESTANDAR = frozenset(
    logging.LogRecord("", 0, "", 0, "", None, None).__dict__
) | {"message", "asctime", "taskName"}


class FormateadorEstructurado(logging.Formatter):
    """Formateador que además imprime los campos pasados por ``extra``.

    El formateador por defecto los descarta en silencio: quedan en el registro
    pero no se escriben, con lo que ``extra={"excepcion": ...}`` sería
    decorativo y FR-010 no se cumpliría de verdad. Aquí se anexan como pares
    ``clave=valor`` al final de la línea.
    """

    def format(self, record: logging.LogRecord) -> str:
        base = super().format(record)
        extras = {
            clave: valor
            for clave, valor in record.__dict__.items()
            if clave not in _ATRIBUTOS_ESTANDAR
        }
        if not extras:
            return base
        pares = " ".join(f"{clave}={valor}" for clave, valor in extras.items())
        return f"{base} {pares}"


def _configurar_logging() -> None:
    """Instala el formateador estructurado en la raíz de logging."""
    manejador = logging.StreamHandler()
    manejador.setFormatter(
        FormateadorEstructurado("%(asctime)s %(levelname)s %(name)s %(message)s")
    )
    logging.basicConfig(level=settings.log_level, handlers=[manejador], force=True)


_configurar_logging()

logger = logging.getLogger(__name__)

TIEMPO_LIMITE_SALUD_S = 3.0
"""Plazo de la comprobación de salud.

SC-002 exige reportar el fallo en menos de 5 segundos; 3 deja margen para la
serialización. Sin plazo, una base de datos que acepta la conexión pero no
responde dejaría la petición colgada hasta el tiempo de espera del cliente.
"""

TIEMPO_LIMITE_PRECALENTADO_S = 10.0
"""Plazo del precalentado del pool.

Más holgado que el de salud a propósito: aquí sí se paga el coste de abrir la
conexión, y agotarlo no rompe nada porque el precalentado es best-effort.
"""


class SaludOut(BaseModel):
    """Estado de salud de la aplicación y su base de datos.

    El cuerpo tiene la misma forma tanto en éxito como en fallo, para que un
    consumidor pueda leerlo sin ramificar por código de estado.
    """

    model_config = ConfigDict(frozen=True)

    status: Literal["ok", "error"]
    db: Literal["ok", "error"]


async def _precalentar_pool() -> None:
    """Abre una conexión al arrancar para que ``/health`` no la pague.

    Establecer la conexión TLS contra el proveedor gestionado cuesta unos 3
    segundos. Si esa espera cayera dentro de ``/health``, la primera consulta
    tardaría ~3 s —incumpliendo SC-002, que exige menos de 1 s con la base de
    datos sana— y a veces agotaría su plazo devolviendo un 503 con la base de
    datos perfectamente operativa: una falsa alarma capaz de provocar un
    rollback automático.

    Es **best-effort** a propósito: si la base de datos no responde, se
    registra y la aplicación arranca igual. La spec lo exige —diagnosticar ese
    caso es justo la función de ``/health``— y por eso aquí no se propaga la
    excepción.
    """
    try:
        async with asyncio.timeout(TIEMPO_LIMITE_PRECALENTADO_S):
            async with engine.connect() as conexion:
                await conexion.execute(text("SELECT 1"))
    except Exception as exc:
        logger.warning(
            "app.precalentado_fallido",
            extra={"excepcion": type(exc).__name__},
        )
    else:
        logger.info("app.pool_precalentado")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Registra el arranque, precalienta el pool y libera el engine al apagar."""
    logger.info(
        "app.iniciada",
        extra={"entorno": settings.app_env, "version": __version__},
    )
    await _precalentar_pool()
    yield
    await engine.dispose()


app = FastAPI(
    title="Realtor",
    version=__version__,
    lifespan=lifespan,
)


SesionDep = Annotated[AsyncSession, Depends(get_session)]
"""Sesión de base de datos inyectada por petición.

Se declara con ``Annotated`` en vez de ``= Depends(...)`` en el valor por
defecto: es la forma que recomienda FastAPI hoy y la única que no dispara la
regla B008 del linter, que prohíbe llamadas en los defaults.
"""


@app.get("/health", response_model=SaludOut)
async def salud(response: Response, session: SesionDep) -> SaludOut:
    """Informa si la aplicación y su base de datos están operativas.

    Devuelve 200 cuando ambas responden y 503 cuando la base de datos no lo
    hace, de modo que un monitor detecte el fallo por el código de estado sin
    tener que interpretar el cuerpo.

    El 503 se emite fijando el código en la respuesta y no lanzando
    ``HTTPException``, que serializaría a ``{"detail": ...}`` y rompería la
    forma que exige el contrato.
    """
    try:
        async with asyncio.timeout(TIEMPO_LIMITE_SALUD_S):
            await session.execute(text("SELECT 1"))
    except Exception as exc:
        # Se registra el tipo de excepción, nunca la cadena de conexión ni el
        # mensaje crudo: pueden contener credenciales.
        logger.warning("salud.db_inaccesible", extra={"excepcion": type(exc).__name__})
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return SaludOut(status="error", db="error")

    logger.debug("salud.ok")
    return SaludOut(status="ok", db="ok")
