/* Abre el contenido legal en un cuadro desde abajo sin cambiar de página. */
(function () {
  const dataNode = document.getElementById("legal-pages-data");
  const modalEl = document.getElementById("legalSheet");
  if (!dataNode || !modalEl || !window.bootstrap) return;

  let pages;
  try {
    pages = JSON.parse(dataNode.textContent || "{}");
  } catch (error) {
    return;
  }

  const titleEl = document.getElementById("legalSheetTitle");
  const bodyEl = document.getElementById("legalSheetBody");

  function render(slug) {
    const page = pages[slug];
    if (!page) return false;

    titleEl.textContent = page.title;
    bodyEl.replaceChildren();

    const intro = document.createElement("p");
    intro.className = "legal-sheet__intro mb-0";
    intro.textContent = page.intro;
    bodyEl.appendChild(intro);

    page.sections.forEach(function (sectionData) {
      const section = document.createElement("section");
      section.className = "legal-sheet__section";

      const heading = document.createElement("h3");
      heading.className = "legal-sheet__heading h6 mb-2";
      heading.textContent = sectionData[0];

      const paragraph = document.createElement("p");
      paragraph.className = "mb-0";
      paragraph.textContent = sectionData[1];

      section.append(heading, paragraph);
      bodyEl.appendChild(section);
    });
    return true;
  }

  document.addEventListener("click", function (event) {
    const link = event.target.closest("[data-legal-slug]");
    if (!link) return;
    if (!render(link.getAttribute("data-legal-slug"))) return;
    event.preventDefault();
    window.bootstrap.Modal.getOrCreateInstance(modalEl).show();
  });
})();
