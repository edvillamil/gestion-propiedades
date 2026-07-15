# Especificación de Feature: Bootstrap del Proyecto

**Feature Branch**: `001-bootstrap-proyecto`

**Created**: 2026-07-15

**Status**: Draft

**Input**: Descripción del usuario: "Crea la spec 001-bootstrap-proyecto. Dejar el esqueleto técnico y visual del sistema Realtor en pie, listo para recibir el primer módulo de dominio en la spec 002. Es la spec fundacional: sin ella las siguientes no se sostienen."

## Contexto y Objetivo

Realtor es un sistema de gestión inmobiliaria que todavía no existe como
aplicación ejecutable: el repositorio solo contiene documentación de proceso y
la constitución del proyecto. Esta iniciativa es **fundacional**: su valor no
es entregar funcionalidad de negocio, sino dejar en pie el esqueleto sobre el
que se apoyarán todas las specs siguientes.

El resultado esperado es un sistema que **arranca, responde y se ve como
Realtor**, con la estructura, el sistema visual y las puertas de calidad ya
definidas, de modo que la spec 002 pueda añadir su módulo de dominio sin tener
que inventar convenciones ni reabrir decisiones estructurales.

Sin esta spec, cada iniciativa posterior tendría que resolver por su cuenta
dónde vive el código, cómo se ve un botón y cómo se verifica la calidad —
exactamente la divergencia que la constitución prohíbe.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Arrancar el sistema y confirmar que está vivo (Priority: P1)

Una persona desarrolladora clona el repositorio por primera vez, instala las
dependencias con un solo comando, levanta el servidor y consulta el endpoint de
salud. La respuesta le confirma en un vistazo dos cosas distintas: que la
aplicación responde y que la base de datos está realmente accesible.

**Why this priority**: Es el mínimo indispensable y bloquea todo lo demás. Sin
un sistema que arranque y que sepa decir si su base de datos responde, ninguna
spec posterior puede desarrollarse ni verificarse. Entregado solo esto, el
equipo ya tiene un sistema desplegable y monitoreable.

**Independent Test**: Se prueba de extremo a extremo instalando dependencias en
una máquina limpia, levantando el servidor y consultando el endpoint de salud.
Entrega valor por sí solo: un servicio verificable y apto para monitoreo.

**Acceptance Scenarios**:

1. **Given** un clon limpio del repositorio con las credenciales de base de
   datos configuradas en el entorno, **When** la persona desarrolladora ejecuta
   la instalación de dependencias, **Then** el proceso termina sin errores y
   deja el entorno listo para ejecutar la aplicación.
2. **Given** el entorno instalado, **When** se levanta el servidor de
   desarrollo, **Then** la aplicación queda escuchando y sirviendo peticiones
   sin errores en el arranque.
3. **Given** la aplicación levantada y la base de datos accesible, **When** se
   consulta el endpoint de salud, **Then** responde con estado satisfactorio
   indicando que tanto la aplicación como la base de datos están operativas.
4. **Given** la aplicación levantada pero la base de datos inaccesible,
   **When** se consulta el endpoint de salud, **Then** la respuesta distingue
   explícitamente que la aplicación responde pero la base de datos no, en lugar
   de fallar por completo o afirmar que todo está bien.
5. **Given** una configuración de entorno incompleta, **When** se intenta
   arrancar la aplicación, **Then** el arranque falla de inmediato con un
   mensaje que nombra qué valor de configuración falta.

---

### User Story 2 - Ver la identidad visual de Realtor funcionando (Priority: P2)

Una persona interesada en el proyecto abre la raíz del sistema y encuentra un
tablero de demostración: navegación lateral, barra superior y tres tarjetas de
métrica con datos de ejemplo. No hay datos reales todavía, pero la apariencia,
la navegación y el comportamiento responsive ya son los definitivos.

