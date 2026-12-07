import pandas as pd
from .hybrid import extract_document
from .hindi_review import review_text

def export_review(pdf_path, output_path, **options):
    rows = []
    for page in extract_document(pdf_path, **options):
        raw = page.get('raw_text', page['text'])
        for number, line in enumerate(raw.splitlines() or [''], 1):
            review = review_text(line)
            rows.append({
                'page': page['page'], 'line': number,
                'engine': page['engine'],
                'original': review['original'],
                'normalized': review['normalized'],
                'flags': ', '.join(review['flags']),
                'review_required': review['review_required'] or page['needs_ocr'],
                'error': page.get('error', '')
            })
    columns = ['page','line','engine','original','normalized','flags','review_required','error']
    frame = pd.DataFrame(rows, columns=columns)
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        frame.to_excel(writer, sheet_name='Hindi_Review', index=False)
        for row in writer.sheets['Hindi_Review'].iter_rows():
            for cell in row:
                if cell.data_type == 'f':
                    cell.data_type = 's'
    return len(rows)
