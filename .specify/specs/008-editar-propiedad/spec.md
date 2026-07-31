# Feature Specification: Editar Propiedad

**Feature Branch**: `008-editar-propiedad`

**Created**: 2026-07-23

**Status**: Draft

**Input**: Editar una propiedad existente desde el listado. Cada card tiene un
botón «Editar» que abre una página con un formulario **precargado** con los datos
actuales (todos cajas de texto, salvo «estado» que es un dropdown con el estado
actual seleccionado). Al guardar con éxito se redirige al listado con
confirmación; ante error se conserva el formulario con errores inline por campo,
igual que en crear (spec 007).

> Aplica la **gobernanza vigente** (constitución + instrucciones del repo). Esta
> spec sólo fija lo específico de la feature; no repite principios globales
> (vertical slice, async, DTO, server-rendered, idioma, blindaje de tokens, etc.).

## Objetivo

Permitir modificar los datos de una propiedad existente desde una pantalla
dedicada, con el formulario precargado, validación de dominio consistente con la
de crear, y persistencia solo cuando los datos son válidos.

## Alcance

- Botón «Editar» en cada card del listado de propiedades.
- Página de edición que recibe el `id` y precarga el formulario con los datos
  actuales.
- Campo «estado» como **dropdown** con el catálogo de estados y el actual
  seleccionado; el resto de campos como cajas de texto.
- Endpoint de guardado (actualización) que valida y persiste.
- Validación de dominio consistente con crear (trim, requeridos, reglas
  numéricas) y **misma política UI** ante inválido (HTML con errores inline,
  sin JSON 422, sin persistir).
- Redirección al listado con confirmación tras éxito.
- Pruebas de carga del formulario, validación, actualización y navegación.

## No Alcance

- Crear o eliminar propiedades (crear es la spec 007).
- Cambiar la imagen de la propiedad (la edición no regenera ni sustituye imagen).
- Filtros, búsqueda, ordenamiento o paginación del listado.
- Edición inline dentro de la card (la edición ocurre en su propia página).
- Medios-baños / pasos de 0.5 en `banos`: **fuera de alcance** (posible spec
  futura); `banos` sigue siendo entero.
- Nuevos frameworks CSS/JS o dependencias externas; cambios de token/paleta (VTG).

## Clarifications

### Session 2026-07-23

- Q: `banos` es entero en el modelo; el prompt pide pasos de 0.5. ¿Migrar a
  decimal o mantener entero? → A: **Mantener `banos` como entero**, reutilizando
  la validación de crear (1..10 entero). Los medios-baños (pasos de 0.5) quedan
  **fuera de alcance** (posible spec futura); no hay migración ni cambios en la
  card.
- Q: `habitaciones` — ¿1..15 (prompt de editar) o 1..20 (crear 007)? → A:
  **Unificar a 1..15** en la validación de dominio **compartida**, lo que
  actualiza también la validación de crear (007) para mantener consistencia.
- Q: ¿Qué ocurre al abrir la edición de un `id` inexistente? → A: **Redirigir al
  listado `/propiedades` con un aviso** de que la propiedad no existe (no 404).
- Q: Tras guardar (303 PRG a `/propiedades`, sin cuerpo), ¿cómo se muestra la
  confirmación? → A: **Redirigir con un parámetro de query** (p. ej.
  `/propiedades?actualizada=1`); la página del listado (spec 006) lee el flag y
  renderiza una alerta de éxito con el componente `_alerta.html` existente. Sin
  estado de sesión. El aviso de «id inexistente» usa el mismo mecanismo (flag de
  query en el redirect).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Editar una propiedad con datos válidos (Priority: P1)

Como usuario, quiero abrir una propiedad desde su card, modificar sus datos en un
formulario precargado y guardarlos, para mantener la información al día.

**Why this priority**: es el corazón de la feature y el MVP.

**Independent Test**: abrir `Editar` de una propiedad, cambiar un campo válido,
guardar, y verificar que el cambio queda persistido y visible en el listado.

**Acceptance Scenarios**:

1. **Given** una propiedad existente, **When** el usuario abre su edición,
   **Then** el formulario aparece precargado con los valores actuales y el estado
   seleccionado en el dropdown.
2. **Given** cambios válidos, **When** el usuario guarda, **Then** la propiedad se
   actualiza y se redirige al listado con una confirmación visible.

