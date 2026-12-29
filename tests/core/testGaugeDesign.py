import unittest

from src.core.gaugeDesign import NEEDLE_THICKNESS_MAX, NEEDLE_THICKNESS_MIN, GaugeDesign
from src.core.zones import Zones

ZONES = Zones(100, 300, "#00ff00", "#ffff00", "#ff0000")


def design(**changes):
    values = dict(
        gaugeStyle="classic", needleStyle="classic", needleColor="auto", zoneMode="multicolor",
        accentColor="auto", numberColor="auto", dialColor="auto", needleThickness=1.0,
        fontFamily="auto", zones=ZONES, bezelLightColor="auto", bezelDarkColor="auto", tickColor="auto",
    )
    return GaugeDesign(**{**values, **changes})


class GaugeDesignTest(unittest.TestCase):
    def testRoundTripKeepsEveryValue(self):
        original = design(gaugeStyle="jdm", needleThickness=2.5, zones=Zones(1, 2, "#111111", "#222222", "#333333"))

        self.assertEqual(original, GaugeDesign.fromDict(original.toDict(), design()))

    def testSavedValuesAreAPlainDictionary(self):
        saved = design().toDict()

        self.assertEqual("classic", saved["gaugeStyle"])
        self.assertEqual(ZONES.toDict(), saved["zones"])

    def testMissingValuesComeFromTheDefaultDesign(self):
        restored = GaugeDesign.fromDict({"gaugeStyle": "retro"}, design(fontFamily="consolas"))

        self.assertEqual("retro", restored.gaugeStyle)
        self.assertEqual("consolas", restored.fontFamily)
        self.assertEqual(ZONES, restored.zones)

    def testPartialZonesAreCompletedFromTheDefaultZones(self):
        restored = GaugeDesign.fromDict({"zones": {"warnColor": "#abcdef"}}, design())

        self.assertEqual("#abcdef", restored.zones.warnColor)
        self.assertEqual(300, restored.zones.criticalThreshold)

    def testNeedleThicknessIsAlwaysANumber(self):
        self.assertEqual(2.0, GaugeDesign.fromDict({"needleThickness": "2"}, design()).needleThickness)

    def testNeedleThicknessStaysWithinItsLimits(self):
        self.assertEqual(NEEDLE_THICKNESS_MAX, design().replacing(needleThickness=99).needleThickness)
        self.assertEqual(NEEDLE_THICKNESS_MIN, design().replacing(needleThickness=0).needleThickness)
        self.assertEqual(NEEDLE_THICKNESS_MAX, GaugeDesign.fromDict({"needleThickness": 99}, design()).needleThickness)

    def testUnknownSavedValuesAreIgnored(self):
        self.assertEqual(design(), GaugeDesign.fromDict({"somethingNew": 1}, design()))

    def testChangingAValueGivesANewDesignAndKeepsTheRest(self):
        original = design()

        changed = original.replacing(gaugeStyle="veglia")

        self.assertEqual("veglia", changed.gaugeStyle)
        self.assertEqual("classic", original.gaugeStyle)
        self.assertEqual(original.zones, changed.zones)


if __name__ == "__main__":
    unittest.main()
