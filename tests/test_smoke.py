"""Pruebas de humo de los dos endpoints transversales (FR-025).

Cubren el contrato de ``/health`` en sus dos ramas y el renderizado del
tablero. No tocan una base de datos real: la sesión se sustituye (D-010), así
que la suite corre sin red ni credenciales.
"""

from collections.abc import Callable

from httpx import AsyncClient


async def test_salud_db_sana_devuelve_200(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """Con la base de datos operativa, ``/health`` responde 200 y ambos ok."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok", "db": "ok"}


async def test_salud_db_caida_devuelve_503(
    cliente_db_caida: Callable[[], AsyncClient],
) -> None:
    """Con la base de datos inaccesible, ``/health`` responde 503 y ambos error.

    El código de estado distingue el fallo sin que el cuerpo cambie de forma
    (FR-009).
    """
    async with cliente_db_caida() as cliente:
        respuesta = await cliente.get("/health")

    assert respuesta.status_code == 503
    assert respuesta.json() == {"status": "error", "db": "error"}


async def test_salud_no_filtra_credenciales(
    cliente_db_caida: Callable[[], AsyncClient],
) -> None:
    """El cuerpo del fallo no expone cadenas de conexión ni trazas (FR-009)."""
    async with cliente_db_caida() as cliente:
        respuesta = await cliente.get("/health")

    cuerpo = respuesta.text.lower()
    for filtrado in ("postgres", "password", "supabase", "traceback", "asyncpg"):
        assert filtrado not in cuerpo


async def test_tablero_devuelve_html(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """El tablero responde 200 con contenido HTML."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/")

    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"].startswith("text/html")


async def test_home_renderiza_sidebar_y_cuatro_tarjetas(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """La Home incluye la navegación lateral y exactamente 4 tarjetas.

    La spec 003 (FR-001b) exige preservar estos marcadores; la spec 005 fija en
    **4** el número de tarjetas de métrica (D-006, FR-003).
    """
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/")

    cuerpo = respuesta.text
    assert 'class="sidebar"' in cuerpo
    assert cuerpo.count("tarjeta-metrica__valor") == 4
    # Las métricas no operativas se muestran; ya no hay valores mock hardcodeados.
    assert "No disponible" in cuerpo
    assert "$24,500" not in cuerpo


async def test_home_renderiza_los_cuatro_bloques(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """La Home rediseñada presenta los cuatro bloques y un único h1 (SC-001, SC-006)."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/")

    cuerpo = respuesta.text
    # Bloque 1: cabecera de bienvenida, con el único h1 de la página.
    assert cuerpo.count("<h1") == 1
    assert "home__bienvenida" in cuerpo
    # Bloque 2: métricas. Bloque 3: accesos. Bloque 4: actividad reciente.
    assert "home__metricas" in cuerpo
    assert "titulo-accesos" in cuerpo
    assert 'class="actividad"' in cuerpo


async def test_home_muestra_conteos_reales(
    cliente_db_con_conteos: Callable[[], AsyncClient],
) -> None:
    """Disponibles/Rentadas renderizan los conteos reales inyectados (SC-002)."""
    async with cliente_db_con_conteos() as cliente:
        respuesta = await cliente.get("/")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    assert cuerpo.count("tarjeta-metrica__valor") == 4
    assert "Disponibles" in cuerpo
    assert "Rentadas" in cuerpo
    # Los conteos conocidos (7 y 3) aparecen como valor de las tarjetas.
    assert '<p class="tarjeta-metrica__valor">7</p>' in cuerpo
    assert '<p class="tarjeta-metrica__valor">3</p>' in cuerpo


async def test_home_degrada_con_base_caida(
    cliente_db_caida: Callable[[], AsyncClient],
) -> None:
    """Con la base caída, la Home responde 200 y degrada, sin romper (FR-009)."""
    async with cliente_db_caida() as cliente:
        respuesta = await cliente.get("/")

    cuerpo = respuesta.text
    # La página no rompe: responde 200 aunque la consulta falle.
    assert respuesta.status_code == 200
    # Disponibles/Rentadas degradan a «No disponible», nunca a un error o traza.
    assert "No disponible" in cuerpo
    assert "traceback" not in cuerpo.lower()
    assert "Disponibles" in cuerpo
    assert "Rentadas" in cuerpo


async def test_home_actividad_estado_normal(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """Con actividad de ejemplo, la Home muestra las filas (FR-003a)."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/")

    cuerpo = respuesta.text
    assert cuerpo.count("actividad__item") == 3
    assert "Nuevo inquilino registrado" in cuerpo
    assert "data-estado-vacio" not in cuerpo


async def test_actividad_estado_vacio() -> None:
    """Con la colección vacía, el componente muestra el estado vacío (FR-003a).

    Se renderiza el componente en aislado con una lista vacía; no requiere
    servidor ni base de datos.
    """
    from app.main import plantillas

    componente = plantillas.env.get_template("components/_actividad_reciente.html")
    cuerpo = componente.render(actividad=[])

    assert "data-estado-vacio" in cuerpo
    assert "actividad__item" not in cuerpo
    assert "actividad__vacio-cta" in cuerpo
