import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget
from src.ui.palette import (
    GAUGE_HUB, GAUGE_HUB_RING, GAUGE_NEEDLE_TAIL, GAUGE_RETRO_TICK,
    GAUGE_JDM_BAR_UNLIT, GAUGE_JDM_BAR_LIT, GAUGE_TELEMETRY_BAR_UNLIT, GAUGE_TELEMETRY_LED_ON,
    GAUGE_TELEMETRY_LED_OFF, GAUGE_TELEMETRY_BAR_LOW, GAUGE_TELEMETRY_BAR_MID, GAUGE_TELEMETRY_BAR_HIGH,
    GAUGE_DIGITAL_TRACK, GAUGE_DIGITAL_LABEL,
)

CHOSEN = "#123456"


def drawn(gaugeStyle="classic", count=0, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=gaugeStyle, **changes)
    gaugeWidget.draw(canvas, 400, 400, count, 10000, design)
    return canvas


def colorsUsed(canvas):
    return {call.kwargs.get("fill") or call.kwargs.get("outline") for call in canvas.method_calls}


class AnalogPartsTest(unittest.TestCase):
    def testHubUsesTheStyleColorsByDefault(self):
        colors = colorsUsed(drawn())

        self.assertIn(GAUGE_HUB_RING, colors)
        self.assertIn(GAUGE_HUB, colors)

    def testHubRingAndCapUseTheColorsOfTheDesign(self):
        colors = colorsUsed(drawn(hubRingColor="#111111", hubCapColor="#222222"))

        self.assertIn("#111111", colors)
        self.assertIn("#222222", colors)
        self.assertNotIn(GAUGE_HUB_RING, colors)
        self.assertNotIn(GAUGE_HUB, colors)

    def testNeedleTailUsesTheColorOfTheDesign(self):
        self.assertIn(GAUGE_NEEDLE_TAIL, colorsUsed(drawn(bezelDarkColor="#999999")))
        colors = colorsUsed(drawn(needleTailColor=CHOSEN, bezelDarkColor="#999999"))

        self.assertIn(CHOSEN, colors)
        self.assertNotIn(GAUGE_NEEDLE_TAIL, colors)

    def testSportNeedleStripeFollowsTheNumberColor(self):
        self.assertIn(CHOSEN, colorsUsed(drawn(needleStyle="sport", numberColor=CHOSEN)))

    def testInnerRingIsOnlyDrawnWhenTheStyleOrTheDesignAsksForIt(self):
        self.assertNotIn(CHOSEN, colorsUsed(drawn("classic")))
        self.assertIn(CHOSEN, colorsUsed(drawn("classic", innerRingColor=CHOSEN)))
        self.assertIn(GAUGE_RETRO_TICK, colorsUsed(drawn("retro")))

    def testLabelTakesTheNumberColorUnlessItHasItsOwn(self):
        canvas = drawn("classic", numberColor="#aaaaaa")
        labelColors = {c.kwargs["fill"] for c in canvas.create_text.call_args_list if "GDI" in str(c.kwargs.get("text"))}
        self.assertEqual({"#aaaaaa"}, labelColors)

        canvas = drawn("classic", numberColor="#aaaaaa", labelColor=CHOSEN)
        labelColors = {c.kwargs["fill"] for c in canvas.create_text.call_args_list if "GDI" in str(c.kwargs.get("text"))}
        self.assertEqual({CHOSEN}, labelColors)


class FlatPartsTest(unittest.TestCase):
    def testJdmUnlitSegmentsAndLitColorUseTheDesign(self):
        self.assertIn(GAUGE_JDM_BAR_UNLIT, colorsUsed(drawn("jdm", 1000)))
        colors = colorsUsed(drawn("jdm", 1000, unlitColor="#111111", litColor="#222222"))

        self.assertIn("#111111", colors)
        self.assertIn("#222222", colors)
        self.assertNotIn(GAUGE_JDM_BAR_UNLIT, colors)
        self.assertNotIn(GAUGE_JDM_BAR_LIT, colors)

    def testTelemetryBarsLedsAndGradientUseTheDesign(self):
        defaults = colorsUsed(drawn("telemetry", 500))
        self.assertTrue({GAUGE_TELEMETRY_BAR_UNLIT, GAUGE_TELEMETRY_LED_OFF} <= defaults)
        colors = colorsUsed(drawn(
            "telemetry", 5000, unlitColor="#111111", ledOnColor="#222222", ledOffColor="#333333",
            gradientLowColor="#444444", gradientMidColor="#444444", gradientHighColor="#444444",
        ))

        self.assertTrue({"#111111", "#222222", "#333333", "#444444"} <= colors)
        self.assertNotIn(GAUGE_TELEMETRY_BAR_UNLIT, colors)
        self.assertNotIn(GAUGE_TELEMETRY_LED_OFF, colors)
        self.assertNotIn(GAUGE_TELEMETRY_LED_ON, colors)
        self.assertNotIn(GAUGE_TELEMETRY_BAR_LOW, colors)
        self.assertNotIn(GAUGE_TELEMETRY_BAR_MID, colors)
        self.assertNotIn(GAUGE_TELEMETRY_BAR_HIGH, colors)

    def testDigitalTrackAndLabelUseTheDesign(self):
        defaults = colorsUsed(drawn("digital", 1000))
        self.assertTrue({GAUGE_DIGITAL_TRACK, GAUGE_DIGITAL_LABEL} <= defaults)
        colors = colorsUsed(drawn("digital", 1000, unlitColor="#111111", labelColor="#222222"))

        self.assertTrue({"#111111", "#222222"} <= colors)
        self.assertNotIn(GAUGE_DIGITAL_TRACK, colors)
        self.assertNotIn(GAUGE_DIGITAL_LABEL, colors)


class EnvironmentPartsTest(unittest.TestCase):
    def testTheEnvironmentSetsTheStartingColors(self):
        design = ConfigManager(environment={"GAUGE_HUB_RING_COLOR": "#ABCDEF", "GAUGE_LIT_COLOR": "#010203"}).gaugeDesign()

        self.assertEqual("#abcdef", design.hubRingColor)
        self.assertEqual("#010203", design.litColor)
        self.assertEqual("auto", design.hubCapColor)


if __name__ == "__main__":
    unittest.main()
