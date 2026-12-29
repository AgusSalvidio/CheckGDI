import unittest
from dataclasses import replace
from unittest.mock import MagicMock, patch

from src.config.configManager import ConfigManager
from src.core.zones import Zones
from src.ui import gaugeColors, gaugeWidget
from tests.test_gaugeColors import contextFor

TICKS, MAJOR = "#101010", "#eeeeee"
# Zones past the end of the scale, so no tick takes a zone color.
NO_ZONES = Zones(20000, 30000, "#00aa00", "#aaaa00", "#aa0000")


def drawn(styleMajorColor=None, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    spec = replace(gaugeWidget.ANALOG_GAUGE_SPECS["classic"], majorTickColor=styleMajorColor)
    values = {"gaugeStyle": "majortest", "zones": NO_ZONES, "tickColor": TICKS, **changes}
    design = ConfigManager(environment={}).gaugeDesign().replacing(**values)
    with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {"majortest": spec}):
        gaugeWidget.draw(canvas, 400, 400, 0, 10000, design)
    return canvas


def tickColors(canvas, major):
    """Colors of the major ticks (drawn wider) or of the minor ones (1 px)."""
    return {call.kwargs["fill"] for call in canvas.create_line.call_args_list
            if "width" in call.kwargs and (call.kwargs["width"] > 1) == major and call.kwargs["fill"] in (TICKS, MAJOR, "#123456")}


class MajorTicksTest(unittest.TestCase):
    def testMajorTicksFollowTheTickColorWhileNothingGivesThemTheirOwn(self):
        canvas = drawn()

        self.assertEqual({TICKS}, tickColors(canvas, major=True))
        self.assertEqual({TICKS}, tickColors(canvas, major=False))

    def testAStyleCanGiveItsMajorTicksTheirOwnColor(self):
        canvas = drawn(styleMajorColor=MAJOR)

        self.assertEqual({MAJOR}, tickColors(canvas, major=True))
        self.assertEqual({TICKS}, tickColors(canvas, major=False))

    def testTheDesignCanChooseTheColorOfTheMajorTicks(self):
        canvas = drawn(styleMajorColor=MAJOR, majorTickColor="#123456")

        self.assertEqual({"#123456"}, tickColors(canvas, major=True))
        self.assertEqual({TICKS}, tickColors(canvas, major=False))


class MajorTickSettingTest(unittest.TestCase):
    def testItIsAutoUnlessTheEnvironmentSetsIt(self):
        self.assertEqual("auto", ConfigManager(environment={}).gaugeDesign().majorTickColor)
        configured = ConfigManager(environment={"GAUGE_MAJOR_TICK_COLOR": "#111111"}).gaugeDesign()
        self.assertEqual("#111111", configured.majorTickColor)

    def testItsSwatchFollowsTheTickColorInAStyleWithoutItsOwn(self):
        context = contextFor("classic", tickColor="#222222")

        self.assertEqual("#222222", gaugeColors.resolvedColor(context, "majorTickColor"))

    def testItsSwatchShowsTheColorOfAStyleThatHasItsOwn(self):
        spec = replace(gaugeWidget.ANALOG_GAUGE_SPECS["classic"], majorTickColor=MAJOR)

        with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {"majortest": spec}):
            swatch = gaugeColors.resolvedColor(contextFor("majortest", tickColor="#222222"), "majorTickColor")

        self.assertEqual(MAJOR, swatch)


if __name__ == "__main__":
    unittest.main()
