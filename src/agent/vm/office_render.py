"""Single-file LibreOfficeKit PDF export in an isolated child process."""
import ctypes as c
from pathlib import Path
import sys

PROGRAM = Path("/usr/lib/libreoffice/program")

# Stable leading fields of LibreOfficeKitClass and LibreOfficeKitDocumentClass.
# The object points to its table, whose first field is the table size.
class OfficeMethods(c.Structure):
    _fields_ = [("size", c.c_size_t),
                ("destroy", c.CFUNCTYPE(None, c.c_void_p)),
                ("load", c.CFUNCTYPE(c.c_void_p, c.c_void_p, c.c_char_p))]


class DocumentMethods(c.Structure):
    _fields_ = [("size", c.c_size_t),
                ("destroy", c.CFUNCTYPE(None, c.c_void_p)),
                ("save_as", c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_char_p, c.c_char_p, c.c_char_p))]


def methods(handle, layout):
    if not handle:
        raise RuntimeError("LibreOfficeKit could not open the document")
    table = c.cast(handle, c.POINTER(c.POINTER(layout))).contents.contents
    if table.size < c.sizeof(layout):
        raise RuntimeError("Unsupported LibreOfficeKit ABI")
    return table


def export_pdf(source: Path, output: Path, profile: Path) -> None:
    library = c.CDLL(str(PROGRAM / "libmergedlo.so"))
    init = library.libreofficekit_hook_2
    init.argtypes = [c.c_char_p, c.c_char_p]
    init.restype = c.c_void_p
    office = init(str(PROGRAM).encode(), profile.as_uri().encode())
    api = methods(office, OfficeMethods)
    try:
        document = api.load(office, source.as_uri().encode())
        doc = methods(document, DocumentMethods)
        try:
            if not doc.save_as(document, output.as_uri().encode(), b"pdf", None):
                raise RuntimeError("LibreOfficeKit could not export the PDF")
        finally:
            doc.destroy(document)
    finally:
        api.destroy(office)


if __name__ == "__main__":
    export_pdf(*(Path(arg) for arg in sys.argv[1:]))
