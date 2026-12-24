#!/usr/bin/env python3
"""Build a consulting-style PPTX from JSON."""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from solution_utils import build_image_credit, load_payload, resolve_image_path


PRIMARY = RGBColor(32, 63, 105)
ACCENT = RGBColor(61, 145, 64)
TEXT = RGBColor(45, 45, 45)
BG = RGBColor(245, 247, 250)

TEXT_SUMMARY = "\u6267\u884c\u6458\u8981"
TEXT_MILESTONES = "\u5b9e\u65bd\u91cc\u7a0b\u7891"
TEXT_RISKS = "\u98ce\u9669\u4e0e\u5e94\u5bf9"
TEXT_NEXT = "\u4e0b\u4e00\u6b65\u5efa\u8bae"
TEXT_SECTION_GOAL = "\u672c\u8282\u7ed3\u8bba"
COL_PHASE = "\u9636\u6bb5"
COL_TIME = "\u65f6\u95f4"
COL_DELIVERABLES = "\u4ea4\u4ed8\u7269"


def set_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def add_header(slide, title: str, subtitle: str | None = None) -> None:
    banner = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(13.33), Inches(0.8)
    )
    banner.fill.solid()
    banner.fill.fore_color.rgb = PRIMARY
    banner.line.color.rgb = PRIMARY

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.15), Inches(8.8), Inches(0.35))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)

    if subtitle:
        subtitle_box = slide.shapes.add_textbox(Inches(9.1), Inches(0.18), Inches(3.5), Inches(0.25))
        subtitle_frame = subtitle_box.text_frame
        p2 = subtitle_frame.paragraphs[0]
        p2.text = subtitle
        p2.alignment = PP_ALIGN.RIGHT
        p2.font.size = Pt(10)
        p2.font.color.rgb = RGBColor(230, 238, 247)


def add_bullets(slide, items: list[str], left: float, top: float, width: float, height: float) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = item
        paragraph.level = 0
        paragraph.font.size = Pt(20)
        paragraph.font.color.rgb = TEXT
        paragraph.space_after = Pt(8)


def add_image(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None:
    path = resolve_image_path(base_dir, image)
    if not path:
        return
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width), height=Inches(height))

    caption_text = image.get("caption") or image.get("alt_text")
    if caption_text:
        caption_box = slide.shapes.add_textbox(Inches(left), Inches(top + height + 0.05), Inches(width), Inches(0.3))
        p = caption_box.text_frame.paragraphs[0]
        p.text = caption_text
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = TEXT

    credit_box = slide.shapes.add_textbox(Inches(left), Inches(top + height + 0.35), Inches(width), Inches(0.55))
    p2 = credit_box.text_frame.paragraphs[0]
    p2.text = build_image_credit(image)
    p2.font.size = Pt(8)
    p2.font.color.rgb = TEXT


def add_cover(prs: Presentation, payload: dict, base_dir: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    accent = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(13.33), Inches(1.1)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = PRIMARY
    accent.line.color.rgb = PRIMARY

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.95), Inches(6.1), Inches(1.3))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = payload["document_title"]
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = PRIMARY

    meta_box = slide.shapes.add_textbox(Inches(0.85), Inches(2.2), Inches(6.0), Inches(1.2))
    meta = meta_box.text_frame
    p2 = meta.paragraphs[0]
    p2.text = f"\u9879\u76ee\uff1a{payload['project_name']}"
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT
    p3 = meta.add_paragraph()
    p3.text = f"\u5ba2\u6237\uff1a{payload['customer']}"
    p3.font.size = Pt(16)
    p3.font.color.rgb = TEXT
    p4 = meta.add_paragraph()
    p4.text = f"\u4f5c\u8005\uff1a{payload['author']}    \u65e5\u671f\uff1a{payload['date']}"
    p4.font.size = Pt(16)
    p4.font.color.rgb = TEXT

    cover_image = payload.get("cover_image")
    if isinstance(cover_image, dict):
        add_image(slide, cover_image, base_dir, left=7.2, top=1.2, width=5.2, height=3.8)


