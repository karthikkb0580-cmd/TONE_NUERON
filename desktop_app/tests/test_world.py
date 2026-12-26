import unittest

from desktop_app.world.geometry import (
    Rect,
    Surface,
    subtract_interval
)

from desktop_app.world.scanner import (
    Monitor,
    Window
)

from desktop_app.world.surfaces import SurfaceDiscovery


class WorldTests(unittest.TestCase):
    def setUp(self):
        self.config = {
            "minimum_taskbar_visibility": .5,
            "minimum_surface_width": 100,
            "surface_margin": 16,
            "avoid_occluded_surfaces": True,
            "detect_taskbars": True,
            "detect_windows": True,
            "detect_screen_edges": True
        }

        self.discovery = SurfaceDiscovery(self.config)

        self.monitor = Monitor(
            "DISPLAY1",
            Rect(0, 0, 1920, 1080),
            Rect(0, 0, 1920, 1032),
            True
        )

    def test_intersection(self):
        a = Rect(0, 0, 100, 100)
        b = Rect(50, 50, 150, 150)

        self.assertEqual(
            a.intersection(b).area, 2500
        )

    def test_surface_distance(self):
        surface = Surface(
            "test", "window_top",
            0, 100, 200, 100,
            "DISPLAY1"
        )

        self.assertEqual(
            surface.distance(100, 150), 50
        )

    def test_occlusion(self):
        self.assertEqual(
            subtract_interval(
                [(0, 1000)], (300, 700)
            ),
            [(0, 300), (700, 1000)]
        )

    def test_visible_taskbar(self):
        window = Window(
            1,
            Rect(0, 1032, 1920, 1080),
            "Shell_TrayWnd",
            100,
            False,
            True
        )

        surface = self.discovery.taskbar_surface(
            window, self.monitor
        )

        self.assertIsNotNone(surface)
        self.assertEqual(surface.y1, 1032)

    def test_hidden_taskbar(self):
        window = Window(
            1,
            Rect(0, 1078, 1920, 1138),
            "Shell_TrayWnd",
            100,
            False,
            True
        )

        self.assertIsNone(
            self.discovery.taskbar_surface(
                window, self.monitor
            )
        )

    def test_window_surface(self):
        window = Window(
            2,
            Rect(200, 300, 1000, 800),
            "Application",
            200,
            False,
            False
        )

        surfaces = self.discovery.window_surfaces(
            window, self.monitor, []
        )

        self.assertEqual(len(surfaces), 1)
        self.assertEqual(surfaces[0].y1, 300)

    def test_occluded_window(self):
        window = Window(
            2,
            Rect(200, 300, 1000, 800),
            "Application",
            200,
            False,
            False
        )

        obstacle = Window(
            3,
            Rect(400, 200, 700, 600),
            "Foreground",
            300,
            False,
            False
        )

        surfaces = self.discovery.window_surfaces(
            window,
            self.monitor,
            [obstacle]
        )

        self.assertEqual(len(surfaces), 2)

    def test_screen_edges(self):
        surfaces = self.discovery.screen_surfaces(
            self.monitor
        )

        self.assertEqual(len(surfaces), 3)

    def test_negative_monitor_coordinates(self):
        monitor = Monitor(
            "DISPLAY2",
            Rect(-1920, 0, 0, 1080),
            Rect(-1920, 0, 0, 1080),
            False
        )

        surfaces = self.discovery.screen_surfaces(
            monitor
        )

        self.assertEqual(surfaces[0].x1, -1920)


if __name__ == "__main__":
    unittest.main()
