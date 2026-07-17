// Interacciones mínimas de la interfaz.
//
// Solo lo que HTMX no cubre: abrir y cerrar la navegación lateral en móvil, y
// descartar alertas. Sin frameworks ni lógica compleja: la interactividad de
// datos la lleva HTMX (principio de frontend del proyecto).

(() => {
  "use strict";

  const cuerpo = document.body;
  const CLASE_MENU_ABIERTO = "menu-abierto";

  function abrirMenu() {
    cuerpo.classList.add(CLASE_MENU_ABIERTO);
    const boton = document.querySelector("[data-abrir-menu]");
    if (boton) boton.setAttribute("aria-expanded", "true");
    const velo = document.querySelector("[data-velo]");
    if (velo) velo.hidden = false;
  }

  function cerrarMenu() {
    cuerpo.classList.remove(CLASE_MENU_ABIERTO);
    const boton = document.querySelector("[data-abrir-menu]");
    if (boton) boton.setAttribute("aria-expanded", "false");
    const velo = document.querySelector("[data-velo]");
    if (velo) velo.hidden = true;
  }

  // Delegación de eventos: un solo listener cubre botones que HTMX puede
  // inyectar después de la carga inicial.
  document.addEventListener("click", (evento) => {
    const objetivo = evento.target;
    if (!(objetivo instanceof Element)) return;

    if (objetivo.closest("[data-abrir-menu]")) {
      abrirMenu();
    } else if (
      objetivo.closest("[data-cerrar-menu]") ||
      objetivo.closest("[data-velo]")
    ) {
      cerrarMenu();
    } else if (objetivo.closest("[data-cerrar-alerta]")) {
      const alerta = objetivo.closest(".alerta");
      if (alerta) alerta.remove();
    }
  });

  // La tecla Escape cierra el menú desplegado.
  document.addEventListener("keydown", (evento) => {
    if (evento.key === "Escape") cerrarMenu();
  });
})();
