import math
import tkinter as tk
from dataclasses import dataclass

from src.ui.gauges.dialScale import DialScale
from src.ui.gauges.drawing import MAJOR_STEPS, blend, flat, hexToRgb, point, scaleNumber
from src.ui.gauges.gaugeStyle import RoundGauge
from src.ui.gauges.look import Look
from src.ui.needleStyles import NeedleColors, NeedlePose, needleOf

GLOW_RINGS = 16
MINOR_DIVISIONS = 10  # each minor tick is 1/10th of a major step (100 GDIs when major = 1000)

# Design field -> the AnalogGaugeSpec attribute that holds each analog style's own default.
_COLOR_ATTRIBUTES = {
    "needleColor": "needleColor", "numberColor": "numberColor", "dialColor": "faceColor",
    "bezelLightColor": "bezelLight", "bezelDarkColor": "bezelDark", "tickColor": "tickColor",
    "hubRingColor": "hubRingColor", "hubCapColor": "hubCapColor", "glowColor": "glowColor",
    "needleTailColor": "needleTailColor", "innerRingColor": "innerRingColor",
}


@dataclass(frozen=True)
class AnalogGaugeSpec:
    """Every visual constant that differs between analog gauge styles (classic, retro, …). Adding a brand-new one
    is adding an entry to ANALOG_GAUGE_SPECS and listing it in gaugeStyles."""
    bezelLight: str
    bezelDark: str
    bezelRings: int
    faceRadiusRatio: float
    faceColor: str
    innerRingColor: str | None      # retro draws a thin ring just inside the face; classic doesn't
    tickColor: str
    numberColor: str
    fontFamily: str
    thinTicks: bool
    needleColor: str
    needleTailColor: str
    needleLengthRatio: float
    hubRingColor: str
    hubCapColor: str
    labelText: str
    labelYRatio: float
    labelFontRatio: float
    numberFontRatio: float = 0.13
    angleStart: float = 135.0  # where the minimum value sits (0°=3 o'clock, clockwise)
    angleSweep: float = 270.0  # total arc from minimum to maximum value
    # (inner, outer) radius ratios of the filled warn/critical sector behind the ticks; None = no sector.
    zoneSector: tuple[float, float] | None = None
    # Soft light behind the scale, strongest at the center; None = no glow. Radius as a ratio of the face.
    glowColor: str | None = None
    glowRadiusRatio: float = 0.9
    # Where a straight chord cuts the bottom of the dial, as a ratio of the face radius below the center; nothing is
    # drawn under it, and the bezel runs along it. None = a whole round dial.
    faceCut: float | None = None
    readoutYRatio: float = 0.45  # vertical position of the readout, as a ratio of the face radius below the center
    hubRadiusRatio: float = 0.1  # radius of the needle hub, as a ratio of the face radius
    needleStyle: str = "classic"  # the needle drawn while the design's needle style is "auto"


class DialShape:
    """The outline that every layer of an analog dial follows (bezel rings, face, glow): a whole circle, or one cut
    flat at the bottom by a straight chord, `cut` face radii below the center. Nothing is drawn under the chord."""

    def __init__(self, cx: float, cy: float, faceRadius: float, cut: float | None) -> None:
        self._cx = cx
        self._cy = cy
        self._faceRadius = faceRadius
        self._cut = cut

    def draw(self, canvas: tk.Canvas, radius: float, **options) -> None:
        if self._cut is None:
            cx, cy = self._cx, self._cy
            canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, **options)
            return
        # A polygon is filled black unless told otherwise; an oval is not filled.
        canvas.create_polygon(*self._outline(radius), **{"fill": "", **options})

    def _outline(self, radius: float, steps: int = 72) -> list[float]:
        """The arc above the chord. A ring past the face has its chord as much lower as it is wider, so the bezel
        is as thick along the cut as around the arc."""
        below = self._cut * self._faceRadius + max(radius - self._faceRadius, 0.0)
        edge = math.degrees(math.asin(max(-1.0, min(below / radius, 1.0))))
        start, sweep = 180 - edge, 180 + 2 * edge
        points = [point(self._cx, self._cy, radius, start + sweep * i / steps) for i in range(steps + 1)]
        return flat(points)


