from pa_docbench.report import to_markdown


def test_report_row_shows_score_and_missed_fields():
    results = [{"doc": "doc-a", "extractor": "docling", "found": {"cig": True, "protocollo": False}}]
    assert "| doc-a | docling | 1/2 | protocollo |" in to_markdown(results)


def test_report_row_shows_dash_when_nothing_is_missed():
    results = [{"doc": "doc-a", "extractor": "pdftotext", "found": {"cig": True}}]
    assert "| doc-a | pdftotext | 1/1 | - |" in to_markdown(results)
