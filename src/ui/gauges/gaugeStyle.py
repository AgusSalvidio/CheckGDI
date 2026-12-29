import tkinter as tk

from src.core.gaugeDesign import GaugeDesign
from src.ui.gauges.dialScale import DialScale
from src.ui.gauges.look import Look
from src.ui.needleStyles import NeedleColors, NeedlePose, needleOf
from src.ui.palette import (
    GAUGE_BEZEL_INNER, GAUGE_BEZEL_OUTER, GAUGE_FACE, GAUGE_HUB, GAUGE_HUB_RING, GAUGE_NEEDLE, GAUGE_NEEDLE_TAIL,
    GAUGE_NUMBER, GAUGE_TICK,
)

# The label of a scale whose numbers are in thousands. It names no unit, only the multiplier.
THOUSANDS_LABEL = "x1000"

# For the parts a style says nothing about (a bar has no hub, for instance).
_COMMON_COLORS = {
    "needleColor": GAUGE_NEEDLE, "numberColor": GAUGE_NUMBER, "dialColor": GAUGE_FACE, "tickColor": GAUGE_TICK,
    "bezelLightColor": GAUGE_BEZEL_OUTER, "bezelDarkColor": GAUGE_BEZEL_INNER,
    "hubRingColor": GAUGE_HUB_RING, "hubCapColor": GAUGE_HUB, "needleTailColor": GAUGE_NEEDLE_TAIL,
}


class GaugeStyle:
    """A gauge style: its name in the dialog, its own colors and font, and how it is drawn. To add one, write a
    subclass (or a spec, for a round dial with a bezel) and list it in gaugeStyles."""

    isRectangular = False  # a wide band, as opposed to a round dial

    def __init__(self, key: str, label: str, fontFamily: str, colors: dict[str, str | None]) -> None:
        """`colors` are the defaults of the design fields, by field name."""
        self.key = key
        self.label = label
        self.fontFamily = fontFamily
        self._colors = {**_COMMON_COLORS, **colors}

    def defaultColor(self, field: str) -> str | None:
        return self._colors.get(field)

    def draw(self, canvas: tk.Canvas, width: int, height: int, count: int, gdiMax: int, design: GaugeDesign) -> None:
        self._draw(canvas, width, height, count, gdiMax, Look(design, self))

    def _draw(self, canvas: tk.Canvas, width: int, height: int, count: int, gdiMax: int, look: Look) -> None:
        raise NotImplementedError

    # ── Texts every style has ─────────────────────────────────────────────────

    def _drawReadout(self, canvas: tk.Canvas, look: Look, x: float, y: float, count: int, size: float,
                     smallest: int, color: str | None = None) -> None:
        if look.design.showReadout:
            canvas.create_text(
                x, y, text=str(count), fill=color or look.color("numberColor"),
                font=(look.font(), max(int(size), smallest), "bold"), anchor="center",
            )

    def _drawLabel(self, canvas: tk.Canvas, look: Look, x: float, y: float, text: str, size: float,
                   *weight: str, **options) -> None:
        """`text` is the style's own label, for a design that doesn't choose one."""
        text = look.design.orDefault("labelText", text)
        if look.design.showLabel and text:
            canvas.create_text(
                x, y, text=text, fill=look.color("labelColor"),
                font=(look.labelFont(), max(int(size), 7), *weight), anchor="center", **options,
            )


class BandGauge(GaugeStyle):
    """A wide band over a flat background, with everything placed from its center."""

    isRectangular = True

    def _draw(self, canvas, width, height, count, gdiMax, look):
        cx, cy, halfWidth, halfHeight = width / 2, height / 2, width * 0.47, height * 0.47
        canvas.create_rectangle(
            cx - halfWidth, cy - halfHeight, cx + halfWidth, cy + halfHeight, fill=look.color("dialColor"), outline="",
        )
        self._drawBand(canvas, cx, cy, halfWidth, halfHeight, count, gdiMax, look)

    def _drawBand(self, canvas: tk.Canvas, cx: float, cy: float, halfWidth: float, halfHeight: float, count: int,
                  gdiMax: int, look: Look) -> None:
        raise NotImplementedError


class RoundGauge(GaugeStyle):
    """Always a perfect circle sized to the smaller dimension, never stretched into an ellipse, with a thin margin
    so it fills as much of that dimension as possible."""

    def _draw(self, canvas, width, height, count, gdiMax, look):
        self._drawDial(canvas, width / 2, height / 2, min(width, height) * 0.47, count, gdiMax, look)

    def _drawDial(self, canvas: tk.Canvas, cx: float, cy: float, radius: float, count: int, gdiMax: int,
                  look: Look) -> None:
        raise NotImplementedError

    def _drawNeedle(self, canvas: tk.Canvas, scale: DialScale, count: int, length: float, ownNeedle: str,
                    look: Look) -> None:
        """`ownNeedle` is the style's own needle, for a design that doesn't choose one."""
        needleOf(look.design.orDefault("needleStyle", ownNeedle)).draw(
            canvas, NeedlePose(scale.cx, scale.cy, scale.angleOf(count), length, look.design.needleThickness),
            NeedleColors(
                look.color("needleColor"), look.color("needleTailColor"), look.color("accentColor"),
                look.color("numberColor"),
            ),
        )
