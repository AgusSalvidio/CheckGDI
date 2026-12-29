import unittest

from src.config.configManager import ConfigManager
from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource


drawingOf = gaugeDrawingTestResource.needleDrawing


class NeedleDefaultsTest(unittest.TestCase):
    def testTheNeedleIsAutoUnlessTheEnvironmentSetsIt(self):
        self.assertEqual("auto", ConfigManager(environment={}).needleStyle())
        self.assertEqual("sport", ConfigManager(environment={"NEEDLE_STYLE": "sport"}).needleStyle())

    def testAutoDrawsTheNeedleOfTheStyle(self):
        for key, spec in ANALOG_GAUGE_SPECS.items():
            with self.subTest(style=key):
                self.assertEqual(drawingOf(key, spec.needleStyle), drawingOf(key, "auto"))

    def testAChosenNeedleReplacesTheOneOfTheStyle(self):
        self.assertNotEqual(drawingOf("american", "auto"), drawingOf("american", "line"))

    def testTheCopiedStylesHaveTheNeedleOfTheirPhoto(self):
        needles = {key: ANALOG_GAUGE_SPECS[key].needleStyle for key in ("american", "german")}

        self.assertEqual({"american": "slim", "german": "slim"}, needles)


if __name__ == "__main__":
    unittest.main()
