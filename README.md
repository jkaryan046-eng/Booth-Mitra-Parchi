# Booth Mitra Parchi

An offline desktop app for importing, reviewing, searching, and exporting voter records, with a separate designer for synthetic printing samples.

## Windows

Download the Windows x64 artifact from the **Windows portable and setup** workflow run for your branch.

- **Booth-Mitra-Parchi-Portable.exe** runs without installation or a separate Python runtime.
- **Booth-Mitra-Parchi-Setup.exe** installs the app for the current Windows user and adds a Start menu shortcut.

The binaries are unsigned. The portable and installed versions keep local application data in `~/BoothMitraParchi`.

## Sample PDF and printing

Open **Parchi Designer**, choose the paper, and enter a sample count. Use **Print Preview** to review each page, **Save Sample PDF** to export, or **Open PDF to Print** to save and open the file in the default PDF viewer. The preview and PDF share the same layout. Sample slips are always numbered fictional records and are independent of imported data.

| Format | Page size | Suggested print setting |
| --- | --- | --- |
| A4 | 210 × 297 mm | A4, actual size (100%) |
| A5 | 148 × 210 mm | A5, actual size (100%) |
| Letter | 215.9 × 279.4 mm | Letter, actual size (100%) |
| Thermal 58 mm | 58 × 75 mm | 58 mm roll with a 75 mm page length, actual size |
| Thermal 80 mm | 80 × 75 mm | 80 mm roll with a 75 mm page length, actual size |

Thermal layout uses one slip per page with a 5 mm left and right margin and grayscale artwork. Configure the custom paper size in your printer driver before printing. Driver margins, feed, and automatic cutting vary by model. For a physical check, print page 1 at actual size and check that the border, numbers, Hindi characters, and any banner or logo fit, then print the remaining pages.

PNG and JPEG images are supported. The banner and logo share the top band in their original proportions. **Plain slip** hides both images. Hindi is shaped with HarfBuzz and the bundled Noto Sans Devanagari fonts. Sample PDFs contain high-resolution raster pages (300 dpi for sheets, 203 dpi for thermal), so their text cannot be selected in a PDF viewer.

## Run and test from source

Use Python 3.12 with Tk installed.

```sh
python -m pip install -r requirements.txt
python app.py
python -m unittest discover -s tests -v
python app.py --sample-output samples
```

On Windows, place the MSYS2 UCRT64 package's `libfribidi-0.dll` beside `app.py` for source runs. The Windows build bundles it. On Linux, Pillow needs RAQM support and a system FriBidi library. The optional OCR utility can use separately installed Tesseract and its language files.

The Windows workflow builds with PyInstaller and NSIS and publishes the two executables, sample PDFs, and dependency notices. For FriBidi's matching source and packaging information, see the [MSYS2 source package](https://packages.msys2.org/base/mingw-w64-fribidi). The portable app can load a replacement `libfribidi-0.dll` placed next to its executable.

Keep voter databases and personal records out of the repository and build artifacts.
