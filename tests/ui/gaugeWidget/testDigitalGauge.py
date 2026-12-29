import unittest

from src.core.zones import Zones
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

SAFE, WARN, CRITICAL = "#00aa00", "#aaaa00", "#aa0000"
ZONES = Zones(2000, 6000, SAFE, WARN, CRITICAL)
RING, UNLIT, ACCENT = "#0000aa", "#333333", "#123456"


def drawn(count=0, **changes):
    design = designTestResource.designWith(
        **{"gaugeStyle": "digital", "zones": ZONES, "bezelLightColor": RING, "unlitColor": UNLIT, **changes})
    return gaugeDrawingTestResource.drawnGauge(design, count)


def bandsOf(canvas, color):
    return [call.args for call in canvas.create_polygon.call_args_list if call.kwargs["fill"] == color]


def bandColors(canvas):
    """The colors of the inner band: every ring piece but the scale."""
    return {call.kwargs["fill"] for call in canvas.create_polygon.call_args_list} - {RING}


def numbersOf(canvas):
    return {call.kwargs["text"]: call for call in canvas.create_text.call_args_list if "angle" in call.kwargs}


class BandTest(unittest.TestCase):
    def testNothingIsLitWithoutObjects(self):
        self.assertEqual({UNLIT}, bandColors(drawn(0)))

    def testItLightsEveryZoneUpToTheCount(self):
        self.assertEqual({SAFE, UNLIT}, bandColors(drawn(1000)))
        self.assertEqual({SAFE, WARN, UNLIT}, bandColors(drawn(3000)))
        self.assertLessEqual({SAFE, WARN, CRITICAL}, bandColors(drawn(9000)))

    def testTheLitPartGrowsWithTheCount(self):
        self.assertNotEqual(bandsOf(drawn(3000), WARN), bandsOf(drawn(4000), WARN))

    def testPastTheMaximumItIsAsFullAsAtTheMaximum(self):
        for color in (SAFE, WARN, CRITICAL):
            self.assertEqual(bandsOf(drawn(10000), color), bandsOf(drawn(25000), color))

    def testAZoneOutsideTheScaleIsNotDrawn(self):
        colors = bandColors(drawn(10000, zones=Zones(5000, 12000, SAFE, WARN, CRITICAL)))

        self.assertIn(WARN, colors)
        self.assertNotIn(CRITICAL, colors)

    def testInMonoModeEveryLitPartTakesTheAccent(self):
        self.assertLessEqual(bandColors(drawn(10000, zoneMode="mono", accentColor=ACCENT)), {ACCENT, UNLIT})


class ScaleRingTest(unittest.TestCase):
    def testTheRingStaysWholeWhateverTheCount(self):
        self.assertEqual(1, len(bandsOf(drawn(0), RING)))
        self.assertEqual(bandsOf(drawn(0), RING), bandsOf(drawn(9000), RING))

    def testItCarriesTheNumbersOfTheScale(self):
        self.assertEqual([str(n) for n in range(11)], list(numbersOf(drawn())))
        self.assertEqual({}, numbersOf(drawn(showNumbers=False)))

    def testTheNumbersFollowTheRingAndNoneIsUpsideDown(self):
        angles = {text: call.kwargs["angle"] % 360 for text, call in numbersOf(drawn()).items()}

        self.assertAlmostEqual(0, angles["5"])
        self.assertEqual(11, len({round(angle, 3) for angle in angles.values()}))
        for text, angle in angles.items():
            with self.subTest(number=text):
                self.assertTrue(angle <= 100 or angle >= 260, angle)


class TextsTest(unittest.TestCase):
    def testItOnlySaysTheCountTheScaleAndTheMultiplier(self):
        texts = gaugeDrawingTestResource.texts(drawn(4321))

        self.assertEqual({"4321", "x1000", *(str(n) for n in range(11))}, set(texts))


if __name__ == "__main__":
    unittest.main()
