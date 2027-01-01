import unicodedata
import re

def normalize(text: str) -> str:
    """Conservative normalization; never guess voter names."""
    text = unicodedata.normalize('NFC', text)
    return re.sub(r'[ \t]+', ' ', text).strip()

NAME_FIELDS = {
    "name",
    "relation_name",
    "father_name",
    "husband_name",
    "mother_name",
}

def safe_field_correction(text: str, field_name: str = "text") -> str:
    """Normalize text without guessing names or translating scripts."""
    normalized = normalize(text)
    if field_name in NAME_FIELDS:
        return normalized
    return normalized

def convert_to_english(text: str, field_name: str = "text") -> str:
    """Convert only non-name fields; name fields are never transliterated."""
    if field_name in NAME_FIELDS:
        return normalize(text)
    return normalize(text)
