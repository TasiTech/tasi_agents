
import os
import re
import shutil
import sys
import tempfile
import json
from functools import partial
from collections.abc import Iterable
from pathlib import Path

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))

from src.common import g_config, logger, S3Conn
from src.doc_processor.parser.image_parser import ImageParser, is_image_document
from src.doc_processor.parser.image_captioner import ImageCaptioner, ParserJsonCaptioner
from src.doc_processor.parser.mineru import MinerUParser
from src.doc_processor.parser.office_parser import OfficeParser
from src.doc_processor.parser.paddleocr import PaddleOcrParser
from src.doc_processor.parser.text_parser import TextParser, is_text_document
from document import Document
from src.doc_processor.parser.markdown_chunker import MarkdownChunker, RecursiveCharacterTextSplitter
from src.knowledge_base.embeddings import OpenAICompatibleImageEmbedding

project_base_dir = g_config.get("project_base_dir")


def document_parser_type() -> str:
    parser_config = (g_config.get("document", {}) or {}).get("parser", {}) or {}
    parser_type = str(
        parser_config.get("type")
        or parser_config.get("name")
        or "mineru"
    ).strip().lower()
    if parser_type in {"paddleocr", "paddle_ocr", "paddleocr-vl", "paddleocrvl"}:
        return "paddleocr"
    return "mineru"


def image_document_parser_mode() -> str:
    parser_config = (g_config.get("document", {}) or {}).get("parser", {}) or {}
    image_mode = str(parser_config.get("image_mode") or "simple").strip().lower()
    if image_mode in {"parser", "document", "ocr", "structured"}:
        return "parser"
    return "simple"


def image_caption_source_uses_model(source: str) -> bool:
    return str(source or "").strip().lower() in {"model", "vision", "vlm"}


