"""The needle styles: each one knows its name in the dialog and how to draw itself."""

import tkinter as tk
from dataclasses import dataclass

from src.ui.gauges.drawing import flat, point


@dataclass(frozen=True)
class NeedlePose:
    """Where a needle is: its pivot, the angle it points at, its length and how thick to draw it."""

    cx: float
    cy: float
    angle: float
    length: float
    thickness: float = 1.0

    def at(self, along: float, across: float = 0.0) -> tuple[float, float]:
        """The point `along` the needle from its pivot (negative = behind it), moved `across` to one side."""
        x, y = point(self.cx, self.cy, along, self.angle)
        return point(x, y, across, self.angle + 90)

    def blade(self, *widths: tuple[float, float]) -> list[float]:
        """The outline of a needle that has each half width at each distance along it."""
        side = [self.at(along, half) for along, half in widths]
        otherSide = [self.at(along, -half) for along, half in reversed(widths) if half]
        return flat(side + otherSide)


@dataclass(frozen=True)
class NeedleColors:
    needle: str
    tail: str
    accent: str
    stripe: str


class NeedleStyle:
    """A needle. To add one, write a subclass with its `draw` and list it in NEEDLE_STYLES."""

    key = ""
    label = ""

    def draw(self, canvas: tk.Canvas, pose: NeedlePose, colors: NeedleColors) -> None:
        raise NotImplementedError


class ClassicNeedle(NeedleStyle):
    """Tapered dagger blade with a counterweight tail — traditional analog tachometer needle."""

    key, label = "classic", "Classic"

    def draw(self, canvas, pose, colors):
        halfWidth = pose.length * 0.032 * pose.thickness
        canvas.create_polygon(*pose.blade((0, halfWidth), (pose.length, 0)), fill=colors.needle, outline="")
        canvas.create_line(
            *pose.at(0), *pose.at(-pose.length * 0.16), width=halfWidth * 1.4, fill=colors.tail, capstyle="round",
        )


class SportNeedle(NeedleStyle):
    """Two-tone racing blade: a flat parallel shaft with a bright wedge tip and a racing stripe."""

    key, label = "sport", "Sport"

    def draw(self, canvas, pose, colors):
        base, neck = pose.length * 0.1, pose.length * 0.66
        halfWidth = pose.length * 0.026 * pose.thickness
        canvas.create_polygon(*pose.blade((base, halfWidth), (neck, halfWidth)), fill=colors.needle, outline="")
        canvas.create_line(*pose.at(base), *pose.at(neck), width=1, fill=colors.stripe)
        canvas.create_polygon(*pose.blade((neck, halfWidth), (pose.length, 0)), fill=colors.accent, outline="")


class TwinNeedle(NeedleStyle):
    """Slim double-rail pointer that converges to a small diamond tip — modern instrument look."""

    key, label = "twin", "Twin rail"

    def draw(self, canvas, pose, colors):
        railOffset = pose.length * 0.05 * pose.thickness
        for across in (railOffset, -railOffset):
            canvas.create_line(
                *pose.at(pose.length * 0.14, across), *pose.at(pose.length),
                width=max(1, round(2 * pose.thickness)), fill=colors.needle, capstyle="round",
            )
        diamond = pose.length * 0.03 * pose.thickness
        canvas.create_polygon(
            *pose.blade((pose.length - diamond, diamond), (pose.length, 0)), fill=colors.accent, outline="",
        )


class LineNeedle(NeedleStyle):
    """Minimalist flat pointer: a thin line ending in a small accent dot."""

    key, label = "line", "Line"

    def draw(self, canvas, pose, colors):
        tipX, tipY = pose.at(pose.length)
        canvas.create_line(
            *pose.at(0), tipX, tipY, width=max(1, round(2 * pose.thickness)), fill=colors.needle, capstyle="round",
        )
        dot = pose.length * 0.045 * pose.thickness
        canvas.create_oval(tipX - dot, tipY - dot, tipX + dot, tipY + dot, fill=colors.accent, outline="")


class SlimNeedle(NeedleStyle):
    """Slender tapered blade with no counterweight tail — inspired by compact motorcycle-
    cluster tachometers (thin, high-contrast needle over a plain round hub)."""

    key, label = "slim", "Slim (moto)"

    def draw(self, canvas, pose, colors):
        halfWidth = pose.length * 0.018 * pose.thickness
        canvas.create_polygon(
            *pose.blade((-pose.length * 0.06, halfWidth), (pose.length, 0)), fill=colors.needle, outline="",
        )


class TippedNeedle(NeedleStyle):
    """Broad blade that ends in a tip of another color, with a wedge as counterweight — old TV race graphics."""

    key, label = "tipped", "Tipped"

    def draw(self, canvas, pose, colors):
        length, thickness = pose.length, pose.thickness
        neck, neckWidth = length * 0.7, length * 0.03 * thickness
        canvas.create_polygon(
            *pose.blade((-length * 0.11, length * 0.048 * thickness), (-length * 0.33, length * 0.096 * thickness)),
            fill=colors.tail, outline="",
        )
        canvas.create_polygon(
            *pose.blade((0, length * 0.06 * thickness), (neck, neckWidth)), fill=colors.needle, outline="",
        )
        canvas.create_polygon(
            *pose.blade((neck, neckWidth), (length, length * 0.012 * thickness)), fill=colors.accent, outline="",
        )


AUTO = ("auto", "Auto (style default)")  # each gauge style's own needle

NEEDLE_STYLES = (ClassicNeedle(), SportNeedle(), TwinNeedle(), LineNeedle(), SlimNeedle(), TippedNeedle())


def needleOf(key: str) -> NeedleStyle:
    """The needle with that key; an unknown one draws as the classic."""
    return next((needle for needle in NEEDLE_STYLES if needle.key == key), NEEDLE_STYLES[0])


def choices() -> tuple[tuple[str, str], ...]:
    """(key, label) pairs in the order the dialog lists them, "auto" first."""
    return (AUTO, *((needle.key, needle.label) for needle in NEEDLE_STYLES))