**Why this priority**: Convierte el esqueleto en algo demostrable y fija el
sistema visual antes de que existan módulos de dominio. Es lo que permite que
la spec 002 se limite a consumir componentes ya definidos en vez de crearlos.

**Independent Test**: Se prueba abriendo la raíz del sistema en un navegador y
verificando la composición visual y el comportamiento al reducir el ancho de la
ventana. Entrega valor por sí solo: una referencia visual viva y consensuable.

**Acceptance Scenarios**:

1. **Given** la aplicación levantada, **When** se abre la raíz del sistema,
   **Then** se renderiza un tablero con navegación lateral visible, barra
   superior y exactamente tres tarjetas de métrica con datos de ejemplo.
2. **Given** el tablero abierto en un ancho de escritorio, **When** se reduce
   el ancho de la ventana por debajo del punto de corte de tablet, **Then** la
   navegación lateral colapsa a un menú desplegable accionable y el contenido
   principal sigue siendo legible sin desbordamiento horizontal.
3. **Given** el tablero renderizado, **When** se inspecciona cualquier icono de
   la interfaz, **Then** es un gráfico vectorial incrustado en la página que
   hereda el color de su contexto, y no una fuente tipográfica, un emoji ni una
   imagen externa.
4. **Given** el tablero renderizado, **When** se navega con teclado, **Then**
   cada elemento accionable recibe foco visible y la sección de navegación
   activa se anuncia como tal a tecnologías de asistencia.
5. **Given** el sistema en ejecución, **When** se carga cualquier página,
   **Then** todos los recursos de estilo, scripts e iconos se sirven desde el
   propio sistema, sin ninguna petición a dominios externos.

---

### User Story 3 - Partir de una línea base de esquema versionada (Priority: P3)

Una persona desarrolladora aplica las migraciones sobre una base de datos vacía
y obtiene un esquema versionado y reproducible. A partir de ahí, la spec 002
puede añadir sus tablas como un incremento sobre esa línea base en lugar de
inventarla.

**Why this priority**: Es prerequisito del primer módulo de dominio, pero no
bloquea ni el arranque ni la demostración visual, por lo que puede entregarse
después de P1 y P2.

**Independent Test**: Se prueba aplicando las migraciones contra una base de
datos limpia y verificando que el esquema queda registrado en una versión
identificable, y que reaplicarlas no produce cambios.

**Acceptance Scenarios**:

1. **Given** una base de datos accesible sin esquema previo, **When** se aplican
   las migraciones hasta la última versión, **Then** el proceso termina sin
   errores y la base de datos queda marcada con la versión de línea base.
2. **Given** una base de datos ya migrada a la línea base, **When** se vuelven a
   aplicar las migraciones, **Then** el proceso termina sin errores y sin
   modificar el esquema.

---

### User Story 4 - Confiar en puertas de calidad automáticas (Priority: P3)

Una persona desarrolladora ejecuta las verificaciones de calidad del proyecto
—formato, reglas de estilo, tipado estricto y pruebas— y obtiene un veredicto
inequívoco antes de abrir una revisión. Las mismas verificaciones son las que
se exigirán en cada spec futura.

**Why this priority**: Define el estándar que toda spec posterior debe cumplir.
No bloquea el arranque, pero cuanto más tarde se introduzca, más código habrá
que corregir retroactivamente.

**Independent Test**: Se prueba ejecutando cada verificación sobre el
repositorio recién construido y comprobando que todas pasan limpias.

**Acceptance Scenarios**:

1. **Given** el repositorio en su estado final de esta spec, **When** se
   ejecutan las verificaciones de estilo y formato, **Then** pasan sin reportar
   ninguna incidencia.
2. **Given** el repositorio en su estado final de esta spec, **When** se ejecuta
   la verificación de tipado estricto sobre la zona de módulos de dominio,
   **Then** pasa sin reportar ningún error.
3. **Given** el repositorio en su estado final de esta spec, **When** se ejecuta
   la suite de pruebas, **Then** las pruebas de humo de los dos endpoints pasan.
