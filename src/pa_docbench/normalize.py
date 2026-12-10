def normalize(text: str) -> str:
    text = text.replace("’", "'")
    text = text.lower()
    return " ".join(text.split())