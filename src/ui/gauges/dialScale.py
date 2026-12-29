from dataclasses import dataclass

from src.ui.gauges.drawing import MAJOR_STEPS, point


@dataclass(frozen=True)
class DialScale:
    """The scale of a round dial: which angle each value sits at. By default it goes clockwise from bottom-left
    (135°) through the top to bottom-right (405° = 45°), like a classic automotive RPM dial."""

    cx: float
    cy: float
    radius: float
    gdiMax: int
    start: float = 135.0  # where 0 sits (0° = 3 o'clock, clockwise)
    sweep: float = 270.0  # from 0 to the maximum; negative = counter-clockwise

    def angleOf(self, value: float) -> float:
        return self.start + max(0.0, min(value / self.gdiMax, 1.0)) * self.sweep

    def at(self, value: float, ratio: float) -> tuple[float, float]:
        """The point of a value, `ratio` radii away from the center."""
        return point(self.cx, self.cy, self.radius * ratio, self.angleOf(value))

    def arc(self, fromValue: float, toValue: float, ratio: float, steps: int = 24) -> list[tuple[float, float]]:
        """The points of the arc between two values, `ratio` radii away from the center."""
        return [self.at(fromValue + (toValue - fromValue) * i / steps, ratio) for i in range(steps + 1)]

    def majorValue(self, step: int) -> int:
        return self.gdiMax * step // MAJOR_STEPS
