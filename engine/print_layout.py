from dataclasses import dataclass
from math import ceil

PAPER_SIZES_MM = {
    "A4": (210, 297),
    "A5": (148, 210),
    "Letter": (215.9, 279.4),
    "Thermal 58 mm": (58, 75),
    "Thermal 80 mm": (80, 75),
}
THERMAL_PAPERS = ("Thermal 58 mm", "Thermal 80 mm")
MAX_SAMPLE_SLIPS = 120


@dataclass(frozen=True)
class PrintLayout:
    width: float
    height: float
    margin: float
    columns: int
    rows: int
    capacity: int
    thermal: bool

    @classmethod
    def for_paper(cls, paper, slips_per_page):
        width, height = PAPER_SIZES_MM[paper]
        thermal = paper in THERMAL_PAPERS
        if thermal:
            return cls(width, height, 5, 1, 1, 1, True)
        columns = 1 if slips_per_page <= 3 else 2 if slips_per_page <= 12 else 3
        return cls(width, height, 8, columns, ceil(slips_per_page / columns), slips_per_page, False)

    def cell(self, index):
        width = (self.width - 2 * self.margin) / self.columns
        height = (self.height - 2 * self.margin) / self.rows
        row, column = divmod(index, self.columns)
        return self.margin + column * width, self.margin + row * height, width, height

    def page_count(self, count):
        if type(count) is not int or not 1 <= count <= MAX_SAMPLE_SLIPS:
            raise ValueError(f"Sample count must be 1–{MAX_SAMPLE_SLIPS}")
        return ceil(count / self.capacity)

    def serials(self, page, count):
        if not 0 <= page < self.page_count(count):
            raise ValueError("Sample page is out of range")
        return range(page * self.capacity + 1, min((page + 1) * self.capacity, count) + 1)


def sample_print_layout(settings, destination):
    """Write the original browser-printable synthetic layout."""
    from html import escape
    from pathlib import Path

    settings.validate()
    layout = PrintLayout.for_paper(settings.page_type, settings.slips_per_page)
    title = escape(settings.election_name or "चुनाव का नाम")
    date = escape(settings.election_date)
    time = escape(settings.election_time)
    venue = escape(settings.polling_station)
    slip = f"""<article><strong>{title}</strong><div>{date} {time}</div>
    <b>मतदाता सूचना पर्ची — नमूना</b><div>नाम: नमूना मतदाता</div>
    <div>वार्ड: 01 | भाग: 01 | क्रमांक: 001</div><div>{venue}</div></article>"""
    html = f"""<!doctype html><html lang="hi"><meta charset="utf-8">
    <title>Booth Mitra Parchi - Sample</title><style>
    @page {{size: {layout.width}mm {layout.height}mm; margin: {layout.margin}mm;}}
    body {{font-family: 'Nirmala UI', Mangal, sans-serif; margin:0;}}
    main {{display:grid;grid-template-columns:repeat({layout.columns},1fr);
    grid-template-rows:repeat({layout.rows},1fr);height:{layout.height - 2 * layout.margin - 1}mm;}}
    article {{border:1px solid {settings.box_color_hex};padding:2mm;overflow-wrap:anywhere;break-inside:avoid;}}
    </style><main>{slip * layout.capacity}</main></html>"""
    with Path(destination).open("x", encoding="utf-8") as out:
        out.write(html)
