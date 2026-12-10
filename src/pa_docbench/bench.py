from collections.abc import Callable
from pathlib import Path

import yaml

from pa_docbench.metrics import field_found

Extractor = Callable[[Path], str]


def score_document(text: str, fields: dict) -> dict[str, bool]:
    return {name: field_found(text, str(value)) for name, value in fields.items()}


def run_benchmark(ground_truth_dir: Path, pdf_dir: Path, extractors: dict[str, Extractor]) -> list[dict]:
    results = []
    for gt_file in sorted(Path(ground_truth_dir).glob("*.yaml")):
        truth = yaml.safe_load(gt_file.read_text(encoding="utf-8"))
        pdf = Path(pdf_dir) / f"{truth['id']}.pdf"
        if not pdf.exists():
            raise FileNotFoundError(f"{pdf} is missing: run `pa-docbench fetch` first")
        for name, extract in extractors.items():
            found = score_document(extract(pdf), truth["fields"])
            results.append({"doc": truth["id"], "extractor": name, "found": found})
    return results
