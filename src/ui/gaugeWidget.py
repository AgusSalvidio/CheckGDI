import math
from dataclasses import dataclass
import tkinter as tk

from src.ui.palette import (
    GAUGE_FACE, GAUGE_BEZEL_OUTER, GAUGE_BEZEL_INNER,
    GAUGE_TICK, GAUGE_NUMBER, GAUGE_HUB, GAUGE_HUB_RING,
    GAUGE_NEEDLE, GAUGE_NEEDLE_TAIL, GAUGE_NEEDLE_ACCENT,
    GAUGE_RETRO_FACE, GAUGE_RETRO_BEZEL, GAUGE_RETRO_TICK, GAUGE_RETRO_NUMBER, GAUGE_RETRO_NEEDLE,
    GAUGE_VEGLIA_FACE, GAUGE_VEGLIA_BEZEL, GAUGE_VEGLIA_TICK, GAUGE_VEGLIA_NUMBER, GAUGE_VEGLIA_NEEDLE,
    GAUGE_FERRARI_FACE, GAUGE_FERRARI_TICK, GAUGE_FERRARI_NUMBER, GAUGE_FERRARI_NEEDLE,
    GAUGE_ASTON_FACE, GAUGE_ASTON_BEZEL_LIGHT, GAUGE_ASTON_BEZEL_DARK, GAUGE_ASTON_TICK,
    GAUGE_ASTON_NUMBER, GAUGE_ASTON_NEEDLE,
    GAUGE_JDM_BG, GAUGE_JDM_BAR_LIT, GAUGE_JDM_BAR_UNLIT, GAUGE_JDM_NUMBER,
    GAUGE_TELEMETRY_BG, GAUGE_TELEMETRY_BAR_LOW, GAUGE_TELEMETRY_BAR_MID, GAUGE_TELEMETRY_BAR_HIGH,
    GAUGE_TELEMETRY_BAR_UNLIT, GAUGE_TELEMETRY_LED_ON, GAUGE_TELEMETRY_LED_OFF, GAUGE_TELEMETRY_NUMBER,
    GAUGE_DIGITAL_BG, GAUGE_DIGITAL_TRACK, GAUGE_DIGITAL_LABEL,
    GAUGE_COMPACT_FACE, GAUGE_COMPACT_BEZEL_LIGHT, GAUGE_COMPACT_BEZEL_DARK, GAUGE_COMPACT_TICK,
    GAUGE_COMPACT_NUMBER, GAUGE_COMPACT_NEEDLE, GAUGE_COMPACT_GLOW, GAUGE_COMPACT_HUB,
    GAUGE_COMPACT_HUB_RING, GAUGE_COMPACT_MAJOR_TICK,
    GAUGE_AMERICAN_FACE, GAUGE_AMERICAN_BEZEL_LIGHT, GAUGE_AMERICAN_BEZEL_DARK, GAUGE_AMERICAN_TICK,
    GAUGE_AMERICAN_NUMBER, GAUGE_AMERICAN_NEEDLE, GAUGE_AMERICAN_HUB,
    GAUGE_AMBER_FACE, GAUGE_AMBER_BEZEL_LIGHT, GAUGE_AMBER_BEZEL_DARK, GAUGE_AMBER_TICK,
    GAUGE_AMBER_NUMBER, GAUGE_AMBER_NEEDLE, GAUGE_AMBER_GLOW, GAUGE_AMBER_HUB,
    GAUGE_GERMAN_FACE, GAUGE_GERMAN_BEZEL_LIGHT, GAUGE_GERMAN_BEZEL_DARK, GAUGE_GERMAN_TICK,
    GAUGE_GERMAN_NUMBER, GAUGE_GERMAN_NEEDLE, GAUGE_GERMAN_HUB,
)
from src.core.gaugeDesign import GaugeDesign
from src.core.zones import Zones
from src.ui import gaugeStyles
from src.ui.reusingCanvas import ReusingCanvas

# Sweep goes clockwise from bottom-left (135°) through the top to bottom-right (405°=45°),
# matching a classic automotive RPM dial.
ANGLE_START = 135.0
ANGLE_SWEEP = 270.0

GLOW_RINGS = 16
DEFAULT_MAJOR_STEPS = 10
JDM_MAJOR_STEPS = 9


# ── Geometry helpers ─────────────────────────────────────────────────────────────

def _point(cx: float, cy: float, radius: float, angleDeg: float) -> tuple[float, float]:
    rad = math.radians(angleDeg)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)


def _angleFor(pct: float, angleStart: float = ANGLE_START, angleSweep: float = ANGLE_SWEEP) -> float:
    return angleStart + max(0.0, min(pct, 1.0)) * angleSweep


def _scaleNumber(gdiMax: int, step: int, steps: int) -> str:
    """The number of a major tick, in thousands: whole when it is, with one decimal when not (1.4, 0.5)."""
    text = f"{gdiMax * step / steps / 1000:.1f}"
    return text.removesuffix(".0")


def _hexToRgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def _drawArcBand(canvas: tk.Canvas, cx: float, cy: float, radius: float, width: float,
                  startPct: float, endPct: float, color: str, steps: int = 24) -> None:
    if endPct <= startPct:
        return
    a0, a1 = _angleFor(startPct), _angleFor(endPct)
    points = [_point(cx, cy, radius, a0 + (a1 - a0) * i / steps) for i in range(steps + 1)]
    flat = [coord for point in points for coord in point]
    canvas.create_line(*flat, width=width, fill=color, capstyle="round", joinstyle="round")


def _drawMetalBezel(canvas: tk.Canvas, shape: "DialShape", outerRadius: float, innerRadius: float,
                      lightColor: str, darkColor: str, rings: int = 14) -> None:
    """Concentric shrinking rings interpolated between two tones — fakes a brushed-metal bezel.
    The highlight is pushed toward the outer rim and a crisp dark seam is added where the
    bezel meets the face, so it reads as a defined ring instead of a soft, undefined haze."""
    lr, lg, lb = _hexToRgb(lightColor)
    dr, dg, db = _hexToRgb(darkColor)
    for i in range(rings):
        t = i / (rings - 1)
        eased = t ** 1.6
        r = outerRadius - (outerRadius - innerRadius) * t
        color = "#%02x%02x%02x" % (
            int(lr + (dr - lr) * eased), int(lg + (dg - lg) * eased), int(lb + (db - lb) * eased),
        )
        shape.draw(canvas, r, fill=color, outline="")

    seamWidth = max(1, round(innerRadius * 0.012))
    seamColor = "#%02x%02x%02x" % (int(dr * 0.45), int(dg * 0.45), int(db * 0.45))
    shape.draw(canvas, innerRadius, outline=seamColor, width=seamWidth)



