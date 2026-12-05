"""Transparent, click-through, always-on-top subtitle overlay."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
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
        self._font_size = 25
        self._apply_style()
        self._place_on_screen()

    def _apply_style(self) -> None:
        self.label.setStyleSheet(
            "QLabel { color: white; background: rgba(8, 12, 20, 190); "
            "border: 1px solid rgba(212, 175, 55, 210); border-radius: 12px; "
            f"padding: 12px 20px; font-size: {self._font_size}px; font-weight: 700; }}"
        )

    def _place_on_screen(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            self.setGeometry(0, 0, 1000, 110)
        else:
            area = screen.availableGeometry()
            width = min(1100, max(500, area.width() - 80))
            height = 116
            x = area.x() + (area.width() - width) // 2
            y = area.y() + area.height() - height - 90
            self.setGeometry(x, y, width, height)
        self.label.setGeometry(0, 0, self.width(), self.height())

    def set_subtitle(self, text: str) -> None:
        self.label.setText(text)
        if text:
            self._place_on_screen()
            self.show()
            self.raise_()
        else:
            self.hide()

    def set_font_size(self, size: int) -> None:
        self._font_size = size
        self._apply_style()
