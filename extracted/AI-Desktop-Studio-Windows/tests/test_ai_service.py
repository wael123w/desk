"""
AI Desktop Studio — Automated Test Suite: AI Response Parsing & ZIP Export
"""

import unittest
import tempfile
import zipfile
import os
from pathlib import Path
from app.services.ai_service import AIService
from app.services.project_manager import project_mgr

class TestAIService(unittest.TestCase):
    def test_clean_json_response_with_markdown_fence(self):
        markdown_json = """```json
{
  "index.html": "<!DOCTYPE html><html><body><h1>Hello</h1></body></html>",
  "css/style.css": "body { background: #000; }",
  "js/app.js": "console.log(1);"
}
```"""
        parsed = AIService.clean_json_response(markdown_json)
        self.assertIn("index.html", parsed)
        self.assertIn("css/style.css", parsed)
        self.assertIn("js/app.js", parsed)
        self.assertIn("<h1>Hello</h1>", parsed["index.html"])

    def test_clean_json_response_fallback(self):
        raw_text = "<html><body>Just HTML</body></html>"
        parsed = AIService.clean_json_response(raw_text)
        self.assertIn("index.html", parsed)
        self.assertIn("Just HTML", parsed["index.html"])

    def test_zip_export(self):
        temp_zip = Path(tempfile.gettempdir()) / "test_export.zip"
        files = {
            "index.html": "<html><body>Export Test</body></html>",
            "css/style.css": "h1 { color: red; }",
            "assets/logo.txt": "LOGO_DATA",
        }
        
        exported_path = project_mgr.export_project_to_zip(files, str(temp_zip))
        self.assertTrue(os.path.exists(exported_path))

        # Verify ZIP contents
        with zipfile.ZipFile(exported_path, "r") as zf:
            namelist = zf.namelist()
            self.assertIn("index.html", namelist)
            self.assertIn("css/style.css", namelist)
            self.assertIn("assets/logo.txt", namelist)

        if os.path.exists(temp_zip):
            os.remove(temp_zip)

if __name__ == "__main__":
    unittest.main()
