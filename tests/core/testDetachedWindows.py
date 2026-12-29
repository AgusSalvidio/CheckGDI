import unittest

from src.core.detachedWindows import DetachedWindows
from src.core.process import Process
from tests.testResources.designTestResource import designTestResource

BASE = object()  # the application context the windows share their settings with
ABT, OTHER_ABT, BELL = (Process.composedOf(name="abt.exe", pid=10), Process.composedOf(name="abt.exe", pid=20),
                        Process.composedOf(name="bell.exe", pid=5))


def windows(remembered=None, remember=True):
    return DetachedWindows(BASE, remembered, remember)


class DetachingTest(unittest.TestCase):
    def testADetachedProcessGetsAWindowWithTheDesignItWasDetachedWith(self):
        detached = windows()

        self.assertTrue(detached.detach(ABT, designTestResource.designWith(gaugeStyle="retro")))

        self.assertTrue(detached.isDetached(ABT))
        self.assertFalse(detached.isDetached(BELL))
        self.assertEqual("retro", detached.windowContextFor(ABT).design().gaugeStyle)

    def testDetachingTwiceKeepsTheFirstWindow(self):
        detached = windows()
        detached.detach(ABT, designTestResource.designWith(gaugeStyle="retro"))

        self.assertFalse(detached.detach(ABT, designTestResource.designWith(gaugeStyle="aston")))
        self.assertEqual("retro", detached.windowContextFor(ABT).design().gaugeStyle)

    def testTheSimulatedProcessOfThePreviewsIsNeverDetached(self):
        detached = windows()

        self.assertFalse(detached.detach(Process.simulated(), designTestResource.defaultDesign()))
        self.assertFalse(detached.isDetached(Process.simulated()))

    def testReattachingClosesTheWindow(self):
        detached = windows()
        detached.detach(ABT, designTestResource.defaultDesign())

        self.assertTrue(detached.reattach(ABT))
        self.assertFalse(detached.isDetached(ABT))
        self.assertIsNone(detached.windowContextFor(ABT))
        self.assertFalse(detached.reattach(ABT))

    def testAProcessThatStoppedRunningLosesItsWindow(self):
        detached = windows()
        detached.detach(ABT, designTestResource.defaultDesign())
        detached.detach(BELL, designTestResource.defaultDesign())

        detached.keepOnly([BELL], designTestResource.defaultDesign())

        self.assertEqual((False, True), (detached.isDetached(ABT), detached.isDetached(BELL)))


class RememberingTest(unittest.TestCase):
    def testRemembersHowManyInstancesOfEachExecutableHaveAWindow(self):
        detached = windows()
        for process in (ABT, OTHER_ABT, BELL):
            detached.detach(process, designTestResource.defaultDesign())
        detached.reattach(BELL)

        self.assertEqual({"abt.exe": 2}, detached.remembered())

    def testAProcessThatStoppedRunningIsStillRemembered(self):
        detached = windows()
        detached.detach(ABT, designTestResource.defaultDesign())

        detached.keepOnly([], designTestResource.defaultDesign())

        self.assertEqual({"abt.exe": 1}, detached.remembered())

    def testTheFirstRunningProcessesGetTheRememberedWindowsLowestPidFirst(self):
        detached = windows(remembered={"abt.exe": 1})

        detached.keepOnly([OTHER_ABT, BELL, ABT], designTestResource.designWith(gaugeStyle="retro"))

        self.assertEqual((True, False, False), tuple(detached.isDetached(p) for p in (ABT, OTHER_ABT, BELL)))
        self.assertEqual("retro", detached.windowContextFor(ABT).design().gaugeStyle)

    def testTheRememberedWindowsAreRestoredOnlyOnce(self):
        detached = windows(remembered={"abt.exe": 1})
        detached.keepOnly([ABT], designTestResource.defaultDesign())
        detached.reattach(ABT)

        detached.keepOnly([ABT], designTestResource.defaultDesign())

        self.assertFalse(detached.isDetached(ABT))

    def testNothingIsRestoredWhileItDoesNotRemember(self):
        detached = windows(remembered={"abt.exe": 1}, remember=False)

        detached.keepOnly([ABT], designTestResource.defaultDesign())

        self.assertFalse(detached.remembers())
        self.assertFalse(detached.isDetached(ABT))

    def testTheOptionToRememberCanBeChanged(self):
        detached = windows()

        detached.setRemembers(False)

        self.assertFalse(detached.remembers())

    def testBrokenRememberedCountsAreIgnored(self):
        detached = windows(remembered={"abt.exe": 1, "x.exe": "many", "": 1, "y.exe": -2, "z.exe": 0, "w.exe": True})

        self.assertEqual({"abt.exe": 1}, detached.remembered())
        self.assertEqual({}, windows(remembered=["abt.exe"]).remembered())


if __name__ == "__main__":
    unittest.main()
