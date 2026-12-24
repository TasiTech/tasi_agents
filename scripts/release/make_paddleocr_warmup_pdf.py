from pathlib import Path
import sys


def pdf_object(index: int, body: bytes) -> bytes:
    return b"%d 0 obj\n%s\nendobj\n" % (index, body)


def build_pdf() -> bytes:
    stream = (
        b"BT\n"
        b"/F1 18 Tf\n"
        b"36 96 Td\n"
        b"(PaddleOCR offline warmup) Tj\n"
        b"0 -28 Td\n"
        b"(Reference PDF) Tj\n"
        b"ET\n"
    )
    objects = [
        pdf_object(1, b"<< /Type /Catalog /Pages 2 0 R >>"),
        pdf_object(2, b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"),
        pdf_object(
            3,
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        ),
        pdf_object(4, b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream)),
        pdf_object(5, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"),
    ]

    output = b"%PDF-1.4\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(output))
        output += obj

    xref_offset = len(output)
    xref = [b"xref\n0 %d\n" % (len(objects) + 1), b"0000000000 65535 f \n"]
    xref.extend(b"%010d 00000 n \n" % offset for offset in offsets[1:])
    output += b"".join(xref)
    output += (
        b"trailer\n"
        b"<< /Size %d /Root 1 0 R >>\n" % (len(objects) + 1)
        + b"startxref\n"
        + str(xref_offset).encode("ascii")
        + b"\n%%EOF\n"
    )
    return output


def main() -> None:
    output_path = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/paddleocr-warmup-reference.pdf")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(build_pdf())


if __name__ == "__main__":
    main()
