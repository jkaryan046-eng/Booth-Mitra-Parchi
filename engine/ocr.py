import subprocess
import tempfile
import shutil
import os
from pathlib import Path


def find_tesseract():
    candidates = []
    for name in ('tesseract', 'tesseract.exe'):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    for env_name in ('TESSERACT_PATH', 'TESSERACT_CMD'):
        value = os.getenv(env_name)
        if value:
            candidates.append(value)
    for candidate in candidates:
        path = Path(candidate)
        if path.is_file() or shutil.which(str(path)):
            return str(path)
    return None


def recognize_page(pdf_path, page_index, executable=None, languages='hin+eng', dpi=350, tessdata_dir=None):
    import pymupdf
    executable = executable or find_tesseract()
    if not executable:
        raise FileNotFoundError("Tesseract executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / 'page.png'
        with pymupdf.open(pdf_path) as doc:
            doc[page_index].get_pixmap(dpi=dpi, alpha=False).save(str(image))
        args = [str(executable), str(image), 'stdout', '-l', languages, '--psm', '6']
        if tessdata_dir:
            args.extend(['--tessdata-dir', str(tessdata_dir)])
        result = subprocess.run(args, capture_output=True, encoding='utf-8', check=True, timeout=180)
        return result.stdout
