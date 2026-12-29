from src.ui.gauges.drawing import MAJOR_STEPS, scaleNumber
from src.ui.gauges.gaugeStyle import THOUSANDS_LABEL, BandGauge
from src.ui.palette import GAUGE_JDM_BAR_LIT, GAUGE_JDM_BAR_UNLIT, GAUGE_JDM_BG, GAUGE_JDM_NUMBER

SEGMENTS = 30


class JdmGauge(BandGauge):
    """JDM-cluster bar tachometer: a straight horizontal bar of stacked segments that fills
    from left to right as the count rises — no arc, no needle, no curvature."""

    def __init__(self) -> None:
        super().__init__("jdm", "JDM", "Consolas", {
            "dialColor": GAUGE_JDM_BG, "numberColor": GAUGE_JDM_NUMBER,
            "litColor": GAUGE_JDM_BAR_LIT, "unlitColor": GAUGE_JDM_BAR_UNLIT,
        })

    def _drawBand(self, canvas, cx, cy, halfWidth, halfHeight, count, gdiMax, look):
        scale = min(halfWidth, halfHeight)
        left, width = cx - halfWidth * 0.85, halfWidth * 1.7
        bottom = cy - halfHeight * 0.05

        gap = max(width / SEGMENTS * 0.12, 1)
        for i in range(SEGMENTS):
            value = i / SEGMENTS * gdiMax
            color = look.zoneColor(value, look.color("litColor")) if value < count else look.color("unlitColor")
            canvas.create_rectangle(
                left + i / SEGMENTS * width + gap, cy - halfHeight * 0.55,
                left + (i + 1) / SEGMENTS * width - gap, bottom, fill=color, outline="",
            )

        if look.design.showNumbers:
            for step in range(MAJOR_STEPS + 1):
                canvas.create_text(
                    left + gdiMax * step // MAJOR_STEPS / gdiMax * width, bottom + halfHeight * 0.12,
                    text=scaleNumber(gdiMax, step), fill=look.color("numberColor"),
                    font=(look.font(), max(int(scale * 0.16), 8), "bold"), anchor="n",
                )
        self._drawReadout(canvas, look, cx, cy + halfHeight * 0.55, count, scale * 0.32, 10)
        self._drawLabel(canvas, look, cx, cy + halfHeight * 0.85, THOUSANDS_LABEL, scale * 0.11)
