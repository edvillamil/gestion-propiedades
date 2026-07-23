# Feature Specification: Página de Propiedades en Cards

**Feature Branch**: `006-pagina-propiedades-cards`

**Created**: 2026-07-22

**Status**: Draft

**Input**: Página server-rendered que lista todas las propiedades persistidas en
formato de cards (grid responsive), con una ruta dedicada que consulta datos
reales vía servicio + repositorio, y el enlace «Propiedades» del sidebar
apuntando a esa ruta.

> Aplica la **gobernanza vigente** (constitución + instrucciones del repo). Esta
> spec sólo fija lo específico de la feature; no repite principios globales
> (vertical slice, async, DTO de salida, idioma, blindaje de tokens, etc.).

## Clarifications

### Session 2026-07-22

- Q: ¿Qué breakpoints deben regir la cuadrícula 3/2/1 de propiedades? → A:
  Reutilizar los cortes responsive existentes del sistema (desktop-first): 3
  columnas ≥1024px, 2 columnas entre 640px y 1023.98px, 1 columna ≤639.98px
  (mismos `@media` que ya usa `app.css`: 1023.98px y 639.98px).
- Q: ¿Cómo se muestran el precio y el área en cada card? → A: Precio con símbolo
  `$`, separador de miles y sufijo `/mes` (p. ej. `$1,200/mes`); área como
  entero seguido de ` m²` (p. ej. `120 m²`). El formateo lo hace el servicio/DTO
  de la vista, no la plantilla.
- Q: ¿Cómo se resuelve el marcador de imagen faltante/no utilizable? → A: Doble
  red: si la ruta de imagen viene vacía/ausente, el servidor renderiza un bloque
  marcador (verificable en pruebas de render); además el `<img>` lleva un
  `onerror` que sustituye por el marcador si el archivo no carga en el navegador.
  No se descargan recursos externos.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ver el inventario real de propiedades (Priority: P1)

Como usuario del panel, quiero abrir una página que muestre **todas** las
propiedades guardadas en la base como una cuadrícula de cards, cada una con su
imagen, título, dirección, habitaciones, baños, área, precio de renta y estado,
para conocer de un vistazo el inventario real.

**Why this priority**: Es el corazón de la feature y el MVP entregable: sin el
listado con datos reales, nada más aporta valor.

**Independent Test**: Con propiedades sembradas en la base, abrir la ruta de
propiedades y verificar que aparece una card por propiedad con los ocho datos
visibles correctos.

**Acceptance Scenarios**:

1. **Given** la base tiene N propiedades, **When** el usuario abre la página de
   propiedades, **Then** se renderizan exactamente N cards, una por propiedad.
2. **Given** una propiedad con sus datos completos, **When** se renderiza su
   card, **Then** muestra imagen, título, dirección, nº de habitaciones, nº de
   baños, área en m², precio de renta y estado.
3. **Given** la petición de la página, **When** el sistema obtiene las
   propiedades, **Then** los datos provienen de una consulta real a la base
   (servicio + repositorio), no de valores fijos.

---

### User Story 2 - Llegar a la página desde el menú lateral (Priority: P2)

Como usuario, quiero que el enlace **«Propiedades»** del menú lateral me lleve a
esta nueva página, para navegar sin escribir la URL a mano.

**Why this priority**: Hace la funcionalidad descubrible; depende de que la
página (P1) exista.

**Independent Test**: Cargar cualquier página con el sidebar, pulsar
«Propiedades» y comprobar que navega a la ruta real y que esa entrada queda
marcada como activa.

**Acceptance Scenarios**:

1. **Given** el sidebar visible, **When** el usuario mira el enlace
   «Propiedades», **Then** su destino es la ruta real de la página (ya no `#`).
2. **Given** el usuario está en la página de propiedades, **When** se renderiza
   el sidebar, **Then** la entrada «Propiedades» aparece como activa
   (`aria-current="page"`).

---

### User Story 3 - Adaptarse al dispositivo y a los datos incompletos (Priority: P3)

Como usuario en escritorio, tablet o teléfono, quiero que la cuadrícula se
adapte (3, 2 o 1 columnas) y que la página siga siendo usable cuando no hay
propiedades o cuando falta la imagen de alguna, para tener una experiencia
consistente en cualquier situación.

**Why this priority**: Robustez y responsividad; enriquece el MVP pero no lo
bloquea.

**Independent Test**: Redimensionar la ventana a los tres breakpoints y
verificar el número de columnas; vaciar la base y verificar el estado vacío;
forzar una propiedad sin imagen y verificar el marcador de reemplazo.

**Acceptance Scenarios**:

1. **Given** ancho de escritorio, **When** se renderiza la cuadrícula, **Then**
   muestra 3 cards por fila; en tablet, 2; en teléfono, 1.
