"""Pruebas de humo de los dos endpoints transversales (FR-025).

Cubren el contrato de ``/health`` en sus dos ramas y el renderizado del
tablero. No tocan una base de datos real: la sesión se sustituye (D-010), así
que la suite corre sin red ni credenciales.
"""

from collections.abc import Callable, Sequence

import pytest
from httpx import AsyncClient

from app.modules.propiedades.models import EstadoPropiedad
from app.modules.propiedades.schemas import PropiedadCard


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


async def test_propiedades_renderiza_una_card_por_propiedad(
    cliente_con_propiedades: Callable[[Sequence[PropiedadCard]], AsyncClient],
    card_factory: Callable[..., PropiedadCard],
) -> None:
    """`/propiedades` pinta una card por propiedad con sus datos (SC-001, SC-002)."""
    cards = [
        card_factory(titulo="Casa Uno", direccion="1 Calle", precio="$1,200/mes"),
        card_factory(titulo="Casa Dos", direccion="2 Avenida", precio="$2,500/mes"),
    ]
    async with cliente_con_propiedades(cards) as cliente:
        respuesta = await cliente.get("/propiedades")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    assert cuerpo.count("card-propiedad__cuerpo") == 2
    assert "Casa Uno" in cuerpo and "Casa Dos" in cuerpo
    assert "1 Calle" in cuerpo and "2 Avenida" in cuerpo
    assert "$1,200/mes" in cuerpo and "$2,500/mes" in cuerpo
    # Datos visibles de la primera card (habitaciones, baños, área, estado).
    assert "3 hab." in cuerpo
    assert "2 baños" in cuerpo
    assert "120 m²" in cuerpo
    assert "badge-estado" in cuerpo


async def test_propiedades_estado_vacio(
    cliente_con_propiedades: Callable[[Sequence[PropiedadCard]], AsyncClient],
) -> None:
    """Sin propiedades, `/propiedades` responde 200 con estado vacío (FR-008)."""
    async with cliente_con_propiedades([]) as cliente:
        respuesta = await cliente.get("/propiedades")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    assert "data-estado-vacio" in cuerpo
    assert "card-propiedad__cuerpo" not in cuerpo
    assert "propiedades__grid" not in cuerpo


async def test_propiedades_imagen_faltante_muestra_marcador(
    cliente_con_propiedades: Callable[[Sequence[PropiedadCard]], AsyncClient],
    card_factory: Callable[..., PropiedadCard],
) -> None:
    """Una card sin imagen muestra el marcador de reemplazo (SC-002, FR-009)."""
    cards = [card_factory(titulo="Sin Foto", imagen="", tiene_imagen=False)]
    async with cliente_con_propiedades(cards) as cliente:
        respuesta = await cliente.get("/propiedades")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    assert "card-propiedad__placeholder" in cuerpo
    # Sin imagen: no se emite la etiqueta <img> de la card.
    assert "card-propiedad__img" not in cuerpo


async def test_propiedades_sidebar_enlace_y_activo(
    cliente_con_propiedades: Callable[[Sequence[PropiedadCard]], AsyncClient],
    card_factory: Callable[..., PropiedadCard],
) -> None:
    """El sidebar enlaza a /propiedades y la entrada queda activa (SC-004, FR-007)."""
    async with cliente_con_propiedades([card_factory()]) as cliente:
        respuesta = await cliente.get("/propiedades")

    cuerpo = respuesta.text
    assert 'href="/propiedades"' in cuerpo
    assert "sidebar__enlace--activo" in cuerpo
    assert 'aria-current="page"' in cuerpo


_FORM_VALIDO = {
    "titulo": "Casa Nueva",
    "direccion": "10 Palm Ave",
    "ciudad": "Miami",
    "precio_mensual": "1500",
    "habitaciones": "3",
    "banos": "2",
    "area": "88",
}


