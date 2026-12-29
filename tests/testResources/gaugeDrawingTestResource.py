from unittest.mock import MagicMock, patch

from src.core.gaugeDesign import GaugeDesign
from src.ui import gaugeStyles, gaugeWidget
from src.ui.gauges.analogGauge import AnalogGauge
from tests.testResources.designTestResource import designTestResource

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
        styles = (*gaugeStyles.GAUGE_STYLES, AnalogGauge(TEST_STYLE, "Test", spec))
        with patch.object(gaugeStyles, "GAUGE_STYLES", styles):
            return self.drawnGauge(design.replacing(gaugeStyle=TEST_STYLE), count, size=size)

    def needleDrawing(self, gaugeStyle: str, needleStyle: str) -> list:
        """The shapes of a gauge of the style with the needle, pointing past the middle: two needles that
        draw the same give the same list."""
        design = designTestResource.designWith(gaugeStyle=gaugeStyle, needleStyle=needleStyle)
        return self.shapesDrawn(self.drawnGauge(design, 6500))

    # ====================== READING ====================== #

    def colorsUsed(self, canvas: MagicMock) -> set[str]:
        """Every fill or outline color drawn on the canvas."""
        return {call.kwargs.get("fill") or call.kwargs.get("outline") for call in canvas.method_calls}

    def shapesDrawn(self, canvas: MagicMock) -> list:
        """Every shape drawn on the canvas (the create_* calls), in drawing order."""
        return [call for call in canvas.method_calls if call[0].startswith("create_")]

    def texts(self, canvas: MagicMock) -> list[str]:
        """Every text drawn on the canvas, in drawing order."""
        return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


gaugeDrawingTestResource = GaugeDrawingTestResource()
