"""Local OCR wrapper using the Tesseract executable."""
from __future__ import annotations

from pathlib import Path
import cv2
import pytesseract


def configure_tesseract(executable: str | None = None) -> None:
    if executable:
        path = Path(executable)
        if not path.is_file():
            raise FileNotFoundError(f"Tesseract executable not found: {path}")
        pytesseract.pytesseract.tesseract_cmd = str(path)


def read_english_text(frame) -> str:
    """Read likely English UI text from a BGR frame."""
    if frame is None:
        return ""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    config = "--oem 3 --psm 11"
    return pytesseract.image_to_string(gray, lang="eng", config=config).strip()