---

### User Story 2 - Ser guiado cuando los datos son inválidos (Priority: P2)

Como usuario, quiero ver errores claros por campo cuando un dato es inválido, sin
perder lo que escribí y sin que se guarde nada.

**Why this priority**: protege la integridad de los datos; depende de P1.

**Independent Test**: enviar la edición con un campo vacío o fuera de rango y
verificar que no se persiste, que se muestran errores inline y que se conserva lo
introducido.

**Acceptance Scenarios**:

1. **Given** un campo obligatorio vacío (o solo espacios), **When** el usuario
   guarda, **Then** no se persiste y se muestra el error en ese campo.
2. **Given** un valor numérico fuera de rango, **When** el usuario guarda,
   **Then** no se persiste y se muestra el error correspondiente.
3. **Given** un envío con body vacío/incompleto desde la UI web, **When** llega al
   servidor, **Then** responde con HTML del formulario y errores de dominio (no un
   JSON 422 técnico).

---

### User Story 3 - Acceder a la edición desde la card (Priority: P3)

Como usuario, quiero un botón «Editar» en cada card del listado que me lleve a la
edición de esa propiedad concreta.

**Why this priority**: hace la funcionalidad descubrible; depende de que la
página de edición (P1) exista.

**Independent Test**: en el listado, pulsar «Editar» de una card y verificar que
navega a la edición de esa propiedad (su `id`).

**Acceptance Scenarios**:

1. **Given** el listado con cards, **When** el usuario ve una card, **Then**
   existe un botón «Editar» que apunta a la ruta de edición de esa propiedad.

### Edge Cases

- **Propiedad inexistente**: abrir la edición de un `id` que no existe → redirige
  a `/propiedades` con un aviso (no 404, no error).
- **Campos con solo espacios**: se consideran vacíos (se recortan antes de
  validar).
- **precio_mensual inválido**: vacío, no numérico o ≤ 0 → rechazado con error.
- **habitaciones fuera de rango** (entero fuera de 1..15) → rechazado con error.
- **banos fuera de rango** (entero fuera de 1..10) → rechazado con error.
- **Body vacío/incompleto o Content-Type inesperado** desde la UI web → HTML del
  formulario con errores, sin persistir, sin JSON 422.
- **Estado fuera del catálogo** (manipulación del dropdown) → rechazado; solo se
  aceptan los estados del catálogo del dominio.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema DEBE mostrar un botón «Editar» en cada card del listado,
  que enlaza a la edición de esa propiedad por su `id`.
- **FR-002**: El sistema DEBE exponer una página de edición que reciba el `id` y
  **precargue** el formulario con los datos actuales de la propiedad.
- **FR-003**: El campo «estado» DEBE ser un dropdown con el catálogo de estados,
  con el estado actual **preseleccionado**; el resto de campos son cajas de texto.
- **FR-004**: El sistema DEBE validar la entrada con **las mismas reglas de
  dominio que crear** (trim, requeridos, `precio_mensual > 0`): `habitaciones`
  entero **1..15**, `banos` entero **1..10**, `area` entero > 0. La validación es
  **compartida** con crear; unificar `habitaciones` a 1..15 actualiza también la
  validación de crear (007).
- **FR-005**: Con datos válidos, el sistema DEBE **actualizar** la propiedad y
  redirigir a `/propiedades` con un **parámetro de query** (p. ej.
  `?actualizada=1`) que el listado lee para mostrar una alerta de éxito con el
  componente de alerta existente.
- **FR-006**: Con datos inválidos —incluido body vacío/incompleto— el sistema
  **NO** DEBE persistir cambios y DEBE responder con **HTML** del formulario con
  errores inline por campo (sin JSON 422), conservando lo introducido (consistente
  con crear, spec 007).
- **FR-007**: El sistema DEBE aceptar en «estado» solo valores del catálogo del
  dominio; un valor fuera del catálogo se rechaza.
- **FR-008**: La edición **NO** DEBE cambiar la imagen ni el `id` de la propiedad.
- **FR-009**: La edición DEBE resolverse dentro del vertical slice de propiedades
  (servicio + repositorio), sin lógica de negocio en las plantillas.
- **FR-010**: Al abrir la edición de un `id` inexistente, el sistema DEBE
  redirigir a `/propiedades` con un aviso (no 404, no error).
