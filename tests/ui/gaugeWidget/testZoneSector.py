import unittest
from dataclasses import replace

from src.core.zones import Zones
from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

SAFE, WARN, CRITICAL = "#00aa00", "#aaaa00", "#aa0000"
ZONES = Zones(2000, 6000, SAFE, WARN, CRITICAL)


def sectorSpec(sector):
    return replace(ANALOG_GAUGE_SPECS["classic"], zoneSector=sector)


def drawn(sector, **changes):
    design = designTestResource.designWith(**{"zones": ZONES, "tickColor": "#101010", **changes})
    return gaugeDrawingTestResource.drawnGaugeOfSpec(sectorSpec(sector), design)


def polygonColors(canvas):
    return [call.kwargs["fill"] for call in canvas.create_polygon.call_args_list]


class ZoneSectorTest(unittest.TestCase):
    def testAStyleWithoutASectorDrawsNone(self):
        self.assertNotIn(CRITICAL, polygonColors(drawn(None)))

    def testTheSectorFillsOnlyTheRedZone(self):
        colors = polygonColors(drawn((0.0, 0.8)))

        self.assertIn(CRITICAL, colors)
        self.assertNotIn(WARN, colors)
        self.assertNotIn(SAFE, colors)

    def testTheSectorFollowsTheZonesOfTheDesign(self):
        moved = Zones(9000, 9500, SAFE, WARN, CRITICAL)

        original = drawn((0.0, 0.8)).create_polygon.call_args_list[0].args
        shifted = drawn((0.0, 0.8), zones=moved).create_polygon.call_args_list[0].args

        self.assertNotEqual(original, shifted)

    def testInMonoModeTheSectorIsOneBlockInTheAccentColor(self):
        colors = polygonColors(drawn((0.0, 0.8), zoneMode="mono", accentColor="#123456"))

        self.assertIn("#123456", colors)
        self.assertNotIn(WARN, colors)
        self.assertNotIn(CRITICAL, colors)

    def testInMonoModeTheBlockCoversTheSameRedZone(self):
        multicolor = drawn((0.0, 0.8)).create_polygon.call_args_list[0].args
        mono = drawn((0.0, 0.8), zoneMode="mono", accentColor="#123456").create_polygon.call_args_list[0].args

        self.assertEqual(multicolor, mono)

    def testTheSectorCanBeHidden(self):
        colors = polygonColors(drawn((0.0, 0.8), showZoneSector=False))

        self.assertNotIn(CRITICAL, colors)

    def testAZoneBeyondTheScaleDrawsNothing(self):
        beyond = Zones(20000, 30000, SAFE, WARN, CRITICAL)

        colors = polygonColors(drawn((0.0, 0.8), zones=beyond))

        self.assertNotIn(WARN, colors)
        self.assertNotIn(CRITICAL, colors)

    def testABandSectorKeepsAHoleInTheMiddle(self):
        wedge = drawn((0.0, 0.8)).create_polygon.call_args_list[0].args
        band = drawn((0.7, 0.9)).create_polygon.call_args_list[0].args

        self.assertGreater(len(band), len(wedge))


def lineColors(canvas):
    return {call.kwargs.get("fill") for call in canvas.create_line.call_args_list}


class SectorTicksTest(unittest.TestCase):
    """The sector already shows the zones, so the ticks need not."""

    def testWithTheSectorShownTheTicksKeepTheirOwnColor(self):
        colors = lineColors(drawn((0.0, 0.8)))

        self.assertIn("#101010", colors)
        self.assertNotIn(WARN, colors)
        self.assertNotIn(CRITICAL, colors)

    def testWithTheSectorHiddenTheTicksShowTheZonesAgain(self):
        colors = lineColors(drawn((0.0, 0.8), showZoneSector=False))

        self.assertIn(WARN, colors)
        self.assertIn(CRITICAL, colors)

    def testAStyleWithoutASectorTintsItsTicks(self):
        self.assertIn(WARN, lineColors(drawn(None)))


if __name__ == "__main__":
    unittest.main()
