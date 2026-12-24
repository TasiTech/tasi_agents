# Copyright (c) Opendatalab. All rights reserved.
import copy
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../.."))

from src.common import logger, g_config
from src.doc_processor.parser.image_parser import is_image_document

class MinerUParser():
    def __init__(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000):
        self.file_path = file_path
        self.output_dir = output_dir
        self.start_page = start_page
        self.end_page = end_page
        mineru_config = g_config.get("document", {}).get("parser", {}).get("mineru", {})
        self.backend = str(mineru_config.get("backend", "pipeline"))
        server_url = mineru_config.get("server_url")
        self.server_url = str(server_url).strip() if server_url else None

    def _covert_to_pdf(self):
        from src.doc_processor.parser.pdf_converter import LibreOfficeConverter
        converter = LibreOfficeConverter(self.file_path)
        pdf_path = converter.convert_to_pdf()
        return pdf_path

    def do_parse(self):
        if self.file_path is None or not os.path.exists(self.file_path):
            raise Exception(f"file_path {self.file_path} not exist")
        
        if not self.file_path.lower().endswith(".pdf") and not is_image_document(self.file_path):
            self.file_path = self._covert_to_pdf()

        if self.backend == "pipeline":
            subprocess_args = [
                'mineru',
                '-p', self.file_path,
                '-o', self.output_dir,
                '-b', self.backend,
                '-s', str(self.start_page), 
                '-e', str(self.end_page),
                ]
        else:
            if not self.server_url:
                raise ValueError(
                    f"MinerU backend {self.backend!r} requires document.parser.mineru.server_url "
                    "or MINERU_SERVER_URL."
                )
            subprocess_args = [
                            'mineru',
                            '-p', self.file_path,
                            '-o', self.output_dir,
                            '-b', self.backend,
                            '-u', self.server_url,
                            '-s', str(self.start_page), 
                            '-e', str(self.end_page),
                            ]
        logger.debug(f"MinerUParser subprocess args: {subprocess_args}")
        
        result = subprocess.run(subprocess_args, capture_output=True, text=True)
        if result.returncode != 0:
            error_output = (result.stderr or "") + "\n" + (result.stdout or "")
            if "No such option" in error_output and ("'-p'" in error_output or '"-p"' in error_output):
                raise RuntimeError(
                    "MinerU CLI is incompatible with this parser (requires MinerU 3.x). "
                    "MinerU 4.x removed the legacy -p/-b command interface. "
                    'Install mineru[core]>=3.4.0,<4 in the API runtime and restart the API, '
                    "or rebuild the API image with the corrected requirements. "
                    f"Original error: {error_output.strip()}"
                )
            logger.error(f"MinerUParser failed: {result.stderr}")
            raise Exception(f"MinerUParser failed: {result.stderr}")

        logger.info(f"MinerUParser succeeded: {result.stdout}")
        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        
        sub_folder = "auto" if self.backend == "pipeline" else "vlm"
        md_path = os.path.join(self.output_dir, f"{base_name}/{sub_folder}/{base_name}.md")

        if not os.path.exists(md_path):
            raise Exception(f"MinerUParser output dir {md_path} not exist")
        
        images_dir = os.path.join(self.output_dir, f"{base_name}/{sub_folder}/images/")
        
        return md_path, images_dir

if __name__ == "__main__":
    file_path = "../test/test.pdf"
    output_dir = "../test/doc_parse_output"
    content = MinerUParser(file_path, output_dir).do_parse()
    print(content)
