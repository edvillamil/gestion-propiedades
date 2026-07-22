# Especificación de Feature: Dashboard con Datos Reales

**Rama**: `005-dashboard-datos-reales`

**Creada**: 2026-07-21

**Estado**: Borrador

**Entrada**: Reemplazar el mock del dashboard principal por datos reales de la
base de datos para las métricas de propiedades, manteniendo la arquitectura
vertical slice y el contrato de contexto de la Home.

## Objetivo

La Home (`GET /`) muestra hoy métricas **hardcodeadas** (spec 003). Ya existe el
dominio de propiedades con estados persistidos (spec 004), así que los conteos de
propiedades **disponibles** y **rentadas** pueden calcularse de verdad. Esta
feature conecta la Home a esos datos reales, sin rediseñar la interfaz.

Las métricas de **ingresos** y **vencidos** todavía no tienen modelo de datos que
las respalde (no hay rentas ni pagos), así que se muestran en **modo no operativo
explícito**: sin inventar una cifra.

> **Gobernanza**: aplica la gobernanza vigente de la constitución y de las
> instrucciones de frontend/backend. Esta spec no reabre ni repite esas reglas;
> solo describe lo específico de esta feature.

## Alcance

- Calcular desde la base de datos las métricas de **propiedades disponibles** y
  **propiedades rentadas** (conteos por estado del catálogo de la spec 004).
- Reemplazar en la Home los valores hardcodeados de esas dos métricas por los
  reales.
- Conservar el **contrato de contexto** de la vista: la Home sigue recibiendo una
  colección de métricas y de accesos con la misma forma y orden; solo cambia el
  origen de los valores.
- Mantener **ingresos** y **vencidos** en modo no operativo explícito.
- La página server-rendered resuelve los datos vía un **servicio de dashboard**
  (decisión arquitectónica del prompt).

## No Alcance

- **No** se crean módulos de rentas o pagos (el cálculo real de ingresos/vencidos
  es de una spec futura).
- **No** se rediseña la interfaz, ni se tocan tokens visuales, estilos ni
  componentes de presentación.
- **No** se introducen dependencias nuevas.
- **No** se implementa reporting ni analítica histórica.

## Clarificaciones

### Sesión 2026-07-21

- Q: La Home tiene hoy 3 tarjetas (Activas, Inquilinos, Ingresos); el prompt
  nombra 4 métricas. ¿Cuál es el conjunto final? → A: **Cuatro tarjetas**:
  **Disponibles** (real), **Rentadas** (real), **Ingresos** (no operativo),
  **Vencidos** (no operativo). Se reemplaza el conjunto actual de 3 tarjetas.
- Q: ¿Cómo se muestran las métricas no operativas? → A: valor **"—"** más una
  etiqueta secundaria **"No disponible"**, para que quede claro que no hay
  cálculo real, sin inventar cifra.
- Q: ¿Qué componente calcula disponibles/rentadas (fuente y frontera)? → A: un
  **servicio de dashboard nuevo** (`app/modules/dashboard/service.py`) que llama
  a una función **`contar_por_estado` añadida al repositorio de propiedades**
  (spec 004). El dominio posee la consulta; el dashboard agrega para la vista;
  `main.py` invoca el servicio de dashboard. No se consulta la tabla fuera del
  dominio.
- Q: ¿Qué significa «el banner de estado vacío responde al estado real»? → A:
  **Los conteos en 0 son la respuesta.** Con 0 propiedades, Disponibles y
  Rentadas muestran 0; eso es el reflejo honesto del estado vacío. La actividad
  reciente conserva su lógica propia de la spec 003 y **no** se acopla a las
  propiedades. No se introduce ningún banner nuevo (evita scope creep y respeta
  «no rediseñar UI»).
- Q: ¿Qué pasa si la base de datos está caída al renderizar la Home? → A: **La
  Home nunca rompe.** Si la consulta de conteos falla, Disponibles y Rentadas
  degradan al mismo indicador **«—» / «No disponible»** (como ingresos/vencidos);
  la página responde `200` y el fallo se registra. Cero distingue «no hay
  propiedades» de «no pude consultar»: por eso el fallo NO muestra 0.
- Q: ¿Se requiere un endpoint HTTP adicional en esta iteración? → A: **No.** La
  Home server-rendered resuelve los conteos en su render; no hay requisito de
  refresco parcial que justifique un endpoint. Confirmado (FR-008).

## Historias de Usuario

### Historia de Usuario 1 - Ver conteos reales de propiedades (Prioridad: P1)

Una persona abre la Home y ve, en las tarjetas de métrica, **cuántas propiedades
están disponibles y cuántas rentadas** de verdad, calculadas desde la base de
datos, no valores inventados.

