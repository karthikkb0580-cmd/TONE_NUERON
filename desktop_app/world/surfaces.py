from .geometry import Surface, subtract_interval


class SurfaceDiscovery:
    def __init__(self, config):
        self.config = config

    def taskbar_surface(self, window, monitor):
        bounds = window.bounds
        screen = monitor.bounds

        if bounds.visible_fraction(screen) < (
            self.config["minimum_taskbar_visibility"]
        ):
            return None

        visible = bounds.intersection(screen)

        if not visible:
            return None

        if bounds.width >= bounds.height:
            bottom = (
                abs(bounds.bottom - screen.bottom)
                <= abs(bounds.top - screen.top)
            )

            y = visible.top if bottom else visible.bottom

            points = (
                visible.left, y,
                visible.right, y
            )

        else:
            right = (
                abs(bounds.right - screen.right)
                <= abs(bounds.left - screen.left)
            )

            x = visible.left if right else visible.right

            points = (
                x, visible.top,
                x, visible.bottom
            )

        return Surface(
            f"taskbar:{window.handle}:{monitor.identifier}",
            "taskbar",
            *points,
            monitor.identifier,
            window.handle
        )

    def window_surfaces(self, window, monitor, higher):
        bounds = window.bounds
        screen = monitor.bounds

        if not screen.top <= bounds.top < screen.bottom:
            return []

        start = max(bounds.left, screen.left)
        end = min(bounds.right, screen.right)

        if end <= start:
            return []

        intervals = [(start, end)]

        if self.config["avoid_occluded_surfaces"]:
            for obstacle in higher:
                other = obstacle.bounds

                if other.top <= bounds.top < other.bottom:
                    intervals = subtract_interval(
                        intervals,
                        (other.left, other.right)
                    )

        margin = self.config["surface_margin"]
        minimum = self.config["minimum_surface_width"]

        result = []

        for index, (left, right) in enumerate(intervals):
            left += margin
            right -= margin

            if right - left < minimum:
                continue

            result.append(Surface(
                f"window:{window.handle}:{monitor.identifier}:{index}",
                "window_top",
                left,
                bounds.top,
                right,
                bounds.top,
                monitor.identifier,
                window.handle
            ))

        return result

    def screen_surfaces(self, monitor):
        b = monitor.bounds
        name = monitor.identifier

        return [
            Surface(
                f"{name}:left",
                "screen_left",
                b.left, b.top,
                b.left, b.bottom,
                name
            ),
            Surface(
                f"{name}:right",
                "screen_right",
                b.right, b.top,
                b.right, b.bottom,
                name
            ),
            Surface(
                f"{name}:bottom",
                "screen_bottom",
                b.left, b.bottom,
                b.right, b.bottom,
                name
            )
        ]

    def discover(self, monitors, windows):
        result = []

        for monitor in monitors:
            if self.config["detect_screen_edges"]:
                result.extend(
                    self.screen_surfaces(monitor)
                )

            for index, window in enumerate(windows):
                if window.taskbar:
                    if self.config["detect_taskbars"]:
                        surface = self.taskbar_surface(
                            window, monitor
                        )

                        if surface:
                            result.append(surface)

                elif self.config["detect_windows"]:
                    result.extend(
                        self.window_surfaces(
                            window,
                            monitor,
                            windows[:index]
                        )
                    )

        return result
