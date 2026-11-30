import unittest

from src.ui import gaugeWidget
from src.ui.palette import COLOR_GREEN, COLOR_YELLOW, COLOR_RED

WARN = 100
CRITICAL = 300


class ColorForCountTest(unittest.TestCase):
    def colorFor(self, count):
        return gaugeWidget.colorForCount(count, WARN, CRITICAL)

    def testBelowWarnThresholdIsGreen(self):
        self.assertEqual(COLOR_GREEN, self.colorFor(WARN - 1))

    def testExactlyAtWarnThresholdIsYellow(self):
        self.assertEqual(COLOR_YELLOW, self.colorFor(WARN))

    def testBetweenThresholdsIsYellow(self):
        self.assertEqual(COLOR_YELLOW, self.colorFor(CRITICAL - 1))

    def testExactlyAtCriticalThresholdIsRed(self):
        self.assertEqual(COLOR_RED, self.colorFor(CRITICAL))

    def testAboveCriticalThresholdIsRed(self):
        self.assertEqual(COLOR_RED, self.colorFor(CRITICAL + 1000))


if __name__ == "__main__":
    unittest.main()
