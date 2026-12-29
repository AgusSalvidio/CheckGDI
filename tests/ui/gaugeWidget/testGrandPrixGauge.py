import unittest

from src.config.configManager import ConfigManager
from src.core.zones import Zones
from src.ui import gaugeStyles
from src.ui.palette import GAUGE_GRAND_PRIX_LINES
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

SAFE, WARN, CRITICAL = "#00aa00", "#aaaa00", "#aa0000"
ZONES = Zones(2000, 6000, SAFE, WARN, CRITICAL)
CHOSEN = "#123456"
SIZE = 400


def drawn(count=0, **changes):
    design = designTestResource.designWith(**{"gaugeStyle": "grandprix", "zones": ZONES, **changes})
    return gaugeDrawingTestResource.drawnGauge(design, count, size=SIZE)


def boxColors(canvas):
    return [call.kwargs["fill"] for call in canvas.create_rectangle.call_args_list]


def textCall(canvas, text):
    return next(call for call in canvas.create_text.call_args_list if call.kwargs["text"] == text)


def lineColors(canvas):
    return {call.kwargs["fill"] for call in canvas.create_line.call_args_list}


class ShapeTest(unittest.TestCase):
    def testItIsListedAsARoundGauge(self):
        self.assertIn(("grandprix", "Grand Prix"), gaugeStyles.choices())
        self.assertFalse(gaugeStyles.isRectangular("grandprix"))

    def testTheScaleGoesFromTheBottomToTheRight(self):
        canvas = drawn(count=4321)
        zeroX, zeroY = textCall(canvas, "0").args
        tenX, tenY = textCall(canvas, "10").args

        self.assertAlmostEqual(SIZE / 2, zeroX)
        self.assertGreater(zeroY, SIZE / 2)
        self.assertAlmostEqual(SIZE / 2, tenY)
        self.assertGreater(tenX, SIZE / 2)

    def testTheReadoutSitsInTheOpeningOfTheDial(self):
        x, y = textCall(drawn(count=4321), "4321").args

        self.assertGreater(x, SIZE / 2)
        self.assertGreater(y, SIZE / 2)

    def testItsOwnNeedleIsTheTippedOne(self):
        drawing = gaugeDrawingTestResource.needleDrawing

        self.assertEqual(drawing("grandprix", "tipped"), drawing("grandprix", "auto"))
        self.assertNotEqual(drawing("grandprix", "line"), drawing("grandprix", "auto"))


class ZonesTest(unittest.TestCase):
    def testTheScaleShowsTheZonesWhateverTheCount(self):
        self.assertLessEqual({WARN, CRITICAL}, lineColors(drawn(0)))

    def testTheZonesOfTheThickArcCanBeHidden(self):
        self.assertTrue({WARN, CRITICAL}.isdisjoint(lineColors(drawn(showZoneSector=False, showTicks=False))))

    def testAZoneOutsideTheScaleIsNotDrawn(self):
        self.assertNotIn(CRITICAL, lineColors(drawn(zones=Zones(5000, 12000, SAFE, WARN, CRITICAL))))

    def testInMonoModeEverythingTakesTheAccent(self):
        canvas = drawn(9000, zoneMode="mono", accentColor="#ffffff")

        self.assertTrue({SAFE, WARN, CRITICAL}.isdisjoint(gaugeDrawingTestResource.colorsUsed(canvas)))
        self.assertEqual(["#ffffff"], boxColors(canvas))


class ReadoutBoxTest(unittest.TestCase):
    def testItTakesTheColorOfTheZoneTheCountIsIn(self):
        self.assertEqual([SAFE], boxColors(drawn(1000)))
        self.assertEqual([WARN], boxColors(drawn(3000)))
        self.assertEqual([CRITICAL], boxColors(drawn(9000)))

    def testTheDesignCanGiveItAColorOfItsOwn(self):
        for count in (1000, 9000):
            self.assertEqual([CHOSEN], boxColors(drawn(count, readoutBoxColor=CHOSEN)))

    def testTheCountCanBeReadOnAnyBox(self):
        onWhite = textCall(drawn(4321, readoutBoxColor="#ffffff"), "4321").kwargs["fill"]
        onBlack = textCall(drawn(4321, readoutBoxColor="#000000"), "4321").kwargs["fill"]

        self.assertEqual("#111111", onWhite)
        self.assertEqual(GAUGE_GRAND_PRIX_LINES, onBlack)

    def testItKeepsTheNumberColorOfTheDesignWhileItCanBeRead(self):
        canvas = drawn(4321, readoutBoxColor="#ffffff", numberColor="#0000aa")

        self.assertEqual("#0000aa", textCall(canvas, "4321").kwargs["fill"])

    def testItIsHiddenWithTheReadout(self):
        self.assertEqual([], boxColors(drawn(4321, showReadout=False)))

    def testTheEnvironmentCanSetItsColor(self):
        self.assertEqual("auto", ConfigManager(environment={}).gaugeDesign().readoutBoxColor)
        design = ConfigManager(environment={"GAUGE_READOUT_BOX_COLOR": "#FFFFFF"}).gaugeDesign()
        self.assertEqual("#ffffff", design.readoutBoxColor)


class ColorsTest(unittest.TestCase):
    def testEveryPartTakesTheColorOfTheDesign(self):
        fields = ("dialColor", "innerRingColor", "tickColor", "numberColor", "labelColor", "needleColor",
                  "needleTailColor", "accentColor", "hubRingColor", "hubCapColor", "readoutBoxColor")
        chosen = {field: f"#0000{i:02x}" for i, field in enumerate(fields, start=1)}

        self.assertLessEqual(set(chosen.values()), gaugeDrawingTestResource.colorsUsed(drawn(4321, **chosen)))


if __name__ == "__main__":
    unittest.main()
