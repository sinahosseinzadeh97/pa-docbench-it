"""Adapters: each one takes a PDF path and returns the text the tool extracts, with its default settings."""
import subprocess
from functools import lru_cache
from pathlib import Path


def pdftotext(pdf: Path) -> str:
    return subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout


def pypdfium2(pdf: Path) -> str:
    import pypdfium2 as pdfium  # imported here so the module name does not clash with this function

    doc = pdfium.PdfDocument(pdf)
    try:
        return "\n".join(page.get_textpage().get_text_range() for page in doc)
    finally:
        doc.close()


@lru_cache(maxsize=1)
def _docling_converter():
    from docling.document_converter import DocumentConverter  # optional and slow to import

    return DocumentConverter()


def docling(pdf: Path) -> str:
    return _docling_converter().convert(pdf).document.export_to_markdown()


EXTRACTORS = {"pdftotext": pdftotext, "pypdfium2": pypdfium2, "docling": docling}
