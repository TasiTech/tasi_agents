import { renderAsync } from "docx-preview";
import { renderOfficeFile } from "./frame";

renderOfficeFile(async (root, file) => {
  const pages = document.createElement("div");
  root.append(pages);
  await renderAsync(file, pages, pages, {
    breakPages: true,
    renderHeaders: true,
    renderFooters: true,
    renderFootnotes: true,
    renderEndnotes: true,
    renderAltChunks: false,
    useBase64URL: true,
  });
  const pageWidth = Math.max(...Array.from(pages.querySelectorAll("section.docx"), (page) =>
    page.getBoundingClientRect().width));
  if (pageWidth > 0) {
    const fit = () => {
      pages.style.setProperty("zoom", String(Math.min(1, Math.max(1, root.clientWidth - 24) / pageWidth)));
    };
    new ResizeObserver(fit).observe(root);
    fit();
  }
});
