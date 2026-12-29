import unittest

from src.core.windowContext import WindowContext
from tests.testResources.designTestResource import designTestResource


class FakeBase:
    """Stands in for the application context: global settings the window shares."""

    def gdiMax(self):
        return 10000

    def viewStyle(self):
        return "gauge"


class FullBase(FakeBase):
    """An application context with what a separate window shares, and what belongs to the main window only."""

    def displayNameFor(self, process):
        return f"named {process}"

    def nameOf(self, process):
        return f"name of {process}"

    def suggestedNameFor(self, process):
        return f"suggestion for {process}"

    def renameProcess(self, process, name):
        self.renamed = (process, name)

    def showBar(self):
        return True

    def showPercentage(self):
        return False

    def defaultZones(self):
        return "default zones"

    def setViewStyle(self, viewStyle):
        raise AssertionError("a separate window must not change the view of the app")

    def profileNames(self):
        return ["Default"]

    def setActiveProfile(self, name):
        raise AssertionError("a separate window must not switch profiles")

    def detach(self, process):
        raise AssertionError("a separate window must not detach processes")


class WindowContextTest(unittest.TestCase):
    def testStartsWithTheDesignItWasGiven(self):
        window = WindowContext(FakeBase(), designTestResource.designWith(gaugeStyle="retro"))

        self.assertEqual("retro", window.design().gaugeStyle)
        self.assertEqual(designTestResource.designWith(gaugeStyle="retro"), window.design())

    def testChangesStayInTheWindow(self):
        original = designTestResource.defaultDesign()
        first = WindowContext(FakeBase(), original)
        second = WindowContext(FakeBase(), original)

        designTestResource.change(first, gaugeStyle="jdm")
        designTestResource.change(first, needleThickness=2)

        self.assertEqual(("jdm", 2.0), (first.design().gaugeStyle, first.design().needleThickness))
        self.assertEqual(("classic", 1.0), (second.design().gaugeStyle, second.design().needleThickness))

    def testZonesAreTheOnesOfTheWindowDesign(self):
        window = WindowContext(FakeBase(), designTestResource.defaultDesign())

        designTestResource.change(window, zones=window.design().zones.replacing(warnThreshold=5))

        self.assertEqual(5, window.design().zones.warnThreshold)

    def testItSharesWhatASeparateWindowNeedsFromTheApplication(self):
        base = FullBase()
        window = WindowContext(base, designTestResource.defaultDesign())

        window.renameProcess("abt", "Caja 1")

        self.assertEqual(
            ("named abt", "name of abt", "suggestion for abt", 10000, "gauge", True, False, "default zones"),
            (window.displayNameFor("abt"), window.nameOf("abt"), window.suggestedNameFor("abt"), window.gdiMax(),
             window.viewStyle(), window.showBar(), window.showPercentage(), window.defaultZones()),
        )
        self.assertEqual(("abt", "Caja 1"), base.renamed)

    def testItDoesNotOfferWhatOnlyTheMainWindowDoes(self):
        window = WindowContext(FullBase(), designTestResource.defaultDesign())

        for name in ("setViewStyle", "profileNames", "setActiveProfile", "detach"):
            with self.subTest(message=name):
                self.assertFalse(hasattr(window, name))

    def testCancellingAnEditSessionRestoresTheDesign(self):
        window = WindowContext(FakeBase(), designTestResource.defaultDesign())
        window.beginEditSession()
        designTestResource.change(window, gaugeStyle="jdm")

        window.cancelEditSession()

        self.assertEqual("classic", window.design().gaugeStyle)

    def testCommittingAnEditSessionKeepsTheChanges(self):
        window = WindowContext(FakeBase(), designTestResource.defaultDesign())
        window.beginEditSession()
        designTestResource.change(window, gaugeStyle="jdm")

        window.commitEditSession()
        window.cancelEditSession()

        self.assertEqual("jdm", window.design().gaugeStyle)


if __name__ == "__main__":
    unittest.main()
