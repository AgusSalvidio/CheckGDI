import unittest

from src.config.configManager import ConfigManager
from src.core.windowContext import WindowContext


class FakeBase:
    """Stands in for the application context: global settings the window shares."""

    def gdiMax(self):
        return 10000

    def viewStyle(self):
        return "gauge"


def design(**changes):
    return ConfigManager(environment={}).gaugeDesign().replacing(**changes)


class WindowContextTest(unittest.TestCase):
    def testStartsWithTheDesignItWasGiven(self):
        window = WindowContext(FakeBase(), design(gaugeStyle="retro"))

        self.assertEqual("retro", window.gaugeStyle())
        self.assertEqual(design(gaugeStyle="retro"), window.design())

    def testChangesStayInTheWindow(self):
        original = design()
        first = WindowContext(FakeBase(), original)
        second = WindowContext(FakeBase(), original)

        first.setGaugeStyle("jdm")
        first.setNeedleThickness(2)

        self.assertEqual(("jdm", 2.0), (first.gaugeStyle(), first.needleThickness()))
        self.assertEqual(("classic", 1.0), (second.gaugeStyle(), second.needleThickness()))

    def testZonesAreTheOnesOfTheWindowDesign(self):
        window = WindowContext(FakeBase(), design())

        window.setZones(window.zones().replacing(warnThreshold=5))

        self.assertEqual(5, window.zones().warnThreshold)

    def testSharedSettingsComeFromTheApplication(self):
        window = WindowContext(FakeBase(), design())

        self.assertEqual(10000, window.gdiMax())
        self.assertEqual("gauge", window.viewStyle())

    def testCancellingAnEditSessionRestoresTheDesign(self):
        window = WindowContext(FakeBase(), design())
        window.beginEditSession()
        window.setGaugeStyle("jdm")

        window.cancelEditSession()

        self.assertEqual("classic", window.gaugeStyle())

    def testCommittingAnEditSessionKeepsTheChanges(self):
        window = WindowContext(FakeBase(), design())
        window.beginEditSession()
        window.setGaugeStyle("jdm")

        window.commitEditSession()
        window.cancelEditSession()

        self.assertEqual("jdm", window.gaugeStyle())


if __name__ == "__main__":
    unittest.main()
