from src.ui.gauges.dialScale import DialScale
from src.ui.gauges.drawing import MAJOR_STEPS, ringPiece, scaleNumber
from src.ui.gauges.gaugeStyle import THOUSANDS_LABEL, RoundGauge
from src.ui.palette import GAUGE_DIGITAL_BG, GAUGE_DIGITAL_NUMBER, GAUGE_DIGITAL_RING, GAUGE_DIGITAL_TRACK

OVERHANG = 11.0  # degrees the ring and the band go on past both ends of the scale
GAP = 1.5  # degrees left free on each side of the line between two zones


class DigitalGauge(RoundGauge):
    """TV race graphic: a ring with the numbers of the scale around a band that lights up zone by zone, and a big
    digital readout. No needle."""

    def __init__(self) -> None:
        super().__init__("digital", "Digital", "Bahnschrift", {
            "dialColor": GAUGE_DIGITAL_BG, "bezelLightColor": GAUGE_DIGITAL_RING, "unlitColor": GAUGE_DIGITAL_TRACK,
            "numberColor": GAUGE_DIGITAL_NUMBER,
        })

    def _drawDial(self, canvas, cx, cy, radius, count, gdiMax, look):
        canvas.create_oval(
            cx - radius, cy - radius, cx + radius, cy + radius, fill=look.color("dialColor"), outline="",
        )
        scale = DialScale(cx, cy, radius, gdiMax)
        self._drawScaleRing(canvas, scale, look)
        self._drawBand(canvas, scale, count, look)
        self._drawReadout(canvas, look, cx, cy, count, radius * 0.24, 10)
        self._drawLabel(canvas, look, cx, cy + radius * 0.8, THOUSANDS_LABEL, radius * 0.075, "bold")

    def _drawScaleRing(self, canvas, scale: DialScale, look) -> None:
        start, end = scale.start - OVERHANG, scale.start + scale.sweep + OVERHANG
        canvas.create_polygon(
            *ringPiece(scale.cx, scale.cy, scale.radius * 0.825, scale.radius, start, end),
            fill=look.color("bezelLightColor"), outline="",
        )
        if not look.design.showNumbers:
            return
        for step in range(MAJOR_STEPS + 1):
            value = scale.majorValue(step)
            canvas.create_text(
                *scale.at(value, 0.912), text=scaleNumber(scale.gdiMax, step), fill=look.color("numberColor"),
                font=(look.font(), max(int(scale.radius * 0.075), 7), "bold"), anchor="center",
                angle=self._readableAngle(scale.angleOf(value)),
            )

    def _readableAngle(self, dialAngle: float) -> float:
        """How much to turn a number so it follows the ring, without leaving any of them upside down."""
        turned = -(dialAngle + 90) % 360
        return (turned + 180) % 360 if 95 < turned < 265 else turned

    def _drawBand(self, canvas, scale: DialScale, count: int, look) -> None:
        """One piece per zone, lit up to the count."""
        zones, top = look.design.zones, scale.gdiMax
        edges = [0, min(zones.warnThreshold, top), min(zones.criticalThreshold, top), top]
        for low, high in zip(edges, edges[1:]):
            start = scale.angleOf(low) + (GAP if low > 0 else -OVERHANG)
            end = scale.angleOf(high) + (-GAP if high < top else OVERHANG)
            if low == high or start >= end:
                continue
            self._drawBandPiece(canvas, scale, start, end, look.color("unlitColor"))
            lit = end if count >= high else min(scale.angleOf(count), end)
            if count > low and lit > start:
                self._drawBandPiece(canvas, scale, start, lit, look.zoneColor(low))

    def _drawBandPiece(self, canvas, scale: DialScale, start: float, end: float, color: str) -> None:
        canvas.create_polygon(
            *ringPiece(scale.cx, scale.cy, scale.radius * 0.61, scale.radius * 0.797, start, end),
            fill=color, outline="",
        )
