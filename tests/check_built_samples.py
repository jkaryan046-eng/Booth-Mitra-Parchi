from pathlib import Path
import sys

import pypdfium2 as pdfium


def check_samples(directory):
    for filename, expected in (
        ("a4-sample.pdf", (210, 297)),
        ("thermal-58-sample.pdf", (58, 75)),
        ("thermal-80-sample.pdf", (80, 75)),
    ):
        path = Path(directory) / filename
        with pdfium.PdfDocument(path) as document:
            if len(document) != 3:
                raise ValueError(f"{path}: expected three pages, found {len(document)}")
            for page in document:
                actual = tuple(value * 25.4 / 72 for value in page.get_size())
                if any(abs(got - want) > 0.01 for got, want in zip(actual, expected)):
                    raise ValueError(f"{path}: expected {expected} mm, found {actual} mm")
                page.close()
        print(f"Verified {path} (3 pages, {expected[0]} × {expected[1]} mm)")


if __name__ == "__main__":
    for path in sys.argv[1:]:
        check_samples(path)
