from unittest.mock import MagicMock, patch

from src.core.gaugeDesign import GaugeDesign
from src.ui import gaugeStyles, gaugeWidget

# The key a gauge style made for a test is registered under while it draws.
TEST_STYLE = "teststyle"


class GaugeDrawingTestResource:
    # ====================== ACCESSING - STYLES ====================== #

    def everyGaugeStyle(self) -> list[str]:
        """The key of every gauge style there is, from the registry."""
        return [key for key, _ in gaugeStyles.choices()]

    # ====================== ACCESSING - CANVASES ====================== #

    def canvas(self) -> MagicMock:
        """Stands in for a tkinter canvas: keeps every drawing call, and still exists."""
        canvas = MagicMock()
        canvas.winfo_exists.return_value = True
        return canvas

    # ====================== DRAWING ====================== #

    def drawnGauge(self, design: GaugeDesign, count: int = 0, gdiMax: int = 10000, size: int = 400) -> MagicMock:
        """A canvas with the gauge of the design drawn on it, showing the count."""
        canvas = self.canvas()
        gaugeWidget.draw(canvas, size, size, count, gdiMax, design)
        return canvas

    def drawnGaugeOfSpec(self, spec, design: GaugeDesign, count: int = 0, size: int = 400) -> MagicMock:
        """Like drawnGauge, in a gauge style made for the test from the spec."""
        with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {TEST_STYLE: spec}):
            return self.drawnGauge(design.replacing(gaugeStyle=TEST_STYLE), count, size=size)

    # ====================== READING ====================== #

    def colorsUsed(self, canvas: MagicMock) -> set[str]:
        """Every fill or outline color drawn on the canvas."""
        return {call.kwargs.get("fill") or call.kwargs.get("outline") for call in canvas.method_calls}

    def texts(self, canvas: MagicMock) -> list[str]:
        """Every text drawn on the canvas, in drawing order."""
        return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


gaugeDrawingTestResource = GaugeDrawingTestResource()
