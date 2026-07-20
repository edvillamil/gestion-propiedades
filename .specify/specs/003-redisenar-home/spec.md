# Especificación de Feature: Rediseñar la Home Principal

**Rama**: `003-redisenar-home`

**Creada**: 2026-07-18

**Estado**: Borrador

**Entrada**: Descripción del usuario: "Crear la spec 003-redisenar-home para rediseñar la Home principal, cumpliendo estrictamente la gobernanza visual de frontend.instructions.md y constitution.md. Incluir alcance sobre index.html, base.html, componentes de components y app.css, con user stories priorizadas, criterios de aceptación medibles y sección VTG obligatoria."

## Contexto y Objetivo

La spec 001 dejó una Home de demostración: un tablero con navegación lateral,
barra superior y tres tarjetas de métrica con datos de ejemplo. Cumplió su
función de fijar el sistema visual, pero es un armazón mínimo, no una página
pensada como la puerta de entrada del producto.

Esta iniciativa **rediseña la Home** para convertirla en una portada más rica y
mejor jerarquizada, **sin salirse ni un milímetro de la gobernanza visual** ya
establecida. Ese es el corazón de la spec: demostrar que se puede evolucionar la
apariencia de forma sustancial **consumiendo** el sistema de diseño canónico,
sin tocar los tokens blindados por el Principio VIII.

Dos fuentes rigen esta spec y **no se redefinen aquí**, solo se obedecen:

- **`.github/instructions/frontend.instructions.md`** — la fuente operativa del
  sistema visual: tokens, componentes, layout, accesibilidad y patrón HTMX.
  Todo lo que produzca esta spec DEBE consumir sus tokens y respetar sus reglas.
- **`.specify/memory/constitution.md`** — en particular el **Principio VIII**
  (blindaje de tokens visuales) y el **Principio VI** (idioma español). El
  rediseño no puede cambiar un color, espaciado, radio, sombra o tipografía sin
  autorización trazable; la sección VTG de esta spec declara ese cumplimiento.

## Clarificaciones

### Sesión 2026-07-18

- Q: El brief menciona «index.html», pero la Home hoy es `dashboard.html`. ¿Qué
  nombre de plantilla se usa? → A: **Renombrar `dashboard.html` a `index.html`**
  y ajustar la referencia en `app/main.py` (`GET /`). El nombre del archivo se
  alinea con el brief.
- Q: ¿El rediseño consume solo tokens existentes o puede introducir tokens
  nuevos? → A: **Puede introducir tokens nuevos**, pero cada alta se autoriza por
  el procedimiento del Principio VIII: descrita en esta spec, trazada a una tarea
  de su `tasks.md`, y reflejada en la fuente operativa
  (`frontend.instructions.md`) en el mismo cambio. «Estrictamente la gobernanza»
  no significa congelar los tokens, sino que ningún token entra sin autorización
  trazable. La sección VTG lo declara.
- Q: ¿Cuántos tokens nuevos introduce finalmente el rediseño? → A: **Cero.** El
  rediseño se resuelve de forma **puramente compositiva** con los tokens
  canónicos existentes (las cinco familias). La lista de altas de la VTG queda
  **vacía** y la comprobación de integridad de la spec 002 se mantiene
  trivialmente en verde. La autorización de altas del Principio VIII queda como
  guardarraíl, no como plan de trabajo.
- Q: ¿Cuáles son los bloques exactos de la Home y en qué orden? → A: **Cuatro
  bloques**, de arriba a abajo: (1) **Cabecera de bienvenida** (`h1` + subtítulo),
  (2) **Métricas** (3 tarjetas de métrica), (3) **Accesos rápidos**, (4)
  **Actividad reciente** (lista con estado vacío explícito). Sin bloque «hero»
  adicional.
- Q: ¿Con qué datos se rellena el bloque de actividad reciente? → A: Se
  implementan **ambos estados**: (a) el estado normal con **3–4 filas de ejemplo
  fijas** (evento con su icono del conjunto vendoreado y una marca de tiempo
  relativa), y (b) el **estado vacío** renderizable (icono + mensaje + CTA)
  cuando la lista de actividad viene vacía. Los dos estados se verifican.
- Q: ¿El rediseño usa solo el conjunto de 13 iconos vendoreado o necesita altas
  de icono? → A: **Solo los 13 existentes. Cero altas de icono.** La actividad
  mapea a iconos ya vendoreados (inquilino → `users`, pago → `wallet`, contrato
  → `file-text`) y el estado vacío usa `info`.
