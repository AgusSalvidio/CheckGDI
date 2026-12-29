import unittest

from src.ui import gaugeStyles
from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

UNIT_WORDS = ("gdi", "rpm", "r/min", "1/min")


def drawnTexts(gaugeStyle):
    canvas = gaugeDrawingTestResource.drawnGauge(designTestResource.designWith(gaugeStyle=gaugeStyle), 1234)
    return gaugeDrawingTestResource.texts(canvas)


class AnalogGaugeLabelsTest(unittest.TestCase):
    def testEveryAnalogStyleLabelsItsDialInThousands(self):
        # The dial numbers are drawn as tick // 1000, so the label must say x1000.
        for styleName, spec in ANALOG_GAUGE_SPECS.items():
            with self.subTest(style=styleName):
                self.assertIn("x1000", spec.labelText.lower().replace(" ", ""))


class DefaultLabelsTest(unittest.TestCase):
    def testNoStyleNamesAUnitByDefault(self):
        for key, _ in gaugeStyles.choices():
            with self.subTest(style=key):
                for text in drawnTexts(key):
                    self.assertFalse(any(word in text.lower() for word in UNIT_WORDS), text)

    def testTheBarStylesStillSayTheirNumbersAreInThousands(self):
        for key in ("jdm", "telemetry"):
            with self.subTest(style=key):
                self.assertIn("x1000", drawnTexts(key))


if __name__ == "__main__":
    unittest.main()