4. **Given** cualquier archivo de documentación del repositorio, **When** se
   revisa su contenido, **Then** está redactado íntegramente en español.

---

### Edge Cases

- **Base de datos caída al arrancar**: la aplicación debe levantar igualmente y
  reportar el fallo a través del endpoint de salud, en lugar de negarse a
  arrancar. El diagnóstico es precisamente la función del endpoint.
- **Credenciales de conexión inválidas**: el endpoint de salud reporta la base
  de datos como no operativa sin exponer credenciales, cadenas de conexión ni
  trazas internas en la respuesta.
- **Base de datos lenta o sin responder**: la comprobación de salud tiene un
  límite de espera acotado y reporta fallo al superarlo, en vez de dejar la
  petición colgada indefinidamente.
- **Icono inexistente solicitado por una plantilla**: el renderizado no debe
  romper la página completa; el fallo debe ser evidente en desarrollo y
  contenido en producción.
- **Ventana muy estrecha (móvil)**: el contenido principal permanece legible sin
  desbordamiento horizontal y la navegación sigue siendo alcanzable.
- **Recarga del tablero con el menú colapsado abierto**: el estado de la
  navegación es predecible y no deja la interfaz en un estado intermedio.

## Requirements *(mandatory)*

### Functional Requirements

#### Estructura y configuración

- **FR-001**: El sistema DEBE organizarse como un único proyecto con la
  estructura de carpetas obligatoria de la constitución, incluyendo una zona de
  módulos de dominio preparada y vacía, lista para recibir el primer módulo en
  la spec 002.
- **FR-002**: El sistema DEBE leer su configuración desde el entorno y exponer,
  como mínimo, los valores de conexión a base de datos (agrupada y directa),
  el entorno de ejecución y el nivel de registro.
- **FR-003**: El sistema DEBE validar la configuración al arrancar y fallar de
  inmediato, nombrando el valor ausente o inválido, si la configuración está
  incompleta.
- **FR-004**: El sistema NO DEBE incluir credenciales ni valores secretos en el
  control de versiones; DEBE proveerse un archivo de ejemplo que documente las
  variables requeridas sin valores reales.
- **FR-005**: El sistema DEBE proveer acceso a la base de datos por petición,
  de forma asíncrona, liberando el recurso al terminar la petición tanto en
  caso de éxito como de error.
- **FR-006**: El acceso a la base de datos DEBE ser compatible con el agrupador
  de conexiones en modo transacción del proveedor gestionado, y DEBE exigir
  conexión cifrada.

#### Salud y observabilidad

- **FR-007**: El sistema DEBE exponer un endpoint de salud que informe por
  separado el estado de la aplicación y el de la base de datos.
- **FR-008**: El endpoint de salud DEBE verificar la conectividad ejecutando una
  consulta real y asíncrona contra la base de datos, no asumiendo el estado.
- **FR-009**: El endpoint de salud DEBE responder satisfactoriamente cuando
  ambos componentes están operativos, y señalar cuál falla cuando alguno no lo
  está, sin exponer datos sensibles.
- **FR-010**: El sistema DEBE emitir registro estructurado en el arranque y en
  los fallos, sin incluir credenciales ni datos sensibles en claro.

#### Base de datos

- **FR-011**: El sistema DEBE gestionar la evolución del esquema mediante
  migraciones versionadas, ejecutadas de forma asíncrona contra la conexión
  directa a la base de datos.
- **FR-012**: El sistema DEBE incluir una migración de línea base aplicable
  sobre una base de datos vacía sin errores, y reaplicable sin efectos.

#### Interfaz y sistema visual

- **FR-013**: El sistema DEBE renderizar en el servidor un tablero de
  demostración en su raíz, compuesto por navegación lateral, barra superior y
  exactamente tres tarjetas de métrica con datos de ejemplo.
