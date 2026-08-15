"""
AI Desktop Studio — Website Builder Workspace View
Features multi-file code editing, live DOM preview, prompt iteration, and ZIP bundle export.
"""

import os
import tempfile
import webbrowser
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPlainTextEdit,
    QPushButton, QLabel, QSplitter, QListWidget, QFileDialog, QMessageBox, QFrame, QInputDialog
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from ...services.ai_service import AIService
from ...services.project_manager import project_mgr
from ...core.i18n import i18n
from ...core.database import db

DEFAULT_STARTER_FILES = {
    "index.html": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Desktop Studio</title>
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <header class="navbar">
    <div class="logo">⚡ StudioPro</div>
    <nav>
      <a href="#features">Features</a>
      <a href="#about">About</a>
      <button class="cta-btn" onclick="sayHello()">Get Started</button>
    </nav>
  </header>

  <main class="hero">
    <div class="hero-badge">Next-Gen AI Web Builder</div>
    <h1>Build Production Websites with Real AI</h1>
    <p>Describe your digital vision and let the local engine generate full-stack responsive web code instantly.</p>
    <div class="actions">
      <button class="primary-btn" onclick="sayHello()">Explore Project</button>
    </div>
  </main>

  <script src="js/app.js"></script>
</body>
</html>""",
    "css/style.css": """* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background-color: #0b0e14;
  color: #f8fafc;
  line-height: 1.6;
}
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 40px;
  background: rgba(13, 17, 23, 0.8);
  border-bottom: 1px solid #21262d;
}
.logo {
  font-weight: 700;
  font-size: 1.25rem;
  color: #60a5fa;
}
nav a {
  color: #94a3b8;
  text-decoration: none;
  margin-right: 24px;
}
nav a:hover {
  color: #ffffff;
}
.cta-btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
}
.hero {
  max-width: 900px;
  margin: 80px auto;
  text-align: center;
  padding: 0 20px;
}
.hero-badge {
  display: inline-block;
  padding: 4px 12px;
  background: rgba(37, 99, 235, 0.15);
  border: 1px solid rgba(59, 130, 246, 0.3);
  color: #60a5fa;
  border-radius: 20px;
  font-size: 0.85rem;
  margin-bottom: 20px;
}
.hero h1 {
  font-size: 3rem;
  font-weight: 800;
  letter-spacing: -0.03em;
  margin-bottom: 20px;
}
.hero p {
  color: #94a3b8;
  font-size: 1.15rem;
  max-width: 650px;
  margin: 0 auto 32px;
}
.primary-btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 12px 28px;
  font-size: 1rem;
  font-weight: 600;
  border-radius: 8px;
  cursor: pointer;
}
.primary-btn:hover {
  background: #3b82f6;
}""",
    "js/app.js": """function sayHello() {
  alert('Welcome to AI Desktop Studio! You can edit code live or generate new features using AI.');
}
console.log('AI Studio Project Loaded Successfully.');""",
    "README.md": """# AI Desktop Studio Project
