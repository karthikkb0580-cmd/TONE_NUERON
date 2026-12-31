from PySide6.QtCore import (
    Qt,
    QTimer,
    QUrl,
    QEvent,
    QPoint,
    QPropertyAnimation,
    QParallelAnimationGroup,
    QEasingCurve,
)
from PySide6.QtGui import QColor, QCursor
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QMenu
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings

from desktop_app.core.config import load_config
from desktop_app.mascot.attachment import AttachmentEngine
from desktop_app.mascot.autonomous import AutonomousController

class AnimatedMascotWindow(QWidget):
    def __init__(self, asset_url):
        super().__init__()

        self.config = load_config()["mascot"]
        self.drag_offset = None
        self.drag_origin = None
        self.dragged = False
        self.ready = False
        self.edge_state = "none"
        self.edge_threshold = 45
        self.foreground_rect = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.resize(
            self.config["width"],
            self.config["height"]
        )

        self.view = QWebEngineView(self)

        self.view.page().setBackgroundColor(
            QColor(0, 0, 0, 0)
        )

        self.view.setStyleSheet(
            "background: transparent;"
        )

        self.view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.WebGLEnabled,
            True
        )

        self.view.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.view.setContextMenuPolicy(
            Qt.ContextMenuPolicy.NoContextMenu
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.view)

        self.view.loadFinished.connect(self.on_loaded)

        self.view.load(
            QUrl(f"{asset_url}/desktop.html")
        )

        self.setCursor(
            QCursor(Qt.CursorShape.OpenHandCursor)
        )

        self.pointer_timer = QTimer(self)
        self.pointer_timer.timeout.connect(self.update_pointer)
        self.pointer_timer.start(50)

        self.attachment = AttachmentEngine(self)
        self.autonomous = AutonomousController(self)
        self.anchor_pending = False

        self.edge_timer = QTimer(self)
        self.edge_timer.timeout.connect(self.update_edge)
        self.edge_timer.start(
            self.attachment.config["tracking_interval_ms"]
        )

        self._entrance_played = False
        self._entrance_group = None
        self.setWindowOpacity(0.0)
        self.reset_position()

    def _target_corner(self):
        screen = QApplication.primaryScreen()

        if screen is None:
            return None

        geometry = screen.availableGeometry()
        margin = self.config["screen_margin"]

        return QPoint(
            geometry.right() - self.width() - margin + 1,
            geometry.bottom() - self.height() - margin + 1
        )

    def play_entrance(self):
        if self._entrance_played:
            return

        self._entrance_played = True
        target = self._target_corner()

        if target is None:
            self.setWindowOpacity(1.0)
            return

        start = QPoint(target.x(), target.y() + self.height() // 2)
        self.move(start)
        self.setWindowOpacity(0.0)

        pos_anim = QPropertyAnimation(self, b"pos", self)
        pos_anim.setDuration(680)
        pos_anim.setStartValue(start)
        pos_anim.setEndValue(target)
        pos_anim.setEasingCurve(QEasingCurve.Type.OutBack)

        fade_anim = QPropertyAnimation(self, b"windowOpacity", self)
        fade_anim.setDuration(380)
        fade_anim.setStartValue(0.0)
        fade_anim.setEndValue(1.0)
        fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        group = QParallelAnimationGroup(self)
        group.addAnimation(pos_anim)
        group.addAnimation(fade_anim)
        group.finished.connect(
            lambda: QTimer.singleShot(120, lambda: self.gesture("wave"))
        )
        self._entrance_group = group
        group.start()

    def on_loaded(self, success):
        self.ready = success

        if not success:
            print("NEMU page failed to load")
            self.setWindowOpacity(1.0)
            return

        self.play_entrance()

    def reset_position(self):
        if hasattr(self, "autonomous"):
            self.autonomous.interact()

        if hasattr(self, "attachment"):
            self.attachment.detach()

        target = self._target_corner()

        if target is None:
            return

        self.move(target)

    def update_pointer(self):
        if not self.ready:
            return

        position = self.view.mapFromGlobal(QCursor.pos())

        x = position.x()
        y = position.y()

        self.view.page().runJavaScript(
            f"window.nemuDesktop?.pointer({x}, {y})"
        )

    def send_behavior(self, expression):
        if self.ready:
            self.view.page().runJavaScript(
                f"window.nemuDesktop?.{expression}"
            )

    def update_edge(self):
        if not self.ready or self.dragged:
            return

        self.attachment.update()

        if self.anchor_pending:
            return

        self.anchor_pending = True

        self.view.page().runJavaScript(
            "window.nemuDesktop?.seatAnchor() ?? null",
            self.update_seat_anchor
        )

    def update_seat_anchor(self, anchor):
        self.anchor_pending = False

        if isinstance(anchor, dict):
            self.attachment.set_anchor(
                anchor.get("x"),
                anchor.get("y")
            )

    def gesture(self, name):
        if self.ready and name in {"wave", "smile"}:
            self.view.page().runJavaScript(
                f"window.nemuDesktop?.{name}()"
            )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.autonomous.interact()

            position = event.globalPosition().toPoint()

            self.drag_origin = position
            self.drag_offset = position - self.pos()
            self.dragged = False

            self.setCursor(
                QCursor(Qt.CursorShape.ClosedHandCursor)
            )

            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_offset is None:
            return

        position = event.globalPosition().toPoint()

        if (position - self.drag_origin).manhattanLength() > 5:
            if not self.dragged:
                self.attachment.detach()
                self.send_behavior("dragging(true)")

            self.dragged = True

        if self.dragged:
            self.move(position - self.drag_offset)

        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.drag_offset is not None:
            if self.dragged:
                self.send_behavior("dragging(false)")
                self.attachment.snap()
            else:
                self.send_behavior("click()")

        self.drag_offset = None
        self.drag_origin = None
        self.dragged = False

        self.setCursor(
            QCursor(Qt.CursorShape.OpenHandCursor)
        )

        event.accept()

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        menu.addAction(
            "Wave",
            lambda: self.gesture("wave")
        )

        menu.addAction(
            "Smile",
            lambda: self.gesture("smile")
        )

        menu.addAction(
            "Reset position",
            self.reset_position
        )

        menu.addAction(
            "Snap to nearby edge",
            self.attachment.snap
        )

        menu.addAction(
            "Detach",
            self.detach_autonomous
        )

        autonomous_action = menu.addAction(
            "Autonomous behavior"
        )

        autonomous_action.setCheckable(True)
        autonomous_action.setChecked(
            self.autonomous.enabled
        )

        autonomous_action.triggered.connect(
            lambda checked: self.autonomous.toggle()
        )

        menu.addSeparator()

        menu.addAction(
            "Exit NEMU",
            self.close
        )

        menu.exec(event.globalPos())

    def detach_autonomous(self):
        self.autonomous.interact()
        self.attachment.detach()

    def closeEvent(self, event):
        self.autonomous.stop()
        self.pointer_timer.stop()
        self.edge_timer.stop()

        self.view.page().runJavaScript(
            "window.nemuDesktop?.dispose()"
        )

        self.view.stop()

        super().closeEvent(event)
