$ErrorActionPreference = "Stop"

python -m pip install --upgrade pip pyinstaller
python -m PyInstaller --noconfirm --clean BoothMitraParchi.spec
