"""Configuración de la aplicación leída desde el entorno.

Los valores se toman de variables de entorno o del archivo ``.env``, que
nunca se versiona. La configuración se valida al importar este módulo: si
falta un valor requerido, el arranque falla de inmediato nombrando el campo
ausente.
"""

from typing import Literal
from urllib.parse import unquote

from pydantic import PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

_DRIVER_ASYNC = "postgresql+asyncpg"

_PARTES_REQUERIDAS = ("username", "password", "host", "port")

_AYUDA_CODIFICACION = (
    "Causa habitual: la contraseña contiene caracteres reservados sin "
    "codificar. Las contraseñas que genera Supabase suelen traerlos. "
    "Codifícalos en porcentaje dentro de la URL: "
    "'/' -> %2F, '@' -> %40, ':' -> %3A, '#' -> %23, '?' -> %3F, '+' -> %2B."
)


def _url_async(dsn: PostgresDsn) -> URL:
    """Construye la URL de SQLAlchemy con el driver asyncpg.

    Se arma por componentes en vez de manipular la cadena, para que
    SQLAlchemy escape las credenciales por su cuenta y no haya que
    reparsear lo que pydantic ya validó.

    El panel de Supabase entrega las URLs con esquema ``postgresql://``, que
    llevaría a SQLAlchemy a cargar psycopg2: un driver síncrono que este
    proyecto no instala y que violaría el Principio VII. Forzar ``+asyncpg``
    aquí evita tener que acordarse de añadirlo a mano en cada ``.env``.
    """
    partes = dsn.hosts()[0]
    usuario = partes["username"]
    contrasena = partes["password"]
    return URL.create(
        drivername=_DRIVER_ASYNC,
        # `unquote` es obligatorio: pydantic devuelve las credenciales tal como
        # vienen en la URL, o sea aún codificadas. `URL.create` espera valores
        # en claro y los codifica por su cuenta al renderizar. Sin decodificar
        # aquí, una contraseña escrita como `pa%2Fss` viajaría como el literal
        # `pa%2Fss` —o peor, se recodificaría a `pa%252Fss`— y la autenticación
        # fallaría con un error que no señala la causa.
        username=unquote(usuario) if usuario else None,
        password=unquote(contrasena) if contrasena else None,
        host=partes["host"],
        port=partes["port"],
        database=(dsn.path or "/").lstrip("/") or None,
    )


class Settings(BaseSettings):
    """Valores de configuración que la aplicación necesita para operar.

    Los campos sin valor por defecto son obligatorios: su ausencia rompe el
    arranque en vez de degradar en silencio.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: PostgresDsn
    """Pooler en modo transacción (puerto 6543). Solo para runtime."""

    database_url_direct: PostgresDsn
    """Conexión directa (puerto 5432). Solo para Alembic."""

    app_env: Literal["local", "staging", "production"] = "local"
    """Entorno de ejecución."""

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    """Nivel global de registro."""

    @field_validator("database_url", "database_url_direct")
    @classmethod
    def _validar_dsn_completo(cls, dsn: PostgresDsn) -> PostgresDsn:
        """Rechaza URLs a las que les falte alguna parte.

        Una contraseña con caracteres reservados sin codificar corta la URL
        antes de tiempo: el parser toma el usuario como host y el resto como
        ruta. Sin esta comprobación el fallo es silencioso —se construye un
        engine con basura que solo revienta al conectar, con un error que no
        señala la causa—. FR-003 exige fallar al arrancar nombrando el valor
        inválido.
        """
        partes = dsn.hosts()[0]
        faltantes = [nombre for nombre in _PARTES_REQUERIDAS if not partes.get(nombre)]
        if faltantes:
            raise ValueError(
                f"URL de base de datos incompleta: no se pudo extraer "
                f"{', '.join(faltantes)}. {_AYUDA_CODIFICACION}"
            )
        return dsn

    @property
    def url_runtime(self) -> URL:
        """URL del pooler lista para ``create_async_engine``."""
        return _url_async(self.database_url)

    @property
    def url_migraciones(self) -> URL:
        """URL directa lista para Alembic en modo async."""
        return _url_async(self.database_url_direct)


settings = Settings()  # type: ignore[call-arg]
"""Instancia única de configuración, leída una vez al importar el módulo."""
