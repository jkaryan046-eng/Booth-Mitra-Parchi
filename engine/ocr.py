import subprocess
import tempfile
from pathlib import Path


def recognize_page(pdf_path, page_index, executable='tesseract', languages='hin+eng', dpi=350, tessdata_dir=None):
    import pymupdf
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / 'page.png'
        with pymupdf.open(pdf_path) as doc:
            doc[page_index].get_pixmap(dpi=dpi, alpha=False).save(str(image))
        args = [str(executable), str(image), 'stdout', '-l', languages, '--psm', '6']
        if tessdata_dir:
            args.extend(['--tessdata-dir', str(tessdata_dir)])
        result = subprocess.run(args, capture_output=True, encoding='utf-8', check=True, timeout=180)
        return result.stdout
