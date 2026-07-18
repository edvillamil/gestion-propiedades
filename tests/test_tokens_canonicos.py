"""Comprobación de integridad de los tokens visuales canónicos (spec 002).

Blinda las cinco familias de tokens del sistema de diseño (color, espaciado,
radio, sombra, tipografía) exigidas por el Principio VIII de la constitución.
Verifica que `app/static/css/app.css` reproduzca, con idénticos valores, el
catálogo canónico que vive en el bloque `:root` de
`.github/instructions/frontend.instructions.md` —la fuente operativa y
autoridad—.

La comprobación corre bajo `uv run pytest`, así que es una puerta de calidad
más: un cambio de token no autorizado tumba la suite y bloquea la integración.

No lee red ni base de datos: solo dos archivos del repositorio.
"""

import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

# Raíz del repositorio, dos niveles por encima de tests/.
_RAIZ = Path(__file__).resolve().parent.parent

RUTA_CATALOGO = _RAIZ / ".github" / "instructions" / "frontend.instructions.md"
RUTA_APP_CSS = _RAIZ / "app" / "static" / "css" / "app.css"

# Prefijos de las cinco familias protegidas (D-003). Un token entra en el
# blindaje si su nombre empieza por uno de estos. Las medidas de maquetación
# (`--ancho-*`, `--alto-*`) no llevan ninguno y quedan fuera.
PREFIJOS_PROTEGIDOS = (
    "--color-",
    "--space-",
    "--radius-",
    "--shadow-",
    "--font-",
    "--line-height-",
)

# Extrae el cuerpo del PRIMER bloque `:root { ... }`. Ambos archivos tienen uno
# solo; el resto de bloques de código de las instrucciones no declara tokens.
_RE_ROOT = re.compile(r":root\s*\{(.*?)\}", re.DOTALL)
_RE_COMENTARIO = re.compile(r"/\*.*?\*/", re.DOTALL)
_RE_DECLARACION = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")


class TipoCambio(str, Enum):
    """Naturaleza de una discrepancia entre `app.css` y el catálogo."""

    MODIFICADO = "modificado"
    ELIMINADO = "eliminado"
    ALTA_NO_REGISTRADA = "alta_no_registrada"


@dataclass(frozen=True)
class Discrepancia:
    """Una diferencia concreta detectada por la comprobación."""

    token: str
    tipo: TipoCambio
    valor_canonico: str | None
    valor_actual: str | None


def familia_protegida(nombre: str) -> str | None:
    """Devuelve el prefijo de familia protegida de un token, o ``None``.

    ``None`` significa que el token no está blindado (p. ej. los de layout).
    """
    for prefijo in PREFIJOS_PROTEGIDOS:
        if nombre.startswith(prefijo):
            return prefijo
    return None


def _normalizar(valor: str) -> str:
    """Colapsa espacios en blanco y recorta.

    No elimina espacios internos por completo a propósito: hacerlo rompería
    nombres de fuente entre comillas (``"Segoe UI"`` -> ``"SegoeUI"``, otra
    fuente). Colapsar espacios repetidos basta para que el orden y el sangrado
    no generen falsos positivos (FR-009).
    """
    return " ".join(valor.split())


def parsear_root(texto: str) -> dict[str, str]:
    """Extrae los tokens ``--nombre: valor`` del bloque ``:root`` de un texto.

    Ignora comentarios y el orden de declaración, y admite varias
    declaraciones en una misma línea (``--space-1: 4px; --space-2: 8px;``).
    El resultado es un diccionario, así que reordenar no altera la comparación
    (FR-008, FR-009).
    """
    coincidencia = _RE_ROOT.search(texto)
    cuerpo = coincidencia.group(1) if coincidencia else ""
    cuerpo = _RE_COMENTARIO.sub("", cuerpo)
    return {
        nombre: _normalizar(valor) for nombre, valor in _RE_DECLARACION.findall(cuerpo)
    }


def comparar(catalogo: dict[str, str], actual: dict[str, str]) -> list[Discrepancia]:
    """Compara el estado actual contra el catálogo y devuelve las diferencias.

    Detecta las tres operaciones (D-006):

    - **modificado**: token en ambos con valor distinto (FR-005).
    - **eliminado**: token canónico ausente del estado actual (FR-006).
    - **alta_no_registrada**: token de familia protegida presente en el estado
      actual pero ausente del catálogo (FR-007).

    Solo se consideran los tokens de familia protegida; los de layout se
    ignoran en ambos lados.
    """
    cat = {n: v for n, v in catalogo.items() if familia_protegida(n)}
    act = {n: v for n, v in actual.items() if familia_protegida(n)}

    discrepancias: list[Discrepancia] = []

    for token, valor_canonico in cat.items():
        if token not in act:
            discrepancias.append(
                Discrepancia(token, TipoCambio.ELIMINADO, valor_canonico, None)
            )
        elif act[token] != valor_canonico:
            discrepancias.append(
                Discrepancia(token, TipoCambio.MODIFICADO, valor_canonico, act[token])
            )

    for token, valor_actual in act.items():
        if token not in cat:
            discrepancias.append(
                Discrepancia(token, TipoCambio.ALTA_NO_REGISTRADA, None, valor_actual)
            )

    return sorted(discrepancias, key=lambda d: d.token)


