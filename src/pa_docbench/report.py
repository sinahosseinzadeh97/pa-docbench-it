def to_markdown(results: list[dict]) -> str:
    lines = ["| document | extractor | fields found | missed |", "|---|---|---|---|"]
    for r in results:
        missed = [name for name, ok in r["found"].items() if not ok]
        score = f"{sum(r['found'].values())}/{len(r['found'])}"
        lines.append(f"| {r['doc']} | {r['extractor']} | {score} | {', '.join(missed) or '-'} |")
    return "\n".join(lines) + "\n"
