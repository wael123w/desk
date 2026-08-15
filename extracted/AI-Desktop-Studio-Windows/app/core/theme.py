"""
AI Desktop Studio — PySide6 Modern Windows Theme Engine
Provides Dark, Light, and System Stylesheets matching Windows 11 Fluent Design.
"""

DARK_THEME_QSS = """
QMainWindow, QWidget {
    background-color: #0b0e14;
    color: #e2e8f0;
    font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    font-size: 13px;
}

/* Windows Sidebar */
#sidebar {
    background-color: #0d1117;
    border-right: 1px solid #21262d;
}

#sidebar QPushButton {
    background-color: transparent;
    color: #94a3b8;
    text-align: left;
    padding: 10px 14px;
    border-radius: 8px;
    font-weight: 500;
    border: 1px solid transparent;
}

#sidebar QPushButton:hover {
    background-color: #161b22;
    color: #ffffff;
}

#sidebar QPushButton:checked {
    background-color: rgba(37, 99, 235, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.3);
    font-weight: 600;
}

/* Inputs & Text Editors */
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox {
    background-color: #0d1117;
    color: #f8fafc;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 8px 12px;
    selection-background-color: #2563eb;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border: 1px solid #3b82f6;
    background-color: #161b22;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #161b22;
    color: #f8fafc;
    border: 1px solid #30363d;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
    border-radius: 6px;
    padding: 4px;
}

/* Primary Action Buttons */
QPushButton#primaryButton {
    background-color: #2563eb;
    color: #ffffff;
    font-weight: 600;
    padding: 9px 18px;
    border-radius: 8px;
    border: 1px solid #3b82f6;
}

QPushButton#primaryButton:hover {
    background-color: #3b82f6;
}

QPushButton#primaryButton:pressed {
    background-color: #1d4ed8;
}

QPushButton#primaryButton:disabled {
    background-color: #1e293b;
    color: #64748b;
    border-color: #334155;
}

/* Secondary & Danger Buttons */
QPushButton#secondaryButton {
    background-color: #21262d;
    color: #e2e8f0;
    font-weight: 500;
    padding: 8px 14px;
    border-radius: 8px;
    border: 1px solid #30363d;
}

QPushButton#secondaryButton:hover {
    background-color: #30363d;
    color: #ffffff;
}

QPushButton#dangerButton {
    background-color: #991b1b;
    color: #ffffff;
    font-weight: 600;
    padding: 8px 14px;
    border-radius: 8px;
    border: 1px solid #dc2626;
}

QPushButton#dangerButton:hover {
    background-color: #dc2626;
}

/* Cards & Frames */
QFrame#card {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
}

QGroupBox {
    border: 1px solid #30363d;
    border-radius: 10px;
    margin-top: 12px;
    padding-top: 18px;
    font-weight: bold;
    color: #93c5fd;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #30363d;
    border-radius: 8px;
    background-color: #161b22;
    padding: 12px;
}

QTabBar::tab {
    background-color: #0d1117;
    color: #94a3b8;
    border: 1px solid #30363d;
    border-bottom: none;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background-color: #161b22;
    color: #60a5fa;
    font-weight: bold;
    border-bottom: 2px solid #3b82f6;
}

/* Lists and Tables */
QListWidget {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 6px;
}

QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #21262d;
    border-radius: 6px;
    color: #e2e8f0;
}

QListWidget::item:hover {
    background-color: #161b22;
}

QListWidget::item:selected {
    background-color: #2563eb;
    color: #ffffff;
}

/* Scrollbars */
QScrollBar:vertical {
    border: none;
    background: #0d1117;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #30363d;
    min-height: 20px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: #484f58;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""

LIGHT_THEME_QSS = """
QMainWindow, QWidget {
    background-color: #f8fafc;
    color: #0f172a;
    font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    font-size: 13px;
}

#sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e2e8f0;
}

#sidebar QPushButton {
    background-color: transparent;
    color: #64748b;
    text-align: left;
    padding: 10px 14px;
    border-radius: 8px;
    font-weight: 500;
    border: 1px solid transparent;
}

#sidebar QPushButton:hover {
    background-color: #f1f5f9;
    color: #0f172a;
}

#sidebar QPushButton:checked {
    background-color: #eff6ff;
    color: #2563eb;
    border: 1px solid #bfdbfe;
    font-weight: 600;
}

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 12px;
    selection-background-color: #2563eb;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border: 1px solid #2563eb;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}

QPushButton#primaryButton {
    background-color: #2563eb;
    color: #ffffff;
    font-weight: 600;
    padding: 9px 18px;
    border-radius: 8px;
    border: none;
}

QPushButton#primaryButton:hover {
    background-color: #1d4ed8;
}

QPushButton#secondaryButton {
    background-color: #ffffff;
    color: #334155;
    font-weight: 500;
    padding: 8px 14px;
    border-radius: 8px;
    border: 1px solid #cbd5e1;
}

QPushButton#secondaryButton:hover {
    background-color: #f1f5f9;
    color: #0f172a;
}

QPushButton#dangerButton {
    background-color: #ef4444;
    color: #ffffff;
    font-weight: 600;
    padding: 8px 14px;
    border-radius: 8px;
    border: none;
}

QFrame#card {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

QGroupBox {
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    margin-top: 12px;
    padding-top: 18px;
    font-weight: bold;
    color: #1d4ed8;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}

QTabWidget::pane {
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    background-color: #ffffff;
    padding: 12px;
}

QTabBar::tab {
    background-color: #f1f5f9;
    color: #64748b;
    border: 1px solid #e2e8f0;
    border-bottom: none;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background-color: #ffffff;
    color: #2563eb;
    font-weight: bold;
    border-bottom: 2px solid #2563eb;
}

QListWidget {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 6px;
}

QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #f1f5f9;
    border-radius: 6px;
    color: #0f172a;
}

QListWidget::item:hover {
    background-color: #f8fafc;
}

QListWidget::item:selected {
    background-color: #2563eb;
    color: #ffffff;
}

QScrollBar:vertical {
    border: none;
    background: #f1f5f9;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #cbd5e1;
    min-height: 20px;
    border-radius: 4px;
}
"""

def get_theme_stylesheet(theme_name: str = "dark") -> str:
    if str(theme_name).lower() == "light":
        return LIGHT_THEME_QSS
    elif str(theme_name).lower() == "system":
        return DARK_THEME_QSS  # Defaults to Fluent Dark
    return DARK_THEME_QSS
