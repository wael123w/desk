"""
AI Desktop Studio — Internationalization & RTL Engine
Supports fluent switching between English (LTR) and Arabic (RTL) with complete dictionary coverage.
"""

from typing import Dict

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "appTitle": "AI Desktop Studio Pro",
        "appSubtitle": "Windows Desktop AI Suite",
        "navDashboard": "Dashboard",
        "navWebsiteBuilder": "AI Website Builder",
        "navImageGenerator": "AI Image Generator",
        "navVideoGenerator": "AI Video Generator",
        "navProjects": "Projects Workspace",
        "navHistory": "Unified History",
        "navSettings": "Settings & AI Providers",
        "navAbout": "About Studio",
        "navLegal": "License & Commercial",
        "generate": "Generate with AI",
        "exportZip": "Export ZIP Bundle",
        "preview": "Live Preview",
        "codeEditor": "Code Editor",
        "terminal": "Console Logs",
        "save": "Save Changes",
        "delete": "Delete",
        "cancel": "Cancel",
        "confirm": "Confirm",
        "refresh": "Refresh",
        "search": "Search...",
        "clear": "Clear All",
        "aspectRatio": "Aspect Ratio",
        "stylePreset": "Style Preset",
        "promptPlaceholder": "Describe your website, web application, image, or video in natural language...",
        "statusReady": "● AI Engine Ready",
        "statusGenerating": "⏳ Generating content with AI Engine...",
        "statusSuccess": "✓ Generation completed successfully",
        "statusFailed": "✕ Generation failed",
        "language": "Interface Language",
        "theme": "Application Theme",
        "themeDark": "Dark (Windows 11 Fluent)",
        "themeLight": "Light (Clean Modern)",
        "themeSystem": "System Default",
        "providerTitle": "AI Providers & API Keys Management",
        "providerLabel": "Select Active AI Provider",
        "apiKeyLabel": "Provider API Key (Encrypted with PBKDF2/Fernet Vault)",
        "modelLabel": "Active Model ID",
        "customUrlLabel": "Custom Base URL (Optional for Local/Proxy)",
        "testConnection": "Test Connection",
        "saveSettings": "Save & Apply Settings",
        "openInBrowser": "Open in External Browser",
        "newFile": "+ New File",
        "deleteFile": "Delete File",
        "openProject": "Open in Builder",
        "duplicateProject": "Duplicate",
        "renameProject": "Rename",
        "filterAll": "All Categories",
        "filterWebsite": "Website Builder",
        "filterImage": "Image Generator",
        "filterVideo": "Video Generator",
        "saveImagePng": "Save Image (.PNG)",
        "copyPrompt": "Copy Prompt",
        "reusePrompt": "Reuse in Workspace",
    },
    "ar": {
        "appTitle": "استوديو سطح المكتب للذكاء الاصطناعي",
        "appSubtitle": "منظومة ويندوز الاحترافية للذكاء الاصطناعي",
        "navDashboard": "لوحة التحكم",
        "navWebsiteBuilder": "منشئ المواقع بالذكاء الاصطناعي",
        "navImageGenerator": "مولد الصور الذكي",
        "navVideoGenerator": "مولد الفيديو الذكي",
        "navProjects": "إدارة المشاريع",
        "navHistory": "السجل الموحد",
        "navSettings": "الإعدادات ومزودو AI",
        "navAbout": "حول الاستوديو",
        "navLegal": "التراخيص والاستخدام التجاري",
        "generate": "توليد بالذكاء الاصطناعي",
        "exportZip": "تصدير حزمة ZIP",
        "preview": "معاينة حية ومباشرة",
        "codeEditor": "محرر الأكواد المصدري",
        "terminal": "سجل المخرجات والنظام",
        "save": "حفظ التغييرات",
        "delete": "حذف",
        "cancel": "إلغاء",
        "confirm": "تأكيد",
        "refresh": "تحديث القائمة",
        "search": "بحث...",
        "clear": "مسح السجل بالكامل",
        "aspectRatio": "نسبة الأبعاد",
        "stylePreset": "نمط التصميم",
        "promptPlaceholder": "اكتب وصف الموقع أو التطبيق أو الصورة أو الفيديو بدقة ولغة طبيعية...",
        "statusReady": "● محرك الذكاء الاصطناعي جاهز للعمل",
        "statusGenerating": "⏳ جاري التوليد والمعالجة بواسطة محرك الذكاء الاصطناعي...",
        "statusSuccess": "✓ اكتملت عملية التوليد بنجاح",
        "statusFailed": "✕ فشلت عملية التوليد",
        "language": "لغة واجهة المستخدم",
        "theme": "مظهر وتنسيق التطبيق",
        "themeDark": "الوضع الداكن (Windows 11 Fluent)",
        "themeLight": "الوضع الفاتح (عصري وأنيق)",
        "themeSystem": "مظهر النظام الافتراضي",
        "providerTitle": "إدارة مزودي الذكاء الاصطناعي ومفاتيح API",
        "providerLabel": "مزود الذكاء الاصطناعي النشط",
        "apiKeyLabel": "مفتاح API الخاص بك (مشفر بخزنة PBKDF2/Fernet المحلية)",
        "modelLabel": "معرّف النموذج المختار",
        "customUrlLabel": "رابط Endpoint المخصص (اختياري للنماذج المحلية)",
        "testConnection": "فحص الاتصال بالمزود",
        "saveSettings": "حفظ وتطبيق الإعدادات",
        "openInBrowser": "فتح في متصفح خارجي",
        "newFile": "+ ملف جديد",
        "deleteFile": "حذف الملف",
        "openProject": "فتح في المحرر",
        "duplicateProject": "نسخ المشروع",
        "renameProject": "إعادة التسمية",
        "filterAll": "جميع الأقسام",
        "filterWebsite": "منشئ المواقع",
        "filterImage": "مولد الصور",
        "filterVideo": "مولد الفيديو",
        "saveImagePng": "حفظ الصورة بصيغة (PNG)",
        "copyPrompt": "نسخ الوصف",
        "reusePrompt": "إعادة استخدام في المحرر",
    }
}

class LocalizationManager:
    def __init__(self, current_lang="en"):
        self.current_lang = current_lang

    def set_language(self, lang: str):
        if lang in TRANSLATIONS:
            self.current_lang = lang

    def is_rtl(self) -> bool:
        return self.current_lang == "ar"

    def get(self, key: str, default: str = "") -> str:
        return TRANSLATIONS.get(self.current_lang, {}).get(key, default or key)

i18n = LocalizationManager()
