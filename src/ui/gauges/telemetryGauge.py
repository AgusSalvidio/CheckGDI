from src.ui.gauges.drawing import blend
from src.ui.gauges.gaugeStyle import THOUSANDS_LABEL, BandGauge
from src.ui.palette import (
    GAUGE_TELEMETRY_BAR_HIGH, GAUGE_TELEMETRY_BAR_LOW, GAUGE_TELEMETRY_BAR_MID, GAUGE_TELEMETRY_BAR_UNLIT,
    GAUGE_TELEMETRY_BG, GAUGE_TELEMETRY_LED_OFF, GAUGE_TELEMETRY_LED_ON, GAUGE_TELEMETRY_NUMBER,
)

LEDS = 8
SEGMENTS = 60


class TelemetryGauge(BandGauge):
    """Sim-racing telemetry HUD: a row of shift-light LEDs above a gradient bar-graph
    (cool colors at low values, warm near the redline) with a big digital readout below."""

    def __init__(self) -> None:
        super().__init__("telemetry", "Telemetry", "Consolas", {
            "dialColor": GAUGE_TELEMETRY_BG, "numberColor": GAUGE_TELEMETRY_NUMBER,
            "unlitColor": GAUGE_TELEMETRY_BAR_UNLIT, "ledOnColor": GAUGE_TELEMETRY_LED_ON,
            "ledOffColor": GAUGE_TELEMETRY_LED_OFF, "gradientLowColor": GAUGE_TELEMETRY_BAR_LOW,
            "gradientMidColor": GAUGE_TELEMETRY_BAR_MID, "gradientHighColor": GAUGE_TELEMETRY_BAR_HIGH,
        })

    def _drawBand(self, canvas, cx, cy, halfWidth, halfHeight, count, gdiMax, look):
        scale = min(halfWidth, halfHeight)
        pct = min(count / gdiMax, 1.0)
        self._drawLeds(canvas, cx, cy - halfHeight * 0.72, halfWidth * 1.7, scale * 0.09, pct, look)
        self._drawBars(canvas, cx - halfWidth * 0.9, cy + halfHeight * 0.02, halfWidth * 1.8, halfHeight * 0.42,
                       pct, gdiMax, look)
        self._drawReadout(canvas, look, cx, cy + halfHeight * 0.42, count, scale * 0.4, 12)
        self._drawLabel(canvas, look, cx, cy + halfHeight * 0.78, THOUSANDS_LABEL, scale * 0.11)

    def _drawLeds(self, canvas, cx, y, span, radius, pct, look) -> None:
        """Shift lights across the top, lighting up left to right as the value climbs."""
        onColor = look.color("accentColor") if look.isMono() else look.color("ledOnColor")
        for i in range(LEDS):
            x = cx - span / 2 + span * (i + 0.5) / LEDS
            color = onColor if i < round(pct * LEDS) else look.color("ledOffColor")
            canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill=color, outline="")

    def _drawBars(self, canvas, left, bottom, width, maxHeight, pct, gdiMax, look) -> None:
        """Each bar is higher than the one on its left."""
        step = width / SEGMENTS
        for i in range(SEGMENTS):
            at = (i + 0.5) / SEGMENTS
            x = left + i * step
            canvas.create_rectangle(
                x, bottom - maxHeight * (0.12 + 0.88 * at), x + step * 0.7, bottom,
                fill=self._litColor(at, gdiMax, look) if at <= pct else look.color("unlitColor"), outline="",
            )

    def _litColor(self, at: float, gdiMax: int, look) -> str:
        """In mono mode a single-hue gradient (dim to bright accent); otherwise the usual cool-to-warm scheme."""
        if look.isMono():
            return blend("#000000", look.color("accentColor"), 0.35 + 0.65 * at)
        low, mid, high = (look.color(f"gradient{name}Color") for name in ("Low", "Mid", "High"))
        warn, critical = look.design.zones.warnFraction(gdiMax), look.design.zones.criticalFraction(gdiMax)
        if at >= critical:
            return blend(mid, high, (at - critical) / max(1 - critical, 0.01))
        if at >= warn:
            return blend(low, mid, (at - warn) / max(critical - warn, 0.01))
        return blend(low, mid, at / max(warn, 0.01))
