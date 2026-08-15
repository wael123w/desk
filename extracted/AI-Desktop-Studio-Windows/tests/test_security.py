"""
AI Desktop Studio — Automated Test Suite: Security & Cryptography
"""

import unittest
from app.core.security import SecurityVault

class TestSecurity(unittest.TestCase):
    def setUp(self):
        self.vault = SecurityVault()

    def test_encryption_and_decryption(self):
        original_secret = "AIzaSyD_EXAMPLE_SECRET_API_KEY_2026_TEST"
        encrypted = self.vault.encrypt_secret(original_secret)
        self.assertNotEqual(original_secret, encrypted)
        self.assertTrue(len(encrypted) > 20)

        decrypted = self.vault.decrypt_secret(encrypted)
        self.assertEqual(original_secret, decrypted)

    def test_empty_secret_handling(self):
        self.assertEqual(self.vault.encrypt_secret(""), "")
        self.assertEqual(self.vault.decrypt_secret(""), "")

    def test_invalid_payload_decryption(self):
        corrupted = "corrupted_invalid_encrypted_data_123"
        decrypted = self.vault.decrypt_secret(corrupted)
        self.assertEqual(decrypted, "")

if __name__ == "__main__":
    unittest.main()