def _drawHub(canvas: tk.Canvas, cx: float, cy: float, hubRadius: float, style: str,
              ringColor: str, capColor: str, slotColor: str) -> None:
    """A ring with a cap in the middle: a flat screw head with a slot ("screw"), or a shaded metal dome ("dome")."""
    canvas.create_oval(
        cx - hubRadius, cy - hubRadius, cx + hubRadius, cy + hubRadius,
        fill=ringColor, outline="",
    )
    if style == "dome":
        _drawDomeCap(canvas, cx, cy, hubRadius * 0.62, capColor)
        return
    screwRadius = hubRadius * 0.55
    canvas.create_oval(
        cx - screwRadius, cy - screwRadius, cx + screwRadius, cy + screwRadius,
        fill=capColor, outline="",
    )
    canvas.create_line(cx - screwRadius * 0.7, cy, cx + screwRadius * 0.7, cy, fill=slotColor, width=1)


def _drawDomeCap(canvas: tk.Canvas, cx: float, cy: float, radius: float, color: str, discs: int = 7) -> None:
    """Shrinking discs from a shaded edge to the cap color, each a little higher and to the left, so the
    light seems to hit a dome from the top-left."""
    shade = _blendRgb(color, "#000000", 0.55)
    for i in range(discs):
        t = i / (discs - 1)
        r = radius * (1 - 0.6 * t)
        x, y = cx - radius * 0.22 * t, cy - radius * 0.22 * t
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=_blendRgb(shade, color, t), outline="")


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
        points = [_point(self._cx, self._cy, radius, start + sweep * i / steps) for i in range(steps + 1)]
        return [coord for point in points for coord in point]


def _drawGlow(canvas: tk.Canvas, shape: DialShape, radius: float, glowColor: str, faceColor: str) -> None:
    """tkinter has no gradients or transparency, so the glow is concentric discs that go from the face
    color at the edge to the glow color at the center, like the metal bezel."""
    for i in range(GLOW_RINGS):
        t = (i + 1) / GLOW_RINGS
        r = radius * (1 - i / GLOW_RINGS)
        shape.draw(canvas, r, fill=_blendRgb(faceColor, glowColor, t ** 2), outline="")


def _drawZoneSector(canvas: tk.Canvas, cx: float, cy: float, faceRadius: float, gdiMax: int,
                     sector: tuple[float, float], design: GaugeDesign, accentColor: str,
                     angleStart: float, angleSweep: float, steps: int = 24) -> None:
    """Fills the critical zone of the scale as a wedge (inner ratio 0) or a band, so the dangerous part of
    the dial reads at a glance, like the red sector of a tachometer. In mono mode it takes the accent color."""
    zones = design.zones
    color = accentColor if design.zoneMode == "mono" else zones.criticalColor
    innerRatio, outerRatio = sector
    startPct = max(0.0, min(zones.criticalThreshold / gdiMax, 1.0))
    if startPct >= 1.0:
        return
    angles = [_angleFor(startPct + (1.0 - startPct) * i / steps, angleStart, angleSweep) for i in range(steps + 1)]
    points = [_point(cx, cy, faceRadius * outerRatio, angle) for angle in angles]
    points += [_point(cx, cy, faceRadius * innerRatio, angle) for angle in reversed(angles)] if innerRatio > 0 else [(cx, cy)]
    canvas.create_polygon(*[coord for point in points for coord in point], fill=color, outline="")


def _tickZoneColor(value: float, baseColor: str, zones: Zones, zoneMode: str, accentColor: str,
                    tintByZone: bool = True) -> str:
    """Picks a tick's color: the profile's warn/critical zone colors ("multicolor") over the
    style's own tick color, or every single tick across the whole face in one accent tone
    ("mono", BMW-style single-color dial). Without `tintByZone` (something else shows the zones),
    a multicolor tick keeps the style's own color."""
    if zoneMode == "mono":
        return accentColor
    return zones.colorFor(value, safeColor=baseColor) if tintByZone else baseColor


def _drawTicksAndNumbers(canvas: tk.Canvas, cx: float, cy: float, faceRadius: float, gdiMax: int,
                           tickColor: str, numberColor: str, fontFamily: str, design: GaugeDesign,
                           thin: bool = False, accentColor: str = "",
                           angleStart: float = ANGLE_START, angleSweep: float = ANGLE_SWEEP,
                           tintByZone: bool = True, majorTickColor: str = "") -> None:
    zones, zoneMode = design.zones, design.zoneMode
    steps = design.majorSteps or DEFAULT_MAJOR_STEPS
    minorDivisions = 10  # each minor tick is 1/10th of a major step (100 GDIs when major = 1000)
    majorWidth = 2 if thin else 3
    for step in range(steps + 1):
        tick = gdiMax * step // steps
        pct = tick / gdiMax
        angle = _angleFor(pct, angleStart, angleSweep)
        if design.showTicks:
            color = _tickZoneColor(tick, majorTickColor or tickColor, zones, zoneMode, accentColor, tintByZone)
            outer = _point(cx, cy, faceRadius * 0.98, angle)
            inner = _point(cx, cy, faceRadius * 0.86, angle)
            canvas.create_line(*outer, *inner, width=majorWidth, fill=color)

        if design.showNumbers:
            labelPoint = _point(cx, cy, faceRadius * 0.75, angle)
            canvas.create_text(
                *labelPoint, text=_scaleNumber(gdiMax, step, steps),
                fill=numberColor, font=(fontFamily, max(int(faceRadius * 0.15), 8), "bold"), anchor="center",
            )

        if design.showTicks and step < steps:
            majorSpan = gdiMax * (step + 1) // steps - tick
            for m in range(1, minorDivisions):
                minorValue = tick + majorSpan * m / minorDivisions
                minorPct = minorValue / gdiMax
                mAngle = _angleFor(minorPct, angleStart, angleSweep)
                mColor = _tickZoneColor(minorValue, tickColor, zones, zoneMode, accentColor, tintByZone)
                mOuter = _point(cx, cy, faceRadius * 0.98, mAngle)
                mInner = _point(cx, cy, faceRadius * 0.92, mAngle)
                canvas.create_line(*mOuter, *mInner, width=1, fill=mColor)