def add_summary_slide(prs: Presentation, payload: dict, base_dir: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, TEXT_SUMMARY, payload["project_name"])
    summary_image = payload.get("summary_image")
    if isinstance(summary_image, dict) and resolve_image_path(base_dir, summary_image):
        add_bullets(slide, payload["summary"], left=0.75, top=1.3, width=6.1, height=4.8)
        add_image(slide, summary_image, base_dir, left=7.0, top=1.55, width=5.4, height=3.6)
    else:
        add_bullets(slide, payload["summary"], left=0.75, top=1.3, width=11.8, height=5.5)


def add_section_slide(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, section["title"], project_name)

    goal_box = slide.shapes.add_textbox(Inches(0.75), Inches(1.05), Inches(11.8), Inches(0.55))
    goal_frame = goal_box.text_frame
    p = goal_frame.paragraphs[0]
    p.text = f"{TEXT_SECTION_GOAL}：{section['goal']}"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT

    items = list(section.get("bullets", []))
    for subsection in section.get("subsections", []):
        items.append(f"{subsection['title']}：")
        items.extend([f"  {bullet}" for bullet in subsection.get("bullets", [])])

    image = section.get("image")
    if isinstance(image, dict) and resolve_image_path(base_dir, image):
        add_bullets(slide, items, left=0.75, top=1.75, width=6.0, height=4.8)
        add_image(slide, image, base_dir, left=7.05, top=1.85, width=5.15, height=3.35)
    else:
        add_bullets(slide, items, left=0.75, top=1.75, width=11.8, height=4.9)


def add_milestones_slide(prs: Presentation, payload: dict) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, TEXT_MILESTONES, payload["project_name"])

    rows = len(payload["milestones"]) + 1
    table = slide.shapes.add_table(rows, 3, Inches(0.6), Inches(1.5), Inches(12.1), Inches(4.6)).table
    table.columns[0].width = Inches(2.7)
    table.columns[1].width = Inches(2.1)
    table.columns[2].width = Inches(7.3)

    headers = [COL_PHASE, COL_TIME, COL_DELIVERABLES]
    for col, text in enumerate(headers):
        cell = table.cell(0, col)
        cell.text = text
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY
        para = cell.text_frame.paragraphs[0]
        para.font.bold = True
        para.font.size = Pt(14)
        para.font.color.rgb = RGBColor(255, 255, 255)

    for row_index, item in enumerate(payload["milestones"], start=1):
        values = [item["name"], item["timeline"], "\n".join(item.get("deliverables", []))]
        for col, text in enumerate(values):
            cell = table.cell(row_index, col)
            cell.text = text
            para = cell.text_frame.paragraphs[0]
            para.font.size = Pt(12)
            para.font.color.rgb = TEXT


def add_risks_slide(prs: Presentation, payload: dict) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, TEXT_RISKS, payload["project_name"])
    items = [
        f"{item['name']}：影响 - {item['impact']}；应对 - {item['mitigation']}"
        for item in payload["risks"]
    ]
    add_bullets(slide, items, left=0.75, top=1.3, width=11.8, height=5.5)


def add_closing_slide(prs: Presentation, payload: dict) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, TEXT_NEXT, payload["project_name"])
    add_bullets(slide, payload["next_actions"], left=0.75, top=1.8, width=11.8, height=3.5)


def build_pptx(input_path: Path, output_path: Path) -> None:
    payload = load_payload(input_path)
    base_dir = input_path.parent
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_cover(prs, payload, base_dir)
    add_summary_slide(prs, payload, base_dir)
    for section in payload["sections"]:
        add_section_slide(prs, section, payload["project_name"], base_dir)
    add_milestones_slide(prs, payload)
    add_risks_slide(prs, payload)
    add_closing_slide(prs, payload)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output_path)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python build_solution_pptx.py <input.json> <output.pptx>")
        return 1
    input_path = Path(argv[1])
    output_path = Path(argv[2])
    build_pptx(input_path, output_path)
    print(f"Wrote PPTX: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
