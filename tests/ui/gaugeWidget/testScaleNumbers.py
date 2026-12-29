import unittest

from src.config.configManager import ConfigManager
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

SCALED_STYLES = ("classic", "jdm")


def scaleNumbers(gdiMax, gaugeStyle="classic", **environment):
    """The texts the gauge draws when only its scale numbers are shown."""
    design = ConfigManager(environment=environment).gaugeDesign().replacing(
        gaugeStyle=gaugeStyle, showLabel=False, showReadout=False,
    )
    return gaugeDrawingTestResource.texts(gaugeDrawingTestResource.drawnGauge(design, gdiMax=gdiMax))


class ScaleNumbersTest(unittest.TestCase):
    def testWholeThousandsShowNoDecimals(self):
        for style in SCALED_STYLES:
            with self.subTest(style=style):
                self.assertEqual([str(n) for n in range(11)], scaleNumbers(10000, style))
                self.assertEqual([str(n) for n in range(0, 21, 2)], scaleNumbers(20000, style))

    def testMarksBetweenThousandsShowOneDecimal(self):
        for style in SCALED_STYLES:
            with self.subTest(style=style):
                self.assertEqual(
                    ["0", "1.2", "2.4", "3.6", "4.8", "6", "7.2", "8.4", "9.6", "10.8", "12"], scaleNumbers(12000, style),
                )
                self.assertEqual([f"{n / 2:g}" for n in range(11)], scaleNumbers(5000, style))

    def testEveryNumberIsTheOneAtItsPosition(self):
        numbers = scaleNumbers(7000)

        self.assertEqual([f"{n * 0.7:.1f}".removesuffix(".0") for n in range(11)], numbers)
        self.assertEqual(len(numbers), len(set(numbers)))

    def testTheScaleAlwaysHasTenDivisions(self):
        for style in SCALED_STYLES:
            with self.subTest(style=style):
                self.assertEqual([str(n) for n in range(11)], scaleNumbers(10000, style, GAUGE_MAJOR_STEPS="5"))


if __name__ == "__main__":
    unittest.main()
