import unittest

from src.ui.palette import GAUGE_BEZEL_OUTER, GAUGE_BEZEL_INNER, GAUGE_TICK
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

LIGHT = "#112233"
DARK = "#445566"
TICK = "#778899"


def drawn(**changes):
    return gaugeDrawingTestResource.drawnGauge(designTestResource.designWith(**changes))


colorsUsed = gaugeDrawingTestResource.colorsUsed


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