- Q: ¿La actividad reciente y la cabecera se extraen como componentes o van
  inline? → A: **Un componente nuevo** `app/templates/components/_actividad_reciente.html`
  (lista + estado vacío). La **cabecera de bienvenida va inline** en
  `index.html`. Métricas y accesos siguen usando sus componentes existentes
  (`_tarjeta_metrica`, `_accesos_rapidos`).

## Escenarios de Usuario y Pruebas *(obligatorio)*

### Historia de Usuario 1 - Encontrar una portada clara y jerarquizada (Prioridad: P1)

Una persona que abre la raíz del sistema encuentra una Home rediseñada: una
cabecera de bienvenida, un bloque de métricas destacado, accesos rápidos a las
acciones frecuentes y una zona de actividad reciente. La información está
jerarquizada —lo más importante primero— y la página se lee de un vistazo, sin
densidad excesiva.

**Por qué esta prioridad**: es el núcleo del rediseño y lo que el usuario ve al
entrar. Entregado solo esto, la Home ya cumple su papel de portada, aunque el
resto de mejoras no exista todavía.

**Prueba independiente**: se prueba abriendo la raíz del sistema y verificando
que la nueva composición se renderiza con sus bloques jerarquizados y sus datos
de ejemplo, usando solo componentes y tokens existentes.

**Escenarios de aceptación**:

1. **Dado** el sistema levantado, **Cuando** se abre la raíz, **Entonces** se
   renderiza la Home rediseñada con **exactamente los cuatro bloques**, en este
   orden: cabecera de bienvenida, métricas, accesos rápidos y actividad reciente.
2. **Dado** la Home rediseñada, **Cuando** se inspecciona cualquier valor visual
   (color, espaciado, radio, sombra, tipografía), **Entonces** proviene de un
   token canónico de `app.css`, sin valores hardcodeados en la plantilla ni en
   los componentes.
3. **Dado** la Home rediseñada, **Cuando** se compara con el tablero anterior,
   **Entonces** la jerarquía visual es evidente: la métrica principal o la
   cabecera destacan sobre el resto por tamaño, peso o posición.

---

### Historia de Usuario 2 - Usar la Home en cualquier dispositivo (Prioridad: P2)

La persona abre la Home desde un móvil, una tablet o un escritorio. En los tres
casos la portada se adapta: los bloques reflujan, la navegación lateral colapsa
donde corresponde y nada se desborda ni queda inalcanzable.

**Por qué esta prioridad**: una portada que solo funciona en escritorio deja
fuera a una parte del público. Depende de US1 (los bloques deben existir antes de
adaptarlos), por eso va después.

**Prueba independiente**: se prueba abriendo la Home y reduciendo el ancho de la
ventana por los puntos de corte del proyecto, verificando reflujo sin
desbordamiento horizontal.

**Escenarios de aceptación**:

1. **Dado** la Home en escritorio, **Cuando** el ancho baja de **1024px**,
   **Entonces** la navegación lateral colapsa a menú accionable y los bloques se
   mantienen legibles.
2. **Dado** la Home, **Cuando** el ancho baja de **640px**, **Entonces** las
   rejillas de métricas y accesos pasan a una sola columna, sin desbordamiento
   horizontal.
3. **Dado** la Home en cualquier ancho entre **360px y 2560px**, **Cuando** se
   inspecciona el layout, **Entonces** no hay desbordamiento horizontal ni
   elementos cortados.

---

### Historia de Usuario 3 - Navegar la Home con teclado y lector de pantalla (Prioridad: P3)

Una persona que navega con teclado o tecnología de asistencia recorre la Home
sin barreras: el foco es visible, el orden es lógico, los encabezados describen
la estructura y cada acción es alcanzable.

**Por qué esta prioridad**: la accesibilidad es un requisito del proyecto, no un
extra. Depende de que la estructura (US1) exista para poder anotarla, por eso va
la última.

**Prueba independiente**: se prueba recorriendo la Home con teclado y revisando
la estructura de encabezados y los atributos de asistencia.

**Escenarios de aceptación**:

1. **Dado** la Home, **Cuando** se navega con teclado, **Entonces** cada
   elemento accionable recibe foco visible y el orden de tabulación sigue la
   lectura natural de la página.
