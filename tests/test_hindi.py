import unittest

from engine.hindi import normalize, convert_to_english, safe_field_correction


class HindiNormalizationTests(unittest.TestCase):
    def test_normalizes_whitespace_and_unicode(self):
        self.assertEqual(normalize("  राम   कुमार  "), "राम कुमार")

    def test_does_not_guess_or_modify_voter_text(self):
        text = "नाम:  राम कुमार"
        self.assertEqual(normalize(text), "नाम: राम कुमार")

    def test_name_fields_are_never_transliterated_or_guessed(self):
        self.assertEqual(convert_to_english("सोना", "name"), "सोना")
        self.assertEqual(convert_to_english("लाल सिंह", "name"), "लाल सिंह")
        self.assertEqual(safe_field_correction("लाल  सिंह", "name"), "लाल सिंह")


if __name__ == "__main__":
    unittest.main()
