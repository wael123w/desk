"""
AI Desktop Studio — PySide6 Windows Sidebar Navigation Component
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QFrame, QButtonGroup
from PySide6.QtCore import Signal, Qt
from ...core.i18n import i18n

class SidebarNavigation(QWidget):
    nav_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(250)
        self.buttons = {}
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(14, 18, 14, 18)
        self.main_layout.setSpacing(6)

        # Brand Title Header
        self.brand_label = QLabel(i18n.get("appTitle", "AI Desktop Studio"))
        self.brand_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #ffffff; padding: 4px 6px;")
        self.main_layout.addWidget(self.brand_label)

        self.sub_label = QLabel(i18n.get("appSubtitle", "Windows Commercial Pro"))
        self.sub_label.setStyleSheet("font-size: 11px; color: #60a5fa; padding-left: 6px; margin-bottom: 14px;")
        self.main_layout.addWidget(self.sub_label)

        # Button group for mutual exclusivity
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        self.build_navigation_buttons()

        self.main_layout.addStretch()

        # Status Footer in Sidebar
        footer_card = QFrame()
        footer_card.setObjectName("card")
        f_layout = QVBoxLayout(footer_card)
        f_layout.setContentsMargins(10, 10, 10, 10)
        
        status_lbl = QLabel("● Windows x64 Native\n  Zero Telemetry Engine")
        status_lbl.setStyleSheet("color: #34d399; font-size: 11px; font-weight: bold; line-height: 1.4;")
        f_layout.addWidget(status_lbl)
        
        self.main_layout.addWidget(footer_card)

    def get_nav_definitions(self):
        return [
            ("website_builder", f"🌐  {i18n.get('navWebsiteBuilder', 'AI Website Builder')}"),
            ("image_generator", f"🖼  {i18n.get('navImageGenerator', 'AI Image Generator')}"),
            ("video_generator", f"🎬  {i18n.get('navVideoGenerator', 'AI Video Generator')}"),
            ("projects", f"📁  {i18n.get('navProjects', 'Projects Workspace')}"),
            ("history", f"📜  {i18n.get('navHistory', 'Unified History')}"),
            ("settings", f"⚙️  {i18n.get('navSettings', 'Settings & Providers')}"),
            ("legal", f"⚖️  {i18n.get('navLegal', 'License & About')}"),
        ]

    def build_navigation_buttons(self):
        self.buttons.clear()
        nav_items = self.get_nav_definitions()

        for idx, (route_id, label_text) in enumerate(nav_items):
            btn = QPushButton(label_text)
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            self.button_group.addButton(btn, idx)
            btn.clicked.connect(lambda checked, r=route_id: self.nav_changed.emit(r))
            self.main_layout.addWidget(btn)
            self.buttons[route_id] = btn
            if idx == 0:
                btn.setChecked(True)

    def set_active_route(self, route_id: str):
        if route_id in self.buttons:
            self.buttons[route_id].setChecked(True)

    def refresh_labels(self):
        self.brand_label.setText(i18n.get("appTitle"))
        self.sub_label.setText(i18n.get("appSubtitle"))
        nav_items = self.get_nav_definitions()
        for route_id, label_text in nav_items:
            if route_id in self.buttons:
                self.buttons[route_id].setText(label_text)
