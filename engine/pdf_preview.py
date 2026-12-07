import re
import unicodedata
from functools import lru_cache
from os import replace
from tempfile import NamedTemporaryFile
from io import BytesIO
from pathlib import Path

from .print_layout import PrintLayout

from PIL import Image, ImageDraw, ImageFont, ImageOps, features
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

FONT_DIR = Path(__file__).resolve().parents[1] / "assets" / "fonts"
DEVANAGARI = re.compile(r"[\u0900-\u097f\u200c\u200d]+")


@lru_cache(maxsize=64)
def font(size, bold, hindi):
    if not features.check_feature("raqm"):
        raise RuntimeError("Hindi rendering requires Pillow with HarfBuzz and FriBiDi (RAQM).")
    if hindi:
        name = "NotoSansDevanagari-Bold.ttf" if bold else "NotoSansDevanagari-Regular.ttf"
    else:
        name = "NotoSans-Regular.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size, layout_engine=ImageFont.Layout.RAQM)


def text_runs(value, size, bold):
    start = 0
    for match in DEVANAGARI.finditer(value):
        if match.start() > start:
            yield value[start:match.start()], font(size, bold, False)
        yield match.group(), font(size, bold, True)
        start = match.end()
    if start < len(value):
        yield value[start:], font(size, bold, False)


def line_width(value, size, bold):
    return sum(face.getlength(text) for text, face in text_runs(value, size, bold))


def wrap_text(value, size, bold, width, max_lines):
    value = unicodedata.normalize("NFC", value)
    lines = []
    line = ""
    for word in value.split():
        candidate = f"{line} {word}" if line else word
        if line_width(candidate, size, bold) <= width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
            if len(lines) == max_lines:
                break
        if line_width(line, size, bold) > width:
            raise ValueError("A word is too long for this slip. Try a wider format or shorter text.")
    if len(lines) == max_lines:
        raise ValueError("Text is too long for this slip. Try fewer slips per page or shorter text.")
    if line:
        lines.append(line)
    return lines


