"""
AI Desktop Studio — AI Image Generator View
Integrates Imagen 3 & DALL-E 3 image generation with aspect ratios, styles, and PNG saving.
"""

import base64
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QComboBox,
    QPushButton, QLabel, QFileDialog, QMessageBox, QFrame, QApplication
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap, QImage
from ...services.ai_service import AIService
from ...core.database import db
from ...core.i18n import i18n

class ImageWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, prompt: str, aspect_ratio: str, style: str):
        super().__init__()
        self.prompt = prompt
        self.aspect_ratio = aspect_ratio
        self.style = style

    def run(self):
        try:
            res = AIService.generate_image(self.prompt, self.aspect_ratio, self.style)
            self.finished.emit(res)
        except Exception as e:
            self.error.emit(str(e))

class ImageGeneratorView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_image_bytes = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header
        title = QLabel(f"🖼 {i18n.get('navImageGenerator', 'AI Image Generator')}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        layout.addWidget(title)

        # Controls Card
        card = QFrame()
        card.setObjectName("card")
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(14, 14, 14, 14)
        c_layout.setSpacing(10)

        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText("Enter image prompt (e.g. 'Cyberpunk neon city skyline at night, 8k, photorealistic volumetric lighting')...")
        self.prompt_input.setFixedHeight(75)
        c_layout.addWidget(self.prompt_input)

        row = QHBoxLayout()
        
        row.addWidget(QLabel(f"{i18n.get('aspectRatio')}:"))
        self.combo_ratio = QComboBox()
        self.combo_ratio.addItems(["1:1 (Square)", "16:9 (Landscape)", "9:16 (Portrait / Reels)", "4:3 (Standard)"])
        row.addWidget(self.combo_ratio)

        row.addWidget(QLabel(f"{i18n.get('stylePreset')}:"))
        self.combo_style = QComboBox()
        self.combo_style.addItems(["Photorealistic", "Cinematic 8K", "Anime / Digital Art", "Minimalist Vector Logo", "3D Isometric", "Watercolor Illustration"])
        row.addWidget(self.combo_style)

        row.addStretch()

        self.btn_generate = QPushButton(f"✨ {i18n.get('generate', 'Generate Image')}")
        self.btn_generate.setObjectName("primaryButton")
        self.btn_generate.clicked.connect(self.start_generation)
        row.addWidget(self.btn_generate)

        c_layout.addLayout(row)
        layout.addWidget(card)

        # Image Display Card
        self.display_card = QFrame()
        self.display_card.setObjectName("card")
        d_layout = QVBoxLayout(self.display_card)
        d_layout.setAlignment(Qt.AlignCenter)
        d_layout.setContentsMargins(16, 16, 16, 16)

        self.image_label = QLabel("Generated image will render here in high resolution.")
        self.image_label.setStyleSheet("color: #64748b; font-size: 13px;")
        self.image_label.setAlignment(Qt.AlignCenter)
        d_layout.addWidget(self.image_label, 1)

        # Action row below image
        self.img_actions = QHBoxLayout()
        
        self.status_label = QLabel(i18n.get("statusReady"))
        self.status_label.setStyleSheet("color: #94a3b8; font-size: 11px;")
        self.img_actions.addWidget(self.status_label)
        self.img_actions.addStretch()

        self.btn_copy_img = QPushButton("📋 Copy Image")
        self.btn_copy_img.setObjectName("secondaryButton")
        self.btn_copy_img.setEnabled(False)
        self.btn_copy_img.clicked.connect(self.copy_image_to_clipboard)
        self.img_actions.addWidget(self.btn_copy_img)

        self.btn_save = QPushButton(f"💾 {i18n.get('saveImagePng', 'Save Image (.PNG)')}")
        self.btn_save.setObjectName("secondaryButton")
        self.btn_save.setEnabled(False)
        self.btn_save.clicked.connect(self.save_image)
        self.img_actions.addWidget(self.btn_save)

        d_layout.addLayout(self.img_actions)
        layout.addWidget(self.display_card, 1)

    def start_generation(self):
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Prompt Required", "Please provide a prompt for image generation.")
            return

        self.btn_generate.setEnabled(False)
        self.status_label.setText(i18n.get("statusGenerating"))
        self.status_label.setStyleSheet("color: #60a5fa;")
        self.image_label.setText("Generating image via AI...")
        
        ratio_raw = self.combo_ratio.currentText().split()[0]
        style = self.combo_style.currentText()

        self.worker = ImageWorker(prompt, ratio_raw, style)
        self.worker.finished.connect(self.on_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_success(self, res: dict):
        self.btn_generate.setEnabled(True)
        self.status_label.setText(i18n.get("statusSuccess"))
        self.status_label.setStyleSheet("color: #34d399;")
        b64_str = res.get("image_base64", "")
        if b64_str:
            self.current_image_bytes = base64.b64decode(b64_str)
            qimg = QImage.fromData(self.current_image_bytes)
            pix = QPixmap.fromImage(qimg).scaled(520, 520, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(pix)
            self.btn_save.setEnabled(True)
            self.btn_copy_img.setEnabled(True)
            
            # Save into history
            p_text = res.get("prompt", self.prompt_input.toPlainText())
            db.add_history_entry(f"img_{int(os.times().elapsed * 1000)}", "image", "AI Generated Image", p_text, {"aspect_ratio": self.combo_ratio.currentText(), "style": self.combo_style.currentText()})

    def on_error(self, err: str):
        self.btn_generate.setEnabled(True)
        self.status_label.setText(i18n.get("statusFailed"))
        self.status_label.setStyleSheet("color: #ef4444;")
        self.image_label.setText("Image generation failed.")
        QMessageBox.critical(self, "Image Error", f"Failed to generate image: {err}")

    def copy_image_to_clipboard(self):
        if not self.current_image_bytes:
            return
        qimg = QImage.fromData(self.current_image_bytes)
        QApplication.clipboard().setImage(qimg)
        QMessageBox.information(self, "Copied", "Image copied to clipboard.")

    def save_image(self):
        if not self.current_image_bytes:
            return
        dest, _ = QFileDialog.getSaveFileName(self, "Save Image", "generated_artwork.png", "PNG Image (*.png);;JPEG Image (*.jpg)")
        if dest:
            with open(dest, "wb") as f:
                f.write(self.current_image_bytes)
            QMessageBox.information(self, "Saved", f"Image saved successfully to:\n{dest}")
