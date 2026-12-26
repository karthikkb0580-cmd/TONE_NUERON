import json
import time

from pathlib import Path
from dataclasses import dataclass

from .scanner import DesktopScanner
from .surfaces import SurfaceDiscovery


@dataclass(frozen=True)
class WorldSnapshot:
    timestamp: float
    monitors: tuple
    windows: tuple
    surfaces: tuple
    cursor: tuple | None


class DesktopWorld:
    def __init__(self):
        path = (
            Path(__file__).resolve().parents[1]
            / "config"
            / "world.json"
        )

        self.config = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

        self.scanner = DesktopScanner(self.config)
        self.discovery = SurfaceDiscovery(self.config)

        self.snapshot = None

    def refresh(self, force=False):
        now = time.monotonic()

        if (
            not force
            and self.snapshot
            and now - self.snapshot.timestamp <
            self.config["scan_interval_ms"] / 1000
        ):
            return self.snapshot

        monitors = self.scanner.monitors()
        windows = self.scanner.windows()

        surfaces = self.discovery.discover(
            monitors, windows
        )

        self.snapshot = WorldSnapshot(
            now,
            tuple(monitors),
            tuple(windows),
            tuple(surfaces),
            self.scanner.cursor()
        )

        return self.snapshot

    def nearest_surface(self, x, y, kinds=None):
        snapshot = self.refresh()

        candidates = [
            surface
            for surface in snapshot.surfaces
            if kinds is None or surface.kind in kinds
        ]

        return min(
            candidates,
            key=lambda surface: surface.distance(x, y),
            default=None
        )

    def surface_exists(self, identifier):
        return any(
            surface.identifier == identifier
            for surface in self.refresh().surfaces
        )

    def get_surface(self, identifier):
        return next((
            surface
            for surface in self.refresh().surfaces
            if surface.identifier == identifier
        ), None)

    def available_surfaces(self):
        return self.refresh().surfaces
