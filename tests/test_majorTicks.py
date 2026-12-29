import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.core.zones import Zones
from src.ui import gaugeColors, gaugeWidget
from tests.testResources.applicationContextTestResource import applicationContextTestResource

TICKS, CHOSEN = "#101010", "#123456"
# Zones past the end of the scale, so no tick takes a zone color.
NO_ZONES = Zones(20000, 30000, "#00aa00", "#aaaa00", "#aa0000")


def drawn(**changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    values = {"gaugeStyle": "classic", "zones": NO_ZONES, "tickColor": TICKS, **changes}
    design = ConfigManager(environment={}).gaugeDesign().replacing(**values)
    gaugeWidget.draw(canvas, 400, 400, 0, 10000, design)
    return canvas


def tickColors(canvas, major):
    """Colors of the major ticks (drawn wider) or of the minor ones (1 px)."""
    return {call.kwargs["fill"] for call in canvas.create_line.call_args_list
            if "width" in call.kwargs and (call.kwargs["width"] > 1) == major and call.kwargs["fill"] in (TICKS, CHOSEN)}


class MajorTicksTest(unittest.TestCase):
    def testMajorTicksFollowTheTickColorByDefault(self):
        canvas = drawn()

        self.assertEqual({TICKS}, tickColors(canvas, major=True))
        self.assertEqual({TICKS}, tickColors(canvas, major=False))

    def testTheDesignCanChooseTheColorOfTheMajorTicks(self):
        canvas = drawn(majorTickColor=CHOSEN)

        self.assertEqual({CHOSEN}, tickColors(canvas, major=True))
        self.assertEqual({TICKS}, tickColors(canvas, major=False))


class MajorTickSettingTest(unittest.TestCase):
    def testItIsAutoUnlessTheEnvironmentSetsIt(self):
        self.assertEqual("auto", ConfigManager(environment={}).gaugeDesign().majorTickColor)
        configured = ConfigManager(environment={"GAUGE_MAJOR_TICK_COLOR": "#111111"}).gaugeDesign()
        self.assertEqual("#111111", configured.majorTickColor)

    def testItsSwatchFollowsTheTickColor(self):
        context = applicationContextTestResource.contextStyled("classic", tickColor="#222222")

        self.assertEqual("#222222", gaugeColors.resolvedColor(context, "majorTickColor"))



if __name__ == "__main__":
    unittest.main()
