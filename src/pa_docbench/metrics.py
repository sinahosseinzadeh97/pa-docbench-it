import re

from pa_docbench.normalize import normalize


def field_found(text: str, value: str) -> bool:
    """True if value appears in text as a whole token, after normalizing both."""
    # (?<!\w) / (?!\w): no letter or digit may touch the value, so "252" does not match "12520".
    pattern = rf"(?<!\w){re.escape(normalize(value))}(?!\w)"
    return re.search(pattern, normalize(text)) is not None
