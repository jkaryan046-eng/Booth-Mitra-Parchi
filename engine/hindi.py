import unicodedata
import re

def normalize(text: str) -> str:
    """Conservative normalization; never guess voter names."""
    text = unicodedata.normalize('NFC', text)
    return re.sub(r'[ \t]+', ' ', text).strip()
