import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget
from src.ui.palette import GAUGE_BEZEL_OUTER, GAUGE_BEZEL_INNER, GAUGE_TICK

LIGHT = "#112233"
DARK = "#445566"
TICK = "#778899"


def drawn(**changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(**changes)
    gaugeWidget.draw(canvas, 400, 400, 0, 10000, design)
    return canvas


def colorsUsed(canvas):
    return {call.kwargs.get("fill") or call.kwargs.get("outline") for call in canvas.method_calls}


class GaugeDesignColorsTest(unittest.TestCase):
    def testBezelUsesTheStyleTonesByDefault(self):
        colors = colorsUsed(drawn())

        self.assertIn(GAUGE_BEZEL_OUTER, colors)
        self.assertIn(GAUGE_BEZEL_INNER, colors)

    def testBezelUsesTheTonesOfTheDesign(self):
        colors = colorsUsed(drawn(bezelLightColor=LIGHT, bezelDarkColor=DARK))

        self.assertIn(LIGHT, colors)
        self.assertIn(DARK, colors)
        self.assertNotIn(GAUGE_BEZEL_OUTER, colors)

    def testOneBezelToneCanBeChangedAndTheOtherKeepsTheStyleDefault(self):
        colors = colorsUsed(drawn(bezelLightColor=LIGHT))

        self.assertIn(LIGHT, colors)
        self.assertIn(GAUGE_BEZEL_INNER, colors)

    def testTicksUseTheStyleColorByDefault(self):
        self.assertIn(GAUGE_TICK, colorsUsed(drawn()))

    def testTicksOutsideTheWarnZoneUseTheColorOfTheDesign(self):
        colors = colorsUsed(drawn(tickColor=TICK))

        self.assertIn(TICK, colors)
        self.assertNotIn(GAUGE_TICK, colors)


if __name__ == "__main__":
    unittest.main()
