import sqlite3
import os
from pathlib import Path

def backup_database(source, destination):
    source, destination = Path(source), Path(destination)
    if not source.is_file():
        raise FileNotFoundError(source)
    if destination.exists():
        raise FileExistsError(destination)
    with sqlite3.connect(str(source)) as src, sqlite3.connect(str(destination)) as dst:
        src.backup(dst)
        if dst.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Backup integrity check failed')
    return destination

def restore_to_new_database(backup, destination):
    return backup_database(backup, destination)

def restore_database(backup, destination):
    backup, destination = Path(backup), Path(destination)
    if not backup.is_file():
        raise FileNotFoundError(backup)

    with sqlite3.connect(str(backup)) as source:
        integrity = source.execute("PRAGMA integrity_check").fetchone()
        if integrity is None or integrity[0] != "ok":
            raise ValueError("Backup integrity check failed")

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".restore.tmp")
    if temporary.exists():
        temporary.unlink()
    try:
        backup_database(backup, temporary)
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()
    return destination