2. **Given** la base no tiene propiedades, **When** el usuario abre la página,
   **Then** se muestra un estado vacío claro (sin error) en lugar de la
   cuadrícula.
3. **Given** una propiedad sin imagen utilizable, **When** se renderiza su card,
   **Then** el área de imagen muestra un marcador de reemplazo y el resto de la
   card se renderiza con normalidad.
4. **Given** títulos o direcciones muy largos, **When** se renderiza la card,
   **Then** el texto se acomoda sin romper la maquetación de la cuadrícula.

### Edge Cases

- **Sin propiedades**: la página responde igualmente y muestra el estado vacío.
- **Imagen ausente o no utilizable**: se sustituye por un marcador; nunca una
  imagen rota ni un hueco sin estilo.
- **Textos largos** (título/dirección): se contienen dentro de la card sin
  desbordar ni descuadrar el grid.
- **Estados fuera de disponible/rentada** (mantenimiento, inactiva): cada estado
  del catálogo del dominio se muestra con su píldora de color correspondiente.
- **Muchas propiedades en pantalla pequeña**: la cuadrícula colapsa a 1 columna
  y la página sigue navegable por scroll vertical.
- **Base inaccesible durante la petición**: comportamiento según la gobernanza
  vigente de resiliencia; ver Supuestos (no es foco de esta spec).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema DEBE exponer una ruta navegable dedicada,
  server-rendered, que muestre la página de propiedades.
- **FR-002**: La ruta DEBE obtener las propiedades desde la base de datos a
  través de la capa de servicio y repositorio del dominio propiedades (datos
  reales, no fijos), de forma asíncrona.
- **FR-003**: La página DEBE renderizar **una card por propiedad** devuelta.
- **FR-004**: Cada card DEBE mostrar exactamente estos datos visibles: imagen,
  título, dirección, nº de habitaciones, nº de baños, área en m², precio de
  renta y estado. El precio se muestra como `$<miles>/mes` (símbolo `$`,
  separador de miles, sufijo `/mes`) y el área como `<entero> m²`. El formateo
  se resuelve en la capa de servicio/vista (no en la plantilla, FR-011).
- **FR-005**: El estado de cada propiedad DEBE mostrarse como una píldora de
  color, mapeando cada valor del catálogo del dominio a una variante visual
  existente (ver Supuestos para el mapeo).
- **FR-006**: La cuadrícula DEBE ser responsive reutilizando los cortes
  existentes del sistema: 3 columnas ≥1024px, 2 columnas entre 640px y
  1023.98px, 1 columna ≤639.98px, resuelto con CSS propio del proyecto (mismos
  `@media` que ya usa `app.css`; sin frameworks externos ni dependencias nuevas
  ni breakpoints nuevos).
- **FR-007**: El enlace «Propiedades» del menú lateral DEBE apuntar a la ruta
  real de esta página; la entrada DEBE marcarse como activa cuando el usuario
  está en ella.
- **FR-008**: La página DEBE funcionar cuando no existan propiedades, mostrando
  un estado vacío explícito en lugar de la cuadrícula, sin error.
- **FR-009**: Cuando una propiedad no tenga imagen utilizable, la card DEBE
  mostrar un marcador de reemplazo en el área de imagen y renderizar el resto de
  los datos con normalidad. Detección con doble red: (a) si la ruta de imagen
  viene vacía/ausente, el servidor emite el marcador (verificable en render);
  (b) el `<img>` incluye un `onerror` que sustituye por el marcador si el archivo
  no carga en el navegador. Sin recursos externos.
- **FR-010**: La página DEBE convivir dentro del layout base existente
  (`base.html`: sidebar + navbar), sin rediseñar el layout global.
- **FR-011**: El **contrato de contexto** enviado a la plantilla DEBE quedar
  definido explícitamente (colección de propiedades con los campos de FR-004),
  sin que la plantilla contenga lógica de negocio ni acceso a datos.
- **FR-012**: El markup de card empleado DEBE cumplir el diseño solicitado
  (imagen dominante arriba, bloque de información resumida debajo); ver Supuestos
  sobre la reutilización/ajuste del componente de card existente.
- **FR-UI-001**: La feature DEBE mantener los tokens y hex canónicos definidos en
  `.github/instructions/frontend.instructions.md`; sólo consume tokens
  existentes.
- **FR-UI-002**: El sistema NO DEBE introducir paletas alternativas ni
  reemplazos de tokens visuales. Las reglas de CSS nuevas se limitan a
  **maquetación** (cuadrícula, estructura de la card, breakpoints), que queda
  fuera del catálogo de tokens.

### Key Entities *(include if feature involves data)*

- **Propiedad**: entidad ya existente del dominio propiedades (spec 004). Esta
  feature la **consume** en modo lectura; no la modifica ni amplía. Campos
  relevantes para la vista: título, dirección, ciudad, precio de renta,
  habitaciones, baños, área, estado (enumerado del catálogo) e imagen.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Abriendo la página con N propiedades sembradas, se ven N cards, y
  el conteo de cards coincide con el `COUNT` de propiedades de la base.
