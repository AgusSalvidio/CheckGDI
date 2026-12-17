import math
import unittest
from dataclasses import replace
from unittest.mock import MagicMock, patch

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget

DIAL = "#abcdef"
GLOW = "#fe0000"
SIZE = 400
RADIUS = SIZE * 0.47


def drawn(faceCut, styleName="compact", **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    spec = replace(gaugeWidget.ANALOG_GAUGE_SPECS[styleName], faceCut=faceCut)
    values = {"gaugeStyle": "cuttest", "dialColor": DIAL, **changes}
    design = ConfigManager(environment={}).gaugeDesign().replacing(**values)
    with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {"cuttest": spec}):
        gaugeWidget.draw(canvas, SIZE, SIZE, 0, 10000, design)
    return canvas


def ysOf(call):
    return call.args[1::2]


def allYs(canvas):
    return [y for call in canvas.method_calls if call[0].startswith("create_") for y in ysOf(call)]


def allXs(canvas):
    return [x for call in canvas.method_calls if call[0].startswith("create_") for x in call.args[0::2]]


def shapesFilled(canvas, color):
    return [call for call in canvas.method_calls
            if call[0] in ("create_oval", "create_polygon") and call.kwargs.get("fill") == color]


class RoundDialTest(unittest.TestCase):
    def testADialWithoutACutIsAWholeCircle(self):
        canvas = drawn(None, styleName="classic")

        self.assertAlmostEqual(2 * RADIUS, max(allYs(canvas)) - min(allYs(canvas)), places=3)
        self.assertEqual("create_oval", shapesFilled(canvas, DIAL)[0][0])


class CutDialTest(unittest.TestCase):
    def testNothingIsDrawnUnderTheCut(self):
        canvas = drawn(0.2)
        height = max(allYs(canvas)) - min(allYs(canvas))

        self.assertLess(height, 2 * RADIUS * 0.75)
        self.assertAlmostEqual(2 * RADIUS, max(allXs(canvas)) - min(allXs(canvas)), delta=1)

    def testTheBottomIsAStraightLine(self):
        canvas = drawn(0.2)
        bottom = max(allYs(canvas))
        outermost = canvas.create_polygon.call_args_list[0].args
        onTheBottom = [x for x, y in zip(outermost[0::2], outermost[1::2]) if abs(y - bottom) < 1e-6]

        self.assertGreater(max(onTheBottom) - min(onTheBottom), RADIUS)

    def testTheBezelRunsAlongTheCutAsThickAsAroundTheArc(self):
        canvas = drawn(0.2)
        faceRadius = RADIUS * gaugeWidget.ANALOG_GAUGE_SPECS["compact"].faceRadiusRatio
        face = shapesFilled(canvas, DIAL)[0]

        self.assertEqual("create_polygon", face[0])
        self.assertAlmostEqual(RADIUS - faceRadius, max(allYs(canvas)) - max(ysOf(face)), places=3)

    def testTheDialIsCenteredInItsSpace(self):
        ys = allYs(drawn(0.2))

        self.assertAlmostEqual(SIZE / 2, (max(ys) + min(ys)) / 2, places=3)

    def testADeeperCutLeavesLess(self):
        shallow, deep = allYs(drawn(0.6)), allYs(drawn(0.1))

        self.assertLess(max(deep) - min(deep), max(shallow) - min(shallow))

    def testTheGlowStaysInsideTheFace(self):
        canvas = drawn(0.2, glowColor=GLOW)
        face = shapesFilled(canvas, DIAL)[0]
        glow = shapesFilled(canvas, GLOW)

        self.assertTrue(glow)
        self.assertLessEqual(max(y for call in glow for y in ysOf(call)), max(ysOf(face)) + 1e-6)


class CompactTest(unittest.TestCase):
    def testItsScaleEndsAboveTheCut(self):
        spec = gaugeWidget.ANALOG_GAUGE_SPECS["compact"]

        for angle in (spec.angleStart, spec.angleStart + spec.angleSweep):
            self.assertLess(math.sin(math.radians(angle)), spec.faceCut)

    def testItHasAThinnerBezelThanBefore(self):
        self.assertGreaterEqual(gaugeWidget.ANALOG_GAUGE_SPECS["compact"].faceRadiusRatio, 0.9)


if __name__ == "__main__":
    unittest.main()
