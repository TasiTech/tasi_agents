import os
import sys
import re
from typing import List, Optional
import pandas as pd
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from docx import Document as DocxDocument
from docx.document import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import _Cell
import openpyxl

# Add project root to path for imports when running standalone
if __name__ == "__main__":
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.common import logger

class OfficeParser:
    def __init__(self, file_path: str, output_dir: str):
        self.file_path = file_path
        self.output_dir = output_dir
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Ensure output directory exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir, exist_ok=True)

    def parse(self) -> tuple[str, str]:
        """
        Parses office document to markdown.
        Returns:
            tuple: (markdown_file_path, images_directory_path)
        """
        ext = os.path.splitext(self.file_path)[1].lower()
        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        
        # Create output subdirectory structure similar to MinerU
        # output_dir/filename/office/filename.md
        # output_dir/filename/office/images/
        
        doc_output_dir = os.path.join(self.output_dir, base_name, "office")
        images_dir = os.path.join(doc_output_dir, "images")
        os.makedirs(images_dir, exist_ok=True)
        
        self._current_images_dir = images_dir
        
        content = ""
        if ext in ['.docx', '.doc']:
            if ext == '.doc':
                 raise ValueError("Only .docx is supported native python parsing. Please convert .doc to .docx first.")
            content = self._parse_docx()
        elif ext in ['.xlsx', '.xls']:
             content = self._parse_xlsx()
        elif ext in ['.pptx', '.ppt']:
             if ext == '.ppt':
                 raise ValueError("Only .pptx is supported native python parsing. Please convert .ppt to .pptx first.")
             content = self._parse_pptx()
        else:
            raise ValueError(f"Unsupported file extension: {ext}")

        # Save markdown file
        md_path = os.path.join(doc_output_dir, f"{base_name}.md")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return md_path, images_dir

    def _parse_xlsx(self) -> str:
        """Parses .xlsx files to Markdown tables, sheet by sheet."""
        if not os.path.exists(self.file_path):
             raise FileNotFoundError(f"File not found: {self.file_path}")

        try:
            # Need openpyxl for engine 'openpyxl'
            xls = pd.ExcelFile(self.file_path, engine='openpyxl')
            workbook = openpyxl.load_workbook(self.file_path, data_only=True)
        except ImportError:
             raise ImportError("Missing dependencies. Please run: pip install pandas openpyxl tabulate")

        markdown_lines = []
        
        for sheet_name in xls.sheet_names:
            markdown_lines.append(f"## Sheet: {sheet_name}")
            
            # Extract images from sheet if possible
            if sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                if hasattr(sheet, '_images'):
                    for i, image in enumerate(sheet._images):
                        image_filename = f"{sheet_name}_image_{i}.png"
                        # Sanitize filename
                        image_filename = re.sub(r'[\\/*?:"<>|]', "", image_filename)
                        image_path = os.path.join(self._current_images_dir, image_filename)
                        
                        try:
                            # Save image - PIL Image object
                            image.ref.save(image_path)
                            # Create relative path for markdown
                            rel_path = os.path.relpath(image_path, os.path.dirname(self._current_images_dir))
                            # Add to markdown lines (at top of sheet as position is hard to determine in markdown table)
                            markdown_lines.append(f"![{image_filename}]({rel_path})")
                            markdown_lines.append("")
                        except Exception as e:
                            logger.warning(f"Failed to save xlsx image: {e}")

            try:
                df = pd.read_excel(self.file_path, sheet_name=sheet_name, engine='openpyxl')
                
                if df.empty:
                    markdown_lines.append("(Empty Sheet)")
                    continue

                # Use tabulate if available, else simple fallback
                try:
                    import tabulate
                    markdown_lines.append(df.to_markdown(index=False))
                except ImportError:
                    # Simple fallback
                    header = "| " + " | ".join(map(str, df.columns)) + " |"
                    separator = "| " + " | ".join(["---"] * len(df.columns)) + " |"
                    body = []
                    for _, row in df.iterrows():
                        body.append("| " + " | ".join(map(str, row.values)) + " |")
                    markdown_lines.append("\n".join([header, separator] + body))

            except Exception as e:
                logger.warning(f"Failed to parse sheet {sheet_name}: {e}")
                markdown_lines.append(f"> Error parsing sheet {sheet_name}")

            markdown_lines.append("\n")
            
        return "\n".join(markdown_lines)

    def _save_image(self, image_bytes, image_name_prefix):
        if not image_bytes:
            return None
        
        # Simple heuristic for extension or default to png
        # python-docx/pptx usually gives bytes.
        
        import hashlib
        m = hashlib.md5()
        m.update(image_bytes)
        img_hash = m.hexdigest()
        
        image_filename = f"{image_name_prefix}_{img_hash[:8]}.png"
        image_path = os.path.join(self._current_images_dir, image_filename)
        
        with open(image_path, "wb") as f:
            f.write(image_bytes)
            
        rel_path = os.path.relpath(image_path, os.path.dirname(self._current_images_dir))
        return rel_path

    def _parse_docx(self) -> str:
        """Parses a .docx file to Markdown."""
        try:
            from docx import Document
        except ImportError:
            raise ImportError("python-docx not installed. Please run: pip install python-docx")

        doc = Document(self.file_path)
        markdown_lines = []
        
        # Helper to extract images from a paragraph run
        def get_images_from_run(run, run_index, para_index):
            images_md = []
            
            # Define common namespaces
            namespaces = {
                'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
                'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
                'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
                'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
                'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture'
            }
            
            # Combine run element nsmap with our explicit map to ensure coverage
            # Note: nsmap from lxml might have None key for default namespace, which findall doesn't like if we pass it directly sometimes
            # But usually we just need to ensure 'a', 'r', 'w' are present
            search_namespaces = dict(namespaces)
            if run.element.nsmap:
                search_namespaces.update(run.element.nsmap)
                
            # Filter None keys (default namespace) to avoid lxml issues in findall with prefixes
            if None in search_namespaces:
                del search_namespaces[None]

            drawing_elements = run.element.findall('.//w:drawing', namespaces=search_namespaces)
            # Also check for direct pictures (inline) sometimes distinct from drawing? 
            # Usually drawing contains inline or anchor, which contains graphic -> graphicData -> pic -> blipFill -> blip
            
            for i, drawing in enumerate(drawing_elements):
                # Find blip (image reference) using 'a' namespace
                # Structure: w:drawing -> wp:inline/anchor -> a:graphic -> a:graphicData -> pic:pic -> pic:blipFill -> a:blip
                blips = drawing.findall('.//a:blip', namespaces=search_namespaces)
                for blip in blips:
                    embed_id = blip.get(qn('r:embed'))
                    if embed_id:
                        if embed_id in doc.part.related_parts:
                            image_part = doc.part.related_parts[embed_id]
                            image_bytes = image_part.blob
                            image_name = f"docx_p{para_index}_r{run_index}_{i}"
                            rel_path = self._save_image_from_bytes(image_bytes, image_name)
                            if rel_path:
                                images_md.append(f"![image]({rel_path})")
            return images_md

        # Iterate over paragraphs
        for p_idx, para in enumerate(doc.paragraphs):
            
            # Check for images in runs
            for r_idx, run in enumerate(para.runs):
                imgs = get_images_from_run(run, r_idx, p_idx)
                if imgs:
                    markdown_lines.extend(imgs)
                    markdown_lines.append("")

            text = para.text.strip()
            if not text:
                continue
            
            style_name = para.style.name.lower()
            if 'heading 1' in style_name:
                markdown_lines.append(f"# {text}")
            elif 'heading 2' in style_name:
                markdown_lines.append(f"## {text}")
            elif 'heading 3' in style_name:
                markdown_lines.append(f"### {text}")
            elif 'list bullet' in style_name:
                markdown_lines.append(f"- {text}")
            elif 'list number' in style_name:
                markdown_lines.append(f"1. {text}")
            else:
                markdown_lines.append(text)
                
            markdown_lines.append("")

        # Tables (appended at end, sadly losing context order)
        if doc.tables:
            markdown_lines.append("## Tables")
            for table in doc.tables:
                markdown_lines.append(self._table_to_markdown(table))
                markdown_lines.append("")

        return "\n".join(markdown_lines)

    def _table_to_markdown(self, table) -> str:
        rows = []
        for row in table.rows:
            # Handle cells with multiple paragraphs
            row_cells = []
            for cell in row.cells:
                cell_text = cell.text.strip().replace('\n', '<br>')
                row_cells.append(cell_text)
            rows.append(row_cells)

        if not rows:
            return ""

        # Normalize row lengths
        max_cols = max(len(r) for r in rows)
        rows = [r + [''] * (max_cols - len(r)) for r in rows]

        header = rows[0]
        md_table = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join(["---"] * len(header)) + " |"
        ]
        
        for row in rows[1:]:
            md_table.append("| " + " | ".join(row) + " |")
        
        return "\n".join(md_table)

    def _save_image_from_bytes(self, image_bytes, prefix):
        import hashlib
        m = hashlib.md5()
        m.update(image_bytes)
        img_hash = m.hexdigest()
        
        # Try to guess extension or default to png
        ext = ".png"
        header = image_bytes[:4]
        if header.startswith(b'\xff\xd8\xff'):
            ext = ".jpg"
        elif header.startswith(b'\x89PNG'):
            ext = ".png"
        elif header.startswith(b'GIF'):
            ext = ".gif"
            
        image_filename = f"{prefix}_{img_hash[:8]}{ext}"
        image_path = os.path.join(self._current_images_dir, image_filename)
        
        with open(image_path, "wb") as f:
            f.write(image_bytes)
            
        # Return relative path for markdown
        # Assuming markdown file inside 'office' folder and images inside 'office/images'
        return f"images/{image_filename}"

    def _parse_pptx(self) -> str:
        """Parses .pptx slides to Markdown."""
        try:
             from pptx import Presentation
        except ImportError:
             raise ImportError("python-pptx not installed. Please run: pip install python-pptx")

        if not os.path.exists(self.file_path):
             raise FileNotFoundError(f"File not found: {self.file_path}")

        prs = Presentation(self.file_path)
        markdown_lines = []
        
        for i, slide in enumerate(prs.slides):
            markdown_lines.append(f"## Slide {i+1}")
            
            # Extract images from shapes
            for shape in slide.shapes:
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    try:
                        image = shape.image
                        image_bytes = image.blob
                        # image.ext is available
                        ext = image.ext
                        prefix = f"slide_{i+1}"
                        
                        import hashlib
                        m = hashlib.md5()
                        m.update(image_bytes)
                        img_hash = m.hexdigest()
                        
                        image_filename = f"{prefix}_{img_hash[:8]}.{ext}"
                        image_path = os.path.join(self._current_images_dir, image_filename)
                        
                        with open(image_path, "wb") as f:
                            f.write(image_bytes)
                            
                        markdown_lines.append(f"![{prefix}]({f'images/{image_filename}'})")
                        markdown_lines.append("")
                    except Exception as e:
                        logger.warning(f"Failed to extract image from slide {i+1}: {e}")

            title = slide.shapes.title
            if title and title.text:
                markdown_lines.append(f"### {title.text}")
            
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                if shape == title:
                    continue
                
                for paragraph in shape.text_frame.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        indent = "  " * paragraph.level
                        markdown_lines.append(f"{indent}- {text}")
            
            markdown_lines.append("---")
            
        return "\n".join(markdown_lines)

if __name__ == "__main__":
    # Test block
    import sys
    if len(sys.argv) > 1:
        f_path = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else "."
        parser = OfficeParser(f_path, output_dir)
        md_path, img_dir = parser.parse()
        print(f"Markdown: {md_path}")
        print(f"Images: {img_dir}")