- **FR-014**: El sistema DEBE definir un sistema de diseño con tokens
  centralizados (color, espaciado, radios, sombras y tipografía) consumidos por
  todos los componentes; NINGÚN componente debe fijar esos valores por su
  cuenta.
- **FR-015**: La hoja de estilos DEBE ser propia del proyecto y estar organizada
  en las siete secciones definidas por las instrucciones de frontend, sin
  depender de ningún framework de estilos de terceros.
- **FR-016**: El sistema DEBE servir todos sus recursos estáticos —estilos,
  biblioteca de interactividad e iconos— desde el propio sistema, sin ninguna
  petición a dominios externos en tiempo de ejecución.
- **FR-017**: El sistema DEBE incorporar el conjunto inicial de trece iconos
  vectoriales outline definidos por las instrucciones de frontend, uno por
  archivo, incrustados en la página y heredando el color de su contexto.
- **FR-018**: El sistema DEBE proveer un mecanismo único y reutilizable para
  insertar iconos por nombre, con tamaño y clase configurables.
- **FR-019**: El sistema DEBE proveer un layout base compartido con navegación
  lateral, área de contenido principal y una zona designada para mensajes
  efímeros, del que hereden todas las páginas completas.
- **FR-020**: El sistema DEBE proveer los ocho componentes estructurales
  reutilizables definidos por las instrucciones de frontend, listos para ser
  consumidos por los módulos de dominio futuros.
- **FR-021**: El layout DEBE ser responsive: la navegación lateral colapsa a un
  menú accionable por debajo del punto de corte de tablet, sin desbordamiento
  horizontal del contenido.
- **FR-022**: La interfaz DEBE cumplir accesibilidad mínima: foco visible en
  todo elemento accionable, etiquetas asociadas a campos de formulario,
  atributos de asistencia donde apliquen y contraste de texto suficiente.

#### Calidad

- **FR-023**: El proyecto DEBE configurar verificación automática de estilo y
  formato de código, y el repositorio DEBE pasarla limpio al cierre de esta
  spec.
- **FR-024**: El proyecto DEBE configurar verificación de tipado estricto sobre
  la zona de módulos de dominio, y el repositorio DEBE pasarla limpio al cierre
  de esta spec.
- **FR-025**: El proyecto DEBE configurar la ejecución de pruebas asíncronas e
  incluir pruebas de humo que cubran el endpoint de salud y el tablero.
- **FR-026**: Toda la documentación del repositorio DEBE estar redactada
  íntegramente en español, sin mezcla de idiomas dentro de un mismo documento.
- **FR-027**: Las dependencias DEBEN declararse con rangos de versión acotados
  y quedar fijadas en un archivo de bloqueo reproducible.

### Key Entities

Esta spec no introduce entidades de dominio: la zona de módulos queda
deliberadamente vacía. Los únicos elementos con estado son de infraestructura:

- **Configuración de entorno**: conjunto de valores que el sistema necesita para
  operar (conexión agrupada y directa a base de datos, entorno de ejecución,
  nivel de registro). Se provee desde fuera del control de versiones.
- **Versión de esquema**: marca que registra hasta qué migración fue evolucionada
  la base de datos. Su valor inicial es la línea base creada por esta spec.
- **Estado de salud**: lectura instantánea y no persistida que combina la
  disponibilidad de la aplicación y la de la base de datos.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Una persona desarrolladora que parte de un clon limpio y con
  credenciales válidas logra el sistema levantado y respondiendo en **menos de
  10 minutos**, ejecutando **como máximo 3 comandos** y sin consultar
  documentación fuera del repositorio.
- **SC-002**: La consulta de salud responde en **menos de 1 segundo** cuando la
  base de datos está operativa, y en **menos de 5 segundos** reportando el fallo
  cuando no lo está — nunca queda colgada.
- **SC-003**: El tablero de demostración queda visible y utilizable en **menos
  de 2 segundos** desde la petición, en una conexión de banda ancha típica.
- **SC-004**: El tablero se muestra correctamente, sin desbordamiento
  horizontal ni elementos inalcanzables, en **anchos de 360px a 2560px**.
