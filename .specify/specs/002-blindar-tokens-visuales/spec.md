# Especificación de Feature: Blindar los Tokens Visuales Canónicos

**Rama**: `002-blindar-tokens-visuales`

**Creada**: 2026-07-17

**Estado**: Borrador

**Entrada**: Descripción del usuario: "Blindar los tokens visuales canónicos del frontend. Esto incluye que futuras specs no cambien colores, sombras, radios o espaciados sin autorización explícita. Debe quedar claro que frontend.instructions.md es la fuente operativa para los tokens visuales, y que la constitución contiene la regla global que requiere trazabilidad en tasks.md para cualquier cambio en tokens visuales."

## Contexto y Objetivo

La spec 001 dejó en pie el sistema visual de Realtor: un conjunto de **tokens de
diseño canónicos** —colores, espaciados, radios, sombras y tipografía—
declarados en un único lugar y consumidos por todos los componentes. Ese
conjunto es el ADN visual del producto: si cada spec futura lo retoca a su
antojo, la interfaz deriva hacia la incoherencia que la constitución prohíbe en
su Principio de consistencia visual.

El objetivo de esta iniciativa es **blindar** ese conjunto: convertir un cambio
accidental o no autorizado de un token en algo **detectable y bloqueable**, en
lugar de algo que se cuela en una revisión distraída. No se trata de congelar
los tokens para siempre —evolucionarán—, sino de exigir que cada cambio sea
**deliberado, autorizado y trazable** a una tarea de una spec aprobada.

Esta es una spec de **gobernanza**, no de dominio: no añade una pantalla ni una
tabla. Su entregable es una salvaguarda que protege una decisión de diseño ya
tomada, más la documentación que deja inequívoco quién manda sobre los tokens.

Dos fuentes enmarcan esta spec y **no se redefinen aquí**, solo se refuerzan:

- **`.github/instructions/frontend.instructions.md`** es la **fuente operativa**
  de los tokens visuales: define su catálogo, sus nombres y sus valores
  sugeridos. Cualquier discusión sobre qué tokens existen y qué valor tienen se
  resuelve ahí.
- **`.specify/memory/constitution.md`** contiene la **regla global de
  trazabilidad**: ningún cambio que no rastree a una tarea de un `tasks.md` de
  una spec aprobada puede aceptarse en revisión. Esta spec aplica esa regla, ya
  existente, al caso concreto de los tokens visuales.

## Clarificaciones

### Sesión 2026-07-17

- Q: ¿Qué tokens entran exactamente en el blindaje? → A: Las **cinco familias
  del sistema de diseño** de las instrucciones de frontend: color, espaciado,
  radio, sombra y tipografía. Las medidas de maquetación (`--ancho-sidebar`,
  `--alto-navbar`, `--ancho-max-contenido`) quedan **fuera** del catálogo
  canónico: son decisiones de layout, no de sistema de diseño.
- Q: ¿Cómo se materializa la salvaguarda que detecta cambios no autorizados? →
  A: Una **comprobación automatizada**, incorporada al conjunto de puertas de
  calidad del proyecto (junto a las de la spec 001). Falla de forma objetiva
  cuando los tokens divergen del registro canónico, de modo que un cambio no
  autorizado no depende de que alguien recuerde revisarlo. No es una mera regla
  de proceso verificada a ojo.
- Nota (discrepancia heredada de la 001): la hoja de estilos incluye
  `--color-text-inverse`, un token de color añadido en la 001 que **no** figura
  en el catálogo de las instrucciones de frontend. Como el registro canónico
  deriva de esa fuente (FR-002), este token no es canónico mientras no se
  incorpore allí. Resolver esa incorporación —o su exclusión explícita— es
  trabajo del `plan.md`.

## Escenarios de Usuario y Pruebas *(obligatorio)*

### Historia de Usuario 1 - Detectar un cambio no autorizado de tokens (Prioridad: P1)

Una persona revisora recibe una propuesta de cambio de una spec futura. Sin
inspeccionar línea por línea la hoja de estilos, dispone de una señal
inequívoca que le indica si esa propuesta modifica alguno de los tokens
visuales canónicos. Si los modifica y el cambio no está autorizado, la señal lo
delata antes de que se integre.

**Por qué esta prioridad**: es el corazón del blindaje. Sin detección, la regla
de "no cambiar sin autorización" es un buen deseo que depende de que nadie se
distraiga. Entregado solo esto, el conjunto de tokens ya está protegido de
cambios silenciosos.

