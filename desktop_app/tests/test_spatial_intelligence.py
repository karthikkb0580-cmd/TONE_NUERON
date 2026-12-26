import unittest

from PySide6.QtCore import QPoint

from desktop_app.mascot.spatial_intelligence import (
    SpatialIntelligence,
    RestingSurface
)

class SpatialTests(unittest.TestCase):
    def test_distance(self):
        engine = SpatialIntelligence.__new__(
            SpatialIntelligence
        )

        result = engine.distance(
            QPoint(0, 0),
            QPoint(3, 4)
        )

        self.assertEqual(result, 5)

    def test_surface_ranking(self):
        surfaces = [
            RestingSurface(
                "left", QPoint(0, 0), 45
            ),
            RestingSurface(
                "window", QPoint(100, 100), 90
            ),
            RestingSurface(
                "taskbar", QPoint(50, 50), 70
            )
        ]

        surfaces.sort(
            key=lambda item: item.score,
            reverse=True
        )

        self.assertEqual(
            surfaces[0].mode,
            "window"
        )

    def test_no_available_surface(self):
        engine = SpatialIntelligence.__new__(
            SpatialIntelligence
        )

        engine.discover = lambda: []

        self.assertIsNone(engine.choose())

    def test_best_surface_selection(self):
        engine = SpatialIntelligence.__new__(
            SpatialIntelligence
        )

        surface = RestingSurface(
            "window",
            QPoint(100, 200),
            95
        )

        engine.discover = lambda: [surface]

        self.assertEqual(
            engine.choose(),
            surface
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
