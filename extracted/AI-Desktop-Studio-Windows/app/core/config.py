"""
AI Desktop Studio — Global Configuration & System Paths
"""

import os
import sys
from pathlib import Path

APP_NAME = "AI Desktop Studio"
APP_VERSION = "1.0.0 Pro"
APP_PUBLISHER = "AI Desktop Studio Technologies Ltd."
APP_COPYRIGHT = "© 2026 AI Desktop Studio Technologies Ltd. All rights reserved."

# Determine base paths whether running as script or frozen PyInstaller bundle
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
    APP_DATA_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "AIDesktopStudio"
else:
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    APP_DATA_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "AIDesktopStudio"

APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROJECTS_DIR = APP_DATA_DIR / "projects"
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_CACHE_DIR = APP_DATA_DIR / "cache"
ASSETS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DATA_DIR / "studio.db"

# Assets and Locales in installation directory
ASSETS_DIR = BASE_DIR / "assets"
LOCALES_DIR = BASE_DIR / "app" / "locales"

# Default Supported AI Models
DEFAULT_GEMINI_MODEL = "gemini-3.7-flash"
DEFAULT_IMAGE_MODEL = "imagen-3.0-generate-002"
DEFAULT_VIDEO_MODEL = "veo-3.1-lite-generate-preview"