**Prueba independiente**: se prueba tomando el sistema tal como quedó en la spec
001, alterando el valor de un token en la hoja de estilos, y comprobando que la
salvaguarda señala el cambio. Revirtiendo la alteración, la señal vuelve a estar
en verde.

**Escenarios de aceptación**:

1. **Dado** el conjunto de tokens canónicos en su estado autorizado, **Cuando**
   se ejecuta la comprobación de integridad, **Entonces** reporta conformidad
   sin señalar ninguna discrepancia.
2. **Dado** el conjunto de tokens canónicos, **Cuando** alguien modifica el
   valor de un token (por ejemplo, el color de acento) sin autorización,
   **Entonces** la comprobación falla e identifica **qué token** cambió y **de
   qué valor a qué valor**.
3. **Dado** un token canónico, **Cuando** alguien lo **elimina** o **renombra**,
   **Entonces** la comprobación falla señalando la desaparición.
4. **Dado** el conjunto canónico, **Cuando** alguien **añade** un token nuevo
   fuera del procedimiento autorizado, **Entonces** la comprobación lo señala
   como adición no registrada.
5. **Dado** un cambio de token debidamente autorizado y trazado a una tarea,
   **Cuando** se actualiza el registro canónico como parte de esa tarea y se
   ejecuta la comprobación, **Entonces** vuelve a reportar conformidad.

---

### Historia de Usuario 2 - Saber quién manda sobre los tokens y cómo cambiarlos (Prioridad: P2)

Una persona que va a desarrollar una spec futura necesita tocar la apariencia.
Consultando la documentación del proyecto, encuentra sin ambigüedad **dónde
viven los tokens canónicos**, **qué fuente es la autoridad** sobre ellos y
**cuál es el procedimiento** para cambiar uno legítimamente. No tiene que
adivinar ni preguntar.

**Por qué esta prioridad**: la detección (US1) frena los cambios indebidos, pero
sin un camino claro para los cambios debidos, el equipo se bloquea o busca
atajos. Esta historia documenta la puerta legítima.

**Prueba independiente**: se prueba pidiendo a alguien ajeno a esta spec que, a
partir de la sola documentación del repositorio, explique dónde están los tokens
canónicos y qué pasos seguiría para cambiar uno. Si lo hace sin consultar a
nadie, la historia está cumplida.

**Escenarios de aceptación**:

1. **Dado** el repositorio, **Cuando** alguien busca la autoridad sobre los
   tokens visuales, **Entonces** la documentación remite de forma inequívoca a
   la fuente operativa (las instrucciones de frontend) como catálogo canónico.
2. **Dado** el repositorio, **Cuando** alguien busca la regla que obliga a
   autorizar los cambios, **Entonces** la documentación remite a la regla global
   de trazabilidad de la constitución, aplicada a los tokens.
3. **Dado** que alguien quiere cambiar un token, **Cuando** consulta el
   procedimiento, **Entonces** encuentra descritos los pasos: autorizar el
   cambio en una spec, trazarlo a una tarea, actualizar la fuente operativa y el
   registro canónico, y dejar la comprobación en verde.

---

### Historia de Usuario 3 - Bloquear la integración de un cambio no autorizado (Prioridad: P3)

El equipo quiere que la salvaguarda no dependa de que alguien se acuerde de
ejecutarla. Un cambio no autorizado de tokens **no puede integrarse** sin que la
comprobación lo haya evaluado y aprobado, del mismo modo que las demás puertas
de calidad del proyecto.

**Por qué esta prioridad**: eleva el blindaje de "detectable si se ejecuta" a
"imposible de saltar". Depende de US1 (la comprobación debe existir primero) y
es la garantía más fuerte, por eso va la última.

**Prueba independiente**: se prueba intentando integrar un cambio con un token
alterado y sin autorizar, y comprobando que la vía de integración lo rechaza.

**Escenarios de aceptación**:

1. **Dado** un cambio con un token alterado sin autorización, **Cuando** se
   intenta integrarlo por la vía habitual, **Entonces** la integración se
   detiene por el fallo de la comprobación de integridad automatizada, igual que
   la detendría un fallo de las demás puertas de calidad.
2. **Dado** un cambio sin alteraciones de tokens, **Cuando** se integra,
   **Entonces** la comprobación no lo obstaculiza.

---

### Casos Límite

- **Cambio cosmético equivalente**: alguien reescribe `#2563eb` como
  `rgb(37,99,235)` —el mismo color, otra notación—. ¿La comprobación lo trata
  como cambio? Debe decidirse si compara valores literales o valores efectivos.
