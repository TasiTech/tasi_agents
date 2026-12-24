#!/usr/bin/env python3
"""Build a consulting-style solution document in DOCX from JSON."""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

from solution_utils import build_image_credit, load_payload, resolve_image_path


TITLE_PROJECT = "\u9879\u76ee"
TITLE_CUSTOMER = "\u5ba2\u6237"
TITLE_AUTHOR = "\u4f5c\u8005"
TITLE_DATE = "\u65e5\u671f"
HEADING_SUMMARY = "\u6267\u884c\u6458\u8981"
HEADING_MILESTONES = "\u5b9e\u65bd\u91cc\u7a0b\u7891"
HEADING_RISKS = "\u98ce\u9669\u4e0e\u5e94\u5bf9"
HEADING_NEXT = "\u4e0b\u4e00\u6b65\u5efa\u8bae"
LABEL_SECTION_GOAL = "\u672c\u8282\u7ed3\u8bba\uff1a"
LABEL_PHASE = "\u9636\u6bb5"
LABEL_TIME = "\u65f6\u95f4"
LABEL_DELIVERABLES = "\u4ea4\u4ed8\u7269"
LABEL_RISK = "\u98ce\u9669"
LABEL_IMPACT = "\u5f71\u54cd"
LABEL_MITIGATION = "\u5e94\u5bf9\u63aa\u65bd"
LABEL_IMAGE = "\u63d2\u56fe"


def set_default_font(document: Document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Microsoft YaHei"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    style.font.size = Pt(10.5)


def add_title(document: Document, payload: dict, base_dir: Path) -> None:
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(payload["document_title"])
    run.bold = True
    run.font.size = Pt(20)

    meta = document.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(
        f"{TITLE_PROJECT}：{payload['project_name']}    "
        f"{TITLE_CUSTOMER}：{payload['customer']}    "
        f"{TITLE_AUTHOR}：{payload['author']}    "
        f"{TITLE_DATE}：{payload['date']}"
    )

    cover_image = payload.get("cover_image")
    if isinstance(cover_image, dict):
        add_image_block(document, cover_image, base_dir)

    document.add_paragraph("")


def add_image_block(document: Document, image: dict, base_dir: Path) -> None:
    path = resolve_image_path(base_dir, image)
    if not path:
        return

    picture = document.add_paragraph()
    picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture.add_run().add_picture(str(path), width=Inches(5.8))

    caption = image.get("caption") or image.get("alt_text")
    if caption:
        caption_p = document.add_paragraph()
        caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption_run = caption_p.add_run(f"{LABEL_IMAGE}：{caption}")
        caption_run.italic = True

    credit_p = document.add_paragraph()
    credit_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    credit_run = credit_p.add_run(build_image_credit(image))
    credit_run.font.size = Pt(8.5)


def add_summary(document: Document, payload: dict, base_dir: Path) -> None:
    document.add_heading(HEADING_SUMMARY, level=1)
    for item in payload["summary"]:
        document.add_paragraph(item, style="List Bullet")
    summary_image = payload.get("summary_image")
    if isinstance(summary_image, dict):
        add_image_block(document, summary_image, base_dir)


def add_sections(document: Document, payload: dict, base_dir: Path) -> None:
    for section in payload["sections"]:
        document.add_heading(section["title"], level=1)
        goal = document.add_paragraph()
        goal.add_run(LABEL_SECTION_GOAL).bold = True
        goal.add_run(section["goal"])
        for bullet in section.get("bullets", []):
            document.add_paragraph(bullet, style="List Bullet")
        for subsection in section.get("subsections", []):
            document.add_heading(subsection["title"], level=2)
            for bullet in subsection.get("bullets", []):
                document.add_paragraph(bullet, style="List Bullet 2")
        image = section.get("image")
        if isinstance(image, dict):
            add_image_block(document, image, base_dir)


def add_milestones(document: Document, payload: dict) -> None:
    document.add_heading(HEADING_MILESTONES, level=1)
    table = document.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    header = table.rows[0].cells
    header[0].text = LABEL_PHASE
    header[1].text = LABEL_TIME
    header[2].text = LABEL_DELIVERABLES
    for item in payload["milestones"]:
        row = table.add_row().cells
        row[0].text = item["name"]
        row[1].text = item["timeline"]
        row[2].text = "\n".join(item.get("deliverables", []))


def add_risks(document: Document, payload: dict) -> None:
    document.add_heading(HEADING_RISKS, level=1)
    table = document.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    header = table.rows[0].cells
    header[0].text = LABEL_RISK
    header[1].text = LABEL_IMPACT
    header[2].text = LABEL_MITIGATION
    for item in payload["risks"]:
        row = table.add_row().cells
        row[0].text = item["name"]
        row[1].text = item["impact"]
        row[2].text = item["mitigation"]


def add_next_actions(document: Document, payload: dict) -> None:
    document.add_heading(HEADING_NEXT, level=1)
    for item in payload["next_actions"]:
        document.add_paragraph(item, style="List Number")


def build_docx(input_path: Path, output_path: Path) -> None:
    payload = load_payload(input_path)
    base_dir = input_path.parent
    document = Document()
    set_default_font(document)
    add_title(document, payload, base_dir)
    add_summary(document, payload, base_dir)
    add_sections(document, payload, base_dir)
    add_milestones(document, payload)
    add_risks(document, payload)
    add_next_actions(document, payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python build_solution_docx.py <input.json> <output.docx>")
        return 1
    input_path = Path(argv[1])
    output_path = Path(argv[2])
    build_docx(input_path, output_path)
    print(f"Wrote DOCX: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
