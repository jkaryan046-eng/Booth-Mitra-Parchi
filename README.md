# Booth Mitra Parchi

**Version:** 1.1.0

Offline Windows voter slip generator.

## Features
- PDF and Excel voter-list import
- Batch PDF and Excel import
- SQLite-backed voter records
- Hindi Unicode normalization
- Conservative name correction that does not guess or transliterate voter names
- Manual verification and review
- Voter search
- Voter slip designer and print previews
- Excel, CSV, JSON, and ZIP export
- Database backup, scheduled backup, and restore
- Tesseract OCR status detection
- A4/A5/Letter sample PDF generation and print access
- Application logging and privacy controls
- First-run onboarding and in-app Help
- Company branding and contact details

## Requirements
- Windows 10/11 or a desktop Linux environment
- Python 3.10 or newer
- Microsoft Excel not required
- Tesseract is optional and only needed by OCR fallback paths

## Setup
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py app.py
```

For Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 app.py
```

The database is stored in `~/BoothMitraParchi/voters.db`.
Use **Backup Database** to create a SQLite backup and **Restore Database** to replace the current database from a verified backup.
Use **Batch Import** for multiple PDF/Excel files with one ward and part value.
Use **OCR Status** to verify Tesseract availability, or set `TESSERACT_PATH`.
Use **Delete All Data** to permanently remove all voter records.
Use **Help**, **About**, and **Contact** for app instructions and company information.

## Backup and privacy
- A database backup is created automatically once every 24 hours.
- Scheduled backups are stored in `~/BoothMitraParchi/Backups`.
- Restore replaces the current database only after the backup passes an SQLite integrity check.
- Application logs are written to `~/BoothMitraParchi/booth-mitra.log`.
- **Delete All Data** permanently removes all voter records from the local database.

Do not commit real voter records, database files, backups, or exported data.

## OCR setup
Install Tesseract and ensure `tesseract` is available in `PATH`. On Windows, either add Tesseract to `PATH` or set:

```powershell
$env:TESSERACT_PATH = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Hindi OCR requires the corresponding Tesseract language data, including the `hin` traineddata file.

## Tests
```bash
python3 -m unittest discover -s tests -v
```

## Build a Windows executable
```powershell
py -m pip install pyinstaller
.\build.ps1
```

The distributable is written to `dist\BoothMitraParchi.exe`.
The app icon and installer branding use `assets/booth-mitra.ico`.

## Windows installer
After building the executable, open `installer.iss` with Inno Setup 6 and compile it.
The installer is written to `installer\BoothMitraParchi-Setup-1.1.0.exe`.

## GitHub Actions
- Pushes to `main` or `master` build the Windows executable and upload it as an Actions artifact.
- Manual runs are available from **Actions -> Windows build -> Run workflow**.
- A `v*` tag, such as `v1.1.0`, creates a GitHub release containing `BoothMitraParchi-1.1.0.exe`.

## Company details
- **Company:** Rohitaksh Tech & Media
- **Email:** manishxvz@gmail.com
- **Contact:** 9589295040, 9584995040
- **Address:** New Purena, Raipur (C.G.) 492001

Do not commit real voter records or third-party proprietary binaries. Review dependency licenses before distribution.

## Version 1.1.0
- Added batch PDF and Excel import.
- Added database backup, restore, scheduled backup, and privacy reset.
- Added Tesseract OCR detection and name-safe correction.
- Added first-run onboarding, Help, About, and Contact sections.
- Added application logging, branding, and Windows installer support.
