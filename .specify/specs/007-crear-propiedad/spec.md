# Feature Specification: Alta de Propiedad

**Feature Branch**: `007-crear-propiedad`

**Created**: 2026-07-22

**Status**: Draft

**Input**: Crear una nueva propiedad desde una página/formulario server-rendered,
con validaciones obligatorias, valores por defecto, id autogenerado, estado
inicial `disponible` e imagen generada automáticamente. Acceso desde el botón
«Nueva propiedad» del navbar.

> Aplica la **gobernanza vigente** (constitución + instrucciones del repo). Esta
> spec sólo fija lo específico de la feature; no repite principios globales
> (vertical slice, async, DTO, server-rendered, idioma, blindaje de tokens, etc.).

## Clarifications

### Session 2026-07-23

Agrega en Clarifications (nueva sesión):
- Q: ¿Qué debe ocurrir si el POST llega sin claves del formulario o con body vacío?
- A: El flujo de alta debe mantenerse en validación de dominio server-rendered, retornando HTML del formulario con errores inline por campo; no se debe exponer respuesta JSON 422 al usuario de la UI web.


### Session 2026-07-22

- Q: ¿Cómo se materializa la imagen frente al invariante de imágenes locales
  (spec 004)? → A: Al crear, el servidor **descarga** la imagen de
  `picsum.photos` (cliente HTTP async ya presente) y la **guarda localmente** en
  `app/static`; se persiste una **ruta local**. Ante fallo de picsum se usa una
  imagen de reemplazo local. Así el invariante «ninguna imagen es URL http» y su
  prueba (SC-006) siguen en verde.
- Q: ¿Cómo se tratan `ciudad` y `area` (columnas NOT NULL) en el alta? → A: son
  **campos del formulario, obligatorios**; `area` es entero > 0.
- Q: ¿Rangos de negocio de `habitaciones`, `banos` y `area`? → A: `habitaciones`
  entero **1–20**, `banos` entero **1–10**, `area` entero **> 0**.

## Objetivo

Permitir dar de alta una propiedad desde una pantalla dedicada: el usuario
completa un formulario, el sistema valida, aplica los valores por defecto,
genera la imagen y persiste la propiedad, que a partir de ese momento aparece en
el listado `/propiedades`.

## Alcance

- Pantalla/página de creación con formulario.
- Endpoint de creación (alta) que valida y persiste.
- Validaciones de campos obligatorios y de reglas de negocio.
- Valores por defecto (estado `disponible`, imagen generada, id autogenerado).
- Generación automática de imagen a partir de `picsum.photos`.
- Botón «Nueva propiedad» en el navbar que navega a la página de creación.
- Pruebas de validación y de creación exitosa.

## No Alcance

- Editar o eliminar propiedades.
- Filtros, búsqueda, ordenamiento o paginación.
- Cambios de diseño global más allá del mínimo para habilitar la navegación
  (botón del navbar) y el formulario.
- Nuevos frameworks CSS/JS o dependencias externas de terceros en el navegador.
- Carga de imágenes subidas por el usuario (la imagen se genera automáticamente).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Crear una propiedad con datos válidos (Priority: P1)

Como usuario, quiero completar un formulario con los datos de una propiedad y
guardarla, para que quede registrada y visible en el listado.

**Why this priority**: es el corazón de la feature y el MVP; sin el alta con
datos válidos nada más aporta valor.

**Independent Test**: enviar el formulario con datos válidos y verificar que la
propiedad queda persistida con id autogenerado, estado `disponible` e imagen
generada, y que aparece en `/propiedades`.

**Acceptance Scenarios**:

1. **Given** el formulario con título, dirección, precio, habitaciones y baños
   válidos, **When** el usuario envía, **Then** se crea la propiedad con un id
   nuevo, estado `disponible` e imagen generada automáticamente.
2. **Given** una propiedad recién creada, **When** el usuario ve `/propiedades`,
   **Then** aparece su card con esos datos.

---

### User Story 2 - Ser guiado cuando los datos son inválidos (Priority: P2)

Como usuario, quiero ver errores claros cuando falta un campo obligatorio o un
valor no es válido, para corregir sin perder lo que ya escribí.

**Why this priority**: la validación protege la integridad de los datos y la
experiencia; depende de que exista el formulario (P1).

**Independent Test**: enviar el formulario con campos vacíos o valores inválidos
y verificar que no se crea nada y que se muestran mensajes de error por campo,
conservando lo introducido.

**Acceptance Scenarios**:

