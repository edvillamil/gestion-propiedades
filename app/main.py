"""Punto de entrada de la aplicación Realtor.

Ensambla la aplicación FastAPI y expone los dos endpoints transversales de
la spec 001: la verificación de salud y el tablero de demostración.

Ninguno de los dos es dominio de negocio, por eso viven aquí y no en
``app/modules/``: la salud es infraestructura y el tablero es un armazón con
datos de ejemplo que la spec 002 reemplazará por un módulo real.
"""

import asyncio
import logging
import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app import __version__
from app.config import settings
from app.database import engine, get_session
from app.modules.dashboard import service as dashboard
from app.modules.propiedades import service as propiedades
from app.modules.propiedades.models import EstadoPropiedad
from app.modules.propiedades.schemas import PropiedadOut

DIR_APP = Path(__file__).resolve().parent
DIR_ESTATICOS = DIR_APP / "static"
DIR_PLANTILLAS = DIR_APP / "templates"
DIR_ICONOS = DIR_ESTATICOS / "icons"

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


def _cargar_iconos() -> dict[str, str]:
    """Lee los SVG de disco una sola vez, al importar el módulo.

    Se precargan en memoria en vez de leerlos en cada render por dos motivos.
    El primero es el Principio VII: leer del sistema de archivos dentro de una
    petición sería I/O síncrono en la ruta de la petición. El segundo es que
    son 13 archivos diminutos que no cambian en caliente, así que releerlos
    sería puro desperdicio.
    """
    iconos = {
        ruta.stem: ruta.read_text(encoding="utf-8") for ruta in DIR_ICONOS.glob("*.svg")
    }
    logger.info("iconos.cargados", extra={"total": len(iconos)})
    return iconos


ICONOS = _cargar_iconos()


def leer_icono(nombre: str) -> str | None:
    """Devuelve el SVG en línea de un icono, o ``None`` si no existe.

    No lanza excepción a propósito: un icono ausente no debe tumbar la página
    entera. La macro dibuja un marcador y este aviso deja rastro para
    diagnosticarlo.
    """
    svg = ICONOS.get(nombre)
    if svg is None:
        logger.warning("icono.no_encontrado", extra={"nombre": nombre})
    return svg


app = FastAPI(
    title="Realtor",
    version=__version__,
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=DIR_ESTATICOS), name="static")

plantillas = Jinja2Templates(directory=DIR_PLANTILLAS)
plantillas.env.globals["leer_icono"] = leer_icono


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


# Actividad reciente de ejemplo de la Home (spec 003, D-004). Datos fijos, sin
# base de datos; la marca de tiempo es texto literal, no un cálculo. Los iconos
# pertenecen al conjunto vendoreado (cero altas de icono).
ACTIVIDAD_DEMO = (
    {"icono": "users", "texto": "Nuevo inquilino registrado", "tiempo": "hace 2 horas"},
    {"icono": "wallet", "texto": "Pago mensual recibido", "tiempo": "ayer"},
    {"icono": "file-text", "texto": "Contrato firmado", "tiempo": "hace 3 días"},
)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, session: SesionDep) -> HTMLResponse:
    """Renderiza la Home con métricas reales de propiedades (spec 005).

    Las tarjetas Disponibles/Rentadas muestran conteos reales por estado; el
    servicio de dashboard los compone. La página nunca rompe: si la base está
    caída, esas métricas degradan a «No disponible» y la Home responde igual
    (FR-009). La actividad reciente sigue siendo de ejemplo (D-004).
    """
    logger.info("home.solicitada")
    metricas = await dashboard.obtener_metricas(session)
    return plantillas.TemplateResponse(
        request,
        "index.html",
        {"metricas": metricas, "actividad": ACTIVIDAD_DEMO},
    )


@app.get("/propiedades", response_class=HTMLResponse)
async def pagina_propiedades(request: Request, session: SesionDep) -> HTMLResponse:
    """Renderiza la página de propiedades en cards con datos reales (spec 006).

    Consulta las propiedades reales vía el servicio del dominio (que a su vez usa
    el repositorio) y las proyecta a cards listas para pintar. La plantilla solo
    interpola; el formateo y el mapeo de estado ya vienen resueltos. Marca la
    entrada «Propiedades» del sidebar como activa vía ``seccion_activa``.
    """
    logger.info("propiedades.solicitada")
    tarjetas = await propiedades.listar_para_cards(session)
    # Avisos tras editar (spec 008): flags de query leídos para mostrar la alerta.
    aviso: dict[str, str] | None = None
    if request.query_params.get("actualizada"):
        aviso = {"variante": "exito", "mensaje": "Propiedad actualizada."}
    elif request.query_params.get("no_encontrada"):
        aviso = {
            "variante": "advertencia",
            "mensaje": "La propiedad no existe o fue eliminada.",
        }
    return plantillas.TemplateResponse(
        request,
        "propiedades.html",
        {"propiedades": tarjetas, "seccion_activa": "propiedades", "aviso": aviso},
    )


async def _leer_formulario(request: Request) -> dict[str, str]:
    """Lee el formulario como dict de strings, tolerando body vacío o inesperado.

    No usa parámetros ``Form(...)`` a propósito (FR-013): así el framework no
    rechaza automáticamente un body vacío/incompleto con un 422 JSON; el control
    pasa siempre al servicio de dominio, que responde en modo formulario.
    """
    try:
        formulario = await request.form()
    except Exception:  # noqa: BLE001 — un body inesperado se trata como vacío
        return {}
    return {
        clave: valor for clave, valor in formulario.items() if isinstance(valor, str)
    }