# ── Needle styles ────────────────────────────────────────────────────────────────

def _drawNeedleClassic(canvas: tk.Canvas, cx: float, cy: float, angleDeg: float, length: float,
                         needleColor: str, tailColor: str, accentColor: str, stripeColor: str,
                         thickness: float = 1.0) -> None:
    """Tapered dagger blade with a counterweight tail — traditional analog tachometer needle."""
    tipX, tipY = _point(cx, cy, length, angleDeg)
    baseWidth = length * 0.032 * thickness
    perp = math.radians(angleDeg + 90)
    dx, dy = math.cos(perp) * baseWidth, math.sin(perp) * baseWidth

    canvas.create_polygon(
        cx + dx, cy + dy, tipX, tipY, cx - dx, cy - dy,
        fill=needleColor, outline="",
    )
    tailX, tailY = _point(cx, cy, length * 0.16, angleDeg + 180)
    canvas.create_line(cx, cy, tailX, tailY, width=baseWidth * 1.4, fill=tailColor, capstyle="round")


def _drawNeedleSport(canvas: tk.Canvas, cx: float, cy: float, angleDeg: float, length: float,
                      needleColor: str, tailColor: str, accentColor: str, stripeColor: str, thickness: float = 1.0) -> None:
    """Two-tone racing blade: a flat parallel shaft with a bright wedge tip and a racing stripe."""
    shaftStart, shaftEnd = length * 0.1, length * 0.66
    halfWidth = length * 0.026 * thickness
    perp = math.radians(angleDeg + 90)
    dx, dy = math.cos(perp) * halfWidth, math.sin(perp) * halfWidth

    shaftBase = _point(cx, cy, shaftStart, angleDeg)
    shaftTip = _point(cx, cy, shaftEnd, angleDeg)
    canvas.create_polygon(
        shaftBase[0] + dx, shaftBase[1] + dy, shaftTip[0] + dx, shaftTip[1] + dy,
        shaftTip[0] - dx, shaftTip[1] - dy, shaftBase[0] - dx, shaftBase[1] - dy,
        fill=needleColor, outline="",
    )
    canvas.create_line(*shaftBase, *shaftTip, width=1, fill=stripeColor)

    tip = _point(cx, cy, length, angleDeg)
    canvas.create_polygon(
        shaftTip[0] + dx, shaftTip[1] + dy, tip[0], tip[1], shaftTip[0] - dx, shaftTip[1] - dy,
        fill=accentColor, outline="",
    )


def _drawNeedleTwin(canvas: tk.Canvas, cx: float, cy: float, angleDeg: float, length: float,
                     needleColor: str, tailColor: str, accentColor: str, stripeColor: str, thickness: float = 1.0) -> None:
    """Slim double-rail pointer that converges to a small diamond tip — modern instrument look."""
    railOffset = length * 0.05 * thickness
    baseRadius = length * 0.14
    perp = math.radians(angleDeg + 90)
    dx, dy = math.cos(perp) * railOffset, math.sin(perp) * railOffset
    lineWidth = max(1, round(2 * thickness))

    base = _point(cx, cy, baseRadius, angleDeg)
    tip = _point(cx, cy, length, angleDeg)
    canvas.create_line(base[0] + dx, base[1] + dy, tip[0], tip[1], width=lineWidth, fill=needleColor, capstyle="round")
    canvas.create_line(base[0] - dx, base[1] - dy, tip[0], tip[1], width=lineWidth, fill=needleColor, capstyle="round")

    diamond = length * 0.03 * thickness
    back = _point(cx, cy, length - diamond, angleDeg)
    dTipX, dTipY = math.cos(perp) * diamond, math.sin(perp) * diamond
    canvas.create_polygon(
        back[0] + dTipX, back[1] + dTipY, tip[0], tip[1], back[0] - dTipX, back[1] - dTipY,
        fill=accentColor, outline="",
    )


def _drawNeedleLine(canvas: tk.Canvas, cx: float, cy: float, angleDeg: float, length: float,
                     needleColor: str, tailColor: str, accentColor: str, stripeColor: str, thickness: float = 1.0) -> None:
    """Minimalist flat pointer: a thin line ending in a small accent dot."""
    tipX, tipY = _point(cx, cy, length, angleDeg)
    lineWidth = max(1, round(2 * thickness))
    canvas.create_line(cx, cy, tipX, tipY, width=lineWidth, fill=needleColor, capstyle="round")
    dotRadius = length * 0.045 * thickness
    canvas.create_oval(
        tipX - dotRadius, tipY - dotRadius, tipX + dotRadius, tipY + dotRadius,
        fill=accentColor, outline="",
    )


def _drawNeedleSlim(canvas: tk.Canvas, cx: float, cy: float, angleDeg: float, length: float,
                     needleColor: str, tailColor: str, accentColor: str, stripeColor: str, thickness: float = 1.0) -> None:
    """Slender tapered blade with no counterweight tail — inspired by compact motorcycle-
    cluster tachometers (thin, high-contrast needle over a plain round hub)."""
    tipX, tipY = _point(cx, cy, length, angleDeg)
    baseWidth = length * 0.018 * thickness
    perp = math.radians(angleDeg + 90)
    dx, dy = math.cos(perp) * baseWidth, math.sin(perp) * baseWidth
    baseX, baseY = _point(cx, cy, length * 0.06, angleDeg + 180)
    canvas.create_polygon(
        baseX + dx, baseY + dy, tipX, tipY, baseX - dx, baseY - dy,
        fill=needleColor, outline="",
    )


