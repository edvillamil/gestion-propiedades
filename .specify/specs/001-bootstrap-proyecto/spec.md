# Especificación de Feature: Bootstrap del Proyecto

**Rama**: `001-bootstrap-proyecto`

**Creada**: 2026-07-15

**Estado**: Borrador

**Entrada**: Descripción del usuario: "Crea la spec 001-bootstrap-proyecto. Dejar el esqueleto técnico y visual del sistema Realtor en pie, listo para recibir el primer módulo de dominio en la spec 002. Es la spec fundacional: sin ella las siguientes no se sostienen."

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

## Clarificaciones

### Sesión 2026-07-15

- Q: ¿Con qué profundidad se entregan los 8 componentes estructurales: HTML + CSS definitivo o esqueletos con marcadores? → A: Los 8 con HTML + CSS definitivo, salvo `_card_propiedad`, que se entrega como esqueleto con su contrato de datos documentado hasta que la spec 002 defina la entidad Propiedad.
- Q: ¿Qué código HTTP y qué forma de JSON devuelve el endpoint de salud cuando la aplicación responde pero la base de datos falla? → A: `503 Service Unavailable` cuando la base de datos falla y `200 OK` cuando ambos están sanos, con la misma forma de cuerpo en ambos casos: `{"status": "ok"|"error", "db": "ok"|"error"}`.
- Q: ¿Qué contiene la migración de línea base: está vacía o habilita la extensión pgcrypto para `gen_random_uuid()`? → A: Vacía. Solo fija la revisión inicial, sin extensiones ni tablas. La premisa de pgcrypto se descartó: `gen_random_uuid()` está en el core de PostgreSQL desde la versión 13 y el proveedor gestionado corre PG 15 o superior.
- Q: ¿Cuáles son los breakpoints exactos del layout responsive? → A: Dos cortes, desktop-first con `max-width`: 1024px (la navegación lateral colapsa a menú accionable) y 640px (las tarjetas de métrica pasan a una columna y se reduce el padding lateral).
- Q: ¿De dónde sale el markup de los 13 iconos: se genera o se toman los archivos oficiales? → A: Se vendorean los 13 archivos oficiales de Lucide tal cual, sin regenerar su geometría, incluyendo el aviso de licencia ISC junto a los iconos.

## Escenarios de Usuario y Pruebas *(obligatorio)*

### Historia de Usuario 1 - Arrancar el sistema y confirmar que está vivo (Prioridad: P1)

Una persona desarrolladora clona el repositorio por primera vez, instala las
dependencias con un solo comando, levanta el servidor y consulta el endpoint de
salud. La respuesta le confirma en un vistazo dos cosas distintas: que la
aplicación responde y que la base de datos está realmente accesible.

**Por qué esta prioridad**: Es el mínimo indispensable y bloquea todo lo demás. Sin
un sistema que arranque y que sepa decir si su base de datos responde, ninguna
spec posterior puede desarrollarse ni verificarse. Entregado solo esto, el
equipo ya tiene un sistema desplegable y monitoreable.

**Prueba independiente**: Se prueba de extremo a extremo instalando dependencias en
una máquina limpia, levantando el servidor y consultando el endpoint de salud.
Entrega valor por sí solo: un servicio verificable y apto para monitoreo.

**Escenarios de aceptación**:

1. **Dado** un clon limpio del repositorio con las credenciales de base de
   datos configuradas en el entorno, **Cuando** la persona desarrolladora ejecuta
   la instalación de dependencias, **Entonces** el proceso termina sin errores y
   deja el entorno listo para ejecutar la aplicación.
2. **Dado** el entorno instalado, **Cuando** se levanta el servidor de
   desarrollo, **Entonces** la aplicación queda escuchando y sirviendo peticiones
   sin errores en el arranque.
3. **Dado** la aplicación levantada y la base de datos accesible, **Cuando** se
   consulta el endpoint de salud, **Entonces** responde `200 OK` con cuerpo
   `{"status": "ok", "db": "ok"}`, indicando que tanto la aplicación como la
   base de datos están operativas.
