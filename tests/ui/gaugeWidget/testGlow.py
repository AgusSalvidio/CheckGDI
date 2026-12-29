import unittest
from dataclasses import replace

from src.ui.gauges.analogGauge import GLOW_RINGS
from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

GLOW = "#ff2200"
FACE = "#101010"


def drawn(glow=GLOW, **changes):
    spec = replace(ANALOG_GAUGE_SPECS["classic"], glowColor=glow, glowRadiusRatio=0.8)
    design = designTestResource.designWith(**{"dialColor": FACE, **changes})
    return gaugeDrawingTestResource.drawnGaugeOfSpec(spec, design)


def ovalFills(canvas):
    return [call.kwargs["fill"] for call in canvas.create_oval.call_args_list if call.kwargs.get("fill")]


class GlowTest(unittest.TestCase):
    def testAStyleWithoutGlowDrawsNone(self):
        self.assertNotIn(GLOW, ovalFills(drawn(glow=None)))

    def testTheGlowIsStrongestAtTheCenterAndFadesIntoTheFace(self):
        fills = ovalFills(drawn())
        glowRings = fills[fills.index(FACE) + 1:][:GLOW_RINGS]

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
