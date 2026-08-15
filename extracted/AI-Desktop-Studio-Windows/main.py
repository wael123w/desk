#!/usr/bin/env python3
"""
==============================================================================
AI Desktop Studio — Main Application Entrypoint
Target OS: Windows 10 / 11 (64-bit)
Framework: PySide6 (Qt 6 for Python) + SQLite + PyInstaller
==============================================================================
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from app.ui.main_window import MainWindow
from app.core.config import APP_NAME

def main():
    # Enable High DPI Scaling on Windows
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("AI Desktop Studio Technologies Ltd.")

    # Load application icon if present
    icon_path = BASE_DIR / "assets" / "icon.ico"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
