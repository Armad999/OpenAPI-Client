from pathlib import Path


def extract_text_excerpt(path: Path) -> str:
    try:
        text = path.read_text(encoding='utf-8', errors='ignore')
        return text
    except Exception:
        return ''