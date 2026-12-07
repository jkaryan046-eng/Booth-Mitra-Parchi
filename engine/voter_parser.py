import re
import pdfplumber
import pandas as pd
from .hindi import normalize

def extract_voters(path):
    records = []
    section = ""
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages[2:-1], 3):
            header = page.crop((0, 0, page.width, 110)).extract_text() or ""
            match = re.search(r"अनुभाग नाम और क्रमांक\s*[:：]\s*(.+)", header)
            if match:
                section = match.group(1).strip()
            bottom = page.height - 35
            height = (bottom - 95) / 10
            width = page.width / 3
            for row in range(10):
                for col in range(3):
                    raw = page.crop((col*width, 95+row*height, (col+1)*width, min(bottom,95+(row+1)*height))).extract_text() or ""
                    if not re.search(r"नाम\s*[:：]", raw):
                        continue
                    def field(pattern):
                        m = re.search(pattern, raw)
                        return normalize(m.group(1)) if m else ""
                    records.append({
                        "serial": field(r"^\s*(\d+)"),
                        "section": section,
                        "name": field(r"नाम\s*[:：]\s*([^\n]+)"),
                        "relation_name": field(r"(?:पिता|पति|माता|रिश्तेदार)(?: का नाम)?\s*[:：]\s*([^\n]+)"),
                        "house_no": field(r"मकान नंबर\s*[:：]\s*([^\n]+)"),
                        "age": field(r"आयु\s*[:：]\s*(\d+)"),
                        "gender": field(r"लिंग\s*[:：]\s*(पुरुष|महिला|तृतीय लिंग)"),
                        "epic": field(r"\b([A-Z]{2,3}\d{7}|[A-Z]{2}/\d+/\d+/\d+)\b"),
                        "status": "DELETED" if "DELETED" in raw else "unverified",
                        "page": number,
                        "raw_text": raw,
                        "review_required": True
                    })
    return records

def export_excel(path, output):
    pd.DataFrame(extract_voters(path)).to_excel(output, sheet_name="Voter_List", index=False)
