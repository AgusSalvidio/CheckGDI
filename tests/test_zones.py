import unittest

from src.core.zones import Zones

SAFE = "#00ff00"
WARN = "#ffff00"
CRITICAL = "#ff0000"


def zones(warnThreshold=100, criticalThreshold=300):
    return Zones(warnThreshold, criticalThreshold, SAFE, WARN, CRITICAL)


class ZonesColorTest(unittest.TestCase):
    def testBelowWarnThresholdIsSafe(self):
        self.assertEqual(SAFE, zones().colorFor(99))

    def testExactlyAtWarnThresholdIsWarn(self):
        self.assertEqual(WARN, zones().colorFor(100))

    def testBetweenThresholdsIsWarn(self):
        self.assertEqual(WARN, zones().colorFor(299))

    def testExactlyAtCriticalThresholdIsCritical(self):
        self.assertEqual(CRITICAL, zones().colorFor(300))

    def testAboveCriticalThresholdIsCritical(self):
        self.assertEqual(CRITICAL, zones().colorFor(10000))

    def testSafeColorCanBeOverriddenButOtherZonesKeepTheirs(self):
        self.assertEqual("#123456", zones().colorFor(0, safeColor="#123456"))
        self.assertEqual(WARN, zones().colorFor(150, safeColor="#123456"))
        self.assertEqual(CRITICAL, zones().colorFor(300, safeColor="#123456"))


class ZonesValidationTest(unittest.TestCase):
    def testWarnAboveCriticalIsRejected(self):
        with self.assertRaises(ValueError):
            zones(warnThreshold=400, criticalThreshold=300)

    def testNegativeThresholdIsRejected(self):
        with self.assertRaises(ValueError):
            zones(warnThreshold=-1)

    def testEqualThresholdsAreAllowedAndCriticalWins(self):
        self.assertEqual(CRITICAL, zones(200, 200).colorFor(200))

    def testReplacingAValueKeepsTheRest(self):
        changed = zones().replacing(warnThreshold=150, warnColor="#abcdef")

        self.assertEqual(Zones(150, 300, SAFE, "#abcdef", CRITICAL), changed)

    def testReplacingWithInvalidThresholdsIsRejected(self):
        with self.assertRaises(ValueError):
            zones().replacing(warnThreshold=500)


class ZonesFractionTest(unittest.TestCase):
    def testThresholdsAsFractionsOfTheScale(self):
        self.assertEqual(0.01, zones().warnFraction(10000))
        self.assertEqual(0.03, zones().criticalFraction(10000))


class ZonesSerializationTest(unittest.TestCase):
    def testRoundTripKeepsEveryValue(self):
        original = Zones(120, 340, "#111111", "#222222", "#333333")
        self.assertEqual(original, Zones.fromDict(original.toDict(), zones()))

    def testMissingKeysFallBackToTheGivenDefaults(self):
        default = zones(120, 340)
        self.assertEqual(default, Zones.fromDict({}, default))

    def testPartialDictOverridesOnlyThoseValues(self):
        restored = Zones.fromDict({"warnColor": "#abcdef"}, zones())
        self.assertEqual("#abcdef", restored.colorFor(150))
        self.assertEqual(CRITICAL, restored.colorFor(300))

    def testInvalidSavedThresholdsFallBackToDefaults(self):
        default = zones()
        self.assertEqual(default, Zones.fromDict({"warnThreshold": 900, "criticalThreshold": 10}, default))


if __name__ == "__main__":
    unittest.main()
