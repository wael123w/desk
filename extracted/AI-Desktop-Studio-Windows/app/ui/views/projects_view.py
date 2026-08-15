"""
AI Desktop Studio — Projects Workspace View
Lists, opens, manages, duplicates, renames, and exports saved projects from SQLite database.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QMessageBox, QFrame, QFileDialog, QInputDialog, QLineEdit
)
from PySide6.QtCore import Qt, Signal
from ...services.project_manager import project_mgr
from ...core.i18n import i18n

class ProjectsView(QWidget):
    project_opened = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header
        header = QHBoxLayout()
        title = QLabel(f"📁 {i18n.get('navProjects', 'Projects Workspace')}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        header.addWidget(title)
        header.addStretch()

        self.btn_refresh = QPushButton(f"🔄 {i18n.get('refresh', 'Refresh')}")
        self.btn_refresh.setObjectName("secondaryButton")
        self.btn_refresh.clicked.connect(self.load_projects)
        header.addWidget(self.btn_refresh)

        layout.addLayout(header)

        # Search Bar
        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(i18n.get("search", "Search projects by name or description..."))
        self.search_input.textChanged.connect(self.filter_projects)
        search_row.addWidget(self.search_input)
        layout.addLayout(search_row)

        # Projects List
        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self.open_selected)
        layout.addWidget(self.list_widget, 1)

        # Action Buttons Row
        actions = QHBoxLayout()

        self.btn_open = QPushButton(f"⚡ {i18n.get('openProject', 'Open in Builder')}")
        self.btn_open.setObjectName("primaryButton")
        self.btn_open.clicked.connect(self.open_selected)
        actions.addWidget(self.btn_open)

        self.btn_duplicate = QPushButton(f"📋 {i18n.get('duplicateProject', 'Duplicate')}")
        self.btn_duplicate.setObjectName("secondaryButton")
        self.btn_duplicate.clicked.connect(self.duplicate_selected)
        actions.addWidget(self.btn_duplicate)

        self.btn_rename = QPushButton(f"✏️ {i18n.get('renameProject', 'Rename')}")
        self.btn_rename.setObjectName("secondaryButton")
        self.btn_rename.clicked.connect(self.rename_selected)
        actions.addWidget(self.btn_rename)

        self.btn_export = QPushButton(f"📦 {i18n.get('exportZip', 'Export ZIP')}")
        self.btn_export.setObjectName("secondaryButton")
        self.btn_export.clicked.connect(self.export_selected)
        actions.addWidget(self.btn_export)

        self.btn_delete = QPushButton(f"🗑 {i18n.get('delete', 'Delete')}")
        self.btn_delete.setObjectName("dangerButton")
        self.btn_delete.clicked.connect(self.delete_selected)
        actions.addWidget(self.btn_delete)

        actions.addStretch()
        layout.addLayout(actions)

        self.all_projects = []
        self.load_projects()

    def load_projects(self):
        self.all_projects = project_mgr.get_all_projects()
        self.filter_projects()

    def filter_projects(self):
        query = self.search_input.text().strip().lower()
        self.list_widget.clear()
        
        for p in self.all_projects:
            name = p.get("name", "")
            desc = p.get("description", "")
            if query and query not in name.lower() and query not in desc.lower():
                continue
            
            file_count = len(p.get("files", {}))
            updated = p.get("updatedAt", "")[:16].replace("T", " ")
            text = f"📁 {name} ({file_count} files)\nDescription: {desc}  |  Last Modified: {updated}"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, p)
            self.list_widget.addItem(item)

    def open_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "Selection Required", "Please select a project from the list.")
            return
        p_data = item.data(Qt.UserRole)
        self.project_opened.emit(p_data)

    def duplicate_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        p_data = item.data(Qt.UserRole)
        new_name = f"{p_data['name']} (Copy)"
        project_mgr.create_or_update_project(new_name, p_data.get("description", ""), p_data.get("files", {}), p_data.get("prompt", ""))
        self.load_projects()
        QMessageBox.information(self, "Duplicated", f"Created duplicate project: '{new_name}'")

    def rename_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        p_data = item.data(Qt.UserRole)
        new_name, ok = QInputDialog.getText(self, "Rename Project", "Enter new project name:", text=p_data["name"])
        if ok and new_name.strip():
            project_mgr.create_or_update_project(new_name.strip(), p_data.get("description", ""), p_data.get("files", {}), p_data.get("prompt", ""), p_data["id"])
            self.load_projects()

    def export_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "Selection Required", "Please select a project to export.")
            return
        p_data = item.data(Qt.UserRole)
        dest, _ = QFileDialog.getSaveFileName(self, "Export Project ZIP", f"{p_data['name'].replace(' ', '_')}.zip", "ZIP (*.zip)")
        if dest:
            project_mgr.export_project_to_zip(p_data["files"], dest)
            QMessageBox.information(self, "Export Complete", f"Project exported successfully to:\n{dest}")

    def delete_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        p_data = item.data(Qt.UserRole)
        if QMessageBox.question(self, "Confirm Delete", f"Are you sure you want to delete '{p_data['name']}'?") == QMessageBox.Yes:
            project_mgr.delete_project(p_data["id"])
            self.load_projects()
