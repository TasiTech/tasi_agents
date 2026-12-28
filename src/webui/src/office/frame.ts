export function renderOfficeFile(render: (root: HTMLElement, file: ArrayBuffer, language: string) => Promise<void>): void {
  // Links in the original document stay inert inside the preview.
  document.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest("a")) event.preventDefault();
  });
  const onFile = (event: MessageEvent) => {
    if (event.source !== window.parent || event.data?.type !== "office-file" ||
        !(event.data.file instanceof ArrayBuffer)) return;
    window.removeEventListener("message", onFile);
    const root = document.getElementById("office-document")!;
    void render(root, event.data.file, event.data.language).then(() => {
      window.parent.postMessage({ type: "office-ready" }, "*");
    }).catch(() => {
      window.parent.postMessage({ type: "office-error" }, "*");
    });
  };
  window.addEventListener("message", onFile);
}
