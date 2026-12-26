from dataclasses import dataclass
from math import hypot


@dataclass(frozen=True)
class Rect:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self):
        return max(0, self.right - self.left)

    @property
    def height(self):
        return max(0, self.bottom - self.top)

    @property
    def area(self):
        return self.width * self.height

    @property
    def center(self):
        return (
            (self.left + self.right) / 2,
            (self.top + self.bottom) / 2
        )

    def contains(self, x, y):
        return (
            self.left <= x < self.right
            and self.top <= y < self.bottom
        )

    def intersection(self, other):
        result = Rect(
            max(self.left, other.left),
            max(self.top, other.top),
            min(self.right, other.right),
            min(self.bottom, other.bottom)
        )

        return result if result.area else None

    def visible_fraction(self, other):
        overlap = self.intersection(other)

        return overlap.area / self.area if overlap and self.area else 0


@dataclass(frozen=True)
class Surface:
    identifier: str
    kind: str
    x1: int
    y1: int
    x2: int
    y2: int
    monitor: str
    handle: int = 0

    @property
    def length(self):
        return hypot(
            self.x2 - self.x1,
            self.y2 - self.y1
        )

    @property
    def center(self):
        return (
            (self.x1 + self.x2) / 2,
            (self.y1 + self.y2) / 2
        )

    def distance(self, x, y):
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1

        denominator = dx * dx + dy * dy

        if not denominator:
            return hypot(x - self.x1, y - self.y1)

        t = max(0, min(1, (
            (x - self.x1) * dx +
            (y - self.y1) * dy
        ) / denominator))

        return hypot(
            x - self.x1 - t * dx,
            y - self.y1 - t * dy
        )


def subtract_interval(intervals, blocked):
    result = []

    for start, end in intervals:
        left, right = blocked

        if right <= start or left >= end:
            result.append((start, end))
            continue

        if left > start:
            result.append((start, min(left, end)))

        if right < end:
            result.append((max(right, start), end))

    return result
