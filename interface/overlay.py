"""Transparent, click-through, always-on-top subtitle overlay."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget


class SubtitleOverlay(QWidget):
    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setWindowTitle("PLAYSTATION ARABIZER Overlay")
        self.label = QLabel("", self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setWordWrap(True)
        self.label.setStyleSheet(
            "QLabel { color: white; background: rgba(8, 12, 20, 190); "
            "border: 1px solid rgba(212, 175, 55, 210); border-radius: 12px; "
            "padding: 12px 20px; font-size: 25px; font-weight: 700; }"
        )
        self.setGeometry(0, 0, 1100, 110)
        self.label.setGeometry(0, 0, 1100, 110)

    def set_subtitle(self, text: str) -> None:
        self.label.setText(text)
        if text:
            self.show()
            self.raise_()
        else:
            self.hide()

    def set_font_size(self, size: int) -> None:
        self.label.setStyleSheet(
            "QLabel { color: white; background: rgba(8, 12, 20, 190); "
            "border: 1px solid rgba(212, 175, 55, 210); border-radius: 12px; "
            f"padding: 12px 20px; font-size: {size}px; font-weight: 700; }}"
        )
