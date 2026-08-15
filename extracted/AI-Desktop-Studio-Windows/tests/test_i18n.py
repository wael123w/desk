"""
AI Desktop Studio — Automated Test Suite: Internationalization & Localization
"""

import unittest
from app.core.i18n import LocalizationManager, TRANSLATIONS

class TestI18n(unittest.TestCase):
    def setUp(self):
        self.i18n = LocalizationManager("en")

    def test_english_translation(self):
        self.i18n.set_language("en")
        self.assertFalse(self.i18n.is_rtl())
        self.assertEqual(self.i18n.get("generate"), "Generate with AI")

    def test_arabic_translation_and_rtl(self):
        self.i18n.set_language("ar")
        self.assertTrue(self.i18n.is_rtl())
        self.assertEqual(self.i18n.get("generate"), "توليد بالذكاء الاصطناعي")

    def test_dictionary_parity(self):
        en_keys = set(TRANSLATIONS["en"].keys())
        ar_keys = set(TRANSLATIONS["ar"].keys())
        diff = en_keys.symmetric_difference(ar_keys)
        self.assertEqual(len(diff), 0, f"Translation key mismatch: {diff}")

if __name__ == "__main__":
    unittest.main()
