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
                import pypdfium2 as pdfium
                with pdfium.PdfDocument(path) as doc:
                    page = doc[index - 1]
                    text_page = page.get_textpage()
                    try:
                        text = text_page.get_text_bounded()
                    finally:
                        text_page.close()
                        page.close()
                engine = 'PDFium'
            yield {'page': index, 'text': text, 'engine': engine, 'needs_ocr': not bool(text.strip())}