async def test_form_nueva_propiedad_get(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """`GET /propiedades/nueva` responde 200 con el formulario (FR-001, SC-005)."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/propiedades/nueva")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    for campo in ("titulo", "direccion", "ciudad", "precio_mensual", "habitaciones"):
        assert f'name="{campo}"' in cuerpo


async def test_post_nueva_propiedad_invalida_muestra_errores(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """POST inválido no crea y muestra errores conservando valores (FR-010, SC-003)."""
    datos = {**_FORM_VALIDO, "titulo": "   ", "precio_mensual": "0"}
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post("/propiedades/nueva", data=datos)

    cuerpo = respuesta.text
    assert respuesta.status_code == 400
    assert "campo__error" in cuerpo
    # Conserva un valor válido introducido.
    assert 'value="Miami"' in cuerpo


async def test_post_nueva_propiedad_valida_redirige(
    cliente_db_sana: Callable[[], AsyncClient],
    monkeypatch: "pytest.MonkeyPatch",
) -> None:
    """POST válido crea y redirige (303) a /propiedades (FR-009, SC-001)."""
    from uuid import uuid4

    from app.modules.propiedades.schemas import PropiedadOut

    async def _fake_crear(_sesion: object, _datos: object) -> PropiedadOut:
        from decimal import Decimal

        return PropiedadOut(
            id=uuid4(),
            titulo="Casa Nueva",
            direccion="10 Palm Ave",
            ciudad="Miami",
            precio_mensual=Decimal("1500"),
            habitaciones=3,
            banos=2,
            area=88,
            estado=EstadoPropiedad.DISPONIBLE,
            imagen="/static/img/placeholder-propiedad.svg",
        )

    monkeypatch.setattr("app.modules.propiedades.service.crear_propiedad", _fake_crear)

    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post("/propiedades/nueva", data=_FORM_VALIDO)

    assert respuesta.status_code == 303
    assert respuesta.headers["location"] == "/propiedades"


async def test_post_alta_body_vacio_devuelve_html_400_sin_persistir(
    cliente_db_sana: Callable[[], AsyncClient],
    monkeypatch: "pytest.MonkeyPatch",
) -> None:
    """Body vacío/incompleto ⇒ HTML 400 con errores, sin persistir (FR-015, T6.3)."""
    llamado = {"crear": False}

    async def _spy_crear(_sesion: object, _datos: object) -> None:
        llamado["crear"] = True

    monkeypatch.setattr("app.modules.propiedades.service.crear_propiedad", _spy_crear)

    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post("/propiedades/nueva", data={})

    assert respuesta.status_code == 400
    assert respuesta.headers["content-type"].startswith("text/html")
    assert "campo__error" in respuesta.text
    # No se intentó crear nada.
    assert llamado["crear"] is False


async def test_post_alta_invalida_no_expone_json_422(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """El flujo UI de alta nunca devuelve JSON 422 técnico (FR-014, SC-007, T6.4)."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post("/propiedades/nueva", data={"titulo": ""})

    assert respuesta.status_code != 422
    assert respuesta.status_code == 400
    assert respuesta.headers["content-type"].startswith("text/html")
    # No es el cuerpo JSON típico de FastAPI (`{"detail": [...]}`).
    assert '"detail"' not in respuesta.text
    assert "<form" in respuesta.text


async def test_post_alta_body_vacio_error_en_cada_requerido(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """Con body vacío, cada campo requerido muestra su error inline (SC-007, T6.5)."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post("/propiedades/nueva", data={})

    cuerpo = respuesta.text
    assert respuesta.status_code == 400
    # Un mensaje de error inline por cada uno de los siete campos obligatorios.
    assert cuerpo.count("campo__error") == 7
    for campo in (
        "titulo",
        "direccion",
        "ciudad",
        "precio_mensual",
        "habitaciones",
        "banos",
        "area",
    ):
        assert f'id="{campo}-error"' in cuerpo


async def test_navbar_boton_nueva_propiedad(
    cliente_db_sana: Callable[[], AsyncClient],
) -> None:
    """El navbar tiene el botón «Nueva propiedad» a la ruta de alta (FR-011, SC-004)."""
    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get("/propiedades/nueva")

    cuerpo = respuesta.text
    assert 'href="/propiedades/nueva"' in cuerpo
    assert "Nueva propiedad" in cuerpo


def _propiedad_out_fake(estado_valor: str = "rentada") -> object:
    from decimal import Decimal
    from uuid import uuid4

    from app.modules.propiedades.models import EstadoPropiedad
    from app.modules.propiedades.schemas import PropiedadOut

    return PropiedadOut(
        id=uuid4(),
        titulo="Casa Editable",
        direccion="9 Edit St",
        ciudad="Miami",
        precio_mensual=Decimal("1500"),
        habitaciones=3,
        banos=2,
        area=88,
        estado=EstadoPropiedad(estado_valor),
        imagen="/static/img/placeholder-propiedad.svg",
    )


_FORM_EDITAR_VALIDO = {
    "titulo": "Casa Editada",
    "direccion": "9 Edit St",
    "ciudad": "Miami",
    "precio_mensual": "1600",
    "habitaciones": "4",
    "banos": "2",
    "area": "90",
    "estado": "rentada",
}

_ID_DEMO = "11111111-1111-1111-1111-111111111111"


async def test_form_editar_precarga_y_estado_seleccionado(
    cliente_db_sana: Callable[[], AsyncClient],
    monkeypatch: "pytest.MonkeyPatch",
) -> None:
    """GET edición responde 200 precargado con el estado seleccionado (SC-003)."""

    async def _fake_obtener(_sesion: object, _pid: object) -> object:
        return _propiedad_out_fake("rentada")

    monkeypatch.setattr(
        "app.modules.propiedades.service.obtener_para_edicion", _fake_obtener
    )

    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get(f"/propiedades/{_ID_DEMO}/editar")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    assert 'value="Casa Editable"' in cuerpo
    # El estado actual aparece seleccionado en el dropdown.
    assert '<option value="rentada" selected>' in cuerpo


async def test_form_editar_id_inexistente_redirige(
    cliente_db_sana: Callable[[], AsyncClient],
    monkeypatch: "pytest.MonkeyPatch",
) -> None:
    """GET edición de id inexistente → 303 a /propiedades?no_encontrada=1 (FR-010)."""

    async def _fake_none(_sesion: object, _pid: object) -> object | None:
        return None

    monkeypatch.setattr(
        "app.modules.propiedades.service.obtener_para_edicion", _fake_none
    )

    async with cliente_db_sana() as cliente:
        respuesta = await cliente.get(f"/propiedades/{_ID_DEMO}/editar")

    assert respuesta.status_code == 303
    assert respuesta.headers["location"] == "/propiedades?no_encontrada=1"


async def test_post_editar_valido_redirige(
    cliente_db_sana: Callable[[], AsyncClient],
    monkeypatch: "pytest.MonkeyPatch",
) -> None:
    """POST edición válido actualiza y redirige con confirmación (SC-001)."""

    async def _fake_actualizar(_sesion: object, _pid: object, _datos: object) -> object:
        return _propiedad_out_fake("rentada")

    monkeypatch.setattr(
        "app.modules.propiedades.service.actualizar_propiedad", _fake_actualizar
    )

    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post(
            f"/propiedades/{_ID_DEMO}/editar", data=_FORM_EDITAR_VALIDO
        )

    assert respuesta.status_code == 303
    assert respuesta.headers["location"] == "/propiedades?actualizada=1"


async def test_post_editar_invalido_html_400_sin_actualizar(
    cliente_db_sana: Callable[[], AsyncClient],
    monkeypatch: "pytest.MonkeyPatch",
) -> None:
    """POST edición inválido/vacío → 400 HTML, sin actualizar, sin JSON (FR-006)."""
    llamado = {"upd": False}

    async def _spy_actualizar(_s: object, _p: object, _d: object) -> object:
        llamado["upd"] = True
        return _propiedad_out_fake()

    monkeypatch.setattr(
        "app.modules.propiedades.service.actualizar_propiedad", _spy_actualizar
    )

    async with cliente_db_sana() as cliente:
        respuesta = await cliente.post(f"/propiedades/{_ID_DEMO}/editar", data={})

    assert respuesta.status_code == 400
    assert respuesta.headers["content-type"].startswith("text/html")
    assert "campo__error" in respuesta.text
    assert '"detail"' not in respuesta.text
    assert llamado["upd"] is False


async def test_card_incluye_boton_editar(
    cliente_con_propiedades: Callable[[Sequence[PropiedadCard]], AsyncClient],
    card_factory: Callable[..., PropiedadCard],
) -> None:
    """Cada card enlaza a la edición de esa propiedad por su id (SC-004)."""
    from uuid import UUID

    pid = UUID(_ID_DEMO)
    async with cliente_con_propiedades([card_factory(id=pid)]) as cliente:
        respuesta = await cliente.get("/propiedades")

    cuerpo = respuesta.text
    assert f'href="/propiedades/{_ID_DEMO}/editar"' in cuerpo
    assert "Editar" in cuerpo


async def test_listado_muestra_confirmacion_tras_editar(
    cliente_con_propiedades: Callable[[Sequence[PropiedadCard]], AsyncClient],
    card_factory: Callable[..., PropiedadCard],
) -> None:
    """/propiedades?actualizada=1 muestra la alerta de confirmación (SC-005)."""
    async with cliente_con_propiedades([card_factory()]) as cliente:
        respuesta = await cliente.get("/propiedades?actualizada=1")

    cuerpo = respuesta.text
    assert respuesta.status_code == 200
    assert "Propiedad actualizada." in cuerpo
    assert "alerta" in cuerpo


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
