from datetime import datetime, timedelta
from pathlib import Path

from .backup import backup_database


def run_scheduled_backup(source, backup_directory, interval_hours=24):
    source = Path(source)
    backup_directory = Path(backup_directory)
    backup_directory.mkdir(parents=True, exist_ok=True)

    latest = max(
        backup_directory.glob("BoothMitraParchi-*.db"),
        key=lambda path: path.stat().st_mtime,
        default=None,
    )
    if latest is not None:
        age = datetime.now().timestamp() - latest.stat().st_mtime
        if age < timedelta(hours=interval_hours).total_seconds():
            return latest

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    destination = backup_directory / f"BoothMitraParchi-{timestamp}.db"
    backup_database(source, destination)
    return destination
