from src.ui.gauges.dialScale import DialScale
from src.ui.gauges.drawing import MAJOR_STEPS, flat, legibleOn, ringPiece, scaleNumber
from src.ui.gauges.gaugeStyle import THOUSANDS_LABEL, RoundGauge
from src.ui.palette import (
    GAUGE_GRAND_PRIX_BODY, GAUGE_GRAND_PRIX_HUB, GAUGE_GRAND_PRIX_LINES, GAUGE_GRAND_PRIX_METAL,
    GAUGE_GRAND_PRIX_NEEDLE, GAUGE_GRAND_PRIX_TIP,
)


class GrandPrixGauge(RoundGauge):
    """Old TV race graphic: an open ring with the scale from the bottom to the right, seen through in the middle, and
    the count in a colored box placed in the opening. It has no bezel."""

    def __init__(self) -> None:
        super().__init__("grandprix", "Grand Prix", "Bahnschrift", {
            "dialColor": GAUGE_GRAND_PRIX_BODY, "innerRingColor": GAUGE_GRAND_PRIX_LINES,
            "tickColor": GAUGE_GRAND_PRIX_LINES, "numberColor": GAUGE_GRAND_PRIX_LINES,
            "needleColor": GAUGE_GRAND_PRIX_NEEDLE, "needleTailColor": GAUGE_GRAND_PRIX_METAL,
            "accentColor": GAUGE_GRAND_PRIX_TIP,
            "hubRingColor": GAUGE_GRAND_PRIX_METAL, "hubCapColor": GAUGE_GRAND_PRIX_HUB,
        })

    def _drawDial(self, canvas, cx, cy, radius, count, gdiMax, look):
        scale = DialScale(cx, cy, radius, gdiMax, start=90.0, sweep=270.0)
        # The body goes on a little past both ends of the scale.
        canvas.create_polygon(
            *ringPiece(cx, cy, radius * 0.49, radius, scale.start - 13, scale.start + scale.sweep + 14),
            fill=look.color("dialColor"), outline="",
        )
        self._drawArcs(canvas, scale, look)
        self._drawScale(canvas, scale, look)
        self._drawLabel(canvas, look, cx, cy - radius * 0.33, THOUSANDS_LABEL, radius * 0.056, "bold")
        self._drawReadoutBox(canvas, cx + radius * 0.6, cy + radius * 0.4, radius, count, look)
        self._drawNeedle(canvas, scale, count, radius * 0.73, "tipped", look)
        for ratio, field in ((0.13, "hubRingColor"), (0.1, "hubCapColor")):
            r = radius * ratio
            canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=look.color(field), outline="")

    def _drawArcs(self, canvas, scale: DialScale, look) -> None:
        """Two thin lines and a thick one inside them, which shows the zones."""
        line, top = look.color("innerRingColor"), scale.gdiMax
        self._drawArc(canvas, scale, 0, top, 0.64, 0.02, line)
        self._drawArc(canvas, scale, 0, top, 0.59, 0.012, line)
        zones = look.design.zones
        edges = [0, min(zones.warnThreshold, top), min(zones.criticalThreshold, top), top]
        for low, high in zip(edges, edges[1:]):
            if low < high:
                color = look.zoneColor(low, line) if look.design.showZoneSector else line
                self._drawArc(canvas, scale, low, high, 0.535, 0.05, color)

    def _drawArc(self, canvas, scale: DialScale, low: float, high: float, ratio: float, width: float,
                 color: str) -> None:
        canvas.create_line(
            *flat(scale.arc(low, high, ratio, steps=72)), width=max(scale.radius * width, 1), fill=color, capstyle="butt",
        )

    def _drawScale(self, canvas, scale: DialScale, look) -> None:
        for step in range(MAJOR_STEPS + 1):
            value = scale.majorValue(step)
            if look.design.showTicks:
                canvas.create_line(
                    *scale.at(value, 0.64), *scale.at(value, 0.72), width=max(scale.radius * 0.018, 1),
                    fill=look.zoneColor(value, look.color("majorTickColor")),
                )
            if look.design.showNumbers:
                canvas.create_text(
                    *scale.at(value, 0.84), text=scaleNumber(scale.gdiMax, step), fill=look.color("numberColor"),
                    font=(look.font(), max(int(scale.radius * 0.095), 7), "bold"), anchor="center",
                )

    def _drawReadoutBox(self, canvas, x: float, y: float, radius: float, count: int, look) -> None:
        if not look.design.showReadout:
            return
        box = look.readoutBoxColor(count)
        canvas.create_rectangle(
            x - radius * 0.3, y - radius * 0.12, x + radius * 0.3, y + radius * 0.12, fill=box, outline="",
        )
        self._drawReadout(canvas, look, x, y, count, radius * 0.12, 8, legibleOn(box, look.color("numberColor")))
