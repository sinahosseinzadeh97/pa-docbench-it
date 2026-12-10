import hashlib

import pytest

from pa_docbench import fetch


def _doc(path_bytes):
    return {"id": "doc-a", "url": "https://example.invalid/doc-a.pdf",
            "sha256": hashlib.sha256(path_bytes).hexdigest()}


def test_existing_file_with_right_hash_is_not_downloaded_again(tmp_path, monkeypatch):
    (tmp_path / "doc-a.pdf").write_bytes(b"%PDF original")
    monkeypatch.setattr(fetch, "_download", lambda url: pytest.fail("should not download"))

    path = fetch.ensure_pdf(_doc(b"%PDF original"), tmp_path)

    assert path == tmp_path / "doc-a.pdf"


def test_downloaded_file_with_wrong_hash_is_rejected_and_not_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(fetch, "_download", lambda url: b"%PDF changed by the website")

    with pytest.raises(ValueError, match="sha256"):
        fetch.ensure_pdf(_doc(b"%PDF original"), tmp_path)
    assert not (tmp_path / "doc-a.pdf").exists()