- **Reordenar tokens sin cambiar valores**: mover la declaración de un token
  dentro del archivo no altera nada; la comprobación no debe delatarlo.
- **Token de layout frente a token de diseño**: la hoja de estilos contiene
  también medidas de maquetación (ancho de la barra lateral, alto de la barra
  superior) que no forman parte del catálogo canónico de las instrucciones de
  frontend. Debe quedar claro si esos quedan dentro o fuera del blindaje.
- **Cambio autorizado pero sin actualizar el registro**: una tarea autoriza
  cambiar un token, se cambia en la hoja de estilos, pero se olvida actualizar
  el registro canónico. La comprobación debe fallar, recordando el paso
  pendiente.
- **Añadir un token nuevo legítimo**: una spec futura necesita un token que no
  existía. El procedimiento debe admitir altas, no solo modificaciones.

## Requisitos *(obligatorio)*

### Requisitos Funcionales

#### Catálogo canónico

- **FR-001**: El sistema DEBE mantener un **registro canónico** de los tokens
  visuales protegidos, que sirva de referencia contra la cual detectar cambios.
  El registro DEBE incluir, por cada token, su nombre y su valor autorizado.
- **FR-002**: El registro canónico DEBE derivar de la **fuente operativa** —las
  instrucciones de frontend— y coincidir con los valores materializados en la
  hoja de estilos del proyecto en su estado autorizado. Ante una discrepancia
  entre ambos, la fuente operativa es la autoridad.
- **FR-003**: El catálogo protegido DEBE ser exactamente las **cinco familias
  del sistema de diseño** de las instrucciones de frontend —color, espaciado,
  radio, sombra y tipografía—. Las medidas de maquetación (anchos y altos de
  layout) quedan **explícitamente fuera** del blindaje. La delimitación DEBE ser
  inequívoca, sin zonas grises sobre qué token está protegido y cuál no.

#### Detección

- **FR-004**: El sistema DEBE proveer una **comprobación de integridad
  automatizada** que compare el estado actual de los tokens con el registro
  canónico y reporte conformidad o discrepancia. DEBE ser ejecutable como una
  puerta de calidad más del proyecto, al mismo nivel que las verificaciones ya
  existentes, sin depender de una inspección humana.
- **FR-005**: Ante una **modificación** de valor, la comprobación DEBE
  identificar el token afectado y reportar el valor autorizado y el valor
  actual.
- **FR-006**: Ante una **eliminación** o **renombrado** de un token canónico, la
  comprobación DEBE señalar la desaparición del nombre esperado.
- **FR-007**: Ante una **adición** de un token no presente en el registro
  canónico dentro de las familias protegidas, la comprobación DEBE señalarla
  como no registrada.
- **FR-008**: La comprobación DEBE ser **determinista**: sobre un mismo estado
  del repositorio, produce siempre el mismo veredicto.
- **FR-009**: La comprobación NO DEBE producir falsos positivos por cambios que
  no alteran los tokens: reordenar declaraciones o modificar comentarios no
  DEBE reportarse como discrepancia.

#### Procedimiento de cambio autorizado

- **FR-010**: El sistema DEBE documentar el **procedimiento** para cambiar un
  token legítimamente, que como mínimo exige: (a) que el cambio esté descrito en
  una spec aprobada, (b) que rastree a una tarea concreta de su `tasks.md`, (c)
  que se actualice la fuente operativa y el registro canónico, y (d) que la
  comprobación de integridad quede en verde tras el cambio.
- **FR-011**: El procedimiento DEBE admitir las tres operaciones sobre el
  catálogo: **modificar**, **añadir** y **eliminar** tokens, todas bajo la misma
  exigencia de autorización y trazabilidad.

#### Gobernanza y documentación

- **FR-012**: La documentación del proyecto DEBE dejar **inequívoco** que las
  instrucciones de frontend son la fuente operativa y autoridad sobre el
  catálogo de tokens visuales.
- **FR-013**: La documentación DEBE dejar **inequívoco** que la regla que obliga
  a autorizar y trazar los cambios de tokens es la regla global de trazabilidad
  de la constitución, aplicada a este caso; esta spec no crea una regla nueva,
  la instancia.
- **FR-014**: Toda la documentación que esta spec produzca DEBE estar en
  español, conforme al ámbito de idioma del proyecto.

### Entidades Clave