4. **Dado** la aplicación levantada pero la base de datos inaccesible,
   **Cuando** se consulta el endpoint de salud, **Entonces** responde
   `503 Service Unavailable` con cuerpo `{"status": "error", "db": "error"}`,
   distinguiendo así el fallo por código de estado sin que el monitor tenga que
   interpretar el cuerpo, en lugar de fallar por completo o afirmar que todo
   está bien.
5. **Dado** una configuración de entorno incompleta, **Cuando** se intenta
   arrancar la aplicación, **Entonces** el arranque falla de inmediato con un
   mensaje que nombra qué valor de configuración falta.

---

### Historia de Usuario 2 - Ver la identidad visual de Realtor funcionando (Prioridad: P2)

Una persona interesada en el proyecto abre la raíz del sistema y encuentra un
tablero de demostración: navegación lateral, barra superior y tres tarjetas de
métrica con datos de ejemplo. No hay datos reales todavía, pero la apariencia,
la navegación y el comportamiento responsive ya son los definitivos.

**Por qué esta prioridad**: Convierte el esqueleto en algo demostrable y fija el
sistema visual antes de que existan módulos de dominio. Es lo que permite que
la spec 002 se limite a consumir componentes ya definidos en vez de crearlos.

**Prueba independiente**: Se prueba abriendo la raíz del sistema en un navegador y
verificando la composición visual y el comportamiento al reducir el ancho de la
ventana. Entrega valor por sí solo: una referencia visual viva y consensuable.

**Escenarios de aceptación**:

1. **Dado** la aplicación levantada, **Cuando** se abre la raíz del sistema,
   **Entonces** se renderiza un tablero con navegación lateral visible, barra
   superior y exactamente tres tarjetas de métrica con datos de ejemplo.
2. **Dado** el tablero abierto en un ancho de escritorio, **Cuando** se reduce
   el ancho de la ventana por debajo de **1024px**, **Entonces** la navegación
   lateral colapsa a un menú desplegable accionable y el contenido principal
   sigue siendo legible sin desbordamiento horizontal.
3. **Dado** el tablero abierto, **Cuando** el ancho baja de **640px**, **Entonces**
   las tres tarjetas de métrica se apilan en una sola columna y el padding
   lateral se reduce, sin desbordamiento horizontal.
4. **Dado** el tablero renderizado, **Cuando** se inspecciona cualquier icono de
   la interfaz, **Entonces** es un gráfico vectorial incrustado en la página que
   hereda el color de su contexto, y no una fuente tipográfica, un emoji ni una
   imagen externa.
5. **Dado** el tablero renderizado, **Cuando** se navega con teclado, **Entonces**
   cada elemento accionable recibe foco visible y la sección de navegación
   activa se anuncia como tal a tecnologías de asistencia.
6. **Dado** el sistema en ejecución, **Cuando** se carga cualquier página,
   **Entonces** todos los recursos de estilo, scripts e iconos se sirven desde el
   propio sistema, sin ninguna petición a dominios externos.

---

### Historia de Usuario 3 - Partir de una línea base de esquema versionada (Prioridad: P3)

Una persona desarrolladora aplica las migraciones sobre una base de datos vacía
y obtiene un esquema versionado y reproducible. A partir de ahí, la spec 002
puede añadir sus tablas como un incremento sobre esa línea base en lugar de
inventarla.

**Por qué esta prioridad**: Es prerequisito del primer módulo de dominio, pero no
bloquea ni el arranque ni la demostración visual, por lo que puede entregarse
después de P1 y P2.

**Prueba independiente**: Se prueba aplicando las migraciones contra una base de
datos limpia y verificando que el esquema queda registrado en una versión
identificable, y que reaplicarlas no produce cambios.

**Escenarios de aceptación**:

