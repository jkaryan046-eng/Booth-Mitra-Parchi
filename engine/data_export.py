import sqlite3
import json
import io
import zipfile
from pathlib import Path
import pandas as pd
from .sqlite_utils import sqlite_connection

def export_data(db_path, destination, ward=None, part=None, verified_only=True):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    clauses, params = [], []
    for column, value in [('ward', ward), ('part', part)]:
        if value is not None:
            clauses.append(column + ' = ?')
            params.append(str(value))
    if verified_only:
        clauses.append('review_required = 0')
    sql = 'SELECT ward, part, serial, epic, name, payload, review_required FROM voter_records'
    if clauses:
        sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY ward, part, id'
    with sqlite_connection(db_path) as db:
        db.row_factory = sqlite3.Row
        records = []
        for row in db.execute(sql, params):
            item = dict(row)
            payload = json.loads(item.pop('payload'))
            for key in ('relation_name', 'house_no', 'age', 'gender', 'section', 'status'):
                item[key] = payload.get(key, '')
            records.append(item)
    columns = ['ward','part','serial','epic','name','relation_name','house_no','age','gender','section','status','review_required']
    frame = pd.DataFrame(records, columns=columns)
    suffix = destination.suffix.lower()
    if suffix == '.json':
        destination.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    elif suffix in ('.xlsx', '.csv', '.zip'):
        def safe(value):
            if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@')):
                return "'" + value
            return value
        frame = frame.apply(lambda col: col.map(safe))
        if suffix == '.zip':
            with zipfile.ZipFile(destination, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
                for index, (ward_id, group) in enumerate(frame.groupby('ward', dropna=False), 1):
                    buffer = io.BytesIO()
                    group.to_excel(buffer, index=False, engine='openpyxl')
                    archive.writestr(f'ward_{index:03d}.xlsx', buffer.getvalue())
                archive.writestr('all_records.csv', frame.to_csv(index=False).encode('utf-8-sig'))
        elif suffix == '.xlsx':
            frame.to_excel(destination, index=False, engine='openpyxl')
        else:
            frame.to_csv(destination, index=False, encoding='utf-8-sig')
    else:
        raise ValueError('Supported formats: XLSX, CSV, JSON, ZIP')
    return len(records)
