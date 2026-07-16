# Checklist de Calidad de la Especificación: Bootstrap del Proyecto

**Propósito**: Validar la completitud y calidad de la especificación antes de pasar a la planificación
**Creado**: 2026-07-15
**Feature**: [spec.md](../spec.md)

## Calidad del Contenido

- [X] Sin detalles de implementación (lenguajes, frameworks, APIs)
- [X] Enfocada en valor de usuario y necesidades de negocio
- [X] Redactada para personas interesadas no técnicas
- [X] Todas las secciones obligatorias completadas

## Completitud de Requisitos

- [X] No quedan marcadores [NEEDS CLARIFICATION]
- [X] Los requisitos son verificables y sin ambigüedad
- [X] Los criterios de éxito son medibles
- [X] Los criterios de éxito son agnósticos de tecnología (sin detalles de implementación)
- [X] Todos los escenarios de aceptación están definidos
- [X] Los casos límite están identificados
- [X] El alcance está claramente acotado
- [X] Las dependencias y supuestos están identificados

## Preparación de la Feature

- [X] Todos los requisitos funcionales tienen criterios de aceptación claros
- [X] Los escenarios de usuario cubren los flujos principales
- [X] La feature cumple los resultados medibles definidos en Criterios de Éxito
- [X] Ningún detalle de implementación se filtra a la especificación

## Notas

- **Resultado de la validación**: 16 de 16 ítems superados en la primera iteración.
  Cero marcadores [NEEDS CLARIFICATION].

- **Tensión conocida — spec fundacional vs. agnosticismo tecnológico**: esta es
  una iniciativa de infraestructura, no de dominio, por lo que el criterio "sin
  detalles de implementación" se aplicó así: los 30 requisitos funcionales y los
  10 criterios de éxito describen capacidades y resultados observables sin nombrar
  ninguna herramienta concreta. Las herramientas específicas del stack
  (FastAPI, Jinja2, HTMX, SQLAlchemy, Alembic, Ruff, mypy, uv) quedan
  deliberadamente fuera de la spec: ya están fijadas por el Principio IV de la
  constitución y su elección corresponde al `plan.md`, no a este documento.

- **Excepción acotada y consciente**: las secciones *Supuestos* y *Dependencias*
  sí nombran PostgreSQL gestionado en Supabase. Es intencional — no es una
  decisión de diseño abierta al `plan.md`, sino una restricción de entorno
  preexistente que condiciona los requisitos FR-006 y FR-011 (doble ruta de
  acceso: agrupador en modo transacción para la aplicación, conexión directa
  para migraciones). Documentarla como supuesto es más honesto que ocultarla.

- **Legibilidad para audiencia no técnica**: se superó dentro de lo que permite
  una spec de bootstrap. Los escenarios de usuario y los criterios de éxito son
  legibles sin conocimiento del stack; los requisitos funcionales asumen
  familiaridad con conceptos de desarrollo, porque la persona usuaria de esta
  spec **es** el equipo de desarrollo.

- **Discrepancia detectada — versión de la constitución**: la petición original
  referencia la constitución v1.0.2, pero el repositorio contiene la v1.0.0.
  Se asumió la v1.0.0 vigente (ninguno de sus siete principios entra en
  conflicto con esta spec). Sigue sin confirmar.

- **Revisión posterior a la auditoría (2026-07-15)**: `/speckit-analyze` detectó
  tres problemas críticos que este checklist **no** había captado, y que se
  corrigieron después:
  - **C1**: FR-026 y SC-008 exigían español en «toda la documentación del
    repositorio», lo que era inalcanzable — 30 de 73 archivos `.md` son de la
    herramienta Spec Kit. Además esta misma spec los incumplía, con encabezados
    en inglés heredados de la plantilla. Ámbito acotado y encabezados traducidos.
  - **C2**: la constitución ordenaba unificar el nombre del paquete «antes de la
    primera feature» y nadie lo había recogido. Añadido como FR-028.
  - **C3**: la configuración concreta de ruff se había perdido entre el prompt y
    los artefactos. Recuperada en el plan (D-011).

  Lección para futuras specs: el ítem «ningún detalle de implementación se filtra
  a la especificación» empujó a descartar configuración concreta sin verificar
  que el `plan.md` la recogiera. La agnosticismo tecnológico de la spec solo
  funciona si el plan recupera lo omitido.

- Los ítems marcados como incompletos requieren actualizar la spec antes de
  `/speckit-clarify` o `/speckit-plan`.
