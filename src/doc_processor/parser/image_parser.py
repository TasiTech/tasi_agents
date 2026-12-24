import os
import shutil
from pathlib import Path

IMAGE_DOCUMENT_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".bmp",
    ".tif",
    ".tiff",
    ".svg",
}


def is_image_document(filename: str) -> bool:
    return Path(filename).suffix.lower() in IMAGE_DOCUMENT_EXTENSIONS


class ImageParser:
    def __init__(self, file_path: str, output_dir: str, callback=None):
        self.file_path = file_path
        self.output_dir = output_dir
        self.callback = callback
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

    def parse(self) -> tuple[str, str]:
        self._report(0.1, "Reading image document")
        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        doc_output_dir = os.path.join(self.output_dir, base_name, "image")
        images_dir = os.path.join(doc_output_dir, "images")
        os.makedirs(images_dir, exist_ok=True)

        image_name = os.path.basename(self.file_path)
        target_image_path = os.path.join(images_dir, image_name)
        if os.path.abspath(self.file_path) != os.path.abspath(target_image_path):
            shutil.copyfile(self.file_path, target_image_path)
        self._report(0.45, "Image document copied")

        md_path = os.path.join(doc_output_dir, f"{base_name}.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# {image_name}\n\n![{image_name}](images/{image_name})\n")

        self._report(0.8, "Image document parsing finished")
        return md_path, images_dir

    def _report(self, prog: float, msg: str) -> None:
        if self.callback:
            self.callback(prog=prog, msg=msg)
