from html import escape
from pathlib import Path
from math import ceil

def export_sample_pdf(settings, destination):
    """Generate a layout proof with fictional data only."""
    from weasyprint import HTML
    settings.validate()
    destination = Path(destination)
    n = settings.slips_per_page
    cols = 1 if n <= 3 else 2 if n <= 12 else 3
    rows = ceil(n / cols)
    w,h = {"A4":(210,297),"A5":(148,210),"Letter":(215.9,279.4)}[settings.page_type]
    def img(path, pct):
        if not path or not pct or settings.plain_slip:
            return ""
        return f'<img src="{escape(Path(path).resolve().as_uri(), quote=True)}" style="max-width:{pct}%;max-height:12mm">'
    cells = []
    for i in range(n):
        contact_details = (
            f'<div class="contact"><b>{escape(settings.company_name)}</b><br>'
            f'{escape(settings.company_email)} | {escape(settings.company_contacts)}<br>'
            f'{escape(settings.company_address)}</div>'
        )
        cells.append(f'<td>{img(settings.banner_path,settings.banner_size_pct)}{img(settings.logo_path,settings.logo_size_pct)}<strong>{escape(settings.election_name or "नमूना पर्ची")}</strong><div>काल्पनिक नाम: नमूना {i+1}</div><div>क्रमांक: {i+1}</div><div>{escape(settings.election_date)} {escape(settings.election_time)}</div><div>{escape(settings.polling_station)}</div>{contact_details}</td>')
    cells += ['<td class="empty"></td>'] * (rows*cols-n)
    body = ''.join('<tr>'+''.join(cells[i:i+cols])+'</tr>' for i in range(0,len(cells),cols))
    footer = '@bottom-center { content: counter(page); }' if settings.page_numbers else ''
    html = f"""<html lang="hi"><meta charset="utf-8"><style>
    @page {{ size: {settings.page_type}; margin: 8mm; {footer} }}
    body {{ margin:0; font-family:'Noto Sans Devanagari','Nirmala UI',sans-serif; font-size:9pt }}
    table {{ border-collapse:collapse; table-layout:fixed; width:100% }}
    td {{ box-sizing:border-box; width:{100/cols}%; height:{(h-18)/rows}mm; border:0.3mm solid {settings.box_color_hex}; text-align:center; padding:1mm; overflow-wrap:anywhere }}
    td.empty {{ border:none }} img,strong {{ display:block; margin:auto }}
    </style><table>{body}</table></html>"""
    data = HTML(string=html).write_pdf()
    with destination.open("xb") as out:
        out.write(data)
    return destination
