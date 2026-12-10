import pytest

from pa_docbench.bench import run_benchmark, score_document


def test_score_document_marks_each_field_found_or_missed():
    fields = {"cig": "B876C95CE3", "numero_atto": "252"}
    text = "CIG B876C95CE3, importo 12520"
    assert score_document(text, fields) == {"cig": True, "numero_atto": False}


def test_run_benchmark_scores_every_document_with_every_extractor(tmp_path):
    (tmp_path / "gt").mkdir()
    (tmp_path / "gt" / "doc-a.yaml").write_text('id: doc-a\nfields:\n  cig: "X1"\n')
    (tmp_path / "pdfs").mkdir()
    (tmp_path / "pdfs" / "doc-a.pdf").write_bytes(b"%PDF-1.4")
    extractors = {"good": lambda pdf: "CIG X1", "bad": lambda pdf: "nothing here"}

    results = run_benchmark(tmp_path / "gt", tmp_path / "pdfs", extractors)

    assert results == [
        {"doc": "doc-a", "extractor": "good", "found": {"cig": True}},
        {"doc": "doc-a", "extractor": "bad", "found": {"cig": False}},
    ]


def test_run_benchmark_fails_clearly_when_a_pdf_is_missing(tmp_path):
    (tmp_path / "gt").mkdir()
    (tmp_path / "gt" / "doc-a.yaml").write_text('id: doc-a\nfields:\n  cig: "X1"\n')
    (tmp_path / "pdfs").mkdir()

    with pytest.raises(FileNotFoundError, match="doc-a.pdf"):
        run_benchmark(tmp_path / "gt", tmp_path / "pdfs", {"good": lambda pdf: ""})