class SampleDocument:
    """Use the same print geometry and shaped text in previews and PDFs."""

    def __init__(self, settings, count=None):
        settings.validate()
        self.settings = settings
        self.layout = PrintLayout.for_paper(settings.page_type, settings.slips_per_page)
        self.count = self.layout.capacity if count is None else count
        self.page_count = self.layout.page_count(self.count)
        self.banner = self.load_image(settings.banner_path, settings.banner_size_pct)
        self.logo = self.load_image(settings.logo_path, settings.logo_size_pct)

    def load_image(self, path, percent):
        if not path or not percent or self.settings.plain_slip:
            return None
        with Image.open(path, formats=("PNG", "JPEG")) as source:
            image = ImageOps.exif_transpose(source)
            image.thumbnail((2400, 2400))
            return image.convert("RGBA")

    def render_page(self, page, dpi=300, single=False):
        serials = self.layout.serials(page, self.count)
        layout = self.layout
        px = lambda mm: round(mm * dpi / 25.4)
        if single:
            _, _, width, height = layout.cell(0)
        else:
            width, height = layout.width, layout.height
        image = Image.new("RGB", (px(width), px(height)), "white")
        draw = ImageDraw.Draw(image)
        for index, serial in enumerate(serials):
            x, y, cell_width, cell_height = layout.cell(index)
            if single:
                x, y = 0, 0
            self.draw_slip(image, draw, x, y, cell_width, cell_height, serial, px)
            if single:
                return image
            if self.settings.crop_marks and not layout.thermal:
                tick = px(1.2)
                for cx, cy in ((x, y), (x + cell_width, y), (x, y + cell_height), (x + cell_width, y + cell_height)):
                    draw.line((px(cx) - tick, px(cy), px(cx) + tick, px(cy)), fill="black")
                    draw.line((px(cx), px(cy) - tick, px(cx), px(cy) + tick), fill="black")
        if self.settings.page_numbers:
            face = font(max(px(2.6), 1), False, False)
            draw.text((px(width / 2), px(height - layout.margin / 2)), f"{page + 1} / {self.page_count}",
                      font=face, fill="black", anchor="mm")
        return image

    def draw_slip(self, image, draw, x, y, width, height, serial, px):
        settings = self.settings
        thermal = self.layout.thermal
        border = "#000000" if thermal else settings.box_color_hex
        gap = 0.65 if thermal else 1.2
        draw.rectangle((px(x + gap), px(y + gap), px(x + width - gap) - 1, px(y + height - gap) - 1),
                       outline=border, width=max(1, px(0.22)))
        center = px(x + width / 2)
        inner_width = px(width - 2 * (gap + 1.5))
        available_top = px(y + gap + 1.0)
        available_bottom = px(y + height - gap - 1.0)

        compact = height < 29
        roomy = height >= 50 and not thermal
        text_mm = 2.15 if compact else 3.4 if roomy else 2.8 if thermal else 3.1
        title_mm = 2.7 if compact else 4.5 if roomy else 3.3 if thermal else 3.8
        fields = (
            (settings.election_name or "मतदाता सूचना पर्ची", title_mm, True, 2),
            ("काल्पनिक नमूना", text_mm, True, 1),
            (f"नाम: नमूना मतदाता {serial:03d}", text_mm, False, 1),
            (f"वार्ड: 01   भाग: 01   क्रमांक: {serial:03d}", text_mm, False, 1),
            (" ".join(filter(None, (settings.election_date, settings.election_time))), text_mm, False, 2),
            (settings.polling_station, text_mm, False, 2),
        )
        lines = []
        leading = 1.2 if compact else 1.45 if roomy else 1.28
        for value, size_mm, bold, max_lines in fields:
            size = max(px(size_mm), 1)
            line_height = max(px(size_mm * leading), size + 1)
            for line in wrap_text(value, size, bold, inner_width, max_lines):
                lines.append((line, size, bold, line_height))

        descenders = max(1, px(text_mm * 0.24))
        text_height = sum(line[3] for line in lines) + descenders
        pictures = [(self.banner, settings.banner_size_pct), (self.logo, settings.logo_size_pct)]
        pictures = [(picture, percent) for picture, percent in pictures if picture is not None]
        sized = []
        gutter = 0
        artwork_gap = px(0.9) if pictures else 0
        if pictures:
            band_height = min(px(min(12, height * 0.18)),
                              available_bottom - available_top - text_height - artwork_gap)
            if band_height < max(1, px(1)):
                raise ValueError("There is no room for the artwork. Try fewer slips per page or shorter text.")
            gutter = px(1.5) if len(pictures) == 2 else 0
            usable_width = inner_width - gutter
            requested = [max(1, round(usable_width * percent / 100)) for _, percent in pictures]
            scale = min(1, usable_width / sum(requested))
            for (picture, _), wanted in zip(pictures, requested):
                copy = picture.copy()
                copy.thumbnail((max(1, round(wanted * scale)), band_height), Image.Resampling.LANCZOS)
                if thermal:
                    alpha = copy.getchannel("A")
                    copy = ImageOps.grayscale(copy).convert("RGBA")
                    copy.putalpha(alpha)
                sized.append(copy)
        artwork_height = max((picture.height for picture in sized), default=0)
        content_height = artwork_height + artwork_gap + text_height
        if content_height > available_bottom - available_top:
            raise ValueError("Slip content is too tall. Try fewer slips per page or shorter text.")
        baseline = available_top + (available_bottom - available_top - content_height) // 2
        start = center - (sum(picture.width for picture in sized) + gutter) // 2
        for picture in sized:
            image.paste(picture, (start, baseline + (artwork_height - picture.height) // 2), picture)
            start += picture.width + gutter
        baseline += artwork_height + artwork_gap
        for line, size, bold, line_height in lines:
            baseline += line_height
            start = center - line_width(line, size, bold) / 2
            for text, face in text_runs(line, size, bold):
                draw.text((start, baseline), text, font=face, fill="black", anchor="ls")
                start += face.getlength(text)


def export_sample_pdf(settings, destination, *, count=None, overwrite=False):
    """Export serially numbered sample slips without querying the voter database."""
    destination = Path(destination)
    if destination.exists() and not overwrite:
        raise FileExistsError(destination)
    document = SampleDocument(settings, count)
    width = document.layout.width * 72 / 25.4
    height = document.layout.height * 72 / 25.4
    output = BytesIO()
    pdf = Canvas(output, pagesize=(width, height), pageCompression=1)
    pdf.setTitle("Booth Mitra Parchi - Synthetic print sample")
    dpi = 203 if document.layout.thermal else 300
    for page in range(document.page_count):
        image = document.render_page(page, dpi=dpi)
        pdf.drawImage(ImageReader(image), 0, 0, width, height)
        pdf.showPage()
    pdf.save()
    if overwrite:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(output.getbuffer())
                stream.close()
                replace(temporary, destination)
            finally:
                stream.close()
                temporary.unlink(missing_ok=True)
    else:
        with destination.open("xb") as stream:
            stream.write(output.getbuffer())
    return destination