@app.get("/propiedades/nueva", response_class=HTMLResponse)
async def formulario_nueva_propiedad(request: Request) -> HTMLResponse:
    """Muestra el formulario de alta de propiedad, vacío (spec 007, FR-001)."""
    logger.info("propiedades.nueva.formulario")
    return plantillas.TemplateResponse(
        request,
        "propiedad_nueva.html",
        {"valores": {}, "errores": {}, "seccion_activa": "propiedades"},
    )


@app.post("/propiedades/nueva")
async def crear_nueva_propiedad(request: Request, session: SesionDep) -> Response:
    """Da de alta una propiedad desde el formulario (spec 007, FR-009, FR-010).

    La validación de obligatoriedad y reglas de negocio se delega al servicio de
    dominio (FR-013). Ante entrada inválida —incluido un body vacío o
    incompleto— re-renderiza el formulario **en HTML** con los errores por campo
    y `400`, sin persistir ni exponer JSON 422 al usuario web (FR-014, FR-015,
    SC-007). En éxito crea y aplica POST-Redirect-GET (303) hacia
    ``/propiedades``.
    """
    valores = await _leer_formulario(request)
    datos, errores = propiedades.validar_alta(valores)
    if datos is None:
        logger.info("propiedades.nueva.invalida")
        return plantillas.TemplateResponse(
            request,
            "propiedad_nueva.html",
            {
                "valores": valores,
                "errores": errores,
                "seccion_activa": "propiedades",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    creada = await propiedades.crear_propiedad(session, datos)
    logger.info("propiedades.nueva.creada", extra={"id": str(creada.id)})
    return RedirectResponse("/propiedades", status_code=status.HTTP_303_SEE_OTHER)


# Opciones del dropdown de estado (spec 008): valor del catálogo + etiqueta.
_ESTADOS_OPCIONES = [(e.value, e.value.capitalize()) for e in EstadoPropiedad]

_REDIRECT_NO_ENCONTRADA = "/propiedades?no_encontrada=1"


def _valores_desde_propiedad(p: PropiedadOut) -> dict[str, str]:
    """Proyecta la propiedad a strings para precargar el formulario de edición."""
    return {
        "titulo": p.titulo,
        "direccion": p.direccion,
        "ciudad": p.ciudad,
        "precio_mensual": str(p.precio_mensual),
        "habitaciones": str(p.habitaciones),
        "banos": str(p.banos),
        "area": str(p.area),
        "estado": p.estado.value,
    }


@app.get("/propiedades/{propiedad_id}/editar", response_class=HTMLResponse)
async def formulario_editar_propiedad(
    propiedad_id: str, request: Request, session: SesionDep
) -> Response:
    """Muestra el formulario de edición precargado (spec 008, FR-002, FR-010).

    Si el id no es un UUID válido o la propiedad no existe, redirige al listado
    con un aviso (no 404, no error).
    """
    try:
        pid = uuid.UUID(propiedad_id)
    except ValueError:
        return RedirectResponse(
            _REDIRECT_NO_ENCONTRADA, status_code=status.HTTP_303_SEE_OTHER
        )
    propiedad = await propiedades.obtener_para_edicion(session, pid)
    if propiedad is None:
        return RedirectResponse(
            _REDIRECT_NO_ENCONTRADA, status_code=status.HTTP_303_SEE_OTHER
        )
    return plantillas.TemplateResponse(
        request,
        "editar_propiedad.html",
        {
            "propiedad_id": propiedad_id,
            "valores": _valores_desde_propiedad(propiedad),
            "errores": {},
            "estados": _ESTADOS_OPCIONES,
            "seccion_activa": "propiedades",
        },
    )


@app.post("/propiedades/{propiedad_id}/editar")
async def editar_propiedad(
    propiedad_id: str, request: Request, session: SesionDep
) -> Response:
    """Guarda la edición de una propiedad (spec 008, FR-005, FR-006, FR-007).

    Valida en el dominio; ante inválido/body vacío re-renderiza el formulario en
    HTML `400` con errores por campo, sin persistir ni exponer JSON 422. En éxito
    actualiza y aplica POST-Redirect-GET a `/propiedades?actualizada=1`. Si el id
    no existe, redirige con aviso.
    """
    try:
        pid = uuid.UUID(propiedad_id)
    except ValueError:
        return RedirectResponse(
            _REDIRECT_NO_ENCONTRADA, status_code=status.HTTP_303_SEE_OTHER
        )
    valores = await _leer_formulario(request)
    datos, errores = propiedades.validar_edicion(valores)
    if datos is None:
        logger.info("propiedades.editar.invalida")
        return plantillas.TemplateResponse(
            request,
            "editar_propiedad.html",
            {
                "propiedad_id": propiedad_id,
                "valores": valores,
                "errores": errores,
                "estados": _ESTADOS_OPCIONES,
                "seccion_activa": "propiedades",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    actualizada = await propiedades.actualizar_propiedad(session, pid, datos)
    if actualizada is None:
        return RedirectResponse(
            _REDIRECT_NO_ENCONTRADA, status_code=status.HTTP_303_SEE_OTHER
        )
    logger.info("propiedades.editada", extra={"id": propiedad_id})
    return RedirectResponse(
        "/propiedades?actualizada=1", status_code=status.HTTP_303_SEE_OTHER
    )
