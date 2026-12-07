from pathlib import Path
import pdfplumber

def extract_pages(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    with pdfplumber.open(path) as pdf:
        for index, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ''
            engine = 'pdfplumber'
            if not text.strip():
                import pymupdf
                with pymupdf.open(path) as doc:
                    text = doc[index - 1].get_text()
                engine = 'PyMuPDF'
            yield {'page': index, 'text': text, 'engine': engine, 'needs_ocr': not bool(text.strip())}
