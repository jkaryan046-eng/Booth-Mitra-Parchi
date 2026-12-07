# Reference architecture

Inspected reference: VoterSlip Generator 1.0.2 extracted installer ZIP.

Observed resources: main compiled EXE, nsis_tauri_utils.dll, resources/templates/voters_template.xlsx, resources/templates/slip_header_template.xlsx, Noto script fonts with OFL.txt, resources/tesseract_win/tesseract.exe, OCR DLLs and hin/eng/eng_best/mar traineddata among other languages.

Independent implementation plan: Tauri desktop UI, Python PDF worker using supplied voter_pdf_to_excel.py as parser reference, pdfplumber and optional PyMuPDF (license review required), Tesseract fallback, Hindi Unicode normalization and human review, SQLite, Excel export, slip layout and printing.

Do not redistribute proprietary executable or unverified fonts/binaries. Use upstream licensed dependencies. The extracted installer does not contain editable application source; original UI and behavior have not been verified by running it.
