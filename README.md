# PA DocBench

How well do document-extraction tools keep the key fields of **Italian public-administration acts**:
the act number, date, subject, CIG and CUP codes, amounts, and the protocol stamp?

Generic PDF benchmarks use scientific papers and financial reports. Italian *determine*, *delibere*,
*avvisi* and *ordinanze* look different: protocol stamps in boxes, codes in page footers,
digital-signature boxes, and scanned copies. PA DocBench measures what each tool keeps when
it meets them, using public acts published by Italian municipalities and public bodies.

![Key fields found per tool, on born-digital PDFs and on simulated scans](docs/results.svg)

## Results

20 documents from 14 public bodies, 110 hand-checked fields, every tool with its default settings.

| | pdftotext | pypdfium2 | docling |
|---|---|---|---|
| 17 born-digital PDFs (91 fields) | **90** (99%) | 89 (98%) | 83 (91%) |
| 3 simulated scans (19 fields) | 0 | 0 | **12** (63%) |

On born-digital PDFs the plain text-layer tools win. On scans only docling, which runs OCR,
finds anything. No tool is best everywhere.

Where each tool loses fields:

| Hidden text | Example | pdftotext | pypdfium2 | docling |
|---|---|---|---|---|
| Protocol stamp drawn in a box | Verona det. 252, Vicenza (rotated) | ✅ | ✅ | ❌ |
| Protocol stamp without a box | Terni del. 144 | ✅ | ✅ | ✅ |
| Page footer as text | Verona det. 6817 | ✅ | ✅ | ❌ |
| Page footer as an image | Milanosport det. 235 | ❌ | ❌ | ❌ |
| Digital-signature box (form widget) | Politecnico di Milano decree | ✅ | ❌ | ❌ |
| Scanned page | 3 simulated scans | ❌ | ❌ | ✅ |

docling classifies a boxed stamp as a picture and leaves its text out of the Markdown export
([docling#4565](https://github.com/docling-project/docling/issues/4565)); the same kind of stamp
without a box is read. Full per-document results: [`results/report.md`](results/report.md).

## How it is measured

- **Ground truth.** For each document, 4 to 10 fields read by eye from the rendered page, never
  copied from a tool's output: [`ground_truth/`](ground_truth/). No personal names are recorded.
- **Strict score (the main one).** A field counts as found when its value appears in the
  extracted text as a whole token, after lower-casing, collapsing whitespace, and unifying
  typographic apostrophes and dashes. `252` does not count inside `12520`.
- **Score ignoring spaces (secondary).** OCR often glues a value to its label
  (`CUPI35B22000160006`). This score removes all whitespace before matching, so it shows whether the
  characters were read at all. It can over-count: on Verona det. 6817 it "finds" the VAT number
  inside an unrelated code. Read it next to the strict score, never alone.
- **Simulated scans.** Every act we found online was born-digital, so three of them are rendered
  to tilted, noisy, greyscale image-only PDFs by [`scan.py`](src/pa_docbench/scan.py) and
  scored against the same ground truth.

## Run it

Requires Python 3.12+, [uv](https://docs.astral.sh/uv/) and `pdftotext` (poppler).

```bash
uv sync --extra docling        # docling is optional and large; drop --extra docling to skip it
uv run pa-docbench fetch       # downloads the PDFs, rejects any whose sha256 changed, builds the scans
uv run pa-docbench run         # writes results/report.md and results/results.json
uv run python scripts/chart.py # redraws docs/results.svg
```

Run a subset with `--extractor pdftotext --extractor pypdfium2`. Tests: `uv run pytest`.

The PDFs are not stored in this repository: [`manifest.yaml`](manifest.yaml) lists each source URL
and its sha256, and `fetch` refuses a file that changed online.

## Add a tool or a document

- **Tool:** a function in [`extractors.py`](src/pa_docbench/extractors.py) that takes a PDF path and
  returns text, plus one entry in `EXTRACTORS`.
- **Document:** one entry in `manifest.yaml` (URL and sha256) and one file in `ground_truth/`.

## Limits

- 20 documents is a small sample: enough to show failure modes, not to rank tools in general.
- The scans are simulated. Real scans (skew, stains, handwriting) may be harder.
- One annotator wrote the ground truth.
- Each tool runs with its default settings; tuned settings may score differently.
- The score checks that a value is present in the text, not that it is in the right place.

## Licence

- Code: [MIT](LICENSE).
- Ground truth in [`ground_truth/`](ground_truth/): [CC BY 4.0](ground_truth/LICENSE.md).
- The PDFs are not redistributed here; they belong to the Italian public bodies that published them.