# Every needle drawer shares the same signature, so adding a new style is a one-line addition.
_NEEDLE_DRAWERS = {
    "classic": _drawNeedleClassic,
    "sport": _drawNeedleSport,
    "twin": _drawNeedleTwin,
    "line": _drawNeedleLine,
    "slim": _drawNeedleSlim,
}


def _drawNeedle(canvas: tk.Canvas, cx: float, cy: float, angleDeg: float, length: float,
                 style: str, needleColor: str, tailColor: str, accentColor: str, stripeColor: str,
                 thickness: float = 1.0) -> None:
    drawer = _NEEDLE_DRAWERS.get(style, _drawNeedleClassic)
    drawer(canvas, cx, cy, angleDeg, length, needleColor, tailColor, accentColor, stripeColor, thickness)


# ── Analog gauge styles (classic / retro share one renderer, driven by a spec) ──────

# The label of a scale whose numbers are in thousands. It names no unit, only the multiplier.
THOUSANDS_LABEL = "x1000"


@dataclass(frozen=True)
class AnalogGaugeSpec:
    """Every visual constant that differs between analog gauge styles (classic, retro, …).
    Adding a brand-new analog style is just adding one more entry to ANALOG_GAUGE_SPECS."""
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
    angleStart: float = ANGLE_START  # where the minimum value sits (0°=3 o'clock, clockwise)
    angleSweep: float = ANGLE_SWEEP  # total arc from minimum to maximum value
    # (inner, outer) radius ratios of the filled warn/critical sector behind the ticks; None = no sector.
    zoneSector: tuple[float, float] | None = None
    # Soft light behind the scale, strongest at the center; None = no glow. Radius as a ratio of the face.
    glowColor: str | None = None
    glowRadiusRatio: float = 0.9
    # Where a straight chord cuts the bottom of the dial, as a ratio of the face radius below the center; nothing is
    # drawn under it, and the bezel runs along it. None = a whole round dial.
    faceCut: float | None = None
    readoutYRatio: float = 0.45  # vertical position of the readout, as a ratio of the face radius below the center
    majorTickColor: str | None = None  # None = the same as the other ticks
    hubRadiusRatio: float = 0.1  # radius of the needle hub, as a ratio of the face radius
    hubStyle: str = "screw"  # "screw" (flat cap with a slot) or "dome" (shaded metal dome)
    needleStyle: str = "classic"  # the needle drawn while the design's needle style is "auto"