2. **Dado** la Home, **Cuando** se inspecciona la estructura, **Entonces** hay
   un único encabezado de nivel 1 y los bloques usan encabezados jerárquicos
   coherentes (sin saltos de nivel).
3. **Dado** la Home, **Cuando** se revisan las acciones, **Entonces** cada una
   es un `<button>` o un `<a>` con etiqueta accesible, nunca un elemento no
   semántico con manejador de clic.

---

### Casos Límite

- **Bloque de actividad vacío**: si no hay actividad reciente que mostrar, el
  bloque presenta un estado vacío explícito (icono + mensaje), no un hueco en
  blanco.
- **Texto largo en una métrica o acceso**: un valor o etiqueta larga no rompe la
  rejilla ni desborda su tarjeta; se trunca o ajusta con elegancia.
- **Base de datos caída**: la Home sigue renderizando con sus datos de ejemplo;
  no depende de la base de datos (coherente con la spec 001).
- **Ancho mínimo (360px)**: todos los bloques quedan en una columna, legibles,
  sin scroll horizontal.
- **Preferencia de movimiento reducido**: si el rediseño introduce alguna
  transición, respeta `prefers-reduced-motion`.

## Requisitos *(obligatorio)*

### Requisitos Funcionales

#### Composición de la Home

- **FR-001**: El sistema DEBE rediseñar la plantilla de la Home renderizada en la
  raíz (`GET /`), organizándola en **exactamente cuatro bloques**, en este orden
  de arriba a abajo: (1) **Cabecera de bienvenida** (`h1` + subtítulo), (2)
  **Métricas** (3 tarjetas de métrica), (3) **Accesos rápidos**, (4)
  **Actividad reciente** (lista con estado vacío explícito).
- **FR-001a**: La plantilla de la Home DEBE renombrarse de `dashboard.html` a
  `app/templates/index.html`, y la referencia en `app/main.py` (`GET /`) DEBE
  actualizarse en consecuencia. `GET /` sigue sirviendo la Home; solo cambia el
  nombre del archivo.
- **FR-001b**: El rediseño DEBE preservar los marcadores que verifican las
  pruebas de humo existentes de la spec 001: la navegación lateral
  (`class="sidebar"`, heredada de `base.html`) y **exactamente tres** tarjetas de
  métrica (`tarjeta-metrica__valor`). El renombrado y el rediseño no deben romper
  esas pruebas.
- **FR-002**: La Home DEBE seguir renderizándose en el servidor extendiendo el
  layout base compartido (`base.html`), sin introducir frameworks de frontend ni
  JavaScript complejo (Principio de frontend).
- **FR-003**: La Home DEBE mostrar datos de ejemplo fijos, sin consultar la base
  de datos, coherente con el alcance de la spec 001. Los datos reales llegan
  cuando exista un módulo de dominio que los provea.
- **FR-003a**: El bloque de **actividad reciente** DEBE implementar **dos
  estados**: (a) estado normal con **3–4 filas de ejemplo fijas**, cada una con
  su icono del conjunto vendoreado, su texto y una marca de tiempo relativa; y
  (b) **estado vacío** con icono, mensaje y una llamada a la acción, que se
  renderiza cuando la colección de actividad viene vacía. Ambos estados DEBEN
  ser renderizables y verificables.
- **FR-004**: El rediseño DEBE reutilizar los componentes existentes de
  `app/templates/components/` cuando apliquen: `_tarjeta_metrica.html` (métricas)
  y `_accesos_rapidos.html` (accesos). La cabecera de bienvenida va **inline** en
  `index.html`.
- **FR-004a**: El rediseño DEBE crear **un único componente nuevo**,
  `app/templates/components/_actividad_reciente.html`, que renderiza el bloque de
  actividad reciente en sus dos estados (lista con filas y estado vacío). DEBE
  seguir las reglas y el estilo de la fuente operativa de frontend y consumir
  solo tokens canónicos.

#### Layout base y componentes

- **FR-005**: Si el rediseño requiere ajustes en `base.html`, estos DEBEN
  limitarse a estructura y disposición; NO DEBEN alterar el contrato del layout
  (navegación lateral + contenido principal + zona de mensajes efímeros).
- **FR-006**: Los componentes que el rediseño cree o modifique DEBEN consumir sus
  valores visuales exclusivamente desde los tokens canónicos; NINGÚN componente
  fija colores, espaciados, radios, sombras ni tipografía por su cuenta.
