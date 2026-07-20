# Quickstart — Home Rediseñada

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Cómo ver la Home rediseñada y cómo verificar que cumple la gobernanza visual.

> Describe el estado del repositorio **al terminar** la spec 003. Durante la
> implementación aún no aplica.

## Ver la Home

```bash
uv run uvicorn app.main:app --reload
```

Abre `http://127.0.0.1:8000/`. Verás la portada rediseñada con cuatro bloques,
de arriba a abajo:

1. **Cabecera de bienvenida** — un título y un subtítulo.
2. **Métricas** — tres tarjetas (Propiedades activas, Inquilinos, Ingresos).
3. **Accesos rápidos** — atajos a las acciones frecuentes.
4. **Actividad reciente** — una lista de eventos de ejemplo.

La Home no depende de la base de datos: se ve igual aunque esté caída.

## Verificar la gobernanza visual

El valor de esta spec es que el rediseño **no toca** el sistema de diseño. La
prueba objetiva es la comprobación de tokens de la spec 002:

```bash
uv run pytest tests/test_tokens_canonicos.py
```

Debe estar **en verde**: significa que el rediseño no cambió, añadió ni eliminó
ningún token canónico. Si alguien colara un color o una sombra hardcodeada
convertida en token, esta prueba fallaría.

## Las cuatro puertas de calidad

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy --strict app/modules/
uv run pytest
```

Todas en verde, incluidas las pruebas de humo ampliadas de la Home (los 4
bloques y los dos estados de la actividad).

## Ver el estado vacío de la actividad

El bloque de actividad tiene dos estados. Para ver el **vacío**, pasa una lista
vacía al render (o borra temporalmente las filas de `ACTIVIDAD_DEMO` en
`app/main.py`): la Home mostrará el icono `info`, un mensaje y una llamada a la
acción, en lugar de la lista.

## Si el rediseño necesitara un token nuevo

No debería —está resuelto de forma puramente compositiva—, pero si en una
iteración futura hiciera falta un color, espaciado, radio, sombra o tipografía
nuevos, **no se añade sobre la marcha**. Se sigue el procedimiento del Principio
VIII: autorizarlo en una spec, trazarlo a una tarea, y actualizar
`.github/instructions/frontend.instructions.md` y `app.css` en el mismo cambio.
La comprobación de tokens es la que obliga a ello.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `test_tokens_canonicos.py` falla tras el rediseño | Se coló un token nuevo o un valor cambiado en `app.css` | Revertir al catálogo, o autorizar el cambio por el procedimiento del Principio VIII |
| La Home no carga tras el renombrado | `GET /` sigue apuntando a `dashboard.html` | Verificar que `main.py` referencia `index.html` (FR-001a) |
| Un bloque usa un color que no cuadra | Valor hardcodeado en la plantilla o el componente | Sustituir por el token `:root` correspondiente (FR-006) |
