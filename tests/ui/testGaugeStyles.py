import re
import unittest

from src.config.configManager import AUTO_DESIGN_KEYS
from src.ui import gaugeStyles
from src.ui.gauges.analogGauge import AnalogGauge
from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

HEX_COLOR = re.compile(r"^#[0-9a-f]{6}$")
COLOR_FIELDS = [field for field in AUTO_DESIGN_KEYS if field.endswith("Color")]


def lookOf(key):
    return gaugeStyles.lookOf(designTestResource.designWith(gaugeStyle=key))


class GaugeStylesTest(unittest.TestCase):
    def testTheStylesAreListedInTheOrderTheDialogShowsThem(self):
        self.assertEqual(
            ["classic", "retro", "veglia", "ferrari", "aston", "american", "amber", "german", "jdm", "telemetry", "digital",
             "grandprix"],
            [key for key, _ in gaugeStyles.choices()],
        )

    def testEveryStyleHasALabelForTheDialog(self):
        self.assertTrue(all(label for _, label in gaugeStyles.choices()))

    def testOnlyTheBandStylesAreRectangular(self):
        rectangular = [key for key, _ in gaugeStyles.choices() if gaugeStyles.isRectangular(key)]

        self.assertEqual(["jdm", "telemetry"], rectangular)
        self.assertFalse(gaugeStyles.isRectangular("nonexistent"))

    def testEveryAnalogStyleHasItsSpecAndTheOtherWayAround(self):
        analog = {style.key for style in gaugeStyles.GAUGE_STYLES if isinstance(style, AnalogGauge)}

        self.assertEqual(analog, set(ANALOG_GAUGE_SPECS))

    def testEveryStyleResolvesEveryColorOfTheDesign(self):
        for key, _ in gaugeStyles.choices():
            for field in COLOR_FIELDS:
                with self.subTest(style=key, field=field):
                    self.assertRegex(lookOf(key).color(field), HEX_COLOR)

    def testEveryStyleHasADefaultFont(self):
        for key, _ in gaugeStyles.choices():
            with self.subTest(style=key):
                self.assertTrue(lookOf(key).font())

    def testEveryStyleDrawsWithTheDefaultDesign(self):
        for key, _ in gaugeStyles.choices():
            with self.subTest(style=key):
                design = designTestResource.designWith(gaugeStyle=key)

                canvas = gaugeDrawingTestResource.drawnGauge(design, 1234, size=300)

                self.assertGreater(len(canvas.method_calls), 5)

    def testTheDefaultFontsAreTheOnesTheStylesAlwaysHad(self):
        self.assertEqual("Georgia", lookOf("retro").font())
        self.assertEqual("Bahnschrift", lookOf("veglia").font())
        for key in ("jdm", "telemetry"):
            self.assertEqual("Consolas", lookOf(key).font())

    def testAnUnknownStyleDrawsAsClassic(self):
        self.assertEqual("Consolas", lookOf("nonexistent").font())


if __name__ == "__main__":
    unittest.main()
