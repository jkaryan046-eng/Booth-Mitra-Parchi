import subprocess
import tempfile
from pathlib import Path


def recognize_page(pdf_path, page_index, executable='tesseract', languages='hin+eng', dpi=350, tessdata_dir=None):
    import pypdfium2 as pdfium
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / 'page.png'
        with pdfium.PdfDocument(pdf_path) as doc:
            page = doc[page_index]
            bitmap = page.render(scale=dpi / 72)
            try:
                bitmap.to_pil().save(image)
            finally:
                bitmap.close()
                page.close()
        args = [str(executable), str(image), 'stdout', '-l', languages, '--psm', '6']
        if tessdata_dir:
            args.extend(['--tessdata-dir', str(tessdata_dir)])
        result = subprocess.run(args, capture_output=True, encoding='utf-8', check=True, timeout=180)
        return result.stdout