**Por qué esta prioridad**: es el núcleo de la feature —conectar la Home a datos
reales— y lo único que aporta valor visible. Entregado solo esto, el dashboard
deja de mentir.

**Prueba independiente**: se prueba abriendo la Home con propiedades en la base y
comprobando que los valores de Disponibles y Rentadas coinciden con los conteos
reales por estado; al cambiar el estado de una propiedad, los valores cambian.

**Escenarios de aceptación**:

1. **Dado** un conjunto de propiedades con estados conocidos, **Cuando** se abre
   la Home, **Entonces** la tarjeta «Disponibles» muestra el número real de
   propiedades en estado `disponible` y «Rentadas» el de estado `rentada`.
2. **Dado** la Home cargada, **Cuando** una propiedad cambia de estado en la base
   y se recarga, **Entonces** los conteos reflejan el cambio.
3. **Dado** el render de la Home, **Cuando** se inspecciona el contexto de la
   vista, **Entonces** conserva la misma forma y orden de métricas y accesos que
   antes; solo cambia el origen de los valores.

---

### Historia de Usuario 2 - Distinguir lo que aún no se calcula (Prioridad: P2)

La misma persona ve que **Ingresos** y **Vencidos** no muestran una cifra
inventada, sino un indicador claro de que todavía no están disponibles.

**Por qué esta prioridad**: la honestidad del dashboard importa tanto como los
datos reales. Depende de que las tarjetas existan (US1), por eso va después.

**Prueba independiente**: se prueba abriendo la Home y comprobando que Ingresos y
Vencidos muestran «—» con la etiqueta «No disponible», nunca un número.

**Escenarios de aceptación**:

1. **Dado** la Home cargada, **Cuando** se inspeccionan las tarjetas de Ingresos
   y Vencidos, **Entonces** muestran «—» como valor y «No disponible» como
   etiqueta secundaria, sin ninguna cifra.
2. **Dado** el modo no operativo, **Cuando** se revisa el código, **Entonces**
   no existe ningún cálculo, estimación ni valor por defecto numérico para esas
   dos métricas.

---

### Historia de Usuario 3 - Reflejar el estado real cuando no hay datos (Prioridad: P3)

Cuando la base no tiene propiedades, la Home lo refleja con honestidad: los
conteos de Disponibles y Rentadas son **cero**, sin huecos ni mocks.

**Por qué esta prioridad**: cierra el comportamiento ante el caso límite de base
vacía. Depende de US1, por eso va la última.

**Prueba independiente**: se prueba con una base sin propiedades y comprobando
que Disponibles y Rentadas muestran 0.

**Escenarios de aceptación**:

1. **Dado** una base sin propiedades, **Cuando** se abre la Home, **Entonces**
   Disponibles y Rentadas muestran **0** (no un hueco vacío).
2. **Dado** el conjunto de propiedades, **Cuando** todas están en un mismo estado
   (p. ej. todas `disponible`), **Entonces** el conteo de ese estado es el total
   y el otro es 0.

### Casos Límite

- **Base de datos inaccesible al renderizar la Home**: la Home **no rompe** y
  responde `200`. Disponibles y Rentadas degradan al indicador «—» / «No
  disponible» (no muestran 0, que se reserva para «no hay propiedades»); el fallo
  se registra.
- **Cero propiedades**: Disponibles y Rentadas muestran 0 (no un hueco vacío).
- **Estados no contados** (mantenimiento, inactiva): no aparecen como tarjeta
  propia en esta spec; solo se cuentan disponible y rentada.

## Requisitos Funcionales

- **FR-001**: La Home DEBE obtener los conteos de propiedades **disponibles** y
  **rentadas** desde la base de datos, mediante un **servicio de dashboard** que
  la página server-rendered invoca.
- **FR-002**: La Home DEBE **dejar de usar valores hardcodeados** para esas dos
  métricas; los valores renderizados reflejan datos reales persistidos.
- **FR-003**: La Home DEBE presentar **cuatro** tarjetas de métrica, en orden:
  Disponibles (real), Rentadas (real), Ingresos (no operativo), Vencidos (no
  operativo).
- **FR-004**: Las métricas **Ingresos** y **Vencidos** DEBEN mostrarse en modo no
  operativo explícito: valor «—» y etiqueta «No disponible», **sin** cálculo,
  estimación ni cifra por defecto.
- **FR-005**: El sistema DEBE **conservar el contrato de contexto** de la Home: la
  vista sigue recibiendo la colección de métricas y de accesos con la misma forma
  y orden; solo cambia el origen de los valores de Disponibles y Rentadas.
