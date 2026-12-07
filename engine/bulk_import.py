from pathlib import Path
from .excel_import import import_excel
from .database import import_pdf

def import_batch(items, db_path):
    results = []
    for item in items:
        path = Path(item['path'])
        try:
            args = (path, db_path, item['ward'], item['part'])
            if path.suffix.lower() == '.xlsx':
                result = import_excel(*args)
            elif path.suffix.lower() == '.pdf':
                result = {'added': import_pdf(*args)}
            else:
                raise ValueError('Unsupported file type')
            results.append({'file': str(path), 'result': result})
        except Exception as exc:
            results.append({'file': str(path), 'error': str(exc)})
    return results
