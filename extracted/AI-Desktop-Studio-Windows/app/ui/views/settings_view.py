"""
AI Desktop Studio — Settings & AI Providers Configuration View
Allows secure key configuration, dynamic model selection, connection testing, language selection, and theme switching.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QMessageBox, QFrame, QGroupBox, QScrollArea
)
from PySide6.QtCore import Signal, Qt
from ...core.database import db
from ...core.i18n import i18n
from ...services.ai_service import AIService
from ...core.config import DEFAULT_GEMINI_MODEL

PROVIDER_MODELS = {
    "gemini": ["gemini-3.7-flash", "gemini-2.5-pro", "gemini-2.5-flash", "gemini-1.5-pro"],
    "openai": ["gpt-4o", "gpt-4o-mini", "o3-mini", "gpt-4-turbo"],
    "anthropic": ["claude-3-7-sonnet-20250219", "claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022"],
    "groq": ["llama-3.3-70b-versatile", "deepseek-r1-distill-llama-70b", "mixtral-8x7b-32768"],
    "openrouter": ["anthropic/claude-3.7-sonnet", "openai/gpt-4o", "meta-llama/llama-3.3-70b-instruct", "deepseek/deepseek-r1"],
    "custom": ["local-model", "qwen2.5-coder:7b", "llama3:latest", "mistral:latest"]
}

class SettingsView(QWidget):
    settings_changed = Signal()
    language_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        # Header
        title = QLabel(i18n.get("navSettings", "Settings & AI Providers"))
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        layout.addWidget(title)

        # 1. AI Providers Management Card
        provider_group = QGroupBox(f"  {i18n.get('providerTitle', 'AI Providers Management')}")
        p_layout = QVBoxLayout(provider_group)
        p_layout.setSpacing(12)
        p_layout.setContentsMargins(16, 20, 16, 16)

        # Provider Selector
        p_sel_row = QHBoxLayout()
        p_sel_row.addWidget(QLabel(f"{i18n.get('providerLabel')}:"))
        self.combo_provider = QComboBox()
        self.combo_provider.addItem("Google Gemini & Imagen (Recommended)", "gemini")
        self.combo_provider.addItem("OpenAI (GPT-4o, DALL-E 3)", "openai")
        self.combo_provider.addItem("Anthropic Claude (Claude 3.7 Sonnet)", "anthropic")
        self.combo_provider.addItem("Groq (Ultra-Fast Inference)", "groq")
        self.combo_provider.addItem("OpenRouter (Universal Aggregator)", "openrouter")
        self.combo_provider.addItem("Custom / Local LLM (Ollama / vLLM / LM Studio)", "custom")
        self.combo_provider.currentIndexChanged.connect(self.on_provider_type_changed)
        p_sel_row.addWidget(self.combo_provider, 1)
        p_layout.addLayout(p_sel_row)

        # Model Selector / Input
        model_row = QHBoxLayout()
        model_row.addWidget(QLabel(f"{i18n.get('modelLabel')}:"))
        self.combo_model = QComboBox()
        self.combo_model.setEditable(True)
        model_row.addWidget(self.combo_model, 1)
        p_layout.addLayout(model_row)

        # Base URL (for custom/proxies)
        self.url_label = QLabel(f"{i18n.get('customUrlLabel')}:")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://api.openai.com/v1 or http://localhost:11434/v1")
        p_layout.addWidget(self.url_label)
        p_layout.addWidget(self.url_input)

        # API Key Input
        p_layout.addWidget(QLabel(f"{i18n.get('apiKeyLabel')}:"))
        self.key_input = QLineEdit()
        self.key_input.setEchoMode(QLineEdit.Password)
        self.key_input.setPlaceholderText("Enter provider secret API Key...")
        p_layout.addWidget(self.key_input)

        # Action Buttons Row
        act_row = QHBoxLayout()
        self.btn_test = QPushButton(f"⚡ {i18n.get('testConnection')}")
        self.btn_test.setObjectName("secondaryButton")
        self.btn_test.clicked.connect(self.test_connection)
        act_row.addWidget(self.btn_test)

        self.btn_save_key = QPushButton(f"💾 {i18n.get('saveSettings')}")
        self.btn_save_key.setObjectName("primaryButton")
        self.btn_save_key.clicked.connect(self.save_provider_settings)
        act_row.addWidget(self.btn_save_key)
        act_row.addStretch()

        p_layout.addLayout(act_row)

        self.test_status_label = QLabel("")
        self.test_status_label.setStyleSheet("font-size: 11px; padding-top: 4px;")
        p_layout.addWidget(self.test_status_label)

        layout.addWidget(provider_group)

        # 2. General Preferences (Theme & Language)
        pref_group = QGroupBox("  Appearance & Localization")
        pref_layout = QVBoxLayout(pref_group)
        pref_layout.setSpacing(14)
        pref_layout.setContentsMargins(16, 20, 16, 16)

        # Language Selection
        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel(f"{i18n.get('language')}:"))
        self.combo_lang = QComboBox()
        self.combo_lang.addItem("English (LTR)", "en")
        self.combo_lang.addItem("العربية (RTL)", "ar")
        current_lang = db.get_setting("language", "en")
        self.combo_lang.setCurrentIndex(1 if current_lang == "ar" else 0)
        lang_row.addWidget(self.combo_lang, 1)
        pref_layout.addLayout(lang_row)

        # Theme Selection
        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel(f"{i18n.get('theme')}:"))
        self.combo_theme = QComboBox()
        self.combo_theme.addItem(i18n.get("themeDark", "Dark (Windows 11 Fluent)"), "dark")
        self.combo_theme.addItem(i18n.get("themeLight", "Light"), "light")
        self.combo_theme.addItem(i18n.get("themeSystem", "System Default"), "system")
        current_theme = db.get_setting("theme", "dark")
        theme_idx = 1 if current_theme == "light" else (2 if current_theme == "system" else 0)
        self.combo_theme.setCurrentIndex(theme_idx)
        theme_row.addWidget(self.combo_theme, 1)
        pref_layout.addLayout(theme_row)

        save_pref_btn = QPushButton(f"✓ {i18n.get('saveSettings')}")
        save_pref_btn.setObjectName("secondaryButton")
        save_pref_btn.clicked.connect(self.save_preferences)
        pref_layout.addWidget(save_pref_btn)

        layout.addWidget(pref_group)
        layout.addStretch()

        scroll.setWidget(container)
        main_box = QVBoxLayout(self)
        main_box.setContentsMargins(0, 0, 0, 0)
        main_box.addWidget(scroll)

        self.load_active_provider()

    def on_provider_type_changed(self):
        p_type = self.combo_provider.currentData()
        self.combo_model.clear()
        models = PROVIDER_MODELS.get(p_type, ["default"])
        self.combo_model.addItems(models)
        
        # Load existing provider details from db if saved
        prov = db.get_provider(p_type)
        if prov:
            self.key_input.setText(prov.get("api_key", ""))
            self.url_input.setText(prov.get("base_url", ""))
            if prov.get("model"):
                self.combo_model.setCurrentText(prov["model"])
        else:
            self.key_input.clear()
            self.url_input.clear()

        # Toggle URL input visibility for custom
        is_custom = p_type in ["custom", "openrouter", "groq"]
        self.url_label.setVisible(is_custom)
        self.url_input.setVisible(is_custom)

    def load_active_provider(self):
        prov = db.get_active_provider()
        if prov:
            idx = self.combo_provider.findData(prov.get("provider_type", "gemini"))
            if idx >= 0:
                self.combo_provider.setCurrentIndex(idx)
            self.key_input.setText(prov.get("api_key", ""))
            self.url_input.setText(prov.get("base_url", ""))
            if prov.get("model"):
                self.combo_model.setCurrentText(prov["model"])
        else:
            self.on_provider_type_changed()

    def test_connection(self):
        p_type = self.combo_provider.currentData()
        key = self.key_input.text().strip()
        url = self.url_input.text().strip()
        model = self.combo_model.currentText().strip()

        if not key:
            QMessageBox.warning(self, "API Key Required", "Please enter an API Key to test.")
            return

        self.test_status_label.setText("Testing connection...")
        self.test_status_label.setStyleSheet("color: #60a5fa;")

        try:
            res = AIService.test_connection(p_type, key, p_type, url, model)
            self.test_status_label.setText(f"✓ {res.get('message', 'Connection OK')}")
            self.test_status_label.setStyleSheet("color: #34d399;")
            QMessageBox.information(self, "Success", res.get("message", "Connection successful!"))
        except Exception as e:
            self.test_status_label.setText(f"✕ Error: {str(e)}")
            self.test_status_label.setStyleSheet("color: #ef4444;")
            QMessageBox.critical(self, "Connection Failed", str(e))

    def save_provider_settings(self):
        p_type = self.combo_provider.currentData()
        name = self.combo_provider.currentText()
        key = self.key_input.text().strip()
        url = self.url_input.text().strip()
        model = self.combo_model.currentText().strip()

        db.save_provider(p_type, name, p_type, key, model, url, is_active=True)
        db.set_active_provider(p_type)
        QMessageBox.information(self, "Saved", f"Active AI Provider updated to {name}.\nAPI Key has been encrypted and stored safely.")
        self.settings_changed.emit()

    def save_preferences(self):
        lang = self.combo_lang.currentData()
        theme = self.combo_theme.currentData()
        db.set_setting("language", lang)
        db.set_setting("theme", theme)
        i18n.set_language(lang)
        self.language_changed.emit(lang)
        self.settings_changed.emit()
        QMessageBox.information(self, "Saved", "Appearance and language preferences saved.")