- **FR-007**: Todo icono de la Home DEBE ser un SVG del conjunto de 13 ya
  vendoreado, insertado con la macro de iconos; sin webfonts, emojis ni imágenes
  externas. El rediseño **no incorpora iconos nuevos**: la actividad reutiliza
  `users`, `wallet` y `file-text`, y el estado vacío usa `info`. Si hiciera falta
  un icono fuera del conjunto, sería un alta trazada a una tarea (Principio IV),
  no un uso «sobre la marcha».

#### Estilos

- **FR-008**: Las reglas CSS que el rediseño añada DEBEN vivir en
  `app/static/css/app.css`, en la sección correspondiente de su organización de
  siete secciones, y consumir únicamente tokens de `:root`.
- **FR-009**: El sistema NO DEBE cargar estilos, scripts ni recursos desde
  dominios externos; todo se sirve desde el propio sistema.

#### Responsive y accesibilidad

- **FR-010**: La Home DEBE ser responsive con los puntos de corte del proyecto:
  la navegación lateral colapsa por debajo de 1024px y las rejillas pasan a una
  columna por debajo de 640px, sin desbordamiento horizontal en ningún ancho.
- **FR-011**: La Home DEBE cumplir la accesibilidad mínima del proyecto: foco
  visible, jerarquía de encabezados coherente con un único `h1`, elementos
  semánticos para acciones, atributos de asistencia donde apliquen y contraste
  suficiente.

#### Gobernanza visual (estricta)

- **FR-UI-001**: El sistema NO DEBE **modificar ni eliminar** los valores de los
  tokens canónicos existentes definidos en
  `.github/instructions/frontend.instructions.md`, ni sustituirlos por variantes
  equivalentes ni reinterpretaciones.
- **FR-UI-002**: El sistema NO DEBE introducir paletas alternativas ni tokens
  nuevos **sin autorización explícita**. Cada **alta** de token que el rediseño
  necesite DEBE: (a) estar descrita en esta spec, (b) rastrear a una tarea de su
  `tasks.md`, y (c) reflejarse en la fuente operativa
  (`frontend.instructions.md`) y en `app.css` en el mismo cambio, según el
  Principio VIII.
- **FR-012**: El rediseño DEBE resolverse con **cero altas de token** (decisión
  operativa de la clarificación). Al cierre, la comprobación de integridad de
  tokens (spec 002) DEBE estar **en verde sin que se haya tocado el catálogo**.
  El procedimiento de alta autorizada del Principio VIII queda solo como
  guardarraíl de excepción (ver VTG), no como trabajo previsto.
- **FR-013**: Toda la documentación producida por esta spec DEBE estar en
  español, sin mezcla de idiomas.

### Entidades Clave

Esta spec no introduce entidades de dominio ni persistencia. Los únicos
elementos con contenido son de presentación, con datos de ejemplo:

- **Bloque de la Home**: unidad visual jerárquica (cabecera, métricas, accesos,
  actividad). Se compone de componentes existentes y tokens canónicos.
- **Dato de ejemplo**: valor fijo mostrado en un bloque (una métrica, una fila de
  actividad), sin origen en base de datos.

## Criterios de Éxito *(obligatorio)*

### Resultados Medibles

- **SC-001**: La Home rediseñada presenta **los cuatro bloques** jerarquizados
  definidos en FR-001 (cabecera, métricas, accesos rápidos, actividad reciente),
  en ese orden, verificable en el HTML renderizado.
- **SC-002**: **El 100 %** de los valores visuales de la Home (color, espaciado,
  radio, sombra, tipografía) proviene de tokens canónicos; **cero** valores
  hardcodeados en plantillas o componentes nuevos, verificable por inspección.
- **SC-003**: La Home se muestra sin desbordamiento horizontal ni elementos
  cortados en los cuatro tramos **360px, 640px, 1024px y 1920px**.
- **SC-004**: La carga de la Home genera **cero** peticiones a dominios externos,
  verificable en el panel de red.
- **SC-005**: La Home queda visible y utilizable en **menos de 2 segundos** desde
  la petición, en banda ancha típica.
- **SC-006**: La Home tiene **exactamente un** encabezado de nivel 1 y **cero**
  elementos no semánticos con manejador de clic, verificable por inspección.
