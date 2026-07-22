# Checklist de Calidad de la Especificación: Dashboard con Datos Reales

**Propósito**: Validar la completitud y calidad de la especificación antes de planificar
**Creado**: 2026-07-21
**Feature**: [spec.md](../spec.md)

## Calidad del Contenido

- [X] Enfocada en la decisión específica de esta feature (datos reales del dashboard)
- [X] No repite reglas globales de la constitución/instrucciones; las referencia como «gobernanza vigente»
- [X] Redactada en español, sin mezcla de idiomas
- [X] Secciones completas: objetivo, alcance, no alcance, historias, criterios, riesgos/dependencias, pendientes

## Completitud de Requisitos

- [X] No quedan marcadores [NEEDS CLARIFICATION]
- [X] Los requisitos son verificables y sin ambigüedad
- [X] Los criterios de éxito son medibles
- [X] Historias de usuario priorizadas P1/P2/P3
- [X] Casos límite identificados (base vacía, base caída, estados no contados)
- [X] Alcance y no alcance claramente acotados
- [X] Dependencias (specs 003 y 004) identificadas
- [X] Se define qué queda pendiente para una spec futura (ingresos/vencidos reales)

## Decisiones Específicas de la Feature

- [X] Set de métricas resuelto: 4 tarjetas (Disponibles, Rentadas, Ingresos, Vencidos)
- [X] Modo no operativo resuelto: «—» + «No disponible», sin cifra inventada
- [X] Decisión de endpoint documentada: no se requiere endpoint nuevo (FR-008)
- [X] Servicio de dashboard como punto de resolución de datos (vertical slice)
- [X] Sección VTG presente: cero cambios de token/estilo (VTG-001/002)

## Notas

- **Ubicación de la spec**: creada en `.specify/specs/005-dashboard-datos-reales/`,
  no en `specs/` de la raíz como pedía el prompt. Es la convención del proyecto
  (constitución, CLAUDE.md, specs 001-004), confirmada por el usuario en la spec
  004. El prompt traía la ruta genérica de spec-kit sin adaptar.

- **Dos clarificaciones resueltas (2026-07-21)**: el conjunto de métricas
  (4 tarjetas) y el modo no operativo («—»/«No disponible»). Ambas eran
  ambigüedades reales: el prompt nombra 4 métricas pero la Home actual tiene 3
  tarjetas con etiquetas distintas.

- **Spec deliberadamente lean**: siguiendo las instrucciones del prompt, no
  reenumera las reglas de gobernanza (FR-G de la 004, tokens, vertical slice);
  las referencia. El foco está en el cambio concreto: mock → datos reales.

- **Frontera con la 004**: los conteos se apoyan en el repositorio de propiedades
  de la spec 004; esta spec no lo modifica, lo consume.
