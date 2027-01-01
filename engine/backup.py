import sqlite3
import os
from pathlib import Path
from .sqlite_utils import sqlite_connection

def backup_database(source, destination):
    source, destination = Path(source), Path(destination)
    if not source.is_file():
        raise FileNotFoundError(source)
    if destination.exists():
        raise FileExistsError(destination)
    with sqlite_connection(source) as src, sqlite_connection(destination) as dst:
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

    with sqlite_connection(backup) as source:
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