- **FR-UI-001**: La feature DEBE mantener los tokens canónicos; sólo consume
  tokens existentes.
- **FR-UI-002**: El CSS nuevo se limita a maquetación (botón «Editar», dropdown,
  formulario); sin altas ni cambios de token.

### Key Entities *(include if feature involves data)*

- **Propiedad**: entidad existente (spec 004). Esta feature la **actualiza** en
  lectura+escritura de sus campos editables: `titulo`, `direccion`, `ciudad`,
  `precio_mensual`, `habitaciones`, `banos`, `area`, `estado`. **No** cambia
  `id`, `imagen` ni los timestamps gestionados por el sistema.

## Acceptance Criteria

- Existe un botón «Editar» por card que lleva a la edición de esa propiedad.
- La edición precarga los valores actuales y el estado seleccionado.
- Con datos válidos, la propiedad se actualiza y se redirige al listado con
  confirmación.
- Con datos inválidos (o body vacío), no se persiste y se muestran errores inline
  en HTML, sin JSON 422.
- El estado solo admite valores del catálogo.
- Existen pruebas de: carga/precarga del formulario, validación (rechazo por
  campo), actualización exitosa y navegación desde la card.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Al guardar cambios válidos, exactamente esa propiedad queda
  actualizada (sus campos reflejan lo enviado) y el conteo total de propiedades
  no cambia.
- **SC-002**: Con cualquier campo inválido o body vacío, la propiedad **no**
  cambia y se muestra al menos un error por el campo afectado, en HTML (nunca un
  JSON 422 al usuario web).
- **SC-003**: La edición precarga el 100 % de los campos editables con los valores
  actuales y el estado correcto seleccionado.
- **SC-004**: Desde cada card, «Editar» lleva a la edición de esa propiedad en un
  solo paso.
- **SC-005**: Existen pruebas automatizadas de precarga, validación, actualización
  y navegación.
- **SC-UI-001**: La verificación estática de tokens sigue en verde; cero cambios
  de token.

## Riesgos y Dependencias

- **Depende de**: dominio propiedades con persistencia (spec 004); listado
  `/propiedades` con cards (spec 006); validación de dominio y política UI de
  crear (spec 007); componentes de formulario/alerta existentes.
- **Riesgo (modelo de datos)**: `banos` es entero en el modelo; pedir pasos de
  0.5 exige cambiar la columna a decimal (migración), afectando a crear (007) y al
  render de la card. Mitigación: resolver en Clarifications; si se adopta, es un
  cambio de dominio explícito y trazable.
- **Riesgo (inconsistencia de rangos)**: 007 valida `habitaciones` 1..20; este
  prompt pide 1..15. Mitigación: unificar la regla en una sola validación de
  dominio compartida.
- **Riesgo (VTG)**: el CSS del botón/dropdown/formulario podría tocar un token.
  Mitigación: sólo maquetación con tokens existentes.

## Assumptions

- **Rutas**: `GET /propiedades/{id}/editar` (form precargado) y
  `POST /propiedades/{id}/editar` (guardar). Patrón **POST-Redirect-GET**: tras
  guardar con éxito se redirige a `/propiedades`. Confirmable en `/speckit-plan`.
- **Validación compartida**: la edición reutiliza la validación de dominio de
  crear (spec 007) para garantizar consistencia; los rangos definitivos surgen de
  las preguntas abiertas.
- **Confirmación**: tras guardar, el redirect lleva un flag de query
  (`?actualizada=1`) que la página del listado (spec 006) lee para renderizar la
  alerta de éxito con `_alerta.html`. Esto implica un ajuste mínimo (solo lectura
  del flag) en la ruta/plantilla del listado; sin componentes ni tokens nuevos.
- **Sin autenticación/roles nuevos**: no entra control de acceso en esta spec.
- **Imagen intacta**: la edición conserva la imagen actual (no se regenera).

## Gobernanza de Tokens Visuales

**¿Esta feature modifica algún token visual canónico?**

- [x] **No.** Sólo consume tokens existentes; el CSS nuevo es maquetación (botón
  «Editar», dropdown de estado, formulario de edición). La comprobación de
  integridad de tokens debe seguir en verde.

> La fuente operativa del catálogo de tokens es
> `.github/instructions/frontend.instructions.md`; la regla de autorización vive
> en `.specify/memory/constitution.md` (Principio VIII).
