from src.ui.gauges.dialScale import DialScale
from src.ui.gauges.drawing import flat
from src.ui.gauges.gaugeStyle import RoundGauge
from src.ui.palette import GAUGE_DIGITAL_BG, GAUGE_DIGITAL_LABEL, GAUGE_DIGITAL_TRACK


class DigitalGauge(RoundGauge):
    """Modern LCD-cluster progress ring: no needle, just a colored arc and a big digital readout."""

    def __init__(self) -> None:
        super().__init__("digital", "Digital", "Consolas", {
            "dialColor": GAUGE_DIGITAL_BG, "unlitColor": GAUGE_DIGITAL_TRACK, "labelColor": GAUGE_DIGITAL_LABEL,
        })

    def _drawDial(self, canvas, cx, cy, radius, count, gdiMax, look):
        dial = look.color("dialColor")
        canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill=dial, outline="")

        scale = DialScale(cx, cy, radius, gdiMax)
        color = look.design.zones.colorFor(count)
        for end, bandColor in ((gdiMax, look.color("unlitColor")), (max(min(count, gdiMax), gdiMax * 0.006), color)):
            canvas.create_line(
                *flat(scale.arc(0, end, 0.82)), width=radius * 0.13, fill=bandColor, capstyle="round", joinstyle="round",
            )
        if look.design.showTicks:
            # End-of-scale reference ticks at 0 / 25 / 50 / 75 / 100 %
            for fraction in (0.0, 0.25, 0.5, 0.75, 1.0):
                value = fraction * gdiMax
                canvas.create_line(*scale.at(value, 0.911), *scale.at(value, 0.729), width=2, fill=dial)

        # Its count is not in thousands, so by default it has no label: only the "x1000" line under the count.
        self._drawLabel(canvas, look, cx, cy - radius * 0.18, "", radius * 0.09, "bold")
        self._drawReadout(canvas, look, cx, cy + radius * 0.08, count, radius * 0.32, 10, color)
        if look.design.showLabel:
            canvas.create_text(
                cx, cy + radius * 0.38, text=f"x1000  ·  {count / 1000:.1f}k / {gdiMax // 1000}k",
                fill=look.color("labelColor"), font=(look.labelFont(), max(int(radius * 0.07), 7)), anchor="center",
            )
