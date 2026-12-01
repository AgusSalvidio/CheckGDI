import unittest

from src.ui import gaugeWidget


class AnalogGaugeLabelsTest(unittest.TestCase):
    def testEveryAnalogStyleLabelsItsDialInThousands(self):
        # The dial numbers are drawn as tick // 1000, so the label must say x1000.
        for styleName, spec in gaugeWidget.ANALOG_GAUGE_SPECS.items():
            with self.subTest(style=styleName):
                self.assertIn("x1000", spec.labelText.lower().replace(" ", ""))


if __name__ == "__main__":
    unittest.main()
