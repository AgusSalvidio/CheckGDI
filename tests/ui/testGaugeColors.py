import re
import unittest

from src.config.configManager import AUTO_DESIGN_KEYS
from src.ui import gaugeColors
from tests.testResources.applicationContextTestResource import applicationContextTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

HEX_COLOR = re.compile(r"^#[0-9a-f]{6}$")
COLOR_FIELDS = [field for field in AUTO_DESIGN_KEYS if field.endswith("Color")]


class ResolvedColorTest(unittest.TestCase):
    def testEveryColorOfTheDesignResolvesToARealColorInEveryStyle(self):
        for style in gaugeDrawingTestResource.everyGaugeStyle():
            for field in COLOR_FIELDS:
                with self.subTest(style=style, field=field):
                    self.assertRegex(gaugeColors.resolvedColor(applicationContextTestResource.contextStyled(style), field), HEX_COLOR)

    def testAChosenColorIsReturnedAsIs(self):
        context = applicationContextTestResource.contextStyled("classic", hubCapColor="#123456")

        self.assertEqual("#123456", gaugeColors.resolvedColor(context, "hubCapColor"))

    def testAutoGivesTheDefaultOfTheCurrentStyle(self):
        self.assertNotEqual(
            gaugeColors.resolvedColor(applicationContextTestResource.contextStyled("classic"), "bezelLightColor"),
            gaugeColors.resolvedColor(applicationContextTestResource.contextStyled("retro"), "bezelLightColor"),
        )

    def testTheMonochromeAccentFollowsTheNeedleUnlessChosen(self):
        self.assertEqual(
            gaugeColors.resolvedColor(applicationContextTestResource.contextStyled("classic"), "needleColor"),
            gaugeColors.resolvedColor(applicationContextTestResource.contextStyled("classic"), "accentColor"),
        )
        self.assertEqual("#123456", gaugeColors.resolvedColor(applicationContextTestResource.contextStyled("classic", accentColor="#123456"), "accentColor"))

    def testTheLabelFollowsTheNumbersUnlessChosen(self):
        context = applicationContextTestResource.contextStyled("classic", numberColor="#123456")

        self.assertEqual("#123456", gaugeColors.resolvedColor(context, "labelColor"))

    def testTheBarCardsDefaultsAreTheOnesTheyAreDrawnWith(self):
        self.assertEqual("#181825", gaugeColors.resolvedColor(applicationContextTestResource.contextStyled("classic"), "cardColor"))


if __name__ == "__main__":
    unittest.main()
