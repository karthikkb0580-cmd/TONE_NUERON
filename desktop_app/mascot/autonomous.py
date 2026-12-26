import time

from PySide6.QtCore import (
    QTimer,
    QPoint,
    QPropertyAnimation,
    QEasingCurve
)

from desktop_app.mascot.spatial_intelligence import (
    SpatialIntelligence
)

class AutonomousController:
    def __init__(self, mascot):
        self.mascot = mascot
        self.attachment = mascot.attachment

        self.spatial = SpatialIntelligence(
            mascot,
            self.attachment
        )

        self.config = self.spatial.config

        self.last_interaction = time.monotonic()
        self.last_rest = 0
        self.enabled = self.config["enabled"]

        self.moving = False
        self.pending_surface = None

        self.animation = QPropertyAnimation(
            mascot,
            b"pos",
            mascot
        )

        self.animation.setDuration(
            self.config["movement_duration_ms"]
        )

        self.animation.setEasingCurve(
            QEasingCurve.Type.InOutCubic
        )

        self.animation.finished.connect(
            self.finish_movement
        )

        self.timer = QTimer(mascot)

        self.timer.timeout.connect(self.tick)

        self.timer.start(
            self.config["scan_interval_ms"]
        )

    def interact(self):
        self.last_interaction = time.monotonic()

        if self.moving:
            self.cancel_movement()

    def cancel_movement(self):
        self.animation.stop()

        self.moving = False
        self.pending_surface = None

    def toggle(self):
        self.enabled = not self.enabled

        if not self.enabled:
            self.cancel_movement()

        self.last_interaction = time.monotonic()

        print("AUTONOMOUS:", self.enabled)

    def tick(self):
        if not self.enabled:
            return

        if not self.mascot.ready:
            return

        if self.moving:
            return

        if self.mascot.drag_offset is not None:
            return

        if self.attachment.mode != "none":
            return

        now = time.monotonic()

        idle = now - self.last_interaction

        required_idle = max(
            self.config["idle_before_exploration_seconds"],
            self.config["manual_position_cooldown_seconds"]
        )

        if idle < required_idle:
            return

        if (
            now - self.last_rest
            < self.config["minimum_rest_seconds"]
        ):
            return

        surface = self.spatial.choose()

        if surface is not None:
            self.approach(surface)

    def approach(self, surface):
        self.pending_surface = surface
        self.moving = True

        destination = (
            surface.target
            - self.attachment.offset()
        )

        self.animation.setStartValue(
            self.mascot.pos()
        )

        self.animation.setEndValue(destination)

        self.animation.start()

        print(
            "AUTONOMOUS: Approaching",
            surface.mode,
            surface.corner
        )

    def finish_movement(self):
        surface = self.pending_surface

        self.pending_surface = None
        self.moving = False

        if surface is None:
            return

        self.last_rest = time.monotonic()

        if not self.attachment.snap():
            self.last_interaction = time.monotonic()

            print(
                "AUTONOMOUS: Surface unavailable"
            )

            return

        print(
            "AUTONOMOUS: Resting",
            self.attachment.mode
        )

    def stop(self):
        self.enabled = False
        self.timer.stop()
        self.cancel_movement()