- **FR-006**: Cuando no hay propiedades, Disponibles y Rentadas DEBEN mostrar
  **0** — ese es el reflejo honesto del estado vacío. La actividad reciente
  conserva su lógica propia de la spec 003 y **no** se acopla a los datos de
  propiedades; esta spec no añade ningún banner de «sin datos».
- **FR-007**: El cálculo de las métricas DEBE vivir en un **servicio de
  dashboard** (`app/modules/dashboard/service.py`) que se apoya en una función
  **`contar_por_estado` añadida al repositorio de propiedades**; la vista no
  consulta la base directamente y la consulta del dominio no vive fuera del
  dominio (vertical slice). `main.py` invoca el servicio de dashboard.
- **FR-008**: Esta spec **no** requiere un endpoint HTTP nuevo: la Home
  server-rendered resuelve los datos en su render. (No hay requisito de refresh
  parcial que justifique un endpoint adicional; ver Decisión arquitectónica.)
- **FR-009**: Si la consulta de conteos **falla** (base inaccesible), la Home
  DEBE responder `200` y mostrar Disponibles y Rentadas como «—» / «No
  disponible», **nunca** 0; el fallo DEBE registrarse. La Home nunca propaga el
  error al usuario (coherente con specs 001/003).

## Decisión Arquitectónica

- La página principal server-rendered resuelve los datos a través de un
  **servicio de dashboard**, no consultando la base desde la vista ni desde la
  ruta (aplica la separación vertical slice vigente).
- **No se define endpoint adicional** en esta spec: no hay un requisito concreto
  de refresco parcial (p. ej. HTMX) que aporte valor funcional aquí. Si una spec
  futura necesita refrescar métricas sin recargar, se añadirá entonces.

## Gobernanza de Tokens Visuales (VTG)

**¿Esta feature modifica algún token visual canónico?**

- [X] **No.** Cambia **valores de datos**, no estilos ni tokens. No toca
  `app.css`, `frontend.instructions.md` ni ningún componente de presentación.
- [ ] **Sí.**

- **VTG-001**: Cero cambios de token, estilo o componente. La cuarta tarjeta se
  acomoda en la rejilla existente sin modificar CSS.
- **VTG-002**: La comprobación de integridad de tokens de la spec 002
  (`tests/test_tokens_canonicos.py`) DEBE permanecer **en verde**.

## Criterios de Éxito

- **SC-001**: La Home **no** renderiza valores hardcodeados para Disponibles ni
  Rentadas: ambos provienen de la base de datos, verificable cambiando datos y
  observando el cambio.
- **SC-002**: Con propiedades en la base, «Disponibles» y «Rentadas» coinciden
  **exactamente** con `COUNT` por estado (`disponible`, `rentada`).
- **SC-003**: Ingresos y Vencidos muestran «—» / «No disponible» en el **100 %**
  de las cargas; **cero** cifras inventadas.
- **SC-004**: Con base sin propiedades, Disponibles y Rentadas muestran **0** y la
  actividad muestra su estado vacío.
- **SC-005**: Las pruebas cubren, como mínimo: (a) el **cálculo** de métricas
  desde el repositorio/servicio, y (b) el **render** de la Home con valores
  reales.
- **SC-006**: La comprobación de tokens de la spec 002 sigue **en verde** (cero
  cambios visuales).
- **SC-007**: Con la base de datos inaccesible, la Home responde **`200`** y
  muestra Disponibles/Rentadas como «No disponible» (nunca 0 ni error),
  verificable simulando el fallo de la consulta.

## Riesgos y Dependencias

- **Depende de la spec 004** (dominio propiedades): usa su modelo, su catálogo de
  estados y su repositorio para los conteos.
- **Depende de la spec 003** (Home): reutiliza su plantilla, su contrato de
  contexto y el estado vacío de la actividad.
- **Base de datos caída al renderizar** (resuelto en clarificación, FR-009): la
  Home degrada Disponibles/Rentadas a «No disponible» y responde `200`, sin
  romper. Es la principal diferencia de comportamiento frente a la Home mock.
- **Riesgo — acoplar la vista a la base**: se mitiga con el servicio de dashboard
  (FR-007); la vista no consulta directamente.

## Pendiente para una Spec Futura

- **Ingresos y Vencidos reales**: requieren un modelo de datos de **rentas y
  pagos** que hoy no existe. Cuando exista, una spec futura sustituirá el modo no
  operativo por el cálculo real. Esta spec deja esas dos métricas explícitamente
  como no operativas para no bloquear la entrega de los conteos reales de
  propiedades.
