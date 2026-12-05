"""Main desktop UI and live capture/OCR pipeline."""
from __future__ import annotations

import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QPushButton, QSpinBox, QVBoxLayout, QWidget, QGroupBox, QLineEdit
)

from core.capture import CaptureDevice, discover_devices
from core.ocr import configure_tesseract, read_english_text
from core.translator import install_english_arabic, translate_english_to_arabic
from interface.overlay import SubtitleOverlay


def _process_frame(frame, tesseract_path: str) -> str:
    configure_tesseract(tesseract_path or None)
    source = read_english_text(frame)
    if not source:
        return ""
    try:
        return translate_english_to_arabic(source)
    except Exception:
        return "[لم يتم تثبيت حزمة الترجمة English → Arabic]"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PLAYSTATION ARABIZER")
        self.resize(1120, 760)
        self.setMinimumSize(820, 580)
        self.capture: CaptureDevice | None = None
        self.latest_frame = None
        self.busy = False
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.overlay = SubtitleOverlay()
        self._build_ui()
        self.preview_timer = QTimer(self)
        self.preview_timer.timeout.connect(self._update_preview)
        self.ocr_timer = QTimer(self)
        self.ocr_timer.timeout.connect(self._run_ocr)

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(14)

        header = QHBoxLayout()
        title = QLabel("PLAYSTATION <span style='color:#D4AF37'>ARABIZER</span>")
        title.setTextFormat(Qt.TextFormat.RichText)
        title.setStyleSheet("font-size:28px;font-weight:800;")
        subtitle = QLabel("LIVE ARABIC GAME TRANSLATION")
        subtitle.setStyleSheet("color:#9BA3B4;font-size:11px;letter-spacing:2px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(subtitle)
        layout.addLayout(header)

        self.preview = QLabel("وصّل بطاقة الالتقاط ثم اضغط «فحص الأجهزة»")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumHeight(390)
        self.preview.setStyleSheet(
            "background:#080B12;border:1px solid #30394A;border-radius:14px;"
            "color:#AAB2C0;font-size:17px;"
        )
        layout.addWidget(self.preview, 1)

        controls = QGroupBox("إعدادات الالتقاط والترجمة")
        controls.setStyleSheet("QGroupBox{border:1px solid #3A4354;border-radius:10px;margin-top:10px;padding:12px;color:#D4AF37;font-weight:700} QGroupBox::title{subcontrol-origin:margin;left:12px;padding:0 6px}")
        row = QHBoxLayout(controls)
        self.devices = QComboBox()
        self.scan_button = QPushButton("فحص الأجهزة")
        self.scan_button.clicked.connect(self.scan_devices)
        self.start_button = QPushButton("بدء الالتقاط")
        self.start_button.clicked.connect(self.toggle_capture)
        row.addWidget(QLabel("Capture Card:"))
        row.addWidget(self.devices, 1)
        row.addWidget(self.scan_button)
        row.addWidget(self.start_button)
        layout.addWidget(controls)

        tools = QHBoxLayout()
        self.tesseract_path = QLineEdit()
        self.tesseract_path.setPlaceholderText("مسار tesseract.exe (اختياري إذا كان ضمن PATH)")
        detected = shutil.which("tesseract")
        if detected:
            self.tesseract_path.setText(detected)
        browse = QPushButton("اختيار Tesseract")
        browse.clicked.connect(self.choose_tesseract)
        self.install_button = QPushButton("تثبيت الترجمة المحلية")
        self.install_button.clicked.connect(self.install_translation)
        self.font_size = QSpinBox()
        self.font_size.setRange(16, 48)
        self.font_size.setValue(25)
        self.font_size.valueChanged.connect(self.overlay.set_font_size)
        tools.addWidget(self.tesseract_path, 2)
        tools.addWidget(browse)
        tools.addWidget(self.install_button)
        tools.addWidget(QLabel("حجم النص"))
        tools.addWidget(self.font_size)
        layout.addLayout(tools)

        self.status = QLabel("جاهز — الترجمة محلية ولا تستخدم API مدفوعاً.")
        self.status.setStyleSheet("color:#AAB2C0;padding:4px;")
        self.translation = QLabel("ستظهر الترجمة العربية هنا")
        self.translation.setWordWrap(True)
        self.translation.setMinimumHeight(54)
        self.translation.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.translation.setStyleSheet(
            "background:#111827;border:1px solid #D4AF37;border-radius:10px;"
            "padding:10px;color:white;font-size:18px;font-weight:700;"
        )
        layout.addWidget(self.status)
        layout.addWidget(self.translation)

        self.setStyleSheet("""
            QMainWindow { background:#0B0F17; color:#E8ECF4; }
            QLabel { color:#E8ECF4; }
            QPushButton { background:#182233; color:#F2F4F8; border:1px solid #46536A;
                border-radius:8px; padding:9px 13px; font-weight:600; }
            QPushButton:hover { border-color:#D4AF37; }
            QComboBox,QLineEdit,QSpinBox { background:#111827; color:#F2F4F8;
                border:1px solid #46536A; border-radius:7px; padding:8px; }
        """)
        self.scan_devices()

    def scan_devices(self) -> None:
        self.status.setText("جارٍ فحص أجهزة الفيديو...")
        self.devices.clear()
        found = discover_devices()
        for index, name in found:
            self.devices.addItem(name, index)
        self.status.setText(
            f"تم العثور على {len(found)} جهاز فيديو." if found
            else "لم يتم العثور على جهاز. تأكد من توصيل البطاقة وظهورها في Windows."
        )

    def choose_tesseract(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "اختر tesseract.exe", "", "Tesseract (tesseract.exe)"
        )
        if path:
            self.tesseract_path.setText(path)

    def install_translation(self) -> None:
        self.install_button.setEnabled(False)
        self.status.setText("جارٍ تنزيل حزمة Argos English → Arabic...")
        future = self.executor.submit(install_english_arabic)
        def finished():
            try:
                future.result()
                self.status.setText("تم تثبيت حزمة الترجمة المحلية بنجاح.")
            except Exception as exc:
                self.status.setText(f"تعذر تثبيت الترجمة: {exc}")
            self.install_button.setEnabled(True)
        QTimer.singleShot(100, lambda: self._poll_future(future, finished))

    def _poll_future(self, future, callback) -> None:
        if future.done():
            callback()
        else:
            QTimer.singleShot(250, lambda: self._poll_future(future, callback))

    def toggle_capture(self) -> None:
        if self.capture is not None:
            self.preview_timer.stop()
            self.ocr_timer.stop()
            self.capture.release()
            self.capture = None
            self.start_button.setText("بدء الالتقاط")
            self.overlay.hide()
            self.status.setText("تم إيقاف الالتقاط.")
            return
        if self.devices.count() == 0:
            QMessageBox.warning(self, "لا توجد بطاقة", "اضغط فحص الأجهزة بعد توصيل بطاقة الالتقاط.")
            return
        index = int(self.devices.currentData())
        self.capture = CaptureDevice(index)
        if not self.capture.open():
            self.capture = None
            QMessageBox.critical(self, "تعذر فتح الجهاز", "تعذر فتح جهاز الالتقاط. أغلق التطبيقات الأخرى التي تستخدمه.")
            return
        self.start_button.setText("إيقاف الالتقاط")
        self.status.setText("الالتقاط يعمل. ستظهر الترجمة عند اكتشاف نص قابل للقراءة.")
        self.preview_timer.start(33)
        self.ocr_timer.start(1400)

    def _update_preview(self) -> None:
        if self.capture is None:
            return
        ok, frame = self.capture.read()
        if not ok or frame is None:
            self.status.setText("فُقدت إشارة الفيديو أو توقف جهاز الالتقاط.")
            return
        self.latest_frame = frame
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        image = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(image).scaled(
            self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.preview.setPixmap(pixmap)

    def _run_ocr(self) -> None:
        if self.latest_frame is None or self.busy:
            return
        path = self.tesseract_path.text().strip()
        self.busy = True
        future = self.executor.submit(_process_frame, self.latest_frame.copy(), path)
        def finished():
            self.busy = False
            try:
                translated = future.result()
            except Exception as exc:
                self.status.setText(f"OCR غير جاهز: {exc}. ثبّت Tesseract وحدد مساره.")
                return
            if translated and translated != self.translation.text():
                self.translation.setText(translated)
                self.overlay.set_subtitle(translated)
        QTimer.singleShot(100, lambda: self._poll_future(future, finished))

    def closeEvent(self, event) -> None:
        self.preview_timer.stop()
        self.ocr_timer.stop()
        if self.capture:
            self.capture.release()
        self.overlay.close()
        self.executor.shutdown(wait=False, cancel_futures=True)
        event.accept()
