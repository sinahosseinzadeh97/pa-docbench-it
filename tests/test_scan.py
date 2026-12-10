from pathlib import Path

import pypdfium2 as pdfium
import pytest

from pa_docbench.scan import ensure_scan, simulate_scan

SAMPLE = Path("data/pdfs/firenze-pd-7371-2025.pdf")


@pytest.mark.skipif(not SAMPLE.exists(), reason="run `pa-docbench fetch` first")
def test_simulated_scan_keeps_pages_but_has_no_text_layer(tmp_path):
    out = tmp_path / "scan.pdf"

    simulate_scan(SAMPLE, out, seed="firenze")

    source, scan = pdfium.PdfDocument(SAMPLE), pdfium.PdfDocument(out)
    assert len(scan) == len(source)
    assert all(page.get_textpage().get_text_range().strip() == "" for page in scan)


def test_ensure_scan_fails_clearly_when_the_source_pdf_is_missing(tmp_path):
    doc = {"id": "doc-a-scan", "derived_from": "doc-a"}

    with pytest.raises(FileNotFoundError, match="doc-a.pdf"):
        ensure_scan(doc, tmp_path)


def test_ensure_scan_does_not_rebuild_an_existing_scan(tmp_path, monkeypatch):
    (tmp_path / "doc-a.pdf").write_bytes(b"%PDF-1.4")
    (tmp_path / "doc-a-scan.pdf").write_bytes(b"%PDF-1.4")
    monkeypatch.setattr("pa_docbench.scan.simulate_scan", lambda *a, **k: pytest.fail("rebuilt"))

    assert ensure_scan({"id": "doc-a-scan", "derived_from": "doc-a"}, tmp_path) == tmp_path / "doc-a-scan.pdf"