- **Token visual canónico**: unidad protegida del sistema de diseño. Tiene un
  nombre, un valor autorizado y pertenece a una familia (color, espaciado,
  radio, sombra o tipografía). Su autoridad es la fuente operativa de frontend.
- **Registro canónico**: colección de todos los tokens visuales canónicos con
  su valor autorizado, en un momento dado. Es la referencia de la comprobación
  de integridad y solo cambia por el procedimiento autorizado.
- **Veredicto de integridad**: resultado de comparar el estado actual con el
  registro canónico. Es conforme o discrepante; si discrepa, enumera las
  diferencias (token, tipo de cambio, valores).

## Criterios de Éxito *(obligatorio)*

### Resultados Medibles

- **SC-001**: Ante la alteración de **cualquiera** de los tokens canónicos
  protegidos, la comprobación de integridad la detecta en el **100 %** de los
  casos —modificación, eliminación, renombrado o adición—.
- **SC-002**: La comprobación produce **cero** falsos positivos ante cambios que
  no alteran valores de tokens (reordenar declaraciones, editar comentarios,
  cambios de formato).
- **SC-003**: Una persona ajena a esta spec, leyendo solo la documentación del
  repositorio, identifica la fuente operativa de los tokens y describe el
  procedimiento de cambio autorizado en **menos de 5 minutos**, sin consultar a
  nadie.
- **SC-004**: Un cambio no autorizado de tokens **no puede integrarse** por la
  vía habitual sin que la comprobación lo haya evaluado: **el 100 %** de esos
  intentos quedan bloqueados.
- **SC-005**: Un cambio de token **autorizado y trazado** a una tarea completa
  el procedimiento y deja la comprobación en verde, demostrando que el blindaje
  no impide la evolución legítima.
- **SC-006**: **El 100 %** de la documentación producida por esta spec está en
  español.

## Supuestos

- **Estado autorizado de partida**: se asume que el conjunto de tokens tal como
  quedó al cierre de la spec 001 es el estado autorizado inicial, y que ese es
  el punto de partida del registro canónico.
- **Familias protegidas** (confirmado en clarificación): el catálogo protegido
  son las cinco familias del sistema de diseño de las instrucciones de
  frontend —color, espaciado, radio, sombra y tipografía—. Las medidas de
  maquetación quedan fuera.
- **Discrepancia `--color-text-inverse`**: este token de color existe en la hoja
  de estilos desde la 001 pero no en el catálogo de las instrucciones de
  frontend. El `plan.md` debe decidir si se incorpora al catálogo (pasando a ser
  canónico) o se documenta como excepción fuera del blindaje.
- **Comparación por valor efectivo**: se asume que la comprobación considera
  equivalentes dos notaciones del mismo valor solo si esa equivalencia es
  trivialmente verificable; en caso de duda, prioriza detectar de más (posible
  falso positivo revisable) antes que dejar pasar un cambio real.
- **Autoridad sin conflicto**: se asume que, cuando la fuente operativa y la
  hoja de estilos difieran, se corrige la hoja de estilos para alinearla con la
  fuente operativa, no al revés.
- **La constitución ya obliga**: se asume que la regla de trazabilidad ya existe
  en la constitución (Principio de Spec-Driven Development) y que esta spec la
  instancia para tokens, sin necesidad de enmendar la constitución.

## Dependencias

- **Spec 001 (bootstrap)**: estableció los tokens canónicos y la hoja de estilos
  que esta spec protege. Es su prerrequisito directo.
- **`.github/instructions/frontend.instructions.md`**: fuente operativa y
  autoridad del catálogo de tokens visuales. Esta spec la refuerza, no la
  sustituye.
- **`.specify/memory/constitution.md`**: contiene la regla global de
  trazabilidad que esta spec aplica al caso de los tokens.

## Fuera de Alcance

- **Redefinir o ampliar el catálogo de tokens**: esta spec protege el conjunto
  existente; no crea tokens nuevos ni cambia sus valores.
- **Rediseño visual**: no toca la apariencia de ningún componente ni pantalla.
- **Blindar otros activos**: iconos, tipografías de archivo u otros recursos
  quedan fuera; esta spec cubre únicamente los tokens de diseño (color,
  espaciado, radio, sombra, tipografía).
- **Enmendar la constitución**: la regla global ya existe; esta spec no la
  modifica.
- **Automatizar la autorización**: decidir si un cambio está autorizado sigue
  siendo un juicio humano en revisión; esta spec detecta y bloquea cambios, no
  aprueba automáticamente.
