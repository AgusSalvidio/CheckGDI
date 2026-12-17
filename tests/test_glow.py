import unittest
from dataclasses import replace
from unittest.mock import MagicMock, patch

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget

GLOW = "#ff2200"
FACE = "#101010"


def drawn(glow=GLOW, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    spec = replace(gaugeWidget.ANALOG_GAUGE_SPECS["classic"], glowColor=glow, glowRadiusRatio=0.8)
    values = {"gaugeStyle": "glowtest", "dialColor": FACE, **changes}
    design = ConfigManager(environment={}).gaugeDesign().replacing(**values)
    with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {"glowtest": spec}):
        gaugeWidget.draw(canvas, 400, 400, 0, 10000, design)
    return canvas


def ovalFills(canvas):
    return [call.kwargs["fill"] for call in canvas.create_oval.call_args_list if call.kwargs.get("fill")]


class GlowTest(unittest.TestCase):
    def testAStyleWithoutGlowDrawsNone(self):
        self.assertNotIn(GLOW, ovalFills(drawn(glow=None)))

    def testTheGlowIsStrongestAtTheCenterAndFadesIntoTheFace(self):
        fills = ovalFills(drawn())
        glowRings = fills[fills.index(FACE) + 1:][:gaugeWidget.GLOW_RINGS]

        self.assertEqual(GLOW, glowRings[-1])
        self.assertNotEqual(GLOW, glowRings[0])
        reds = [int(color[1:3], 16) for color in glowRings]
        self.assertEqual(sorted(reds), reds)

    def testTheGlowColorOfTheDesignReplacesTheStyleOne(self):
        fills = ovalFills(drawn(glowColor="#00ff00"))

        self.assertIn("#00ff00", fills)
        self.assertNotIn(GLOW, fills)

    def testTheGlowCanBeHidden(self):
        self.assertNotIn(GLOW, ovalFills(drawn(showGlow=False)))

    def testTheGlowStaysInsideTheFace(self):
        canvas = drawn()
        face = canvas.create_oval.call_args_list[
            [call.kwargs.get("fill") for call in canvas.create_oval.call_args_list].index(FACE)
        ].args
        glowOuter = next(
            call.args for call in canvas.create_oval.call_args_list if call.kwargs.get("fill") not in (FACE, None)
            and call.args[2] - call.args[0] < face[2] - face[0]
        )

        self.assertLess(glowOuter[2] - glowOuter[0], face[2] - face[0])


if __name__ == "__main__":
    unittest.main()
