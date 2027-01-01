import json
import sqlite3
from .hindi import safe_field_correction
from .sqlite_utils import sqlite_connection

EDITABLE = {"name", "relation_name", "house_no", "age", "gender", "epic", "serial", "section", "status"}

def pending_records(db_path, ward=None, part=None, limit=100):
    sql = "SELECT id, ward, part, payload FROM voter_records WHERE review_required=1"
    args = []
    for field, value in (("ward", ward), ("part", part)):
        if value is not None:
            sql += " AND " + field + "=?"
            args.append(str(value))
    with sqlite_connection(db_path) as conn:
        rows = conn.execute(sql + " ORDER BY id LIMIT ?", args + [max(1, min(int(limit), 1000))]).fetchall()
    return [dict(json.loads(payload), id=i, ward=w, part=p) for i,w,p,payload in rows]

def verify_record(db_path, record_id, corrections=None):
    corrections = corrections or {}
    if set(corrections) - EDITABLE:
        raise ValueError("Unsupported correction field")
    with sqlite_connection(db_path) as conn:
        row = conn.execute(
            "SELECT serial, epic, name, payload FROM voter_records WHERE id=?",
            (record_id,),
        ).fetchone()
        if row is None:
            raise ValueError("Record not found")
        serial, epic, name, raw_payload = row
        payload = json.loads(raw_payload)
        for field, value in corrections.items():
            payload[field] = safe_field_correction(str(value), field)
        if not str(payload.get("name") or "").strip():
            raise ValueError("Name is required")
        payload["review_required"] = False
        payload.setdefault("serial", serial)
        payload.setdefault("epic", epic)
        payload.setdefault("name", name)
        conn.execute(
            "UPDATE voter_records SET payload=?, name=?, epic=?, serial=?, review_required=0 WHERE id=?",
            (
                json.dumps(payload, ensure_ascii=False),
                payload.get("name"),
                payload.get("epic"),
                payload.get("serial"),
                record_id,
            ),
        )
