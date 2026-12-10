import hashlib
import urllib.request
from pathlib import Path

TIMEOUT_SECONDS = 60


def _download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return response.read()


def ensure_pdf(doc: dict, dest_dir: Path) -> Path:
    """Return the local PDF for doc, downloading it only if missing; refuse it if its hash differs."""
    path = Path(dest_dir) / f"{doc['id']}.pdf"
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == doc["sha256"]:
        return path
    data = _download(doc["url"])
    actual = hashlib.sha256(data).hexdigest()
    if actual != doc["sha256"]:
        raise ValueError(f"{doc['id']}: sha256 is {actual}, manifest says {doc['sha256']} (the file changed online)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path
