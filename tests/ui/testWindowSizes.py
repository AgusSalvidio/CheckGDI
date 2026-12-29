import unittest

from src.ui import windowSizes
from tests.testResources.designTestResource import designTestResource


class Showing:
    """What a window shows: its view style and its gauge style."""

    def __init__(self, viewStyle, gaugeStyle="classic"):
        self._viewStyle = viewStyle
        self._design = designTestResource.designWith(gaugeStyle=gaugeStyle)

    def viewStyle(self):
        return self._viewStyle

    def design(self):
        return self._design


class WindowSizesTest(unittest.TestCase):
    def testTheViewIsBarsARoundGaugeOrAWideBand(self):
        self.assertEqual("bars", windowSizes.viewOf(Showing("bars", "telemetry")))
        self.assertEqual("round", windowSizes.viewOf(Showing("gauge", "classic")))
        self.assertEqual("rect", windowSizes.viewOf(Showing("gauge", "telemetry")))

    def testEveryViewHasTheSameMinimumInEveryWindow(self):
        self.assertEqual((280, 100), windowSizes.minimumSizeOf("bars"))
        self.assertEqual((280, 120), windowSizes.minimumSizeOf("rect"))

    def testARoundGaugeIsAtLeastASquare(self):
        width, height = windowSizes.minimumSizeOf("round")

        self.assertEqual(width, height)


if __name__ == "__main__":
    unittest.main()
