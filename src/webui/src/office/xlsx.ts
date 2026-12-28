import { Workbook, type Cell, type Color, type Worksheet } from "exceljs";
import { renderOfficeFile } from "./frame";

const BORDER_WIDTH = { thin: "1px solid", medium: "2px solid", thick: "3px solid", double: "3px double",
  dotted: "1px dotted", dashed: "1px dashed", hair: "1px solid" } as Record<string, string>;

function color(value?: Partial<Color>): string | undefined {
  return value?.argb && /^[a-f\d]{8}$/i.test(value.argb) ? "#" + value.argb.slice(2) : undefined;
}

function styleCell(element: HTMLTableCellElement, cell: Cell): void {
  const { font, fill, alignment, border } = cell;
  if (fill?.type === "pattern" && fill.pattern === "solid") element.style.backgroundColor = color(fill.fgColor) || "";
  if (font) {
    element.style.fontFamily = font.name || "";
    element.style.fontSize = font.size ? `${font.size}pt` : "";
    element.style.color = color(font.color) || "";
    if (font.bold) element.style.fontWeight = "bold";
    if (font.italic) element.style.fontStyle = "italic";
    element.style.textDecoration = [font.underline ? "underline" : "", font.strike ? "line-through" : ""].join(" ").trim();
  }
  const horizontal = alignment?.horizontal;
  if (horizontal === "left" || horizontal === "center" || horizontal === "right" || horizontal === "justify") {
    element.style.textAlign = horizontal;
  } else if (typeof cell.value === "number" || (cell.value && typeof cell.value === "object" &&
    "result" in cell.value && typeof cell.value.result === "number")) {
    element.style.textAlign = "right";
  }
  const vertical = alignment?.vertical;
  if (vertical) element.style.verticalAlign = vertical === "middle" ? "middle" : vertical === "top" ? "top" : "bottom";
  if (alignment?.wrapText) element.style.whiteSpace = "pre-wrap";
  for (const side of ["top", "right", "bottom", "left"] as const) {
    const edge = border?.[side];
    if (edge?.style) element.style.setProperty(`border-${side}`,
      `${BORDER_WIDTH[edge.style] || "1px solid"} ${color(edge.color) || "#333"}`);
  }
}

function sheetTable(sheet: Worksheet): HTMLTableElement {
  const rows = sheet.rowCount;
  const columns = sheet.columnCount;
  if (rows > 10000 || columns > 256 || rows * columns > 30000) throw new Error("Worksheet too large");
  const table = document.createElement("table");
  table.className = "office-sheet";
  const columnGroup = document.createElement("colgroup");
  for (let index = 1; index <= columns; index += 1) {
    const column = sheet.getColumn(index);
    const element = document.createElement("col");
    element.style.width = `${Math.round((column.width ?? sheet.properties.defaultColWidth ?? 8.43) * 7 + 5)}px`;
    if (column.hidden) element.style.visibility = "collapse";
    columnGroup.append(element);
  }
  table.append(columnGroup);

  const merges = new Map<string, { rows: number; columns: number }>();
  for (const range of sheet.model.merges || []) {
    const [first, last] = range.split(":");
    if (!last) continue;
    const top = sheet.getCell(first);
    const bottom = sheet.getCell(last);
    merges.set(top.address, { rows: Number(bottom.row) - Number(top.row) + 1,
      columns: Number(bottom.col) - Number(top.col) + 1 });
  }
  const body = table.createTBody();
  for (let index = 1; index <= rows; index += 1) {
    const row = sheet.getRow(index);
    const tr = body.insertRow();
    tr.style.height = `${row.height ?? sheet.properties.defaultRowHeight ?? 15}pt`;
    if (row.hidden) tr.style.visibility = "collapse";
    for (let column = 1; column <= columns; column += 1) {
      const cell = row.getCell(column);
      if (cell.isMerged && cell.master.address !== cell.address) continue;
      const td = tr.insertCell();
      const merge = merges.get(cell.address);
      if (merge) {
        td.rowSpan = merge.rows;
        td.colSpan = merge.columns;
      }
      td.textContent = cell.text;
      styleCell(td, cell);
    }
  }
  return table;
}

renderOfficeFile(async (root, file, language) => {
  const workbook = new Workbook();
  await workbook.xlsx.load(file);
  const sheets = workbook.worksheets.filter((sheet) => sheet.state === "visible");
  if (!sheets.length) throw new Error("No visible worksheets");
  const toolbar = document.createElement("nav");
  toolbar.className = "office-toolbar office-sheet-tabs";
  const grid = document.createElement("div");
  grid.className = "office-sheet-grid";
  root.append(toolbar, grid);
  const tabs = sheets.map((sheet) => {
    const button = document.createElement("button");
    button.textContent = sheet.name;
    toolbar.append(button);
    return button;
  });
  const show = (index: number) => {
    tabs.forEach((button, i) => button.setAttribute("aria-pressed", String(i === index)));
    try {
      grid.replaceChildren(sheetTable(sheets[index]));
    } catch {
      grid.textContent = language === "zh" ? "此工作表无法预览，请下载原文件查看。" :
        "This sheet cannot be previewed. Download the original file to view it.";
    }
  };
  tabs.forEach((button, index) => { button.onclick = () => show(index); });
  show(0);
});
