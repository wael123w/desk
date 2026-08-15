"""
AI Desktop Studio — AI Video Generator View
Integrates Google Veo 3.1 & AI Video synthesis tasks with aspect ratio selection and job tracking.
"""

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QComboBox,
    QPushButton, QLabel, QMessageBox, QFrame, QProgressBar
)
from PySide6.QtCore import Qt, QThread, Signal
from ...services.ai_service import AIService
from ...core.database import db
from ...core.i18n import i18n

class VideoWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, prompt: str, aspect_ratio: str):
        super().__init__()
        self.prompt = prompt
        self.aspect_ratio = aspect_ratio

    def run(self):
        try:
            res = AIService.start_video_generation(self.prompt, self.aspect_ratio)
            self.finished.emit(res)
        except Exception as e:
            self.error.emit(str(e))

class VideoGeneratorView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header
        title = QLabel(f"🎬 {i18n.get('navVideoGenerator', 'AI Video Generator')}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        layout.addWidget(title)

        # Controls Card
        card = QFrame()
        card.setObjectName("card")
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(14, 14, 14, 14)
        c_layout.setSpacing(10)

        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText("Describe video scene in detail (e.g. 'Cinematic aerial drone shot over emerald mountain waterfalls at golden hour, 4k 60fps, photorealistic')...")
        self.prompt_input.setFixedHeight(75)
        c_layout.addWidget(self.prompt_input)

        row = QHBoxLayout()
        row.addWidget(QLabel(f"{i18n.get('aspectRatio')}:"))
        self.combo_ratio = QComboBox()
        self.combo_ratio.addItems(["16:9 (Landscape Cinematic)", "9:16 (Portrait / Reels)", "1:1 (Square)"])
        row.addWidget(self.combo_ratio)

        row.addStretch()

        self.btn_generate = QPushButton(f"🎬 {i18n.get('generate', 'Generate Video')}")
        self.btn_generate.setObjectName("primaryButton")
        self.btn_generate.clicked.connect(self.start_generation)
        row.addWidget(self.btn_generate)

        c_layout.addLayout(row)
        layout.addWidget(card)

        # Status & Video Job Tracking Card
        self.display_card = QFrame()
        self.display_card.setObjectName("card")
        d_layout = QVBoxLayout(self.display_card)
        d_layout.setAlignment(Qt.AlignCenter)
        d_layout.setContentsMargins(20, 20, 20, 20)
        d_layout.setSpacing(12)

        self.status_icon = QLabel("🎬")
        self.status_icon.setStyleSheet("font-size: 36px;")
        self.status_icon.setAlignment(Qt.AlignCenter)
        d_layout.addWidget(self.status_icon)

        self.status_label = QLabel("Ready to initiate video generation jobs.\nVideos are rendered in the cloud via Google Veo 3.1.")
        self.status_label.setStyleSheet("color: #94a3b8; font-size: 13px; line-height: 1.5;")
        self.status_label.setAlignment(Qt.AlignCenter)
        d_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0) # Indeterminate mode when active
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(6)
        d_layout.addWidget(self.progress_bar)

        layout.addWidget(self.display_card, 1)

    def start_generation(self):
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Prompt Required", "Please describe the video scene.")
            return

        self.btn_generate.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.status_label.setText("Submitting video generation request to Google Veo 3.1 Cloud...")
        self.status_label.setStyleSheet("color: #60a5fa; font-size: 13px;")
        
        ratio = "16:9" if "16:9" in self.combo_ratio.currentText() else ("9:16" if "9:16" in self.combo_ratio.currentText() else "1:1")

        self.worker = VideoWorker(prompt, ratio)
        self.worker.finished.connect(self.on_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_success(self, res: dict):
        self.btn_generate.setEnabled(True)
        self.progress_bar.setVisible(False)
        op_name = res.get("operation_name", "veo_job_active")
        self.status_label.setText(f"✓ Video generation job created successfully!\nOperation Name: {op_name}\nStatus: Job queued on Google AI Cloud.")
        self.status_label.setStyleSheet("color: #34d399; font-size: 13px;")
        
        # Save into history
        db.add_history_entry(f"vid_{int(os.times().elapsed * 1000)}", "video", "Google Veo 3.1 Video Job", res.get("prompt", self.prompt_input.toPlainText()), {"operation": op_name, "aspect_ratio": self.combo_ratio.currentText()})
        QMessageBox.information(self, "Job Dispatched", "Video generation job has been queued on Google Cloud.")

    def on_error(self, err: str):
        self.btn_generate.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText(f"✕ Video request failed.")
        self.status_label.setStyleSheet("color: #ef4444; font-size: 13px;")
        QMessageBox.critical(self, "Video Generation Error", f"Failed to dispatch video request:\n{err}")
