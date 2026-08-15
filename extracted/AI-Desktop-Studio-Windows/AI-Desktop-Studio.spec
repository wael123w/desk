# -*- mode: python ; coding: utf-8 -*-
# ==============================================================================
# AI Desktop Studio — PyInstaller Production Spec (Windows x64)
# Produces clean, non-packed, digitally-signable Windows Executable
# ==============================================================================

import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Base path
project_dir = os.path.abspath(os.path.dirname('main.py'))

# Collect data files from assets, locales, and database templates
datas = [
    (os.path.join(project_dir, 'assets'), 'assets'),
    (os.path.join(project_dir, 'app', 'locales'), os.path.join('app', 'locales')),
]

hiddenimports = [
    'PySide6.QtWebEngineWidgets',
    'PySide6.QtWebEngineCore',
    'PySide6.QtSvg',
    'PySide6.QtNetwork',
    'google.genai',
    'cryptography',
    'sqlite3',
    'requests',
    'PIL',
]

a = Analysis(
    ['main.py'],
    pathex=[project_dir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'unittest', 'pydoc'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Single-file standalone executable or directory
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AI Desktop Studio',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # Explicitly disabled UPX to prevent false-positive Windows Defender alerts
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Native Windows GUI (No CMD window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch='x86_64',
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(project_dir, 'assets', 'icon.ico'),
    version=os.path.join(project_dir, 'build', 'version_info.txt'),
    manifest=os.path.join(project_dir, 'build', 'app.manifest'),
)
