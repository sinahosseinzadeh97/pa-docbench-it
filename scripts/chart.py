"""Draw docs/results.svg from results/results.json: strict field recall per extractor, digital vs simulated scans."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

EXTRACTORS = ["pdftotext", "pypdfium2", "docling"]  # fixed order in both panels, never re-ranked
BAR, TRACK, INK, INK_2, SURFACE = "#257de0", "#cce3fd", "#191919", "#666666", "#ffffff"
WIDTH, LEFT, BAR_W, ROW_H, BAR_H = 640, 110, 360, 34, 10


def totals(results: list[dict], scanned: bool) -> dict[str, tuple[int, int]]:
    out = {}
    for name in EXTRACTORS:
        rows = [r for r in results if r["extractor"] == name and r["doc"].endswith("-scan") == scanned]
        found, total = sum(sum(r["found"].values()) for r in rows), sum(len(r["found"]) for r in rows)
        assert 0 <= found <= total and total > 0, (name, scanned, found, total)
        out[name] = (found, total)
    return out


def panel(y: int, title: str, scores: dict[str, tuple[int, int]]) -> list[str]:
    parts = [f'<text x="24" y="{y}" font-size="15" font-weight="600" fill="{INK}">{escape(title)}</text>']
    for i, name in enumerate(EXTRACTORS):
        found, total = scores[name]
        cy = y + 28 + i * ROW_H
        parts += [
            f'<text x="24" y="{cy + 4}" font-size="13" fill="{INK}">{name}</text>',
            f'<rect x="{LEFT}" y="{cy - BAR_H / 2}" width="{BAR_W}" height="{BAR_H}" rx="4" fill="{TRACK}"/>',
            f'<rect x="{LEFT}" y="{cy - BAR_H / 2}" width="{max(BAR_W * found / total, 0.01):.1f}" '
            f'height="{BAR_H}" rx="4" fill="{BAR}"/>',
            f'<text x="{LEFT + BAR_W + 12}" y="{cy + 4}" font-size="13" fill="{INK}" '
            f'font-variant-numeric="tabular-nums">{found}/{total} · {round(100 * found / total)}%</text>',
        ]
    return parts


def main() -> None:
    results = json.loads(Path("results/results.json").read_text(encoding="utf-8"))
    digital, scans = totals(results, scanned=False), totals(results, scanned=True)
    n_digital = len({r["doc"] for r in results if not r["doc"].endswith("-scan")})
    n_scans = len({r["doc"] for r in results if r["doc"].endswith("-scan")})
    height = 400
    body = [
        f'<rect width="{WIDTH}" height="{height}" fill="{SURFACE}"/>',
        f'<text x="24" y="34" font-size="18" font-weight="700" fill="{INK}">'
        "Key fields found in Italian public-administration acts</text>",
        f'<text x="24" y="56" font-size="12" fill="{INK_2}">Strict match, each tool with its default settings</text>',
        *panel(96, f"Born-digital PDFs ({n_digital} documents)", digital),
        *panel(244, f"Simulated scans ({n_scans} documents)", scans),
        f'<text x="24" y="{height - 14}" font-size="11" fill="{INK_2}">PA DocBench · pdftotext and pypdfium2 have no OCR</text>',
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
        'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
        'aria-label="Field recall per extractor on born-digital PDFs and simulated scans">\n'
        + "\n".join(body) + "\n</svg>\n"
    )
    Path("docs/results.svg").write_text(svg, encoding="utf-8")
    print(digital, scans)


if __name__ == "__main__":
    main()
