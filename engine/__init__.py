"""Initialize the packaged text-shaping runtime before importing Pillow."""

import sys
from pathlib import Path

if sys.platform == "win32":
    from ctypes import WinDLL

    # An adjacent DLL can replace the copy bundled inside the portable app.
    candidates = (
        Path(sys.executable).parent / "libfribidi-0.dll",
        Path(__file__).resolve().parents[1] / "libfribidi-0.dll",
    )
    for candidate in candidates:
        if candidate.is_file():
            WinDLL(str(candidate))
            break