1. **Dado** una base de datos accesible sin esquema previo, **Cuando** se aplican
   las migraciones hasta la última versión, **Entonces** el proceso termina sin
   errores y la base de datos queda marcada con la versión de línea base.
2. **Dado** una base de datos ya migrada a la línea base, **Cuando** se vuelven a
   aplicar las migraciones, **Entonces** el proceso termina sin errores y sin
   modificar el esquema.

---

### Historia de Usuario 4 - Confiar en puertas de calidad automáticas (Prioridad: P3)

Una persona desarrolladora ejecuta las verificaciones de calidad del proyecto
—formato, reglas de estilo, tipado estricto y pruebas— y obtiene un veredicto
inequívoco antes de abrir una revisión. Las mismas verificaciones son las que
se exigirán en cada spec futura.

**Por qué esta prioridad**: Define el estándar que toda spec posterior debe cumplir.
No bloquea el arranque, pero cuanto más tarde se introduzca, más código habrá
que corregir retroactivamente.

**Prueba independiente**: Se prueba ejecutando cada verificación sobre el
repositorio recién construido y comprobando que todas pasan limpias.

**Escenarios de aceptación**:

1. **Dado** el repositorio en su estado final de esta spec, **Cuando** se
   ejecutan las verificaciones de estilo y formato, **Entonces** pasan sin reportar
   ninguna incidencia.
2. **Dado** el repositorio en su estado final de esta spec, **Cuando** se ejecuta
   la verificación de tipado estricto sobre la zona de módulos de dominio,
   **Entonces** pasa sin reportar ningún error.
3. **Dado** el repositorio en su estado final de esta spec, **Cuando** se ejecuta
   la suite de pruebas, **Entonces** las pruebas de humo de los dos endpoints pasan.
4. **Dado** cualquier archivo de documentación de autoría del proyecto, según
   el ámbito de FR-026, **Cuando** se revisa su contenido, **Entonces** está redactado
   íntegramente en español, encabezados incluidos.

---

### Casos Límite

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

## Requisitos *(obligatorio)*

### Requisitos Funcionales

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
- **FR-009**: El endpoint de salud DEBE responder `200 OK` cuando ambos
  componentes están operativos y `503 Service Unavailable` cuando la base de
  datos no lo está, de modo que el fallo sea detectable por código de estado sin
  interpretar el cuerpo. El cuerpo DEBE tener la misma forma en ambos casos —
  `{"status": "ok"|"error", "db": "ok"|"error"}` — y NO DEBE exponer
  credenciales, cadenas de conexión ni trazas internas.
- **FR-010**: El sistema DEBE emitir registro estructurado en el arranque y en
  los fallos, sin incluir credenciales ni datos sensibles en claro.

#### Base de datos

- **FR-011**: El sistema DEBE gestionar la evolución del esquema mediante
  migraciones versionadas, ejecutadas de forma asíncrona contra la conexión
  directa a la base de datos.
- **FR-012**: El sistema DEBE incluir una migración de línea base aplicable
  sobre una base de datos vacía sin errores, y reaplicable sin efectos. La línea
  base DEBE estar vacía de contenido: fija únicamente la revisión inicial, sin
  crear tablas ni habilitar extensiones. Su función es dar a la spec 002 una
  revisión padre sobre la que encadenar; cada spec posterior declara en su
  propia migración lo que necesite.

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
- **FR-017a**: Los trece iconos DEBEN ser los archivos oficiales de la librería
  estándar del proyecto, tomados sin alterar su geometría. Está PROHIBIDO
  reproducir o aproximar su trazado a mano. El aviso de licencia ISC de la
  librería DEBE conservarse junto a los iconos vendoreados.
- **FR-018**: El sistema DEBE proveer un mecanismo único y reutilizable para
  insertar iconos por nombre, con tamaño y clase configurables.
- **FR-019**: El sistema DEBE proveer un layout base compartido con navegación
  lateral, área de contenido principal y una zona designada para mensajes
  efímeros, del que hereden todas las páginas completas.