1. **Given** un campo obligatorio vacío (o sólo espacios), **When** el usuario
   envía, **Then** no se crea la propiedad y se muestra un error en ese campo.
2. **Given** un precio no numérico o ≤ 0, **When** el usuario envía, **Then** no
   se crea y se muestra el error correspondiente.
3. **Given** habitaciones o baños no numéricos o fuera de rango, **When** el
   usuario envía, **Then** no se crea y se muestra el error correspondiente.

---

### User Story 3 - Llegar a la creación desde el navbar (Priority: P3)

Como usuario, quiero un botón «Nueva propiedad» en la barra superior que me lleve
a la pantalla de creación, para iniciar el alta de forma evidente.

**Why this priority**: hace la funcionalidad descubrible; depende de que la
página de creación (P1) exista.

**Independent Test**: pulsar «Nueva propiedad» en el navbar y comprobar que
navega a la página de creación.

**Acceptance Scenarios**:

1. **Given** cualquier página con el navbar, **When** el usuario ve la barra
   superior, **Then** existe un botón «Nueva propiedad» que apunta a la ruta de
   creación.

### Edge Cases

- **Campos con solo espacios**: se consideran vacíos (se recortan antes de
  validar); un campo obligatorio con solo espacios falla la validación.
- **precio_mensual inválido**: vacío, no numérico o ≤ 0 → rechazado con error.
- **habitaciones / banos inválidos**: vacío, no numérico o fuera de rango
  (`habitaciones` 1–20, `banos` 1–10) → rechazado con error.
- **area inválida**: vacía, no numérica o ≤ 0 → rechazada con error.
- **Fallo temporal de `picsum.photos`**: el alta no se rompe por la imagen; se
  persiste una imagen de reemplazo local (FR-008).
- **ciudad y area**: son campos obligatorios del formulario (columnas NOT NULL);
  con solo espacios (ciudad) o valor no válido (area) fallan la validación.
- **Reenvío tras crear**: al crear con éxito, el usuario es llevado al listado
  (patrón POST-Redirect-GET) para evitar doble alta por recarga (ver Supuestos).
- **Envío con body sin claves esperadas (titulo, direccion, precio_mensual, habitaciones, banos)**: el sistema debe   tratarlo como entrada inválida, renderizar formulario con errores por campo y no persistir.
- **Envío con Content-Type inesperado o payload incompleto desde cliente web**: el sistema debe responder en modo formulario (HTML) con feedback accionable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema DEBE exponer una página server-rendered con un
  formulario para dar de alta una propiedad.
- **FR-002**: El sistema DEBE generar automáticamente un **id** nuevo al crear.
- **FR-003**: El sistema DEBE rechazar la creación si falta cualquiera de:
  `titulo`, `direccion`, `ciudad`, `precio_mensual`, `habitaciones`, `banos`,
  `area`. Un valor con solo espacios cuenta como faltante.
- **FR-004**: El sistema DEBE asignar `estado = disponible` por defecto al crear.
- **FR-005**: El sistema DEBE validar que `precio_mensual` es numérico y > 0, y
  que `area` es entero y > 0.
- **FR-006**: El sistema DEBE validar que `habitaciones` (entero 1–20) y `banos`
  (entero 1–10) están dentro del rango de negocio.
- **FR-007**: El sistema DEBE generar automáticamente la imagen de la propiedad a
  partir de `picsum.photos`, sin que el usuario la suba: la **descarga** en el
  servidor y la **guarda localmente**, persistiendo una **ruta local** (nunca una
  URL externa), preservando el invariante de imágenes del proyecto.
- **FR-008**: Ante un fallo de `picsum.photos`, el alta **no** debe romperse: se
  persiste una **imagen de reemplazo local** y la creación se completa.
- **FR-009**: Con datos válidos, el sistema DEBE persistir la propiedad y
  reflejarla en el listado `/propiedades`.
- **FR-010**: Con datos inválidos, el sistema **NO** DEBE persistir nada y DEBE
  mostrar errores claros por campo, conservando los valores introducidos.
- **FR-011**: El navbar DEBE incluir un botón **«Nueva propiedad»** que navega a
  la página de creación.
- **FR-012**: El alta DEBE resolverse dentro del vertical slice de propiedades
  (servicio + repositorio), sin lógica de negocio en las plantillas.
- **FR-UI-001**: La feature DEBE mantener los tokens y hex canónicos; sólo
  consume tokens existentes.
