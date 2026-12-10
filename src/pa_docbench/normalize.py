def normalize(text: str) -> str:
    # Typographic variants, not different content: tools disagree on which one they emit.
    text = text.replace("’", "'").replace("–", "-").replace("—", "-")
    text = text.lower()
    return " ".join(text.split())