ANALOG_GAUGE_SPECS: dict[str, AnalogGaugeSpec] = {
    "classic": AnalogGaugeSpec(
        bezelLight=GAUGE_BEZEL_OUTER, bezelDark=GAUGE_BEZEL_INNER, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_FACE, innerRingColor=None,
        tickColor=GAUGE_TICK, numberColor=GAUGE_NUMBER, fontFamily="Consolas", thinTicks=False,
        needleColor=GAUGE_NEEDLE, needleTailColor=GAUGE_NEEDLE_TAIL, needleLengthRatio=0.98,
        hubRingColor=GAUGE_HUB_RING, hubCapColor=GAUGE_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.26, labelFontRatio=0.09, numberFontRatio=0.13,
    ),
    "retro": AnalogGaugeSpec(
        bezelLight="#f2ecd8", bezelDark=GAUGE_RETRO_BEZEL, bezelRings=10,
        faceRadiusRatio=0.95, faceColor=GAUGE_RETRO_FACE, innerRingColor=GAUGE_RETRO_TICK,
        tickColor=GAUGE_RETRO_TICK, numberColor=GAUGE_RETRO_NUMBER, fontFamily="Georgia", thinTicks=True,
        needleColor=GAUGE_RETRO_NEEDLE, needleTailColor=GAUGE_RETRO_TICK, needleLengthRatio=0.98,
        hubRingColor=GAUGE_RETRO_BEZEL, hubCapColor=GAUGE_RETRO_TICK,
        labelText=THOUSANDS_LABEL, labelYRatio=0.24, labelFontRatio=0.08, numberFontRatio=0.12,
    ),
    "veglia": AnalogGaugeSpec(
        bezelLight=GAUGE_VEGLIA_BEZEL, bezelDark=GAUGE_BEZEL_INNER, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_VEGLIA_FACE, innerRingColor=GAUGE_VEGLIA_TICK,
        tickColor=GAUGE_VEGLIA_TICK, numberColor=GAUGE_VEGLIA_NUMBER, fontFamily="Bahnschrift", thinTicks=True,
        needleColor=GAUGE_VEGLIA_NEEDLE, needleTailColor=GAUGE_VEGLIA_TICK, needleLengthRatio=0.98,
        hubRingColor=GAUGE_VEGLIA_TICK, hubCapColor=GAUGE_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.30, labelFontRatio=0.075, numberFontRatio=0.12,
        # Same 270° sweep as classic, but rotated so 0 sits at 3 o'clock (gap moves to top-right).
        angleStart=0.0, angleSweep=270.0,
    ),
    "ferrari": AnalogGaugeSpec(
        bezelLight=GAUGE_BEZEL_OUTER, bezelDark=GAUGE_BEZEL_INNER, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_FERRARI_FACE, innerRingColor=None,
        tickColor=GAUGE_FERRARI_TICK, numberColor=GAUGE_FERRARI_NUMBER, fontFamily="Arial Black", thinTicks=False,
        needleColor=GAUGE_FERRARI_NEEDLE, needleTailColor=GAUGE_FERRARI_NEEDLE, needleLengthRatio=0.98,
        hubRingColor=GAUGE_HUB_RING, hubCapColor=GAUGE_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.20, labelFontRatio=0.07, numberFontRatio=0.12,
        # Wider sweep than classic, 0 sits exactly at 6 o'clock (dead-bottom).
        angleStart=90.0, angleSweep=280.0,
    ),
    "aston": AnalogGaugeSpec(
        bezelLight=GAUGE_ASTON_BEZEL_LIGHT, bezelDark=GAUGE_ASTON_BEZEL_DARK, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_ASTON_FACE, innerRingColor=GAUGE_ASTON_BEZEL_DARK,
        tickColor=GAUGE_ASTON_TICK, numberColor=GAUGE_ASTON_NUMBER, fontFamily="Trebuchet MS", thinTicks=True,
        needleColor=GAUGE_ASTON_NEEDLE, needleTailColor=GAUGE_ASTON_NEEDLE, needleLengthRatio=0.98,
        hubRingColor=GAUGE_ASTON_BEZEL_LIGHT, hubCapColor="#1c1c1e",
        labelText="X1000", labelYRatio=0.28, labelFontRatio=0.065, numberFontRatio=0.12,
        # Reference dial sweeps counter-clockwise (numbers increase to the left of the gap).
        angleStart=135.0, angleSweep=-270.0,
    ),
    "compact": AnalogGaugeSpec(
        bezelLight=GAUGE_COMPACT_BEZEL_LIGHT, bezelDark=GAUGE_COMPACT_BEZEL_DARK, bezelRings=16,
        faceRadiusRatio=0.9, faceColor=GAUGE_COMPACT_FACE, innerRingColor=None,
        tickColor=GAUGE_COMPACT_TICK, numberColor=GAUGE_COMPACT_NUMBER, fontFamily="Bahnschrift", thinTicks=False,
        needleColor=GAUGE_COMPACT_NEEDLE, needleTailColor=GAUGE_COMPACT_NEEDLE, needleLengthRatio=0.98,
        hubRingColor=GAUGE_COMPACT_HUB_RING, hubCapColor=GAUGE_COMPACT_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.6, labelFontRatio=0.07, numberFontRatio=0.11,
        # Wide scale that starts just under the horizontal on the left and ends the same way on the right.
        angleStart=170.0, angleSweep=200.0,
        glowColor=GAUGE_COMPACT_GLOW, glowRadiusRatio=0.55,
        # Red ticks with white major ones, a red bar on the rim over the red zone, and a big domed hub.
        majorTickColor=GAUGE_COMPACT_MAJOR_TICK, zoneSector=(0.93, 1.0), hubRadiusRatio=0.17, hubStyle="dome",
        # Cut low enough for the count to fit between the hub and the cut, under the label.
        faceCut=0.42, readoutYRatio=0.3,
    ),
    "american": AnalogGaugeSpec(
        bezelLight=GAUGE_AMERICAN_BEZEL_LIGHT, bezelDark=GAUGE_AMERICAN_BEZEL_DARK, bezelRings=14,
        faceRadiusRatio=0.88, faceColor=GAUGE_AMERICAN_FACE, innerRingColor=None,
        tickColor=GAUGE_AMERICAN_TICK, numberColor=GAUGE_AMERICAN_NUMBER, fontFamily="Segoe UI", thinTicks=True,
        needleColor=GAUGE_AMERICAN_NEEDLE, needleTailColor=GAUGE_AMERICAN_NEEDLE, needleLengthRatio=0.95,
        hubRingColor=GAUGE_AMERICAN_HUB, hubCapColor=GAUGE_AMERICAN_HUB,
        labelText="x 1000", labelYRatio=-0.45, labelFontRatio=0.06, numberFontRatio=0.12,
        angleStart=150.0, angleSweep=240.0,
        # D-shaped housing: flat at the bottom, just under the 0 and the top of the scale.
        zoneSector=(0.0, 0.8), readoutYRatio=-0.38, faceCut=0.58, needleStyle="slim",
    ),
    "amber": AnalogGaugeSpec(
        bezelLight=GAUGE_AMBER_BEZEL_LIGHT, bezelDark=GAUGE_AMBER_BEZEL_DARK, bezelRings=10,
        faceRadiusRatio=0.93, faceColor=GAUGE_AMBER_FACE, innerRingColor=None,
        tickColor=GAUGE_AMBER_TICK, numberColor=GAUGE_AMBER_NUMBER, fontFamily="Segoe UI Semibold", thinTicks=False,
        needleColor=GAUGE_AMBER_NEEDLE, needleTailColor=GAUGE_AMBER_NEEDLE, needleLengthRatio=0.95,
        hubRingColor=GAUGE_AMBER_HUB, hubCapColor=GAUGE_AMBER_NEEDLE,
        labelText=THOUSANDS_LABEL, labelYRatio=-0.38, labelFontRatio=0.07, numberFontRatio=0.12,
        angleStart=140.0, angleSweep=260.0,
        glowColor=GAUGE_AMBER_GLOW, glowRadiusRatio=0.95, readoutYRatio=-0.4,
    ),
    "german": AnalogGaugeSpec(
        bezelLight=GAUGE_GERMAN_BEZEL_LIGHT, bezelDark=GAUGE_GERMAN_BEZEL_DARK, bezelRings=10,
        faceRadiusRatio=0.84, faceColor=GAUGE_GERMAN_FACE, innerRingColor=None,
        tickColor=GAUGE_GERMAN_TICK, numberColor=GAUGE_GERMAN_NUMBER, fontFamily="Bahnschrift", thinTicks=True,
        needleColor=GAUGE_GERMAN_NEEDLE, needleTailColor=GAUGE_GERMAN_NEEDLE, needleLengthRatio=0.95,
        hubRingColor=GAUGE_GERMAN_HUB, hubCapColor=GAUGE_GERMAN_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.14, labelFontRatio=0.06, numberFontRatio=0.14,
        angleStart=145.0, angleSweep=250.0,
        readoutYRatio=0.62, needleStyle="slim",
    ),
}
_DEFAULT_ANALOG_STYLE = "classic"


def _analogSpec(gaugeStyle: str) -> AnalogGaugeSpec:
    return ANALOG_GAUGE_SPECS.get(gaugeStyle, ANALOG_GAUGE_SPECS[_DEFAULT_ANALOG_STYLE])


# Design field -> the AnalogGaugeSpec attribute that holds each analog style's own default.
_ANALOG_DEFAULT_ATTRIBUTES = {
    "needleColor": "needleColor", "numberColor": "numberColor", "labelColor": "numberColor",
    "dialColor": "faceColor", "bezelLightColor": "bezelLight", "bezelDarkColor": "bezelDark",
    "tickColor": "tickColor", "hubRingColor": "hubRingColor", "hubCapColor": "hubCapColor", "glowColor": "glowColor",
    "needleTailColor": "needleTailColor", "innerRingColor": "innerRingColor",
}