- **FR-020**: El sistema DEBE proveer los ocho componentes estructurales
  reutilizables definidos por las instrucciones de frontend, listos para ser
  consumidos por los módulos de dominio futuros. Siete de ellos DEBEN entregarse
  terminados —marcado y estilos definitivos— de modo que la spec 002 solo los
  consuma.
- **FR-020a**: El componente de tarjeta de propiedad es la única excepción a
  FR-020: DEBE entregarse como esqueleto, porque renderiza una entidad de
  dominio que esta spec no define. El esqueleto DEBE documentar el contrato de
  datos que espera recibir, y la spec 002 lo completa al introducir la entidad
  Propiedad. Está PROHIBIDO inventar aquí la forma de esa entidad.
- **FR-021**: El layout DEBE ser responsive con dos puntos de corte, aplicados
  desktop-first: por debajo de **1024px** la navegación lateral colapsa a un
  menú accionable, y por debajo de **640px** las tarjetas de métrica se apilan
  en una sola columna con padding lateral reducido. En ningún ancho DEBE haber
  desbordamiento horizontal del contenido.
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
- **FR-026**: Toda la documentación **de autoría del proyecto** DEBE estar
  redactada íntegramente en español, sin mezcla de idiomas dentro de un mismo
  documento —incluidos sus encabezados de sección. El ámbito comprende
  `.specify/specs/`, `.specify/memory/`, `.github/instructions/`,
  `.github/prompts/`, `README.md` y `CLAUDE.md`.
  Quedan **excluidos** los artefactos de la herramienta Spec Kit
  (`.claude/skills/`, `.github/agents/`, `.specify/extensions/`,
  `.specify/templates/`): son de terceros, se sobrescriben al actualizar la
  herramienta y traducirlos sería trabajo perdido en cada actualización.
- **FR-027**: Las dependencias DEBEN declararse con rangos de versión acotados
  y quedar fijadas en un archivo de bloqueo reproducible.
- **FR-028**: El proyecto DEBE declararse en su configuración de empaquetado con
  el nombre `realtor`, unificándolo con el nombre que le da la constitución. La
  constitución lo exige de forma explícita («Unificar antes de la primera
  feature») y esta es la primera feature.

### Entidades Clave

Esta spec no introduce entidades de dominio: la zona de módulos queda
deliberadamente vacía. Los únicos elementos con estado son de infraestructura:

- **Configuración de entorno**: conjunto de valores que el sistema necesita para
  operar (conexión agrupada y directa a base de datos, entorno de ejecución,
  nivel de registro). Se provee desde fuera del control de versiones.
- **Versión de esquema**: marca que registra hasta qué migración fue evolucionada
  la base de datos. Su valor inicial es la línea base creada por esta spec.
- **Estado de salud**: lectura instantánea y no persistida que combina la
  disponibilidad de la aplicación y la de la base de datos.

## Criterios de Éxito *(obligatorio)*

### Resultados Medibles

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
  horizontal ni elementos inalcanzables, en **anchos de 360px a 2560px**,
  verificado explícitamente en los cuatro tramos que definen los cortes:
  360px, 640px, 1024px y 1920px.
- **SC-005**: La carga de cualquier página genera **cero peticiones a dominios
  externos**, verificable en el panel de red de un navegador.
- **SC-006**: Las cuatro verificaciones de calidad —formato, estilo, tipado
  estricto y pruebas— pasan **al 100 %** sobre el repositorio, y su ejecución
  completa toma **menos de 2 minutos**.
- **SC-007**: **El 100 %** de los iconos de la interfaz son gráficos vectoriales
  servidos por el propio sistema; cero fuentes tipográficas de iconos, emojis o
  imágenes externas.
- **SC-008**: **El 100 %** de los archivos de documentación de autoría del
  proyecto —según el ámbito que delimita FR-026— está en español, encabezados
  incluidos, verificable por revisión.
