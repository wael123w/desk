"""
AI Desktop Studio — About, Commercial Licensing & Legal View
"""

import sys
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextBrowser, QTabWidget, QFrame
)
from ...core.config import APP_NAME, APP_VERSION, APP_PUBLISHER, APP_COPYRIGHT, DB_PATH, APP_DATA_DIR

ABOUT_TEXT = f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6;">
  <h2 style="color: #60a5fa; margin-bottom: 4px;">{APP_NAME}</h2>
  <p style="color: #94a3b8; font-size: 14px; margin-top: 0;">Commercial Release Version: <b>{APP_VERSION}</b></p>
  <p><b>Publisher & Engineering:</b> {APP_PUBLISHER}</p>
  <p><b>Copyright:</b> {APP_COPYRIGHT}</p>
  <hr style="border: 0; border-top: 1px solid #30363d; margin: 16px 0;">
  <h3 style="color: #e2e8f0;">Architectural Highlights</h3>
  <ul>
    <li><b>Native Windows x64 Architecture:</b> Engineered in Python 3.11+ and Qt 6 (PySide6) with direct OS integration.</li>
    <li><b>Zero-Telemetry Offline-First:</b> All project code, local settings, and history are stored exclusively in machine SQLite database.</li>
    <li><b>Encrypted PBKDF2/Fernet Vault:</b> API credentials for Gemini, OpenAI, Claude, and Groq are salted and encrypted locally.</li>
    <li><b>Multi-Modal AI Capabilities:</b> Native support for website building, live code rendering, Imagen 3, and Veo 3.1.</li>
  </ul>
</div>
"""

LICENSE_TEXT = f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6;">
  <h2 style="color: #60a5fa;">Commercial Software License</h2>
  <p>Copyright © 2026 {APP_PUBLISHER}. All rights reserved.</p>
  <hr style="border: 0; border-top: 1px solid #30363d; margin: 16px 0;">
  <p><b>Commercial Grant:</b> Permission is granted to the licensee to execute the software, generate digital assets (websites, graphics, video prompts), and utilize all output for commercial, enterprise, and personal applications with zero royalty obligations.</p>
  <p><b>Restrictions:</b> Decompilation, unauthorized resale of the core source binary without appropriate multi-use commercial licensing, or distribution of modified installer bundles is prohibited.</p>
</div>
"""

PRIVACY_TEXT = """
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6;">
  <h2 style="color: #60a5fa;">Privacy & Data Ownership Policy</h2>
  <hr style="border: 0; border-top: 1px solid #30363d; margin: 16px 0;">
  <h3 style="color: #e2e8f0;">Zero-Telemetry Commitment</h3>
  <p>AI Desktop Studio operates under a strict privacy-first architecture:</p>
  <ul>
    <li><b>No Analytics Trackers:</b> The application does not contain Google Analytics, Mixpanel, Sentry, or any background reporting beacons.</li>
    <li><b>Direct API Tunnel:</b> Communication occurs directly between your client machine and the configured AI endpoints (e.g. Google AI Studio, OpenAI).</li>
    <li><b>Local Machine Storage:</b> All generated code, images, and projects reside entirely in your local AppData directory.</li>
  </ul>
</div>
"""

SYSTEM_INFO_TEXT = f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6;">
  <h2 style="color: #60a5fa;">Local System & Storage Diagnostics</h2>
  <hr style="border: 0; border-top: 1px solid #30363d; margin: 16px 0;">
  <table style="width: 100%; border-collapse: collapse;">
    <tr><td style="padding: 8px 0; color: #94a3b8;">Operating System:</td><td><b>{sys.platform} (Windows x64 Compatible)</b></td></tr>
    <tr><td style="padding: 8px 0; color: #94a3b8;">Python Runtime:</td><td><b>{sys.version.split()[0]}</b></td></tr>
    <tr><td style="padding: 8px 0; color: #94a3b8;">SQLite Database Location:</td><td><code>{DB_PATH}</code></td></tr>
    <tr><td style="padding: 8px 0; color: #94a3b8;">Workspace Data Directory:</td><td><code>{APP_DATA_DIR}</code></td></tr>
    <tr><td style="padding: 8px 0; color: #94a3b8;">Binary Execution Mode:</td><td><b>{'Frozen (Production Standalone)' if getattr(sys, 'frozen', False) else 'Direct Script / Interpreted'}</b></td></tr>
  </table>
</div>
"""

class LegalView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        tabs = QTabWidget()
        
        # Tab 1: About
        t1 = QTextBrowser()
        t1.setHtml(ABOUT_TEXT)
        tabs.addTab(t1, "About & Architecture")

        # Tab 2: License
        t2 = QTextBrowser()
        t2.setHtml(LICENSE_TEXT)
        tabs.addTab(t2, "Commercial License")

        # Tab 3: Privacy
        t3 = QTextBrowser()
        t3.setHtml(PRIVACY_TEXT)
        tabs.addTab(t3, "Privacy & Data Policy")

        # Tab 4: Diagnostics
        t4 = QTextBrowser()
        t4.setHtml(SYSTEM_INFO_TEXT)
        tabs.addTab(t4, "System Diagnostics")

        layout.addWidget(tabs)
