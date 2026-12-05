"""OpenCV capture-card discovery and frame access."""
from __future__ import annotations

import cv2


def discover_devices(max_devices: int = 10) -> list[tuple[int, str]]:
    """Return camera indices that can be opened by the Windows video backend."""
    found: list[tuple[int, str]] = []
    backend = cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else cv2.CAP_ANY
    for index in range(max_devices):
        cap = cv2.VideoCapture(index, backend)
        if cap.isOpened():
            ok, _ = cap.read()
            if ok:
                found.append((index, f"Video device {index}"))
        cap.release()
    return found


class CaptureDevice:
    def __init__(self, index: int) -> None:
        self.index = index
        self._capture: cv2.VideoCapture | None = None

    def open(self) -> bool:
        backend = cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else cv2.CAP_ANY
        self._capture = cv2.VideoCapture(self.index, backend)
        if self._capture.isOpened():
            # Request a common preview size; the driver may choose another.
            self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            return True
        self.release()
        return False

    def read(self):
        if self._capture is None:
            return False, None
        return self._capture.read()

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None
