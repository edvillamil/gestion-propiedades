# Iconos

Iconos SVG outline de **[Lucide](https://lucide.dev)**, versión **1.24.0**,
licencia ISC (ver [LICENSE](./LICENSE)).

Los archivos se vendorean **sin alterar su geometría**, tal como exige FR-017a
de la spec 001. Está **prohibido** editarlos a mano o reproducir su trazado:
si necesitas un icono nuevo, descárgalo del repositorio oficial.

## Procedencia

```
https://raw.githubusercontent.com/lucide-icons/lucide/1.24.0/icons/<nombre>.svg
```

## ⚠️ Tres nombres NO coinciden con los de Lucide

Lucide renombró varios iconos a una convención de «forma primero». El proyecto
conserva los nombres originales que fija FR-017 y
`.github/instructions/frontend.instructions.md`, pero **el contenido es el
oficial** y vive en Lucide bajo otro nombre.

Si vas a actualizar uno de estos tres, búscalo en Lucide por su nombre nuevo o
recibirás un **404**:

| Archivo en este proyecto | Nombre real en Lucide |
|---|---|
| `check-circle-2.svg` | `circle-check` |
| `alert-triangle.svg` | `triangle-alert` |
| `alert-circle.svg` | `circle-alert` |

El mapeo está confirmado con los `aliases` que el propio Lucide declara en la
metadata de cada icono. Ojo con `check-circle-2`: su equivalente es
`circle-check`, **no** `circle-check-big` — ese es otro icono, alias del
antiguo `check-circle`.

Los diez restantes conservan su nombre original en Lucide.

## Uso

Nunca los referencies con `<img>` ni por CDN. Se incrustan en línea con la
macro de `app/templates/macros/icons.html`, que preserva `currentColor` para
que el icono herede el color de su contexto:

```jinja
{{ icon("alert-triangle") }}
{{ icon("users", size=24, class="icono--acento") }}
```

## Conjunto actual (13, spec 001)

`layout-dashboard`, `building-2`, `users`, `file-text`, `wallet`, `wrench`,
`settings`, `menu`, `x`, `check-circle-2`, `alert-triangle`, `alert-circle`,
`info`.

Cada icono nuevo DEBE rastrearse a una tarea explícita del `tasks.md` de una
spec aprobada, según el Principio IV de la constitución.
