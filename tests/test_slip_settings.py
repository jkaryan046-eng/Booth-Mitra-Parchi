import tempfile
import unittest
from pathlib import Path

from engine.slip_settings import SlipSettings


class SlipSettingsTests(unittest.TestCase):
    def test_save_and_load_round_trip(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = Path(tempdir) / "settings.json"
            settings = SlipSettings(election_name="Test Election", slips_per_page=4)

            settings.save(path)
            loaded = SlipSettings.load(path)

            self.assertEqual(loaded.election_name, "Test Election")
            self.assertEqual(loaded.slips_per_page, 4)

    def test_default_contact_details(self):
        settings = SlipSettings()
        self.assertEqual(settings.company_name, "Rohitaksh Tech & Media")
        self.assertEqual(settings.company_email, "manishxvz@gmail.com")
        self.assertEqual(settings.company_contacts, "9589295040, 9584995040")
        self.assertEqual(settings.company_address, "New Purena, Raipur (C.G.) 492001")

    def test_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            SlipSettings(page_type="invalid").validate()
        with self.assertRaises(ValueError):
            SlipSettings(box_color_hex="red").validate()


if __name__ == "__main__":
    unittest.main()
