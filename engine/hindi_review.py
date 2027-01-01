import re
import unicodedata
from .hindi import normalize, safe_field_correction

def review_text(raw, field_name="text"):
    corrected = safe_field_correction(raw, field_name)
    flags = []
    if '\ufffd' in raw:
        flags.append('replacement_character')
    if re.search(r'(?:^|\s)[\u093e-\u094d]', corrected):
        flags.append('detached_matra')
    if re.search(r'(?:[\u0904-\u0939]\s+){2,}[\u0904-\u0939]', corrected):
        flags.append('possible_fragmented_word')
    if any(unicodedata.category(c) == 'Co' for c in raw):
        flags.append('possible_legacy_font')
    return {'original': raw, 'normalized': corrected,
            'flags': flags, 'review_required': bool(flags)}
