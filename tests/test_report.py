from pa_docbench.report import to_markdown


def _result(found, ignoring_spaces=None):
    return {"doc": "doc-a", "extractor": "docling", "found": found, "found_ignoring_spaces": ignoring_spaces or found}


def test_report_row_shows_both_scores_and_the_strictly_missed_fields():
    row = _result({"cig": True, "cup": False, "protocollo": False}, {"cig": True, "cup": True, "protocollo": False})
    assert "| doc-a | docling | 1/3 | 2/3 | cup, protocollo |" in to_markdown([row])


def test_report_row_shows_dash_when_nothing_is_missed():
    assert "| doc-a | docling | 1/1 | 1/1 | - |" in to_markdown([_result({"cig": True})])
