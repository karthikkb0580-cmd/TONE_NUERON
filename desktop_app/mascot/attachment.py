import json
import math

from pathlib import Path

from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QApplication

from desktop_app.mascot.window_edges import (
    visible_windows,
    window_bounds
)

class AttachmentEngine:
    def __init__(self, mascot):
        self.mascot = mascot

        path = (
            Path(__file__).resolve().parents[1]
            / "config"
            / "attachment.json"
        )

        self.config = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

        self.anchor_x = self.config["seat_anchor"]["x"]
        self.anchor_y = self.config["seat_anchor"]["y"]

        self.handle = None
        self.corner = None
        self.mode = "none"
        self.anchor_ready = False

    def set_anchor(self, x, y):
        if not all(
            isinstance(v, (int, float))
            and math.isfinite(v)
            and 0 <= v <= 1
            for v in (x, y)
        ):
            return

        self.anchor_x = x
        self.anchor_y = y
        self.anchor_ready = True

    def seat_position(self):
        return self.mascot.mapToGlobal(
            QPoint(
                round(self.mascot.width() * self.anchor_x),
                round(self.mascot.height() * self.anchor_y)
            )
        )

    def logical_point(self, x, y):
        for screen in QApplication.screens():
            geometry = screen.geometry()
            ratio = screen.devicePixelRatio()

            left = geometry.x()
            top = geometry.y()

            right = left + geometry.width() * ratio
            bottom = top + geometry.height() * ratio

            if left <= x < right and top <= y < bottom:
                return QPoint(
                    round(left + (x - left) / ratio),
                    round(top + (y - top) / ratio)
                )

        return None

    def corner_position(self, bounds, corner):
        left = self.logical_point(
            bounds.left,
            bounds.top
        )

        right = self.logical_point(
            bounds.right - 1,
            bounds.top
        )

        if left is None or right is None:
            return None

        inset = self.config["corner_inset"]

        if corner == "left":
            return QPoint(
                left.x() + inset,
                left.y()
            )

        return QPoint(
            right.x() - inset,
            right.y()
        )

    def move_seat(self, target):
        offset = QPoint(
            round(self.mascot.width() * self.anchor_x),
            round(self.mascot.height() * self.anchor_y)
        )

        self.mascot.move(target - offset)

    def detach(self):
        self.handle = None
        self.corner = None
        self.mode = "none"

        self.mascot.send_behavior("edge('none')")

    def snap(self):
        if not self.config["enabled"]:
            return False

        position = self.seat_position()
        threshold = self.config["snap_distance"]

        candidates = []

        if self.config["title_bar_corners"]:
            for bounds in visible_windows():
                for corner in ("left", "right"):
                    target = self.corner_position(
                        bounds,
                        corner
                    )

                    if target is None:
                        continue

                    distance = math.hypot(
                        target.x() - position.x(),
                        target.y() - position.y()
                    )

                    if distance <= threshold:
                        candidates.append(
                            (
                                distance,
                                bounds.handle,
                                corner,
                                target
                            )
                        )

        if candidates:
            _, self.handle, self.corner, target = min(
                candidates,
                key=lambda item: item[0]
            )

            self.mode = "window"

            self.mascot.send_behavior("edge('top')")
            self.move_seat(target)

            return True

        screen = QApplication.screenAt(position)

        if screen is None:
            return False

        area = screen.availableGeometry()
        full = screen.geometry()

        if self.config["taskbar"]:
            if area.bottom() < full.bottom():
                if abs(position.y() - area.bottom()) <= threshold:
                    self.mode = "taskbar"

                    self.mascot.send_behavior("edge('top')")

                    self.move_seat(
                        QPoint(
                            position.x(),
                            area.bottom() + 1
                        )
                    )

                    return True

        if self.config["screen_edges"]:
            frame = self.mascot.frameGeometry()

            if abs(frame.left() - area.left()) <= threshold:
                self.mode = "left"

                self.mascot.move(
                    area.left(),
                    frame.top()
                )

                self.mascot.send_behavior("edge('left')")

                return True

            if abs(frame.right() - area.right()) <= threshold:
                self.mode = "right"

                self.mascot.move(
                    area.right() - frame.width() + 1,
                    frame.top()
                )

                self.mascot.send_behavior("edge('right')")

                return True

        self.detach()

        return False

    def update(self):
        if self.mode != "window":
            return

        bounds = window_bounds(self.handle)

        if bounds is None:
            self.detach()
            return

        if not self.config["follow_window"]:
            return

        target = self.corner_position(
            bounds,
            self.corner
        )

        if target is None:
            self.detach()
            return

        self.move_seat(target)


    def offset(self):
        return QPoint(
            round(self.mascot.width() * self.anchor_x),
            round(self.mascot.height() * self.anchor_y)
        )


    def valid_target(self, target):
        screen = QApplication.screenAt(target)

        if screen is None:
            return False

        area = screen.geometry()
        origin = target - self.offset()

        return (
            origin.x() >= area.left()
            and origin.y() >= area.top()
            and origin.x() + self.mascot.width()
                <= area.right() + 1
            and origin.y() + self.mascot.height()
                <= area.bottom() + 1
        )
