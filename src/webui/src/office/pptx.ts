import { init } from "pptx-preview";
import { renderOfficeFile } from "./frame";

renderOfficeFile(async (root, file, language) => {
  const toolbar = document.createElement("nav");
  toolbar.className = "office-toolbar";
  const previous = document.createElement("button");
  const next = document.createElement("button");
  previous.textContent = language === "zh" ? "上一页" : "Previous";
  next.textContent = language === "zh" ? "下一页" : "Next";
  const position = document.createElement("span");
  position.setAttribute("aria-live", "polite");
  toolbar.append(previous, position, next);

  const viewport = document.createElement("div");
  viewport.className = "office-slide";
  const slide = document.createElement("div");
  viewport.append(slide);
  root.append(toolbar, viewport);
  const width = 960;
  const viewer = init(slide, { width, mode: "list" });
  const presentation = await viewer.load(file);
  if (!viewer.slideCount || !(presentation.width > 0 && presentation.height > 0)) {
    throw new Error("Unable to read slides");
  }
  const height = width * presentation.height / presentation.width;
  const fit = () => {
    const scale = Math.min(viewport.clientWidth / width, Math.max(1, innerHeight - toolbar.offsetHeight - 24) / height, 1);
    slide.style.width = `${width}px`;
    slide.style.transform = `scale(${scale})`;
    viewport.style.height = `${height * scale}px`;
    slide.style.marginLeft = `${(viewport.clientWidth - width * scale) / 2}px`;
  };
  let index = 0;
  const show = () => {
    viewer.renderSingleSlide(index);
    position.textContent = `${index + 1} / ${viewer.slideCount}`;
    previous.disabled = index === 0;
    next.disabled = index === viewer.slideCount - 1;
    fit();
  };
  previous.onclick = () => { index -= 1; show(); };
  next.onclick = () => { index += 1; show(); };
  window.addEventListener("resize", fit);
  window.addEventListener("pagehide", () => viewer.destroy(), { once: true });
  show();
});
