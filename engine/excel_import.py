import sqlite3
import json
import pandas as pd
from .sqlite_utils import sqlite_connection

def import_excel(path, db_path, ward, part):
    frame = pd.read_excel(path, dtype=str).fillna('')
    frame = frame.rename(columns={'क्र.सं.':'serial','EPIC नंबर':'epic','मतदाता का नाम':'name','पिता / पति का नाम':'relation_name'})
    if not {'serial','epic','name'}.issubset(frame.columns):
        raise ValueError('Required columns: serial, epic, name')
    added = duplicates = rejected = 0
    with sqlite_connection(db_path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS voter_records (
            id INTEGER PRIMARY KEY, ward TEXT NOT NULL, part TEXT NOT NULL,
            serial TEXT, epic TEXT, name TEXT, payload TEXT NOT NULL,
            review_required INTEGER NOT NULL DEFAULT 1)""")
        db.execute("BEGIN IMMEDIATE")
        for record in frame.to_dict('records'):
            serial, epic, name = (record[k].strip() for k in ('serial','epic','name'))
            epic = epic.upper()
            if not name or not (serial or epic):
                rejected += 1
                continue
            exists = db.execute("""SELECT 1 FROM voter_records WHERE ward=? AND part=?
                AND ((? != '' AND serial=?) OR (? != '' AND UPPER(epic)=?)) LIMIT 1""",
                (str(ward),str(part),serial,serial,epic,epic)).fetchone()
            if exists:
                duplicates += 1
                continue
            db.execute("INSERT INTO voter_records(ward,part,serial,epic,name,payload) VALUES(?,?,?,?,?,?)",
                (str(ward),str(part),serial,epic,name,json.dumps(record,ensure_ascii=False)))
            added += 1
    return {'added':added,'duplicates':duplicates,'rejected':rejected}
