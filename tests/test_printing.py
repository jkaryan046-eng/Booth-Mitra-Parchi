from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from engine.pdf_preview import SampleDocument, export_sample_pdf, font
from engine.print_layout import PrintLayout
from engine.slip_settings import SlipSettings

from PIL import Image, ImageChops, ImageFont
import pypdfium2 as pdfium


class PrintingTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name)
        self.settings = SlipSettings(election_name="शिक्षा क्षेत्र · Test", polling_station="परीक्षण केंद्र",
                                     election_date="01/01/2030", election_time="08:00")

    def assert_pdf(self, path, size, count, *, monochrome=False):
        with pdfium.PdfDocument(path) as document:
            self.assertEqual(len(document), count)
            for index, page in enumerate(document, 1):
                with self.subTest(size=size, page=index):
                    for actual, expected in zip(page.get_size(), size):
                        self.assertAlmostEqual(actual * 25.4 / 72, expected, places=2)
                    bitmap = page.render(scale=1)
                    image = bitmap.to_pil().convert("RGB")
                    background = Image.new("RGB", image.size, "white")
                    box = ImageChops.difference(image, background).getbbox()
                    self.assertIsNotNone(box)
                    self.assertGreater(box[0], 0)
                    self.assertGreater(box[1], 0)
                    self.assertLess(box[2], image.width)
                    self.assertLess(box[3], image.height)
                    if monochrome:
                        red, green, blue = image.split()
                        self.assertIsNone(ImageChops.difference(red, green).getbbox())
                        self.assertIsNone(ImageChops.difference(red, blue).getbbox())
                    bitmap.close()
                page.close()

    def test_a4_multiple_pages_and_partial_sheet(self):
        destination = self.path / "a4.pdf"
        export_sample_pdf(self.settings, destination, count=18)
        self.assert_pdf(destination, (210, 297), 3)
        sample = SampleDocument(self.settings, 18)
        self.assertEqual([list(sample.layout.serials(page, 18)) for page in range(3)],
                         [list(range(1, 9)), list(range(9, 17)), [17, 18]])
        last_page = sample.render_page(2)
        pixel = tuple(round(v * 300 / 25.4) for v in (20, 120))
        self.assertEqual(last_page.getpixel(pixel), (255, 255, 255))

    def test_dense_page_sizes(self):
        for paper, size in (("A5", (148, 210)), ("Letter", (215.9, 279.4))):
            with self.subTest(paper=paper):
                destination = self.path / f"{paper}.pdf"
                settings = replace(self.settings, page_type=paper, slips_per_page=24)
                export_sample_pdf(settings, destination, count=25)
                self.assert_pdf(destination, size, 2)

    def test_thermal_58_and_80_mm_with_color_banner(self):
        banner = self.path / "banner.png"
        Image.new("RGB", (600, 150), "#cc3030").save(banner)
        for width in (58, 80):
            with self.subTest(width=width):
                destination = self.path / f"thermal-{width}.pdf"
                settings = replace(self.settings, page_type=f"Thermal {width} mm", banner_path=str(banner),
                                   box_color_hex="#0044DD")
                document = SampleDocument(settings, 3)
                self.assertEqual(document.layout.capacity, 1)
                export_sample_pdf(settings, destination, count=3)
                self.assert_pdf(destination, (width, 75), 3, monochrome=True)

    def test_banner_and_logo_are_visible_without_overlap(self):
        banner = self.path / "banner.png"
        logo = self.path / "logo.png"
        Image.new("RGB", (900, 200), "#cc3030").save(banner)
        Image.new("RGB", (200, 260), "#3030cc").save(logo)
        settings = replace(self.settings, banner_path=str(banner), logo_path=str(logo), logo_size_pct=35)
        image = SampleDocument(settings).render_page(0, single=True)
        colors = image.getcolors(image.width * image.height)
        self.assertIn((204, 48, 48), [color for _, color in colors])
        self.assertIn((48, 48, 204), [color for _, color in colors])
        dense = SampleDocument(replace(settings, page_type="A5", slips_per_page=24))
        dense_preview = dense.render_page(0, single=True)
        self.assertIn((204, 48, 48), [color for _, color in dense_preview.getcolors(
            dense_preview.width * dense_preview.height)])
        plain = SampleDocument(replace(settings, plain_slip=True)).render_page(0, single=True)
        self.assertNotIn((204, 48, 48), [color for _, color in plain.getcolors(plain.width * plain.height)])

    def test_hindi_conjuncts_use_complex_shaping(self):
        shaped = font(48, False, True)
        basic = ImageFont.truetype(shaped.path, 48, layout_engine=ImageFont.Layout.BASIC)
        example = "क्षेत्र शिक्षा दृष्टि"
        self.assertNotEqual(shaped.getlength(example), basic.getlength(example))
        self.assertFalse(ImageChops.difference(
            SampleDocument(replace(self.settings, election_name="क़िला")).render_page(0, single=True),
            SampleDocument(replace(self.settings, election_name="क़िला")).render_page(0, single=True),
        ).getbbox())

    def test_counts_and_file_safety(self):
        layout = PrintLayout.for_paper("A4", 8)
        for count in (0, 121, True, 2.1):
            with self.subTest(count=count), self.assertRaises(ValueError):
                layout.page_count(count)
        destination = self.path / "existing.pdf"
        destination.write_bytes(b"original")
        with self.assertRaises(FileExistsError):
            export_sample_pdf(self.settings, destination)
        oversized = replace(self.settings, election_name="अ" * 300)
        with self.assertRaises(ValueError):
            export_sample_pdf(oversized, destination, overwrite=True)
        self.assertEqual(destination.read_bytes(), b"original")


if __name__ == "__main__":
    unittest.main()