# The bar, LED and ring styles have no spec: their own defaults are listed here.
_FLAT_STYLE_DEFAULTS = {
    "jdm": {
        "dialColor": GAUGE_JDM_BG, "numberColor": GAUGE_JDM_NUMBER, "labelColor": GAUGE_JDM_NUMBER,
        "litColor": GAUGE_JDM_BAR_LIT, "unlitColor": GAUGE_JDM_BAR_UNLIT,
    },
    "telemetry": {
        "dialColor": GAUGE_TELEMETRY_BG, "numberColor": GAUGE_TELEMETRY_NUMBER, "labelColor": GAUGE_TELEMETRY_NUMBER,
        "unlitColor": GAUGE_TELEMETRY_BAR_UNLIT, "ledOnColor": GAUGE_TELEMETRY_LED_ON,
        "ledOffColor": GAUGE_TELEMETRY_LED_OFF, "gradientLowColor": GAUGE_TELEMETRY_BAR_LOW,
        "gradientMidColor": GAUGE_TELEMETRY_BAR_MID, "gradientHighColor": GAUGE_TELEMETRY_BAR_HIGH,
    },
    "digital": {
        "dialColor": GAUGE_DIGITAL_BG, "unlitColor": GAUGE_DIGITAL_TRACK, "labelColor": GAUGE_DIGITAL_LABEL,
    },
}


def styleDefault(gaugeStyle: str, field: str) -> str:
    """The color a style draws `field` with while the design leaves it as "auto"."""
    flatDefault = _FLAT_STYLE_DEFAULTS.get(gaugeStyle, {}).get(field)
    if flatDefault is not None:
        return flatDefault
    spec = _analogSpec(gaugeStyle)
    # A style without an inner ring has no color for it: the tick color is the closest neighbor.
    return getattr(spec, _ANALOG_DEFAULT_ATTRIBUTES.get(field, "tickColor")) or spec.tickColor


def ownMajorTickColor(gaugeStyle: str) -> str | None:
    """The color a style gives its major ticks, or None when they take the tick color."""
    return _analogSpec(gaugeStyle).majorTickColor if gaugeStyles.isAnalog(gaugeStyle) else None


def defaultFontFamily(gaugeStyle: str) -> str:
    return _analogSpec(gaugeStyle).fontFamily if gaugeStyles.isAnalog(gaugeStyle) else "Consolas"


def resolved(value: str, styleDefault: str) -> str:
    """A design value of "auto" means "use the gauge style's own default"."""
    return styleDefault if value == "auto" else value


def _drawAnalog(canvas: tk.Canvas, cx: float, cy: float, radius: float, count: int, gdiMax: int,
                 design: GaugeDesign, spec: AnalogGaugeSpec) -> None:
    """Shared renderer for every analog (needle-based) gauge style, parametrized by `spec`."""
    faceRadius = radius * spec.faceRadiusRatio
    if spec.faceCut is not None:
        # A cut dial is shorter than it is wide: move it down so it stays centered in its space.
        cy += (radius - spec.faceCut * faceRadius - (radius - faceRadius)) / 2
    shape = DialShape(cx, cy, faceRadius, spec.faceCut)
    # Bezel's inner edge must reach the face radius exactly, or a gap of canvas background shows through.
    _drawMetalBezel(
        canvas, shape, radius, faceRadius,
        resolved(design.bezelLightColor, spec.bezelLight), resolved(design.bezelDarkColor, spec.bezelDark),
        rings=spec.bezelRings,
    )
    effectiveDial = resolved(design.dialColor, spec.faceColor)
    shape.draw(canvas, faceRadius, fill=effectiveDial, outline="")
    glowColor = design.glowColor if design.glowColor != "auto" else spec.glowColor
    if glowColor and design.showGlow:
        _drawGlow(canvas, shape, faceRadius * spec.glowRadiusRatio, glowColor, effectiveDial)
    innerRingColor = design.innerRingColor if design.innerRingColor != "auto" else spec.innerRingColor
    if innerRingColor:
        innerRing = faceRadius * 0.97
        canvas.create_oval(
            cx - innerRing, cy - innerRing, cx + innerRing, cy + innerRing,
            outline=innerRingColor, width=1,
        )

    effectiveNeedle = resolved(design.needleColor, spec.needleColor)
    effectiveAccent = resolved(design.accentColor, effectiveNeedle)
    effectiveNumber = resolved(design.numberColor, spec.numberColor)
    effectiveFont = resolved(design.fontFamily, spec.fontFamily)
    sectorShown = spec.zoneSector is not None and design.showZoneSector
    if sectorShown:
        _drawZoneSector(
            canvas, cx, cy, faceRadius, gdiMax, spec.zoneSector, design, effectiveAccent, spec.angleStart, spec.angleSweep,
        )
    effectiveTick = resolved(design.tickColor, spec.tickColor)
    _drawTicksAndNumbers(
        canvas, cx, cy, faceRadius, gdiMax, effectiveTick, effectiveNumber,
        effectiveFont, design, thin=spec.thinTicks, accentColor=effectiveAccent,
        angleStart=spec.angleStart, angleSweep=spec.angleSweep, tintByZone=not sectorShown,
        majorTickColor=resolved(design.majorTickColor, spec.majorTickColor or effectiveTick),
    )

    if design.showLabel:
        canvas.create_text(
            cx, cy - faceRadius * spec.labelYRatio,
            text=resolved(design.labelText, spec.labelText), justify="center",
            fill=resolved(design.labelColor, effectiveNumber),
            font=(resolved(design.labelFontFamily, effectiveFont), max(int(faceRadius * spec.labelFontRatio), 7), "bold"),
            anchor="center",
        )

    # Drawn before the needle so the needle passes in front of it, not on top.
    if design.showReadout:
        canvas.create_text(
            cx, cy + faceRadius * spec.readoutYRatio,
            text=str(count),
            fill=effectiveNumber, font=(effectiveFont, max(int(faceRadius * spec.numberFontRatio), 8), "bold"),
            anchor="center",
        )

    pct = min(count / gdiMax, 1.0)
    _drawNeedle(
        canvas, cx, cy, _angleFor(pct, spec.angleStart, spec.angleSweep), faceRadius * spec.needleLengthRatio,
        resolved(design.needleStyle, spec.needleStyle), effectiveNeedle, resolved(design.needleTailColor, spec.needleTailColor),
        effectiveAccent, effectiveNumber, design.needleThickness,
    )
    _drawHub(
        canvas, cx, cy, faceRadius * spec.hubRadiusRatio, spec.hubStyle,
        resolved(design.hubRingColor, spec.hubRingColor), resolved(design.hubCapColor, spec.hubCapColor), effectiveDial,
    )