- **SC-002**: El 100 % de las cards muestra los ocho datos requeridos (imagen o
  su marcador, título, dirección, habitaciones, baños, área, precio, estado).
- **SC-003**: En los tres breakpoints, la cuadrícula presenta 3, 2 y 1 columnas
  respectivamente, verificable de forma determinista.
- **SC-004**: Desde el sidebar, pulsar «Propiedades» lleva a la página en un solo
  paso, y la entrada queda marcada como activa.
- **SC-005**: Con la base sin propiedades, la página responde correctamente y
  muestra el estado vacío, sin traza de error visible.
- **SC-006**: Existen pruebas automatizadas que cubren: obtención de propiedades
  desde servicio/repositorio, render HTML de la página (una card por
  propiedad), destino correcto del enlace del sidebar y comportamiento del
  estado vacío.
- **SC-UI-001**: La verificación estática de tokens (`test_tokens_canonicos.py`)
  sigue en verde; cero altas o cambios de token.
- **SC-UI-002**: `tasks.md` no declara ningún cambio de token visual (no hay
  ninguno que trazar); los cambios de CSS son de maquetación.

## Assumptions

- **Una sola ruta server-rendered**: «endpoint» y «página» son la misma ruta
  `GET` que consulta y renderiza (orden de construcción: ruta + consulta,
  después plantilla). **No** se crea un endpoint JSON/API separado ni
  negociación de contenido: hacerlo sería alcance no solicitado.
- **Reutilización de la capa existente**: la consulta se apoya en el servicio
  `listar_propiedades` y el repositorio `listar` ya existentes (spec 004); esta
  spec no añade nuevas funciones de acceso a datos salvo que la implementación lo
  justifique de forma aditiva.
- **Ubicación de la ruta**: se sigue el patrón server-rendered ya establecido en
  el proyecto para páginas (no existe un `routes.py`; las rutas de página viven
  junto al resto de rutas de la app). La ruta propuesta es `/propiedades`.
- **Componente de card**: se **reelabora el esqueleto existente**
  `_card_propiedad.html`, que la spec 001 dejó deliberadamente incompleto para
  una feature posterior, adaptándolo al contrato real de propiedad (imagen
  dominante arriba, información debajo). Se reutiliza `_badge_estado.html` para
  la píldora de estado. No se crea un segundo componente de card.
- **Mapeo estado → variante de píldora** (usando variantes visuales existentes):
  disponible → «exito», rentada → «acento», mantenimiento → «advertencia»,
  inactiva → «neutro».
- **Orden del listado**: se conserva el orden que ya provee el repositorio
  (por título); esta spec no introduce ordenamiento configurable.
- **Marcador de imagen**: ante imagen ausente, se muestra un bloque de reemplazo
  neutro (icono/placeholder) construido con tokens existentes; no se descarga
  ningún recurso externo.
- **Resiliencia ante base caída**: no es el foco de esta spec; se rige por la
  gobernanza vigente y por el patrón ya usado en el proyecto para páginas.

## Dependencies & Risks

- **Depende de**: dominio propiedades con persistencia y seed (spec 004);
  layout base `base.html`, sidebar `_sidebar.html`, componentes
  `_card_propiedad.html` y `_badge_estado.html`; catálogo de iconos vendoreados.
- **Riesgo (VTG)**: al añadir CSS de cuadrícula/card se podría tocar un token por
  descuido. Mitigación: limitarse a reglas de maquetación y dejar
  `test_tokens_canonicos.py` en verde (SC-UI-001).
- **Riesgo (contrato de card)**: el esqueleto viejo asume campos que ya no
  existen (`renta_mensual`); reelaborarlo mal rompería el render. Mitigación:
  fijar el contrato de contexto explícito (FR-011) y probar el render.
- **Riesgo (imagen)**: rutas de imagen inválidas mostrarían imágenes rotas.
  Mitigación: marcador de reemplazo (FR-009).

## Gobernanza de Tokens Visuales

**¿Esta feature modifica algún token visual canónico?** (color, espaciado,
radio, sombra o tipografía)

- [x] **No.** La feature sólo consume tokens existentes; nada que autorizar. Las
  reglas de CSS que introduce son de **maquetación** (cuadrícula responsive,
  estructura de la card, breakpoints), que la propia gobernanza excluye del
  catálogo de tokens. La comprobación de integridad de tokens debe seguir en
  verde tras el cambio.

> La fuente operativa del catálogo de tokens es
> `.github/instructions/frontend.instructions.md`; la regla que exige
> autorización y trazabilidad vive en `.specify/memory/constitution.md`
> (Principio VIII). Las medidas de maquetación (anchos, altos, columnas) quedan
> fuera de ese catálogo.