- **FR-UI-002**: El sistema NO DEBE introducir paletas alternativas ni
  reemplazos de tokens. El CSS nuevo se limita a maquetación del formulario y del
  botón (fuera del catálogo de tokens).
- **FR-013**: El endpoint POST de alta debe delegar la obligatoriedad de campos al servicio de dominio para garantizar validación uniforme y mensajes de negocio.
- **FR-014**: Para solicitudes provenientes del formulario web, el sistema no debe devolver JSON 422 por campos faltantes; debe responder con HTML del formulario y errores inline por campo.
-**FR-015**: Ante payload vacío o incompleto, no se debe crear registro y se deben preservar los valores válidos enviados.


### Key Entities *(include if feature involves data)*

- **Propiedad**: entidad existente del dominio (spec 004). Esta feature **crea**
  instancias. Campos: `titulo`, `direccion`, `ciudad`, `precio_mensual`,
  `habitaciones`, `banos`, `area`, `estado`, `imagen`, más `id` y timestamps
  gestionados por el sistema.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Con datos válidos, el alta crea exactamente una propiedad nueva
  (el conteo de propiedades aumenta en 1) con id autogenerado y estado
  `disponible`.
- **SC-002**: El 100 % de las propiedades creadas tiene una imagen asociada (o su
  reemplazo ante fallo), y ninguna deja el campo de imagen vacío.
- **SC-003**: Con cualquier campo obligatorio faltante o inválido, el conteo de
  propiedades **no** cambia y se muestra al menos un error por el campo afectado.
- **SC-004**: Desde el navbar, «Nueva propiedad» lleva a la pantalla de creación
  en un solo paso.
- **SC-005**: Existen pruebas automatizadas de: validación (rechazo por campo),
  creación exitosa (id/estado/imagen), y navegación desde el navbar.
- **SC-006**: El invariante de imágenes del proyecto se mantiene: la comprobación
  existente sobre el origen de las imágenes sigue en verde tras el alta.
- **SC-UI-001**: La verificación estática de tokens sigue en verde; cero altas o
  cambios de token.
- **SC-007**: 100% de envíos inválidos desde UI web devuelven respuesta HTML del formulario con errores de dominio, sin fuga de errores técnicos JSON 422 al usuario final.

## Riesgos y Dependencias

- **Depende de**: dominio propiedades con persistencia (spec 004); listado
  `/propiedades` (spec 006); layout base, navbar y componentes de formulario
  existentes; cliente HTTP async ya presente en el stack.
- **Riesgo (imagen externa vs invariante local)**: usar `picsum.photos` como URL
  externa contradiría el invariante de imágenes locales (spec 004) y el espíritu
  «sin recursos externos». Mitigación: resolver en Clarificaciones y mantener
  SC-006 en verde.
- **Riesgo (fallo de picsum)**: dependencia de un servicio externo en el alta.
  Mitigación: política de reemplazo (FR-008) para no romper el alta.
- **Riesgo (columnas NOT NULL)**: `ciudad` y `area` son obligatorias en el
  modelo pero no en el enunciado. Mitigación: definir su tratamiento
  (Clarificaciones) antes de planificar.
- **Riesgo (VTG)**: el CSS del formulario/botón podría tocar un token por
  descuido. Mitigación: sólo maquetación con tokens existentes; SC-UI-001.

## Assumptions

- **Ruta de creación**: `/propiedades/nueva` (GET muestra el formulario; el envío
  crea). Patrón **POST-Redirect-GET**: tras crear con éxito se redirige a
  `/propiedades`. Se asume por consistencia con el patrón server-rendered del
  proyecto; confirmable en `/speckit-plan`.
- **Reutilización**: se usan los componentes de formulario y estilos ya
  existentes; el alta se apoya en el servicio/repositorio del dominio
  propiedades (añadiendo la operación de creación de forma aditiva).
- **Errores por campo**: se muestran junto a cada campo, conservando lo
  introducido (re-render del formulario con los valores y los mensajes).
- **Sin autenticación/roles nuevos**: no entra control de acceso en esta spec.

## Gobernanza de Tokens Visuales

**¿Esta feature modifica algún token visual canónico?**

- [x] **No.** La feature sólo consume tokens existentes; el CSS nuevo es de
  **maquetación** (formulario y botón «Nueva propiedad»). La comprobación de
  integridad de tokens debe seguir en verde.

> La fuente operativa del catálogo de tokens es
> `.github/instructions/frontend.instructions.md`; la regla de autorización y
> trazabilidad vive en `.specify/memory/constitution.md` (Principio VIII).