def _formatear(discrepancias: list[Discrepancia]) -> str:
    """Construye el mensaje de fallo enumerando cada discrepancia."""
    lineas = ["Discrepancias en tokens visuales canónicos (Principio VIII):"]
    for d in discrepancias:
        if d.tipo is TipoCambio.MODIFICADO:
            lineas.append(
                f"  - {d.token}  MODIFICADO   "
                f"canónico={d.valor_canonico}  actual={d.valor_actual}"
            )
        elif d.tipo is TipoCambio.ELIMINADO:
            lineas.append(
                f"  - {d.token}  ELIMINADO   "
                f"canónico={d.valor_canonico}  actual=(ausente)"
            )
        else:
            lineas.append(
                f"  - {d.token}  ALTA NO REGISTRADA   actual={d.valor_actual}"
            )
    lineas.append("")
    lineas.append("Para autorizar un cambio de token, ver:")
    lineas.append("  .specify/specs/002-blindar-tokens-visuales/quickstart.md")
    return "\n".join(lineas)


def test_tokens_conformes() -> None:
    """`app.css` reproduce el catálogo canónico sin discrepancias.

    Esta es la puerta: si alguien cambia un token de `app.css` sin actualizar
    el catálogo de la fuente operativa, esta prueba falla y nombra el token.
    """
    catalogo = parsear_root(RUTA_CATALOGO.read_text(encoding="utf-8"))
    actual = parsear_root(RUTA_APP_CSS.read_text(encoding="utf-8"))

    discrepancias = comparar(catalogo, actual)

    assert not discrepancias, _formatear(discrepancias)


# --- Cobertura de la propia comprobación (Fase 3) ---
#
# Los casos siguientes ejercen `comparar` con catálogos y estados sintéticos en
# memoria, para demostrar que detecta las tres operaciones y que no da falsos
# positivos por forma. No leen archivos del repo.

_CATALOGO_BASE = {
    "--color-accent": "#2563eb",
    "--radius-md": "10px",
    "--space-4": "16px",
}


def test_detecta_modificacion() -> None:
    """Un valor alterado se reporta como MODIFICADO, con ambos valores (FR-005)."""
    actual = {**_CATALOGO_BASE, "--color-accent": "#7c3aed"}

    discrepancias = comparar(_CATALOGO_BASE, actual)

    assert len(discrepancias) == 1
    d = discrepancias[0]
    assert d.token == "--color-accent"
    assert d.tipo is TipoCambio.MODIFICADO
    assert d.valor_canonico == "#2563eb"
    assert d.valor_actual == "#7c3aed"


def test_detecta_eliminacion() -> None:
    """Un token canónico ausente se reporta como ELIMINADO (FR-006)."""
    actual = {k: v for k, v in _CATALOGO_BASE.items() if k != "--radius-md"}

    discrepancias = comparar(_CATALOGO_BASE, actual)

    assert len(discrepancias) == 1
    assert discrepancias[0].token == "--radius-md"
    assert discrepancias[0].tipo is TipoCambio.ELIMINADO


def test_detecta_alta_protegida_y_ignora_layout() -> None:
    """Un alta protegida se reporta; una de layout se ignora (FR-007, FR-003)."""
    actual = {
        **_CATALOGO_BASE,
        "--color-brand": "#ff0077",  # alta protegida: debe reportarse
        "--ancho-sidebar": "260px",  # layout: debe ignorarse
    }

    discrepancias = comparar(_CATALOGO_BASE, actual)

    assert len(discrepancias) == 1
    assert discrepancias[0].token == "--color-brand"
    assert discrepancias[0].tipo is TipoCambio.ALTA_NO_REGISTRADA
    assert discrepancias[0].valor_actual == "#ff0077"


def test_sin_falso_positivo_por_forma() -> None:
    """Reordenar y comentar sin cambiar valores no da discrepancias (FR-009, SC-002)."""
    catalogo = parsear_root(
        ":root {\n" "  --color-accent: #2563eb;\n" "  --radius-md: 10px;\n" "}\n"
    )
    # Mismo contenido, otro orden, con comentarios y espaciado distinto.
    actual = parsear_root(
        ":root {\n"
        "  /* radios primero, con comentario */\n"
        "  --radius-md:   10px;\n"
        "\n"
        "  --color-accent: #2563eb; /* acento */\n"
        "}\n"
    )

    assert comparar(catalogo, actual) == []


def test_notacion_equivalente_si_se_reporta() -> None:
    """Reescribir un color en otra notación SÍ se reporta (D-004, caso límite).

    Es intencional: la comprobación compara valores literales, no equivalencia
    cromática. `#2563eb` y `rgb(37,99,235)` son el mismo color, pero reescribir
    uno es un cambio del archivo que debe pasar por el procedimiento. Se
    prefiere detectar de más antes que dejar pasar un cambio real.
    """
    actual = {**_CATALOGO_BASE, "--color-accent": "rgb(37,99,235)"}

    discrepancias = comparar(_CATALOGO_BASE, actual)

    assert len(discrepancias) == 1
    assert discrepancias[0].tipo is TipoCambio.MODIFICADO