- **SC-009**: Aplicar las migraciones sobre una base de datos vacía deja el
  esquema en la versión de línea base **sin errores**, y reaplicarlas produce
  **cero cambios**.
- **SC-010**: La spec 002 puede añadir su primer módulo de dominio **sin
  modificar** la estructura, el layout base ni los tokens de diseño
  establecidos aquí — solo consumiéndolos. Su única intervención permitida sobre
  lo entregado aquí es completar el esqueleto de la tarjeta de propiedad
  (FR-020a).

## Supuestos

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
- **Versión de PostgreSQL**: se asume PostgreSQL 13 o superior, donde
  `gen_random_uuid()` forma parte del core. Por eso la línea base no habilita
  pgcrypto (FR-012). El proveedor gestionado asumido corre PG 15 o superior, con
  lo que el supuesto se cumple con margen.
- **Referencia visual**: se asume que el sistema visual sigue las instrucciones
  de frontend del repositorio como fuente única de verdad, incluidos sus valores
  de token sugeridos.
- **Contenido de las tarjetas de métrica**: se asume que sus etiquetas, cifras e
  iconos son de ejemplo y no requieren acuerdo previo, por venir del conjunto de
  iconos ya fijado (FR-017) y ser sustituidos por datos reales en la spec 002.
  Si se prefieren valores concretos acordados, conviene fijarlos antes de
  `/speckit-plan`.
- **Acceso a los iconos oficiales**: FR-017a exige los archivos oficiales sin
  alterar, lo que implica acceso a la red durante la implementación o que se
  depositen manualmente en su carpeta. Se asume que una de las dos vías está
  disponible.
- **Versión de la constitución**: la petición referencia la constitución
  v1.0.2, pero el repositorio contiene la v1.0.0. Se asume que la v1.0.0 vigente
  es la aplicable, ya que ninguno de los siete principios que fija entra en
  conflicto con esta spec.
- **Ubicación de la spec**: esta spec vive en `.specify/specs/` según la
  Estructura del Repositorio de la constitución, no en el `specs/` por defecto
  de la herramienta.

## Dependencias

- **Constitución del proyecto (v1.0.0)**: fija el stack inmutable, la estructura
  de carpetas y los siete principios que esta spec materializa.
- **Instrucciones de frontend del repositorio**: fuente única de verdad del
  sistema visual, los tokens, el conjunto de iconos y los ocho componentes.
- **Instancia de PostgreSQL gestionada accesible (versión 13 o superior)**:
  requerida para la comprobación de salud y para aplicar la migración de línea
  base.
- **Archivos oficiales de la librería de iconos estándar (Lucide, licencia
  ISC)**: dependencia externa de origen. FR-017a exige tomarlos sin alterar, por
  lo que se requiere acceso a su repositorio o paquete de distribución durante la
  implementación. La licencia ISC permite el uso y la redistribución
  conservando el aviso de copyright.

## Fuera de Alcance

- Módulos de dominio: propiedades, inquilinos, contratos y pagos. Llegan a
  partir de la spec 002. En consecuencia, la entidad Propiedad no se define
  aquí y la tarjeta que la renderiza queda como esqueleto (FR-020a).
- Autenticación y autorización de usuarios (decisión explícita).
- Carga y almacenamiento de archivos.
- Pruebas de dominio: esta spec solo cubre las pruebas de humo de los dos
  endpoints.
- Despliegue a producción, integración continua y automatización de entrega.
- Datos reales en el tablero: las métricas son de ejemplo hasta la spec 002.
- Traducción de los artefactos de la herramienta Spec Kit (`.claude/skills/`,
  `.github/agents/`, `.specify/extensions/`, `.specify/templates/`). Se
  verificó que 30 de los 73 archivos `.md` del repositorio contienen inglés,
  casi todos de la herramienta. Traducirlos es trabajo perdido: se sobrescriben
  al actualizar Spec Kit. Ver FR-026.
