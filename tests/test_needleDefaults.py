import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget


def drawingOf(gaugeStyle, needleStyle):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=gaugeStyle, needleStyle=needleStyle)
    gaugeWidget.draw(canvas, 400, 400, 6500, 10000, design)
    return [call for call in canvas.method_calls if call[0].startswith("create_")]


class NeedleDefaultsTest(unittest.TestCase):
    def testTheNeedleIsAutoUnlessTheEnvironmentSetsIt(self):
        self.assertEqual("auto", ConfigManager(environment={}).needleStyle())
        self.assertEqual("sport", ConfigManager(environment={"NEEDLE_STYLE": "sport"}).needleStyle())

    def testAutoDrawsTheNeedleOfTheStyle(self):
        for key, spec in gaugeWidget.ANALOG_GAUGE_SPECS.items():
            with self.subTest(style=key):
                self.assertEqual(drawingOf(key, spec.needleStyle), drawingOf(key, "auto"))

    def testAChosenNeedleReplacesTheOneOfTheStyle(self):
        self.assertNotEqual(drawingOf("compact", "auto"), drawingOf("compact", "line"))

    def testTheCopiedStylesHaveTheNeedleOfTheirPhoto(self):
        needles = {key: gaugeWidget.ANALOG_GAUGE_SPECS[key].needleStyle for key in ("compact", "american", "german")}

        self.assertEqual({"compact": "classic", "american": "slim", "german": "slim"}, needles)


if __name__ == "__main__":
    unittest.main()
