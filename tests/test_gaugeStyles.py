import re
import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager, AUTO_DESIGN_KEYS
from src.ui import gaugeStyles, gaugeWidget

HEX_COLOR = re.compile(r"^#[0-9a-f]{6}$")
COLOR_FIELDS = [field for field in AUTO_DESIGN_KEYS if field.endswith("Color")]


class GaugeStylesTest(unittest.TestCase):
    def testTheStylesAreListedInTheOrderTheDialogShowsThem(self):
        self.assertEqual(
            ["classic", "retro", "veglia", "ferrari", "aston", "compact", "american", "amber", "german", "jdm", "telemetry", "digital"],
            [key for key, _ in gaugeStyles.choices()],
        )

    def testEveryStyleHasALabelForTheDialog(self):
        self.assertTrue(all(label for _, label in gaugeStyles.choices()))

    def testOnlyTheBandStylesAreRectangular(self):
        rectangular = [key for key, _ in gaugeStyles.choices() if gaugeStyles.isRectangular(key)]

        self.assertEqual(["jdm", "telemetry"], rectangular)
        self.assertFalse(gaugeStyles.isRectangular("nonexistent"))

    def testEveryAnalogStyleHasItsSpecAndTheOtherWayAround(self):
        analog = {style.key for style in gaugeStyles.GAUGE_STYLES if style.shape == "analog"}

        self.assertEqual(analog, set(gaugeWidget.ANALOG_GAUGE_SPECS))

    def testEveryStyleResolvesEveryColorOfTheDesign(self):
        for key, _ in gaugeStyles.choices():
            for field in COLOR_FIELDS:
                with self.subTest(style=key, field=field):
                    self.assertRegex(gaugeWidget.styleDefault(key, field), HEX_COLOR)

    def testEveryStyleHasADefaultFont(self):
        for key, _ in gaugeStyles.choices():
            with self.subTest(style=key):
                self.assertTrue(gaugeWidget.defaultFontFamily(key))

    def testEveryStyleDrawsWithTheDefaultDesign(self):
        for key, _ in gaugeStyles.choices():
            with self.subTest(style=key):
                canvas = MagicMock()
                canvas.winfo_exists.return_value = True
                design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=key)

                gaugeWidget.draw(canvas, 300, 300, 1234, 10000, design)

                self.assertGreater(len(canvas.method_calls), 5)

    def testTheDefaultFontsAreTheOnesTheStylesAlwaysHad(self):
        self.assertEqual("Georgia", gaugeWidget.defaultFontFamily("retro"))
        self.assertEqual("Bahnschrift", gaugeWidget.defaultFontFamily("veglia"))
        for key in ("digital", "jdm", "telemetry"):
            self.assertEqual("Consolas", gaugeWidget.defaultFontFamily(key))

    def testAnUnknownStyleDrawsAsClassic(self):
        self.assertEqual("Consolas", gaugeWidget.defaultFontFamily("nonexistent"))


if __name__ == "__main__":
    unittest.main()
