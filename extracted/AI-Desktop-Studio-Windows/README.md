# AI Desktop Studio Pro — Windows Native Desktop Suite

> **Commercial AI Application Suite for Windows 10 & 11 (64-Bit)**  
> Built with **Python 3.11+**, **PySide6 (Qt 6)**, **SQLite**, and **PyInstaller**.

---

## 🌟 Key Features
- 🌐 **AI Website Builder**: Generates responsive, multi-file web applications with live preview and instant ZIP export.
- 🖼️ **AI Image Studio**: Generates high-resolution images via Google Imagen 3 with customizable aspect ratios.
- 🎬 **AI Video Generator**: Direct API integration with Google Veo 3.1 for cinematic video synthesis.
- 🔒 **Encrypted Key Vault**: Local hardware-locked PBKDF2 cryptography protects user credentials.
- 🗄️ **Offline-First SQLite**: Stores all projects, prompts, files, and generation history.
- 🌍 **Dual Localization**: Full support for English (LTR) and Arabic (RTL).
- 🎨 **Modern Windows Fluent UI**: Full Dark and Light theme engine with Windows 11 aesthetics.

---

## 🚀 How to Run from Source
```bash
# 1. Clone or navigate to the directory
cd AI-Desktop-Studio-Windows

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run application
python main.py
```

---

## 📦 How to Build Standalone Windows EXE
```bash
# Execute automated build script
python build.py
```
This produces `dist/AI Desktop Studio.exe` and prepares the Inno Setup / NSIS installer.

---

## 📄 License & Publisher
- **Publisher:** AI Desktop Studio Technologies Ltd.
- **Copyright:** © 2026 AI Desktop Studio Technologies Ltd. All rights reserved.
- **Commercial Marketplace:** CodeCanyon Standard / Extended License.
