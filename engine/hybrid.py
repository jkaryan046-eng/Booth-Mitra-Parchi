from .pdf_text import extract_pages
from .ocr import recognize_page
from .hindi import normalize


def extract_document(path, executable='tesseract', tessdata_dir=None):
    for record in extract_pages(path):
        if record['needs_ocr']:
            try:
                record['text'] = recognize_page(path, record['page'] - 1, executable=executable, tessdata_dir=tessdata_dir)
                record['engine'] = 'Tesseract'
                record['needs_ocr'] = not bool(record['text'].strip())
            except Exception as exc:
                record['error'] = str(exc)
        record['raw_text'] = record['text']
        record['text'] = '\n'.join(normalize(line) for line in record['text'].splitlines())
        record['review_required'] = True
        yield record
