from html import escape
from pathlib import Path
import math

def sample_print_layout(settings, destination):
    settings.validate()
    n = settings.slips_per_page
    cols = 1 if n <= 3 else 2 if n <= 12 else 3
    rows = math.ceil(n / cols)
    title = escape(settings.election_name or "चुनाव का नाम")
    date = escape(settings.election_date)
    time = escape(settings.election_time)
    venue = escape(settings.polling_station)
    company = escape(settings.company_name)
    email = escape(settings.company_email)
    contacts = escape(settings.company_contacts)
    address = escape(settings.company_address)
    contact_details = f"<div><b>{company}</b></div><div>{email}</div><div>{contacts}</div><div>{address}</div>"
    slip = f"""<article><strong>{title}</strong><div>{date} {time}</div>
    <b>मतदाता सूचना पर्ची — नमूना</b><div>नाम: नमूना मतदाता</div>
    <div>वार्ड: 01 | भाग: 01 | क्रमांक: 001</div><div>{venue}</div>{contact_details}</article>"""
    html = f"""<!doctype html><html lang="hi"><meta charset="utf-8">
    <title>Booth Mitra Parchi - Sample</title><style>
    @page {{size: {settings.page_type}; margin: 8mm;}}
    body {{font-family: 'Nirmala UI', Mangal, sans-serif; margin:0;}}
    main {{display:grid;grid-template-columns:repeat({cols},1fr);grid-template-rows:repeat({rows},1fr);height:90vh;}}
    article {{border:1px solid {settings.box_color_hex};padding:2mm;overflow-wrap:anywhere;break-inside:avoid;}}
    </style><main>{slip*n}</main></html>"""
    with Path(destination).open("x", encoding="utf-8") as out:
        out.write(html)
