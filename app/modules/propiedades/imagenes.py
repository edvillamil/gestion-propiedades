"""Generación de la imagen de una propiedad (spec 007).

Al dar de alta una propiedad, la imagen se obtiene de ``picsum.photos`` en el
servidor y se **guarda localmente**; se devuelve una **ruta local** (nunca una
URL externa), de modo que se conserva el invariante de imágenes locales de la
spec 004 y el navegador no carga recursos de terceros.

Es **best-effort**: ante cualquier fallo (timeout, red, HTTP ≠ 200, escritura)
se registra un aviso y se devuelve la ruta de un placeholder local, sin propagar
la excepción, para que el alta nunca se rompa por la imagen (FR-007, FR-008).
"""

import logging
import uuid
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

# Carpeta física donde se guardan las imágenes generadas y ruta pública servida
# por el montaje de /static. La carpeta se versiona con un .gitkeep; los archivos
# generados se ignoran en git.
_DIR_ESTATICOS = Path(__file__).resolve().parents[2] / "static"
_DIR_IMAGENES = _DIR_ESTATICOS / "img" / "propiedades"
_RUTA_PUBLICA = "/static/img/propiedades"

# Placeholder local servido ante fallo de picsum (asset versionado).
PLACEHOLDER = "/static/img/placeholder-propiedad.svg"

# Plazo de la descarga: acotado para no colgar la petición de alta si picsum no
# responde. El fallback cubre el caso de agotarlo.
TIEMPO_LIMITE_S = 5.0

_ANCHO = 800
_ALTO = 500


async def generar_imagen(propiedad_id: uuid.UUID) -> str:
    """Descarga una imagen de ``picsum.photos`` y la guarda local; devuelve su ruta.

    Usa el id como *seed* para que la imagen sea estable por propiedad. Ante
    cualquier fallo devuelve el placeholder local. **Nunca** devuelve una URL
    ``http`` ni propaga la excepción.
    """
    url = f"https://picsum.photos/seed/{propiedad_id}/{_ANCHO}/{_ALTO}"
    try:
        async with httpx.AsyncClient(timeout=TIEMPO_LIMITE_S) as cliente:
            respuesta = await cliente.get(url, follow_redirects=True)
            respuesta.raise_for_status()
        _DIR_IMAGENES.mkdir(parents=True, exist_ok=True)
        destino = _DIR_IMAGENES / f"{propiedad_id}.jpg"
        destino.write_bytes(respuesta.content)
    except Exception as exc:  # noqa: BLE001 — el alta no debe romperse (FR-008)
        # Sólo el tipo de excepción: el mensaje crudo podría filtrar detalles.
        logger.warning(
            "propiedades.imagen_fallida",
            extra={"excepcion": type(exc).__name__},
        )
        return PLACEHOLDER
    return f"{_RUTA_PUBLICA}/{propiedad_id}.jpg"