def _drawJdmBar(canvas: tk.Canvas, cx: float, cy: float, halfWidth: float, halfHeight: float,
                  count: int, gdiMax: int, design: GaugeDesign) -> None:
    """JDM-cluster bar tachometer: a straight horizontal bar of stacked segments that fills
    from left to right as the count rises — no arc, no needle, no curvature."""
    effectiveDial = resolved(design.dialColor, styleDefault("jdm", "dialColor"))
    effectiveNumber = resolved(design.numberColor, styleDefault("jdm", "numberColor"))
    effectiveNeedle = resolved(design.needleColor, styleDefault("jdm", "needleColor"))
    effectiveAccent = resolved(design.accentColor, effectiveNeedle)
    effectiveFont = resolved(design.fontFamily, "Consolas")
    litColor = resolved(design.litColor, styleDefault("jdm", "litColor"))
    unlitColor = resolved(design.unlitColor, styleDefault("jdm", "unlitColor"))
    scale = min(halfWidth, halfHeight)
    canvas.create_rectangle(
        cx - halfWidth, cy - halfHeight, cx + halfWidth, cy + halfHeight, fill=effectiveDial, outline="",
    )

    pct = min(count / gdiMax, 1.0)

    barLeft = cx - halfWidth * 0.85
    barRight = cx + halfWidth * 0.85
    barTop = cy - halfHeight * 0.55
    barBottom = cy - halfHeight * 0.05
    barWidthTotal = barRight - barLeft

    segments = 30
    gap = max(barWidthTotal / segments * 0.12, 1)
    for i in range(segments):
        segPct0 = i / segments
        segPct1 = (i + 1) / segments
        segLeft = barLeft + segPct0 * barWidthTotal
        segRight = barLeft + segPct1 * barWidthTotal
        if segPct0 < pct:
            if design.zoneMode == "mono":
                color = effectiveAccent
            else:
                color = design.zones.colorFor(segPct0 * gdiMax, safeColor=litColor)
        else:
            color = unlitColor
        canvas.create_rectangle(segLeft + gap, barTop, segRight - gap, barBottom, fill=color, outline="")

    if design.showNumbers:
        steps = design.majorSteps or JDM_MAJOR_STEPS
        labelY = barBottom + halfHeight * 0.12
        for step in range(steps + 1):
            tick = gdiMax * step // steps
            labelX = barLeft + tick / gdiMax * barWidthTotal
            canvas.create_text(
                labelX, labelY, text=_scaleNumber(gdiMax, step, steps), fill=effectiveNumber,
                font=(effectiveFont, max(int(scale * 0.16), 8), "bold"), anchor="n",
            )

    if design.showReadout:
        canvas.create_text(
            cx, cy + halfHeight * 0.55, text=str(count), fill=effectiveNumber,
            font=(effectiveFont, max(int(scale * 0.32), 10), "bold"), anchor="center",
        )
    if design.showLabel:
        canvas.create_text(
            cx, cy + halfHeight * 0.85, text=resolved(design.labelText, THOUSANDS_LABEL),
            fill=resolved(design.labelColor, effectiveNumber),
            font=(resolved(design.labelFontFamily, effectiveFont), max(int(scale * 0.11), 7)), anchor="center",
        )


def _blendRgb(colorA: str, colorB: str, t: float) -> str:
    ar, ag, ab = _hexToRgb(colorA)
    br, bg, bb = _hexToRgb(colorB)
    t = max(0.0, min(t, 1.0))
    return "#%02x%02x%02x" % (int(ar + (br - ar) * t), int(ag + (bg - ag) * t), int(ab + (bb - ab) * t))


