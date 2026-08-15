"""
AI Desktop Studio — Automated Test Suite: SQLite Database & Multi-Provider Persistence
"""

import unittest
import tempfile
import os
from pathlib import Path
from app.core.database import DatabaseManager

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_studio.db"
        self.db = DatabaseManager(db_path=self.db_path)

    def tearDown(self):
        if self.db_path.exists():
            os.remove(self.db_path)

    def test_save_and_retrieve_project(self):
        files = {
            "index.html": "<h1>Test Site</h1>",
            "css/style.css": "body { color: blue; }",
        }
        self.db.save_project("test_p1", "Portfolio Site", "Modern portfolio", files, "Build portfolio")
        
        projects = self.db.get_all_projects()
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0]["id"], "test_p1")
        self.assertEqual(projects[0]["name"], "Portfolio Site")
        self.assertEqual(projects[0]["files"]["index.html"], "<h1>Test Site</h1>")

        # Delete project
        self.db.delete_project("test_p1")
        self.assertEqual(len(self.db.get_all_projects()), 0)

    def test_provider_encrypted_storage(self):
        self.db.save_provider(
            provider_id="gemini",
            name="Google Gemini",
            provider_type="gemini",
            api_key="AIzaSyD_SECRET_KEY_12345",
            model="gemini-3.7-flash",
            is_active=True
        )
        
        prov = self.db.get_provider("gemini")
        self.assertIsNotNone(prov)
        self.assertEqual(prov["api_key"], "AIzaSyD_SECRET_KEY_12345")
        self.assertEqual(prov["model"], "gemini-3.7-flash")

        active = self.db.get_active_provider()
        self.assertIsNotNone(active)
        self.assertEqual(active["id"], "gemini")

    def test_history_logging_and_filtering(self):
        self.db.add_history_entry("h1", "website", "Site A", "Build site", {"status": "ok"})
        self.db.add_history_entry("h2", "image", "Image B", "Cyberpunk prompt", {"ratio": "1:1"})
        
        all_hist = self.db.get_all_history()
        self.assertEqual(len(all_hist), 2)

        web_only = self.db.get_all_history(tool_filter="website")
        self.assertEqual(len(web_only), 1)
        self.assertEqual(web_only[0]["tool"], "website")

        searched = self.db.get_all_history(search_query="Cyberpunk")
        self.assertEqual(len(searched), 1)
        self.assertEqual(searched[0]["id"], "h2")

        self.db.delete_history_item("h1")
        self.assertEqual(len(self.db.get_all_history()), 1)

        self.db.clear_history()
        self.assertEqual(len(self.db.get_all_history()), 0)

    def test_settings_persistence(self):
        self.db.set_setting("theme", "light")
        self.db.set_setting("language", "ar")
        self.assertEqual(self.db.get_setting("theme"), "light")
        self.assertEqual(self.db.get_setting("language"), "ar")

if __name__ == "__main__":
    unittest.main()