class AnalogGauge(RoundGauge):
    """A round dial with a bezel and a needle. Every one is drawn the same way, from its spec."""

    def __init__(self, key: str, label: str, spec: AnalogGaugeSpec) -> None:
        colors = {field: getattr(spec, attribute) for field, attribute in _COLOR_ATTRIBUTES.items()}
        super().__init__(key, label, spec.fontFamily, colors)
        self._spec = spec

    def _drawDial(self, canvas, cx, cy, radius, count, gdiMax, look):
        spec, design = self._spec, look.design
        faceRadius = radius * spec.faceRadiusRatio
        if spec.faceCut is not None:
            # A cut dial is shorter than it is wide: move it down so it stays centered in its space.
            cy += (radius - spec.faceCut * faceRadius - (radius - faceRadius)) / 2
        self._drawFace(canvas, DialShape(cx, cy, faceRadius, spec.faceCut), radius, faceRadius, look)

        scale = DialScale(cx, cy, faceRadius, gdiMax, spec.angleStart, spec.angleSweep)
        sectorShown = spec.zoneSector is not None and design.showZoneSector
        if sectorShown:
            self._drawZoneSector(canvas, scale, look)
        self._drawScale(canvas, scale, look, tintByZone=not sectorShown)

        self._drawLabel(
            canvas, look, cx, cy - faceRadius * spec.labelYRatio, spec.labelText, faceRadius * spec.labelFontRatio,
            "bold", justify="center",
        )
        # Drawn before the needle so the needle passes in front of it, not on top.
        self._drawReadout(
            canvas, look, cx, cy + faceRadius * spec.readoutYRatio, count, faceRadius * spec.numberFontRatio, 8,
        )
        needleOf(design.orDefault("needleStyle", spec.needleStyle)).draw(
            canvas,
            NeedlePose(cx, cy, scale.angleOf(count), faceRadius * spec.needleLengthRatio, design.needleThickness),
            NeedleColors(
                look.color("needleColor"), look.color("needleTailColor"), look.color("accentColor"),
                look.color("numberColor"),
            ),
        )
        self._drawHub(canvas, cx, cy, faceRadius * spec.hubRadiusRatio, look)

    # ── Face ──────────────────────────────────────────────────────────────────

    def _drawFace(self, canvas: tk.Canvas, shape: DialShape, radius: float, faceRadius: float, look: Look) -> None:
        # Bezel's inner edge must reach the face radius exactly, or a gap of canvas background shows through.
        self._drawMetalBezel(canvas, shape, radius, faceRadius, look)
        shape.draw(canvas, faceRadius, fill=look.color("dialColor"), outline="")
        glowColor = look.optionalColor("glowColor")
        if glowColor and look.design.showGlow:
            self._drawGlow(canvas, shape, faceRadius * self._spec.glowRadiusRatio, glowColor, look.color("dialColor"))
        innerRingColor = look.optionalColor("innerRingColor")
        if innerRingColor:
            shape.draw(canvas, faceRadius * 0.97, outline=innerRingColor, width=1)

    def _drawMetalBezel(self, canvas: tk.Canvas, shape: DialShape, outer: float, inner: float, look: Look) -> None:
        """Concentric shrinking rings interpolated between two tones — fakes a brushed-metal bezel.
        The highlight is pushed toward the outer rim and a crisp dark seam is added where the
        bezel meets the face, so it reads as a defined ring instead of a soft, undefined haze."""
        light, dark = look.color("bezelLightColor"), look.color("bezelDarkColor")
        rings = self._spec.bezelRings
        for i in range(rings):
            t = i / (rings - 1)
            shape.draw(canvas, outer - (outer - inner) * t, fill=blend(light, dark, t ** 1.6), outline="")
        seamColor = "#%02x%02x%02x" % tuple(int(tone * 0.45) for tone in hexToRgb(dark))
        shape.draw(canvas, inner, outline=seamColor, width=max(1, round(inner * 0.012)))

    def _drawGlow(self, canvas: tk.Canvas, shape: DialShape, radius: float, glowColor: str, faceColor: str) -> None:
        """tkinter has no gradients or transparency, so the glow is concentric discs that go from the face
        color at the edge to the glow color at the center, like the metal bezel."""
        for i in range(GLOW_RINGS):
            shape.draw(
                canvas, radius * (1 - i / GLOW_RINGS), fill=blend(faceColor, glowColor, ((i + 1) / GLOW_RINGS) ** 2),
                outline="",
            )

    # ── Scale ─────────────────────────────────────────────────────────────────

    def _drawZoneSector(self, canvas: tk.Canvas, scale: DialScale, look: Look) -> None:
        """Fills the critical zone of the scale as a wedge (inner ratio 0) or a band, so the dangerous part of
        the dial reads at a glance, like the red sector of a tachometer."""
        inner, outer = self._spec.zoneSector
        start = look.design.zones.criticalThreshold
        if start >= scale.gdiMax:
            return
        points = scale.arc(start, scale.gdiMax, outer)
        points += reversed(scale.arc(start, scale.gdiMax, inner)) if inner > 0 else [(scale.cx, scale.cy)]
        canvas.create_polygon(*flat(points), fill=look.zoneColor(start), outline="")

    def _drawScale(self, canvas: tk.Canvas, scale: DialScale, look: Look, tintByZone: bool) -> None:
        """The numbers and ticks. Without `tintByZone` (the sector shows the zones) a multicolor tick keeps the
        style's own color; in mono mode every tick takes the accent."""
        def drawTick(value: float, color: str, inner: float, width: int) -> None:
            tinted = look.zoneColor(value, color) if tintByZone or look.isMono() else color
            canvas.create_line(*scale.at(value, 0.98), *scale.at(value, inner), width=width, fill=tinted)

        for step in range(MAJOR_STEPS + 1):
            value = scale.majorValue(step)
            if look.design.showTicks:
                drawTick(value, look.color("majorTickColor"), 0.86, 2 if self._spec.thinTicks else 3)
            if look.design.showNumbers:
                canvas.create_text(
                    *scale.at(value, 0.75), text=scaleNumber(scale.gdiMax, step), fill=look.color("numberColor"),
                    font=(look.font(), max(int(scale.radius * 0.15), 8), "bold"), anchor="center",
                )
            if look.design.showTicks and step < MAJOR_STEPS:
                span = scale.majorValue(step + 1) - value
                for minor in range(1, MINOR_DIVISIONS):
                    drawTick(value + span * minor / MINOR_DIVISIONS, look.color("tickColor"), 0.92, 1)

    # ── Hub ───────────────────────────────────────────────────────────────────

    def _drawHub(self, canvas: tk.Canvas, cx: float, cy: float, radius: float, look: Look) -> None:
        """A ring with a flat screw head in the middle, with a slot across it."""
        screw = radius * 0.55
        for r, color in ((radius, look.color("hubRingColor")), (screw, look.color("hubCapColor"))):
            canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline="")
        canvas.create_line(cx - screw * 0.7, cy, cx + screw * 0.7, cy, fill=look.color("dialColor"), width=1)
