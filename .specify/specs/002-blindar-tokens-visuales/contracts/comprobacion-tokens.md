# Contrato: Comprobación de integridad de tokens

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-004 a FR-009

Comprobación automatizada que verifica que los tokens visuales canónicos de
`app/static/css/app.css` coinciden con el catálogo autorizado en
`.github/instructions/frontend.instructions.md`. Se ejecuta como prueba de
pytest, dentro de la puerta `uv run pytest` (D-002).

## Entradas

| Fuente | Rol |
|---|---|
| `.github/instructions/frontend.instructions.md`, bloque `:root` | **Registro canónico**: la autoridad sobre nombres y valores |
| `app/static/css/app.css`, bloque `:root` | **Estado actual**: lo que se verifica |

Sin argumentos, sin red, sin base de datos. Solo lee dos archivos del repo.

## Familias protegidas

Un token entra en la comprobación si su nombre empieza por:

`--color-`, `--space-`, `--radius-`, `--shadow-`, `--font-`, `--font-size-`,
`--line-height-`.

Quedan **fuera** (no se comparan): `--ancho-*`, `--alto-*` y cualquier otro token
de maquetación.

## Salida

### Conforme

La prueba **pasa**. `uv run pytest` sigue en verde. Nada que reportar.

### Discrepante

La prueba **falla** con un mensaje que enumera cada diferencia. Por cada una:

- el **nombre** del token,
- el **tipo** de cambio (`modificado`, `eliminado`, `alta_no_registrada`),
- el **valor canónico** y el **valor actual** cuando apliquen.

Ejemplo de mensaje de fallo:

```
Discrepancias en tokens visuales canónicos (Principio VIII):
  - --color-accent  MODIFICADO   canónico=#2563eb  actual=#7c3aed
  - --radius-md     ELIMINADO     canónico=10px     actual=(ausente)
  - --color-brand   ALTA NO REGISTRADA              actual=#ff0077

Para autorizar un cambio de token, ver:
  .specify/specs/002-blindar-tokens-visuales/quickstart.md
```

## Reglas del contrato

1. **La autoridad es el registro canónico** (FR-002). Ante una diferencia, la
   verdad es `frontend.instructions.md`; se corrige `app.css` para alinearlo, no
   al revés.
2. **Comparación por valor literal normalizado** (D-004): se colapsan espacios y
   se ignora el `;` final, pero `#2563eb` y `rgb(37,99,235)` se consideran
   distintos. Se prefiere detectar de más.
3. **Determinista** (FR-008): sobre un mismo estado del repo, mismo veredicto.
4. **Sin falsos positivos por forma** (FR-009): reordenar declaraciones o editar
   comentarios no produce discrepancia.
5. **Detecta las tres operaciones** (FR-005, FR-006, FR-007): modificación,
   eliminación/renombrado y alta no registrada.
6. **No aprueba nada** (fuera de alcance de la spec): decide si hay divergencia,
   no si un cambio está autorizado. La autorización es juicio humano en revisión,
   apoyado en la traza a `tasks.md`.

## Cobertura de pruebas

La propia comprobación se prueba con casos sintéticos (bloque 3 del plan):

| Caso | Espera |
|---|---|
| `app.css` conforme al catálogo | prueba pasa |
| Un valor alterado | falla, tipo `modificado`, con ambos valores |
| Un token canónico eliminado | falla, tipo `eliminado` |
| Un token de familia protegida añadido, no canónico | falla, tipo `alta_no_registrada` |
| Reordenar o comentar sin cambiar valores | pasa (sin falso positivo) |
