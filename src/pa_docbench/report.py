def _score(found: dict[str, bool]) -> str:
    return f"{sum(found.values())}/{len(found)}"


def to_markdown(results: list[dict]) -> str:
    lines = [
        "| document | extractor | strict | ignoring spaces | missed (strict) |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        missed = [name for name, ok in r["found"].items() if not ok]
        lines.append(
            f"| {r['doc']} | {r['extractor']} | {_score(r['found'])} | "
            f"{_score(r['found_ignoring_spaces'])} | {', '.join(missed) or '-'} |"
        )
    return "\n".join(lines) + "\n"