def _drawTelemetryBar(canvas: tk.Canvas, cx: float, cy: float, halfWidth: float, halfHeight: float,
                        count: int, gdiMax: int, design: GaugeDesign) -> None:
    """Sim-racing telemetry HUD: a row of shift-light LEDs above a gradient bar-graph
    (cool colors at low values, warm near the redline) with a big digital readout below."""
    zones = design.zones
    effectiveDial = resolved(design.dialColor, styleDefault("telemetry", "dialColor"))
    effectiveNumber = resolved(design.numberColor, styleDefault("telemetry", "numberColor"))
    effectiveNeedle = resolved(design.needleColor, styleDefault("telemetry", "needleColor"))
    effectiveAccent = resolved(design.accentColor, effectiveNeedle)
    effectiveFont = resolved(design.fontFamily, "Consolas")
    gradientLow = resolved(design.gradientLowColor, styleDefault("telemetry", "gradientLowColor"))
    gradientMid = resolved(design.gradientMidColor, styleDefault("telemetry", "gradientMidColor"))
    gradientHigh = resolved(design.gradientHighColor, styleDefault("telemetry", "gradientHighColor"))
    unlitColor = resolved(design.unlitColor, styleDefault("telemetry", "unlitColor"))
    mono = design.zoneMode == "mono"
    scale = min(halfWidth, halfHeight)
    canvas.create_rectangle(
        cx - halfWidth, cy - halfHeight, cx + halfWidth, cy + halfHeight, fill=effectiveDial, outline="",
    )

    pct = min(count / gdiMax, 1.0)
    warnPct = zones.warnFraction(gdiMax)
    criticalPct = zones.criticalFraction(gdiMax)

    # Shift-light LED row across the top, lighting up left-to-right as the value climbs.
    ledCount = 8
    ledY = cy - halfHeight * 0.72
    ledRadius = scale * 0.09
    ledSpan = halfWidth * 1.7
    litLeds = round(pct * ledCount)
    ledOnColor = effectiveAccent if mono else resolved(design.ledOnColor, styleDefault("telemetry", "ledOnColor"))
    ledOffColor = resolved(design.ledOffColor, styleDefault("telemetry", "ledOffColor"))
    for i in range(ledCount):
        ledX = cx - ledSpan / 2 + ledSpan * (i + 0.5) / ledCount
        color = ledOnColor if i < litLeds else ledOffColor
        canvas.create_oval(
            ledX - ledRadius, ledY - ledRadius, ledX + ledRadius, ledY + ledRadius, fill=color, outline="",
        )

    # Gradient bar-graph: each segment's height grows progressively left to right. In mono
    # mode it's a single-hue gradient (dim-to-bright accent); otherwise the usual cool-to-warm scheme.
    barBottom = cy + halfHeight * 0.02
    maxBarHeight = halfHeight * 0.42
    barLeft, barRight = cx - halfWidth * 0.9, cx + halfWidth * 0.9
    segments = 60
    segWidth = (barRight - barLeft) / segments
    for i in range(segments):
        segPct = (i + 0.5) / segments
        barHeight = maxBarHeight * (0.12 + 0.88 * segPct)
        if segPct <= pct:
            if mono:
                color = _blendRgb("#000000", effectiveAccent, 0.35 + 0.65 * segPct)
            elif segPct >= criticalPct:
                color = _blendRgb(gradientMid, gradientHigh, (segPct - criticalPct) / max(1 - criticalPct, 0.01))
            elif segPct >= warnPct:
                color = _blendRgb(gradientLow, gradientMid, (segPct - warnPct) / max(criticalPct - warnPct, 0.01))
            else:
                color = _blendRgb(gradientLow, gradientMid, segPct / max(warnPct, 0.01))
        else:
            color = unlitColor
        x0 = barLeft + i * segWidth
        canvas.create_rectangle(x0, barBottom - barHeight, x0 + segWidth * 0.7, barBottom, fill=color, outline="")

    if design.showReadout:
        canvas.create_text(
            cx, cy + halfHeight * 0.42, text=str(count), fill=effectiveNumber,
            font=(effectiveFont, max(int(scale * 0.4), 12), "bold"), anchor="center",
        )
    if design.showLabel:
        canvas.create_text(
            cx, cy + halfHeight * 0.78, text=resolved(design.labelText, THOUSANDS_LABEL),
            fill=resolved(design.labelColor, effectiveNumber),
            font=(resolved(design.labelFontFamily, effectiveFont), max(int(scale * 0.11), 7)), anchor="center",
        )


def _drawDigital(canvas: tk.Canvas, cx: float, cy: float, radius: float, count: int, gdiMax: int,
                   design: GaugeDesign) -> None:
    """Modern LCD-cluster progress ring: no needle, just a colored arc and a big digital readout."""
    effectiveDial = resolved(design.dialColor, styleDefault("digital", "dialColor"))
    effectiveFont = resolved(design.fontFamily, "Consolas")
    labelColor = resolved(design.labelColor, styleDefault("digital", "labelColor"))
    canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill=effectiveDial, outline="")

    ringRadius = radius * 0.82
    ringWidth = radius * 0.13
    _drawArcBand(canvas, cx, cy, ringRadius, ringWidth, 0.0, 1.0, resolved(design.unlitColor, styleDefault("digital", "unlitColor")))

    pct = min(count / gdiMax, 1.0)
    color = design.zones.colorFor(count)
    _drawArcBand(canvas, cx, cy, ringRadius, ringWidth, 0.0, max(pct, 0.006), color)

    if design.showTicks:
        # End-of-scale reference ticks at 0 / 25 / 50 / 75 / 100 %
        for fraction in (0.0, 0.25, 0.5, 0.75, 1.0):
            angle = _angleFor(fraction)
            outer = _point(cx, cy, ringRadius + ringWidth * 0.7, angle)
            inner = _point(cx, cy, ringRadius - ringWidth * 0.7, angle)
            canvas.create_line(*outer, *inner, width=2, fill=effectiveDial)

    labelFont = resolved(design.labelFontFamily, effectiveFont)
    # Its count is not in thousands, so by default it has no label: only the "x1000" line under the count.
    labelText = resolved(design.labelText, "")
    if design.showLabel and labelText:
        canvas.create_text(
            cx, cy - radius * 0.18,
            text=labelText,
            fill=labelColor, font=(labelFont, max(int(radius * 0.09), 7), "bold"), anchor="center",
        )
    if design.showReadout:
        canvas.create_text(
            cx, cy + radius * 0.08,
            text=str(count),
            fill=color, font=(effectiveFont, max(int(radius * 0.32), 10), "bold"), anchor="center",
        )
    if design.showLabel:
        canvas.create_text(
            cx, cy + radius * 0.38,
            text=f"x1000  ·  {count / 1000:.1f}k / {gdiMax // 1000}k",
            fill=labelColor, font=(labelFont, max(int(radius * 0.07), 7)), anchor="center",
        )


# ── Public entry point ───────────────────────────────────────────────────────────

def draw(target: tk.Canvas, width: int, height: int, count: int, gdiMax: int, design: GaugeDesign) -> None:
    if not target.winfo_exists():
        return
    canvas = ReusingCanvas.on(target)
    canvas.begin()
    try:
        _drawStyle(canvas, width, height, count, gdiMax, design)
    finally:
        canvas.end()


def _drawStyle(canvas: ReusingCanvas, width: int, height: int, count: int, gdiMax: int, design: GaugeDesign) -> None:
    if width < 20 or height < 20:
        return

    cx, cy = width / 2, height / 2
    gaugeStyle = design.gaugeStyle

    if gaugeStyle == "jdm":
        _drawJdmBar(canvas, cx, cy, width * 0.47, height * 0.47, count, gdiMax, design)
        return
    if gaugeStyle == "telemetry":
        _drawTelemetryBar(canvas, cx, cy, width * 0.47, height * 0.47, count, gdiMax, design)
        return
    # Always a perfect circle sized to the smaller dimension (never stretched into an
    # ellipse), just with a thinner margin so it fills as much of that dimension as possible.
    radius = min(width, height) * 0.47

    if gaugeStyle == "digital":
        _drawDigital(canvas, cx, cy, radius, count, gdiMax, design)
    else:
        _drawAnalog(canvas, cx, cy, radius, count, gdiMax, design, _analogSpec(gaugeStyle))

