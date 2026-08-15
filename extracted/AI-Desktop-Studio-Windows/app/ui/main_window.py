"""
AI Desktop Studio — Main PySide6 Window
Root GUI host for Windows Desktop application with seamless cross-module signal orchestration.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QStatusBar, QLabel, QApplication
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from .components.sidebar import SidebarNavigation
from .views.website_builder_view import WebsiteBuilderView
from .views.image_generator_view import ImageGeneratorView
from .views.video_generator_view import VideoGeneratorView
from .views.projects_view import ProjectsView
from .views.history_view import HistoryView
from .views.settings_view import SettingsView
from .views.legal_view import LegalView
from ..core.config import APP_NAME, APP_VERSION, ASSETS_DIR
from ..core.theme import get_theme_stylesheet
from ..core.database import db
from ..core.i18n import i18n

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — {APP_VERSION}")
        self.resize(1280, 820)
        self.setMinimumSize(1024, 680)

        # Set Window Icon
        icon_path = ASSETS_DIR / "icon.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # Initialize Language & Direction
        current_lang = db.get_setting("language", "en")
        i18n.set_language(current_lang)
        self.apply_layout_direction()

        # Apply Theme
        current_theme = db.get_setting("theme", "dark")
        self.setStyleSheet(get_theme_stylesheet(current_theme))

        self.init_ui()

    def apply_layout_direction(self):
        if i18n.is_rtl():
            self.setLayoutDirection(Qt.RightToLeft)
            QApplication.setLayoutDirection(Qt.RightToLeft)
        else:
            self.setLayoutDirection(Qt.LeftToRight)
            QApplication.setLayoutDirection(Qt.LeftToRight)

    def init_ui(self):
        # Central widget and horizontal layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Sidebar Navigation
        self.sidebar = SidebarNavigation(self)
        self.sidebar.nav_changed.connect(self.on_navigation)
        main_layout.addWidget(self.sidebar)

        # 2. View Stack
        self.stack = QStackedWidget(self)
        
        self.view_website = WebsiteBuilderView(self)
        self.view_image = ImageGeneratorView(self)
        self.view_video = VideoGeneratorView(self)
        
        self.view_projects = ProjectsView(self)
        self.view_projects.project_opened.connect(self.on_project_opened)
        
        self.view_history = HistoryView(self)
        self.view_history.prompt_reused.connect(self.on_prompt_reused)
        
        self.view_settings = SettingsView(self)
        self.view_settings.settings_changed.connect(self.reload_styles)
        self.view_settings.language_changed.connect(self.on_language_changed)
        
        self.view_legal = LegalView(self)

        self.stack.addWidget(self.view_website)    # Index 0
        self.stack.addWidget(self.view_image)      # Index 1
        self.stack.addWidget(self.view_video)      # Index 2
        self.stack.addWidget(self.view_projects)   # Index 3
        self.stack.addWidget(self.view_history)    # Index 4
        self.stack.addWidget(self.view_settings)   # Index 5
        self.stack.addWidget(self.view_legal)      # Index 6

        main_layout.addWidget(self.stack, 1)

        # Status Bar
        status_bar = QStatusBar(self)
        status_bar.setStyleSheet("background-color: #0d1117; color: #94a3b8; font-size: 11px; border-top: 1px solid #21262d; padding: 4px 12px;")
        self.setStatusBar(status_bar)
        
        self.status_msg = QLabel("● Ready | SQLite Encrypted Storage | Multi-Provider AI Engine Connected")
        self.status_msg.setStyleSheet("color: #34d399; font-weight: 500;")
        status_bar.addWidget(self.status_msg)

    def on_navigation(self, route_id: str):
        routes = {
            "website_builder": 0,
            "image_generator": 1,
            "video_generator": 2,
            "projects": 3,
            "history": 4,
            "settings": 5,
            "legal": 6,
        }
        idx = routes.get(route_id, 0)
        self.stack.setCurrentIndex(idx)
        
        # Refresh dynamic views when navigating
        if idx == 3:
            self.view_projects.load_projects()
        elif idx == 4:
            self.view_history.load_history()

    def on_project_opened(self, project_data: dict):
        """Switches to Website Builder and loads the selected project."""
        self.view_website.load_project_data(project_data)
        self.sidebar.set_active_route("website_builder")
        self.stack.setCurrentIndex(0)

    def on_prompt_reused(self, tool_type: str, prompt: str):
        """Transfers history prompt to corresponding workspace view."""
        if tool_type == "website":
            self.view_website.prompt_input.setPlainText(prompt)
            self.sidebar.set_active_route("website_builder")
            self.stack.setCurrentIndex(0)
        elif tool_type == "image":
            self.view_image.prompt_input.setPlainText(prompt)
            self.sidebar.set_active_route("image_generator")
            self.stack.setCurrentIndex(1)
        elif tool_type == "video":
            self.view_video.prompt_input.setPlainText(prompt)
            self.sidebar.set_active_route("video_generator")
            self.stack.setCurrentIndex(2)

    def on_language_changed(self, lang_code: str):
        self.apply_layout_direction()
        self.setWindowTitle(f"{i18n.get('appTitle')} — {APP_VERSION}")
        self.sidebar.refresh_labels()

    def reload_styles(self):
        theme = db.get_setting("theme", "dark")
        self.setStyleSheet(get_theme_stylesheet(theme))
