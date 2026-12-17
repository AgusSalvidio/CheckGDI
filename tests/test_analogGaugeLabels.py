import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeStyles, gaugeWidget

UNIT_WORDS = ("gdi", "rpm", "r/min", "1/min")


def drawnTexts(gaugeStyle):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=gaugeStyle)
    gaugeWidget.draw(canvas, 400, 400, 1234, 10000, design)
    return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


class AnalogGaugeLabelsTest(unittest.TestCase):
    def testEveryAnalogStyleLabelsItsDialInThousands(self):
        # The dial numbers are drawn as tick // 1000, so the label must say x1000.
        for styleName, spec in gaugeWidget.ANALOG_GAUGE_SPECS.items():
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
