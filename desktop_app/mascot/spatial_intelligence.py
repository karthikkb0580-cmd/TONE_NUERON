import math
import json

from pathlib import Path
from dataclasses import dataclass

from PySide6.QtCore import QPoint
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication

from desktop_app.mascot.window_edges import (
    visible_windows,
    taskbar_bounds
)

@dataclass
class RestingSurface:
    mode: str
    target: QPoint
    score: float
    handle: int | None = None
    corner: str | None = None

class SpatialIntelligence:
    def __init__(self, mascot, attachment):
        self.mascot = mascot
        self.attachment = attachment

        path = (
            Path(__file__).resolve().parents[1]
            / "config"
            / "autonomous.json"
        )

        self.config = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

    def distance(self, a, b):
        return math.hypot(
            a.x() - b.x(),
            a.y() - b.y()
        )

    def evaluate(
        self,
        mode,
        target,
        handle=None,
        corner=None
    ):
        if target is None:
            return None

        origin = self.attachment.seat_position()

        distance = self.distance(origin, target)

        radius = self.config["exploration_radius"]

        if distance > radius:
            return None

        if not self.attachment.valid_target(target):
            return None

        cursor = QCursor.pos()

        destination = target - self.attachment.offset()

        clearance = self.config["cursor_clearance"]

        if (
            destination.x() - clearance
            <= cursor.x()
            <= destination.x() + self.mascot.width() + clearance
            and
            destination.y() - clearance
            <= cursor.y()
            <= destination.y() + self.mascot.height() + clearance
        ):
            return None

        priority = {
            "window": 1.0,
            "taskbar": .85,
            "left": .65,
            "right": .65
        }.get(mode, .5)

        score = priority * 100 - distance * .25

        return RestingSurface(
            mode,
            target,
            score,
            handle,
            corner
        )

    def discover(self):
        candidates = []

        if not self.attachment.anchor_ready:
            return candidates

        screen = QApplication.screenAt(
            self.mascot.frameGeometry().center()
        )

        if screen is None:
            return candidates

        area = screen.geometry()
        seat = self.attachment.seat_position()

        if self.config["allow_title_bars"]:
            for bounds in visible_windows():
                for corner in ("left", "right"):
                    target = self.attachment.corner_position(
                        bounds,
                        corner
                    )

                    if target is None:
                        continue

                    if (
                        corner == "right"
                        and self.config["avoid_window_controls"]
                    ):
                        target.setX(target.x() - 90)

                    candidate = self.evaluate(
                        "window",
                        target,
                        bounds.handle,
                        corner
                    )

                    if candidate:
                        candidates.append(candidate)

        if self.config["allow_taskbar"]:
            bounds = taskbar_bounds()

            if bounds:
                top = self.attachment.logical_point(
                    bounds.left,
                    bounds.top
                )

                if top is not None:
                    candidate = self.evaluate(
                        "taskbar",
                        QPoint(seat.x(), top.y())
                    )

                    if candidate:
                        candidates.append(candidate)

        if self.config["allow_screen_edges"]:
            offset = self.attachment.offset()

            left = QPoint(
                area.left() + offset.x(),
                seat.y()
            )

            right = QPoint(
                area.right() + 1
                - self.mascot.width()
                + offset.x(),
                seat.y()
            )

            for mode, target in (
                ("left", left),
                ("right", right)
            ):
                candidate = self.evaluate(mode, target)

                if candidate:
                    candidates.append(candidate)

        return sorted(
            candidates,
            key=lambda item: item.score,
            reverse=True
        )

    def choose(self):
        candidates = self.discover()

        return candidates[0] if candidates else None
