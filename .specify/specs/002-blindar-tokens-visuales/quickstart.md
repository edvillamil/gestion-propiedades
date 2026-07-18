# Quickstart — Blindaje de Tokens Visuales

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Cómo funciona el blindaje de tokens y cómo cambiar un token de forma legítima.

> Describe el estado del repositorio **al terminar** la spec 002. Durante la
> implementación aún no aplica.

## Qué está blindado

Los **tokens visuales canónicos** de las cinco familias del sistema de diseño:
color, espaciado, radio, sombra y tipografía. Su catálogo y sus valores viven en
`.github/instructions/frontend.instructions.md` (la **autoridad**) y se
materializan en `app/static/css/app.css`.

Las medidas de maquetación (`--ancho-sidebar`, `--alto-navbar`,
`--ancho-max-contenido`) **no** están blindadas: son decisiones de layout.

## Correr la comprobación

Forma parte de las puertas de calidad; corre con las pruebas:

```bash
uv run pytest
```

Si algún token canónico de `app.css` no coincide con el catálogo, la prueba
falla y enumera qué token cambió y de qué valor a qué valor. Con todo conforme,
`pytest` sigue en verde.

Para correr solo esta comprobación:

```bash
uv run pytest tests/test_tokens_canonicos.py
```

## Cambiar un token legítimamente

El Principio VIII de la constitución exige que **todo** cambio de token —cambiar
un valor, añadir uno nuevo o eliminar/renombrar uno existente— sea autorizado y
trazable. El camino:

1. **Autorízalo en una spec.** El cambio debe estar descrito en el `spec.md` de
   una spec aprobada, con su justificación. Si tu spec toca la apariencia, la
   plantilla de spec te lo recuerda en su sección «Gobernanza de Tokens
   Visuales».
2. **Trázalo a una tarea.** El `tasks.md` de esa spec debe contener una tarea
   explícita que realice el cambio de token.
3. **Actualiza la fuente operativa.** En la misma tarea, edita el bloque `:root`
   de `.github/instructions/frontend.instructions.md` con el nuevo valor, alta o
   baja. Esa es la autoridad; si no la actualizas, la comprobación fallará.
4. **Alinea `app.css`.** Refleja el cambio en `app/static/css/app.css`.
5. **Deja la comprobación en verde.** Ejecuta `uv run pytest` y confirma que la
   comprobación de tokens pasa.

Si te saltas el paso 3, la comprobación te lo recuerda: `app.css` tendría un
valor que el catálogo no reconoce.

## Qué pasa si intentas colar un cambio

Si modificas un token en `app.css` sin actualizar el catálogo ni trazarlo a una
tarea, `uv run pytest` **falla** y la integración se detiene, igual que con
cualquier otra puerta de calidad rota. El blindaje no depende de que alguien se
acuerde de revisarlo.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| La comprobación falla con `ALTA NO REGISTRADA` | Añadiste un token de familia protegida a `app.css` sin incorporarlo al catálogo | Añádelo al bloque `:root` de `frontend.instructions.md`, trazado a una tarea |
| Falla con `MODIFICADO` tras un cambio que creías inocuo | Reescribiste un valor en otra notación (p. ej. `rgb()` en vez de hex) | Es un cambio real: pásalo por el procedimiento, o revierte a la notación canónica |
| Falla con `ELIMINADO` | Borraste o renombraste un token canónico | Si fue intencional, autorízalo como baja/cambio; si no, restáuralo |
