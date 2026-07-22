# Checklist de Calidad de la Especificación: Base Inicial de Propiedades

**Propósito**: Validar la completitud y calidad de la especificación antes de pasar a la planificación
**Creado**: 2026-07-19
**Feature**: [spec.md](../spec.md)

## Calidad del Contenido

- [X] Enfocada en valor de negocio (habilitar el dominio propiedades con datos reales)
- [X] Redactada en español, sin mezcla de idiomas
- [X] Todas las secciones obligatorias completadas (User Stories, FR, VTG, Key Entities, SC, Assumptions)

## Completitud de Requisitos

- [X] No quedan marcadores [NEEDS CLARIFICATION]
- [X] Los requisitos son verificables y sin ambigüedad
- [X] Los criterios de éxito son medibles
- [X] Todos los escenarios de aceptación están definidos
- [X] Los casos límite están identificados (los 9 del prompt)
- [X] El alcance está claramente acotado (incluye/no incluye)
- [X] Las dependencias y supuestos están identificados

## Trazabilidad (exigida por el prompt)

- [X] Cada regla de negocio obligatoria tiene un FR (FR-001 a FR-009)
- [X] Cada restricción técnica heredada tiene un FR de gobernanza (FR-G-001 a FR-G-015)
- [X] Cada Success Criteria del prompt aparece numerado (SC-001 a SC-009)
- [X] La sección VTG está presente y numerada (VTG-001, VTG-002)
- [X] Los cuatro estados del catálogo están enumerados (disponible, rentada, mantenimiento, inactiva)

## Preparación de la Feature

- [X] Historias de usuario priorizadas P1/P2/P3
- [X] Todos los requisitos funcionales tienen criterios de aceptación o son verificables
- [X] Ningún detalle de implementación innecesario se filtra (salvo las restricciones de gobernanza que el prompt exige encodar como FR)

## Notas

- **Resultado de la validación**: todos los ítems superados.

- **Ubicación de la spec**: se creó en `.specify/specs/004-propiedades-base/`,
  **no** en `specs/` de la raíz como pedía el prompt. Decisión del usuario en
  clarificación: la constitución, CLAUDE.md y las specs 001-003 fijan
  `.specify/specs/` como ubicación canónica; el prompt traía la convención
  genérica de spec-kit sin adaptar. Se priorizó la coherencia del proyecto.

- **Desviación deliberada del "no implementation detail"**: el prompt exige
  explícitamente que las restricciones técnicas heredadas queden como FR
  numerados (FR-G-001 a FR-G-015) para que `speckit.plan` y `speckit.tasks` no
  las reabran. Es una decisión consciente: la spec incluye reglas de
  implementación como requisitos de gobernanza. No es una fuga accidental.

- **Riesgo heredado señalado (D-016 de la spec 001)**: la instancia de Supabase
  tiene tablas ajenas preexistentes. El autogenerate de Alembic podría intentar
  borrarlas. Recogido en Supuestos; el `plan.md` debe resolverlo (filtro
  `include_object` o esquema limpio) antes de generar la migración.

- **VTG = No**: es una feature de backend/datos que no toca frontend. La
  verificación objetiva es la comprobación de tokens de la spec 002 (VTG-002,
  SC-009).
