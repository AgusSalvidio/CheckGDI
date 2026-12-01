import re
import unittest

from src.applicationContext import ApplicationContext
from src.config.configManager import ConfigManager, AUTO_DESIGN_KEYS
from src.ui import gaugeColors

STYLES = ("classic", "retro", "veglia", "ferrari", "aston", "jdm", "telemetry", "digital")
HEX_COLOR = re.compile(r"^#[0-9a-f]{6}$")
COLOR_FIELDS = [field for field in AUTO_DESIGN_KEYS if field.endswith("Color")]


class QuietStore:
    def load(self):
        return {}

    def save(self, data):
        pass


class Nothing:
    def __getattr__(self, name):
        raise AssertionError(f"unexpected call: {name}")


def contextFor(style, **changes):
    context = ApplicationContext(Nothing(), ConfigManager(environment={}), Nothing(), QuietStore())
    context.setDesign(context.design().replacing(gaugeStyle=style, **changes))
    return context


class ResolvedColorTest(unittest.TestCase):
    def testEveryColorOfTheDesignResolvesToARealColorInEveryStyle(self):
        for style in STYLES:
            for field in COLOR_FIELDS:
                with self.subTest(style=style, field=field):
                    self.assertRegex(gaugeColors.resolvedColor(contextFor(style), field), HEX_COLOR)

    def testAChosenColorIsReturnedAsIs(self):
        context = contextFor("classic", hubCapColor="#123456")

        self.assertEqual("#123456", gaugeColors.resolvedColor(context, "hubCapColor"))

    def testAutoGivesTheDefaultOfTheCurrentStyle(self):
        self.assertNotEqual(
            gaugeColors.resolvedColor(contextFor("classic"), "bezelLightColor"),
            gaugeColors.resolvedColor(contextFor("retro"), "bezelLightColor"),
        )

    def testTheMonochromeAccentFollowsTheNeedleUnlessChosen(self):
        self.assertEqual(
            gaugeColors.resolvedColor(contextFor("classic"), "needleColor"),
            gaugeColors.resolvedColor(contextFor("classic"), "accentColor"),
        )
        self.assertEqual("#123456", gaugeColors.resolvedColor(contextFor("classic", accentColor="#123456"), "accentColor"))

    def testTheBarCardsDefaultsAreTheOnesTheyAreDrawnWith(self):
        self.assertEqual("#181825", gaugeColors.resolvedColor(contextFor("classic"), "cardColor"))


if __name__ == "__main__":
    unittest.main()
