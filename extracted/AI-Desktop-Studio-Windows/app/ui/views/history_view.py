"""
AI Desktop Studio — Unified Generation History View
Tracks all website, image, and video generation operations in SQLite with filtering, searching, and reuse.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QMessageBox, QComboBox, QLineEdit, QApplication
)
from PySide6.QtCore import Qt, Signal
from ...core.database import db
from ...core.i18n import i18n

class HistoryView(QWidget):
    prompt_reused = Signal(str, str) # (tool_type, prompt)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header
        header = QHBoxLayout()
        title = QLabel(f"📜 {i18n.get('navHistory', 'Unified Generation History')}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        header.addWidget(title)
        header.addStretch()

        self.btn_refresh = QPushButton(f"🔄 {i18n.get('refresh', 'Refresh')}")
        self.btn_refresh.setObjectName("secondaryButton")
        self.btn_refresh.clicked.connect(self.load_history)
        header.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton(f"🗑 {i18n.get('clear', 'Clear All')}")
        self.btn_clear.setObjectName("dangerButton")
        self.btn_clear.clicked.connect(self.clear_history)
        header.addWidget(self.btn_clear)

        layout.addLayout(header)

        # Filter & Search Controls
        filter_bar = QHBoxLayout()

        self.combo_filter = QComboBox()
        self.combo_filter.addItem(i18n.get("filterAll", "All Categories"), "all")
        self.combo_filter.addItem(f"🌐 {i18n.get('filterWebsite', 'Website')}", "website")
        self.combo_filter.addItem(f"🖼 {i18n.get('filterImage', 'Image')}", "image")
        self.combo_filter.addItem(f"🎬 {i18n.get('filterVideo', 'Video')}", "video")
        self.combo_filter.currentIndexChanged.connect(self.load_history)
        filter_bar.addWidget(self.combo_filter)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(i18n.get("search", "Search history records..."))
        self.search_input.textChanged.connect(self.load_history)
        filter_bar.addWidget(self.search_input, 1)

        layout.addLayout(filter_bar)

        # History List Widget
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget, 1)

        # Action Buttons Row
        actions = QHBoxLayout()

        self.btn_copy = QPushButton(f"📋 {i18n.get('copyPrompt', 'Copy Prompt')}")
        self.btn_copy.setObjectName("secondaryButton")
        self.btn_copy.clicked.connect(self.copy_prompt)
        actions.addWidget(self.btn_copy)

        self.btn_reuse = QPushButton(f"✨ {i18n.get('reusePrompt', 'Reuse in Workspace')}")
        self.btn_reuse.setObjectName("primaryButton")
        self.btn_reuse.clicked.connect(self.reuse_selected)
        actions.addWidget(self.btn_reuse)

        self.btn_delete_item = QPushButton(f"✕ {i18n.get('delete', 'Delete Item')}")
        self.btn_delete_item.setObjectName("secondaryButton")
        self.btn_delete_item.clicked.connect(self.delete_item)
        actions.addWidget(self.btn_delete_item)

        actions.addStretch()
        layout.addLayout(actions)

        self.load_history()

    def load_history(self):
        tool = self.combo_filter.currentData()
        search = self.search_input.text().strip()
        self.list_widget.clear()

        items = db.get_all_history(tool_filter=tool, search_query=search)
        for it in items:
            icon_str = "🌐" if it["tool"] == "website" else ("🖼" if it["tool"] == "image" else "🎬")
            created_str = it["createdAt"][:19].replace("T", " ")
            text = f"{icon_str} [{it['tool'].upper()}] {it['title']}  |  {created_str}\nPrompt: {it['prompt']}"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, it)
            self.list_widget.addItem(item)

    def copy_prompt(self):
        item = self.list_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "Selection", "Please select a history record.")
            return
        it_data = item.data(Qt.UserRole)
        prompt = it_data.get("prompt", "")
        QApplication.clipboard().setText(prompt)
        QMessageBox.information(self, "Copied", "Prompt copied to clipboard.")

    def reuse_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "Selection", "Please select a history record.")
            return
        it_data = item.data(Qt.UserRole)
        self.prompt_reused.emit(it_data.get("tool", "website"), it_data.get("prompt", ""))

    def delete_item(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        it_data = item.data(Qt.UserRole)
        db.delete_history_item(it_data["id"])
        self.load_history()

    def clear_history(self):
        if QMessageBox.question(self, "Clear History", "Are you sure you want to clear all history records from SQLite database?") == QMessageBox.Yes:
            db.clear_history()
            self.load_history()
