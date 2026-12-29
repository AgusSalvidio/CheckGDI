"""Small helpers that every gauge style draws with: points on a circle, color blends and the scale numbers."""

import math

MAJOR_STEPS = 10  # the major ticks of every scale


def point(cx: float, cy: float, radius: float, angleDeg: float) -> tuple[float, float]:
    """The point at `angleDeg` of a circle (0° = 3 o'clock, clockwise)."""
    rad = math.radians(angleDeg)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)


def flat(points) -> list[float]:
    """The coordinates of the points one after the other, as a canvas takes them."""
    return [coord for each in points for coord in each]


def scaleNumber(gdiMax: int, step: int) -> str:
    """The number of a major tick, in thousands: whole when it is, with one decimal when not (1.4, 0.5)."""
    return f"{gdiMax * step / MAJOR_STEPS / 1000:.1f}".removesuffix(".0")


def hexToRgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def blend(colorA: str, colorB: str, t: float) -> str:
    """The color at `t` of the way (0 to 1) from the first to the second."""
    t = max(0.0, min(t, 1.0))
    return "#%02x%02x%02x" % tuple(int(a + (b - a) * t) for a, b in zip(hexToRgb(colorA), hexToRgb(colorB)))


def ringPiece(cx: float, cy: float, inner: float, outer: float, startDeg: float, endDeg: float,
              steps: int = 72) -> list[float]:
    """The outline of a piece of a ring between two radii and two angles."""
    angles = [startDeg + (endDeg - startDeg) * i / steps for i in range(steps + 1)]
    return flat(
        [point(cx, cy, outer, angle) for angle in angles] + [point(cx, cy, inner, angle) for angle in reversed(angles)]
    )


def _luminance(color: str) -> float:
    """How bright a color looks, from 0 (black) to 1 (white)."""
    red, green, blue = hexToRgb(color)
    return (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255


def legibleOn(background: str, preferred: str) -> str:
    """The preferred color for a text on that background, or near black or white where it could not be read."""
    if abs(_luminance(background) - _luminance(preferred)) >= 0.35:
        return preferred
    return "#111111" if _luminance(background) > 0.5 else "#ffffff"