class DocProcessor(object):
    def __init__(self,
                 doc_name, 
                 doc_location,
                 doc_store_mode,
                 start_page=0,
                 end_page=100000,
                 callback=None,
    ):
        self.doc_name = doc_name
        self.doc_store_mode = doc_store_mode
        self.doc_path = doc_location
        self.callback = callback
        self.batch_size = 4
        self.start_page = start_page
        self.end_page = end_page
        self.parser= None
        self.chunker = MarkdownChunker()
        config = g_config.get("document", {}) or {}
        self.chunk_mode = str(config.get("chunk_mode") or "markdown").strip().lower()
        self.chunk_size = int(config.get("chunk_size", 500))
        self.chunk_overlap = int(config.get("chunk_overlap", min(50, max(self.chunk_size - 1, 0))))
        if self.chunk_size <= 0 or not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("document.chunk_size must be positive and 0 <= document.chunk_overlap < document.chunk_size.")
        self.final_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            keep_separator=True,
            strip_whitespace=False,
        )
        self.index_images = bool(config.get("index_images", True))
        self.image_embedding_configured = OpenAICompatibleImageEmbedding.is_configured(g_config)
        caption_config = config.get("image_caption", {}) or {}
        self.image_caption_source = str(caption_config.get("source") or "auto").strip().lower()
        self.parser_json_captioner = ParserJsonCaptioner.from_config(g_config)
        self.captioner = None
        if self.image_caption_source in {"auto", "model", "vision", "vlm"}:
            self.captioner = ImageCaptioner.from_config(g_config)

    def _form_meta_data(self, chunk, md_path, images, images_dir):
        # logging.info(chunk)
        meta_header = chunk.get("meta_header", [])
        meta_position = chunk.get("meta_position", [])
        header1 = header2 = ""
        if meta_header:
            #捕获Header 1和Header 2的内容，确保Header 2只到下一个Header开始或结束
            match = re.search(r'Header 1:(.*?), Header 2:(.*?)(?=, Header \d+:|$)', meta_header[0])
            if match:
                header1 = match.group(1).strip() if match.group(1) else ""
                header2 = match.group(2).strip() if match.group(2) else ""


        meta_data = {
            "doc_name": self.doc_name,
            "doc_mode": self.doc_store_mode,
            "doc_path": self.doc_path,
            "images": images,
            "images_dir": images_dir,
            "md_path": md_path,
            "header": meta_header,
            "chaptername": header1,
            "sectionname": header2,
            "position": meta_position
        }
        if chunk.get("image_captions"):
            meta_data["image_captions"] = chunk["image_captions"]
        if images:
            meta_data["image_count"] = len(images)
        return meta_data

    def _resolve_local_image_path(self, images_dir, image_name):
        image_ref = str(image_name or "").strip()
        if not image_ref:
            return None

        image_path = Path(image_ref)
        if image_path.is_absolute() and image_path.exists():
            return image_path

        images_root = Path(images_dir)
        candidates = [
            images_root / image_ref,
            images_root.parent / image_ref,
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return None

    @staticmethod
    def _strip_markdown_image_links(content):
        content = re.sub(r"^[ \t]*!\[[^\]]*]\([^)]+\)[ \t]*$", "", str(content or ""), flags=re.MULTILINE)
        content = re.sub(r"!\[[^\]]*]\([^)]+\)", "", content)
        return re.sub(r"\n{3,}", "\n\n", content).strip()

    @staticmethod
    def _structured_parser_json_payload(caption):
        caption_text = str(caption or "").strip()
        if not caption_text:
            return ""
        try:
            parsed = json.loads(caption_text)
        except json.JSONDecodeError:
            return ""
        if isinstance(parsed, (dict, list)):
            return json.dumps(parsed, ensure_ascii=False, separators=(",", ":"))
        return ""

    def _format_image_caption(self, item):
        image_name = item.get("image", "")
        caption = str(item.get("caption") or "").strip()
        payload = self._structured_parser_json_payload(caption)
        if payload:
            return f"[Image: {image_name}]\n```json\n{payload}\n```"
        return f"[Image: {image_name}]\n{caption}"

    def _structured_only_content(self, captions):
        formatted_items = []
        for item in captions:
            payload = self._structured_parser_json_payload(item.get("caption"))
            if not payload:
                return ""
            formatted_items.append(self._format_image_caption(item))
        return "\n\n".join(formatted_items)

    def _augment_content_with_image_captions(self, content, images, images_dir):
        if not images:
            return content, []

        captions = []
        for image_name in images:
            caption = ""
            source = ""
            if self.parser_json_captioner and self.image_caption_source in {"auto", "parser_json", "json", "structured"}:
                caption = self.parser_json_captioner.caption_file(image_name, images_dir)
                if caption:
                    source = "parser_json"

            if not caption and self.captioner and self.image_caption_source in {"auto", "model", "vision", "vlm"}:
                image_path = self._resolve_local_image_path(images_dir, image_name)
                if image_path:
                    caption = self.captioner.caption_file(str(image_path))
                    if caption:
                        source = "model"

            if not caption:
                continue
            captions.append({"image": image_name, "caption": caption, "source": source})

        if not captions:
            return content, []

        structured_only = ""
        if is_image_document(self.doc_name) and all(item.get("source") == "parser_json" for item in captions):
            structured_only = self._structured_only_content(captions)
        if structured_only:
            return structured_only, captions

        caption_text = "\n\n".join(self._format_image_caption(item) for item in captions)
        if content:
            content = f"{content}\n\n{caption_text}"
        else:
            content = caption_text
        return content, captions

    def _parse_with_document_parser(self, local_doc_path, output_dir):
        parser_type = document_parser_type()
        logger.info("Document parser selected: %s", parser_type)
        if parser_type == "paddleocr":
            self.parser = PaddleOcrParser(
                file_path=local_doc_path,
                output_dir=output_dir,
                start_page=self.start_page,
                end_page=self.end_page,
                callback=self.callback,
            )
            return self.parser.do_parse()

        self.parser = MinerUParser(
            file_path=local_doc_path,
            output_dir=output_dir,
            start_page=self.start_page,
            end_page=self.end_page,
        )
        return self.parser.do_parse()

    def _ensure_original_image_reference(self, local_doc_path, md_path, images_dir):
        image_name = os.path.basename(local_doc_path)
        md_file = Path(md_path)
        images_root = Path(images_dir)
        images_root.mkdir(parents=True, exist_ok=True)

        target_image_path = images_root / image_name
        if Path(local_doc_path).resolve() != target_image_path.resolve():
            shutil.copyfile(local_doc_path, target_image_path)

        content = md_file.read_text(encoding="utf-8") if md_file.exists() else ""
        image_refs = re.findall(r"!\[[^\]]*]\((.*?)\)", content)
        if any(Path(ref.replace("\\", "/")).name == image_name for ref in image_refs):
            return

        relative_ref = os.path.relpath(target_image_path, md_file.parent).replace(os.sep, "/")
        with md_file.open("a", encoding="utf-8") as file_obj:
            if content and not content.endswith("\n"):
                file_obj.write("\n")
            file_obj.write(f"\n![{image_name}]({relative_ref})\n")
    
    def _read_doc_to_local(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                local_doc_path = os.path.join(temp_dir, f"{self.doc_name}")
                s3_client = S3Conn()
                bucket, key = os.path.split(self.doc_path)
                obj_data = s3_client.get(bucket, key)
                with open(local_doc_path, "wb") as f:
                    f.write(obj_data)

                return local_doc_path
            except Exception as e:
                logger.error(f"Download doc from s3 failed: {e}")
                raise Exception(f"Download doc from s3 failed: {e}")
            
    def _upload_doc_to_s3(self, md_path, images_dir):
        try:
            # 上传图片到S3
            s3_client = S3Conn()
            for root, dirs, files in os.walk(images_dir):
                for file in files:
                    local_image_path = os.path.join(root, file)
                    s3_image_key = os.path.relpath(local_image_path, images_dir)
                    s3_image_key = f"{self.doc_path}/images/{s3_image_key}"
                    with open(local_image_path, "rb") as f:
                        image_data = f.read()
                        if not s3_client.put(f"{self.doc_path}/images", s3_image_key, image_data):
                            logger.error(f"Upload image {s3_image_key} to s3 failed")
                            raise Exception(f"Upload image {s3_image_key} to s3 failed")
            # 更新图片路径为S3路径
            images_dir = f"{self.doc_path}/images/"

            # 上传md文件到S3
            with open(md_path, "rb") as f:
                md_data = f.read()
                s3_md_key = f"{self.doc_path}/{os.path.basename(md_path)}"
                if not s3_client.put(self.doc_path, s3_md_key, md_data):
                    logger.error(f"Upload md file {s3_md_key} to s3 failed")
                    raise Exception(f"Upload md file {s3_md_key} to s3 failed")
            md_path = s3_md_key
            images_dir = f"{self.doc_path}/images/"
            return md_path, images_dir

        except Exception as e:
            logger.error(f"Upload doc images to s3 failed: {e}")
            raise Exception(f"Upload doc images to s3 failed: {e}")

    
    def get_chunks(self):
        if not self.doc_path:
            raise Exception("Document path is empty")
        
        if self.doc_store_mode != "local":
            local_doc_path = self._read_doc_to_local()
        else:
            local_doc_path = self.doc_path
        
        logger.debug(f"Local doc path: {local_doc_path}")
        base_file_name = os.path.splitext(os.path.basename(self.doc_name))[0]
        output_dir = f"{os.path.dirname(local_doc_path)}/{base_file_name}"
        logger.debug(f"Output dir for parsed doc: {output_dir}")
        self.output_dir = output_dir

        should_index_images = self.index_images and self.image_embedding_configured
        if self.index_images and not self.image_embedding_configured:
            logger.warning("Image indexing is enabled but image embedding is not configured; image vectors will be skipped.")
        if is_image_document(self.doc_name):
            if image_document_parser_mode() == "parser" and not image_caption_source_uses_model(self.image_caption_source):
                local_md_path, local_images_dir = self._parse_with_document_parser(local_doc_path, output_dir)
                self._ensure_original_image_reference(local_doc_path, local_md_path, local_images_dir)
            else:
                self.parser = ImageParser(file_path=local_doc_path, output_dir=self.output_dir, callback=self.callback)
                local_md_path, local_images_dir = self.parser.parse()
        elif is_text_document(self.doc_name):
            self.parser = TextParser(file_path=local_doc_path, output_dir=self.output_dir, callback=self.callback)
            local_md_path, local_images_dir = self.parser.parse()
        elif self.doc_name.lower().endswith(('.docx', '.xlsx', '.pptx', '.doc', '.xls', '.ppt')):
            self.parser = OfficeParser(file_path=local_doc_path, output_dir=self.output_dir)
            local_md_path, local_images_dir = self.parser.parse()
        else:
            local_md_path, local_images_dir = self._parse_with_document_parser(local_doc_path, output_dir)

        if self.doc_store_mode != "local":
            md_path, images_dir = self._upload_doc_to_s3(local_md_path, local_images_dir)
        else:
            md_path = local_md_path
            images_dir = local_images_dir

        chunks = self.chunker(
            local_md_path,
            chunk_mode=self.chunk_mode,
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )
        results = []
        for chunk in chunks:
            content, images = "", []

            if "content" in chunk:
                content = chunk["content"]
    
            chunk_images = chunk.get("images", []) or []
            if chunk_images:
                content = self._strip_markdown_image_links(content)
            content, image_captions = self._augment_content_with_image_captions(content, chunk_images, local_images_dir)
            if image_captions:
                chunk = dict(chunk)
                chunk["image_captions"] = image_captions

            if chunk_images:
                images = chunk_images if should_index_images else []

            meta_data = self._form_meta_data(chunk,  md_path, images, images_dir)

            # Captions and structure/image blocks can exceed the initial chunk budget.
            contents = self.final_splitter.split_text(content) if len(content) > self.chunk_size else [content]
            for part in contents:
                results.append(
                    Document(
                        content=part,
                        metadata=dict(meta_data),
                    )
                )

        return results

def process_doc(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page=0, end_page=100000):
    '''
    try:
        doc_processor = DocProcessor(
            doc_name=doc_name,
            doc_store_mode=doc_store_mode,
            doc_location=doc_location,
            start_page=start_page,
            end_page=end_page,
            callback=callback
        )
        chunks = doc_processor.get_chunks()
        return chunks
    except Exception as e:
        callback(-1, f"something wrong happenned in {doc_id} chunk processing.")
        logger.error(f"get_chunks: {e}")
    '''

    doc_processor = DocProcessor(
        doc_name=doc_name,
        doc_store_mode=doc_store_mode,
        doc_location=doc_location,
        start_page=start_page,
        end_page=end_page,
        callback=callback
    )
    chunks = doc_processor.get_chunks()
    return chunks

    return None
