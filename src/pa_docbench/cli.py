import argparse
import json
from pathlib import Path

import yaml

from pa_docbench.bench import run_benchmark
from pa_docbench.extractors import EXTRACTORS
from pa_docbench.fetch import ensure_pdf
from pa_docbench.report import to_markdown
from pa_docbench.scan import ensure_scan

MANIFEST = Path("manifest.yaml")
GROUND_TRUTH_DIR = Path("ground_truth")
PDF_DIR = Path("data/pdfs")
RESULTS_DIR = Path("results")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="pa-docbench")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="download the PDFs listed in manifest.yaml and check their sha256")
    run = commands.add_parser("run", help="score each extractor against the ground truth")
    run.add_argument("--extractor", action="append", choices=sorted(EXTRACTORS), help="repeatable; default: all")
    args = parser.parse_args(argv)

    if args.command == "fetch":
        for doc in yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))["documents"]:
            print(ensure_scan(doc, PDF_DIR) if "derived_from" in doc else ensure_pdf(doc, PDF_DIR))
        return

    names = args.extractor or sorted(EXTRACTORS)
    results = run_benchmark(GROUND_TRUTH_DIR, PDF_DIR, {name: EXTRACTORS[name] for name in names})
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = to_markdown(results)
    (RESULTS_DIR / "report.md").write_text(report, encoding="utf-8")
    print(report)