- **SC-005**: La carga de cualquier página genera **cero peticiones a dominios
  externos**, verificable en el panel de red de un navegador.
- **SC-006**: Las cuatro verificaciones de calidad —formato, estilo, tipado
  estricto y pruebas— pasan **al 100 %** sobre el repositorio, y su ejecución
  completa toma **menos de 2 minutos**.
- **SC-007**: **El 100 %** de los iconos de la interfaz son gráficos vectoriales
  servidos por el propio sistema; cero fuentes tipográficas de iconos, emojis o
  imágenes externas.
- **SC-008**: **El 100 %** de los archivos de documentación del repositorio está
  en español, verificable por revisión.
- **SC-009**: Aplicar las migraciones sobre una base de datos vacía deja el
  esquema en la versión de línea base **sin errores**, y reaplicarlas produce
  **cero cambios**.
- **SC-010**: La spec 002 puede añadir su primer módulo de dominio **sin
  modificar** la estructura, el layout base ni los tokens de diseño
  establecidos aquí — solo consumiéndolos.

## Assumptions

- **Proveedor de base de datos**: se asume PostgreSQL gestionado en Supabase,
  con dos rutas de acceso: el agrupador de conexiones en modo transacción para
  la aplicación y la conexión directa para las migraciones. Es la única
  configuración descrita en la petición.
- **Credenciales disponibles**: se asume que quien ejecute el proyecto dispone
  de credenciales válidas del proyecto Supabase y las provee por entorno. Esta
  spec no cubre el aprovisionamiento de la instancia.
- **Sin autenticación**: decisión explícita de la petición. Todos los endpoints
  de esta spec son públicos y no hay noción de usuario. Se asume que el sistema
  no se expone a Internet abierta hasta que una spec futura introduzca control
  de acceso.
- **Datos de ejemplo fijos**: las tres tarjetas de métrica muestran valores
  fijos en el código. No hay consulta a base de datos en el tablero de esta
  spec; los datos reales llegan con la spec 002.
- **Alcance de pruebas**: solo pruebas de humo de los dos endpoints. La
  constitución no fija todavía una política de testing (TODO abierto en su
  Sync Impact Report), por lo que esta spec no la establece.
- **Punto de corte responsive**: se asume 1024px como umbral de colapso de la
  navegación lateral, según la petición.
- **Referencia visual**: se asume que el sistema visual sigue las instrucciones
  de frontend del repositorio como fuente única de verdad, incluidos sus valores
  de token sugeridos.
- **Versión de la constitución**: la petición referencia la constitución
  v1.0.2, pero el repositorio contiene la v1.0.0. Se asume que la v1.0.0 vigente
  es la aplicable, ya que ninguno de los siete principios que fija entra en
  conflicto con esta spec.
- **Ubicación de la spec**: esta spec vive en `.specify/specs/` según la
  Estructura del Repositorio de la constitución, no en el `specs/` por defecto
  de la herramienta.

## Dependencies

- **Constitución del proyecto (v1.0.0)**: fija el stack inmutable, la estructura
  de carpetas y los siete principios que esta spec materializa.
- **Instrucciones de frontend del repositorio**: fuente única de verdad del
  sistema visual, los tokens, el conjunto de iconos y los ocho componentes.
- **Instancia de PostgreSQL gestionada accesible**: requerida para la
  comprobación de salud y para aplicar la migración de línea base.

## Out of Scope

- Módulos de dominio: propiedades, inquilinos, contratos y pagos. Llegan a
  partir de la spec 002.
- Autenticación y autorización de usuarios (decisión explícita).
- Carga y almacenamiento de archivos.
- Pruebas de dominio: esta spec solo cubre las pruebas de humo de los dos
  endpoints.
- Despliegue a producción, integración continua y automatización de entrega.
- Datos reales en el tablero: las métricas son de ejemplo hasta la spec 002.
