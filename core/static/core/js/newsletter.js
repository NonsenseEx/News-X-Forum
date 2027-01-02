/* Suscripción de boletín (demo): valida el correo y muestra confirmación. */
(function () {
  const form = document.getElementById("newsletterForm");
  const input = document.getElementById("newsletterEmail");
  const toastEl = document.getElementById("newsletterToast");
  if (!form || !input || !toastEl || !window.bootstrap) return;

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    if (!input.checkValidity()) {
      input.reportValidity();
      return;
    }

    window.bootstrap.Toast.getOrCreateInstance(toastEl).show();
    form.reset();
  });
})();