- **SC-007**: La comprobación de integridad de tokens (spec 002) queda **en
  verde** tras el rediseño, con **cero** altas y **cero** modificaciones en el
  catálogo canónico. (El procedimiento de alta autorizada solo aplicaría si, por
  excepción, se ejerciera el guardarraíl; no es el caso previsto.)
- **SC-008**: **El 100 %** de la documentación de esta spec está en español.

## Supuestos

- **La Home se renombra a `index.html`** (confirmado en clarificación): la
  plantilla `dashboard.html` pasa a `app/templates/index.html` y `GET /` la
  referencia con el nuevo nombre.
- **Cero altas de token** (confirmado en clarificación): el rediseño se resuelve
  de forma puramente compositiva, sin añadir, modificar ni eliminar ningún
  token. El permiso para proponer altas por el procedimiento del Principio VIII
  existe, pero **no se ejerce**. Ver la sección VTG.
- **Datos de ejemplo fijos**: coherente con la spec 001, la Home no consulta la
  base de datos; los valores son de ejemplo hasta que exista un módulo de
  dominio.
- **Sin autenticación**: la Home sigue siendo pública, sin noción de usuario.
- **Puntos de corte**: se asumen los del proyecto (1024px y 640px), fijados en la
  spec 001.

## Dependencias

- **Spec 001 (bootstrap)**: proveyó la Home actual, el layout base, los
  componentes y los tokens que este rediseño consume.
- **Spec 002 (blindaje de tokens)**: su comprobación de integridad debe seguir en
  verde; es el guardarraíl que garantiza que el rediseño no toca tokens.
- **`.github/instructions/frontend.instructions.md`**: fuente operativa del
  sistema visual que el rediseño obedece.
- **`.specify/memory/constitution.md`**: Principios VIII (tokens) y VI (idioma).

## Fuera de Alcance

- **Modificar o eliminar** tokens existentes: prohibido. Solo se permiten
  **altas** de token nuevas, y solo bajo el procedimiento autorizado del
  Principio VIII (ver VTG).
- **Datos reales en la Home**: siguen siendo de ejemplo hasta que un módulo de
  dominio los provea.
- **Módulos de dominio** (propiedades, inquilinos, contratos, pagos): fuera; esta
  spec solo rediseña la portada.
- **Rediseño de otras páginas**: solo la Home.
- **Autenticación, base de datos, backend**: sin cambios.

## Gobernanza de Tokens Visuales (VTG)

**¿Esta feature modifica algún token visual canónico?** (color, espaciado,
radio, sombra o tipografía)

- [X] **No.** Decisión de la clarificación: el rediseño se resuelve de forma
  **puramente compositiva**, con **cero** tokens nuevos. La feature está
  autorizada a proponer altas (permiso), pero **no ejercerá** ese permiso.
- [ ] **Sí.**

**Declaración de cumplimiento del Principio VIII**:

- **Decisión operativa**: **cero altas de token.** El rediseño reutiliza los
  componentes y los tokens canónicos existentes de las cinco familias, sin
  cambiar valores ni añadir tokens. La **lista de altas queda vacía**.
- **Prohibición firme**: está **prohibido modificar o eliminar** el valor de un
  token existente (FR-UI-001). Los colores, espaciados, radios, sombras y
  tipografía ya aprobados son intocables.
- **Guardarraíl (fallback, no plan de trabajo)**: si durante la implementación
  se descubriera la necesidad ineludible de un token nuevo, el trabajo se
  **detiene** y se abre el procedimiento del Principio VIII —declararlo en la
  spec, trazarlo a una tarea, reflejarlo en `frontend.instructions.md` y
  `app.css`— antes de continuar. No se introduce ningún token «sobre la marcha».
- **Verificación objetiva**: al cierre, la prueba de integridad de tokens de la
  spec 002 (`tests/test_tokens_canonicos.py`) DEBE estar **en verde** sin haber
  tocado el catálogo. Un token nuevo en `app.css` que no esté en el catálogo
  hace fallar esa prueba: es el guardarraíl que impide colar un token sin
  autorizar (SC-007, FR-012).
- **Fuente operativa y regla global**: la autoridad del catálogo sigue siendo
  `frontend.instructions.md`; la regla que obliga a autorizar y trazar vive en
  el Principio VIII de `.specify/memory/constitution.md`. Esta spec las obedece,
  no las redefine.