Generated with AI Desktop Studio Pro (Native Windows Edition).
- **Author:** AI Desktop Studio Core Engine
- **License:** Commercial Use Allowed
"""
}

class WebsiteGenerationWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, prompt: str, current_files: dict = None):
        super().__init__()
        self.prompt = prompt
        self.current_files = current_files

    def run(self):
        try:
            res = AIService.generate_website(self.prompt, self.current_files)
            self.finished.emit(res)
        except Exception as e:
            self.error.emit(str(e))

class WebsiteBuilderView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_files = dict(DEFAULT_STARTER_FILES)
        self.active_file = "index.html"
        self.project_id = None
        self.project_name = "Untitled AI Project"
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header Bar
        header = QHBoxLayout()
        self.title_label = QLabel(f"🌐 {i18n.get('navWebsiteBuilder', 'AI Website Builder')}")
        self.title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        header.addWidget(self.title_label)

        self.project_name_label = QLabel(f"[{self.project_name}]")
        self.project_name_label.setStyleSheet("color: #60a5fa; font-weight: bold; font-size: 13px;")
        header.addWidget(self.project_name_label)
        header.addStretch()

        self.btn_browser = QPushButton(f"🌐 {i18n.get('openInBrowser', 'Browser')}")
        self.btn_browser.setObjectName("secondaryButton")
        self.btn_browser.clicked.connect(self.open_in_browser)
        header.addWidget(self.btn_browser)

        self.btn_save_proj = QPushButton(f"💾 {i18n.get('save', 'Save')}")
        self.btn_save_proj.setObjectName("secondaryButton")
        self.btn_save_proj.clicked.connect(self.save_current_project)
        header.addWidget(self.btn_save_proj)

        self.btn_export = QPushButton(f"📦 {i18n.get('exportZip', 'Export ZIP')}")
        self.btn_export.setObjectName("primaryButton")
        self.btn_export.clicked.connect(self.export_zip)
        header.addWidget(self.btn_export)

        main_layout.addLayout(header)

        # Main Splitter (Left: Code & Files | Right: Live Preview & Chat)
        splitter = QSplitter(Qt.Horizontal)

        # Left Panel: File Tree & Editor
        left_panel = QWidget()
        l_layout = QVBoxLayout(left_panel)
        l_layout.setContentsMargins(0, 0, 0, 0)
        l_layout.setSpacing(8)
        
        file_bar = QHBoxLayout()
        file_header = QLabel("Files Explorer")
        file_header.setStyleSheet("font-weight: bold; color: #94a3b8; font-size: 12px;")
        file_bar.addWidget(file_header)
        file_bar.addStretch()

        self.btn_add_file = QPushButton(f"+ New File")
        self.btn_add_file.setObjectName("secondaryButton")
        self.btn_add_file.setFixedHeight(26)
        self.btn_add_file.clicked.connect(self.add_new_file)
        file_bar.addWidget(self.btn_add_file)

        self.btn_del_file = QPushButton("✕ Delete")
        self.btn_del_file.setObjectName("secondaryButton")
        self.btn_del_file.setFixedHeight(26)
        self.btn_del_file.clicked.connect(self.delete_current_file)
        file_bar.addWidget(self.btn_del_file)

        l_layout.addLayout(file_bar)

        self.file_list = QListWidget()
        self.file_list.setFixedHeight(100)
        self.file_list.currentTextChanged.connect(self.on_file_selected)
        l_layout.addWidget(self.file_list)

        self.editor_label = QLabel(f"Editing: {self.active_file}")
        self.editor_label.setStyleSheet("color: #60a5fa; font-size: 11px; font-weight: bold;")
        l_layout.addWidget(self.editor_label)

        self.editor = QPlainTextEdit()
        mono_font = QFont("Consolas", 10)
        mono_font.setStyleHint(QFont.Monospace)
        self.editor.setFont(mono_font)
        self.editor.textChanged.connect(self.on_code_edited)
        l_layout.addWidget(self.editor)

        splitter.addWidget(left_panel)

        # Right Panel: Live Preview & Prompt Controls
        right_panel = QWidget()
        r_layout = QVBoxLayout(right_panel)
        r_layout.setContentsMargins(0, 0, 0, 0)
        r_layout.setSpacing(8)

        preview_header = QLabel(f"⚡ {i18n.get('preview', 'Live DOM Preview')}")
        preview_header.setStyleSheet("font-weight: bold; color: #94a3b8; font-size: 12px;")
        r_layout.addWidget(preview_header)

        # Preview Container
        self.preview_display = QTextEdit()
        self.preview_display.setReadOnly(True)
        r_layout.addWidget(self.preview_display)

        # Prompt Input & Action Card
        prompt_card = QFrame()
        prompt_card.setObjectName("card")
        p_layout = QVBoxLayout(prompt_card)
        p_layout.setContentsMargins(12, 12, 12, 12)
        p_layout.setSpacing(8)

        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText(i18n.get("promptPlaceholder"))
        self.prompt_input.setFixedHeight(75)
        p_layout.addWidget(self.prompt_input)

        btn_bar = QHBoxLayout()
        self.status_label = QLabel(i18n.get("statusReady"))
        self.status_label.setStyleSheet("color: #34d399; font-size: 11px; font-weight: 500;")
        btn_bar.addWidget(self.status_label)
        btn_bar.addStretch()

        self.btn_generate = QPushButton(f"✨ {i18n.get('generate')}")
        self.btn_generate.setObjectName("primaryButton")
        self.btn_generate.clicked.connect(self.start_generation)
        btn_bar.addWidget(self.btn_generate)

        p_layout.addLayout(btn_bar)
        r_layout.addWidget(prompt_card)

        splitter.addWidget(right_panel)
        splitter.setSizes([500, 580])

        main_layout.addWidget(splitter)
        self.refresh_file_list()
        self.update_preview()

    def refresh_file_list(self):
        self.file_list.clear()
        for fname in self.current_files.keys():
            self.file_list.addItem(fname)
        if self.file_list.count() > 0:
            self.file_list.setCurrentRow(0)

    def on_file_selected(self, filename: str):
        if filename and filename in self.current_files:
            self.active_file = filename
            self.editor_label.setText(f"Editing: {filename}")
            self.editor.blockSignals(True)
            self.editor.setPlainText(self.current_files[filename])
            self.editor.blockSignals(False)

    def on_code_edited(self):
        if self.active_file in self.current_files:
            self.current_files[self.active_file] = self.editor.toPlainText()
            self.update_preview()

    def update_preview(self):
        html_code = self.current_files.get("index.html", "<h1>No index.html</h1>")
        css_code = self.current_files.get("css/style.css", "")
        # Inject CSS safely into HTML for instant rendering in preview display
        if "</head>" in html_code:
            full_doc = html_code.replace("</head>", f"<style>{css_code}</style></head>")
        else:
            full_doc = f"<style>{css_code}</style>\n" + html_code
        self.preview_display.setHtml(full_doc)

    def add_new_file(self):
        filename, ok = QInputDialog.getText(self, "Add New File", "File relative path (e.g. 'about.html' or 'js/utils.js'):")
        if ok and filename.strip():
            fname = filename.strip()
            if fname not in self.current_files:
                self.current_files[fname] = f"/* {fname} */\n"
                self.refresh_file_list()
                self.on_file_selected(fname)

    def delete_current_file(self):
        if self.active_file == "index.html":
            QMessageBox.warning(self, "Warning", "index.html is required and cannot be deleted.")
            return
        if QMessageBox.question(self, "Confirm Delete", f"Delete {self.active_file}?") == QMessageBox.Yes:
            del self.current_files[self.active_file]
            self.active_file = "index.html"
            self.refresh_file_list()

    def start_generation(self):
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Prompt Required", "Please describe what you want the AI to create or update.")
            return

        self.status_label.setText(i18n.get("statusGenerating"))
        self.status_label.setStyleSheet("color: #60a5fa;")
        self.btn_generate.setEnabled(False)

        self.worker = WebsiteGenerationWorker(prompt, self.current_files)
        self.worker.finished.connect(self.on_generation_finished)
        self.worker.error.connect(self.on_generation_error)
        self.worker.start()

    def on_generation_finished(self, result: dict):
        self.btn_generate.setEnabled(True)
        self.status_label.setText(i18n.get("statusSuccess"))
        self.status_label.setStyleSheet("color: #34d399;")
        new_files = result.get("files", {})
        if new_files:
            self.current_files = new_files
            self.refresh_file_list()
            self.on_file_selected("index.html")
            self.update_preview()
            
            # Save into projects database
            prompt_text = self.prompt_input.toPlainText()
            p_id = self.project_id or f"proj_{int(os.times().elapsed * 1000)}"
            self.project_id = p_id
            project_mgr.create_or_update_project(self.project_name, "AI Generated Full-Stack Site", self.current_files, prompt_text, p_id)
            
            # Add to unified history
            db.add_history_entry(f"hist_{p_id}", "website", f"Generated: {self.project_name}", prompt_text, {"file_count": len(self.current_files)})
            QMessageBox.information(self, "Generation Complete", "Website project successfully generated!")

    def on_generation_error(self, err_msg: str):
        self.btn_generate.setEnabled(True)
        self.status_label.setText(i18n.get("statusFailed"))
        self.status_label.setStyleSheet("color: #ef4444;")
        QMessageBox.critical(self, "AI Generation Error", f"Failed: {err_msg}")

    def load_project_data(self, project: dict):
        """Loads a project directly from ProjectsView."""
        self.project_id = project.get("id")
        self.project_name = project.get("name", "Loaded Project")
        self.project_name_label.setText(f"[{self.project_name}]")
        self.current_files = dict(project.get("files", {}))
        if "index.html" not in self.current_files:
            self.current_files["index.html"] = "<!DOCTYPE html><html><body><h1>Loaded Project</h1></body></html>"
        self.prompt_input.setPlainText(project.get("prompt", ""))
        self.refresh_file_list()
        self.on_file_selected("index.html")
        self.update_preview()

    def save_current_project(self):
        name, ok = QInputDialog.getText(self, "Save Project", "Project Name:", text=self.project_name)
        if ok and name.strip():
            self.project_name = name.strip()
            self.project_name_label.setText(f"[{self.project_name}]")
            p_id = self.project_id or f"proj_{int(os.times().elapsed * 1000)}"
            self.project_id = p_id
            project_mgr.create_or_update_project(self.project_name, "Website Project", self.current_files, self.prompt_input.toPlainText(), p_id)
            QMessageBox.information(self, "Project Saved", f"Project '{self.project_name}' saved to SQLite database.")

    def open_in_browser(self):
        temp_dir = tempfile.mkdtemp(prefix="ai_studio_site_")
        for rel_path, content in self.current_files.items():
            full_path = os.path.join(temp_dir, rel_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
        index_file = os.path.join(temp_dir, "index.html")
        webbrowser.open(f"file://{os.path.abspath(index_file)}")

    def export_zip(self):
        dest, _ = QFileDialog.getSaveFileName(self, "Export Project ZIP", f"{self.project_name.replace(' ', '_')}.zip", "ZIP Archive (*.zip)")
        if dest:
            project_mgr.export_project_to_zip(self.current_files, dest)
            QMessageBox.information(self, "Export Complete", f"Successfully exported project bundle to:\n{dest}")
