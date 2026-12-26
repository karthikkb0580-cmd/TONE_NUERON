from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QCursor
from PySide6.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QMenu

from desktop_app.core.config import load_config

class MascotWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.config = load_config()["mascot"]
        self.drag_offset = None

        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
        )

        if self.config["always_on_top"]:
            flags |= Qt.WindowType.WindowStaysOnTopHint

        self.setWindowFlags(flags)

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.resize(
            self.config["width"],
            self.config["height"]
        )

        root = Path(__file__).resolve().parents[2]

        image = (
            root
            / "frontend"
            / "public"
            / "nemu-original"
            / "nemu.png"
        )

        pixmap = QPixmap(str(image))

        if pixmap.isNull():
            raise RuntimeError("NEMU asset could not be loaded")

        self.mascot = QLabel(self)

        self.mascot.setPixmap(
            pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

        self.mascot.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.mascot.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.mascot)

        self.setCursor(
            QCursor(Qt.CursorShape.OpenHandCursor)
        )

        self.reset_position()

    def reset_position(self):
        screen = QApplication.screenAt(QCursor.pos())

        if screen is None:
            screen = QApplication.primaryScreen()

        geometry = screen.availableGeometry()
        margin = self.config["screen_margin"]

        self.move(
            geometry.x() + geometry.width() - self.width() - margin,
            geometry.y() + geometry.height() - self.height() - margin
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_offset = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

            self.setCursor(
                QCursor(Qt.CursorShape.ClosedHandCursor)
            )

            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None:
            self.move(
                event.globalPosition().toPoint()
                - self.drag_offset
            )

            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_offset = None

        self.setCursor(
            QCursor(Qt.CursorShape.OpenHandCursor)
        )

        event.accept()

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        menu.addAction(
            "Reset position",
            self.reset_position
        )

        menu.addAction(
            "Exit NEMU",
            QApplication.instance().quit
        )

        menu.exec(event.globalPos())
