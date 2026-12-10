from collections.abc import Callable
from pathlib import Path

import yaml

from pa_docbench.metrics import field_found, field_found_ignoring_spaces

Extractor = Callable[[Path], str]


def score_document(text: str, fields: dict, match=field_found) -> dict[str, bool]:
    return {name: match(text, str(value)) for name, value in fields.items()}


def run_benchmark(ground_truth_dir: Path, pdf_dir: Path, extractors: dict[str, Extractor]) -> list[dict]:
    results = []
    for gt_file in sorted(Path(ground_truth_dir).glob("*.yaml")):
        truth = yaml.safe_load(gt_file.read_text(encoding="utf-8"))
        if "same_as" in truth:  # e.g. a scan of a document: same fields, different PDF
            original = Path(ground_truth_dir) / f"{truth['same_as']}.yaml"
            truth["fields"] = yaml.safe_load(original.read_text(encoding="utf-8"))["fields"]
        pdf = Path(pdf_dir) / f"{truth['id']}.pdf"
        if not pdf.exists():
            raise FileNotFoundError(f"{pdf} is missing: run `pa-docbench fetch` first")
        for name, extract in extractors.items():
            text = extract(pdf)
            results.append({
                "doc": truth["id"],
                "extractor": name,
                "found": score_document(text, truth["fields"]),
                "found_ignoring_spaces": score_document(text, truth["fields"], field_found_ignoring_spaces),
            })
    return results
